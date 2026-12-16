"""서재 데이터베이스와 구글 드라이브의 동기화.

@doc: knowledge/semantic/design/DriveSync.md#5-동기화
@doc: knowledge/semantic/design/DriveSync.md#2-로컬-파일
@doc: knowledge/semantic/design/DriveSync.md#8-서버-환경
"""

import hashlib
import json
import os
import secrets
import sqlite3
import tempfile
import threading
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal, Protocol

import httpx2
import platformdirs
from pydantic import BaseModel
from sqlalchemy import Engine, create_engine, text

from jjabtero.db import upgrade_database
from jjabtero.drive_merge import MergeConflict, merge_libraries
from jjabtero.drive import DriveApiError, DriveFiles, RemoteFile
from jjabtero.google_auth import (
    DriveAuthError,
    DriveNotConfiguredError,
    OAuthClient,
    Token,
    TokenStore,
    access_token,
    authorization_url,
    exchange_code,
    load_client,
    new_pkce_pair,
    write_private,
)

FOLDER_NAME = "Jjabtero"
FILE_NAME = "library.db"
PUSH_DELAY_SECONDS = 5.0
# @doc: knowledge/semantic/design/DriveSync.md#5-동기화
WATCH_SECONDS = 60.0
# @doc: knowledge/semantic/design/DriveSync.md#5-동기화
FRESH_SECONDS = 30.0
# @doc: knowledge/semantic/design/DriveSync.md#10-자동-합치기
MERGE_BACKUPS_KEPT = 20


@dataclass(frozen=True)
class DrivePaths:
    """동기화가 쓰는 로컬 파일 경로.

    @doc: knowledge/semantic/design/DriveSync.md#2-로컬-파일
    """

    client_secret: Path
    token: Path
    state: Path
    backups: Path

    @property
    def base(self) -> Path:
        """마지막으로 맞춘 서재 사본(기준 사본). 자동 합치기의 기준이다.

        @doc: knowledge/semantic/design/DriveSync.md#10-자동-합치기
        """
        return self.state.with_name("drive_sync_base.db")


def user_data_dir() -> Path:
    """사용자 데이터 폴더. 환경 변수 `JJABTERO_DATA_DIR`로 바꿀 수 있다.

    @doc: knowledge/semantic/design/DriveSync.md#2-로컬-파일
    """
    override = os.environ.get("JJABTERO_DATA_DIR")
    if override:
        return Path(override).expanduser()
    return platformdirs.user_data_path("Jjabtero", appauthor=False)


def default_drive_paths(db_path: Path) -> DrivePaths:
    """데이터베이스 경로에 맞춘 기본 경로를 만든다.

    @doc: knowledge/semantic/design/DriveSync.md#2-로컬-파일
    """
    data_dir = user_data_dir()
    client_override = os.environ.get("JJABTERO_GOOGLE_CLIENT_SECRET")
    return DrivePaths(
        client_secret=Path(client_override).expanduser()
        if client_override
        else data_dir / "google_client_secret.json",
        token=data_dir / "google_token.json",
        state=db_path.parent / "drive_sync.json",
        backups=db_path.parent / "backups",
    )


def seed_token_from_env(store: TokenStore) -> bool:
    """토큰 파일이 없고 `JJABTERO_GOOGLE_REFRESH_TOKEN`이 있으면 갱신 토큰만 든 토큰 파일을 만든다.

    @doc: knowledge/semantic/design/DriveSync.md#8-서버-환경
    """
    refresh = os.environ.get("JJABTERO_GOOGLE_REFRESH_TOKEN", "").strip()
    if not refresh or store.load() is not None:
        return False
    store.save(Token(access_token="", refresh_token=refresh, expires_at=0))
    return True


def _dump_hash(connection: sqlite3.Connection) -> str:
    digest = hashlib.sha256()
    for line in connection.iterdump():
        digest.update(line.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def snapshot_with_hash(engine: Engine) -> tuple[bytes, str]:
    """실행 중인 데이터베이스의 일관된 사본과 그 사본의 내용 해시를 만든다.

    해시를 사본에서 계산해야, 사본을 만든 뒤에 들어온 쓰기를 "올렸음"으로 잘못 적지 않는다.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """
    with tempfile.TemporaryDirectory() as folder:
        copy_path = Path(folder) / "snapshot.db"
        raw = engine.raw_connection()
        try:
            copy = sqlite3.connect(copy_path)
            raw.driver_connection.backup(copy)
            digest = _dump_hash(copy)
            copy.close()
        finally:
            raw.close()
        return copy_path.read_bytes(), digest


def snapshot_db(engine: Engine) -> bytes:
    """실행 중인 데이터베이스의 일관된 사본을 만든다.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """
    return snapshot_with_hash(engine)[0]


def restore_db(engine: Engine, data: bytes) -> str:
    """받은 사본을 검사하고 스키마를 올린 뒤 실행 중인 데이터베이스에 덮어쓴다. 덮어쓴 내용의 해시를 돌려준다.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """
    with tempfile.TemporaryDirectory() as folder:
        copy_path = Path(folder) / "incoming.db"
        copy_path.write_bytes(data)
        try:
            source = sqlite3.connect(copy_path)
            result = source.execute("PRAGMA integrity_check").fetchone()
        except sqlite3.DatabaseError as error:
            raise ValueError(f"받은 서재 파일이 SQLite 데이터베이스가 아닙니다: {error}") from error
        source.close()
        if result != ("ok",):
            raise ValueError(f"받은 서재 파일이 깨졌습니다: {result}")
        # 다른 컴퓨터의 사본이 옛 스키마일 수 있어, 덮어쓰기 전에 사본에서 스키마를 올린다.
        incoming = create_engine(f"sqlite:///{copy_path}")
        try:
            upgrade_database(incoming)
        finally:
            incoming.dispose()
        source = sqlite3.connect(copy_path)
        raw = engine.raw_connection()
        try:
            digest = _dump_hash(source)
            source.backup(raw.driver_connection)
        finally:
            raw.close()
            source.close()
    engine.dispose()
    return digest


def content_hash(engine: Engine) -> str:
    """데이터베이스 내용(SQL 덤프)의 해시를 만든다.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """
    raw = engine.raw_connection()
    try:
        return _dump_hash(raw.driver_connection)
    finally:
        raw.close()


def upgrade_keeping_sync(engine: Engine, state_path: Path) -> bool:
    """스키마를 올린다. 올리기 전 서재가 마지막 동기화 때와 같았으면 올린 뒤의 해시를 동기화 상태로 이어받는다.

    스키마만 바뀐 것을 "이 컴퓨터가 바뀌었다"로 세면, 그새 드라이브도 바뀐 경우 충돌이 되기 때문이다.
    이어받았으면 참이다.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """
    try:
        saved = json.loads(state_path.read_text())
    except (FileNotFoundError, ValueError):
        saved = None
    before = content_hash(engine) if isinstance(saved, dict) and "local_hash" in saved else None
    upgrade_database(engine)
    if before is None or before != saved["local_hash"]:
        return False
    after = content_hash(engine)
    if after != before:
        saved["local_hash"] = after
        write_private(state_path, json.dumps(saved))
    return True


def _library_is_empty(engine: Engine) -> bool:
    with engine.connect() as connection:
        return connection.execute(text("SELECT COUNT(*) FROM papers")).scalar() == 0


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@dataclass
class _State:
    folder_id: str
    file_id: str
    remote_checksum: str
    local_hash: str
    synced_at: str


class FilesLike(Protocol):
    """`DriveFiles`와 같은 모양의 드라이브 접근.

    @doc: knowledge/semantic/design/DriveSync.md#4-드라이브-파일
    """

    def find_folder(self, name: str, parent: str = "root") -> RemoteFile | None: ...
    def create_folder(self, name: str, parent: str = "root") -> RemoteFile: ...
    def find_file(self, folder_id: str, name: str) -> RemoteFile | None: ...
    def get(self, file_id: str) -> RemoteFile | None: ...
    def download(self, file_id: str) -> bytes: ...
    def create(self, folder_id: str, name: str, data: bytes) -> RemoteFile: ...
    def update(self, file_id: str, data: bytes) -> RemoteFile: ...


class SyncStatus(BaseModel):
    """동기화 상태.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """

    state: Literal["not_configured", "disconnected", "idle", "syncing", "conflict", "error"]
    message: str = ""
    last_synced_at: str | None = None
    pending: bool = False
    data_version: int = 0


class DriveSync:
    """앱 하나의 드라이브 동기화.

    @doc: knowledge/semantic/design/DriveSync.md#5-동기화
    """

    def __init__(
        self,
        engine: Engine,
        paths: DrivePaths,
        http: httpx2.Client,
        files_factory: Callable[[httpx2.Client, Callable[[], str]], FilesLike] = DriveFiles,
        push_delay: float = PUSH_DELAY_SECONDS,
        watch_interval: float = WATCH_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.engine = engine
        self.paths = paths
        self.http = http
        self.files_factory = files_factory
        self.push_delay = push_delay
        self.tokens = TokenStore(paths.token)
        self._lock = threading.Lock()
        self._timer: threading.Timer | None = None
        self._flows: dict[str, tuple[str, str, str]] = {}
        self._conflict: tuple[str, RemoteFile] | None = None
        self._busy = False
        self._error = ""
        self._data_version = 0
        self._merge_note = ""
        self.merged_at: str | None = None
        self.watch_interval = watch_interval
        self.clock = clock
        self._checked_at: float | None = None
        self._stop = threading.Event()
        self._watcher: threading.Thread | None = None

    # 인증

    def _client(self) -> OAuthClient:
        return load_client(self.paths.client_secret)

    def connect_url(self, redirect_uri: str, return_to: str) -> str:
        """동의 화면 주소를 만들고 이 연결 시도를 기억한다.

        @doc: knowledge/semantic/design/DriveSync.md#6-api
        """
        client = self._client()
        state = secrets.token_urlsafe(24)
        verifier, challenge = new_pkce_pair()
        self._flows[state] = (verifier, redirect_uri, return_to)
        return authorization_url(client, redirect_uri, state, challenge)

    def finish_connect(self, state: str, code: str) -> str:
        """인증 코드를 토큰으로 바꿔 저장하고 돌아갈 주소를 돌려준다.

        @doc: knowledge/semantic/design/DriveSync.md#6-api
        """
        flow = self._flows.pop(state, None)
        if flow is None:
            raise ValueError("알 수 없는 연결 요청입니다. 다시 연결하세요.")
        verifier, redirect_uri, return_to = flow
        token = exchange_code(self.http, self._client(), code, redirect_uri, verifier)
        self.tokens.save(token)
        self._error = ""
        return return_to

    def disconnect(self) -> SyncStatus:
        """토큰을 지운다. 동기화 상태 파일은 남긴다.

        @doc: knowledge/semantic/design/DriveSync.md#6-api
        """
        self._cancel_timer()
        self.tokens.clear()
        self._conflict = None
        self._error = ""
        return self.status()

    # 상태

    def _load_state(self) -> _State | None:
        try:
            return _State(**json.loads(self.paths.state.read_text()))
        except (FileNotFoundError, TypeError, ValueError):
            return None

    def _save_state(self, folder_id: str, remote: RemoteFile, local_hash: str, data: bytes) -> None:
        # 맞춘 사본을 기준 사본으로 남긴다. 나중에 양쪽이 다 바뀌면 이것을 기준으로 합친다.
        self.paths.base.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.paths.base.with_suffix(".part")
        temporary.write_bytes(data)
        temporary.replace(self.paths.base)
        state = _State(folder_id, remote.id, remote.checksum, local_hash, _now())
        write_private(self.paths.state, json.dumps(asdict(state)))

    def status(self) -> SyncStatus:
        """현재 상태를 돌려준다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        saved = self._load_state()
        common = {
            "last_synced_at": saved.synced_at if saved else None,
            "pending": self._timer is not None,
            "data_version": self._data_version,
        }
        if not self.paths.client_secret.exists():
            return SyncStatus(
                state="not_configured",
                message=f"OAuth 클라이언트 파일이 없습니다: {self.paths.client_secret}",
                **common,
            )
        if self.tokens.load() is None:
            return SyncStatus(state="disconnected", message=self._error, **common)
        if self._busy:
            return SyncStatus(state="syncing", **common)
        if self._conflict is not None:
            return SyncStatus(
                state="conflict",
                message=" ".join(
                    part
                    for part in ("이 컴퓨터와 드라이브의 서재가 둘 다 바뀌었습니다.", self._merge_note, "쓸 쪽을 고르세요.")
                    if part
                ),
                **common,
            )
        if self._error:
            return SyncStatus(state="error", message=self._error, **common)
        return SyncStatus(state="idle", **common)

    def is_connected(self) -> bool:
        """클라이언트 파일과 토큰이 모두 있으면 참이다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        return self.paths.client_secret.exists() and self.tokens.load() is not None

    # 동기화

    def _files(self) -> FilesLike:
        client = self._client()
        return self.files_factory(self.http, lambda: access_token(self.http, client, self.tokens))

    def _run(self, action: Callable[[FilesLike], None]) -> SyncStatus:
        if not self.is_connected():
            return self.status()
        with self._lock:
            self._busy = True
            try:
                action(self._files())
                self._error = ""
            except DriveAuthError as error:
                self.tokens.clear()
                self._error = str(error)
            except (DriveNotConfiguredError, DriveApiError, httpx2.HTTPError, ValueError) as error:
                self._error = str(error) or type(error).__name__
            finally:
                self._busy = False
        return self.status()

    def _folder(self, files: FilesLike, saved: _State | None) -> str:
        if saved is not None and files.get(saved.folder_id) is not None:
            return saved.folder_id
        folder = files.find_folder(FOLDER_NAME) or files.create_folder(FOLDER_NAME)
        return folder.id

    def _download(self, files: FilesLike, folder_id: str, remote: RemoteFile) -> None:
        data = files.download(remote.id)
        self._save_state(folder_id, remote, restore_db(self.engine, data), data)
        self._data_version += 1

    def _backup(self, data: bytes, side: str) -> None:
        self.paths.backups.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
        (self.paths.backups / f"library-{stamp}-{side}.db").write_bytes(data)

    def _sync_with(self, files: FilesLike) -> None:
        saved = self._load_state()
        folder_id = self._folder(files, saved)
        remote = files.get(saved.file_id) if saved is not None else None
        if remote is None:
            remote = files.find_file(folder_id, FILE_NAME)
        if remote is None:
            data, digest = snapshot_with_hash(self.engine)
            self._save_state(folder_id, files.create(folder_id, FILE_NAME, data), digest, data)
            return
        if saved is None or saved.file_id != remote.id:
            if _library_is_empty(self.engine):
                self._download(files, folder_id, remote)
            else:
                self._conflict = (folder_id, remote)
            return
        local_changed = content_hash(self.engine) != saved.local_hash
        remote_changed = remote.checksum != saved.remote_checksum
        if local_changed and remote_changed:
            self._merge_or_conflict(files, folder_id, remote)
        elif local_changed:
            current = files.get(remote.id)
            if current is None:
                self._conflict = (folder_id, remote)
                return
            if current.checksum != remote.checksum:
                self._merge_or_conflict(files, folder_id, current)
                return
            data, digest = snapshot_with_hash(self.engine)
            self._save_state(folder_id, files.update(remote.id, data), digest, data)
        elif remote_changed:
            self._download(files, folder_id, remote)

    def _merge_or_conflict(self, files: FilesLike, folder_id: str, remote: RemoteFile) -> None:
        """양쪽이 다 바뀌었을 때 기준 사본으로 합친다. 합칠 수 없으면 충돌로 둔다.

        합치는 사이 이쪽이나 드라이브가 또 바뀌었으면 아무것도 덮어쓰지 않는다. 다음 동기화에서 다시 합친다.

        @doc: knowledge/semantic/design/DriveSync.md#10-자동-합치기
        """
        try:
            base = self.paths.base.read_bytes()
        except FileNotFoundError:
            self._merge_note = "기준 사본이 없어 자동으로 합치지 못했습니다."
            self._conflict = (folder_id, remote)
            return
        local, local_hash = snapshot_with_hash(self.engine)
        incoming = files.download(remote.id)
        try:
            merged = merge_libraries(base, local, incoming)
        except MergeConflict as error:
            self._merge_note = f"자동으로 합치지 못했습니다: {error}"
            self._conflict = (folder_id, remote)
            return
        self._backup(local, "merge-local")
        self._backup(incoming, "merge-remote")
        self._prune_merge_backups()
        current = files.get(remote.id)
        if content_hash(self.engine) != local_hash or current is None or current.checksum != remote.checksum:
            return
        digest = restore_db(self.engine, merged)
        self._save_state(folder_id, files.update(remote.id, merged), digest, merged)
        self._data_version += 1
        self._merge_note = ""
        self.merged_at = _now()

    def _prune_merge_backups(self) -> None:
        backups = sorted(self.paths.backups.glob("library-*-merge-*.db"))
        for old in backups[: max(len(backups) - MERGE_BACKUPS_KEPT, 0)]:
            old.unlink(missing_ok=True)

    def sync(self) -> SyncStatus:
        """로컬과 드라이브를 맞춘다. 충돌 중이면 아무것도 하지 않는다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        self._cancel_timer()
        if self._conflict is not None:
            return self.status()
        status = self._run(self._sync_with)
        self._checked_at = self.clock()
        return status

    def _check_with(self, files: FilesLike) -> None:
        saved = self._load_state()
        remote = files.get(saved.file_id) if saved is not None else None
        if remote is not None and saved is not None and remote.checksum == saved.remote_checksum:
            return
        self._sync_with(files)

    def check(self) -> SyncStatus:
        """드라이브 파일 정보만 읽어 바뀌었을 때만 맞춘다. 이쪽의 변경은 자동 올리기가 맡으므로 올리지 않는다.

        충돌 중이거나 다른 동기화가 돌고 있으면 아무것도 하지 않는다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        if self._conflict is not None or self._busy:
            return self.status()
        status = self._run(self._check_with)
        self._checked_at = self.clock()
        return status

    def ensure_fresh(self, max_age: float = FRESH_SECONDS) -> None:
        """마지막 확인이 `max_age`초보다 오래되었으면 드라이브를 확인한다. 쓰기 요청 앞에서 부른다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        if not self.is_connected() or self._conflict is not None:
            return
        if self._checked_at is not None and self.clock() - self._checked_at < max_age:
            return
        self.check()

    def _watch(self) -> None:
        while not self._stop.wait(self.watch_interval):
            if self.is_connected():
                self.check()

    def stop(self) -> None:
        """드라이브 확인 스레드를 멈춘다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        self._stop.set()

    def resolve(self, choice: Literal["remote", "local"]) -> SyncStatus:
        """충돌을 고른 쪽으로 푼다. 버린 쪽은 백업한다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        conflict = self._conflict
        if conflict is None:
            return self.status()
        folder_id, remote = conflict

        def apply(files: FilesLike) -> None:
            current = files.get(remote.id) or remote
            if choice == "remote":
                self._backup(snapshot_db(self.engine), "local")
                self._download(files, folder_id, current)
            else:
                self._backup(files.download(current.id), "remote")
                data, digest = snapshot_with_hash(self.engine)
                self._save_state(folder_id, files.update(current.id, data), digest, data)
            self._conflict = None

        return self._run(apply)

    # 백그라운드

    # 캐시 파일

    def put_cache(self, name: str, data: bytes) -> bool:
        """서재와 같은 폴더에 캐시 파일을 올린다. 충돌을 따지지 않는다.

        @doc: knowledge/semantic/design/DriveSync.md#4-드라이브-파일
        @doc: knowledge/semantic/design/Citations.md#4-저장
        """
        if not self.is_connected():
            return False
        try:
            with self._lock:
                files = self._files()
                folder_id = self._folder(files, self._load_state())
                existing = files.find_file(folder_id, name)
                if existing is None:
                    files.create(folder_id, name, data)
                else:
                    files.update(existing.id, data)
        except (DriveAuthError, DriveNotConfiguredError, DriveApiError, httpx2.HTTPError, ValueError):
            return False
        return True

    def get_cache(self, name: str) -> bytes | None:
        """서재와 같은 폴더의 캐시 파일 내용을 받는다. 없거나 실패하면 `None`이다.

        @doc: knowledge/semantic/design/DriveSync.md#4-드라이브-파일
        @doc: knowledge/semantic/design/Citations.md#4-저장
        """
        if not self.is_connected():
            return None
        try:
            with self._lock:
                files = self._files()
                folder_id = self._folder(files, self._load_state())
                existing = files.find_file(folder_id, name)
                return None if existing is None else files.download(existing.id)
        except (DriveAuthError, DriveNotConfiguredError, DriveApiError, httpx2.HTTPError, ValueError):
            return None

    def put_file(self, subfolder: str, name: str, data: bytes) -> str | None:
        """서재 폴더 아래 하위 폴더에 파일을 올리고 파일 ID를 돌려준다. 같은 이름이 있으면 그 ID다.

        @doc: knowledge/semantic/design/DriveSync.md#4-드라이브-파일
        @doc: knowledge/semantic/design/Reader.md#3-보관
        """
        if not self.is_connected():
            return None
        try:
            with self._lock:
                files = self._files()
                folder_id = self._folder(files, self._load_state())
                child = files.find_folder(subfolder, folder_id) or files.create_folder(subfolder, folder_id)
                existing = files.find_file(child.id, name)
                return existing.id if existing is not None else files.create(child.id, name, data).id
        except (DriveAuthError, DriveNotConfiguredError, DriveApiError, httpx2.HTTPError, ValueError):
            return None

    def download_file(self, file_id: str) -> bytes | None:
        """파일 ID로 내용을 받는다. 없거나 실패하면 `None`이다.

        @doc: knowledge/semantic/design/DriveSync.md#4-드라이브-파일
        @doc: knowledge/semantic/design/Reader.md#3-보관
        """
        if not self.is_connected():
            return None
        try:
            with self._lock:
                return self._files().download(file_id)
        except (DriveAuthError, DriveNotConfiguredError, DriveApiError, httpx2.HTTPError, ValueError):
            return None

    def _cancel_timer(self) -> None:
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    def schedule_push(self) -> None:
        """잠시 뒤 백그라운드에서 동기화하도록 예약한다. 다시 부르면 예약을 미룬다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        """
        if not self.is_connected() or self._conflict is not None:
            return
        self._cancel_timer()
        timer = threading.Timer(self.push_delay, self.sync)
        timer.daemon = True
        self._timer = timer
        timer.start()

    def start(self, wait: bool = False) -> None:
        """연결되어 있으면 한 번 동기화한다. `wait`이면 끝날 때까지 기다리고, 아니면 백그라운드에서 한다.

        @doc: knowledge/semantic/design/DriveSync.md#5-동기화
        @doc: knowledge/semantic/design/DriveSync.md#8-서버-환경
        """
        if self.watch_interval > 0 and self._watcher is None:
            # 다른 곳(서버나 다른 컴퓨터)이 올린 변경을 앱을 켤 때만이 아니라 주기적으로 받아 온다.
            self._watcher = threading.Thread(target=self._watch, daemon=True)
            self._watcher.start()
        if not self.is_connected():
            return
        if wait:
            self.sync()
        else:
            threading.Thread(target=self.sync, daemon=True).start()

    def flush(self) -> None:
        """대기 중인 자동 올리기가 있으면 예약을 취소하고 바로 동기화한다.

        @doc: knowledge/semantic/design/DriveSync.md#8-서버-환경
        """
        if self._timer is not None:
            self.sync()

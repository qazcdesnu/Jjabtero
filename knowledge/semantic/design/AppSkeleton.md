# 앱 골격 설계

이 문서는 백엔드 서버와 프론트엔드 앱의 골격을 정한다. 기능은 아직 없고, 서버를 띄우고 화면에서 서버 상태를 확인하는 데까지가 범위다. 기술 스택과 디렉터리는 [시스템 구조](../Architecture.md)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 백엔드 앱

백엔드 앱은 [app 모듈](../../../src/jjabtero/app.py)에 있다.

- [create_app](../../../src/jjabtero/app.py#create_app)은 FastAPI 앱을 만들어 돌려준다. 인자 `frontend_dist`는 빌드된 프론트엔드 디렉터리이며, 기본값은 [DEFAULT_FRONTEND_DIST](../../../src/jjabtero/app.py#DEFAULT_FRONTEND_DIST)(저장소의 `frontend/dist`)다.
  - API는 모두 `/api` 아래에 둔다.
  - 데이터베이스와 HTTP 클라이언트를 준비하는 인자 `db_path`, `http_client`는 [논문 검색과 추가 설계](PaperSearch.md#3-api)에 있다.
  - `frontend_dist`가 디렉터리로 있으면 그 안의 정적 파일을 `/`에서 제공하고, `/`에는 `index.html`을 준다. 없으면 정적 파일을 제공하지 않는다. 개발할 때는 Vite 개발 서버가 화면을 제공하므로 빌드 없이도 앱이 떠야 하기 때문이다.
  - API 경로를 정적 파일보다 먼저 등록해, 정적 파일이 API를 가리지 않게 한다.
  - 정적 파일은 [FrontendFiles](../../../src/jjabtero/app.py#FrontendFiles)가 캐시 지시를 붙여 준다. 이름에 내용 해시가 붙는 `assets/` 아래 파일은 1년 동안 바뀌지 않는 것(`public, max-age=31536000, immutable`)으로, 그 밖의 파일(`index.html` 등)은 쓸 때마다 서버에 확인하게(`no-cache`) 한다. 새로 배포한 뒤 새로고침하면 브라우저가 옛 `index.html`을 쓰지 않고 새 화면 파일을 받게 하기 위해서다([UI 기반 설계](UiLayout.md#5-나중에-불러오는-화면)).
- 응답은 gzip으로 압축한다(Starlette `GZipMiddleware`, 압축 수준 6, 설정은 [GZIP_OPTIONS](../../../src/jjabtero/app.py#GZIP_OPTIONS)). 첫 화면 파일(약 1MB)을 Render에서 그대로 받으면 첫 로딩이 느리기 때문이다([이슈 I11](../../prospective/Issue.md)). 브라우저가 `Accept-Encoding: gzip`을 보낼 때만 압축한다.
  - 작은 응답도 압축된다. 안쪽 미들웨어(드라이브 확인, 로그인 검사)를 거친 응답은 길이를 모르는 스트리밍 응답이 되어, Starlette가 크기와 상관없이 압축하기 때문이다. 몇십 바이트가 늘 뿐이라 그대로 둔다.
  - PDF(`application/pdf`)는 압축하지 않는다. 이미 안이 압축되어 있어 줄지 않고, 큰 파일을 압축하느라 서버만 바빠지기 때문이다. 이미지·글꼴 등 Starlette가 기본으로 빼는 형식도 뺀다.
  - 가장 바깥 미들웨어로 둔다. 로그인 검사와 드라이브 확인을 거친 최종 응답을 압축하기 위해서다.
- [Health](../../../src/jjabtero/app.py#Health)는 상태 확인 응답이다. `status`(항상 `"ok"`)와 `version`(패키지 버전)을 가진다.
- `GET /api/health`는 [health](../../../src/jjabtero/app.py#health)가 처리하며 `Health`를 돌려준다. 서버가 떠 있는지와 버전을 확인하는 데 쓴다.
- 없는 API 경로는 404를 돌려준다.

## 2. 실행 명령

[cli 모듈](../../../src/jjabtero/cli.py)의 [main](../../../src/jjabtero/cli.py#main)이 실행 명령 `jjabtero`다. `pyproject.toml`의 `project.scripts`에 등록한다.

- 시작하면 먼저 현재 디렉터리의 `.env` 파일을 읽어 환경 변수로 넣는다([load_env_file](../../../src/jjabtero/cli.py#load_env_file)). 파일이 없으면 넘어간다. 이미 있는 환경 변수는 덮어쓰지 않는다. 그래서 배포 환경(Render)은 대시보드의 환경 변수를 쓰고, 내 컴퓨터에서는 저장소 루트의 `.env`에 `OPENALEX_API_KEY` 같은 값을 둔다. `.env`는 비밀 값을 담으므로 `.gitignore`와 `.dockerignore`에 넣는다. 넣을 수 있는 이름은 저장소의 `.env.example`에 있다.
- `create_app()`으로 앱을 만들어 uvicorn으로 띄운다. `create_app`은 `.env`를 읽지 않는다. 테스트가 개발자의 `.env`에 영향받지 않게 하기 위해서다.
- 옵션은 `--host`(기본 `127.0.0.1`)와 `--port`(기본 `8000`)다. 기본값이 로컬 주소인 것은 혼자 쓰는 앱을 외부에 열지 않기 위해서다.
- 앞단 프록시가 넘기는 `X-Forwarded-Proto`·`X-Forwarded-For`는 환경 변수 `JJABTERO_FORWARDED_ALLOW_IPS`(쉼표로 구분한 주소, 또는 `*`)에 있는 주소에서 온 요청일 때만 믿는다. 기본값은 `127.0.0.1`이다. 배포 환경에서 앱이 `https` 주소를 알게 하기 위해서다([배포 설계](Deployment.md#5-빌드와-실행)).
- 인자 `argv`를 받으면 명령줄 대신 그것을 해석한다. 테스트에서 쓴다.

## 3. 프론트엔드 앱

프론트엔드는 `frontend/`의 Vite 프로젝트다.

- API 호출은 [api 모듈](../../../frontend/src/api.ts)에 모은다. 화면 컴포넌트는 이 모듈만 부른다([시스템 구조](../Architecture.md#2-디렉터리-구조)의 `.vue` 제약).
  - [Health](../../../frontend/src/api.ts#Health)는 백엔드 `Health`와 같은 모양의 타입이다.
  - [fetchHealth](../../../frontend/src/api.ts#fetchHealth)는 `GET /api/health`를 불러 `Health`를 돌려준다. 응답 상태가 성공이 아니면 상태 코드를 담은 오류를 던진다.
- 진입점은 [main 모듈](../../../frontend/src/main.ts)이다. 루트 컴포넌트 `App.vue`를 `#app`에 붙인다.
- `App.vue`는 첫 화면이다. 앱 이름과 `fetchHealth`로 얻은 서버 상태(버전)를 보여 주고, 실패하면 서버에 연결할 수 없다고 보여 준다.
- Vite 개발 서버는 `/api` 요청을 `http://127.0.0.1:8000`(백엔드 기본 주소)로 넘긴다.

## 4. 테스트

- [test_app](../../../tests/integration/test_app.py)은 상태 확인 API, 없는 API 경로, 빌드된 화면이 있을 때와 없을 때의 `/`, 정적 파일 캐시 지시, 응답 압축(화면 파일과 API는 압축하고 PDF와 압축을 받지 않는 요청은 하지 않음)을 확인한다.
- [test_cli](../../../tests/unit/test_cli.py)는 실행 명령이 기본값과 지정한 옵션으로 uvicorn을 부르는지, `.env`를 읽되 이미 있는 환경 변수를 덮어쓰지 않는지 확인한다. 테스트는 임시 디렉터리에서 돌아 개발자의 `.env`를 읽지 않는다. 실제 서버는 띄우지 않는다.
- [api.test](../../../frontend/src/api.test.ts)는 `fetchHealth`의 성공과 실패를 `fetch`를 대신한 가짜 응답으로 확인한다.

# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 시작](Done-M0.md), [M1 기본 서재](Done-M1.md), [M2 Render 배포](Done-M2.md), [M4 PDF 리더](Done-M4.md), [M3 인용 기반 연결·추천](Done-M3.md), [M6 리더 인용 미리보기](Done-M6.md), [M7 태그](Done-M7.md), [M8 AI 대화](Done-M8.md), [M9 직접 추가](Done-M9.md), [M5 서재 통계·시각화](Done-M5.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## H5 구글 가격표 새 형식 읽기

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [AI 대화 설계의 Gemini 호출](../semantic/design/AiChat.md#4-gemini-호출)
- 참고 자료: 없음

### 계획
- 바뀐 가격표 페이지(HTML 표)에서도 표준 요금 표의 무료 등급과 유료 가격을 읽는다. 예전 모양도 계속 읽는다.
- 새 모양의 짧은 고정 페이지로 단위 테스트를 더한다.

### 진행 기록
- 2026-12-15: 사용자가 배포된 사이트에서 "구글 가격표에서 무료 모델 목록을 가져오지 못했습니다"가 뜬다고 알렸다. 가격표를 받아 보니 200 응답이지만 `parse_free_prices`가 0개를 찾았다. 페이지의 `{% tab %}`, `{% table %}`가 사라지고 HTML 표(이스케이프된 `<table>`)와 탭 이름 줄(`Standard`, `Batch`, `Flex`, `Priority`)로 바뀌었다. 로컬은 어제 저장한 목록을 "지난 목록"으로 써서 보였고, 디스크가 지워진 서버는 지난 목록이 없어 오류가 났다.
- 2026-12-15: 절마다 예전 모양(`{% table`)이 없고 `<table>`이 있으면 HTML 모양으로 읽게 했다(`_section_rows`, `_html_standard_rows`, `_html_cell`). 실제 페이지에서 무료 모델 27개를 찾았고, 어제(2026-12-14) 로컬에 저장된 목록과 모델이 같았다. 칸 끝의 Markdown 줄바꿈(`\\`)은 지운다. 새 테스트는 고치기 전 코드에서 실패한다.

### 결정 사항
- 모델 ID는 절 머리의 모델 링크에서만 읽는다. Gemini 4 Argon 절의 안내 글이 `gemini-4-carbon`을 말해, 절 머리 전체에서 읽으면 다른 모델이 섞이기 때문이다.

### 변경 파일
- `src/jjabtero/ai_models.py`
- `tests/unit/test_ai_models.py`
- `docs/design/AiChat.md`
- `docs/Issue.md`

### 결과
- 바뀐 구글 가격표에서도 무료 등급 모델과 가격을 읽는다. 배포된 서버에서 "무료 모델 목록을 가져오지 못했습니다" 오류가 사라진다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).
- 실제 가격표 페이지로 27개 모델을 읽어 어제 목록과 같음을 확인했다.

## I39 v1.0.0 릴리스

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [릴리스 규칙](../semantic/Release.md)
- 참고 자료: 없음

### 계획
- 로드맵과 이슈가 모두 반영됐는지 확인한다.
- 릴리스 규칙 문서를 만들고 v1.0.0 릴리스 기록을 적는다.
- 버전이 있는 곳(`pyproject.toml`, `uv.lock`, `frontend/package.json`, `frontend/package-lock.json`)을 모두 1.0.0으로 올린다.
- 병합 뒤 `v1.0.0` 태그와 GitHub 릴리스를 만든다.

### 진행 기록
- 2026-12-15: 사용자가 버전을 1.0.0으로 정했다. 확인 결과 로드맵 태스크 52개와 이슈 42개가 모두 `[x]`이고, 진행 중은 "없음", 열린 PR은 없다. 제품 비전의 핵심 요구사항 여섯 가지(검색·필터 M1, 읽기 상태·메모 M1, 인용 연결·추천 M3, PDF 리더 M4와 그 안의 인용 미리보기 M6·AI 대화 M8, 통계 M5, 드라이브 보관 M1)가 모두 완료된 마일스톤으로 만들어졌다.
- 2026-12-15: 제품 비전 미결정 사항의 "논문 인용 형식 내보내기(BibTeX 등)가 필요한지"는 I17·I19에서 인용 양식 여덟 가지(BibTeX 포함) 복사로 이미 정해졌는데 목록에 남아 있어 지웠다.
- 2026-12-15: 버전이 적힌 곳을 찾았다. `pyproject.toml`과 `uv.lock`이 0.1.0, `frontend/package.json`과 `package-lock.json`이 0.0.0이었다. `frontend/src/api.test.ts`의 가짜 상태 응답에도 0.1.0이 있다. `docs/VerificationTools.md`의 0.1.0은 ProjInit 예시라 바꾸지 않는다.
- 2026-12-15: 모든 곳을 1.0.0으로 올렸다(`uv lock`, `npm version 1.0.0 --no-git-tag-version`). 테스트 서버에서 상태 확인 API가 `1.0.0`을 돌려주고 화면 머리줄에 `v1.0.0`이 보였다.
- 2026-12-15: 태그와 GitHub 릴리스는 병합된 `main` 커밋에 달아야 하므로 이 PR 밖에서, 병합 뒤 [릴리스 규칙의 절차](../semantic/Release.md#3-릴리스-절차) 4단계로 만든다.

### 결정 사항
- 버전 규칙은 마일스톤이 닫히면 부 번호, 이슈·핫픽스는 수 번호를 올린다([릴리스 규칙](../semantic/Release.md#1-버전-번호)). 마일스톤마다 눈에 띄는 기능이 생기기 때문이다.
- 프론트엔드 `package.json`의 버전도 맞춘다. 화면은 쓰지 않지만 저장소 안의 버전이 한 가지로 보이게 하기 위해서다.

### 변경 파일
- `docs/Release.md`
- `docs/index.md`
- `docs/ProductVision.md`
- `docs/Issue.md`
- `pyproject.toml`
- `uv.lock`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/src/api.test.ts`

### 결과
- 버전이 1.0.0이고 화면 머리줄에 `v1.0.0`이 보인다. 릴리스 규칙과 v1.0.0 릴리스 기록이 [릴리스 규칙](../semantic/Release.md)에 있다.
- 병합 뒤 `v1.0.0` 태그와 GitHub 릴리스를 만들 준비가 되었다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build` 통과.
- 테스트 서버: `/api/health`가 `{"status":"ok","version":"1.0.0"}`, 머리줄에 `v1.0.0`.

## I38 Semantic Scholar 모든 요청 사이 띄우기

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [인용 설계의 Semantic Scholar 참고문헌](../semantic/design/Citations.md#9-semantic-scholar-참고문헌)
- 참고 자료: 없음

### 계획
- 요청 간격을 `refresh_references`의 논문 사이가 아니라 요청을 보내는 `_get` 한 곳에서 지킨다.
- 간격을 지키는 부분을 시계와 기다리기를 바꿔 끼울 수 있게 만들어 단위 테스트로 확인한다.

### 진행 기록
- 2026-12-15: 시작. 사용자가 받은 API 키의 한도는 모든 요청 합쳐 초당 1회다. 지금은 논문 사이만 1.1초 띄우는데, 논문 하나에 DOI 참고문헌 → 제목 맞추기 → 그 논문 참고문헌으로 요청이 최대 3번 쉬지 않고 나가 한도를 넘을 수 있다.
- 2026-12-15: 요청 간격을 [RequestGap] 하나가 지키게 하고 `_get`이 보내기 전에 부르게 했다. `refresh_references`의 논문 사이 기다림과 `sleep` 인자는 지웠다. 단위 테스트로 남은 만큼만 기다리는지, 논문 하나의 세 요청이 모두 간격을 거치는지 확인했다. 새 테스트는 고치기 전 코드에서 실패한다(`RequestGap` 없음).

### 결정 사항
- 간격은 요청을 보내기 시작한 시각 사이로 잰다. 서버의 한도가 도착한 요청 수로 세기 때문이다.

### 변경 파일
- `src/jjabtero/semantic_scholar.py`
- `tests/unit/test_semantic_scholar.py`
- `docs/design/Citations.md`
- `docs/Issue.md`

### 결과
- 논문 하나에 요청이 여러 번 나가도 모든 Semantic Scholar 요청의 시작 사이가 1.1초 이상 띄워져, API 키 한도(초당 1회)를 넘지 않는다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).

## I10 테스트를 종류별 폴더로 재배치

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [코드 작업 규칙의 테스트 종류와 배치](../procedural/CodeRule.md#51-테스트-종류), [시스템 구조의 테스트](../semantic/Architecture.md#5-테스트)
- 참고 자료: 없음

### 계획
- 백엔드 테스트를 함수마다 단위·통합으로 나눠 `tests/unit/`, `tests/integration/`에 둔다.
- 두 종류가 함께 쓰는 가짜와 데이터는 `tests/common/`으로 옮긴다.
- 문서의 테스트 링크를 새 위치로 고치고, 시스템 구조 문서에 폴더 규칙을 적는다.

### 진행 기록
- 2026-12-15: 시작. 기준을 정했다. `create_app`으로 앱 전체를 거쳐 API를 부르는 테스트는 통합이고, 모듈 하나를 가짜와 임시 자원으로 확인하는 테스트는 단위다. 26개 파일 가운데 15개는 한 종류뿐이고 11개는 섞여 있었다.
- 2026-12-15: 일회용 스크립트로 나눴다. 테스트 함수가 쓰는 도우미를 따라가 단위·통합 한쪽만 쓰면 그쪽 파일로, 양쪽이나 다른 파일이 쓰면 `tests/common/<모듈>.py`로 옮겼다. 한 종류뿐인 파일은 `git mv`로 옮기고 import만 고쳤다. `tests/fakes.py`는 `tests/common/fakes.py`로 옮겼다.
- 2026-12-15: 단위·통합에 같은 이름의 파일이 생겨 pytest를 `--import-mode=importlib`와 `pythonpath = ["tests"]`로 바꿨다. 옮기기 전후 모두 325개를 모았고 모두 통과했다.
- 2026-12-15: 나뉜 파일의 import를 `uvx ruff check --isolated --select I --fix`로 정렬했다. 쓰지 않는 import는 픽스처 인자도 쓴 것으로 보는 스크립트로 하나(`enabled`)만 지웠다. ruff의 F401은 픽스처 import를 지울 수 있어 쓰지 않았다.
- 2026-12-15: 설계 문서의 테스트 링크 53곳의 대상을 새 경로로 고쳤다. 완료 기록과 보관 문서에는 테스트 링크가 없고 인라인 코드 경로만 있어, 그때의 사실로 두고 고치지 않았다([작업 관리 규칙의 기록 보존](../procedural/TaskRule.md#45-기록-보존)). 설계 문서에는 나뉜 파일마다 통합 파일과 공통 도우미 링크를 더했다.
- 2026-12-15: 폴더마다 따로 돌려 단위 204개, 통합 121개가 통과했다. 단위 폴더에는 `create_app`과 `TestClient`를 쓰는 파일이 없다.

### 결정 사항
- 종단 테스트 폴더는 만들지 않는다. 화면 확인은 지금처럼 작업마다 테스트 서버와 브라우저로 하고 기록에 남긴다. 자동 종단 테스트를 들이려면 브라우저 설치와 CI 설정이 따로 필요하다.
- 프론트엔드 테스트는 Vitest 관례대로 대상 옆에 두고, 모두 단위라 폴더를 나누지 않는다([코드 작업 규칙의 배치](../procedural/CodeRule.md#52-배치)가 언어 관례를 따르게 한다).
- 섞인 파일은 파일 단위로 한 종류에 넣지 않고 함수마다 나눴다. 파일 단위로 넣으면 단위 테스트가 통합 폴더에 남아 폴더가 종류를 말해 주지 못하기 때문이다.

### 변경 파일
- `tests/` 전체(`unit/`, `integration/`, `common/`로 이동·분할)
- `pyproject.toml`
- `docs/Architecture.md`
- `docs/design/*.md`의 테스트 링크
- `docs/Issue.md`

### 결과
- 백엔드 테스트가 `tests/unit/`(204개)과 `tests/integration/`(121개)에 나뉘어 있고, 폴더를 주면 한 종류만 돌릴 수 있다. 공통 가짜와 도우미는 `tests/common/`에 있다.
- 시스템 구조 문서에 테스트 폴더 규칙과 종류를 나누는 기준을 적었다.

### 검증
- `projinit check` 통과(pytest 325개, vitest, 문서 검사).
- `uv run pytest tests/unit`, `uv run pytest tests/integration` 각각 통과.

## I11 프론트엔드 번들 크기 줄이기

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [앱 골격 설계의 백엔드 앱](../semantic/design/AppSkeleton.md#1-백엔드-앱), [UI 기반 설계의 나중에 불러오는 화면](../semantic/design/UiLayout.md#5-나중에-불러오는-화면)
- 참고 자료: 없음

### 계획
- 서버 응답을 gzip으로 압축한다(PDF 제외).
- 첫 화면에 없는 화면(설정, 추천, 검색 결과 상세)을 처음 열 때 불러온다.
- Vue·PrimeVue 라이브러리를 따로 묶어 500kB 경고를 없앤다.

### 진행 기록
- 2026-12-15: 시작. 빌드하면 첫 화면 묶음 `index`가 1,035kB(gzip 240kB)였다. 소스맵으로 나눠 보니 대부분 PrimeVue(특히 `DataTable` 약 280kB 소스)와 Vue 런타임이었다.
- 2026-12-15: 설정·추천·검색 결과 상세를 나중에 불러오자 721kB가 되었다. 첫 화면 기본값이 검색이라 검색 화면은 그대로 두었다.
- 2026-12-15: Vue와 PrimeVue 공통 부분을 따로 묶자 `index`가 562kB가 되었다. 표 부품 묶음을 더하니 의존 부품까지 끌려와 표 묶음이 504kB가 되어, `includeDependenciesRecursively: false`로 표 부품만 담았다. 결과는 `index` 347kB, `primevue-core` 322kB, `datatable` 208kB, `vue` 78kB이고 경고가 없다. 첫 화면에서 받는 네 묶음의 gzip 합은 약 216kB다.
- 2026-12-15: 테스트에서 작은 API 응답(`/api/health`)도 압축되는 것을 보았다. 안쪽 `http` 미들웨어를 거치면 길이를 모르는 스트리밍 응답이 되어 Starlette가 `minimum_size`를 따지지 않는다. 해가 없어 그대로 두고, `minimum_size`를 설정에서 빼고 문서에 적었다.
- 2026-12-15: 테스트 서버(포트 8010)에서 브라우저로 확인했다. 첫 화면은 `index`·`vue`·`primevue-core`·`datatable`과 작은 부품 묶음만 받고, 추천·설정·통계·검색 결과 상세는 처음 열 때 그 화면 파일을 받았다. 콘솔 오류는 없었다. `index` 묶음은 gzip으로 346,704바이트에서 92,531바이트로 줄어 내려왔다.
- 포인터 확인: frontend/vite.config.ts 머리에 `@doc: docs/design/UiLayout.md#5-나중에-불러오는-화면`을 달았다.

### 결정 사항
- 압축 수준은 6으로 한다. 기본값 9는 거의 줄지 않으면서 Render 무료 서버의 CPU를 더 쓴다. 화면 파일은 1년 캐시라 한 번만 압축해 보낸다.
- 미리 압축한 파일(`.gz`)을 빌드에 넣지 않고 서버에서 압축한다. 빌드 플러그인과 정적 파일 처리를 더하지 않아도 되고, API 응답(서재 목록 등)도 함께 줄기 때문이다.
- 서재 화면은 나중에 불러오지 않는다. 앱을 열면 서재 목록을 받고 자주 오가며, 검색 화면과 표 부품을 함께 써 따로 떼도 줄지 않는다.

### 변경 파일
- `src/jjabtero/app.py`
- `tests/test_app.py`
- `frontend/src/App.vue`
- `frontend/vite.config.ts`
- `docs/design/AppSkeleton.md`
- `docs/design/UiLayout.md`

### 결과
- 서버가 화면 파일과 API 응답을 gzip으로 압축해 보낸다(PDF 제외). 첫 화면 묶음은 약 347kB가 92kB로 줄어 내려간다.
- 빌드의 500kB 경고가 없어졌다. 첫 화면에서 받는 묶음의 gzip 합은 240kB에서 약 216kB로 줄었다.
- 설정·추천·검색 결과 상세는 처음 열 때 불러온다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build` 통과(경고 없음).
- 테스트 서버 브라우저 확인: 화면별 묶음 불러오기, 검색 결과 상세 표시, 콘솔 오류 없음.

## I37 시작 직후 인용 캐시 빈 파일 문제

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [인용 설계의 저장](../semantic/design/Citations.md#4-저장)
- 참고 자료: 없음

### 계획
- 인용 캐시를 처음 열 때(백그라운드 갱신이든 API 요청이든) 로컬 파일이 없고 드라이브가 연결되어 있으면 먼저 드라이브에서 받도록 바꾼다.
- 설계 문서와 테스트를 고친다.

### 진행 기록
- 2026-12-15: 시작. `CitationSync.store`가 처음 열 때 빈 파일을 만들고, 그 뒤의 `restore_from_drive`는 파일이 있어 받기를 건너뛰는 것을 확인했다. 상태·인용 목록·그래프·추천 API가 모두 `store`를 쓴다.
- 2026-12-15: `CitationSync.store`가 처음 열 때 로컬 파일이 없으면 드라이브에서 먼저 받게 했다(`_download_cache`). `restore_from_drive`도 같은 함수를 쓴다. 새 테스트는 고치기 전 코드에서 실패하는 것을 확인했다.
- 포인터 확인: docs/design/Citations.md → src/jjabtero/citations.py#CitationSync.store: 드라이브 받기를 더한 뒤 문서의 설명과 docstring을 함께 고쳤다.

### 결정 사항
- 요청마다 `store` 대신 다른 접근을 쓰게 고치지 않고, `store`를 처음 여는 곳 한 군데에서 드라이브 받기를 하게 한다. 누가 먼저 열든 받기를 건너뛰지 않는다.

### 변경 파일
- `src/jjabtero/citations.py`
- `tests/test_citations.py`
- `docs/design/Citations.md`
- `docs/design/LibraryStats.md`

### 결과
- 서버를 막 켰을 때 인용 상태·목록·그래프·추천 요청이 갱신 스레드보다 먼저 와도, 드라이브에 저장해 둔 인용 캐시를 받는다. 모든 논문을 OpenAlex에서 다시 받는 일이 없다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).

# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## I11 프론트엔드 번들 크기 줄이기

- 시작일: 2026-12-15
- 근거 문서: [앱 골격 설계의 백엔드 앱](design/AppSkeleton.md#1-백엔드-앱), [UI 기반 설계의 나중에 불러오는 화면](design/UiLayout.md#5-나중에-불러오는-화면)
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

# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## I37 시작 직후 인용 캐시 빈 파일 문제

- 시작일: 2026-12-15
- 근거 문서: [인용 설계의 저장](design/Citations.md#4-저장)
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


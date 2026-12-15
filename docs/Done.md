# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 시작](Done-M0.md), [M1 기본 서재](Done-M1.md), [M2 Render 배포](Done-M2.md), [M4 PDF 리더](Done-M4.md), [M3 인용 기반 연결·추천](Done-M3.md), [M6 리더 인용 미리보기](Done-M6.md), [M7 태그](Done-M7.md), [M8 AI 대화](Done-M8.md), [M9 직접 추가](Done-M9.md), [M5 서재 통계·시각화](Done-M5.md). 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## I37 시작 직후 인용 캐시 빈 파일 문제

- 시작일: 2026-12-15
- 완료일: 2026-12-15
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

### 결과
- 서버를 막 켰을 때 인용 상태·목록·그래프·추천 요청이 갱신 스레드보다 먼저 와도, 드라이브에 저장해 둔 인용 캐시를 받는다. 모든 논문을 OpenAlex에서 다시 받는 일이 없다.

### 검증
- `projinit check` 통과(pytest, vitest, 문서 검사).

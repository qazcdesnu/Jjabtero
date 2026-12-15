# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## I38 Semantic Scholar 모든 요청 사이 띄우기

- 시작일: 2026-12-15
- 근거 문서: [인용 설계의 Semantic Scholar 참고문헌](design/Citations.md#9-semantic-scholar-참고문헌)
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

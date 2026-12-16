---
name: recall
description: 지난 결정(사실·결정 목록)과 사건, 작업 기록을 memory search로 찾아 원문을 읽는다. 작업을 시작할 때, 지난 결정이 필요할 때, 보고가 기존 결정과 충돌하는지 볼 때, 사용자가 /recall로 부를 때 쓴다.
---

지난 결정과 사건을 찾아 원문을 읽는다. 규칙은 knowledge/procedural/TaskRule.md의 "4.1 시작", 명령은 knowledge/procedural/VerificationTools.md의 "17. 기억 검색"이다.

1. knowledge/semantic/Facts.md가 있으면 `상태: 유효`인 항목을 모두 읽는다. 지금 유효한 결정과 선호다.
2. 찾을 것을 낱말 2~4개로 정한다. 작업 ID, 기능 이름, 파일 이름처럼 기록에 그대로 나올 말을 고른다.
3. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.6.6 projinit memory search "<낱말>"`로 찾는다. 결정만 필요하면 `--kind semantic`, 있었던 일이면 `--kind episodic`을 붙인다. 바뀌기 전 결정까지 보려면 `--all`을 붙인다.
4. 원하는 것이 없으면 같은 뜻의 다른 말(예: 비용과 유료, 반려와 거절)이나 더 짧은 말로 바꿔 다시 찾는다. 뜻이 같은 말은 검색이 대신 찾아 주지 않는다.
5. 결과에 나온 `<파일>:<줄>`을 열어 원문을 읽는다. 검색 결과의 한 줄만 보고 판단하지 않는다.
6. 찾은 것을 쓸 때는 ID(`S<n>`, `E<n>`, 작업 ID)와 문서 링크로 인용한다. 지금 하려는 일이 유효한 결정과 어긋나면 그대로 진행하지 않고 사용자에게 알리거나, 리드라면 결정 충돌로 반려한다.

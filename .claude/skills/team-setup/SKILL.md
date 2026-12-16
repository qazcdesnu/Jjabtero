---
name: team-setup
description: 리드·작업자 팀의 역할과 범위를 리드가 정해 바꾸고 사용자에게 알리며, 팀을 켜거나 끈다. 팀으로 일하기 시작할 때, 맡길 역할이 없거나 범위가 맞지 않을 때, 사용자가 팀 구성을 바꾸라고 할 때, 사용자가 /team-setup으로 부를 때 쓴다.
---

리드·작업자 팀의 구성을 리드가 정해 바꾼다. 사용자에게 묻지 않고 정한 뒤 알린다. 규칙은 knowledge/procedural/TeamRule.md의 "1. 구성"과 "2. 설정과 범위", "2.1 팀 구성 바꾸기"다.

1. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.6.6 projinit team`으로 지금 설정과 역할, 어느 역할에도 속하지 않는 파일 수를 본다. 팀은 Claude Code에서만 쓴다.
2. 구성을 정한다. 사용자가 구성을 지시했으면 그대로 따른다. 아니면 시스템 구조 문서(knowledge/semantic/Architecture.md)와 로드맵, 할 일을 읽고 리드가 정한다. 마일스톤을 시작할 때 그 마일스톤에서 쓸 역할을 시스템 구조의 모듈 목록으로 한 번에 정하고 칸 수가 모자라지 않은지 본다. 일하는 중의 변경은 맡길 역할이 없거나 범위가 맞지 않을 때만 한다.
   - 역할은 코드와 설계를 나누는 단위이고, 역할마다 쓰는 곳(`paths`, glob)을 정한다. 역할이 맡은 코드의 설계 문서(`knowledge/semantic/design/<이름>.md`)도 그 역할의 `paths`에 넣는다.
   - 동시에 일할 역할끼리는 쓰는 곳이 겹치지 않게 한다. 평가자(`evaluator`)는 늘 있으므로 역할로 만들지 않는다.
   - 어느 역할에도 속하지 않는 파일은 리드 범위에 넣거나(`uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.6.6 projinit team set --lead-paths <glob>…`, 기본값을 쓰던 경우 기본값의 glob도 함께 적는다) 역할 하나에 맡긴다.
3. 팀 스펙을 바꾼다. `projinit.toml`의 `[team]` 표를 직접 고치거나 명령을 쓴다. 역할은 `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.6.6 projinit team role add <이름> --paths <glob>… --description <설명> [--read <glob>…] [--slot worker-<k>]`, 지울 역할은 `team role remove <이름>`, 칸 수는 `team set --slots <수>`, 팀을 켜고 끄기는 `team on`, `team off`다. `.claude/`는 스펙에서 자동으로 다시 만들어지므로 손대지 않는다. 역할은 작업자 칸으로 띄우므로 바꾼 구성은 곧바로 쓸 수 있다.
4. 사용자에게 무엇을 왜 바꿨는지 한두 문장으로 알리고, 사건 기록에 `사용자에게 알림` 사건(`리드 → 사용자`)으로 적는다(`events` skill). 사용자 지시로 바꿨으면 `사용자 요청`으로 적는다. 답을 기다리지 않고 일을 이어 간다.
   - 팀을 처음 켠 것과 칸 수를 늘린 것은 Claude Code 세션을 다시 열어야 적용됨을 함께 알린다.
5. 바뀐 설정과 파일을 작업 ID로 커밋한다. 작업이 없으면 경량 이슈로 등록해 커밋한다.

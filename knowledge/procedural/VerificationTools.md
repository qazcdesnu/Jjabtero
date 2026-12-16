# 검증 도구

이 문서는 문서와 코드의 규칙 준수를 자동으로 검증하는 도구(ProjInit 검사기)가 무엇을 검사하고 어떻게 실행되는지 정한다. 검증하는 규칙은 [문서 작업 규칙](DocumentationRule.md), [포인터 규약](Traceability.md), [작업 관리 규칙](TaskRule.md), [자료 폴더 규칙](MaterialRule.md)과 이 문서의 [자동 실행](#9-일괄-실행과-자동-실행) 규칙이다. 검사기는 프로젝트에 복사하지 않고 버전을 고정해 실행하며, 그 버전과 경로는 [설정](#11-설정)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 1. 실행 방법

검사기는 `projinit` 명령이다. 프로젝트에서 이 명령을 어떻게 부르는지는 [설정](#11-설정)의 실행 명령이 정한다. 아래에서 `<projinit>`은 그 명령을 뜻한다.

```sh
<projinit> check                         # 모든 검사와 설정의 프로젝트 명령(테스트 등)을 한 번에 실행
<projinit> check --staged                # 스테이징한 내용의 스냅숏을 검사(프로젝트 명령 제외)
<projinit> check --hook stop             # Claude Code Stop hook이 실행
<projinit> check --hook stop --agent codex   # Codex Stop hook이 실행
<projinit> context                       # Claude Code와 Codex의 SessionStart hook이 실행
<projinit> check --hook pre-commit       # git pre-commit hook이 실행
<projinit> commit-msg <메시지 파일>       # git commit-msg hook이 실행
<projinit> commits --subject <PR 제목> --branch <브랜치>   # CI가 PR에서 실행
<projinit> pr-order --pr <번호> --open-prs <파일>         # CI가 PR에서 실행
```

- 문제가 없으면 종료 코드 0으로 끝나고 통과 요약을 출력한다.
- 문제가 있으면 문제마다 `<저장소 기준 경로>:<줄>: <메시지>` 형식으로 한 줄씩 출력하고 종료 코드 1로 끝난다.
- 모든 명령은 `--root <경로>`로 검사할 저장소 루트를 바꿀 수 있다. 기본값은 현재 디렉터리다.
- 설정 파일에 오류가 있으면 그것을 문제로 보고하고 종료 코드 1로 끝난다.

`check`가 실행하는 검사는 [3. 문서 링크 검사기](#3-문서-링크-검사기), [4. 포인터 검사기](#4-포인터-검사기), [6. 작업 관리 검사기](#6-작업-관리-검사기), [8. 강제 장치 검사기](#8-강제-장치-검사기), [10. 커밋 메시지 검사기](#10-커밋-메시지-검사기)의 이력 검사, [14. 템플릿 일치 검사기](#14-템플릿-일치-검사기), [15. 자료 폴더 검사기](#15-자료-폴더-검사기) 순서이며, 그 뒤에 [5. 테스트](#5-테스트)의 프로젝트 명령을 실행한다. 하나가 실패해도 나머지를 실행한다.

## 2. 공통 모듈

모든 검사기가 같은 방식으로 파일을 찾고 문서를 읽는다.

- **검사 대상 문서**: 진입 문서, 루트의 `README.md`(있으면), 지식 저장소 아래의 모든 `.md` 파일이다. 진입 문서는 고아 문서 판정에 넣지 않는다.
- **검사 대상 코드 파일**: 설정의 코드 루트 아래에서 [포인터 규약](Traceability.md#7-언어별-심볼-규칙)의 언어 표에 있는 확장자를 가진 파일이다. 없는 코드 루트는 건너뛴다.
- **자료 폴더**: 설정의 `paths.reference`, `paths.legacy`, `paths.private` 아래다. 문서도 코드 파일도 아니다.
- **링크**: 마크다운 링크 `[이름](대상)`이다. 링크 제목이 `"선택"`이면 [선택 링크](DocumentationRule.md#3-링크-규칙)다. 이미지 링크, 코드 블록과 인라인 코드 안의 링크, `http://`·`https://`·`mailto:`로 시작하는 외부 링크는 검사하지 않는다.
- **앵커**: 제목에서 [문서 작업 규칙](DocumentationRule.md#3-링크-규칙)의 규칙으로 만든다.

## 3. 문서 링크 검사기

[문서 작업 규칙](DocumentationRule.md)의 링크 규칙, 고아 문서 금지, 진입 문서 형식을 검사한다.

- 로컬 자료 폴더 안(폴더 자신 포함)을 가리키는 링크는 일반 링크든 선택 링크든, 대상이 있든 없든 문제로 보고한다.
- 링크 대상이 있으면 저장소 안 경로의 대소문자가 실제 이름과 같아야 한다. 코드 파일 링크(코드 포인터)도 여기서 본다.
- 문서의 링크 대상 파일이나 디렉터리가 있어야 한다. 선택 링크는 대상이 없으면 건너뛴다. 대상이 `.md` 문서이고 앵커가 있으면 그 문서에 앵커가 있어야 한다. 코드 파일 링크는 [포인터 검사기](#4-포인터-검사기)가 검사하되, 자료 폴더 안의 코드 파일 링크는 여기서 파일이 있는지만 본다.
- 진입 문서(`CLAUDE.md`, Codex를 켜면 `AGENTS.md`도)가 있고, 인덱스로 가는 링크가 있어야 한다.
- 진입 문서마다 [진입 문서 형식](DocumentationRule.md#7-진입-문서)을 지켜야 한다.
- 지식 저장소 아래의 모든 문서와 루트의 `README.md`(있으면)가 인덱스에서 링크를 따라 도달할 수 있어야 한다.
- 참고 자료 폴더(`reference/`)의 마크다운 문서는 자료 폴더 밖(프로젝트 문서와 코드)을 가리키는 링크만 본다. 대상이 있어야 하고 앵커가 맞아야 한다. 자료끼리의 링크는 밖에서 가져온 자료의 것일 수 있어 보지 않는다.

## 4. 포인터 검사기

[포인터 규약](Traceability.md)을 검사한다. 검사 항목은 [포인터 규약의 검증](Traceability.md#6-검증)에 있다.

- 코드 루트 밖의 코드 파일도 문서가 가리키면 분석한다. 자료 폴더 안의 코드 파일은 예외다.
- 검사는 [어긋났을 때의 우선순위](Traceability.md#9-어긋났을-때의-우선순위)대로 두 단계다. 1단계는 문서 → 코드 포인터, 코드 파일의 구문 오류, 목업 표시다. 1단계에 문서 → 코드 포인터 문제가 있으면 그것을 먼저 고치라고 알리고 2단계를 하지 않는다. 2단계는 코드 → 문서 포인터, 커버리지, 상호 참조, 포인터 확인이다.
- `@doc:` 경로의 대소문자가 실제 이름과 다르면 문제로 보고한다.
- 상호 참조 위반: 역방향이 없는 문서 → 코드 포인터는 대상 심볼의 위치에 달아야 할 `@doc:` 줄과 함께 보고한다. 받아 주는 문서 포인터가 없는 `@doc:`은 그 `@doc:`의 위치에, 문서에서 판단하라는 안내와 함께 보고한다.
- 포인터 확인은 git 저장소가 아니거나 커밋이 없으면 건너뛴다. 확인 줄은 [진행 중](../episodic/Ongoing.md) 문서에서 찾는다.
- 통과 요약에는 문서 → 코드, 코드 → 문서 포인터 수와 남은 [목업](Traceability.md#8-목업-표시) 수를 적는다. 남은 목업 수가 "문서가 요구하지만 아직 구현되지 않은 것"의 수다.

## 5. 테스트

프로젝트의 자동 테스트는 검사기가 아니라 프로젝트 자신의 명령으로 실행한다. 그 명령은 [설정](#11-설정)의 프로젝트 명령에 적고, `check`가 검사기들 다음에 차례로 실행한다. 개발 언어에 맞는 명령을 쓴다(예: `cargo test`, `npm test`, `uv run python -m unittest`).

- 명령은 루트에서 셸로 실행하며, 명령 문자열이 그 검사의 이름이 된다.
- 종료 코드가 0이 아니면 실패다.

## 6. 작업 관리 검사기

[작업 관리 규칙](TaskRule.md)을 작업 ID 기준으로 검사한다. 해석하는 문서 형식은 [작업 관리 규칙의 문서 형식](TaskRule.md#6-문서-형식)에 있다.

- 로드맵·이슈의 형식과 번호, ID 중복.
- 상태와 진행 중·완료 기록의 대응, 연결 작업, [경량 이슈](TaskRule.md#46-가벼운-작업-경로).
- 기록의 필수 필드·절, 날짜 형식, 완료 기록 순서, 진행 중 문서의 `없음` 규칙.
- [완료 보관](TaskRule.md#66-완료-보관)의 이름·위치·중복.
- [기록 보존](TaskRule.md#65-기록-보존-검사): git의 마지막 커밋과 비교한다. git 저장소가 아니면 건너뛴다.
- [사건 기록](TaskRule.md#610-사건-기록)의 형식·번호·위치와 덧붙이기만 했는지, 사용자 결정 줄의 사건 ID.
- [사실·결정 목록](TaskRule.md#611-사실결정-목록)의 형식·번호·근거·대체 관계와, 마지막 커밋에서 바뀐 것이 상태뿐인지.
- [blackboard](TeamRule.md#3-blackboard)가 있으면 그 형식, 맡긴 일의 작업 ID와 역할.
- 작업 관리 문서, 보관 문서, 사건 기록, 사실·결정 목록 본문에 나온 작업 ID가 모두 있는지.

## 7. 코드 분석 모듈

포인터 검사기는 코드 파일을 [tree-sitter](https://tree-sitter.github.io/)로 파싱한다. 그래서 개발 언어와 무관하게 같은 포인터 형식을 쓴다.

- 지원 언어와 언어별로 무엇을 심볼로 보는지는 [포인터 규약의 언어별 심볼 규칙](Traceability.md#7-언어별-심볼-규칙)에 있다.
- 언어별 문법은 검사기 패키지에 들어 있어서 실행할 때 내려받지 않는다.
- 구문 오류가 있는 파일은 첫 오류 위치에 `파싱 실패`를 보고하고 그 파일의 심볼은 없는 것으로 본다.

## 8. 강제 장치 검사기

[9. 일괄 실행과 자동 실행](#9-일괄-실행과-자동-실행)의 장치가 설치되어 있는지 검사한다. 장치가 빠지면 검사기가 자동으로 돌지 않는데, 그 사실을 아무도 모르게 되는 것을 막는다.

- 설정의 `agents`로 켠 에이전트의 hook만 검사한다.
- Claude Code: `.claude/settings.json`에 Stop 명령과 SessionStart 명령을 실행하는 command hook이 있어야 한다.
- Codex: `.codex/hooks.json`에 Codex Stop 명령과 Codex SessionStart 명령을 실행하는 command hook이 있어야 한다.
- `.githooks/pre-commit`, `.githooks/commit-msg`가 있고, 실행 권한이 있으며, 각 명령을 담고 있어야 한다.
- git 설정 `core.hooksPath`가 `.githooks`여야 한다. 이 설정은 저장소에 포함되지 않아 클론할 때마다 한 번 해 줘야 하므로, 빠뜨리면 이 검사가 알려 준다.

각 장치가 실행해야 하는 명령은 설정의 실행 명령 `<projinit>`으로 만든다.

| 장치 | 명령 |
| --- | --- |
| Stop hook | `cd "$CLAUDE_PROJECT_DIR" && <projinit> check --hook stop` |
| SessionStart hook | `cd "$CLAUDE_PROJECT_DIR" && <projinit> context` |
| Codex Stop hook | `cd "$(git rev-parse --show-toplevel)" && <projinit> check --hook stop --agent codex` |
| Codex SessionStart hook | `cd "$(git rev-parse --show-toplevel)" && <projinit> context` |
| pre-commit | `<projinit> check --hook pre-commit` |
| commit-msg | `<projinit> commit-msg "$1"` |

설정에서 실행 명령을 만들 수 없으면(실행 명령도, 출처와 버전도 없으면) 그것을 설정 파일의 문제로 보고한다.

## 9. 일괄 실행과 자동 실행

검사기를 작업자의 기억에 맡기지 않고 자동으로 실행한다. 장치는 다섯 가지(Codex를 쓰면 Codex의 Stop과 SessionStart hook이 더해진다)이며 서로 다른 구멍을 막는다.

| 장치 | 실행 시점 | 실패하면 |
| --- | --- | --- |
| Claude Code Stop hook | Claude가 턴을 끝내려 할 때 | 첫 시도에서는 턴 종료를 막고 실패 요약을 Claude에게 돌려준다. 이미 한 번 막힌 뒤의 종료(`stop_hook_active`)는 허용하고, 남은 실패를 사용자에게 경고로 보여 준다. |
| git pre-commit | 사람이든 Claude든 커밋하려 할 때 | 커밋을 거부한다. |
| Claude Code SessionStart hook | 세션이 시작될 때(새 세션, 재개, 지우기, 맥락 압축 뒤) | 검사가 아니라 [세션 시작 안내](#16-세션-시작-안내)를 맥락에 넣는다. 실패해도 세션을 막지 않는다. |
| git commit-msg | 커밋 메시지를 확정할 때 | [커밋 메시지 형식](CommitRule.md#3-메시지-형식)을 어기면 커밋을 거부한다. |
| [CI](#12-ci) | PR을 열거나 갱신할 때, `main`에 push될 때 | 검사가 실패한 PR은 병합하지 않는다([PR 규칙](PullRequestRule.md#4-병합)). |

- Stop hook이 두 번째 종료를 허용하는 이유: [코드 작업 규칙](CodeRule.md#1-문서-우선-작업-절차)상 작업 중에 사용자에게 질문하며 턴을 끝내야 할 때가 있기 때문이다. 이때 Claude는 실패를 고치거나, 남긴 이유를 사용자에게 보고해야 한다.
- Codex의 Stop hook도 같다. 막으면 실패 요약이 Codex에게 이어서 할 일로 돌아가고, 이미 한 번 이어 간 뒤(`stop_hook_active`)에는 경고와 함께 허용한다. Codex는 종료 코드 0일 때 표준 출력이 JSON이어야 하므로, `--agent codex`면 통과할 때 `{}`를 출력한다.
- Codex는 프로젝트의 `.codex/` hook을 사용자가 신뢰해야 실행한다. 처음 열 때 프로젝트를 신뢰하고 `/hooks`에서 hook을 신뢰한다. 갱신으로 hook 명령(버전)이 바뀌면 다시 신뢰해야 한다. 신뢰하지 않으면 Codex의 Stop hook은 돌지 않지만, git hook과 CI는 그대로 검사한다.
- Stop hook은 검사가 모두 통과하면 [자율 실행 기록](TaskRule.md#69-자율-실행-기록)을 본다. 지금 실행이 `진행`인데 범위 안에 끝나지 않은 태스크가 남았으면 남은 태스크를, 모두 끝났는데 기록을 옮기지 않았으면 마무리할 일을 알려 주며 한 번 막는다([자율 실행](TaskRule.md#411-자율-실행)). 두 번째 종료는 허용한다. 자율 실행 기록이 없거나 형식이 틀리면(작업 관리 검사기가 보고한다) 막지 않는다.
- 실패 요약에는 실패한 검사마다 이름과 출력의 마지막 40줄을 담는다.
- pre-commit은 스테이징한 내용이 아니라 작업 트리를 검사한다. 다만 팀의 작업자나 평가자가 일하는 중이면(`.git/projinit/team/running/`) 스테이징한 내용의 스냅숏을 검사한다(`check --staged`와 같다). 다른 작업자가 고치는 중인 파일 때문에 리드의 커밋이 막히지 않게 하기 위해서다([팀 규칙의 커밋과 검사](TeamRule.md#7-커밋과-검사)).
- 스냅숏 검사는 HEAD를 임시 git 작업 폴더(worktree)로 꺼내고 그 위에 스테이징한 내용을 올려 검사기를 돌린 뒤 작업 폴더를 지운다. 프로젝트 명령(`check.commands`)은 돌리지 않는다. 임시 작업 폴더에는 무시된 파일(가상 환경, 의존성)이 없기 때문이다.

## 10. 커밋 메시지 검사기

[커밋 규칙](CommitRule.md)의 메시지 형식과 [PR 규칙](PullRequestRule.md)의 브랜치 이름·PR 제목을 검사한다. 세 가지로 쓴다.

| 검사 | 명령 | 대상 | 작업 상태 확인 |
| --- | --- | --- | --- |
| 이력 검사 | `<projinit> check`에 포함 | 설정의 기준 커밋 이후의 병합이 아닌 모든 커밋 | ID 존재만 확인 |
| 커밋 시점 검사 | `<projinit> commit-msg <파일>` | 작성 중인 커밋 메시지 하나 | ID가 `[~]` 또는 `[x]`인지까지 확인 |
| PR 검사 | `<projinit> commits --subject <PR 제목> --branch <브랜치>` | PR 제목과 작업 브랜치 이름 | 제목은 시작 여부까지, 브랜치는 ID 존재만 확인 |

이력 검사에서 작업 상태를 확인하지 않는 이유는, 지금 문서의 상태가 그 커밋 당시의 상태와 다를 수 있기 때문이다. 작업 ID는 지워지지 않으므로 존재 여부는 지금 문서로 확인할 수 있다.

메시지 검사 항목:

- `#`으로 시작하는 줄(git 주석)은 무시한다. 빈 메시지는 문제다.
- `Merge `, `Revert `, `fixup! `, `squash! `로 시작하는 제목은 통과한다.
- 제목 형식(`<작업 ID>[, <작업 ID>…][(진행 중)]: <요약>`), 72자를 넘는 제목, 마침표로 끝나는 요약, 제목 다음 줄이 비어 있지 않음, 제목 안의 중복 ID, 로드맵·이슈에 없는 ID를 보고한다.
- PR 제목에 `(진행 중)`이 있으면 문제다.
- 브랜치 이름은 `<작업 ID 소문자>-<설명>`(설명은 영문 소문자·숫자를 `-`로 이음)이어야 하고, 그 작업 ID가 로드맵·이슈에 있어야 한다. 설정의 `workflow.host_branches` 패턴에 맞는 브랜치(실행 환경이 정한 브랜치)는 이름을 검사하지 않는다.
- [PR 단위](PullRequestRule.md#6-pr-단위)(설정의 `workflow.pr_unit`)가 `milestone`이면 태스크 브랜치 대신 마일스톤 브랜치 `<마일스톤 ID 소문자>-<설명>`을 쓰고, 그 마일스톤이 로드맵에 있어야 한다. 이슈 브랜치는 두 단위 모두에서 쓴다. `task`에서는 마일스톤 브랜치가 문제다. `milestone`에서 태스크 브랜치는 같은 마일스톤에 그 태스크보다 앞선 완료 태스크가 있을 때(마일스톤 중간에 단위를 바꿔 이어 쓰는 브랜치)만 허용하고, 그 밖에는 문제다.
- 마일스톤 브랜치와, `milestone`에서 이어 쓰는 태스크 브랜치의 PR 제목은 `<마일스톤 ID>: <요약>`이어야 하고, 그 ID가 브랜치의 마일스톤과 같아야 한다. 길이와 마침표 검사는 다른 제목과 같다.
- `workflow.host_branches`에 맞는 브랜치의 PR 제목은, PR 단위가 `milestone`이면 `<마일스톤 ID>: <요약>`(로드맵에 있는 마일스톤)이나 작업 ID 제목이고, `task`면 작업 ID 제목이다.

## 11. 설정

검사기 설정은 저장소 루트의 `projinit.toml`이다. 파일이 없거나 키가 빠지면 기본값을 쓴다.

```toml
[projinit]
version = "0.1.0"        # 이 프로젝트가 쓰는 ProjInit 버전 (git 태그 v0.1.0)
source = "git+https://github.com/qazcdesnu/ProjInit"   # 설치 출처
command = ""             # 실행 명령. 비우면 version과 source로 만든다
agents = ["claude"]      # 쓰는 코딩 에이전트: claude(Claude Code), codex(Codex)

[paths]
knowledge = "knowledge"  # 지식 저장소(문서 폴더)
entry = "CLAUDE.md"      # 진입 문서
code_roots = ["src", "tests"]   # 코드 루트
reference = "reference"  # 참고 자료 폴더
legacy = "legacy"        # 기존 프로젝트 폴더
private = "private"      # 로컬 자료 폴더 (git에서 뺀다)

[check]
commands = []            # check가 검사기 다음에 실행할 프로젝트 명령 (테스트 등)
commit_baseline = ""     # 커밋 이력 검사의 기준 커밋. 비우면 모든 커밋을 검사한다

[workflow]
pr_unit = "task"         # PR 단위: task(작업마다) 또는 milestone(마일스톤마다). PR 규칙 6절
questions = "now"        # 질문 시점: now(바로 물음) 또는 batch(PR 단위가 끝날 때 모아서 물음). 작업 관리 규칙 4.10
host_branches = ["claude/*"]   # 실행 환경이 정해 주는 작업 브랜치의 패턴. 이름 검사를 건너뛴다. PR 규칙 1절

[team]
enabled = false          # 리드·작업자 팀을 켠다. 팀 규칙
lead_paths = []          # 리드가 쓰는 곳(glob). 비우면 작업 관리 문서와 기록
shared_read = []         # 모든 작업자가 읽는 곳(glob). 비우면 진입 문서, 인덱스, 규칙, blackboard, 설정
evaluator_model = ""     # 평가자 모델. 비우면 리드와 같다
slots = 4                # 작업자 칸 수(worker-1 ~ worker-<slots>)

[team.roles.backend]     # 작업자 역할 하나. 이름은 영문 소문자·숫자·-
description = "API 서버와 그 테스트"
paths = ["src/api/**", "tests/api/**"]   # 쓰는 곳(glob). 비우면 안 된다
read = []                # 자기 범위 밖에서 더 읽을 곳(glob)
model = ""               # 비우면 리드와 같다. 리드가 작업자를 띄울 때 넘긴다
slot = "worker-1"        # 이 역할을 맡는 작업자 칸. 비우면 빈 칸을 차례로 받는다

[template]
repository = "git@github.com:me/my-project.git"   # 공통 문서의 빈 자리 repository에 들어갈 값
```

- `workflow.pr_unit`은 `task`나 `milestone`, `workflow.questions`는 `now`나 `batch`여야 한다. 다른 값은 설정 오류다. `workflow.host_branches`는 fnmatch 패턴 목록이고, 없으면 `["claude/*"]`이다.
- `[workflow]` 표는 손으로 고치지 않고 `<projinit> workflow`로 바꾼다([작업 방식 바꾸기](TaskRule.md#412-작업-방식-바꾸기)). 값 없이 실행하면 지금 값을 보여 주고, `--pr-unit <값>`, `--questions <값>`을 주면 그 줄만 바꾼다. 다른 줄과 주석은 그대로 둔다. PR 단위를 바꿀 때 지금 브랜치가 새 단위의 [브랜치 규칙](PullRequestRule.md#6-pr-단위)과 맞지 않는 작업 브랜치면 거부한다. 마일스톤 중간의 태스크 브랜치는 `milestone`의 브랜치 규칙에 맞으므로 바꿀 수 있다.
- `[team]` 표는 팀 스펙의 정본이다. 리드가 직접 고치거나 `<projinit> team`으로 바꾸며, 편집 도구로 고치면 hook이 역할 정의를 다시 만든다([팀 규칙](TeamRule.md#2-설정과-범위)). 값 없이 실행하면 설정과 칸마다 배정된 역할, 어느 역할에도 속하지 않는 추적 파일 수를 보여 준다. `team role add <이름> --paths <glob>… [--description <설명>] [--read <glob>…] [--model <모델>] [--slot worker-<k>]`은 역할을 더하거나 바꾸고(칸을 주지 않은 새 역할은 빈 칸을 받는다), `team role remove <이름>`은 지운다. `team set [--lead-paths <glob>…] [--shared-read <glob>…] [--evaluator-model <모델>] [--slots <수>]`은 리드 쓰기 범위, 공통 읽기, 평가자 모델, 칸 수를 바꾸며, 목록을 비워 주면 기본값으로 돌아간다. `team on`, `team off`는 팀을 켜고 끈 뒤 공통 파일을 다시 만든다. 처음 초기화할 때는 `init --team`으로 켠다. 바꿀 때는 `[team]` 표와 그 아래 역할 표를 다시 쓰고 다른 표는 그대로 둔다.
- 팀 설정 오류: `team.enabled`가 참·거짓이 아님, 팀을 켰는데 `agents`에 `claude`가 없음, 역할 이름 형식이 틀림, 역할 이름이 평가자나 칸의 이름(`evaluator`, `worker-<숫자>`)임, 역할의 `paths`가 비었음, 역할 표에 모르는 키가 있음, `slots`가 1 이상의 정수가 아님, 역할의 `slot`이 칸 이름이 아니거나 칸 수를 넘거나 다른 역할과 겹침, 역할이 칸보다 많음.
- `[template]` 표의 값은 공통 규칙 문서의 빈 자리(`{{이름}}`)를 채운다. 키는 자유롭게 쓰되 값은 문자열이어야 한다.
- 실행 명령 `<projinit>`은 `projinit.command`다. 비어 있으면 `uvx --from <source>@v<version> projinit`이다.
- 인덱스는 지식 저장소의 `index.md`이고, 다른 문서는 메모리 종류 폴더에 있다([문서 작업 규칙의 문서 위치](DocumentationRule.md#21-문서-위치)). 문서 이름과 그 폴더는 공통 규칙이 정하므로 설정하지 않는다.
- 옛 키 `paths.docs`는 설정 오류다. `upgrade`가 `docs/` 구조를 지식 저장소로 옮기며 키를 바꾼다.
- 설정 파일이 TOML로 읽히지 않거나, 모르는 표나 키가 있거나, 값의 형이 틀리면 설정 오류다. 오타로 설정이 조용히 무시되지 않게 하기 위해서다. 설정 오류는 `projinit.toml:<줄>: 설정 오류: <메시지>`로 보고한다.

## 12. CI

`.github/workflows/verify.yml`은 GitHub Actions에서 검증을 실행한다. [PR 규칙](PullRequestRule.md#5-ci)이 이 CI를 쓴다.

- 실행 시점: PR이 열리거나 갱신될 때, `main`에 push될 때.
- 커밋 이력 검사가 기준 커밋까지 볼 수 있도록 전체 이력을 받는다(`fetch-depth: 0`).
- uv를 설치한 뒤 `git config core.hooksPath .githooks`를 실행하고 `<projinit> check`를 실행한다. CI의 저장소 사본에는 이 git 설정이 없어서, 이 단계가 없으면 [강제 장치 검사기](#8-강제-장치-검사기)가 실패한다.
- PR에서는 PR 제목과 브랜치 이름을 [커밋 메시지 검사기](#10-커밋-메시지-검사기)의 PR 검사로, 앞선 열린 PR 포함 여부를 [PR 순서 검사기](#13-pr-순서-검사기)로 확인한다. 열린 PR 목록은 GitHub CLI(`gh pr list`)와 워크플로의 `GITHUB_TOKEN`으로 받는다.
- CI는 Linux에서 돈다. 파일 이름의 대소문자를 구분한다. 대소문자만 다른 링크와 `@doc:` 경로는 로컬 검사도 실제 이름과 비교해 잡는다.

PR 본문 템플릿은 `.github/pull_request_template.md`다.

## 13. PR 순서 검사기

[PR 규칙](PullRequestRule.md#4-병합)의 "PR 번호 순서대로 병합하면 충돌이 없다"를 지키기 위해, 검사하는 PR이 번호가 앞선 열린 PR의 커밋을 모두 포함하는지 확인한다. CI의 PR 실행에서만 쓴다.

```sh
gh pr list --state open --json number,headRefName,headRefOid > open-prs.json
<projinit> pr-order --pr <PR 번호> --open-prs open-prs.json
```

- 열린 PR 중 번호가 검사하는 PR보다 작고, 그 PR의 마지막 커밋이 `HEAD`의 조상이 아닌 PR을 보고한다. 커밋이 저장소에 없어도 포함하지 않은 것으로 본다.
- 문제는 `PR #<검사하는 번호>:1: PR #<번호> (<브랜치>)를 포함하지 않음`으로 출력한다.

## 14. 템플릿 일치 검사기

공통 규칙 문서와 강제 장치 파일(공통 파일)은 설정의 `version`에 해당하는 ProjInit 템플릿에서 만든 것이다. 문서와 검사기는 한 쌍이므로 둘이 어긋나지 않는지 검사한다.

- **템플릿 일치**: 공통 파일(에이전트와 무관한 파일과, 설정의 `agents`로 켠 에이전트의 파일)마다, 실행 중인 검사기의 템플릿을 설정 값으로 채운 결과와 내용이 같아야 한다. 공통 파일을 손으로 고쳤거나, 설정의 버전만 올린 경우에 걸린다. 공통 규칙을 바꾸려면 ProjInit의 템플릿을 고치고 `<projinit> init --refresh-common`으로 다시 만든다. 빈 자리에 넣을 값이 설정에 없으면 그것을 문제로 보고한다.
- **skill 형식**: [절차 skill](TaskRule.md#416-절차-skill)마다 frontmatter의 `name`이 폴더 이름과 같고 `description`이 있어야 한다. 두 에이전트를 모두 쓰면 Claude Code skill마다 같은 이름의 Codex skill이 있고 frontmatter 뒤 본문이 같아야 한다. 팀 skill은 Claude Code에만 있어 짝을 보지 않는다.
- **팀 역할 정의**: 팀을 켜면 평가자와 작업자 칸마다(`.claude/agents/evaluator.md`, `worker-1.md` ~ `worker-<slots>.md`) 설정에서 만든 내용과 같아야 한다. projinit이 만든 역할 정의(본문 첫 줄의 표시)가 지금 설정에 없는 것이면 문제다. 팀 스펙을 바꾸면 `<projinit> team`이나 리드의 편집 뒤 hook이 다시 만든다.
- **버전 일치**: 실행 중인 검사기의 버전이 설정의 `version`과 같아야 한다. 설정에 실행 명령(`projinit.command`)이 지정되어 있으면 버전을 고정하지 않는 것으로 보고 건너뛴다.

## 15. 자료 폴더 검사기

[자료 폴더 규칙](MaterialRule.md)을 검사한다. 자료 폴더가 없으면 건너뛴다.

- **목록**: `legacy/`에 파일이 있으면 목록 문서 `knowledge/semantic/Legacy.md`가 있어야 한다. 폴더의 모든 파일이 목록 문서의 링크로 덮여야 한다. `reference/`는 목록을 검사하지 않는다([자료 폴더 규칙의 목록 문서](MaterialRule.md#2-목록-문서)). 파일 자신이나 그 파일을 담은 자료 폴더 안의 폴더를 링크하면 덮인 것이다. 목록 문서는 자료 폴더 규칙과 인덱스가 선택 링크로 가리킨다. 목록 문서가 인덱스에서 도달할 수 있는지는 [문서 링크 검사기](#3-문서-링크-검사기)의 고아 문서 검사가 본다.
- **아카이브 불변**: `HEAD`에 커밋된 `legacy/<이름>/` 폴더 안에서, 작업 트리와 스테이징의 변경(고침, 지움, 옮김, 새 파일)을 문제로 보고한다. git 저장소가 아니거나 커밋이 없으면 건너뛴다. 새 기존 프로젝트를 새 하위 폴더로 넣는 것은 허용한다.
- **로컬 자료**: `private/`에 파일이 있으면, 그 파일들이 git에서 빠져 있어야(`.gitignore`, 초기화와 갱신이 넣는 줄을 지웠을 때 걸린다) 하고 추적되거나 스테이징되어 있지 않아야 한다. git 저장소가 아니면 건너뛴다.
- **중첩 저장소 금지**: `legacy/` 아래에 `.git`이 있으면 문제로 보고한다.

## 16. 세션 시작 안내

`<projinit> context`는 검사가 아니라, Claude Code SessionStart hook이 에이전트의 맥락에 넣을 안내를 출력한다([자료 폴더 규칙의 세션 시작 안내](MaterialRule.md#6-세션-시작-안내)). 또 git 설정 `core.hooksPath`가 비어 있고 `.githooks/`가 있으면 `.githooks`로 설정하고 그렇게 했다고 출력한다. 클라우드 세션처럼 저장소를 새로 클론해 시작하면 이 설정이 없어 git hook이 돌지 않기 때문이다. 다른 값이 이미 있으면 바꾸지 않는다.

- `reference/`와 `private/`에 파일이 없으면 아무것도 출력하지 않는다.
- `private/`에 파일이 있으면 로컬 자료의 수와 경로, 그리고 커밋하지 않고 링크하지 않으며 공개해도 되는 결정만 문서에 옮긴다는 주의를 출력한다.
- `reference/`에 파일이 있으면 자료 수와 함께, 작업을 시작할 때 관련 자료를 찾아 읽으라는 안내를 출력한다. 이어서 목록 문서 `Reference.md`가 있으면 그 목록 항목을, 목록이 덮지 않는 자료의 경로를 출력한다. 항목과 경로는 각각 100개까지 출력하고 나머지는 개수만 적는다.
- 설정 오류가 있거나 문서를 읽지 못해도 종료 코드 0으로 끝난다. 세션을 막지 않기 위해서다.


## 17. 기억 검색

`<projinit> memory search "<검색어>"`는 검사가 아니라, 에이전트가 지난 결정과 사건을 찾는 명령이다. 찾는 절차는 [`recall` skill](TaskRule.md#416-절차-skill)이다.

```sh
<projinit> memory search "<검색어>" [--kind semantic|episodic] [--limit 10] [--all]
```

- 찾는 곳: semantic은 [사실·결정 목록](TaskRule.md#611-사실결정-목록)의 항목과 semantic 폴더 문서의 `##` 절, episodic은 사건 기록의 사건과 진행 중·완료·보관 기록의 `###` 절, 그 밖의 episodic 문서의 `##` 절이다. 규칙(procedural)과 계획(prospective)은 직접 읽는다.
- 검색어는 띄어쓰기로 나눈 낱말이며, 낱말마다 그 말로 시작하는 말을 찾는다(`색인`은 `색인은`도 찾는다). 낱말 가운데 하나라도 맞으면 결과에 들고, 많이 맞는 단위가 위에 온다. 뜻이 같은 다른 말은 찾지 않으므로 검색어를 바꿔 여러 번 찾는다.
- 대체된 사실 항목은 `--all`일 때만 나온다.
- 결과는 단위마다 `<파일>:<줄> <ID> [<종류>] <날짜>`와 맞은 부분 한 줄이다. 결과를 근거로 쓸 때는 그 줄을 열어 원문을 읽는다.
- 색인 파일을 저장하지 않고 검색할 때마다 문서에서 새로 만든다. 따로 설치할 것이 없다.

## 18. 팀 hook

리드·작업자 팀을 켜면 `.claude/settings.json`에 PreToolUse, PostToolUse, SubagentStart, SubagentStop hook이 더해지고 아래 명령을 부른다([팀 규칙](TeamRule.md)). 이 hook은 템플릿에 설정에 따라 더해지는 것이므로 템플릿 일치 검사가 함께 본다. 입력은 hook의 JSON이다. 팀이 꺼져 있거나, 입력의 `agent_type`이 비었거나 역할·평가자가 아니면 아무것도 하지 않고 종료 코드 0으로 끝난다.

- `<projinit> team-board`: SubagentStart와 PostToolUse에서 부른다. blackboard 내용이 그 에이전트가 마지막으로 받은 것과 다르면(시작할 때는 늘) blackboard 전문을 그 에이전트의 맥락에 넣는다. 받은 내용의 해시는 git 폴더 안(`.git/projinit/team/seen/<agent_id>`)에 두어 커밋되지 않는다. blackboard가 없으면 넣지 않는다. 작업자 칸에는 시작할 때 그 칸에 배정된 역할과 범위를 함께 넣는다. 리드가 편집 도구로 `projinit.toml`을 고치면 공통 파일과 역할 정의를 스펙에 맞게 다시 만든다.
- `<projinit> team-guard`: PreToolUse에서 부른다. [팀 규칙의 범위](TeamRule.md#2-설정과-범위)를 강제한다. 리드는 Edit·Write·NotebookEdit을 리드 쓰기 범위 안에서만 한다. 작업자(칸 `worker-<k>`, 스펙에서 칸에 배정된 역할로 본다)는 Read·Grep·Glob을 공통 읽기와 자기 범위 안에서만, Edit·Write·NotebookEdit을 자기 `paths` 안에서만 하고, 평가자는 `private/`을 빼고 무엇이든 읽되 쓰지 못한다. 작업자와 평가자의 git 쓰기 명령(`commit`, `push`, `checkout`, `switch`, `reset`, `rebase`, `merge`, `stash`, `add`)을 막는다. 역할이 배정되지 않은 칸과 칸·평가자가 아닌 서브에이전트는 쓰지 못한다. 막으면 종료 코드 2와 이유를 낸다. 경로가 없는 Grep·Glob은 프로젝트 루트 전체로 본다.
- `<projinit> team-report`: SubagentStart와 SubagentStop에서 부른다. 시작할 때는 그 작업자나 평가자를 일하는 중으로 적는다(git 폴더 안 `.git/projinit/team/running/<agent_id>`). 끝날 때는 마지막 응답을 검사해 틀리면 종료 코드 2로 막고 이유를 돌려준다. 작업자는 [보고](TeamRule.md#4-보고)의 여섯 필드, `결과` 값, blackboard에 그 역할로 맡긴 작업 ID, 바꾼 파일이 자기 `paths` 안이고 실제로 바뀌었는지, `완료`인데 검사가 비었는지를 본다. 평가자는 [평가](TeamRule.md#5-평가)의 여섯 필드(`올릴 결정`은 넣지 않아도 된다), `판정` 값, 작업자가 역할인지, 반려 권고면 반려 기준과 고칠 점을 본다. 통과하거나 `stop_hook_active`면 일하는 중 표시를 지운다.
- 일하는 작업자나 평가자가 있으면(한 시간 넘게 바뀌지 않은 표시는 빼고) 리드의 Stop 검사는 검사를 건너뛰고 통과한다.


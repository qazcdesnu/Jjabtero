# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## I39 v1.0.0 릴리스

- 시작일: 2026-12-15
- 근거 문서: [릴리스 규칙](Release.md)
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
- 2026-12-15: 태그와 GitHub 릴리스는 병합된 `main` 커밋에 달아야 하므로 이 PR 밖에서, 병합 뒤 [릴리스 규칙의 절차](Release.md#3-릴리스-절차) 4단계로 만든다.

### 결정 사항
- 버전 규칙은 마일스톤이 닫히면 부 번호, 이슈·핫픽스는 수 번호를 올린다([릴리스 규칙](Release.md#1-버전-번호)). 마일스톤마다 눈에 띄는 기능이 생기기 때문이다.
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

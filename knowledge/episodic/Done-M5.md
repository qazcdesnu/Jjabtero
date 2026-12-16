# 완료 보관 M5 서재 통계·시각화

이 문서는 닫힌 마일스톤 M5(서재 통계·시각화)의 완료 기록과, 그때 완료 문서에 있던 이슈의 완료 기록을 보관한다. 최신 기록이 맨 위에 온다. 진행 중인 마일스톤의 기록은 [완료](Done.md)에 있다.

## M5-T5 통계 화면과 차트를 눌러 서재 거르기

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [서재 통계 설계](../semantic/design/LibraryStats.md#5-화면)
- 참고 자료: 없음

### 계획
- 왼쪽 메뉴에 "통계" 화면을 더해 통계 API의 항목을 숫자 칸, 막대 차트, 표로 보여 주고, 차트를 누르면 그 조건으로 서재를 거른다.

### 진행 기록
- 2026-12-11: M5-T4(PR #83) 브랜치에서 작업 브랜치를 만들었다. 설계 5절에 상태·차트 설정 모듈, 막대 모양, 누를 수 없는 막대를 적었다.
- 2026-12-11: `fetchStats`와 응답 형, `statsState`(`createStatsState`, `statClickFilter`), `statsOption`(`barOption`, `chartHeight`, `STATS_PALETTE`), `StatsBar`, `StatsView`를 만들고 왼쪽 메뉴, 넓은 화면 배치, 왼쪽 태그 누르기에 통계 화면을 더했다.
- 2026-12-11: 시험용 서버에서 밝은·어두운 화면을 확인하고, 표의 논문을 누르면 서재 상세가 열리고, "다 읽음" 칸과 항목 종류의 "책" 막대를 누르면 서재가 걸러지며, 왼쪽 태그를 누르면 통계 화면에 머물러 다시 세는 것을 확인했다. 인용 데이터가 있어도 서재 논문끼리 인용이 없으면 "인용 데이터를 가져오면 보입니다"가 틀린 안내라서 표마다 빈 안내를 따로 두었다.
- 2026-12-11: M5의 마지막 태스크라 M5 기록을 `docs/Done-M5.md`로 보관했다.

### 결정 사항
- 세부 학문 막대는 학문별 색 대신 한 가지 색과 "세부 학문 (학문)" 이름을 쓴다. 학문이 26개라 색을 고정할 수 없고, 거를 때 색이 바뀌면 안 되기 때문이다.
- 막대에 숫자를 적지 않고 마우스를 올리면 보인다. 차트가 많아 숫자를 모두 적으면 읽기 어렵기 때문이다.

### 변경 파일
- `docs/Roadmap.md`
- `docs/Ongoing.md`
- `docs/design/LibraryStats.md`
- `docs/design/UiLayout.md`
- `docs/Done.md`
- `docs/Done-M5.md`
- `frontend/src/api.ts`
- `frontend/src/statsState.ts`
- `frontend/src/statsState.test.ts`
- `frontend/src/statsOption.ts`
- `frontend/src/statsOption.test.ts`
- `frontend/src/StatsBar.vue`
- `frontend/src/StatsView.vue`
- `frontend/src/navigation.ts`
- `frontend/src/Sidebar.vue`
- `frontend/src/App.vue`

### 결과
- 왼쪽 메뉴의 "통계" 화면에서 요약 숫자, 출판 연도·담은 달·다 읽은 달, 항목 종류, 태그, 세부 학문, 저자, 게재처 막대 차트와 많이 인용된 논문 두 표를 본다. 태그로 거를 수 있고, 막대와 숫자 칸을 누르면 그 조건으로 서재가 걸러진다. M5가 끝났다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과(통계 화면은 따로 나뉜 `StatsView` 조각).
- 브라우저(시험용 서버 8010, 밝은·어두운 화면): 위 진행 기록의 누르기 네 가지. 콘솔 오류 없음.

## M5-T4 통계 API

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [서재 통계 설계](../semantic/design/LibraryStats.md#4-api)
- 참고 자료: 없음

### 계획
- `GET /api/stats`가 2절의 모든 항목을 태그로 걸러 한 번에 돌려주게 한다. 응답 모양, 순서, 시간대를 설계에 정한다.

### 진행 기록
- 2026-12-11: M5-T3(PR #82) 브랜치에서 작업 브랜치를 만들었다.
- 2026-12-11: 서재 논문 자신의 OpenAlex 피인용 수가 인용 캐시에 없음을 알았다(`works`에는 다른 논문의 참고문헌·피인용으로 나온 경우에만 있다). 인용을 가져오는 같은 요청에 `cited_by_count`를 더해 `fetches`에 두고 캐시 버전을 4로 올리기로 설계에 적었다.
- 2026-12-11: 달별 항목은 사용자의 시간대로 나눠야 하므로 `offset`(분) 매개변수를 더하기로 했다.
- 2026-12-11: 인용 캐시에 `cited_by_count`를 더하고 버전 4로 올렸다. 옛 버전 올리기는 `fetches`에 없는 열을 모두 더하게 일반화했다(`_upgrade_old`). 캐시 파일이 있을 때만 여는 `CitationSync.existing_store`를 두어 학문 찾기와 통계가 함께 쓴다.
- 2026-12-11: `stats` 모듈(`StatItem`, `TopPaper`, `LibraryStats`, `months`, `compute_stats`, `library_citation_counts`, `GET /api/stats`)과 테스트를 더했다. 서재 안 인용은 `build_graph`로 그린 인용 선을 센다.
- 2026-12-11: 시험용 서버에서 캐시가 버전 3에서 4로 올라가 다시 가져온 뒤, 통계 API가 실제 OpenAlex 피인용 수(Attention Is All You Need 131663, Category Theory for the Sciences 371)와 세부 학문, 주제 모름 2편을 돌려주는 것을 확인했다.

### 결정 사항
- 캐시 버전 3(M5-T3)이 아직 병합되지 않았지만 따로 병합될 수 있으므로, 버전을 4로 올리고 2·3 파일 모두 열을 더해 다시 가져오게 한다.
- 서재 안 인용은 인용 그래프와 같은 함수로 센다. 그래프의 선과 통계의 수가 어긋나지 않게 하기 위해서다.
- 항목 종류의 한국어 이름은 화면에 있으므로 API는 값 그대로 돌려준다.
- 달별 항목은 빈 달을 0으로 채운다. 차트에서 시간 간격이 그대로 보이게 하기 위해서다.

### 변경 파일
- `docs/Roadmap.md`
- `docs/Ongoing.md`
- `docs/design/LibraryStats.md`
- `docs/design/Citations.md`
- `docs/Done.md`
- `src/jjabtero/citations.py`
- `src/jjabtero/citation_graph.py`
- `src/jjabtero/stats.py`
- `src/jjabtero/app.py`
- `tests/test_stats.py`
- `tests/test_citations.py`

### 결과
- `GET /api/stats`가 요약, 출판 연도, 담은 시기, 다 읽은 시기, 항목 종류, 태그, 세부 학문, 저자, 게재처, 서재 안에서 많이 인용된 논문, 전체 피인용이 많은 논문을 태그로 걸러 한 번에 돌려준다. 서재 논문의 OpenAlex 피인용 수가 인용 캐시에 쌓인다(버전 4).

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- 시험용 서버(8010, 실제 OpenAlex): `GET /api/stats?offset=540` 응답 확인. 화면은 M5-T5에서 만든다.

## M5-T3 OpenAlex 학문·세부 학문 가져오기와 세부 학문 필터

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [서재 통계 설계](../semantic/design/LibraryStats.md#32-openalex-학문세부-학문)
- 참고 자료: 없음

### 계획
- 인용을 가져오는 OpenAlex 요청에 `primary_topic`을 더해 학문·세부 학문을 인용 캐시에 두고(캐시 버전 3), 논문 응답·상세·서재 필터에서 쓴다.

### 진행 기록
- 2026-12-11: M5-T2(PR #81) 브랜치에서 작업 브랜치를 만들었다.
- 2026-12-11: 설계는 캐시 버전을 올려 표를 모두 지우게 했으나, 그러면 다시 가져오는 동안 그래프와 인용 목록이 빈다. 버전 2 파일은 열을 더하고 다시 가져오게 바꿨다. 또 읽기 상태나 태그를 바꾼 응답이 목록의 논문을 바꾸므로, 목록만이 아니라 모든 논문 응답에 학문을 넣기로 설계에 적었다. 필터 줄에 세부 학문 고르는 칸도 더했다.
- 2026-12-11: `Topic`, `topic_of`, 캐시 버전 3과 버전 2 올리기, `CitationStore.topics`, 논문 응답의 `field`·`subfield`(`paper_out`, `papers_out`), 상세의 "분야", 서재 필터의 `subfields`와 "세부 학문" 고르는 칸을 더했다.
- 2026-12-11: 응답마다 인용 캐시를 열면, 서버가 막 켜졌을 때 드라이브에서 캐시를 받기 전에 빈 캐시 파일이 생겨 받기를 건너뛸 수 있음을 알았다. 학문을 찾을 때는 파일이 없으면 만들지 않게 했다(`CitationSync.topics`). 인용 상태 API(`CitationSync.status`)에도 같은 문제가 이미 있어 이슈 I37로 등록했다.
- 2026-12-11: 시험용 서버(버전 2 인용 캐시)에서 캐시가 버전 3으로 올라가는 것을 확인했다. DOI가 있는 두 항목을 더하자 실제 OpenAlex에서 "Computer Science › Artificial Intelligence"(Attention Is All You Need)와 "Computer Science › Software"(Category Theory for the Sciences)가 붙었고, 세부 학문 칸에서 Software를 고르면 1편만 남았다.

### 결정 사항
- 버전 2 캐시는 지우지 않고 열을 더한 뒤 모든 서재 논문을 다시 가져오게 한다. 다시 가져오는 동안에도 그래프가 보이게 하기 위해서다.
- 세부 학문 거르기와 화면 표시는 이름으로 한다. OpenAlex 세부 학문 이름은 겹치지 않고, 화면에 ID가 필요 없기 때문이다. ID는 통계 API를 위해 캐시에 둔다.
- 학문은 서재 데이터베이스가 아니라 인용 캐시에만 두고, 논문 응답을 만들 때 찾아 넣는다. 서재 스키마를 바꾸지 않고, 캐시를 다시 받으면 함께 고쳐지게 하기 위해서다.
- 인용 상태 API의 같은 문제(I37)는 이 작업에서 고치지 않는다. 범위가 다르고, 갱신 스레드가 시작하자마자 받기를 하므로 드물기 때문이다.

### 변경 파일
- `docs/Roadmap.md`
- `docs/Ongoing.md`
- `docs/design/LibraryStats.md`
- `docs/design/Citations.md`
- `docs/design/LibraryFilter.md`
- `docs/Issue.md`
- `docs/Done.md`
- `src/jjabtero/citations.py`
- `src/jjabtero/papers_api.py`
- `src/jjabtero/tags.py`
- `frontend/src/api.ts`
- `frontend/src/libraryFilter.ts`
- `frontend/src/libraryFilter.test.ts`
- `frontend/src/libraryState.test.ts`
- `frontend/src/LibraryView.vue`
- `frontend/src/PaperDetail.vue`
- `tests/test_citations.py`

### 결과
- 인용을 가져올 때 OpenAlex 학문·세부 학문이 인용 캐시에 쌓이고, 모든 논문 응답과 상세의 "분야"에 보인다. 서재 필터 줄의 "세부 학문"으로 거를 수 있다. 버전 2 캐시는 지우지 않고 다시 가져온다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과.
- 브라우저(시험용 서버 8010, 실제 OpenAlex): 상세 "분야", 세부 학문 고르는 칸의 두 항목, 고른 뒤 "전체 4편 중 1편". 콘솔 오류 없음.

## M5-T2 다 읽은 시각 기록(마이그레이션 0009, 상세 표시)

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [서재 통계 설계](../semantic/design/LibraryStats.md#31-다-읽은-시각)
- 참고 자료: 없음

### 계획
- 설계 3.1대로 `papers.read_at`을 더하는 마이그레이션 0009, `update_reading`의 시각 넣기·비우기, 논문 응답의 `read_at`, 상세의 "다 읽은 날"을 만든다.
- 드라이브 자동 합치기에서 `read_at`이 읽기 상태와 어긋나지 않는지 테스트로 확인한다.

### 진행 기록
- 2026-12-11: 사용자가 추천대로 M5를 진행하라고 했다. `main`에서 작업 브랜치를 만들었다.
- 2026-12-11: 설계는 드라이브 합치기가 `papers` 행을 통째로 고른다고 적었으나, 실제로는 칸 단위로 합친다([구글 드라이브 동기화 설계](../semantic/design/DriveSync.md#10-자동-합치기)). 한쪽이 "다 읽음"으로, 다른 쪽이 더 늦게 "읽는 중"으로 바꾸면 상태는 "읽는 중", `read_at`은 다 읽은 시각이 남아 어긋날 수 있다.
- 2026-12-11: 설계 문서 3.1을 칸 단위 합치기에 맞게 고치고, 스키마 변경 목록과 읽기 상태 설계에 다 읽은 시각을 적었다. `Paper.read_at`과 `Paper.finished_at`, 마이그레이션 0009, `update_reading`의 시각 넣기·비우기, `PaperOut.read_at`, 상세의 "다 읽은 날"을 더했다.
- 2026-12-11: 테스트를 더하자 0008 마이그레이션 테스트가 실패했다. 0009를 되돌릴 때 batch 모드가 `papers`를 다시 만들며 지워, 외래 키 연쇄 삭제로 PDF 판이 지워졌다. 되돌리기는 SQLite의 `ALTER TABLE … DROP COLUMN`을 그대로 쓰게 고쳤다.
- 2026-12-11: 검사를 모두 통과시키고, 시험용 서버에서 상세의 "다 읽은 날"이 다 읽음으로 바꾸면 보이고 새로고침 뒤에도 남으며 읽는 중으로 바꾸면 사라지는 것을 확인했다.

### 결정 사항
- `read_at`은 읽기 상태가 `read`일 때만 뜻이 있다고 본다. 응답과 통계는 상태가 `read`가 아니면 `read_at`을 비운 것으로 다룬다. 합치기 모듈에 논문 표만의 예외 규칙을 넣지 않기 위해서다.
- 0009 되돌리기는 batch 모드를 쓰지 않는다. `papers`를 다시 만들면 자식 행이 지워지기 때문이다. SQLite 3.35 이상이 필요하다(로컬 3.53).
- "다 읽은 날"은 상세의 읽기 상태 단추 바로 아래에 작게 보여 준다. 아래 목록의 "읽은 날"(리더에서 마지막으로 연 시각)과 구분하기 위해서다.

### 변경 파일
- `docs/Roadmap.md`
- `docs/Ongoing.md`
- `docs/design/LibraryStats.md`
- `docs/design/Library.md`
- `docs/design/ReadingStatus.md`
- `src/jjabtero/models.py`
- `src/jjabtero/migrations/versions/0009_read_at.py`
- `src/jjabtero/library.py`
- `src/jjabtero/papers_api.py`
- `frontend/src/api.ts`
- `frontend/src/PaperDetail.vue`
- `tests/test_library.py`
- `tests/test_db.py`
- `tests/test_drive_merge.py`
- `tests/test_papers_api.py`
- `docs/Done.md`

### 결과
- 논문을 다 읽음으로 바꾸면 그 시각이 `read_at`에 남고, 상세의 읽기 상태 아래에 "다 읽은 날"로 보인다. 다른 상태로 바꾸면 지워지고, 이미 다 읽은 논문은 시각이 비어 있다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과.
- 브라우저(시험용 서버 8010, 0008 서재를 0009로 올림): 다 읽음으로 바꾸면 "다 읽은 날 2026-12-11 10:40"이 보이고 새로고침 뒤에도 남으며, 읽는 중으로 바꾸면 사라짐. 콘솔 오류 없음.

## M5-T1 통계·시각화 항목 결정과 태스크 계획

- 시작일: 2026-11-18
- 완료일: 2026-11-18
- 근거 문서: [서재 통계 설계](../semantic/design/LibraryStats.md)
- 참고 자료: 없음

### 계획
- 통계·시각화에서 정할 것을 사용자에게 정리해 묻고, 정한 대로 항목·데이터·API·화면을 설계한다.
- 로드맵에 M5의 나머지 태스크를 더한다.

### 진행 기록
- 2026-11-17: 사용자가 M5-T1에서 무엇을 정해야 하는지 물었다. 항목, 주제 출처, 다 읽은 시각 기록, 화면 위치, 태그 거르기, 누르면 거르기의 여섯 가지와 권장안을 알렸다.
- 2026-11-18: 사용자가 OpenAlex 주제가 얼마나 잘 붙는지 확인하라고 했다. 로컬 서재 17편과 인용 캐시 670편을 OpenAlex에서 읽기만 해 확인했다. 모두 대표 주제가 있었으나, 주제 단계는 서재 17편 가운데 4편이 어긋났고 세부 학문은 11편이 "Artificial Intelligence"로 거칠었다.
- 2026-11-18: 사용자가 세부 학문까지만 가져오자고 했다. 나머지는 권장안대로 하기로 하고, `main`에서 작업 브랜치를 만들어 서재 통계 설계 문서를 쓰고 로드맵에 M5-T2~T5를 더했다.
- 2026-11-18: 설계 문서에 인용 캐시를 드라이브로 옮기지 않는다고 잘못 적었다. 인용 캐시도 드라이브에 올라가므로 고쳤다.

### 결정 사항
- 지금 데이터로 볼 수 있는 항목을 모두 넣고 주제 분포를 더한다. 공동 저자 연결망은 나중에 한다.
- 주제는 태그 분포와 OpenAlex 학문·세부 학문 분포로 본다. 주제 단계는 어긋나는 것이 많아 가져오지 않는다. 사용자가 정했다.
- 다 읽은 시각을 앞으로 기록한다. 통계는 새 "통계" 화면에 두고, 왼쪽에서 고른 태그로 거르며, 차트를 누르면 서재 목록을 거른다.
- 세부 학문은 인용을 가져올 때 이미 부르는 OpenAlex 요청에 함께 받아 인용 캐시에 둔다. 요청 수를 늘리지 않기 위해서다.

### 변경 파일
- `docs/Roadmap.md`
- `docs/Done.md`
- `docs/index.md`
- `docs/ProductVision.md`
- `docs/design/LibraryStats.md`

### 결과
- 통계 항목 11가지, 다 읽은 시각과 OpenAlex 세부 학문 데이터, 통계 API, 통계 화면, 태스크 M5-T2~T5가 정해졌다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.

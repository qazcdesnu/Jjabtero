# 서재 통계 설계

이 문서는 서재를 숫자와 차트로 보여 주는 "통계" 화면에서 보여 줄 항목, 필요한 데이터(읽은 시각, OpenAlex 세부 학문), API, 화면을 정한다. 서재 데이터 모델은 [서재 데이터 설계](Library.md#1-데이터-모델)에, 인용 캐시는 [인용 데이터 설계](Citations.md#4-저장)에, 차트 라이브러리는 [서재 인용 그래프 설계](CitationGraph.md#1-시각화-라이브러리)에 있다. 태스크는 [로드맵의 M5](../../prospective/Roadmap.md#m5-서재-통계시각화)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 정한 것

사용자가 2026-11-18에 정했다.

- 지금 있는 데이터로 볼 수 있는 항목을 모두 넣고, 주제 분포를 더한다. 공동 저자 연결망은 나중에 한다.
- 주제는 두 가지로 본다. 사용자가 붙인 태그 분포와 OpenAlex의 학문(field)·세부 학문(subfield) 분포다. OpenAlex의 가장 잘게 나눈 단계인 주제(topic)는 가져오지 않는다.
  - 조사 결과(2026-11-18, 로컬 서재 17편과 인용 캐시 670편): 모든 논문에 주제가 있었다. 그러나 주제 단계는 서재 17편 가운데 4편이 어긋났고(AI-GAs와 범주론 논문이 "Psychiatry, Mental Health, Neuroscience", FLAN과 InstructGPT가 "Topic Modeling"), 틀린 것에 신뢰 점수 0.95가 붙은 경우도 있었다. 세부 학문은 거칠지만(11편이 "Artificial Intelligence") 틀린 것이 드물다.
- 앞으로는 논문을 "다 읽음"으로 바꾼 시각을 기록한다. 이미 다 읽은 논문은 시각을 모른다.
- 왼쪽 메뉴에 새 "통계" 화면을 둔다.
- 통계도 왼쪽에서 고른 태그(서재 필터의 태그)로 거른다. 그래프와 같은 방식이다([태그 설계](Tags.md#5-태그별-그래프)).
- 차트의 막대나 조각을 누르면 그 조건으로 거른 서재 목록을 연다.

## 2. 항목

| 항목 | 내용 | 차트 | 누르면 |
| --- | --- | --- | --- |
| 요약 | 논문 수, 읽기 상태별 수, PDF 있는 수, 하이라이트·메모가 있는 수, OpenAlex에 연결된 수 | 숫자 칸 | 읽기 상태 칸은 그 상태로 거르기 |
| 출판 연도 | 연도별 논문 수. 연도가 없는 논문은 "연도 없음" | 세로 막대 | 그 연도로 거르기 |
| 서재에 담은 시기 | `created_at`의 달별 논문 수 | 세로 막대 | 없음 |
| 다 읽은 시기 | `read_at`의 달별 논문 수. 시각을 모르는 다 읽은 논문 수를 따로 적는다 | 세로 막대 | 없음 |
| 항목 종류 | 종류별 논문 수 | 가로 막대 | 그 종류로 거르기 |
| 태그 | 태그별 논문 수, 많은 순 | 가로 막대 | 그 태그를 필터에 더하기 |
| OpenAlex 학문·세부 학문 | 세부 학문별 논문 수를 학문으로 묶어 보여 준다. 주제를 모르는 논문은 "주제 모름" | 가로 막대(학문별 색) | 그 세부 학문으로 거르기 |
| 저자 | 논문 수 많은 저자 상위 15명 | 가로 막대 | 그 저자 이름으로 글자 거르기 |
| 게재처 | 논문 수 많은 게재처 상위 15곳 | 가로 막대 | 그 게재처 이름으로 글자 거르기 |
| 서재 안에서 많이 인용된 논문 | 서재의 다른 논문에게 인용된 수 상위 10편([인용 그래프](CitationGraph.md#2-그래프-데이터)의 서재 안 인용 선) | 표 | 그 논문 상세 열기 |
| 전체 피인용이 많은 논문 | OpenAlex 피인용 수 상위 10편 | 표 | 그 논문 상세 열기 |

- 저자와 게재처 거르기는 지금 있는 글자 필터를 쓴다. 이름이 다른 논문의 제목에 들어 있으면 함께 나올 수 있지만, 새 필터 조건을 더하지 않기 위해서다.
- 세부 학문은 서재 필터에 새 조건 `subfields`를 더해 거른다. 서재 목록에는 세부 학문 열을 두지 않고, 상세에만 보여 준다.

## 3. 데이터

### 3.1 다 읽은 시각

- `papers`에 `read_at`(시각, 없어도 됨) 열을 더한다. 마이그레이션 [0009](../../../src/jjabtero/migrations/versions/0009_read_at.py)가 더하며(0008은 [PDF 판](PdfVersions.md#3-데이터)이 먼저 썼다), 이미 있는 논문은 비어 있다.
- 읽기 상태를 다른 값에서 `read`로 바꿀 때 지금 시각을 넣는다([update_reading](../../../src/jjabtero/library.py#update_reading)). `read`에서 다른 값으로 바꾸면 비운다. `read`를 다시 `read`로 보내면 그대로 둔다([읽기 상태 저장 함수](ReadingStatus.md#2-저장-함수와-api)).
- 드라이브 자동 합치기는 칸 단위로 합친다([구글 드라이브 동기화 설계](DriveSync.md#10-자동-합치기)). 그래서 한쪽이 "다 읽음"으로, 다른 쪽이 더 늦게 "읽는 중"으로 바꾸면 상태는 "읽는 중"인데 `read_at`에 다 읽은 시각이 남을 수 있다. 합치기에 논문 표만의 규칙을 넣지 않고, `read_at`은 상태가 `read`일 때만 뜻이 있다고 본다. [Paper.finished_at](../../../src/jjabtero/models.py#Paper.finished_at)이 상태가 `read`일 때만 `read_at`을 돌려주며, 응답과 통계는 이 값을 쓴다. 테스트로 확인한다.
- 논문 응답 `PaperOut`과 화면의 [Paper](../../../frontend/src/api.ts#Paper) 형에 `read_at`(`finished_at`)을 더하고, 상세의 읽기 상태 아래에 "다 읽은 날"을 보여 준다([PaperDetail](../../../frontend/src/PaperDetail.vue)). 다 읽었는데 시각을 모르면 보여 주지 않는다.

### 3.2 OpenAlex 학문·세부 학문

- 서재 논문의 인용을 가져올 때 이미 부르는 OpenAlex 요청(논문 하나의 `referenced_works`)에 `primary_topic`을 함께 청한다([fetch_citations](../../../src/jjabtero/citations.py#fetch_citations)). 새 요청이 늘지 않는다.
- 대표 주제(`primary_topic`)의 `field`와 `subfield`의 ID와 이름만 인용 캐시의 `fetches` 표에 둔다(`field_id`, `field`, `subfield_id`, `subfield`, [Topic](../../../src/jjabtero/citations.py#Topic), [topic_of](../../../src/jjabtero/citations.py#topic_of)). ID는 `https://openalex.org/subfields/1702`의 끝 숫자(`1702`)다. 주제 단계 이름과 신뢰 점수는 버린다. `primary_topic`이 없거나 일부만 있으면 없는 칸은 비운다.
- 인용 캐시 버전([CACHE_VERSION](../../../src/jjabtero/citations.py#CACHE_VERSION))을 3으로 올린다. 버전 2 파일은 지우지 않고 네 열을 더한 뒤 모든 서재 논문을 "가져온 적 없음"으로 바꾼다([_upgrade_old](../../../src/jjabtero/citations.py#_upgrade_old)). 다음 갱신 때 모든 서재 논문을 다시 가져와 세부 학문이 채워지고, 그동안에도 그래프와 인용 목록은 옛 데이터로 보인다. 다른 버전 파일은 지금처럼 표를 지우고 다시 만든다.
- 인용 캐시는 드라이브에도 올라가므로([인용 데이터 설계](Citations.md#4-저장)), 다른 컴퓨터도 받은 캐시에서 세부 학문을 읽는다.
- 서재 논문 응답 `PaperOut`에 `field`, `subfield`(이름)를 더해 상세와 세부 학문 거르기에 쓴다. OpenAlex에 연결되지 않았거나 아직 가져오지 않은 논문은 비어 있다. 응답을 만드는 곳마다 인용 캐시에서 그 논문의 학문을 찾아 [PaperOut.from_paper](../../../src/jjabtero/papers_api.py#PaperOut.from_paper)에 넘긴다([paper_out](../../../src/jjabtero/papers_api.py#paper_out), [CitationStore.topics](../../../src/jjabtero/citations.py#CitationStore.topics)). 목록은 한 번에 찾는다([papers_out](../../../src/jjabtero/papers_api.py#papers_out)). 캐시 파일이 아직 없으면 학문을 비워 두고 캐시를 열지 않는다([CitationSync.topics](../../../src/jjabtero/citations.py#CitationSync.topics), [CitationSync.existing_store](../../../src/jjabtero/citations.py#CitationSync.existing_store)). 캐시를 처음 열면 드라이브에서 받기를 기다리므로([인용 설계의 저장](Citations.md#4-저장)), 자주 부르는 목록 응답이 그 때문에 늦어지지 않게 하기 위해서다. 읽기 상태나 태그를 바꾼 응답이 목록의 논문을 바꿀 때 학문이 빠지지 않게 하기 위해서다.
- 상세([PaperDetail](../../../frontend/src/PaperDetail.vue))의 게재처 아래에 "분야"를 "학문 › 세부 학문"으로 보여 준다. 모르면 "—"다.
- 서재 필터에 세부 학문 조건 `subfields`를 더한다([서재 필터 설계](LibraryFilter.md#2-필터-조건)). 필터 줄에 서재 논문에 있는 세부 학문을 고르는 칸을 둔다.

## 4. API

- `GET /api/stats?tags=<이름>&tags=<이름>&offset=<분>`가 2절의 모든 항목을 한 번에 돌려준다([library_stats](../../../src/jjabtero/stats.py#library_stats)). 고른 태그를 모두 가진 서재 논문만 센다. 로그인이 켜져 있으면 로그인해야 쓴다.
- `offset`은 브라우저 시간대의 UTC와의 차이(분, 한국은 540)다. 담은 시기와 다 읽은 시기의 달은 이 시간대로 나눈다. 서버는 사용자의 시간대를 모르기 때문이다. 없으면 0(UTC)이다.
- 응답은 [LibraryStats](../../../src/jjabtero/stats.py#LibraryStats)다. 항목마다 [StatItem](../../../src/jjabtero/stats.py#StatItem) `{"key", "label", "count", "group"}`의 목록이고, 많이 인용된 논문 두 표는 [TopPaper](../../../src/jjabtero/stats.py#TopPaper) `{"paper_id", "title", "count"}`의 목록이다. 계산은 [compute_stats](../../../src/jjabtero/stats.py#compute_stats)가 한다.

| 필드 | `key` | `label` | 순서 |
| --- | --- | --- | --- |
| `summary` | `total`, `to-read`, `reading`, `read`, `has_pdf`, `annotated`(하이라이트·영역 메모), `noted`(메모), `linked`(OpenAlex 연결) | 한국어 이름 | 이 순서 |
| `years` | 연도, 없으면 `null` | 연도, "연도 없음" | 연도 오름차순, 연도 없음은 끝 |
| `added`, `finished` | `YYYY-MM` | 같음 | 처음 달부터 마지막 달까지. 빈 달은 0으로 채운다 |
| `item_types` | 항목 종류 값 | 값 그대로(화면이 한국어로 바꾼다) | 많은 순 |
| `tags` | 태그 이름 | 같음 | 많은 순, 같으면 이름순 |
| `subfields` | 세부 학문 이름, 모르면 `null` | 이름, "주제 모름". `group`은 학문 이름 | 많은 순, 주제 모름은 끝 |
| `authors`, `venues` | 이름 | 같음 | 많은 순 상위 15개, 같으면 이름순. 게재처가 없는 논문은 세지 않는다 |

- `finished_unknown`은 다 읽었지만 시각을 모르는 논문 수다([Paper.finished_at](../../../src/jjabtero/models.py#Paper.finished_at)이 비어 있음).
- `cited_in_library`는 인용 그래프와 같은 방법([build_graph](../../../src/jjabtero/citation_graph.py#build_graph))으로 고른 논문들 사이의 인용 선을 그려, 들어오는 선이 많은 순으로 상위 10편이다. 0편인 논문은 뺀다.
- `cited_overall`은 OpenAlex 피인용 수가 많은 순으로 상위 10편이다. 서재 논문의 피인용 수는 인용을 가져올 때 같은 요청에서 `cited_by_count`를 함께 받아 인용 캐시 `fetches`에 둔다. 새 요청이 늘지 않는다. 이 열을 더하며 캐시 버전을 4로 올린다([CitationStore.cited_counts](../../../src/jjabtero/citations.py#CitationStore.cited_counts)). 버전 2·3 파일은 3.2와 같이 지우지 않고 열을 더해 다시 가져온다.
- 새 모듈 [stats 모듈](../../../src/jjabtero/stats.py)에 둔다. 서재 데이터베이스와 인용 캐시를 읽기만 하므로 드라이브 올리기를 예약하지 않는다. 인용 캐시 파일이 아직 없으면 인용 항목은 비운다(3.2의 `CitationSync.topics`와 같은 까닭).

## 5. 화면

- 왼쪽 메뉴의 "그래프" 아래에 "통계"를 둔다([VIEWS](../../../frontend/src/navigation.ts#VIEWS)). 그래프와 같이 넓은 화면(상세 칸 없음)이며, 처음 열 때 불러온다(`lazyView`). 화면은 [StatsView](../../../frontend/src/StatsView.vue)다.
- 상태는 [createStatsState](../../../frontend/src/statsState.ts#createStatsState)가 가진다. 고른 태그와 브라우저 시간대(`offset`)로 [fetchStats](../../../frontend/src/api.ts#fetchStats)를 부르고, 태그가 바뀌면 다시 부른다. 응답 형은 [LibraryStats](../../../frontend/src/api.ts#LibraryStats), [StatItem](../../../frontend/src/api.ts#StatItem), [TopPaper](../../../frontend/src/api.ts#TopPaper)다. 막대 차트 하나는 [StatsBar](../../../frontend/src/StatsBar.vue)가 그린다.
- 차트는 인용 그래프와 같은 ECharts(막대 차트)를 쓴다. 차트 설정은 [statsOption 모듈](../../../frontend/src/statsOption.ts)의 [barOption](../../../frontend/src/statsOption.ts#barOption)이 만든다. 다크 모드는 그래프와 같이 시스템 설정을 따르고, 바뀌면 다시 그린다.
  - 막대는 모두 한 가지 색(서재 점과 같은 초록, 다크 모드는 밝은 초록)이다. 한 차트에 계열이 하나뿐이므로 범례를 두지 않는다. 마우스를 올리면 이름과 수가 보이고, 숫자를 막대마다 적지 않는다. 격자와 축은 옅게, 막대 끝은 4px 둥글게 한다.
  - 세부 학문은 2절과 달리 학문별 색을 쓰지 않는다. OpenAlex 학문은 26개라 색을 학문마다 고정해 줄 수 없고, 태그로 거를 때 색이 바뀌면 같은 학문을 다르게 읽게 되기 때문이다. 대신 막대 이름에 "세부 학문 (학문)"으로 학문을 적는다.
  - 연도, 담은 시기, 다 읽은 시기는 세로 막대, 나머지는 가로 막대(많은 것이 위)다. 막대가 많으면 가로 막대 차트의 높이를 막대 수에 맞춰 늘린다.
- 맨 위에 요약 숫자 칸, 그 아래에 차트를 두 줄씩 놓는다(좁은 화면에서는 한 줄씩). 많이 인용된 논문 두 표는 맨 아래에 둔다. 다 읽은 시기 아래에는 시각을 모르는 다 읽은 논문 수를 적는다. 항목이 비면 차트 대신 "아직 없습니다"를 적는다.
- 도구 줄에 그래프 화면과 같은 태그 선택 칸을 둔다. 왼쪽 목록의 태그 선택과 같은 상태다. 왼쪽 태그를 눌러도 통계 화면에 머물며 다시 센다.
- 차트를 누르면 서재 필터를 그 조건으로 바꾸고 서재 화면으로 간다(2절 "누르면" 칸). 태그 선택은 그대로 두고 다른 조건은 지운다. 조건은 누른 항목([StatSection](../../../frontend/src/statsState.ts#StatSection))과 막대로 [statClickFilter](../../../frontend/src/statsState.ts#statClickFilter)가 만든다. 거를 수 없는 막대("연도 없음", "주제 모름", 달별 막대, 읽기 상태가 아닌 요약 칸)는 누를 수 없다. 표의 논문을 누르면 서재에서 그 논문 상세를 연다(그래프에서 여는 것과 같다).

## 6. 태스크

| 태스크 | 내용 |
| --- | --- |
| M5-T2 | 다 읽은 시각(3.1): 마이그레이션 0009, `update_reading`, `PaperOut`, 상세 표시, 합치기 테스트 |
| M5-T3 | OpenAlex 학문·세부 학문(3.2): 인용 캐시 버전 3, `PaperOut`, 상세 표시, 서재 필터의 세부 학문 조건과 고르는 칸 |
| M5-T4 | 통계 API(4절), 서재 논문의 피인용 수(인용 캐시 버전 4) |
| M5-T5 | 통계 화면(5절)과 누르면 서재 거르기 |

## 7. 테스트

- 백엔드: `read_at` 넣기·비우기·그대로 두기와 `finished_at`([test_library](../../../tests/unit/test_library.py)), 응답의 `read_at`([test_papers_api](../../../tests/integration/test_papers_api.py)), 마이그레이션 0009([test_db](../../../tests/unit/test_db.py)), 합치기에서 `read_at`이 따라가는지([test_drive_merge](../../../tests/unit/test_drive_merge.py)), `primary_topic`이 없거나 일부만 있는 응답, 캐시 버전 2에서 3으로 올리며 다시 가져오기, 응답의 학문([test_citations](../../../tests/unit/test_citations.py)·[통합](../../../tests/integration/test_citations.py)·[공통 도우미](../../../tests/common/citations.py)), 통계 항목마다의 수(태그 거르기, 연도 없음, 주제 모름, 상위 개수 자르기, 빈 달 채우기, 시간대, 서재 안 인용)([test_stats](../../../tests/unit/test_stats.py)·[통합](../../../tests/integration/test_stats.py)).
- 프론트엔드: 세부 학문 필터([libraryFilter.test](../../../frontend/src/libraryFilter.test.ts)), 통계 상태가 고른 태그로 통계를 청하는지와 차트 누르기가 만드는 필터([statsState.test](../../../frontend/src/statsState.test.ts)), 차트 설정([statsOption.test](../../../frontend/src/statsOption.test.ts)).
- 브라우저: 로컬 서재와 시연 서재에서 통계 화면을 열고 누르기로 서재 목록이 걸러지는지 확인한다.

## 8. 미결정 사항

- 공동 저자 연결망을 언제, 어떤 모양으로 넣을지.

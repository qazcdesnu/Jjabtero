# UI 기반 설계

이 문서는 프론트엔드의 UI 도구, 테마, 화면 배치를 정한다. 기능별 화면의 내용은 기능 설계 문서(예: [논문 검색과 추가 설계](PaperSearch.md#4-화면))에 있다. 기술 스택은 [시스템 구조](../Architecture.md)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. UI 도구

| 도구 | 버전 | 쓰는 곳 |
| --- | --- | --- |
| PrimeVue | 4.5.5 (고정) | 표, 입력, 버튼, 분할 패널, 알림 같은 컴포넌트 |
| @primeuix/themes | 2.0.3 (고정) | PrimeVue 테마. Aura 프리셋을 쓴다. |
| primeicons | 7.0.0 (고정) | 아이콘 |
| Tailwind CSS | 4 | 배치, 여백, 글자 크기 같은 세부 스타일 |
| tailwindcss-primeui | 0.6 | Tailwind에서 PrimeVue 테마 색(`primary`, `surface` 등)을 쓰게 하는 플러그인 |

- PrimeVue, 테마, 아이콘은 정확한 버전으로 고정한다. 이 세 패키지는 다음 주 버전(PrimeVue 5, 테마 3, primeicons 8)부터 MIT가 아니라 라이선스 키가 필요한 상용 라이선스(PrimeUI License)로 바뀌었기 때문이다. 이 버전들로 올리는 일은 사용자가 정한다.
- 표와 입력처럼 동작이 많은 부품은 PrimeVue로 쓰고, PrimeVue에 없는 배치와 간격은 Tailwind 클래스로 쓴다. 같은 일을 하는 컴포넌트를 직접 만들지 않는다.

## 2. 설정과 테마

- 진입점 [main 모듈](../../../frontend/src/main.ts)이 PrimeVue를 등록한다. 테마는 Aura 프리셋이다.
- 다크 모드는 운영체제 설정을 따른다(PrimeVue `darkModeSelector: 'system'`, Tailwind 기본 `dark:`). 바꾸는 단추는 아직 두지 않는다.
- PrimeVue 스타일은 CSS 계층 `primevue`에 넣고, 계층 순서를 `theme, base, primevue`로 둔다. Tailwind 유틸리티가 PrimeVue 스타일보다 우선하게 하기 위해서다.
- 전역 스타일 `style.css`는 Tailwind와 `tailwindcss-primeui`를 불러오고, 화면 전체 높이를 앱에 준다.

## 3. 화면 배치

Zotero형 3단 배치다. 사용자가 골랐다.

```text
┌──────────────────────────────────────────────────────┐
│ Jjabtero                                 서버 상태    │  머리줄
├──────────┬──────────────────────────┬────────────────┤
│ 서재     │                          │                │
│ 논문 검색│   가운데: 고른 화면       │  오른쪽: 상세  │
│          │   (목록, 검색 결과)       │  (고른 항목)   │
│          │                          │                │
└──────────┴──────────────────────────┴────────────────┘
```

- `App.vue`가 머리줄과 PrimeVue `Splitter`의 세 칸(왼쪽 약 15%, 가운데 약 55%, 오른쪽 약 30%)을 그린다. 칸 너비는 끌어서 바꿀 수 있다. 앱은 창 높이를 꽉 채우고, 칸마다 따로 스크롤한다.
- 머리줄 오른쪽은 서버 상태(연결됨과 버전, 또는 연결 실패)를 태그로 보여 준다.
- 왼쪽 칸 `Sidebar.vue`는 화면 목록이다. 지금은 "서재", "논문 검색", "추천", "그래프", "통계", "설정" 여섯이며, 고른 화면을 강조한다. 그 아래 태그 목록은 [서재 필터 설계](LibraryFilter.md#4-화면)에 있다.
- 가운데 칸은 고른 화면을 보여 준다. "서재" 화면은 [서재 화면 설계](LibraryView.md#3-화면)에 있다. 처음 열면 "논문 검색" 화면이다.
- "설정", "추천", "그래프", "통계" 화면은 오른쪽 상세가 필요 없으므로 가운데와 오른쪽 칸을 합친 칸 하나에 보여 준다([사용자 설정 설계](Settings.md#4-화면), [인용 데이터 설계](Citations.md#6-api와-화면), [서재 인용 그래프 설계](CitationGraph.md#4-화면), [서재 통계 설계](LibraryStats.md#5-화면)). PDF 리더도 같은 넓은 칸을 쓴다([PDF 리더 설계](Reader.md#6-화면)).
- 오른쪽 칸은 가운데에서 고른 항목의 상세를 보여 준다. 고른 항목이 없으면 항목을 고르라는 안내를 보여 준다.
- 화면 이름과 상태는 [navigation 모듈](../../../frontend/src/navigation.ts)이 가진다. [VIEWS](../../../frontend/src/navigation.ts#VIEWS)는 화면 목록(이름, 표시 이름, 아이콘)이고, [DEFAULT_VIEW](../../../frontend/src/navigation.ts#DEFAULT_VIEW)는 처음 화면이다.

## 4. 테스트와 확인

- 화면 로직은 `.ts` 모듈에 두고 Vitest로 테스트한다([시스템 구조](../Architecture.md#2-디렉터리-구조)의 `.vue` 제약). [navigation.test](../../../frontend/src/navigation.test.ts)는 화면 목록과 처음 화면을 확인한다.
- [lazyView.test](../../../frontend/src/lazyView.test.ts)는 나중에 불러오는 화면의 자동 새로고침(한 번만, 1분 안 되풀이 막기, 기록할 곳이 없으면 하지 않기)을 확인한다.
- 모양은 자동 테스트로 확인하지 않는다. 화면을 크게 바꾼 작업은 빌드한 앱을 헤드리스 브라우저로 찍어 확인하고, 그 결과를 작업 기록에 적는다.

## 5. 나중에 불러오는 화면

PDF 리더와 인용 그래프, 통계는 무거운 라이브러리(pdf.js, ECharts)를 쓰므로, 그 화면을 처음 열 때 화면 파일을 따로 불러온다. 첫 화면(검색)에 없는 설정, 추천, 검색 결과 상세도 같은 방식으로 처음 열 때 불러와 첫 화면 묶음을 줄인다([이슈 I11](../../prospective/Issue.md)). 서재 화면과 서재 상세는 앱을 열면 서재를 바로 받아 두고 자주 오가므로 첫 화면 묶음에 둔다.

- 라이브러리 코드는 빌드할 때 묶음 여러 개로 나눈다([Vite 설정](../../../frontend/vite.config.ts)의 `codeSplitting.groups`). Vue, PrimeVue 공통 부분(`@primevue/core`, `@primeuix`), 검색과 서재가 함께 쓰는 PrimeVue 표(`DataTable`, `Paginator`, `VirtualScroller`)다. 어느 묶음도 500kB(압축 전)를 넘지 않게 해 빌드 경고를 없애고, 앱 코드만 바뀐 배포에서 브라우저가 라이브러리 묶음을 다시 받지 않게 하기 위해서다. 표 묶음은 표 부품만 담고 그 의존 부품은 담지 않는다(`includeDependenciesRecursively: false`). 담으면 다른 화면에서만 쓰는 부품까지 끌려 들어와 다시 500kB를 넘는다.
 [lazyView](../../../frontend/src/lazyView.ts#lazyView)가 Vue의 `defineAsyncComponent`를 감싸 만든다.

- 화면 파일 이름에는 내용 해시가 붙는다(`ReaderView-<해시>.js`). 새로 배포하면 첫 화면 파일이 바뀌고 그것을 불러오는 화면 파일의 해시도 바뀌며, 서버에서 옛 파일은 사라진다. 그래서 배포 전에 열어 둔 탭에서 그 화면을 처음 열면 옛 파일을 불러오지 못한다. `defineAsyncComponent`는 이때 아무것도 그리지 않아 칸이 비어 보였다([이슈 H1](../../prospective/Issue.md)).
- 불러오기에 실패하면 페이지를 한 번 새로고침한다([reloadingLoader](../../../frontend/src/lazyView.ts#reloadingLoader)). 새로고침하면 새 첫 화면 파일과 새 화면 파일 이름을 받는다. 서버는 `index.html`을 매번 확인하게 내려준다([앱 골격 설계](AppSkeleton.md#1-백엔드-앱)).
- 새로고침이 끝없이 되풀이되지 않도록, 마지막 새로고침 시각을 세션 저장소의 [RELOAD_KEY](../../../frontend/src/lazyView.ts#RELOAD_KEY)에 적고 1분([RELOAD_GUARD_MS](../../../frontend/src/lazyView.ts#RELOAD_GUARD_MS)) 안에는 다시 하지 않는다([shouldReload](../../../frontend/src/lazyView.ts#shouldReload)). 세션 저장소를 쓸 수 없으면 새로고침하지 않는다.
- 새로고침하지 않거나 새로고침한 뒤에도 실패하면, 빈 칸 대신 안내 화면([LoadFailedView](../../../frontend/src/LoadFailedView.vue))을 보여 준다. 실패 까닭과 "새로고침" 버튼이 있다.

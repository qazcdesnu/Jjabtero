// @doc: knowledge/semantic/design/UiLayout.md#3-화면-배치

// @doc: knowledge/semantic/design/UiLayout.md#3-화면-배치
// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export const VIEWS = [
  { name: 'library', label: '서재', icon: 'pi pi-book' },
  { name: 'search', label: '논문 검색', icon: 'pi pi-search' },
  { name: 'recommend', label: '추천', icon: 'pi pi-star' },
  { name: 'graph', label: '그래프', icon: 'pi pi-sitemap' },
  { name: 'stats', label: '통계', icon: 'pi pi-chart-bar' },
  { name: 'settings', label: '설정', icon: 'pi pi-cog' },
] as const

// @doc: knowledge/semantic/design/UiLayout.md#3-화면-배치
export const DEFAULT_VIEW: (typeof VIEWS)[number]['name'] = 'search'

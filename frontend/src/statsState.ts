// @doc: knowledge/semantic/design/LibraryStats.md#5-화면

import { reactive } from 'vue'
import { fetchStats, type LibraryStats, type StatItem } from './api'
import { emptyFilter, type LibraryFilter } from './libraryFilter'

// 누르면 서재를 거를 수 있는 통계 항목
// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export type StatSection = 'summary' | 'years' | 'item_types' | 'tags' | 'subfields' | 'authors' | 'venues'

const READ_STATUS_KEYS = ['to-read', 'reading', 'read']

// 막대를 눌렀을 때 서재에 걸 필터. 태그 선택은 그대로 두고 다른 조건은 지운다. 거를 수 없는 막대면 null이다
// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export function statClickFilter(section: StatSection, item: StatItem, current: LibraryFilter): LibraryFilter | null {
  const filter = { ...emptyFilter(), tags: [...current.tags] }
  const key = item.key
  if (key === null) return null
  switch (section) {
    case 'summary':
      return typeof key === 'string' && READ_STATUS_KEYS.includes(key) ? { ...filter, readStatuses: [key] } : null
    case 'years':
      return typeof key === 'number' ? { ...filter, yearFrom: key, yearTo: key } : null
    case 'item_types':
      return { ...filter, itemTypes: [String(key)] }
    case 'tags':
      return filter.tags.includes(String(key)) ? filter : { ...filter, tags: [...filter.tags, String(key)] }
    case 'subfields':
      return { ...filter, subfields: [String(key)] }
    case 'authors':
    case 'venues':
      return { ...filter, text: String(key) }
  }
}

// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export function createStatsState(tags: () => string[] = () => [], deps = { fetchStats }) {
  const state = reactive({
    data: null as LibraryStats | null,
    loading: false,
    error: '',
  })
  // 늦게 온 옛 응답이 새 응답을 덮지 않게 요청마다 번호를 붙인다.
  let round = 0

  async function load(): Promise<void> {
    const mine = ++round
    state.loading = true
    state.error = ''
    try {
      const data = await deps.fetchStats([...tags()])
      if (mine === round) state.data = data
    } catch (error) {
      if (mine === round) state.error = error instanceof Error ? error.message : String(error)
    } finally {
      if (mine === round) state.loading = false
    }
  }

  return { state, load }
}

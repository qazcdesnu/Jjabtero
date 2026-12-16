// @doc: knowledge/semantic/design/LibraryStats.md#7-테스트

import { describe, expect, it, vi } from 'vitest'
import type { LibraryStats, StatItem } from './api'
import { emptyFilter } from './libraryFilter'
import { createStatsState, statClickFilter } from './statsState'

function item(key: string | number | null, label = String(key)): StatItem {
  return { key, label, count: 1, group: null }
}

const current = { ...emptyFilter(), tags: ['nlp'], text: '옛 글자', readStatuses: ['reading'] }

describe('statClickFilter', () => {
  it('태그 선택은 두고 다른 조건은 지운 채 누른 조건을 건다', () => {
    expect(statClickFilter('summary', item('read'), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], readStatuses: ['read'] })
    expect(statClickFilter('years', item(2017), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], yearFrom: 2017, yearTo: 2017 })
    expect(statClickFilter('item_types', item('book'), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], itemTypes: ['book'] })
    expect(statClickFilter('subfields', item('Algebra'), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], subfields: ['Algebra'] })
    expect(statClickFilter('authors', item('Kim'), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], text: 'Kim' })
    expect(statClickFilter('venues', item('NeurIPS'), current)).toEqual({ ...emptyFilter(), tags: ['nlp'], text: 'NeurIPS' })
  })

  it('태그 막대는 그 태그를 필터에 더한다', () => {
    expect(statClickFilter('tags', item('cv'), current)?.tags).toEqual(['nlp', 'cv'])
    expect(statClickFilter('tags', item('nlp'), current)?.tags).toEqual(['nlp'])
  })

  it('거를 수 없는 막대는 null이다', () => {
    expect(statClickFilter('years', item(null, '연도 없음'), current)).toBeNull()
    expect(statClickFilter('subfields', item(null, '주제 모름'), current)).toBeNull()
    expect(statClickFilter('summary', item('has_pdf'), current)).toBeNull()
    expect(statClickFilter('summary', item('total'), current)).toBeNull()
  })
})

describe('createStatsState', () => {
  it('고른 태그로 통계를 청하고, 늦게 온 옛 응답은 버린다', async () => {
    const first = { summary: [item('total')] } as LibraryStats
    const second = { summary: [item('read')] } as LibraryStats
    let release: (value: LibraryStats) => void = () => {}
    const fetchStats = vi
      .fn()
      .mockImplementationOnce(() => new Promise<LibraryStats>((resolve) => (release = resolve)))
      .mockResolvedValueOnce(second)
    const tags = ['nlp']
    const stats = createStatsState(() => tags, { fetchStats })
    const slow = stats.load()
    await stats.load()
    release(first)
    await slow
    expect(fetchStats).toHaveBeenCalledWith(['nlp'])
    expect(stats.state.data).toEqual(second)
    expect(stats.state.loading).toBe(false)
  })

  it('실패하면 오류를 남긴다', async () => {
    const stats = createStatsState(() => [], { fetchStats: vi.fn().mockRejectedValue(new Error('통계 불러오기 실패: 500')) })
    await stats.load()
    expect(stats.state.error).toBe('통계 불러오기 실패: 500')
  })
})

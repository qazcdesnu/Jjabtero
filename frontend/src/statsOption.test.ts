// @doc: knowledge/semantic/design/LibraryStats.md#7-테스트

import { describe, expect, it } from 'vitest'
import type { StatItem } from './api'
import { STATS_PALETTE, barOption, chartHeight } from './statsOption'

const items: StatItem[] = [
  { key: 'Artificial Intelligence', label: 'Artificial Intelligence', count: 3, group: 'Computer Science' },
  { key: null, label: '주제 모름', count: 1, group: null },
]

describe('barOption', () => {
  it('가로 막대는 많은 것을 위에 두고, 이름을 바꿔 쓸 수 있다', () => {
    const option = barOption(items, true, STATS_PALETTE.light, (item) => (item.group ? `${item.label} (${item.group})` : item.label)) as {
      yAxis: { type: string; inverse: boolean; data: string[] }
      xAxis: { type: string; minInterval: number }
      series: { data: number[]; itemStyle: { color: string; borderRadius: number[] } }[]
    }
    expect(option.yAxis).toMatchObject({ type: 'category', inverse: true, data: ['Artificial Intelligence (Computer Science)', '주제 모름'] })
    expect(option.xAxis).toMatchObject({ type: 'value', minInterval: 1 })
    expect(option.series[0].data).toEqual([3, 1])
    expect(option.series[0].itemStyle).toEqual({ color: '#10b981', borderRadius: [0, 4, 4, 0] })
  })

  it('세로 막대는 카테고리가 가로축이고 다크 모드 색을 쓴다', () => {
    const option = barOption(items, false, STATS_PALETTE.dark) as {
      xAxis: { type: string }
      series: { itemStyle: { color: string; borderRadius: number[] } }[]
    }
    expect(option.xAxis.type).toBe('category')
    expect(option.series[0].itemStyle).toEqual({ color: '#34d399', borderRadius: [4, 4, 0, 0] })
  })
})

describe('chartHeight', () => {
  it('가로 막대 차트는 막대 수만큼 높아지고, 최소 높이가 있다', () => {
    expect(chartHeight(2, true)).toBe(180)
    expect(chartHeight(15, true)).toBe(15 * 26 + 40)
    expect(chartHeight(15, false)).toBe(240)
  })
})

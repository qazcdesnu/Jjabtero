// @doc: knowledge/semantic/design/LibraryStats.md#5-화면

import type { EChartsCoreOption } from 'echarts/core'
import type { StatItem } from './api'

// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export interface StatsPalette {
  bar: string
  text: string
  grid: string
}

// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export const STATS_PALETTE = {
  light: { bar: '#10b981', text: '#475569', grid: '#e2e8f0' },
  dark: { bar: '#34d399', text: '#cbd5e1', grid: '#334155' },
} satisfies Record<string, StatsPalette>

// 가로 막대 하나의 높이(px)와 차트 위아래 여백
const ROW_HEIGHT = 26
const PADDING = 40
const MIN_HEIGHT = 180

// 가로 막대 차트는 막대 수에 맞춰 높이를 늘린다
// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export function chartHeight(count: number, horizontal: boolean): number {
  return horizontal ? Math.max(MIN_HEIGHT, count * ROW_HEIGHT + PADDING) : 240
}

// 막대 차트 설정. 가로 막대는 많은 것이 위에 오고, 숫자는 마우스를 올리면 보인다
// @doc: knowledge/semantic/design/LibraryStats.md#5-화면
export function barOption(
  items: StatItem[],
  horizontal: boolean,
  palette: StatsPalette,
  label: (item: StatItem) => string = (item) => item.label,
): EChartsCoreOption {
  const names = items.map(label)
  const category = {
    type: 'category',
    data: names,
    inverse: horizontal,
    axisTick: { show: false },
    axisLine: { lineStyle: { color: palette.grid } },
    axisLabel: horizontal
      ? { color: palette.text, width: 180, overflow: 'truncate' }
      : { color: palette.text, hideOverlap: true },
  }
  const value = {
    type: 'value',
    minInterval: 1,
    splitLine: { lineStyle: { color: palette.grid } },
    axisLabel: { color: palette.text },
  }
  return {
    animation: false,
    grid: { left: 8, right: 16, top: 12, bottom: 8, containLabel: true },
    tooltip: {
      trigger: 'item',
      formatter: (params: { name: string; value: number }) => `${params.name}<br/>${params.value}편`,
    },
    xAxis: horizontal ? value : category,
    yAxis: horizontal ? category : value,
    series: [
      {
        type: 'bar',
        data: items.map((item) => item.count),
        barMaxWidth: 28,
        itemStyle: { color: palette.bar, borderRadius: horizontal ? [0, 4, 4, 0] : [4, 4, 0, 0] },
        emphasis: { itemStyle: { opacity: 0.85 } },
      },
    ],
  }
}

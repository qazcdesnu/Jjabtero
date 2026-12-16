<!-- @doc: knowledge/semantic/design/LibraryStats.md#5-화면 -->
<script setup lang="ts">
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { init, use, type ECharts } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { computed, onMounted, onUnmounted, ref, shallowRef, watch } from 'vue'
import type { StatItem } from './api'
import { STATS_PALETTE, barOption, chartHeight } from './statsOption'

use([BarChart, GridComponent, TooltipComponent, CanvasRenderer])

const props = withDefaults(
  defineProps<{
    items: StatItem[]
    horizontal?: boolean
    label?: (item: StatItem) => string
    // 누를 수 있는 막대인지. 없으면 어떤 막대도 누를 수 없다
    clickable?: (item: StatItem) => boolean
  }>(),
  { horizontal: false, label: undefined, clickable: undefined },
)
const emit = defineEmits<{ pick: [item: StatItem] }>()

const container = ref<HTMLDivElement | null>(null)
const chart = shallowRef<ECharts | null>(null)
const height = computed(() => chartHeight(props.items.length, props.horizontal))
const dark = window.matchMedia('(prefers-color-scheme: dark)')
let resizer: ResizeObserver | null = null

function draw(): void {
  if (!chart.value) return
  const palette = dark.matches ? STATS_PALETTE.dark : STATS_PALETTE.light
  chart.value.setOption(barOption(props.items, props.horizontal, palette, props.label), true)
}

watch(() => [props.items, props.horizontal], draw)
watch(height, () => chart.value?.resize())

onMounted(() => {
  if (!container.value) return
  chart.value = init(container.value)
  chart.value.on('click', (params) => {
    const item = props.items[params.dataIndex]
    if (item && props.clickable?.(item)) emit('pick', item)
  })
  // 누를 수 있는 막대에만 손 모양 커서를 보인다.
  chart.value.on('mouseover', (params) => {
    const item = props.items[params.dataIndex]
    chart.value?.getZr().setCursorStyle(item && props.clickable?.(item) ? 'pointer' : 'default')
  })
  resizer = new ResizeObserver(() => chart.value?.resize())
  resizer.observe(container.value)
  dark.addEventListener('change', draw)
  draw()
})

onUnmounted(() => {
  resizer?.disconnect()
  dark.removeEventListener('change', draw)
  chart.value?.dispose()
})
</script>

<template>
  <div ref="container" class="w-full" :style="{ height: `${height}px` }" />
</template>

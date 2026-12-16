<!-- @doc: knowledge/semantic/design/LibraryStats.md#5-화면 -->
<script setup lang="ts">
import Button from 'primevue/button'
import Chip from 'primevue/chip'
import Message from 'primevue/message'
import MultiSelect from 'primevue/multiselect'
import { computed, onMounted, watch } from 'vue'
import type { StatItem, TopPaper } from './api'
import { ITEM_TYPE_LABELS } from './labels'
import { emptyFilter, type LibraryFilter } from './libraryFilter'
import StatsBar from './StatsBar.vue'
import { createStatsState, statClickFilter, type StatSection } from './statsState'

const props = withDefaults(
  defineProps<{ tags?: string[]; allTags?: { name: string; count: number }[] }>(),
  { tags: () => [], allTags: () => [] },
)
const emit = defineEmits<{
  'update:tags': [names: string[]]
  untag: [name: string]
  filter: [filter: LibraryFilter]
  open: [paperId: number]
}>()
// 왼쪽 목록의 태그 선택과 같은 상태다. 여기서 고르면 왼쪽에도 반영된다.
const tagOptions = computed(() => props.allTags.map((tag) => ({ value: tag.name, label: `${tag.name} (${tag.count})` })))
const stats = createStatsState(() => props.tags)
const data = computed(() => stats.state.data)

interface ChartCard {
  title: string
  section: StatSection | null
  items: StatItem[]
  horizontal: boolean
  label?: (item: StatItem) => string
  note?: string
}

const charts = computed<ChartCard[]>(() => {
  const d = data.value
  if (!d) return []
  return [
    { title: '출판 연도별 논문 수', section: 'years', items: d.years, horizontal: false },
    { title: '서재에 담은 달별 논문 수', section: null, items: d.added, horizontal: false },
    {
      title: '다 읽은 달별 논문 수',
      section: null,
      items: d.finished,
      horizontal: false,
      note: d.finished_unknown ? `다 읽었지만 시각을 모르는 논문 ${d.finished_unknown}편은 빠져 있습니다.` : undefined,
    },
    {
      title: '항목 종류별 논문 수',
      section: 'item_types',
      items: d.item_types,
      horizontal: true,
      label: (item) => ITEM_TYPE_LABELS[String(item.key)] ?? item.label,
    },
    { title: '태그별 논문 수', section: 'tags', items: d.tags, horizontal: true },
    {
      title: 'OpenAlex 세부 학문별 논문 수',
      section: 'subfields',
      items: d.subfields,
      horizontal: true,
      label: (item) => (item.group ? `${item.label} (${item.group})` : item.label),
    },
    { title: '논문이 많은 저자 (상위 15명)', section: 'authors', items: d.authors, horizontal: true },
    { title: '논문이 많은 게재처 (상위 15곳)', section: 'venues', items: d.venues, horizontal: true },
  ]
})

const tables = computed<{ title: string; unit: string; rows: TopPaper[]; empty: string }[]>(() => {
  const d = data.value
  if (!d) return []
  return [
    {
      title: '서재 안에서 많이 인용된 논문',
      unit: '서재 안 인용',
      rows: d.cited_in_library,
      empty: '서재 논문끼리 인용한 것이 아직 없습니다. 인용 데이터를 가져오는 중일 수도 있습니다.',
    },
    { title: '전체 피인용이 많은 논문', unit: 'OpenAlex 피인용', rows: d.cited_overall, empty: '아직 없습니다. 인용 데이터를 가져오면 보입니다.' },
  ]
})

function filterFor(section: StatSection | null, item: StatItem): LibraryFilter | null {
  return section ? statClickFilter(section, item, { ...emptyFilter(), tags: [...props.tags] }) : null
}

function pick(section: StatSection | null, item: StatItem): void {
  const filter = filterFor(section, item)
  if (filter) emit('filter', filter)
}

watch(() => props.tags.join('\u0000'), () => stats.load())
onMounted(() => stats.load())
</script>

<template>
  <section class="flex flex-col gap-4 p-6">
    <header class="flex flex-wrap items-start justify-between gap-4">
      <div>
        <h2 class="text-xl font-semibold">서재 통계</h2>
        <p class="text-sm text-surface-500">서재 논문을 숫자로 봅니다. 막대나 숫자 칸을 누르면 그 조건으로 서재를 거릅니다.</p>
      </div>
      <div class="flex flex-wrap items-center gap-3">
        <MultiSelect
          :model-value="tags"
          :options="tagOptions"
          option-label="label"
          option-value="value"
          :placeholder="allTags.length ? '태그: 서재 전체' : '태그 없음'"
          :disabled="!allTags.length"
          :max-selected-labels="2"
          selected-items-label="태그 {0}개"
          filter
          filter-placeholder="태그 찾기"
          show-clear
          size="small"
          class="w-52"
          aria-label="통계에 셀 태그"
          @update:model-value="(names: string[] | null) => emit('update:tags', names ?? [])"
        />
        <Button icon="pi pi-refresh" label="다시 세기" size="small" severity="secondary" :loading="stats.state.loading" @click="stats.load()" />
      </div>
    </header>
    <div v-if="tags.length" class="flex flex-wrap items-center gap-2">
      <span class="text-xs text-surface-500">태그</span>
      <Chip v-for="tag in tags" :key="tag" :label="tag" icon="pi pi-tag" removable @remove="emit('untag', tag)" />
      <span class="text-xs text-surface-500">를 모두 가진 서재 논문만 셉니다.</span>
      <Button label="서재 전체 보기" size="small" text @click="emit('update:tags', [])" />
    </div>
    <Message v-if="stats.state.error" severity="error">{{ stats.state.error }}</Message>

    <template v-if="data">
      <div class="grid grid-cols-2 gap-3 sm:grid-cols-4 xl:grid-cols-8">
        <component
          :is="filterFor('summary', item) ? 'button' : 'div'"
          v-for="item in data.summary"
          :key="String(item.key)"
          :type="filterFor('summary', item) ? 'button' : undefined"
          class="flex flex-col gap-1 rounded border border-surface-200 bg-surface-0 p-3 text-left dark:border-surface-700 dark:bg-surface-900"
          :class="{ 'cursor-pointer hover:border-primary': filterFor('summary', item) }"
          @click="pick('summary', item)"
        >
          <span class="text-xs text-surface-500">{{ item.label }}</span>
          <span class="text-2xl font-semibold tabular-nums">{{ item.count }}</span>
        </component>
      </div>

      <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <section
          v-for="chart in charts"
          :key="chart.title"
          class="flex flex-col gap-2 rounded border border-surface-200 bg-surface-0 p-4 dark:border-surface-700 dark:bg-surface-900"
        >
          <h3 class="text-sm font-semibold">{{ chart.title }}</h3>
          <StatsBar
            v-if="chart.items.length"
            :items="chart.items"
            :horizontal="chart.horizontal"
            :label="chart.label"
            :clickable="(item: StatItem) => filterFor(chart.section, item) !== null"
            @pick="(item: StatItem) => pick(chart.section, item)"
          />
          <p v-else class="py-8 text-center text-sm text-surface-400">아직 없습니다.</p>
          <p v-if="chart.note" class="text-xs text-surface-500">{{ chart.note }}</p>
        </section>
      </div>

      <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <section
          v-for="table in tables"
          :key="table.title"
          class="flex flex-col gap-2 rounded border border-surface-200 bg-surface-0 p-4 dark:border-surface-700 dark:bg-surface-900"
        >
          <h3 class="text-sm font-semibold">{{ table.title }}</h3>
          <table v-if="table.rows.length" class="w-full text-sm">
            <thead>
              <tr class="text-left text-xs text-surface-500">
                <th class="py-1 font-normal">제목</th>
                <th class="py-1 text-right font-normal">{{ table.unit }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in table.rows" :key="row.paper_id" class="border-t border-surface-100 dark:border-surface-800">
                <td class="py-1.5 pr-3">
                  <button type="button" class="text-left hover:text-primary hover:underline" @click="emit('open', row.paper_id)">
                    {{ row.title }}
                  </button>
                </td>
                <td class="py-1.5 text-right tabular-nums">{{ row.count.toLocaleString() }}</td>
              </tr>
            </tbody>
          </table>
          <p v-else class="py-8 text-center text-sm text-surface-400">{{ table.empty }}</p>
        </section>
      </div>
    </template>
  </section>
</template>

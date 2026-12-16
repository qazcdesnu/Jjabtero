// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건

import type { Paper } from './api'

// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건
export interface LibraryFilter {
  text: string
  tags: string[]
  itemTypes: string[]
  readStatuses: string[]
  // OpenAlex 세부 학문 이름
  subfields: string[]
  yearFrom: number | null
  yearTo: number | null
}

// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건
export function emptyFilter(): LibraryFilter {
  return { text: '', tags: [], itemTypes: [], readStatuses: [], subfields: [], yearFrom: null, yearTo: null }
}

// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건
export function isFilterActive(filter: LibraryFilter): boolean {
  return (
    filter.text.trim() !== '' ||
    filter.tags.length > 0 ||
    filter.itemTypes.length > 0 ||
    filter.readStatuses.length > 0 ||
    filter.subfields.length > 0 ||
    filter.yearFrom !== null ||
    filter.yearTo !== null
  )
}

function haystack(paper: Paper): string {
  return [paper.title, ...paper.authors, paper.venue ?? '', paper.doi ?? '', ...paper.tags]
    .join('\n')
    .toLowerCase()
}

function matches(paper: Paper, filter: LibraryFilter, words: string[]): boolean {
  if (words.length > 0) {
    const text = haystack(paper)
    if (!words.every((word) => text.includes(word))) return false
  }
  if (!filter.tags.every((tag) => paper.tags.includes(tag))) return false
  if (filter.itemTypes.length > 0 && !filter.itemTypes.includes(paper.item_type)) return false
  if (filter.readStatuses.length > 0 && !filter.readStatuses.includes(paper.read_status)) return false
  if (filter.subfields.length > 0 && !(paper.subfield && filter.subfields.includes(paper.subfield))) return false
  if (filter.yearFrom !== null || filter.yearTo !== null) {
    if (paper.year === null) return false
    if (filter.yearFrom !== null && paper.year < filter.yearFrom) return false
    if (filter.yearTo !== null && paper.year > filter.yearTo) return false
  }
  return true
}

// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건
export function filterPapers(papers: Paper[], filter: LibraryFilter): Paper[] {
  const words = filter.text.trim().toLowerCase().split(/\s+/).filter((word) => word !== '')
  return papers.filter((paper) => matches(paper, filter, words))
}

// @doc: knowledge/semantic/design/LibraryFilter.md#2-필터-조건
export function tagCounts(papers: Paper[]): { name: string; count: number }[] {
  const counts = new Map<string, number>()
  for (const paper of papers) {
    for (const tag of paper.tags) {
      counts.set(tag, (counts.get(tag) ?? 0) + 1)
    }
  }
  return [...counts.entries()]
    .map(([name, count]) => ({ name, count }))
    .sort((a, b) => a.name.localeCompare(b.name))
}

// 서재 논문에 있는 세부 학문을 이름순으로 돌려준다. 학문 이름을 함께 보여 준다
// @doc: knowledge/semantic/design/LibraryFilter.md#4-화면
export function subfieldOptions(papers: Paper[]): { value: string; label: string }[] {
  const fields = new Map<string, string>()
  for (const paper of papers) {
    if (paper.subfield && !fields.has(paper.subfield)) fields.set(paper.subfield, paper.field ?? '')
  }
  return [...fields.entries()]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([value, field]) => ({ value, label: field ? `${value} (${field})` : value }))
}

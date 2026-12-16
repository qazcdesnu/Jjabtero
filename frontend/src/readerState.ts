// @doc: knowledge/semantic/design/Reader.md#6-화면

// @doc: knowledge/semantic/design/Reader.md#6-화면
export const ZOOM_STEPS = [0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3] as const

// @doc: knowledge/semantic/design/Reader.md#6-화면
export const PAGE_GAP = 16

// @doc: knowledge/semantic/design/Reader.md#6-화면
export interface PageSize {
  width: number
  height: number
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function nextZoom(current: number, direction: 1 | -1): number {
  if (direction > 0) return ZOOM_STEPS.find((step) => step > current + 1e-6) ?? ZOOM_STEPS[ZOOM_STEPS.length - 1]
  return [...ZOOM_STEPS].reverse().find((step) => step < current - 1e-6) ?? ZOOM_STEPS[0]
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function fitWidthScale(sizes: PageSize[], containerWidth: number, padding = 32): number {
  const widest = Math.max(...sizes.map((size) => size.width), 1)
  const scale = (containerWidth - padding) / widest
  return Math.min(Math.max(scale, ZOOM_STEPS[0]), ZOOM_STEPS[ZOOM_STEPS.length - 1])
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function pageTops(sizes: PageSize[], scale: number, gap = PAGE_GAP): number[] {
  const tops: number[] = []
  let top = gap
  for (const size of sizes) {
    tops.push(top)
    top += size.height * scale + gap
  }
  return tops
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function clampPage(page: number, total: number): number {
  if (total < 1) return 1
  return Math.min(Math.max(Math.round(page), 1), total)
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function pageAt(scrollTop: number, tops: number[]): number {
  let page = 1
  for (let index = 0; index < tops.length; index += 1) {
    if (tops[index] <= scrollTop + 1) page = index + 1
    else break
  }
  return page
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function visiblePages(
  scrollTop: number,
  viewportHeight: number,
  tops: number[],
  heights: number[],
  margin = 1,
): number[] {
  const bottom = scrollTop + viewportHeight
  const visible = tops
    .map((top, index) => ({ page: index + 1, top, end: top + heights[index] }))
    .filter((page) => page.end >= scrollTop && page.top <= bottom)
    .map((page) => page.page)
  if (visible.length === 0) return []
  const first = Math.max(visible[0] - margin, 1)
  const last = Math.min(visible[visible.length - 1] + margin, tops.length)
  return Array.from({ length: last - first + 1 }, (_, index) => first + index)
}

// @doc: knowledge/semantic/design/Reader.md#4-데이터
export function positionAt(scrollTop: number, tops: number[], heights: number[]): { page: number; offset: number } {
  const page = pageAt(scrollTop, tops)
  const height = heights[page - 1] || 1
  const offset = Math.min(Math.max((scrollTop - tops[page - 1]) / height, 0), 1)
  return { page, offset }
}

// @doc: knowledge/semantic/design/Reader.md#4-데이터
export function scrollTopFor(page: number, offset: number, tops: number[], heights: number[]): number {
  const index = clampPage(page, tops.length) - 1
  if (tops.length === 0) return 0
  return tops[index] + Math.min(Math.max(offset, 0), 1) * heights[index]
}

// @doc: knowledge/semantic/design/Reader.md#4-데이터
export const POSITION_SAVE_DELAY_MS = 2000

// @doc: knowledge/semantic/design/Reader.md#4-데이터
export function createPositionSaver<T>(save: (value: T) => Promise<void>, delay = POSITION_SAVE_DELAY_MS) {
  let pending: T | null = null
  let timer: ReturnType<typeof setTimeout> | undefined

  function flush(): Promise<void> {
    clearTimeout(timer)
    timer = undefined
    if (pending === null) return Promise.resolve()
    const value = pending
    pending = null
    return save(value).catch(() => undefined)
  }

  function schedule(value: T): void {
    pending = value
    clearTimeout(timer)
    timer = setTimeout(() => void flush(), delay)
  }

  return { schedule, flush }
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export const NOTE_BOX_WIDTH = 432
// @doc: knowledge/semantic/design/Reader.md#6-화면
export const NOTE_BOX_MIN_HEIGHT = 200

// @doc: knowledge/semantic/design/Reader.md#6-화면
export interface Viewport {
  left: number
  top: number
  width: number
  height: number
}

// @doc: knowledge/semantic/design/Reader.md#6-화면
export function notePlacement(
  anchor: { left: number; top: number },
  view: Viewport,
  width = NOTE_BOX_WIDTH,
  minHeight = NOTE_BOX_MIN_HEIGHT,
  gap = 8,
): { left: number; top: number; maxHeight: number } {
  // 오른쪽으로 넘치면 왼쪽으로 당긴다.
  const left = Math.max(view.left + gap, Math.min(anchor.left, view.left + view.width - width - gap))
  const bottom = view.top + view.height - gap
  let top = anchor.top + gap
  // 아래 공간이 좁으면 상자를 올려 최소 높이를 확보한다.
  if (bottom - top < minHeight) top = Math.max(view.top + gap, bottom - minHeight)
  return { left, top, maxHeight: Math.max(bottom - top, 0) }
}

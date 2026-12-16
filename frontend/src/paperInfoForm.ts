// 서지 정보 입력 칸(정보 고치기 창, 직접 추가 창이 함께 쓴다)
// @doc: knowledge/semantic/design/AddPaper.md#5-화면

import type { Paper, PaperInfo } from './api'

// 화면 입력 칸의 값. 저자는 한 줄에 한 명, 연도는 글자로 받는다
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export interface PaperInfoForm {
  title: string
  authorsText: string
  item_type: string
  year: string
  venue: string
  doi: string
  url: string
}

// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function emptyForm(): PaperInfoForm {
  return { title: '', authorsText: '', item_type: 'other', year: '', venue: '', doi: '', url: '' }
}

// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function formFromPaper(paper: Paper): PaperInfoForm {
  return {
    title: paper.title,
    authorsText: paper.authors.join('\n'),
    item_type: paper.item_type,
    year: paper.year === null ? '' : String(paper.year),
    venue: paper.venue ?? '',
    doi: paper.doi ?? '',
    url: paper.url ?? '',
  }
}

// 입력 칸의 문제. 없으면 빈 글자다
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function formProblem(form: PaperInfoForm): string {
  if (!form.title.trim()) return '제목을 적으세요.'
  const year = form.year.trim()
  if (year && !/^\d{1,4}$/.test(year)) return '연도는 숫자로 적으세요.'
  const doi = form.doi.trim()
  if (doi && !/10\.\S+\/\S+/.test(doi)) return 'DOI는 10.으로 시작하는 형식이어야 합니다.'
  return ''
}

// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function infoFromForm(form: PaperInfoForm): PaperInfo {
  const text = (value: string) => value.trim() || null
  const year = form.year.trim()
  return {
    title: form.title.trim(),
    authors: form.authorsText
      .split('\n')
      .map((name) => name.trim())
      .filter((name) => name !== ''),
    item_type: form.item_type,
    year: year ? Number(year) : null,
    venue: text(form.venue),
    doi: text(form.doi),
    url: text(form.url),
  }
}

// 항목 종류에 맞춘 게재처 칸의 이름
// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function venueLabel(itemType: string): string {
  if (itemType === 'book') return '출판사'
  if (itemType === 'book-chapter') return '책 제목'
  if (itemType === 'preprint' || itemType === 'report') return '게재처·시리즈'
  return '게재처'
}

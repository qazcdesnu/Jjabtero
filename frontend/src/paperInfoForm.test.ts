// @doc: knowledge/semantic/design/AddPaper.md#6-테스트

import { describe, expect, it } from 'vitest'
import type { Paper } from './api'
import { emptyForm, formFromPaper, formProblem, infoFromForm, venueLabel } from './paperInfoForm'

const paper = {
  id: 1,
  title: 'The Book',
  authors: ['Kim', 'Lee'],
  item_type: 'book',
  year: 2020,
  venue: null,
  doi: null,
  url: 'https://example.org',
  tags: [],
} as unknown as Paper

describe('paperInfoForm', () => {
  it('논문을 입력 칸으로 바꾸고 다시 서지 정보로 바꾼다', () => {
    const form = formFromPaper(paper)
    expect(form).toEqual({
      title: 'The Book',
      authorsText: 'Kim\nLee',
      item_type: 'book',
      year: '2020',
      venue: '',
      doi: '',
      url: 'https://example.org',
    })
    expect(infoFromForm({ ...form, authorsText: ' Kim \n\n Lee ', venue: ' MIT Press ' })).toEqual({
      title: 'The Book',
      authors: ['Kim', 'Lee'],
      item_type: 'book',
      year: 2020,
      venue: 'MIT Press',
      doi: null,
      url: 'https://example.org',
    })
  })

  it('빈 제목, 숫자가 아닌 연도, 형식이 틀린 DOI를 알린다', () => {
    expect(formProblem(emptyForm())).toBe('제목을 적으세요.')
    const ok = { ...emptyForm(), title: 'A' }
    expect(formProblem(ok)).toBe('')
    expect(formProblem({ ...ok, year: '20a0' })).toContain('연도')
    expect(formProblem({ ...ok, doi: 'abc' })).toContain('DOI')
    expect(formProblem({ ...ok, doi: 'https://doi.org/10.1000/xyz' })).toBe('')
    expect(infoFromForm({ ...ok, year: ' ' }).year).toBeNull()
  })

  it('항목 종류에 맞춰 게재처 칸 이름을 바꾼다', () => {
    expect(venueLabel('book')).toBe('출판사')
    expect(venueLabel('book-chapter')).toBe('책 제목')
    expect(venueLabel('report')).toBe('게재처·시리즈')
    expect(venueLabel('journal-article')).toBe('게재처')
  })
})

// @doc: docs/design/AddPaper.md#6-테스트

import { describe, expect, it } from 'vitest'
import { splitAuthors, titleFrom } from './pdfInfo'

describe('pdfInfo', () => {
  it('쓸 만한 문서 제목을 쓰고, 파일 이름 같은 제목이면 파일 이름에서 .pdf를 뺀다', () => {
    expect(titleFrom(' Deep Learning ', 'dl.pdf')).toBe('Deep Learning')
    expect(titleFrom('draft_v3.docx', 'Working Paper 12.PDF')).toBe('Working Paper 12')
    expect(titleFrom('Microsoft Word - paper', 'paper.pdf')).toBe('paper')
    expect(titleFrom('', 'book.pdf')).toBe('book')
    expect(titleFrom(undefined, 'book.pdf')).toBe('book')
  })

  it('저자를 ;, and, &로 나누고 쉼표는 나누지 않는다', () => {
    expect(splitAuthors('Ian Goodfellow; Yoshua Bengio and Aaron Courville')).toEqual([
      'Ian Goodfellow',
      'Yoshua Bengio',
      'Aaron Courville',
    ])
    expect(splitAuthors('Smith, John & Doe, Jane')).toEqual(['Smith, John', 'Doe, Jane'])
    expect(splitAuthors('')).toEqual([])
    expect(splitAuthors(null)).toEqual([])
  })
})

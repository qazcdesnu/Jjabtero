// @doc: docs/design/AddPaper.md#6-테스트

import { describe, expect, it, vi } from 'vitest'
import { DuplicatePaperError, type Paper } from './api'
import { createAddPaperState } from './addPaperState'

function setup() {
  const deps = {
    readPdfInfo: vi.fn().mockResolvedValue({ title: 'Deep Learning', authors: ['Ian Goodfellow', 'Yoshua Bengio'], pages: 800 }),
    addPaper: vi.fn(async (input: object) => ({ id: 5, ...input }) as unknown as Paper),
    uploadPdf: vi.fn().mockResolvedValue({}),
    deletePaper: vi.fn().mockResolvedValue(undefined),
  }
  return { add: createAddPaperState(deps), deps }
}

const book = new File(['%PDF-1.7'], 'dl.pdf', { type: 'application/pdf' })

describe('createAddPaperState', () => {
  it('PDF를 고르면 빈 제목·저자 칸만 채우고 쪽 수를 둔다', async () => {
    const { add } = setup()
    await add.pickFile(book)
    expect(add.state.form.title).toBe('Deep Learning')
    expect(add.state.form.authorsText).toBe('Ian Goodfellow\nYoshua Bengio')
    expect(add.state.pages).toBe(800)

    add.reset()
    add.state.form.title = '심층 학습'
    await add.pickFile(book)
    expect(add.state.form.title).toBe('심층 학습')
  })

  it('늦게 끝난 PDF 읽기는 빼거나 새로 고른 뒤의 칸을 덮지 않는다', async () => {
    const { add, deps } = setup()
    let finish: (value: unknown) => void = () => {}
    deps.readPdfInfo.mockReturnValueOnce(new Promise((resolve) => (finish = resolve)))
    const reading = add.pickFile(book)
    add.clearFile()
    finish({ title: 'Late', authors: [], pages: 1 })
    await reading
    expect(add.state.form.title).toBe('')
    expect(add.state.reading).toBe(false)
  })

  it('항목을 만들고 PDF를 올린다', async () => {
    const { add, deps } = setup()
    await add.pickFile(book)
    add.state.form.item_type = 'book'
    add.state.tagsText = '책, 딥러닝, 책'
    const paper = await add.submit()
    expect(paper?.id).toBe(5)
    expect(deps.addPaper).toHaveBeenCalledWith(
      expect.objectContaining({ title: 'Deep Learning', item_type: 'book', tags: ['책', '딥러닝'] }),
    )
    expect(deps.uploadPdf).toHaveBeenCalledWith(5, book)
  })

  it('PDF 없이도 만들고, 제목이 없으면 만들지 않는다', async () => {
    const { add, deps } = setup()
    expect(await add.submit()).toBeNull()
    expect(deps.addPaper).not.toHaveBeenCalled()
    add.state.form.title = '종이책'
    expect((await add.submit())?.id).toBe(5)
    expect(deps.uploadPdf).not.toHaveBeenCalled()
  })

  it('PDF 올리기가 실패하면 만든 항목을 지우고 오류를 보인다', async () => {
    const { add, deps } = setup()
    await add.pickFile(book)
    deps.uploadPdf.mockRejectedValueOnce(new Error('PDF가 100MB를 넘습니다.'))
    expect(await add.submit()).toBeNull()
    expect(deps.deletePaper).toHaveBeenCalledWith(5)
    expect(add.state.error).toContain('100MB')
    expect(add.state.saving).toBe(false)
  })

  it('같은 DOI가 있으면 그 항목 ID를 둔다', async () => {
    const { add, deps } = setup()
    add.state.form.title = 'A'
    deps.addPaper.mockRejectedValueOnce(new DuplicatePaperError(3))
    expect(await add.submit()).toBeNull()
    expect(add.state.duplicateId).toBe(3)
  })
})

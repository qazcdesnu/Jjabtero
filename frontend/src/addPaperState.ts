// 직접 추가 창의 상태와 동작
// @doc: docs/design/AddPaper.md#5-화면

import { reactive } from 'vue'
import { DuplicatePaperError, addPaper, deletePaper, uploadPdf, type Paper } from './api'
import { emptyForm, formProblem, infoFromForm } from './paperInfoForm'
import { readPdfInfo } from './pdfInfo'

// @doc: docs/design/AddPaper.md#5-화면
export function createAddPaperState(deps = { readPdfInfo, addPaper, uploadPdf, deletePaper }) {
  const state = reactive({
    form: emptyForm(),
    tagsText: '',
    file: null as File | null,
    pages: null as number | null,
    reading: false,
    saving: false,
    error: '',
    // 같은 DOI로 이미 서재에 있는 항목
    duplicateId: null as number | null,
  })
  // 늦게 끝난 PDF 읽기가 새로 고른 파일의 정보를 덮지 않게 한다
  let round = 0

  function reset(): void {
    round += 1
    Object.assign(state, {
      form: emptyForm(),
      tagsText: '',
      file: null,
      pages: null,
      reading: false,
      saving: false,
      error: '',
      duplicateId: null,
    })
  }

  // PDF를 고르면 정보를 읽어 빈 제목·저자 칸만 채운다
  async function pickFile(file: File): Promise<void> {
    const mine = (round += 1)
    state.file = file
    state.pages = null
    state.error = ''
    state.reading = true
    try {
      const info = await deps.readPdfInfo(file)
      if (mine !== round) return
      state.pages = info.pages
      if (!state.form.title.trim()) state.form.title = info.title
      if (!state.form.authorsText.trim()) state.form.authorsText = info.authors.join('\n')
    } finally {
      if (mine === round) state.reading = false
    }
  }

  function clearFile(): void {
    round += 1
    state.file = null
    state.pages = null
    state.reading = false
  }

  function problem(): string {
    return formProblem(state.form)
  }

  // 항목을 만들고, PDF가 있으면 올린다. 올리기가 실패하면 만든 항목을 지운다.
  async function submit(): Promise<Paper | null> {
    if (problem() || state.saving) return null
    state.saving = true
    state.error = ''
    state.duplicateId = null
    try {
      const tags = [...new Set(state.tagsText.split(',').map((tag) => tag.trim()).filter((tag) => tag !== ''))]
      const paper = await deps.addPaper({ ...infoFromForm(state.form), tags })
      if (state.file) {
        try {
          await deps.uploadPdf(paper.id, state.file)
        } catch (error) {
          await deps.deletePaper(paper.id).catch(() => undefined)
          state.error = `PDF를 올리지 못해 추가하지 않았습니다: ${error instanceof Error ? error.message : String(error)}`
          return null
        }
      }
      return paper
    } catch (error) {
      if (error instanceof DuplicatePaperError) {
        state.duplicateId = error.paperId
        state.error = '같은 DOI의 항목이 이미 서재에 있습니다.'
      } else {
        state.error = error instanceof Error ? error.message : String(error)
      }
      return null
    } finally {
      state.saving = false
    }
  }

  return { state, reset, pickFile, clearFile, problem, submit }
}

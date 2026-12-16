// 직접 추가 창의 상태와 동작
// @doc: knowledge/semantic/design/AddPaper.md#5-화면

import { reactive } from 'vue'
import { DuplicatePaperError, addPaper, deletePaper, lookupDoi, uploadPdf, type Paper, type SearchResult } from './api'
import { emptyForm, formProblem, infoFromForm, type PaperInfoForm } from './paperInfoForm'
import { readPdfInfo } from './pdfInfo'

// @doc: knowledge/semantic/design/AddPaper.md#5-화면
export function createAddPaperState(deps = { readPdfInfo, addPaper, uploadPdf, deletePaper, lookupDoi }) {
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
    lookingUp: false,
    lookupMessage: '',
  })
  // PDF 정보로 채운 칸의 값. 사용자가 고치지 않은 이 칸은 DOI 정보가 바꿀 수 있다
  let prefilled: Partial<PaperInfoForm> = {}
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
      lookingUp: false,
      lookupMessage: '',
    })
    prefilled = {}
  }

  // 비었거나 PDF 정보로 채운 그대로인 칸이면 참이다
  function open(field: keyof PaperInfoForm): boolean {
    const value = state.form[field]
    return !value.trim() || (field === 'item_type' ? value === 'other' : prefilled[field] === value)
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
      const values: Partial<PaperInfoForm> = { title: info.title, authorsText: info.authors.join('\n'), doi: info.doi ?? '' }
      for (const [field, value] of Object.entries(values) as [keyof PaperInfoForm, string][]) {
        if (value && !state.form[field].trim()) {
          state.form[field] = value
          prefilled[field] = value
        }
      }
    } finally {
      if (mine === round) state.reading = false
    }
  }

  // DOI의 정보를 OpenAlex에서 받아 빈칸(PDF 정보로 채운 칸 포함)만 채운다
  async function fillFromDoi(): Promise<void> {
    const doi = state.form.doi.trim()
    if (!doi || state.lookingUp) return
    state.lookingUp = true
    state.lookupMessage = ''
    state.duplicateId = null
    try {
      const found: SearchResult = await deps.lookupDoi(doi)
      const values: Partial<PaperInfoForm> = {
        title: found.title,
        authorsText: found.authors.join('\n'),
        item_type: found.item_type,
        year: found.year === null ? '' : String(found.year),
        venue: found.venue ?? '',
        url: found.url ?? '',
      }
      const filled: string[] = []
      for (const [field, value] of Object.entries(values) as [keyof PaperInfoForm, string][]) {
        if (value && open(field) && state.form[field] !== value) {
          state.form[field] = value
          delete prefilled[field]
          filled.push(field)
        }
      }
      if (found.library_paper_id !== null) {
        state.duplicateId = found.library_paper_id
        state.lookupMessage = '이 DOI의 항목이 이미 서재에 있습니다.'
      } else {
        state.lookupMessage = filled.length ? `OpenAlex 정보로 ${filled.length}칸을 채웠습니다.` : '채울 빈칸이 없습니다.'
      }
    } catch (error) {
      state.lookupMessage = error instanceof Error ? error.message : String(error)
    } finally {
      state.lookingUp = false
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

  return { state, reset, pickFile, clearFile, fillFromDoi, problem, submit }
}

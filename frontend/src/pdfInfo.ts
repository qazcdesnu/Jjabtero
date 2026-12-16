// 고른 로컬 PDF에서 서지 정보를 읽는다(직접 추가 창의 미리 채우기)
// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기

// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기
export interface PdfInfo {
  title: string
  authors: string[]
  pages: number | null
  // 앞쪽 두 쪽의 글에서 찾은 DOI
  doi: string | null
}

const JUNK_TITLE = /(\.(pdf|docx?|tex|dvi)$)|^microsoft word\s*-|^untitled$/i

// 문서 정보의 제목이 쓸 만하면 그것을, 아니면 파일 이름에서 .pdf를 뺀 글을 쓴다
// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기
export function titleFrom(infoTitle: unknown, fileName: string): string {
  const title = typeof infoTitle === 'string' ? infoTitle.trim() : ''
  if (title && !JUNK_TITLE.test(title)) return title
  return fileName.replace(/\.pdf$/i, '').trim()
}

// 문서 정보의 저자를 ;, and, &로 나눈다. 쉼표는 "성, 이름"과 헷갈려 나누지 않는다
// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기
export function splitAuthors(infoAuthor: unknown): string[] {
  if (typeof infoAuthor !== 'string') return []
  return infoAuthor
    .split(/\s*;\s*|\s+and\s+|\s*&\s*/i)
    .map((name) => name.trim())
    .filter((name) => name !== '')
}

// 글에서 처음 나오는 DOI를 찾는다. 끝의 마침표, 쉼표, 닫는 괄호는 뺀다
// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기
export function findDoi(text: string): string | null {
  const found = /\b10\.\d{4,9}\/\S+/.exec(text)
  return found ? found[0].replace(/[.,;:)\]}>'"]+$/, '') : null
}

// pdf.js로 문서 정보, 쪽 수, 앞쪽 두 쪽의 DOI를 읽는다. 읽지 못하면 파일 이름만 제목으로 쓴다.
// pdf.js는 여기서 불러, 첫 화면 번들에 넣지 않는다.
// @doc: knowledge/semantic/design/AddPaper.md#3-pdf-정보-읽기
export async function readPdfInfo(file: File): Promise<PdfInfo> {
  try {
    const [{ getDocument, GlobalWorkerOptions }, { default: workerUrl }] = await Promise.all([
      import('pdfjs-dist'),
      import('pdfjs-dist/build/pdf.worker.min.mjs?url'),
    ])
    GlobalWorkerOptions.workerSrc = workerUrl
    const task = getDocument({ data: new Uint8Array(await file.arrayBuffer()) })
    try {
      const pdf = await task.promise
      const { info } = (await pdf.getMetadata()) as { info: Record<string, unknown> }
      let text = ''
      for (let page = 1; page <= Math.min(2, pdf.numPages); page += 1) {
        const content = await (await pdf.getPage(page)).getTextContent()
        text += content.items.map((item) => ('str' in item ? item.str : '')).join(' ') + '\n'
      }
      return {
        title: titleFrom(info?.Title, file.name),
        authors: splitAuthors(info?.Author),
        pages: pdf.numPages,
        doi: findDoi(text),
      }
    } finally {
      void task.destroy()
    }
  } catch {
    return { title: titleFrom(null, file.name), authors: [], pages: null, doi: null }
  }
}

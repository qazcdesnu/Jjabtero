// @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
// @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
// @doc: knowledge/semantic/design/LibraryView.md#4-테스트
// @doc: knowledge/semantic/design/ReadingStatus.md#4-테스트
// @doc: knowledge/semantic/design/DriveSync.md#9-테스트
// @doc: knowledge/semantic/design/Settings.md#5-테스트
// @doc: knowledge/semantic/design/Citations.md#7-테스트
// @doc: knowledge/semantic/design/Reader.md#8-테스트
// @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
// @doc: knowledge/semantic/design/AddPaper.md#6-테스트

import { afterEach, describe, expect, it, vi } from 'vitest'
import {
  DuplicatePaperError,
  PaperNotFoundError,
  addPaper,
  deletePaper,
  disconnectDrive,
  driveConnectUrl,
  fetchDriveStatus,
  resolveDrive,
  syncDrive,
  listPapers,
  fetchHealth,
  searchPapers,
  toPaperInput,
  updateReading,
  updatePaperInfo,
  fetchSettings,
  saveSettings,
  fetchCitationStatus,
  refreshCitations,
  fetchOpenPdf,
  fetchPdfAlternatives,
  NoOpenPdfError,
  uploadPdf,
  fetchPosition,
  savePosition,
  listAnnotations,
  createAnnotation,
  updateAnnotation,
  deleteAnnotation,
  pdfUrl,
  listPdfVersions,
  listAvailablePdfVersions,
  fetchPdfVersion,
  selectPdfVersion,
  type SearchResult,
} from './api'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('fetchHealth', () => {
  it('성공 응답이면 상태를 돌려준다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ status: 'ok', version: '1.0.0' }), { status: 200 }),
    )
    vi.stubGlobal('fetch', fetchMock)

    await expect(fetchHealth()).resolves.toEqual({ status: 'ok', version: '1.0.0' })
    expect(fetchMock).toHaveBeenCalledWith('/api/health')
  })

  it('실패 응답이면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 503 })))

    await expect(fetchHealth()).rejects.toThrow('503')
  })
})

const result: SearchResult = {
  source: 'openalex',
  source_id: 'W1',
  title: 'Attention Is All You Need',
  authors: ['Ashish Vaswani'],
  item_type: 'preprint',
  year: 2017,
  venue: 'arXiv',
  doi: '10.48550/arxiv.1706.03762',
  url: 'https://arxiv.org/abs/1706.03762',
  library_paper_id: null,
}

describe('searchPapers', () => {
  it('검색어, 검색 방식, 검색원을 질의로 보내고 응답을 돌려준다', async () => {
    const fetchMock = vi
      .fn()
      .mockImplementation(async () => new Response(JSON.stringify({ results: [result], errors: [] })))
    vi.stubGlobal('fetch', fetchMock)

    await expect(searchPapers('attention need', ['openalex', 'arxiv'])).resolves.toEqual({
      results: [result],
      errors: [],
    })
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/search?q=attention+need&mode=all&sources=openalex&sources=arxiv',
    )
    await searchPapers('Robeyns', ['arxiv'], 'author')
    expect(fetchMock).toHaveBeenLastCalledWith('/api/search?q=Robeyns&mode=author&sources=arxiv')
  })

  it('실패 응답이면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 422 })))

    await expect(searchPapers('x', ['openalex'])).rejects.toThrow('422')
  })
})

describe('addPaper', () => {
  const input = toPaperInput(result, [])

  it('성공하면 저장된 논문을 돌려준다', async () => {
    const paper = { ...input, id: 1, created_at: 'now', updated_at: 'now' }
    const fetchMock = vi
      .fn()
      .mockResolvedValue(new Response(JSON.stringify(paper), { status: 201 }))
    vi.stubGlobal('fetch', fetchMock)

    await expect(addPaper(input)).resolves.toEqual(paper)
    expect(fetchMock).toHaveBeenCalledWith('/api/papers', expect.objectContaining({ method: 'POST' }))
  })

  it('409면 이미 있는 논문 ID를 담은 DuplicatePaperError를 던진다', async () => {
    const body = { detail: { message: 'dup', paper_id: 7 } }
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status: 409 })),
    )

    const error = await addPaper(input).catch((caught: unknown) => caught)
    expect(error).toBeInstanceOf(DuplicatePaperError)
    expect((error as DuplicatePaperError).paperId).toBe(7)
  })

  it('그 밖의 실패면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))

    await expect(addPaper(input)).rejects.toThrow('500')
  })
})

describe('toPaperInput', () => {
  it('검색 결과를 입력으로 바꾸고 태그의 공백·빈 값·중복을 정리한다', () => {
    expect(toPaperInput(result, [' nlp', ' ', 'transformer ', 'nlp'])).toEqual({
      title: 'Attention Is All You Need',
      authors: ['Ashish Vaswani'],
      item_type: 'preprint',
      year: 2017,
      venue: 'arXiv',
      doi: '10.48550/arxiv.1706.03762',
      url: 'https://arxiv.org/abs/1706.03762',
      tags: ['nlp', 'transformer'],
      openalex_id: 'W1',
    })
  })
})

describe('listPapers', () => {
  it('서재 목록을 돌려준다', async () => {
    const papers = [{ id: 1, title: 'A' }]
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(papers)))
    vi.stubGlobal('fetch', fetchMock)

    await expect(listPapers()).resolves.toEqual(papers)
    expect(fetchMock).toHaveBeenCalledWith('/api/papers')
  })

  it('실패 응답이면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))

    await expect(listPapers()).rejects.toThrow('500')
  })
})

describe('deletePaper', () => {
  it('204면 끝난다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }))
    vi.stubGlobal('fetch', fetchMock)

    await expect(deletePaper(3)).resolves.toBeUndefined()
    expect(fetchMock).toHaveBeenCalledWith('/api/papers/3', { method: 'DELETE' })
  })

  it('404면 PaperNotFoundError를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 404 })))

    await expect(deletePaper(3)).rejects.toBeInstanceOf(PaperNotFoundError)
  })

  it('그 밖의 실패면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))

    await expect(deletePaper(3)).rejects.toThrow('500')
  })
})

describe('updateReading', () => {
  it('보낸 항목을 PATCH로 보내고 바뀐 논문을 돌려준다', async () => {
    const changed = { id: 3, read_status: 'read' }
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(changed)))
    vi.stubGlobal('fetch', fetchMock)

    await expect(updateReading(3, { read_status: 'read' })).resolves.toEqual(changed)
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/papers/3',
      expect.objectContaining({ method: 'PATCH', body: JSON.stringify({ read_status: 'read' }) }),
    )
  })

  it('404면 PaperNotFoundError를, 그 밖의 실패면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 404 })))
    await expect(updateReading(3, { note: 'x' })).rejects.toBeInstanceOf(PaperNotFoundError)

    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))
    await expect(updateReading(3, { note: 'x' })).rejects.toThrow('500')
  })
})

describe('updatePaperInfo', () => {
  const info = { title: 'B', authors: [], item_type: 'book', year: null, venue: null, doi: null, url: null }

  it('서지 정보를 PUT으로 보내고 바뀐 논문을 돌려준다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ id: 3, ...info })))
    vi.stubGlobal('fetch', fetchMock)
    await expect(updatePaperInfo(3, info)).resolves.toMatchObject({ id: 3, title: 'B' })
    expect(fetchMock).toHaveBeenCalledWith('/api/papers/3', expect.objectContaining({ method: 'PUT', body: JSON.stringify(info) }))
  })

  it('404는 PaperNotFoundError, 409는 이미 있는 논문 ID를 담은 DuplicatePaperError다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 404 })))
    await expect(updatePaperInfo(3, info)).rejects.toBeInstanceOf(PaperNotFoundError)
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: { paper_id: 7 } }), { status: 409 })))
    await expect(updatePaperInfo(3, info)).rejects.toMatchObject({ paperId: 7 })
  })
})

describe('드라이브 API', () => {
  const ok = { state: 'idle', message: '', last_synced_at: null, pending: false, data_version: 0 }

  it('상태, 동기화, 충돌 풀기, 연결 해제를 부른다', async () => {
    const fetchMock = vi.fn().mockImplementation(async () => new Response(JSON.stringify(ok)))
    vi.stubGlobal('fetch', fetchMock)

    await expect(fetchDriveStatus()).resolves.toEqual(ok)
    await syncDrive()
    await resolveDrive('remote')
    await disconnectDrive()
    expect(fetchMock.mock.calls.map((call) => call[0])).toEqual([
      '/api/drive/status',
      '/api/drive/sync',
      '/api/drive/resolve',
      '/api/drive/disconnect',
    ])
    expect(fetchMock.mock.calls[2][1]).toMatchObject({ method: 'POST', body: JSON.stringify({ choice: 'remote' }) })
  })

  it('실패 응답이면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))
    await expect(syncDrive()).rejects.toThrow('500')
  })

  it('연결 주소에 돌아올 주소를 담는다', () => {
    expect(driveConnectUrl('http://localhost:5173/')).toBe(
      '/api/drive/connect?return_to=http%3A%2F%2Flocalhost%3A5173%2F',
    )
  })
})


describe('fetchSettings', () => {
  it('설정 목록을 돌려준다', async () => {
    const items = [{ key: 'citing_limit', value: 10 }]
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(items)))
    vi.stubGlobal('fetch', fetchMock)

    await expect(fetchSettings()).resolves.toEqual(items)
    expect(fetchMock).toHaveBeenCalledWith('/api/settings')
  })
})

describe('saveSettings', () => {
  it('바꿀 항목을 PUT으로 보낸다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify([])))
    vi.stubGlobal('fetch', fetchMock)

    await saveSettings({ citing_limit: 20 })
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/settings',
      expect.objectContaining({ method: 'PUT', body: JSON.stringify({ citing_limit: 20 }) }),
    )
  })

  it('422면 서버가 준 이유를 담은 오류를 던진다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: '1~1000 사이' }), { status: 422 })),
    )
    await expect(saveSettings({ citing_limit: 0 })).rejects.toThrow('1~1000 사이')
  })
})

describe('toPaperInput의 OpenAlex ID', () => {
  it('OpenAlex 결과면 source_id를, 아니면 null을 넣는다', () => {
    const base = { source: 'openalex', source_id: 'https://openalex.org/W1', title: 't', authors: [], item_type: 'other', year: null, venue: null, doi: null, url: null, library_paper_id: null }
    expect(toPaperInput(base, []).openalex_id).toBe('https://openalex.org/W1')
    expect(toPaperInput({ ...base, source: 'arxiv', source_id: '1706.03762' }, []).openalex_id).toBeNull()
  })
})

describe('인용 데이터 API', () => {
  it('상태를 읽고 새로 받기를 POST로 보낸다', async () => {
    const status = { papers: 1, linked: 1, not_found: 0, fetched: 1, s2_checked: 1, running: false, last_run: null, error: '' }
    const fetchMock = vi.fn().mockImplementation(async () => new Response(JSON.stringify(status)))
    vi.stubGlobal('fetch', fetchMock)

    await expect(fetchCitationStatus()).resolves.toEqual(status)
    await refreshCitations()
    expect(fetchMock).toHaveBeenNthCalledWith(1, '/api/citations/status', undefined)
    expect(fetchMock).toHaveBeenNthCalledWith(2, '/api/citations/refresh', { method: 'POST' })
  })

  it('실패하면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 500 })))
    await expect(fetchCitationStatus()).rejects.toThrow('500')
  })
})

describe('PDF API', () => {
  it('공개 PDF 받기는 POST, 올리기는 PDF 본문을 PUT으로 보낸다', async () => {
    const info = { paper_id: 3, sha256: 'a', size: 1, source: 'upload', source_url: null, stored_in_drive: true }
    const fetchMock = vi.fn().mockImplementation(async () => new Response(JSON.stringify(info)))
    vi.stubGlobal('fetch', fetchMock)
    const file = new Blob(['%PDF-'])

    await expect(fetchOpenPdf(3)).resolves.toEqual(info)
    await uploadPdf(3, file)
    expect(fetchMock).toHaveBeenNthCalledWith(1, '/api/papers/3/pdf/fetch', { method: 'POST' })
    expect(fetchMock).toHaveBeenNthCalledWith(2, '/api/papers/3/pdf', expect.objectContaining({ method: 'PUT', body: file }))
  })

  it('실패하면 서버의 detail을 오류로 던진다', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: 'PDF 파일이 아닙니다.' }), { status: 415 })),
    )
    await expect(uploadPdf(3, new Blob(['x']))).rejects.toThrow('PDF 파일이 아닙니다.')
  })

  it('공개 PDF가 없으면 NoOpenPdfError를 던지고, 공개판 ID를 주면 본문으로 보내며, 공개판 후보를 읽는다', async () => {
    const missing = JSON.stringify({ detail: '공개된 PDF를 찾지 못했습니다. PDF를 직접 올려 주세요.' })
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(missing, { status: 404 })))
    await expect(fetchOpenPdf(3)).rejects.toBeInstanceOf(NoOpenPdfError)
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: '논문이 없습니다: 3' }), { status: 404 })))
    await expect(fetchOpenPdf(3)).rejects.not.toBeInstanceOf(NoOpenPdfError)

    const fetchMock = vi.fn().mockImplementation(async () => new Response(JSON.stringify([]), { status: 200 }))
    vi.stubGlobal('fetch', fetchMock)
    await fetchOpenPdf(3, 'W2')
    expect(fetchMock).toHaveBeenLastCalledWith(
      '/api/papers/3/pdf/fetch',
      expect.objectContaining({ method: 'POST', body: JSON.stringify({ openalex_id: 'W2' }) }),
    )
    await expect(fetchPdfAlternatives(3)).resolves.toEqual([])
    expect(fetchMock).toHaveBeenLastCalledWith('/api/papers/3/pdf/alternatives')
  })
})

describe('읽던 위치 API', () => {
  it('저장한 위치가 없으면(204) null, 있으면 위치를 돌려준다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(null, { status: 204 })))
    await expect(fetchPosition(3)).resolves.toBeNull()
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(JSON.stringify({ page: 2, offset: 0.5, zoom: 1, updated_at: 'now' }))),
    )
    await expect(fetchPosition(3)).resolves.toEqual({ page: 2, offset: 0.5, zoom: 1 })
  })

  it('위치를 PUT으로 저장한다', async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response('{}'))
    vi.stubGlobal('fetch', fetchMock)
    await savePosition(3, { page: 2, offset: 0.5, zoom: 1 })
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/papers/3/position',
      expect.objectContaining({ method: 'PUT', body: JSON.stringify({ page: 2, offset: 0.5, zoom: 1 }) }),
    )
  })
})

describe('주석 API', () => {
  it('목록, 만들기, 고치기, 지우기 요청을 보낸다', async () => {
    const fetchMock = vi.fn().mockImplementation(async (_url: string, init?: RequestInit) =>
      init?.method === 'DELETE' ? new Response(null, { status: 204 }) : new Response('[]'),
    )
    vi.stubGlobal('fetch', fetchMock)
    const input = { kind: 'highlight' as const, page: 1, rects: [{ x: 0, y: 0, w: 0.1, h: 0.1 }], color: 'blue' }

    await listAnnotations(3)
    await createAnnotation(3, input)
    await updateAnnotation(7, { note: '메모' })
    await deleteAnnotation(7)
    expect(fetchMock.mock.calls.map((call) => [call[0], call[1]?.method])).toEqual([
      ['/api/papers/3/annotations', undefined],
      ['/api/papers/3/annotations', 'POST'],
      ['/api/annotations/7', 'PATCH'],
      ['/api/annotations/7', 'DELETE'],
    ])
    expect(fetchMock.mock.calls[1][1].body).toBe(JSON.stringify(input))
  })

  it('실패하면 상태 코드를 담은 오류를 던진다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 404 })))
    await expect(deleteAnnotation(7)).rejects.toThrow('404')
  })
})

describe('PDF 판 API', () => {
  it('판 목록, 찾기, 받기, 고르기 요청을 보내고 판 질의를 붙인다', async () => {
    const fetchMock = vi.fn().mockImplementation(async () => new Response('[]'))
    vi.stubGlobal('fetch', fetchMock)
    const sha = 'a'.repeat(64)
    await listPdfVersions(3)
    await listAvailablePdfVersions(3)
    await fetchPdfVersion(3, 'arxiv:v2')
    await selectPdfVersion(3, sha)
    await fetchPosition(3, sha)
    await savePosition(3, { page: 1, offset: 0, zoom: 1 }, sha)
    await listAnnotations(3, sha)
    await createAnnotation(3, { kind: 'note', page: 1, rects: [{ x: 0, y: 0, w: 0.1, h: 0.1 }] }, sha)
    expect(fetchMock.mock.calls.map((call) => [call[0], call[1]?.method, call[1]?.body])).toEqual([
      ['/api/papers/3/pdf/versions', undefined, undefined],
      ['/api/papers/3/pdf/versions/available', undefined, undefined],
      ['/api/papers/3/pdf/fetch', 'POST', JSON.stringify({ version: 'arxiv:v2' })],
      ['/api/papers/3/pdf/selected', 'PUT', JSON.stringify({ sha256: sha })],
      [`/api/papers/3/position?version=${sha}`, undefined, undefined],
      [`/api/papers/3/position?version=${sha}`, 'PUT', JSON.stringify({ page: 1, offset: 0, zoom: 1 })],
      [`/api/papers/3/annotations?version=${sha}`, undefined, undefined],
      [`/api/papers/3/annotations?version=${sha}`, 'POST', expect.any(String)],
    ])
    expect([pdfUrl(3), pdfUrl(3, sha)]).toEqual(['/api/papers/3/pdf', `/api/papers/3/pdf?version=${sha}`])
  })

  it('실패하면 서버의 까닭을 오류로 낸다', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(JSON.stringify({ detail: '받아 두지 않은 판입니다.' }), { status: 404 })))
    await expect(selectPdfVersion(3, 'b'.repeat(64))).rejects.toThrow('받아 두지 않은 판입니다.')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', { status: 502 })))
    await expect(listAvailablePdfVersions(3)).rejects.toThrow('502')
  })
})

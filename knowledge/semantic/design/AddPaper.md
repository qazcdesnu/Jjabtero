# 직접 추가 설계

이 문서는 검색에 나오지 않는 자료(책, working paper, 미공개 원고 등)를 서재에 직접 넣는 방법을 정한다. 로컬 PDF로 넣기, 넣은 뒤 서지 정보 고치기, DOI로 정보 채우기다. 사용자가 요청했다([로드맵의 M9](../../prospective/Roadmap.md#m9-직접-추가)). 검색으로 넣는 방법은 [논문 검색과 추가 설계](PaperSearch.md)에, PDF 보관은 [PDF 리더 설계](Reader.md#2-pdf-가져오기)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 정한 것

- 서재의 "직접 추가" 버튼으로 창을 연다. 창에서 로컬 PDF를 고르고(고르지 않아도 된다) 제목, 저자, 연도, 게재처, 항목 종류, DOI, URL, 태그를 적어 넣는다. PDF를 고르면 PDF 안의 정보로 칸을 미리 채운다.
- PDF 없이 정보만 넣을 수도 있다. 종이책처럼 파일이 없는 자료도 서재에 두기 위해서다. PDF는 나중에 논문 상세의 "PDF 올리기"로 붙인다.
- 넣은 항목의 서지 정보(제목, 저자, 연도, 게재처, 항목 종류, DOI, URL)는 논문 상세에서 고칠 수 있다. 직접 적은 정보는 틀리기 쉽기 때문이다. 검색으로 넣은 논문도 같은 방법으로 고친다.
- DOI를 적으면 OpenAlex에서 그 DOI의 정보를 받아 빈칸을 채울 수 있다. PDF 앞쪽 글에 DOI가 있으면 그 DOI를 미리 적어 둔다.
- BibTeX 가져오기와 Zotero 서재 가져오기는 이번에 하지 않는다. [제품 비전의 미결정 사항](../ProductVision.md#5-미결정-사항)에 남긴다.

## 2. 데이터

**스키마를 바꾸지 않는다.** 마이그레이션이 없다. 지금 `papers` 표([서재 데이터 설계](Library.md#1-데이터-모델))가 직접 넣는 자료를 모두 담기 때문이다.

| 자료 | 담는 방법 |
| --- | --- |
| 책 | 항목 종류 `book`. 출판사는 게재처(`venue`)에 적는다. 인용 글을 만들 때 책의 게재처는 이미 BibTeX `publisher`로 나간다([인용 양식 설계](CitationStyles.md)). |
| 책의 한 장 | 항목 종류 `book-chapter`. 게재처에 책 제목을 적는다. 장마다 항목 하나다. |
| working paper | 항목 종류 `preprint`(arXiv·SSRN 등에 올린 원고) 또는 `report`(기관의 working paper 시리즈). 시리즈 이름은 게재처에 적는다. |
| 학위논문, 미공개 원고 | `thesis`, `other` |
| PDF | 지금처럼 `paper_pdfs`에 출처 `upload`로 둔다([PDF 판 설계](PdfVersions.md#3-데이터)). |

- DOI는 없어도 된다. 있으면 지금처럼 서재 안에서 겹치면 안 되고, 겹치면 이미 있는 항목을 알려 준다.
- ISBN, 판, 편집자, 쪽 범위는 담지 않는다. 지금 쓰는 곳(목록, 필터, 인용 글, 통계)이 없기 때문이다. 필요해지면 그때 열을 더하는 마이그레이션을 만든다.
- PDF 크기 한도는 지금처럼 100MB다. 서버(Render)가 올린 파일을 메모리에 한 번에 읽기 때문이다. 스캔한 책이 이보다 크면 413과 함께 "PDF가 100MB를 넘습니다."를 보인다.
- DOI가 없는 항목은 OpenAlex에 연결하지 않는다([인용 데이터 설계](Citations.md#2-서재-논문과-openalex-연결)). 그래서 참고문헌·피인용·가까운 논문·추천·인용 그래프에는 연결 없이 나온다. 리더, 하이라이트, 영역 메모, AI 대화는 그대로 쓴다.

## 3. PDF 정보 읽기

PDF 정보는 브라우저에서 읽는다. 리더가 이미 쓰는 pdf.js로 읽으므로 서버 의존성을 더하지 않는다. pdf.js는 PDF를 고를 때 불러, 첫 화면 번들을 키우지 않는다([이슈 I11](../../prospective/Issue.md)). 읽기는 [readPdfInfo](../../../frontend/src/pdfInfo.ts#readPdfInfo)가 맡고 [PdfInfo](../../../frontend/src/pdfInfo.ts#PdfInfo)(제목, 저자, 쪽 수, DOI)를 돌려준다.

- 제목: PDF 문서 정보의 `Title`([titleFrom](../../../frontend/src/pdfInfo.ts#titleFrom)). 비었거나 파일 이름 같으면(`.pdf`, `.doc`로 끝나거나 `Microsoft Word -`로 시작) 파일 이름에서 `.pdf`를 뺀 글을 쓴다.
- 저자: 문서 정보의 `Author`를 `;`, ` and `, `&`로 나눈다([splitAuthors](../../../frontend/src/pdfInfo.ts#splitAuthors)). 쉼표는 "성, 이름" 형식과 헷갈려 나누지 않는다.
- 연도: 채우지 않는다. 문서 정보의 만든 날짜는 출판 연도가 아니기 때문이다.
- DOI: 앞쪽 두 쪽의 글에서([findDoi](../../../frontend/src/pdfInfo.ts#findDoi)) `10.<숫자 4~9자리>/<공백이 아닌 글>`을 찾아 처음 것을 쓴다. 끝의 마침표, 쉼표, 닫는 괄호는 뺀다.
- 쪽 수는 보이기만 한다.
- 읽지 못하는 PDF(암호, 깨진 파일)면 미리 채우지 않고 파일 이름만 제목으로 쓴다. 올리기는 서버가 다시 확인한다.

## 4. API

| API | 동작 |
| --- | --- |
| `POST /api/papers` (있음) | 정보를 받아 항목을 만든다. DOI가 겹치면 409와 이미 있는 항목 ID. |
| `PUT /api/papers/{id}/pdf` (있음) | 본문의 PDF를 그 항목에 붙인다. PDF가 아니면 415, 너무 크면 413. |
| `PUT /api/papers/{id}` (새로, [change_info](../../../src/jjabtero/papers_api.py#change_info)) | 서지 정보(제목, 저자, 연도, 게재처, 항목 종류, DOI, URL)를 바꾼다([update_info](../../../src/jjabtero/library.py#update_info)). 태그, 읽기 상태, 메모는 그대로 둔다. 없으면 404, DOI가 다른 항목과 겹치면 409, 입력이 틀리면 422. |
| `GET /api/lookup/doi?doi=<DOI>` (새로, [lookup_by_doi](../../../src/jjabtero/papers_api.py#lookup_by_doi)) | OpenAlex `GET /works/doi:<DOI>`([lookup_doi](../../../src/jjabtero/search.py#lookup_doi))로 그 DOI의 정보를 검색 결과와 같은 모양으로 돌려준다. 서재에 있으면 그 항목 ID도 담는다. DOI 형식이 아니면 422, 없으면 404, OpenAlex가 실패하면 502. |

- 서지 정보를 바꿀 때 DOI가 바뀌면 OpenAlex 연결(`openalex_id`)을 비워, 인용 갱신이 새 DOI로 다시 찾게 한다. 서재를 바꾸므로 드라이브 올리기를 예약하고 인용 갱신을 깨운다. 만들 때와 같다.
- 바꾸는 입력은 만드는 입력과 같은 검사(제목 비지 않음, 항목 종류, DOI 정규화)를 쓰되, 태그와 OpenAlex ID는 받지 않는 별도 모양([PaperInfo](../../../src/jjabtero/library.py#PaperInfo))으로 둔다. 바꿀 때 태그가 지워지지 않게 하기 위해서다. 만드는 입력 [PaperData](../../../src/jjabtero/library.py#PaperData)는 이것을 이어받아 태그와 OpenAlex ID를 더한다.
- PDF와 함께 넣는 것은 API 하나로 묶지 않고, 화면이 항목을 만든 뒤 PDF를 올린다. 올리기가 본문 전체를 받는 `PUT`이라 여러 부분 양식 처리 의존성이 없기 때문이다([PDF 리더 설계](Reader.md#5-api)). PDF 올리기가 실패하면 화면이 방금 만든 항목을 지우고 오류를 보인다. PDF 없는 항목이 몰래 남지 않게 하기 위해서다.

## 5. 화면

- 서재 머리의 새로 고침 버튼 옆에 "직접 추가" 버튼을 둔다. 빈 서재 안내 글도 "논문 검색에서 넣거나 직접 추가하세요"로 바꾼다.
- 직접 추가 창:
  - 맨 위에 "PDF 고르기"(PDF 파일만)와 고른 파일 이름·크기·쪽 수, "PDF 빼기".
  - 정보 칸: 제목(필수), 저자(한 줄에 한 명), 연도, 항목 종류(드롭다운, 기본 `그 밖`), 게재처(항목 종류가 책이면 안내 글이 "출판사", 책의 장이면 "책 제목"), DOI와 "DOI로 채우기", URL, 태그.
  - "DOI로 채우기"는 빈칸만 채운다. 이미 적은 칸은 그대로 둔다. PDF 정보로 채운 칸은 사용자가 고치지 않았으면 빈칸으로 본다(파일 이름에서 온 제목보다 OpenAlex 정보가 낫기 때문이다). 항목 종류는 `그 밖`이면 빈칸으로 본다. 몇 칸을 채웠는지 알린다. 그 DOI가 서재에 있으면 "이미 서재에 있음"과 그 항목으로 가는 링크를 보인다. 찾기는 [lookupDoi](../../../frontend/src/api.ts#lookupDoi)를 부르고, 실패하면 서버가 준 이유(없는 DOI 등)를 보인다.
  - PDF를 고르면 빈 제목·저자 칸만 채운다. 이미 적은 칸은 그대로 둔다. 태그는 쉼표로 나눠 적는다.
  - "추가"를 누르면 항목을 만들고 PDF를 올린 뒤 창을 닫고, 서재를 새로 고쳐 새 항목을 고른다.
  - 큰 PDF를 올리는 동안 버튼이 돌고 창을 닫지 못한다. PDF 정보를 읽는 동안은 "추가"가 꺼진다.
  - 창의 상태는 [createAddPaperState](../../../frontend/src/addPaperState.ts#createAddPaperState)가 만든다. PDF 읽기, 만들기, 올리기, 지우기를 인자로 받아 테스트에서 가짜로 바꾼다. PDF를 빼거나 다시 고르면, 늦게 끝난 앞의 읽기는 칸을 덮지 않는다. 창은 `AddPaperDialog.vue`다.
- 논문 상세의 항목 종류 옆에 "정보 고치기" 버튼을 둔다. 누르면 같은 정보 칸(태그·PDF 없이)을 가진 창이 열리고, "저장"으로 바꾼다. 입력에 문제가 있으면 저장 버튼이 꺼지고 문제를 창 아래에 보인다. 서버가 거절하면(같은 DOI의 다른 항목 등) 창 안에 오류를 보이고 창을 닫지 않는다.
- 창의 상태와 동작은 `.vue` 밖의 상태 모듈에 두어 테스트한다([시스템 구조](../Architecture.md#2-디렉터리-구조)).
  - 정보 칸의 값은 [paperInfoForm 모듈](../../../frontend/src/paperInfoForm.ts)의 [PaperInfoForm](../../../frontend/src/paperInfoForm.ts#PaperInfoForm)이다(저자는 한 줄에 한 명, 연도는 글자). [emptyForm](../../../frontend/src/paperInfoForm.ts#emptyForm), [formFromPaper](../../../frontend/src/paperInfoForm.ts#formFromPaper)가 만들고, [formProblem](../../../frontend/src/paperInfoForm.ts#formProblem)이 빈 제목, 숫자가 아닌 연도, `10.`으로 시작하지 않는 DOI를 알리며, [infoFromForm](../../../frontend/src/paperInfoForm.ts#infoFromForm)이 API 입력 [PaperInfo](../../../frontend/src/api.ts#PaperInfo)로 바꾼다. [venueLabel](../../../frontend/src/paperInfoForm.ts#venueLabel)은 게재처 칸 이름을 항목 종류에 맞춘다(책 "출판사", 책의 장 "책 제목", 프리프린트·보고서 "게재처·시리즈").
  - 칸은 `PaperInfoFields.vue`가 그리고, 정보 고치기 창은 `PaperInfoDialog.vue`다. DOI 칸 옆에 다른 버튼을 끼울 자리(`doi` 슬롯)를 둔다.
  - 저장은 [updatePaperInfo](../../../frontend/src/api.ts#updatePaperInfo)(404는 `PaperNotFoundError`, 409는 `DuplicatePaperError`)를 부르는 서재 상태의 `changeInfo`다([createLibraryState](../../../frontend/src/libraryState.ts#createLibraryState)). 성공하면 목록의 그 논문을 바꾸고, 실패하면 보일 오류 글을 돌려준다. 없는 논문이면 목록에서 뺀다.

## 6. 테스트

- 서버: [test_papers_api](../../../tests/integration/test_papers_api.py)가 서지 정보 바꾸기(태그·읽기 상태 유지, DOI가 바뀌면 OpenAlex 연결 비움, 404·409·422)를 확인한다. DOI 찾기(가짜 OpenAlex로 성공·없음·실패, 서재에 있는 항목 ID)도 확인한다.
- 화면: [paperInfoForm.test](../../../frontend/src/paperInfoForm.test.ts)가 입력 칸 바꾸기와 문제 알리기를, [libraryState.test](../../../frontend/src/libraryState.test.ts)가 정보 고치기 상태를, [api.test](../../../frontend/src/api.test.ts)가 `updatePaperInfo`를 확인한다. [pdfInfo.test](../../../frontend/src/pdfInfo.test.ts)가 PDF 정보에서 제목·저자·DOI 뽑기를, [addPaperState.test](../../../frontend/src/addPaperState.test.ts)가 직접 추가 상태(빈칸만 미리 채우기, 늦은 읽기 무시, 만들기 뒤 올리기, PDF 없이 만들기, 올리기 실패 때 지우기, 409, PDF 안의 DOI 적기, DOI로 빈칸과 PDF로 채운 칸만 채우기, 서재에 있는 DOI, 찾기 실패)를 확인한다.
- 브라우저: 스크래치 서재에서 책 PDF를 직접 추가해 목록·상세·리더에 나오는 것과, 정보를 고친 것이 남는 것을 본다.

## 7. 미결정 사항

- 같은 PDF(같은 SHA-256)를 다른 항목에 다시 올리면 알릴지. 지금은 막지 않는다.
- BibTeX 가져오기, Zotero 서재 가져오기([제품 비전](../ProductVision.md#5-미결정-사항)).

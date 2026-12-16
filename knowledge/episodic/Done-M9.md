# 완료 보관 M9 직접 추가

이 문서는 닫힌 마일스톤 M9(직접 추가)의 완료 기록과, 그때 완료 문서에 있던 이슈의 완료 기록을 보관한다. 최신 기록이 맨 위에 온다. 진행 중인 마일스톤의 기록은 [완료](Done.md)에 있다.

## M9-T4 DOI로 정보 채우기(DOI 찾기 API, PDF 안의 DOI)

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [직접 추가 설계](../semantic/design/AddPaper.md#4-api)
- 참고 자료: 없음

### 계획
- `GET /api/lookup/doi`로 OpenAlex에서 DOI 하나의 정보를 검색 결과 모양으로 돌려준다. 서재에 있으면 그 항목 ID를 담는다.
- PDF 앞쪽 두 쪽의 글에서 DOI를 찾아 빈 DOI 칸에 적고, 직접 추가 창의 "DOI로 채우기"로 빈칸을 채운다.

### 진행 기록
- 2026-12-10: 병합되지 않은 가장 최근 브랜치 `m9-t3-add-local-pdf`에서 작업 브랜치를 만들었다.
- 2026-12-10: 손으로 만든 1쪽 PDF(본문에 `doi: 10.48550/arXiv.1706.03762.`)를 스크래치 서재(포트 8010)의 직접 추가 창에 골라, DOI 칸에 끝 마침표 없이 DOI가 적히는 것과 "DOI로 채우기"가 실제 OpenAlex에서 제목·저자·종류·연도·게재처·URL 6칸을 채우는 것(파일 이름에서 온 제목 `wp_draft`도 바뀜)을 브라우저로 확인했다. 콘솔 오류는 없었다.
- 2026-12-10: 이번에 고친 파일의 가져오기 순서를 ruff로 정리했다. 다른 ruff 경고는 원래 있던 것이라 두었다.

### 결정 사항
- PDF 정보로 채운 칸은 사용자가 고치지 않았으면 DOI 정보가 바꿀 수 있게 한다. 파일 이름에서 온 제목보다 OpenAlex 정보가 낫기 때문이다. 사용자가 적거나 고친 칸은 그대로 둔다([직접 추가 설계](../semantic/design/AddPaper.md#5-화면)).
- DOI 찾기는 직접 추가 창에만 둔다. 정보 고치기 창은 DOI 칸만 고치면 인용 갱신이 그 DOI로 다시 연결하기 때문이다.

### 변경 파일
- `src/jjabtero/search.py`, `src/jjabtero/papers_api.py`, `tests/test_papers_api.py`
- `frontend/src/api.ts`, `frontend/src/pdfInfo.ts`, `frontend/src/pdfInfo.test.ts`, `frontend/src/addPaperState.ts`, `frontend/src/addPaperState.test.ts`, `frontend/src/AddPaperDialog.vue`
- `docs/design/AddPaper.md`, `docs/Roadmap.md`, `docs/Done.md`, `docs/Done-M9.md`

### 결과
- 직접 추가 창에서 PDF 안의 DOI가 자동으로 적히고, "DOI로 채우기"로 OpenAlex 정보를 받아 빈칸을 채운다. 이미 서재에 있는 DOI면 알려 준다.
- M9의 태스크가 모두 끝나 M9를 닫고, M9와 그때 완료 문서에 있던 이슈 기록(I34~I36)을 [완료 보관 M9](Done-M9.md)로 옮겼다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 통과
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과
- 브라우저(스크래치 서재, Playwright, Chrome): PDF 안의 DOI 적기와 DOI로 채우기 확인

## M9-T3 로컬 PDF로 서재에 직접 추가(PDF 정보로 미리 채우기)

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [직접 추가 설계](../semantic/design/AddPaper.md#5-화면)
- 참고 자료: 없음

### 계획
- 서재 머리에 "직접 추가" 버튼과 창을 둔다. 로컬 PDF를 고르면 pdf.js로 문서 정보(제목, 저자, 쪽 수)를 읽어 빈칸을 채운다.
- "추가"는 항목을 만든 뒤 PDF를 올리고, 올리기가 실패하면 만든 항목을 지운다. PDF 없이도 넣는다.

### 진행 기록
- 2026-12-10: 병합되지 않은 가장 최근 브랜치 `m9-t2-edit-paper-info`에서 작업 브랜치를 만들었다.
- 2026-12-10: pdf.js를 PDF를 고를 때 동적으로 불러, 빌드에서 pdf.js가 따로 떨어진 청크(`pdf-*.js`)에만 들어가고 첫 화면 번들에는 불러오는 코드만 남는 것을 확인했다.
- 2026-12-10: 스크래치 서재(포트 8010)에서 문서 정보(Title "Causal Inference: What If", Author "Miguel Hernan; James Robins")가 든 3쪽 PDF를 골라, 제목과 저자 두 명이 채워지고 쪽 수가 보이는 것, 책·2020·출판사·태그 두 개로 추가하면 목록·상세·태그 목록에 나오고 리더에서 3쪽이 열리는 것을 브라우저로 확인했다. 콘솔 오류는 없었다.

### 결정 사항
- PDF 정보는 빈칸만 채운다. 먼저 적은 칸을 PDF 정보가 덮지 않게 하기 위해서다.
- 태그는 쉼표로 나눠 적는 한 칸으로 받는다. 창 안에서 칩 입력을 따로 두지 않아도 되기 때문이다.

### 변경 파일
- `frontend/src/pdfInfo.ts`, `frontend/src/pdfInfo.test.ts`, `frontend/src/addPaperState.ts`, `frontend/src/addPaperState.test.ts`, `frontend/src/AddPaperDialog.vue`, `frontend/src/LibraryView.vue`
- `docs/design/AddPaper.md`, `docs/design/LibraryView.md`, `docs/Roadmap.md`, `docs/Done.md`

### 결과
- 서재의 "직접 추가"로 로컬 PDF(책, working paper 등)를 고르면 제목·저자가 채워지고, 정보를 고쳐 서재에 넣으면 PDF와 함께 들어가 바로 리더로 읽을 수 있다. PDF 없이 정보만 넣을 수도 있다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 통과
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과
- 브라우저(스크래치 서재, Playwright, Chrome): PDF 고르기와 미리 채우기, 추가, 목록·상세·리더 확인

## M9-T2 서지 정보 고치기 API와 논문 상세의 정보 고치기 창

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [직접 추가 설계](../semantic/design/AddPaper.md#4-api)
- 참고 자료: 없음

### 계획
- 서지 정보만 바꾸는 입력 모양과 저장 함수, `PUT /api/papers/{id}`를 만든다. 태그, 읽기 상태, 메모는 그대로 두고, DOI가 바뀌면 OpenAlex 연결을 비운다.
- 논문 상세에 "정보 고치기" 창을 둔다. 입력 칸은 직접 추가 창(M9-T3)과 함께 쓰도록 따로 만든다.

### 진행 기록
- 2026-12-10: 병합되지 않은 가장 최근 브랜치 `m9-t1-add-paper-design`에서 작업 브랜치를 만들었다.
- 2026-12-10: `PaperData`의 서지 칸과 검사를 `PaperInfo`로 떼어 내고 `PaperData`가 이어받게 했다. 만들기와 `update_paper`의 동작은 그대로다.
- 2026-12-10: 스크래치 서재(포트 8010)에서 "Draft manuscript" 항목의 정보를 책 "Deep Learning"(저자 세 명, 2016, MIT Press)으로 고쳐, 목록과 상세가 바뀌고 태그가 남는 것을 브라우저로 확인했다. 연도에 글자를 넣으면 저장 버튼이 꺼지고 문제가 보였다. 콘솔 오류는 없었다.

### 결정 사항
- 게재처 칸 이름은 책 "출판사", 책의 장 "책 제목"에 더해 프리프린트·보고서는 "게재처·시리즈"로 한다. working paper의 시리즈 이름을 적는 곳임을 알리기 위해서다([직접 추가 설계](../semantic/design/AddPaper.md#5-화면)).
- 서버가 거절하면 창을 닫지 않고 창 안에 오류를 보인다. 고친 입력을 잃지 않게 하기 위해서다.

### 변경 파일
- `src/jjabtero/library.py`, `src/jjabtero/papers_api.py`, `tests/test_papers_api.py`
- `frontend/src/api.ts`, `frontend/src/api.test.ts`, `frontend/src/paperInfoForm.ts`, `frontend/src/paperInfoForm.test.ts`, `frontend/src/libraryState.ts`, `frontend/src/libraryState.test.ts`, `frontend/src/PaperInfoFields.vue`, `frontend/src/PaperInfoDialog.vue`, `frontend/src/PaperDetail.vue`
- `docs/design/AddPaper.md`, `docs/design/Library.md`, `docs/Roadmap.md`, `docs/Done.md`

### 결과
- 논문 상세의 "정보 고치기"로 제목, 저자, 항목 종류, 연도, 게재처, DOI, URL을 고칠 수 있다. 검색으로 넣은 논문도 같다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 통과(pytest 305개, vitest 통과)
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과
- 브라우저(스크래치 서재, Playwright, Chrome): 정보 고치기 창, 입력 문제 표시, 저장 뒤 목록·상세 반영 확인

## M9-T1 직접 추가 설계(추가 방법 범위, 스키마 검토, PDF 정보 읽기, API, 화면)

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [직접 추가 설계](../semantic/design/AddPaper.md)
- 참고 자료: 없음

### 계획
- 검색에 나오지 않는 책, working paper를 로컬 PDF나 직접 적은 정보로 넣는 방법을 정한다.
- 책을 넣으려면 DB 스키마를 바꿔야 하는지 검토한다. 사용자가 이것만 검토하겠다고 했다.
- 마일스톤 M9를 로드맵에 더하고 태스크를 나눈다.

### 진행 기록
- 2026-12-10: 사용자가 로컬 문서 올리기가 있는지 물었다. PDF 올리기는 서재에 있는 논문에 붙이는 것뿐이고, 서재에 넣는 길은 검색뿐인 것을 확인해 알렸다. 남은 할 일(M5-T2~T5, I10, I11, I18, I33)과 함께 마일스톤 배치 세 안을 올렸고, 사용자가 새 마일스톤 M9를 M5보다 먼저 하는 안을 골랐다.
- 2026-12-10: `papers` 표와 `ITEM_TYPES`를 확인했다. `book`, `book-chapter`, `report`가 이미 있고, DOI는 비어도 되며, 인용 양식은 책의 게재처를 BibTeX `publisher`로 낸다. 서지 정보를 바꾸는 `update_paper`는 있으나 API가 없다.

### 결정 사항
- 스키마를 바꾸지 않는다. 책의 출판사는 게재처에 적고, ISBN·판·편집자·쪽 범위는 쓰는 곳이 없어 담지 않는다([직접 추가 설계](../semantic/design/AddPaper.md#2-데이터)).
- PDF 정보는 브라우저의 pdf.js로 읽어 서버 의존성을 더하지 않는다. 연도는 문서 정보로 채우지 않는다([직접 추가 설계](../semantic/design/AddPaper.md#3-pdf-정보-읽기)).
- PDF와 함께 넣기는 기존 두 API(만들기, PDF 올리기)를 화면이 잇고, 올리기가 실패하면 만든 항목을 지운다([직접 추가 설계](../semantic/design/AddPaper.md#4-api)).
- 직접 적은 정보는 틀리기 쉬우므로 서지 정보 고치기(M9-T2)를 먼저 만든다.
- BibTeX·Zotero 가져오기는 미결정으로 남긴다.

### 변경 파일
- `docs/design/AddPaper.md`, `docs/Roadmap.md`, `docs/ProductVision.md`, `docs/index.md`, `docs/Done.md`

### 결과
- 직접 추가의 범위, 데이터(스키마 변경 없음), PDF 정보 읽기, API, 화면, 테스트가 정해졌고 M9-T2~T4로 나뉘었다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 통과

## I36 프로필의 Gemini 모델 목록에 모델마다 가격 보이기

- 시작일: 2026-11-19
- 완료일: 2026-11-19
- 근거 문서: [AI 대화 설계](../semantic/design/AiChat.md#4-gemini-호출)
- 참고 자료: [Gemini API 가격표](https://ai.google.dev/gemini-api/docs/pricing)

### 계획
- 무료 목록을 읽는 가격표에서 유료 등급 입력·출력 가격도 읽어, 프로필의 모델 드롭다운과 고른 모델 아래에 보인다.

### 진행 기록
- 2026-11-19: 사용자가 모델을 고를 때 가격도 보고 고르게 해 달라고 했다. 병합되지 않은 가장 최근 브랜치 `i35-chat-models-only`에서 작업 브랜치를 만들었다.
- 2026-11-19: 가격표의 가격 칸이 여러 줄(입력 종류별, 기간별, 프롬프트 길이별)인 것을 확인하고, 이어지는 줄을 앞 칸에 붙여 읽게 했다. 오늘 가격표에서 대화용 무료 모델 9개의 가격을 모두 읽었다(예: gemini-2.5-flash 입력 $0.30 (text / image / video); $1.00 (audio), 출력 $2.50).
- 2026-11-19: 로컬 서재 사본(포트 8010)에서 모델 목록을 브라우저에서 가짜로 주어, 드롭다운의 모델마다 가격 줄과 고른 모델의 가격 상자가 보이는 것을 확인했다. 콘솔 오류는 없었다.

### 결정 사항
- 가격은 가격표의 글을 그대로 보인다. 기간별·길이별 조건을 숫자 하나로 줄이면 뜻이 달라지기 때문이다.
- 무료 등급은 한도 안에서 무료라는 것과, 가격은 결제를 켠 키에 청구되는 값이라는 것을 함께 적는다.

### 변경 파일
- `src/jjabtero/ai_models.py`, `src/jjabtero/ai.py`, `tests/test_ai_models.py`, `tests/test_ai.py`
- `frontend/src/api.ts`, `frontend/src/ProfileDialog.vue`
- `docs/design/AiChat.md`, `docs/Issue.md`, `docs/Done.md`

### 결과
- 프로필의 모델 드롭다운에 모델마다 유료 등급 100만 토큰당 입력·출력 가격이 보인다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과.
- 로컬 서재 사본으로 브라우저에서 확인했다.

## I35 Gemini 모델 목록에서 대화가 안 되는 모델(음성 합성, 임베딩, 실시간, 음성, 이미지, 로봇, 판정) 빼기

- 시작일: 2026-11-19
- 완료일: 2026-11-19
- 근거 문서: [AI 대화 설계](../semantic/design/AiChat.md#4-gemini-호출)
- 참고 자료: [Gemini API 가격표](https://ai.google.dev/gemini-api/docs/pricing)

### 계획
- 무료 모델 가운데 대화에 쓰는 언어 모델만 보이게 이름으로 거른다.

### 진행 기록
- 2026-11-19: 사용자가 무료 모델 가운데 LLM만 보이고, 임베딩·TTS처럼 대화가 안 되는 모델은 빼라고 했다. 열린 PR이 모두 병합되어 main에서 작업 브랜치를 만들었다.
- 2026-11-19: 가격표의 설명으로 애매한 모델을 확인했다. Gemini Decision 1은 판정(Decisions API) 모델, Robotics ER 2는 로봇용 모델이라 뺐고, Gemini 4 Hydrogen은 일반 언어 모델이라 남겼다. 이름 조각으로 거르는 `is_chat_model`을 더했다.
- 2026-11-19: 오늘 가격표의 무료 모델 24개에 적용하니 9개(gemini-4-hydrogen, gemini-3.8-flash, gemini-3.6-flash, gemini-3.5-flash-lite, gemini-3.1-flash-lite, gemini-3-flash-preview, gemini-2.5-pro, gemini-2.5-flash, gemini-2.5-flash-lite)가 남고 15개(TTS, 임베딩, 실시간, 음성, 번역, 판정, 로봇)가 빠졌다.

### 결정 사항
- 모델 정보에 "대화용"이라는 표시가 없어 이름으로 거른다. 새 종류의 비대화 모델이 생기면 낱말을 더한다.

### 변경 파일
- `src/jjabtero/ai.py`, `tests/test_ai.py`
- `docs/design/AiChat.md`, `docs/Issue.md`, `docs/Done.md`

### 결과
- 프로필의 모델 목록에 대화에 쓰는 무료 언어 모델만 보인다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.

## I34 Gemini 모델 목록을 오늘 무료 등급인 모델로만 거르고 매일 자정(한국 시각)에 갱신

- 시작일: 2026-11-19
- 완료일: 2026-11-19
- 근거 문서: [AI 대화 설계](../semantic/design/AiChat.md#4-gemini-호출)
- 참고 자료: [Google AI plans](https://aistudio.google.com/docs/google-ai-plans), [Gemini API 가격표](https://ai.google.dev/gemini-api/docs/pricing)

### 계획
- 프로필의 Gemini 모델 목록을 무료 한도가 있는 모델로만 거르고, 그 목록을 매일 자정에 갱신한다.

### 진행 기록
- 2026-11-19: 사용자가 모델 목록을 매일 자정에 구글에서 Pro 구독 사용자에게 무료 한도를 주는 모델로만 가져와 갱신하라고 요청했다. 병합되지 않은 가장 최근 브랜치 `m8-t3-reader-ai-chat`에서 작업 브랜치를 만들었다.
- 2026-11-19: 구글 문서를 확인하니 Pro 구독 혜택은 AI Studio 웹 화면 안에서만 쓰이고, API 키 사용은 따로 셈한다. 무료 등급 목록을 주는 API는 없어, 가격표 페이지를 받아 모양을 살폈다. 모델 절마다 모델 ID와 표준 탭의 입력 가격 무료 등급 칸이 있어 읽을 수 있었다. 받은 페이지에서 24개 무료 모델 ID를 읽었고, 구글 문서를 요약해 본 목록과 같았다.
- 2026-11-19: 무료 목록 모듈(`ai_models`)과 자정 갱신 스레드를 만들고, 모델 API가 무료 모델만 보이고 고르게 했다. 프로필 창에 무료 등급 안내, 마지막 확인 시각, 지난 목록·무료 목록 밖 모델 경고를 더했다.

### 결정 사항
- Pro 구독은 API 키에 무료 한도를 주지 않으므로, API 키로 무료로 쓸 수 있는 Gemini API 무료 등급(가격표의 표준 요금 입력 가격이 "Free of charge")으로 거른다.
- 자정은 한국 시각이다. 서버가 자정에 잠들어 있었을 수 있어, 목록을 쓸 때 오늘 것이 아니면 다시 읽는다.
- 가격표를 못 읽으면 지난 목록을 쓰고 화면에 알린다. 고른 모델이 무료 목록에서 빠져도 바꾸지 않고 알리기만 한다. 사용자의 선택을 몰래 바꾸지 않기 위해서다.

### 변경 파일
- `src/jjabtero/ai_models.py`, `src/jjabtero/ai.py`, `src/jjabtero/app.py`, `src/jjabtero/cli.py`, `tests/test_ai_models.py`, `tests/test_ai.py`
- `frontend/src/api.ts`, `frontend/src/profileState.ts`, `frontend/src/profileState.test.ts`, `frontend/src/ProfileDialog.vue`
- `docs/design/AiChat.md`, `docs/Issue.md`, `docs/Done.md`

### 결과
- 프로필의 모델 목록에는 그 키로 쓸 수 있고 오늘 무료 등급인 Gemini 모델만 나오며, 목록은 매일 한국 자정에 갱신된다.

### 검증
- `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.2.0 projinit check`: 모든 검사기와 백엔드·프론트엔드 테스트 통과.
- `npx vue-tsc --noEmit -p tsconfig.app.json`, `npm run build`: 통과.
- 앱과 같은 HTTP 설정으로 실제 가격표를 받아 무료 모델 24개를 읽었다(대화에 쓸 만한 것: gemini-3.8-flash, gemini-3.6-flash, gemini-3.5-flash-lite, gemini-4-hydrogen, gemini-2.5-pro, gemini-2.5-flash 등).
- 로컬 서재 사본(포트 8010)에서 키 상태와 모델 목록을 브라우저에서 가짜로 주어, 프로필 창의 무료 등급 안내·마지막 확인 시각·무료 목록 밖 모델 경고를 확인했다. 콘솔 오류는 없었다.

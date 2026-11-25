# AI 사용설명서 (v1.0)

https://hangseokemail-spec.github.io/ai-manual/ — 처음 하는 사람도 번호대로 따라 하는 AI 활용 매뉴얼 웹앱.

> 대단해 보이는 것도, 카드 한 장씩이면 됩니다.

카드 하나 = 30분 안팎의 결과물 하나. 카드를 열면 **이걸 하면 무엇을 얻는지**가 먼저 나오고, 준비물 → 따라하기(복사 버튼 요청문, 20초 이내 화면 녹화) → 더 잘하기 → 막혔을 때 순서로 이어집니다.

## 코스 (2026-11-25)

| 코스 | 카드 | 내용 |
|---|---|---|
| 처음이라면 여기부터 | 6 | 작업 폴더, 스킬 설치 3가지(설치 전 안전 점검), 요청문·주문서, API 키, 결과 검증, 대화 정리·프로젝트 지침 |
| 실무 스킬로 일 끝내기 | 13 | PPT, 엑셀+워드, 한글(코난쌤 hwpx-skill), 상장 일괄, skill-creator, 디자인, grill-me, 매트포콕 스킬, 세특 다듬기·점검, Marp·Slidev 슬라이드, MarkItDown·Docling 자료 변환, Excalidraw 도식, harness 에이전트 팀 |
| 수업 웹앱 만들기 | 4 | 검증표로 확인하는 시뮬레이터(연습용 `media/sample/enzyme-sim.html`), 형성평가 퀴즈, 오류 고치기, 학생에게 나눠 주기 |
| 논문·R&E 지도 | 5 | 질문 카드·검색식, 논문 깊이 읽기, 참고문헌 확인, 근거 묶인 미니 리뷰, R&E 튜터 지도 |
| 학교 업무 하네스로 반복 업무 끝내기 | 4 | 출처: ray수학. 교사용 업무 하네스 설치, 작년 양식에 올해 내용 채우기, 반복 업무를 스킬로, 모델·생각 깊이 고르기 |
| AI 수업 영상 만들기 | 9 | 출처: ray수학. 그림은 새로 그림. Codex·Canva는 실제 화면 녹화 |
| GitHub 제대로 쓰기 | 8 | 저장소 읽기, 폴더 뜻, 버전·릴리스, Pages, Actions, 구글 시트 DB, 키 관리, AI와 GitHub |

화면 녹화 19편. 첫 화면은 코스별 탭(넓은 화면 한 줄, 좁은 화면 4칸 격자)(모두 20초 이내, 한 장면 3초, 자막은 위쪽). 연습용 재료는 `media/sample/`.

도구·스킬 도서관(`#/lib`)에는 카드에서 쓴 도구와 함께 볼 자료(Claude 활용 매뉴얼, 하네스, 디자인, 한글 스킬) 59개가 있고, '쓴 곳'은 카드에서 자동으로 거꾸로 찾아 보여 줍니다.

## 구조

```
index.html                 앱 껍데기 (석스 가판대 단추 한 줄 포함 — 지우지 마세요)
assets/app.js              대시보드·카드·한 단계씩 보기·도서관 화면
assets/app.css             디자인 (밝은·어두운 화면)
assets/config.js           SHEET_API (구글 시트 연결 주소, 비워 두면 시트 없이 동작)
data/catalog.json          코스·카드 목록      ← tools/build.py 가 만듦
data/tools.json            도구·스킬 도서관     ← tools/build.py 가 만듦
data/manuals/<id>.json     카드 하나의 매뉴얼   ← tools/build.py 가 만듦
tools/content/*.py         ★ 원본: 카드 목록(catalog.py)과 매뉴얼(m_basic·m_skills·m_app·m_research·m_work·m_video·m_github)
tools/build.py             원본 → data/*.json (없는 그림·영상은 빼고 경고)
tools/figs.py              설명 그림(SVG) → media/fig/
tools/mkvideo.py           화면 캡처 여러 장 → 20초 이내 mp4 (한 장면 2.4~3초, 클릭 표시·위쪽 자막)
tools/check.py             검사 (JSON, 파일 참조, 영상 길이, 키 노출)
media/fig/*.svg            설명 그림
media/video/*.mp4|jpg      화면 녹화와 썸네일
apps-script/Code.gs        구글 시트 연결(피드백 쓰기, 추가 자료 읽기)
.github/workflows/check.yml 올릴 때마다 검사
```

## 고치는 법

1. `tools/content/` 의 파이썬 파일에서 글을 고칩니다(카드 = `catalog.py`의 `CARDS`, 매뉴얼 = `m_*.py`의 `M["카드id"]`).
2. `python3 tools/build.py` → `python3 tools/check.py`
3. 커밋·푸시하면 Pages가 1~10분 뒤 반영합니다.

글 안에서 쓸 수 있는 표시: `**굵게**`, `` `코드` ``, `[[버튼 이름]]`, `{{kbd:Ctrl}}`, `[링크](주소)`.
요청문 속 `{{이름|기본값}}`은 화면에서 입력칸이 되고, 입력값이 요청문에 들어갑니다.

## 구글 시트 연결 (연결됨)

카드 아래 '따라 했어요/막혔어요'를 시트에 모으고, 시트 '추가자료' 탭에 적은 자료를 도서관에 띄웁니다.
방법은 카드 **GitHub 6 · 구글 시트를 DB로**와 `apps-script/Code.gs` 맨 위 설명을 따르세요. 연결 주소는 `assets/config.js`의 `SHEET_API`.
저장소의 `Code.gs`는 `SHEET_ID = ''`로 두고, 실제 시트 ID는 Apps Script 편집기에만 적습니다. 코드를 고치면 [배포 관리 → 새 버전]으로 다시 배포해야 반영됩니다.

## 출처

- 영상·업무 코스: ray수학. 원자료의 그림·화면은 쓰지 않고 새로 그렸습니다.
- 각 도구·스킬의 저작권과 라이선스는 해당 저장소에 있습니다. 별 수·가격은 2026-11-25 확인 기준.

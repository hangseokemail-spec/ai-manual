# 카드 목록·코스·도서관(도구) 원본. python3 tools/build.py 로 data/*.json 을 만듭니다.
CHECKED = "2026-11-25"

COURSES = [
    {"id": "basic", "title": "처음이라면 여기부터", "short": "기본", "color": "basic",
     "note": "모든 카드의 바탕. 한 장에 10~20분.",
     "goal": "AI 앱에 폴더를 주고, 스킬을 설치하고, 고쳐 달라고 말하고, 결과를 확인하는 법을 익힙니다."},
    {"id": "skills", "title": "실무 스킬로 일 끝내기", "short": "스킬", "color": "github",
     "note": "PPT·워드·엑셀·한글 문서·디자인을 스킬로 만들어요.",
     "goal": "수업 발표자료, 가정통신문, 상장 묶음, 학교 웹앱 디자인을 AI에게 맡기고 직접 검수할 수 있습니다."},
    {"id": "work", "title": "학교 업무 하네스로 반복 업무 끝내기", "short": "업무", "color": "work",
     "note": "작년 양식 + 올해 메모 → 한글 초안. 반복 업무는 스킬로.",
     "goal": "교사용 업무 하네스를 설치하고, 기존 양식에 올해 내용을 채운 한글 문서를 받고, 내 반복 업무를 스킬로 만들어 다른 자료로 다시 씁니다.",
     "source": "내용 출처: ray수학 연수 「반복하는 학교 업무, AI와 함께 만들기 — 스킬과 하네스로 만드는 나만의 업무 템플릿」(김회창). 그림은 이 매뉴얼에 맞게 새로 그렸어요."},
    {"id": "video", "title": "AI 수업 영상 만들기", "short": "영상", "color": "video",
     "note": "얼굴 촬영 없이, 목소리·자막·가로/세로 영상까지.",
     "goal": "내 수업 자료로 1분 안팎의 설명 영상(가로·쇼츠 2개)을 만들고, 내 취향을 스킬로 남깁니다.",
     "source": "내용 출처: ray수학 연수 「질문으로 완성하는 AI 수업 영상」. 그림은 이 매뉴얼에 맞게 새로 그렸어요."},
    {"id": "github", "title": "GitHub 제대로 쓰기", "short": "GitHub", "color": "github",
     "note": "저장소·버전·Pages·Actions·DB·키 관리까지.",
     "goal": "이 사이트 같은 웹앱을 내 GitHub에 올리고, 자동으로 배포하고, 구글 시트와 연결하고, 키를 안전하게 관리합니다."},
]

LADDER = ["스킬 하나 설치", "요청문 한 번", "결과 보고 고치기", "내 스킬로 저장", "다음 영상은 한 줄로"]

# status: ready = 매뉴얼 있음, soon = 준비 중
CARDS = [
    # 기본
    {"id": "start", "course": "basic", "no": "0-1", "title": "AI 작업 공간 준비하기", "result": "AI 앱이 내 폴더 안의 파일을 읽고, 결과물을 그 폴더에 저장하게 됩니다.", "time": "10분", "level": 1, "cost": "무료", "tool": "Claude 데스크톱 · Codex", "uses": ["claude-app", "codex-app"], "tags": ["설치", "폴더"]},
    {"id": "install-skill", "course": "basic", "no": "0-2", "title": "스킬 설치하는 법 (3가지)", "result": "GitHub에 있는 스킬을 내 AI에 들여서, 그 일을 한 줄 요청으로 시킬 수 있게 됩니다.", "time": "15분", "level": 1, "cost": "무료", "tool": "Claude · Claude Code · Codex", "uses": ["anthropic-skills", "mattpocock-skills", "grill-me"], "tags": ["스킬", "설치", "zip"]},
    {"id": "ask-fix", "course": "basic", "no": "0-3", "title": "요청문 쓰고 고치는 법", "result": "한 번에 안 되던 결과를 '보고 → 말하고 → 다시 확인'으로 원하는 모양까지 끌어올립니다.", "time": "10분", "level": 1, "cost": "무료", "tool": "어느 AI든", "uses": ["grill-me"], "tags": ["프롬프트", "요청문"]},
    {"id": "keys", "course": "basic", "no": "0-4", "title": "API 키·비밀번호 안전하게 다루기", "result": "유료 서비스 키를 채팅창에 붙이지 않고, 파일에만 보관해 AI가 연결만 하게 만듭니다.", "time": "10분", "level": 1, "cost": "무료", "tool": "Claude Code · Codex", "uses": ["magnific"], "tags": ["보안", "api", "env"]},

    {"id": "verify", "course": "basic", "no": "0-5", "title": "AI 결과 믿기 전에 확인하는 법", "result": "남에게 나갈 결과물의 숫자·사실·인용을 쪼개서, 바깥 기준과 맞춰 보는 순서를 익힙니다.", "time": "20분", "level": 1, "cost": "무료", "tool": "어느 AI든", "uses": ["discernment-nudge"], "tags": ["검증", "환각", "참고문헌", "팩트체크"]},
    {"id": "handover", "course": "basic", "no": "0-6", "title": "엉킨 대화를 정리해 새 대화로 옮기기", "result": "길어진 대화를 정리문 한 장으로 접어 새 대화에서 깔끔하게 이어 가고, 반복 설명은 프로젝트 지침에 고정합니다.", "time": "10분", "level": 1, "cost": "무료", "tool": "Claude 앱", "uses": ["claude-app"], "tags": ["대화", "프로젝트", "지침", "정리"]},
    # 실무 스킬
    {"id": "pptx", "course": "skills", "no": "1", "title": "수업 발표자료(PPT) 만들기", "result": "내 자료 한 묶음 → 10장 안팎의 편집 가능한 .pptx 파일. 글자·그림을 PowerPoint에서 바로 고칠 수 있어요.", "time": "20분", "level": 1, "cost": "무료", "tool": "Claude (공식 pptx 스킬)", "uses": ["skill-pptx", "anthropic-skills", "markitdown"], "tags": ["ppt", "파워포인트", "발표"]},
    {"id": "docx-xlsx", "course": "skills", "no": "2", "title": "엑셀 분석 + 워드 보고서 한 번에", "result": "성적·설문 엑셀 파일 → 수식이 살아 있는 분석표(.xlsx)와 그래프가 들어간 보고서(.docx).", "time": "25분", "level": 2, "cost": "무료", "tool": "Claude (공식 xlsx·docx 스킬)", "uses": ["skill-xlsx", "skill-docx", "anthropic-skills"], "tags": ["엑셀", "워드", "보고서", "설문"]},
    {"id": "hwpx", "course": "skills", "no": "3", "title": "한글(hwpx)로 가정통신문·공문 만들기", "result": "메모 몇 줄 → 한글에서 바로 열리는 .hwpx 가정통신문·기안문. 표·글꼴까지 한글에서 고칠 수 있어요.", "time": "25분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex (코난쌤 hwpx 스킬)", "uses": ["hwpx-skill", "k-skill"], "tags": ["한글", "hwp", "hwpx", "공문", "가정통신문", "코난쌤"]},
    {"id": "hwpx-fill", "course": "skills", "no": "4", "title": "명단으로 상장·양식 한꺼번에 채우기", "result": "엑셀 명단 30줄 + 한글 상장 양식 1장 → 서식이 그대로인 상장 30장(.hwpx).", "time": "20분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex (코난쌤 hwpx 스킬)", "uses": ["hwpx-skill"], "tags": ["한글", "상장", "양식", "명단", "자동"]},
    {"id": "skill-creator", "course": "skills", "no": "5", "title": "내가 하는 일을 스킬로 만들기", "result": "방금 대화에서 한 일을 SKILL.md로 묶어, 다음엔 '○○ 스킬로 해줘' 한 줄로 끝냅니다.", "time": "15분", "level": 2, "cost": "무료", "tool": "Claude · Codex (skill-creator)", "uses": ["skill-creator", "anthropic-skills"], "tags": ["스킬 만들기", "자동화"]},
    {"id": "design", "course": "skills", "no": "6", "title": "내 웹앱 디자인 한 단계 올리기", "result": "'AI가 만든 티' 나는 학교 웹앱 → 색·글꼴·여백이 정돈된 화면. 바꾸기 전·후를 나란히 봅니다.", "time": "30분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex", "uses": ["frontend-design", "awesome-design-md", "impeccable", "ui-ux-pro-max"], "tags": ["디자인", "웹앱", "ui"]},
    {"id": "grill", "course": "skills", "no": "7", "title": "grill-me로 계획부터 단단하게", "result": "막연한 아이디어 → AI의 질문 10~20개에 답하며 '무엇을, 누구에게, 어떤 모양으로'가 정해진 계획서.", "time": "15분", "level": 1, "cost": "무료", "tool": "Claude Code · Codex (매트포콕 스킬)", "uses": ["grill-me", "mattpocock-skills"], "tags": ["계획", "인터뷰", "매트포콕"]},
    {"id": "matt-more", "course": "skills", "no": "8", "title": "매트포콕 스킬 더 쓰기: teach·handoff·to-questionnaire", "result": "새 개념을 여러 번에 나눠 배우고, 긴 작업을 다음 대화로 넘기고, 남에게 물을 것을 설문지로 만듭니다.", "time": "20분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex (매트포콕 스킬)", "uses": ["mattpocock-skills"], "tags": ["매트포콕", "teach", "handoff", "설문"]},
    {"id": "seteuk", "course": "skills", "no": "9", "title": "세특 다듬고 근거·Byte 점검하기", "result": "내 세특 초안을 사실은 그대로 두고 다듬고, 새 대화에서 근거를 대조하고, 학급 전체 Byte·금지 표현을 한 번에 점검합니다.", "time": "30분", "level": 2, "cost": "무료", "tool": "Claude 앱 (코드 실행 켜기)", "uses": ["k-skill", "neis-counter"], "tags": ["세특", "생기부", "byte", "neis", "학생부"]},
    {"id": "md-slides", "course": "skills", "no": "10", "title": "글만 쓰면 슬라이드: Marp·Slidev", "result": "수업 노트 한 장 → 브라우저에서 넘기는 슬라이드(HTML)와 나눠 줄 PDF. 고칠 땐 글만 고쳐요.", "time": "25분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex (Marp·Slidev)", "uses": ["marp", "slidev", "claude-code"], "tags": ["슬라이드", "마크다운", "marp", "slidev", "pdf", "수식"]},
    {"id": "doc-pack", "course": "skills", "no": "11", "title": "자료 묶음을 AI가 읽는 글로: MarkItDown·Docling", "result": "PDF·PPT·워드·엑셀 수십 개 → 파일마다 .md 글과 출처가 붙은 정리표.", "time": "25분", "level": 2, "cost": "무료", "tool": "Claude Code · Codex", "uses": ["markitdown", "docling", "claude-code"], "tags": ["자료", "pdf", "변환", "markitdown", "docling", "정리"]},
    {"id": "diagram", "course": "skills", "no": "12", "title": "수업 도식 그리기: Excalidraw", "result": "개념 설명 몇 줄 → 손그림 느낌의 도식. 마우스로 고쳐 PNG·SVG로 저장해요.", "time": "15분", "level": 1, "cost": "무료", "tool": "어느 AI든 + excalidraw.com", "uses": ["excalidraw", "excalidraw-mcp"], "tags": ["도식", "그림", "excalidraw", "mermaid", "개념도"]},
    {"id": "agent-team", "course": "skills", "no": "13", "title": "에이전트 팀 꾸리기: harness", "result": "반복되는 큰 일 한 줄 → 조사·작성·검수로 역할이 나뉜 AI 팀 파일. 써 보고 회고로 고쳐요.", "time": "30분", "level": 3, "cost": "무료(사용량 많음)", "tool": "Claude Code (harness 플러그인)", "uses": ["harness", "claude-code"], "tags": ["에이전트", "팀", "하네스", "harness", "자동화"]},

    # 학교 업무 하네스 (ray수학 연수 2)
    {"id": "w-install", "course": "work", "no": "1", "title": "교사용 업무 하네스 설치하기", "result": "ZIP 하나 받아 Codex에 '설치해줘.' 한마디 → 한글 문서를 읽고 고치고 저장할 준비가 된 업무 폴더.", "time": "20분", "level": 1, "cost": "무료(Codex는 유료 요금제)", "tool": "Codex 앱 (Windows)", "uses": ["teacher-harness", "codex-app"], "tags": ["하네스", "설치", "한글", "hwpx", "업무", "ray수학"]},
    {"id": "w-fill", "course": "work", "no": "2", "title": "작년 문서에 올해 내용 채우기", "result": "작년 안내문·공문(.hwpx) + 올해 메모 → 서식은 그대로, 내용만 바뀐 한글 초안.", "time": "25분", "level": 1, "cost": "무료(Codex는 유료 요금제)", "tool": "Codex 앱 + 업무 하네스", "uses": ["teacher-harness", "codex-app"], "tags": ["공문", "안내문", "한글", "양식", "준비물표"]},
    {"id": "w-skill", "course": "work", "no": "3", "title": "내 반복 업무를 스킬로 만들고 다시 쓰기", "result": "다음 주에도 할 일 하나 → SKILL.md 한 장. 다른 자료로 다시 돌려 빠진 확인 규칙까지 채워요.", "time": "30분", "level": 2, "cost": "무료(앱은 유료 요금제)", "tool": "Codex · Claude Code", "uses": ["skill-creator", "codex-app", "claude-code"], "tags": ["스킬", "skill.md", "반복 업무", "재사용"]},
    {"id": "w-model", "course": "work", "no": "4", "title": "일에 맞게 모델·생각 깊이 고르기", "result": "같은 일을 두 설정으로 돌려 비교하고, 내 업무별 기본 설정 한 줄을 남겨요.", "time": "15분", "level": 1, "cost": "무료(앱은 유료 요금제)", "tool": "Codex · Claude Code", "uses": ["codex-app", "claude-code"], "tags": ["모델", "effort", "사용량", "비교"]},

    # 영상 (ray수학)
    {"id": "v-first", "course": "video", "no": "1", "title": "얼굴 없이 첫 수업 영상 만들기", "result": "설치 요청 한 번 + 인터뷰 몇 개 → 한국어 음성·자막이 있는 10초 가로·세로 영상.", "time": "40분", "level": 1, "cost": "무료", "tool": "Codex · Claude Code", "uses": ["remotion", "remotion-skills", "voicestudio", "grill-me"], "tags": ["영상", "remotion", "voicestudio"]},
    {"id": "v-voice", "course": "video", "no": "2", "title": "AI 목소리 고르고 다듬기", "result": "같은 문장으로 목소리를 비교해 골라, 속도·높낮이·쉼이 자연스러운 내레이션.", "time": "20분", "level": 1, "cost": "무료", "tool": "VoiceStudio", "uses": ["voicestudio", "omnivoice", "supertonic"], "tags": ["목소리", "tts", "음성"]},
    {"id": "v-fix", "course": "video", "no": "3", "title": "보고 고치기: 자막·배경·구도", "result": "깜빡이는 자막, 답답한 구도, 밋밋한 도입을 하나씩 짚어 '다시 보고 싶은' 영상으로.", "time": "30분", "level": 2, "cost": "무료", "tool": "Codex · Claude Code", "uses": ["remotion"], "tags": ["자막", "편집", "피드백"]},
    {"id": "v-github", "course": "video", "no": "4", "title": "GitHub에서 영상 도구 찾아 적용하기", "result": "AI가 고른 도구 3개를 미리보기로 비교하고, 맞는 것만 받아 실제 장면에 적용.", "time": "20분", "level": 2, "cost": "무료", "tool": "Codex · Claude Code", "uses": ["video-shotcraft", "remotion-skills"], "tags": ["github", "레포", "템플릿"]},
    {"id": "v-skill", "course": "video", "no": "5", "title": "내 영상 취향을 스킬로 저장하기", "result": "만들며 고친 요청들을 스킬로 묶어, 다음 주제(예: 오비탈)는 한 줄로 시작.", "time": "15분", "level": 2, "cost": "무료", "tool": "Codex · Claude (skill-creator)", "uses": ["skill-creator"], "tags": ["스킬", "취향"]},
    {"id": "v-studio", "course": "video", "no": "6", "title": "Remotion 화면에서 직접 고치기", "result": "제목 위치·크기·색을 마우스로 바꾸고 MP4로 다시 저장.", "time": "20분", "level": 2, "cost": "무료", "tool": "Remotion Studio", "uses": ["remotion"], "tags": ["remotion", "편집"]},
    {"id": "v-canva", "course": "video", "no": "7", "title": "Canva로 자르고 자막 맞춰 마무리", "result": "장면 자르기·순서 바꾸기·자막 맞추기를 Canva에서 끝내고 MP4로 저장.", "time": "25분", "level": 1, "cost": "무료", "tool": "Canva", "uses": ["canva"], "tags": ["canva", "자막", "편집"]},
    {"id": "v-api", "course": "video", "no": "8", "title": "(심화) API로 AI 생성 장면 넣기", "result": "사진 한 장 + 요청 → 5초 생성 영상 3개를 받아, 설명·자막과 합친 68초 영상.", "time": "40분", "level": 3, "cost": "유료(크레딧)", "tool": "Codex · Claude Code + 생성 API", "uses": ["magnific", "remotion"], "tags": ["api", "생성", "유료"]},
    {"id": "v-character", "course": "video", "no": "9", "title": "(심화) 사진 몇 장으로 같은 캐릭터 영상", "result": "캐릭터 시트 한 장 → 첫 장면 → 5초 + 10초 이어 붙인 15초 짧은 영상.", "time": "40분", "level": 3, "cost": "유료(크레딧)", "tool": "이미지·영상 생성 서비스", "uses": ["magnific", "higgsfield"], "tags": ["캐릭터", "생성", "유료"]},

    # GitHub
    {"id": "gh-start", "course": "github", "no": "1", "title": "GitHub 첫걸음: 저장소 둘러보기", "result": "남이 공개한 저장소에서 README·폴더·파일을 읽고, 필요한 주소를 정확히 집어 올 수 있어요.", "time": "15분", "level": 1, "cost": "무료", "tool": "웹 브라우저", "uses": ["github", "anthropic-skills"], "tags": ["github", "저장소", "readme"]},
    {"id": "gh-folders", "course": "github", "no": "2", "title": "폴더와 파일 이름의 의미", "result": "README·.github·assets·data·.gitignore… 처음 보는 저장소도 '어디에 뭐가 있는지' 30초 안에 압니다.", "time": "15분", "level": 1, "cost": "무료", "tool": "웹 브라우저", "uses": ["github"], "tags": ["폴더", "구조", "gitignore"]},
    {"id": "gh-version", "course": "github", "no": "3", "title": "버전 관리: 커밋·되돌리기·릴리스", "result": "언제 무엇을 바꿨는지 기록하고, 망가지면 어제 상태로 돌아가고, 'v1.0'처럼 이름 붙여 배포합니다.", "time": "20분", "level": 2, "cost": "무료", "tool": "웹 브라우저 · AI 앱", "uses": ["github"], "tags": ["커밋", "버전", "릴리스", "태그"]},
    {"id": "gh-pages", "course": "github", "no": "4", "title": "GitHub Pages로 내 웹앱 열기", "result": "HTML 파일 몇 개 → 누구나 들어올 수 있는 https://아이디.github.io/앱이름/ 주소.", "time": "20분", "level": 1, "cost": "무료", "tool": "웹 브라우저", "uses": ["github", "github-pages"], "tags": ["pages", "배포", "웹사이트"]},
    {"id": "gh-actions", "course": "github", "no": "5", "title": "GitHub Actions로 자동 배포·자동 검사", "result": "올릴 때마다 로봇이 검사하고 사이트를 다시 만들어 줍니다. 깨진 채로 학생에게 가는 일이 없어요.", "time": "25분", "level": 2, "cost": "무료(공개 저장소)", "tool": "웹 브라우저 · AI 앱", "uses": ["github-actions"], "tags": ["actions", "자동화", "ci"]},
    {"id": "gh-sheet", "course": "github", "no": "6", "title": "구글 시트를 데이터베이스로 연결", "result": "웹앱의 '의견 보내기'가 구글 시트에 한 줄씩 쌓이고, 시트에 적은 자료가 웹앱에 나타납니다.", "time": "30분", "level": 2, "cost": "무료", "tool": "구글 시트 · Apps Script", "uses": ["apps-script"], "tags": ["구글 시트", "db", "apps script", "데이터베이스"]},
    {"id": "gh-secrets", "course": "github", "no": "7", "title": "키를 안전하게: .env·.gitignore·Secrets", "result": "API 키가 공개 저장소에 올라가는 사고를 막고, 자동 작업(Actions)에는 Secrets로만 건넵니다.", "time": "20분", "level": 2, "cost": "무료", "tool": "AI 앱 · 웹 브라우저", "uses": ["github-actions", "github"], "tags": ["보안", "키", "secrets", "env"]},
    {"id": "gh-ai", "course": "github", "no": "8", "title": "AI와 함께 GitHub 쓰기", "result": "'고쳐서 올려줘' 한 마디로 커밋·푸시까지. 터미널 없이 웹에서 고치는 방법(github.dev)도 익힙니다.", "time": "20분", "level": 1, "cost": "무료", "tool": "Claude Code · Codex · github.dev", "uses": ["claude-code", "github", "github-dev", "github-desktop"], "tags": ["커밋", "푸시", "github.dev"]},
]

AREAS = [
    {"id": "basic", "name": "기본 앱"},
    {"id": "office", "name": "문서·PPT"},
    {"id": "hangul", "name": "한글 문서"},
    {"id": "design", "name": "디자인"},
    {"id": "work", "name": "일하는 방식"},
    {"id": "video", "name": "영상·음성"},
    {"id": "github", "name": "GitHub·배포"},
    {"id": "harness", "name": "하네스·에이전트"},
    {"id": "guide", "name": "활용 매뉴얼·자료"},
    {"id": "etc", "name": "기타"},
]


def inst(url, extra=""):
    return ("이 GitHub 주소의 스킬을 설치해줘.\n" + url + "\n"
            "설치한 뒤 스킬 목록에 보이는지 확인하고, 이 스킬로 내가 할 수 있는 일을 세 줄로 알려줘." + (("\n" + extra) if extra else ""))


TOOLS = [
    # 기본 앱
    {"id": "claude-app", "name": "Claude 데스크톱 앱", "kind": "앱", "area": "basic", "url": "https://claude.ai/download", "cost": "무료~유료",
     "desc": "대화창에서 파일을 만들고(PPT·워드·엑셀), 내 컴퓨터 폴더를 연결해 일하는 Claude 앱. Code 탭에서 Claude Code도 쓸 수 있어요.",
     "make": "발표자료, 보고서, 웹앱, 스킬"},
    {"id": "codex-app", "name": "Codex 앱", "kind": "앱", "area": "basic", "url": "https://openai.com/codex/", "cost": "유료 요금제",
     "desc": "OpenAI의 코딩·작업 에이전트 앱. 폴더를 프로젝트로 추가하고 새 채팅에서 일을 맡깁니다. ray수학 연수의 영상 코스가 이 앱 기준이에요.",
     "make": "수업 영상, 웹앱, 스킬"},
    {"id": "claude-code", "name": "Claude Code", "kind": "앱", "area": "basic", "repo": "anthropics/claude-code", "url": "https://code.claude.com/docs/ko/overview", "cost": "유료 요금제",
     "desc": "폴더 안의 파일을 직접 읽고 고치고, 명령을 실행하고, GitHub에 올리는 Claude. 데스크톱 앱의 Code 탭·터미널·VS Code에서 씁니다.",
     "links": [{"label": "GitHub", "url": "https://github.com/anthropics/claude-code"}]},

    # 공식 스킬
    {"id": "anthropic-skills", "name": "Anthropic 공식 스킬 모음", "kind": "스킬 모음", "area": "office", "repo": "anthropics/skills", "url": "https://github.com/anthropics/skills", "stars": "198k", "cost": "무료",
     "desc": "Claude를 만든 Anthropic이 직접 관리하는 스킬. pptx·docx·xlsx·pdf(문서), skill-creator(스킬 만들기), frontend-design·canvas-design·theme-factory(디자인), webapp-testing 등.",
     "make": "PPT, 워드 보고서, 엑셀 분석표, PDF, 내 스킬, 웹 화면",
     "install": "Claude 앱: 설정 → Capabilities에서 '코드 실행 및 파일 생성'을 켜고, Customize → Skills에서 공식 스킬을 켭니다.\nClaude Code·Codex에서는 아래처럼 요청하세요.\n\n" + inst("https://github.com/anthropics/skills")},
    {"id": "skill-pptx", "name": "pptx 스킬", "kind": "스킬", "area": "office", "repo": "anthropics/skills · skills/pptx", "url": "https://github.com/anthropics/skills/tree/main/skills/pptx", "cost": "무료",
     "desc": "편집 가능한 PowerPoint 파일을 만들고 고치는 공식 스킬. Claude 앱에서는 켜기만 하면 됩니다.", "make": "수업 발표자료, 연수 자료, 학부모 설명회 슬라이드"},
    {"id": "skill-docx", "name": "docx 스킬", "kind": "스킬", "area": "office", "repo": "anthropics/skills · skills/docx", "url": "https://github.com/anthropics/skills/tree/main/skills/docx", "cost": "무료",
     "desc": "Word 문서를 만들고 고치는 공식 스킬. 표·그림·목차·변경 내용 추적까지.", "make": "결과 보고서, 계획서, 활동지"},
    {"id": "skill-xlsx", "name": "xlsx 스킬", "kind": "스킬", "area": "office", "repo": "anthropics/skills · skills/xlsx", "url": "https://github.com/anthropics/skills/tree/main/skills/xlsx", "cost": "무료",
     "desc": "수식이 살아 있는 Excel 파일을 만드는 공식 스킬. 정리·계산·차트.", "make": "성적 분석표, 설문 집계, 예산표"},
    {"id": "skill-creator", "name": "skill-creator", "kind": "스킬", "area": "work", "repo": "anthropics/skills · skills/skill-creator", "url": "https://github.com/anthropics/skills/tree/main/skills/skill-creator", "cost": "무료",
     "desc": "대화에서 한 일을 스킬(SKILL.md)로 만들어 주는 공식 스킬. Claude 앱·Codex에 기본으로 들어 있는 경우가 많아요(Codex에서는 `$skill-creator`).", "make": "내 업무 절차 스킬, 영상 제작 스킬, 세특 문체 스킬"},
    {"id": "frontend-design", "name": "frontend-design", "kind": "스킬", "area": "design", "repo": "anthropics/skills · skills/frontend-design", "url": "https://github.com/anthropics/skills/tree/main/skills/frontend-design", "cost": "무료",
     "desc": "뻔한 템플릿 느낌을 피하고 분명한 디자인 방향(글꼴·색·배치)을 정해 화면을 만들게 하는 공식 스킬.", "make": "학교 웹앱 첫 화면, 안내 페이지",
     "install": inst("https://github.com/anthropics/skills/tree/main/skills/frontend-design")},

    # 한글
    {"id": "hwpx-skill", "name": "hwpx-skill (코난쌤)", "kind": "스킬", "area": "hangul", "repo": "jkf87/hwpx-skill", "url": "https://github.com/jkf87/hwpx-skill", "stars": "319", "cost": "무료",
     "desc": "선생님이 만든 한글(HWP/HWPX) 스킬. 글·마크다운 → .hwpx 생성, 행안부 표준 기안문, 양식 채우기, HWP→HWPX 변환, 문제지·답안지, 활동지 변환까지.",
     "make": "가정통신문, 기안문, 상장 묶음, 계획서, 문제지",
     "install": inst("https://github.com/jkf87/hwpx-skill", "필요한 파이썬 패키지(python-hwpx, lxml)도 README대로 설치하고, 예시 공문 하나를 만들어 열리는지 확인해줘.")},
    {"id": "k-skill", "name": "k-skill", "kind": "스킬 모음", "area": "hangul", "repo": "NomaDamas/k-skill", "url": "https://github.com/NomaDamas/k-skill", "stars": "7.7k", "cost": "무료",
     "desc": "한국인을 위한 스킬 모음. 한글 파일 읽기·변환(hwp), 한글 편집(rhwp-edit), 맞춤법 검사, 글자 수 세기, 공휴일, 법령 찾기 등 130여 개.",
     "make": "한글 파일 요약, 맞춤법 점검, 글자 수 맞추기",
     "install": "이 저장소에서 hwp, korean-spell-check, korean-character-count 스킬만 골라 설치해줘.\nhttps://github.com/NomaDamas/k-skill\n설치 뒤 각 스킬이 무엇을 하는지 한 줄씩 알려줘."},

    {"id": "neis-counter", "name": "neis-counter", "kind": "웹 계산기", "area": "hangul", "repo": "hjh010501/neis-counter", "url": "https://github.com/hjh010501/neis-counter", "cost": "무료",
     "desc": "설치 없이 브라우저에서 NEIS 방식 글자 수·Byte를 세는 계산기. 줄바꿈을 2Byte로 세므로 기재요령(엔터 1Byte)보다 줄바꿈마다 1Byte 많게 나와요. 마지막 기준은 NEIS 화면."},
    {"id": "kordoc", "name": "kordoc", "kind": "프로그램", "area": "hangul", "repo": "chrisryugj/kordoc", "url": "https://github.com/chrisryugj/kordoc", "cost": "무료",
     "desc": "한글(HWP·HWPX) 공문을 AI가 읽기 좋은 마크다운·JSON으로 바꾸는 도구. 공무원이 만들어 공유했고, k-skill의 hwp 스킬과 코난쌤 hwpx-skill도 이 설계를 참고해요.", "make": "공문에서 기한·대상·양식 뽑기"},
    {"id": "doc-coauthoring", "name": "doc-coauthoring", "kind": "스킬", "area": "office", "repo": "anthropics/skills · skills/doc-coauthoring", "url": "https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring", "cost": "무료",
     "desc": "문서를 바로 쓰지 않고 질문 먼저 → 절별로 함께 쓰기 → 읽기 시험 순서로 공동 작성하는 공식 스킬.", "make": "안전 안내문, 계획서를 함께 쓰기"},
    {"id": "discernment-nudge", "name": "discernment-nudge", "kind": "스킬", "area": "work", "repo": "anthropics/skills · skills/discernment-nudge", "url": "https://github.com/anthropics/skills/tree/main/skills/discernment-nudge", "cost": "무료",
     "desc": "AI 답 끝에 '다시 확인해 볼 곳'을 붙여 그대로 믿지 않게 돕는 공식 스킬.", "make": "검증 습관 들이기"},

    # 문서 도구
    {"id": "markitdown", "name": "MarkItDown", "kind": "프로그램", "area": "office", "repo": "microsoft/markitdown", "url": "https://github.com/microsoft/markitdown", "stars": "194k", "cost": "무료",
     "desc": "PDF·PPT·워드·엑셀을 AI가 읽기 좋은 마크다운 글로 바꾸는 마이크로소프트 도구.", "make": "자료 묶음 요약, 지난 PPT 재활용"},
    {"id": "docling", "name": "Docling", "kind": "프로그램", "area": "office", "repo": "docling-project/docling", "url": "https://github.com/docling-project/docling", "stars": "69.8k", "cost": "무료",
     "desc": "PDF 속 표·수식·그림 배치를 정확하게 뽑아내는 문서 변환 도구.", "make": "논문·보고서의 표 추출"},
    {"id": "slidev", "name": "Slidev", "kind": "프로그램", "area": "office", "repo": "slidevjs/slidev", "url": "https://github.com/slidevjs/slidev", "stars": "48.4k", "cost": "무료",
     "desc": "마크다운으로 쓰면 웹 슬라이드가 되는 발표 도구. 코드·수식 넣기 좋아요.", "make": "웹으로 공유하는 수업 슬라이드"},
    {"id": "marp", "name": "Marp", "kind": "프로그램", "area": "office", "repo": "marp-team/marp", "url": "https://github.com/marp-team/marp", "stars": "12.7k", "cost": "무료",
     "desc": "마크다운 → 슬라이드(HTML·PDF). VS Code 확장으로 미리보며 씁니다. PPTX로도 나오지만 장마다 그림이라 글자는 못 고쳐요(2026-11-25 확인).", "make": "글·수식 중심 수업 슬라이드, 나눠 줄 PDF"},
    {"id": "presenton", "name": "Presenton", "kind": "프로그램", "area": "office", "repo": "presenton/presenton", "url": "https://github.com/presenton/presenton", "stars": "11.2k", "cost": "무료(직접 설치)",
     "desc": "Gamma 같은 AI 발표자료 생성기의 오픈소스판.", "make": "주제만 주고 발표자료 초안"},

    # 디자인
    {"id": "awesome-design-md", "name": "awesome-design-md", "kind": "자료 모음", "area": "design", "repo": "VoltAgent/awesome-design-md", "url": "https://github.com/VoltAgent/awesome-design-md", "stars": "129k", "cost": "무료",
     "desc": "유명 사이트의 디자인 규칙을 DESIGN.md 한 파일로 정리한 모음. 프로젝트에 넣고 'DESIGN.md대로 만들어줘' 하면 그 분위기로 화면이 나와요.", "make": "원하는 분위기의 웹앱 화면"},
    {"id": "impeccable", "name": "impeccable", "kind": "스킬 모음", "area": "design", "repo": "pbakaus/impeccable", "url": "https://github.com/pbakaus/impeccable", "stars": "112k", "cost": "무료",
     "desc": "화면을 다듬고(polish) 점검(audit)하고, 'AI가 만든 티'를 찾아 주는 디자인 명령 모음.", "make": "완성 직전 화면 점검·마무리",
     "install": inst("https://github.com/pbakaus/impeccable")},
    {"id": "ui-ux-pro-max", "name": "UI UX Pro Max", "kind": "스킬", "area": "design", "repo": "nextlevelbuilder/ui-ux-pro-max-skill", "url": "https://github.com/nextlevelbuilder/ui-ux-pro-max-skill", "stars": "152k", "cost": "무료",
     "desc": "화면 스타일·색 조합·글꼴 짝·차트 종류를 골라 주는 디자인 지식 스킬.", "make": "디자인 방향 정하기, 색·글꼴 조합",
     "install": inst("https://github.com/nextlevelbuilder/ui-ux-pro-max-skill")},
    {"id": "excalidraw", "name": "Excalidraw", "kind": "서비스", "area": "design", "repo": "excalidraw/excalidraw", "url": "https://excalidraw.com/", "stars": "134.5k", "cost": "무료",
     "desc": "손그림 느낌의 도식을 그리는 화이트보드. 웹에서 바로 씁니다.", "make": "수업 도식, 개념도",
     "links": [{"label": "GitHub", "url": "https://github.com/excalidraw/excalidraw"}]},
    {"id": "excalidraw-mcp", "name": "Excalidraw 공식 커넥터", "kind": "커넥터", "area": "design", "repo": "excalidraw/excalidraw-mcp", "url": "https://claude.com/connectors/excalidraw-app-demo", "cost": "무료",
     "desc": "Excalidraw가 직접 만든 MCP 앱. Claude 대화창 안에서 손그림 도식을 그리고 Excalidraw로 옮겨 이어서 고칩니다.", "make": "대화하며 그리는 수업 도식",
     "links": [{"label": "GitHub", "url": "https://github.com/excalidraw/excalidraw-mcp"}]},

    # 일하는 방식
    {"id": "mattpocock-skills", "name": "매트포콕 스킬 모음", "kind": "스킬 모음", "area": "work", "repo": "mattpocock/skills", "url": "https://github.com/mattpocock/skills", "stars": "329k", "cost": "무료",
     "desc": "AI에게 '일하는 순서'를 가르치는 스킬. productivity 폴더의 grill-me(질문 공세로 계획 다듬기), teach(여러 번에 나눠 가르치기), handoff(다음 대화로 넘기기), to-questionnaire(결정을 설문으로)가 특히 쓸모 있어요.",
     "make": "계획서, 배움 노트, 인수인계 문서, 설문지",
     "install": "이 저장소의 skills/productivity 폴더에 있는 grill-me, grilling, teach, handoff, to-questionnaire, wait-what 스킬을 설치해줘.\nhttps://github.com/mattpocock/skills/tree/main/skills/productivity\ngrill-me는 grilling을 불러 쓰니 둘 다 꼭 설치하고, 설치 뒤 목록을 보여줘."},
    {"id": "grill-me", "name": "grill-me", "kind": "스킬", "area": "work", "repo": "mattpocock/skills · productivity/grill-me", "url": "https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me", "cost": "무료",
     "desc": "AI가 먼저 끈질기게 질문해 계획의 빈틈을 메우는 스킬. 실제 내용은 grilling 스킬에 있어서 둘을 함께 설치해야 해요.", "make": "영상 기획, 웹앱 기획, 연수 계획",
     "install": inst("https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me", "grill-me가 부르는 grilling 스킬(같은 폴더 옆)도 함께 설치해줘.")},
    {"id": "superpowers", "name": "superpowers", "kind": "스킬 모음", "area": "work", "repo": "obra/superpowers", "url": "https://github.com/obra/superpowers", "stars": "321k", "cost": "무료",
     "desc": "계획 → 작게 쪼개기 → 확인하며 만들기 순서를 AI에게 강제하는 개발 방법론 스킬.", "make": "조금 큰 웹앱을 단계적으로"},
    {"id": "n8n", "name": "n8n", "kind": "프로그램", "area": "work", "repo": "n8n-io/n8n", "url": "https://github.com/n8n-io/n8n", "stars": "208k", "cost": "무료(직접 설치)~유료",
     "desc": "구글 시트·메일·알림을 블록처럼 이어 업무를 자동화하는 도구.", "make": "설문 응답 → 시트 정리 → 메일 알림"},

    # 영상
    {"id": "remotion", "name": "Remotion", "kind": "프로그램", "area": "video", "repo": "remotion-dev/remotion", "url": "https://github.com/remotion-dev/remotion", "stars": "70.9k", "cost": "개인·소규모 무료",
     "desc": "글자·그림·움직임을 코드로 짜서 영상으로 만드는 도구. 가로·세로를 같은 내용으로 출력하기 쉬워요. 회사 규모에 따라 라이선스가 달라지니 확인하세요.",
     "make": "설명 영상, 쇼츠", "links": [{"label": "시작 템플릿", "url": "https://github.com/remotion-dev/template-helloworld"}]},
    {"id": "remotion-skills", "name": "Remotion 공식 스킬", "kind": "스킬 모음", "area": "video", "repo": "remotion-dev/skills", "url": "https://github.com/remotion-dev/skills", "cost": "무료",
     "desc": "AI가 Remotion을 제대로 쓰게 돕는 공식 스킬(자막·렌더·스튜디오·멀티미디어 등).", "install": inst("https://github.com/remotion-dev/skills")},
    {"id": "voicestudio", "name": "VoiceStudio", "kind": "앱", "area": "video", "repo": "debpalash/VoiceStudio", "url": "https://github.com/debpalash/VoiceStudio", "stars": "113k", "cost": "무료",
     "desc": "대본을 AI 목소리로 만드는 내 컴퓨터용 앱(Windows·macOS·Linux). 그래픽카드가 없어도 느리지만 됩니다.", "make": "내레이션, 더빙",
     "install": "VoiceStudio를 공식 설치 안내대로 설치해줘.\nhttps://github.com/debpalash/VoiceStudio/blob/main/docs/install/agent.md\n설치 뒤 한국어 목소리 두 개로 같은 문장을 만들어 비교할 수 있게 해줘."},
    {"id": "omnivoice", "name": "OmniVoice", "kind": "음성 모델", "area": "video", "repo": "k2-fsa/OmniVoice", "url": "https://github.com/k2-fsa/OmniVoice", "cost": "무료",
     "desc": "음질이 좋은 대신 느리고 메모리를 많이 쓰는 음성 모델. 연수 기록에서 10초 음성에 약 34~41초 걸렸고, 메모리 부족으로 실패한 적도 있어요."},
    {"id": "supertonic", "name": "Supertonic", "kind": "음성 모델", "area": "video", "repo": "supertone-inc/supertonic", "url": "https://github.com/supertone-inc/supertonic", "cost": "무료",
     "desc": "가볍고 빠른 음성 모델. 연수 기록에서 10초 음성에 약 9.6초."},
    {"id": "video-shotcraft", "name": "video-shotcraft", "kind": "스킬", "area": "video", "repo": "Vincentwei1021/video-shotcraft", "url": "https://github.com/Vincentwei1021/video-shotcraft", "cost": "무료",
     "desc": "영상 장면 구성(샷) 예제를 담은 저장소. 연수에서 '주소를 알 때' 예로 쓴 레포예요.", "install": "이 레포를 받아 예제를 지금 영상에 적용해줘.\nhttps://github.com/Vincentwei1021/video-shotcraft\n받았다는 말 대신, 바뀐 장면을 미리보기로 보여줘."},
    {"id": "canva", "name": "Canva", "kind": "서비스", "area": "video", "url": "https://www.canva.com/", "cost": "무료~유료",
     "desc": "웹에서 영상을 자르고 자막·음성을 맞추는 편집 서비스. 교사용 무료 요금제가 있어요.", "links": [{"label": "영상 편집 도움말", "url": "https://www.canva.com/help/"}]},
    {"id": "magnific", "name": "Magnific API", "kind": "API(유료)", "area": "video", "url": "https://www.magnific.ai/", "cost": "유료",
     "desc": "이미지·영상 생성 서비스. API 키를 연결하면 AI 앱이 대신 생성 요청을 보냅니다. 연수 기록: 5초 영상 1개 약 3분, 예상 3,500크레딧(1080p).", "make": "수업 영상 속 짧은 생성 장면"},
    {"id": "higgsfield", "name": "Higgsfield", "kind": "서비스", "area": "video", "url": "https://higgsfield.ai/", "cost": "유료",
     "desc": "이미지·영상 생성 서비스. Blender로 잡은 3D 구도를 생성 영상으로 바꾸는 연동이 공개돼 있지만, 연수에서는 'PC 연동 미검증'으로 소개됐어요."},
    {"id": "blender", "name": "Blender", "kind": "프로그램", "area": "video", "url": "https://www.blender.org/", "cost": "무료",
     "desc": "무료 3D 프로그램. 장면 구도·동작을 먼저 잡는 데 씁니다."},

    # GitHub
    {"id": "github", "name": "GitHub", "kind": "서비스", "area": "github", "url": "https://github.com/", "cost": "무료",
     "desc": "코드와 파일을 버전별로 보관·공유하는 곳. 공개 저장소는 누구나 보고, 비공개 저장소는 나만 봅니다."},
    {"id": "github-pages", "name": "GitHub Pages", "kind": "서비스", "area": "github", "url": "https://docs.github.com/ko/pages", "cost": "무료(공개 저장소)",
     "desc": "저장소의 HTML을 그대로 웹사이트로 열어 주는 무료 호스팅. 주소는 https://아이디.github.io/저장소이름/"},
    {"id": "github-actions", "name": "GitHub Actions", "kind": "서비스", "area": "github", "url": "https://docs.github.com/ko/actions", "cost": "공개 저장소 무료",
     "desc": "올릴 때마다·정해진 시간마다 로봇이 검사·배포·데이터 갱신을 해 주는 자동화. 설정은 .github/workflows/ 안의 .yml 파일."},
    {"id": "github-dev", "name": "github.dev", "kind": "서비스", "area": "github", "url": "https://docs.github.com/ko/codespaces/the-githubdev-web-based-editor", "cost": "무료",
     "desc": "저장소 화면에서 마침표(.) 키를 누르면 브라우저 안에 VS Code가 열려요. 설치 없이 여러 파일을 고치고 커밋."},
    {"id": "github-desktop", "name": "GitHub Desktop", "kind": "앱", "area": "github", "url": "https://desktop.github.com/", "cost": "무료",
     "desc": "명령어 없이 버튼으로 커밋·푸시하는 GitHub 공식 앱(Windows·macOS)."},
    {"id": "apps-script", "name": "구글 시트 + Apps Script", "kind": "서비스", "area": "github", "url": "https://developers.google.com/apps-script", "cost": "무료",
     "desc": "구글 시트에 붙는 작은 프로그램. 웹앱 주소(…/exec)를 만들어 웹앱이 시트를 읽고 쓰게 합니다. 서버 없이 쓰는 가장 쉬운 데이터베이스."},
    {"id": "claude-code-action", "name": "Claude Code GitHub Actions", "kind": "자동화", "area": "github", "repo": "anthropics/claude-code-action", "url": "https://github.com/anthropics/claude-code-action", "cost": "API 사용료",
     "desc": "이슈·PR에 @claude 라고 쓰면 Actions 안에서 Claude가 코드를 고치고 리뷰해 주는 공식 자동화."},

    # 하네스
    {"id": "harness", "name": "harness (revfactory)", "kind": "스킬", "area": "harness", "repo": "revfactory/harness", "url": "https://github.com/revfactory/harness", "stars": "9.2k", "cost": "무료",
     "desc": "분야만 말하면 그 일을 할 '에이전트 팀'(역할별 AI)과 그들이 쓸 스킬을 자동으로 설계하는 메타 스킬. 한국 개발자가 만들었어요.",
     "make": "자료 조사팀, 잡지 편집팀 같은 역할 분담",
     "install": "Claude Code에서 아래 두 줄을 실행해줘.\n/plugin marketplace add revfactory/harness\n/plugin install harness@harness-marketplace"},
    {"id": "teacher-harness", "name": "교사용 업무 하네스 (ray수학)", "kind": "하네스", "area": "harness", "repo": "ray-math/teacher-harness-release", "url": "https://github.com/ray-math/teacher-harness-release", "cost": "무료",
     "desc": "기존 양식과 참고자료를 주면 한글(hwpx)·공문 초안을 채워 주는 교사용 Codex 작업 폴더(Windows). 업무 설계·문서 처리·공문·근거 대조·명단 취합 스킬이 들어 있어요.",
     "make": "안내문·공문·계획서 초안, 명단 취합, 문서와 엑셀 대조",
     "install": "ZIP을 받아 압축을 풀고, 그 폴더를 Codex에서 프로젝트로 연 뒤 채팅에 입력:\n\n설치해줘."},
    {"id": "cc-harness", "name": "claude-code-harness", "kind": "플러그인", "area": "harness", "repo": "Chachamaru127/claude-code-harness", "url": "https://github.com/Chachamaru127/claude-code-harness", "cost": "무료",
     "desc": "계획 → 작업 → 검토 → 배포 순서를 지키게 하는 Claude Code 플러그인."},
    {"id": "agent-sdk", "name": "Claude Agent SDK", "kind": "개발 도구", "area": "harness", "repo": "anthropics/claude-agent-sdk-python", "url": "https://github.com/anthropics/claude-agent-sdk-python", "cost": "API 사용료",
     "desc": "Claude Code를 움직이는 '하네스'를 내 프로그램 안에서 쓰게 해 주는 공식 개발 도구(파이썬)."},

    # 활용 매뉴얼
    {"id": "awesome-claude-code", "name": "awesome-claude-code", "kind": "자료 모음", "area": "guide", "repo": "hesreallyhim/awesome-claude-code", "url": "https://github.com/hesreallyhim/awesome-claude-code", "stars": "56.8k", "cost": "무료",
     "desc": "Claude Code용 스킬·에이전트·플러그인·도구를 모은 목록. 새 도구를 찾을 때 먼저 봅니다."},
    {"id": "cc-docs-ko", "name": "Claude Code 공식 문서 (한국어)", "kind": "공식 문서", "area": "guide", "url": "https://code.claude.com/docs/ko/overview", "cost": "무료",
     "desc": "설치·사용법·GitHub Actions·스킬까지 공식 문서의 한국어판."},
    {"id": "cc-mastering", "name": "Claude Code 마스터링 (한국어 책)", "kind": "책", "area": "guide", "repo": "revfactory/claude-code-mastering", "url": "https://revfactory.github.io/claude-code-mastering", "cost": "무료",
     "desc": "기초부터 GitHub Actions·팀 활용까지 다룬 한국어 무료 책.", "links": [{"label": "GitHub", "url": "https://github.com/revfactory/claude-code-mastering"}]},
    {"id": "cc-docs-seilk", "name": "Claude Code Docs (KO/EN)", "kind": "자료 모음", "area": "guide", "repo": "seilk/claude-code-docs", "url": "https://github.com/seilk/claude-code-docs", "cost": "무료",
     "desc": "공식 문서를 바탕으로 스킬 작성 원칙 등 쓸모 있는 문서를 한국어로 정리한 저장소."},
    {"id": "anthropic-courses", "name": "Anthropic 공식 강의", "kind": "강의", "area": "guide", "repo": "anthropics/courses", "url": "https://github.com/anthropics/courses", "cost": "무료",
     "desc": "프롬프트 작성·도구 사용을 연습 문제로 배우는 공식 강의 노트(영어)."},
    {"id": "cookbooks", "name": "Claude Cookbooks", "kind": "예제 모음", "area": "guide", "repo": "anthropics/claude-cookbooks", "url": "https://github.com/anthropics/claude-cookbooks", "cost": "무료",
     "desc": "Claude API로 할 수 있는 일을 코드 예제로 모은 공식 요리책(개발자용)."},
    {"id": "skills-docs", "name": "스킬 사용법 (Claude 도움말)", "kind": "공식 문서", "area": "guide", "url": "https://support.claude.com/ko/articles/12512180", "cost": "무료",
     "desc": "Claude 앱에서 스킬을 켜고, ZIP으로 내 스킬을 올리는 공식 안내."},
]

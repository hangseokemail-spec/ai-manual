"""매뉴얼 그림(SVG)을 만듭니다.  python3 tools/figs.py  →  media/fig/*.svg
원자료의 그림을 옮기지 않고, 이 사이트의 단순한 선·상자 그림으로 새로 그립니다."""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "media", "fig")
FONT = "Pretendard Variable, Pretendard, Apple SD Gothic Neo, Malgun Gothic, sans-serif"
C = {"blue": ("#0b5cad", "#e6eef7"), "pink": ("#b5500f", "#fdf0e6"), "purple": ("#17406f", "#e3eaf2"),
     "teal": ("#3c719f", "#edf3f8"), "green": ("#2b8a3e", "#e6f4ea"), "orange": ("#c2570c", "#fdf0e6"),
     "gray": ("#4c5a68", "#f0f3f6"), "red": ("#c92a2a", "#ffeaea")}
INK, MUTED, LINE = "#16202c", "#4c5a68", "#d0d8e0"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class F:
    def __init__(self, w, h):
        self.w, self.h, self.e = w, h, []

    def add(self, s):
        self.e.append(s)
        return self

    def text(self, x, y, s, size=15, color=INK, anchor="middle", weight=500):
        lines = s.split("\n")
        for i, ln in enumerate(lines):
            yy = y + (i - (len(lines) - 1) / 2) * size * 1.3
            self.add(f'<text x="{x}" y="{yy:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="middle">{esc(ln)}</text>')
        return self

    def box(self, x, y, w, h, title, sub=None, color="blue", r=14, filled=True, tsize=16):
        st, fi = C[color]
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fi if filled else "#fff"}" stroke="{st}" stroke-width="1.6"/>')
        if sub:
            n = sub.count("\n") + 1
            total = tsize * 1.3 + 8 + n * 16.5
            top = y + h / 2 - total / 2
            self.text(x + w / 2, top + tsize * 0.65, title, tsize, st, weight=700)
            self.text(x + w / 2, top + tsize * 1.3 + 8 + n * 16.5 / 2, sub, 12.5, MUTED)
        else:
            self.text(x + w / 2, y + h / 2, title, tsize, st, weight=700)
        return self

    def arrow(self, x1, y1, x2, y2, color=MUTED, dash=False, both=False):
        d = ' stroke-dasharray="5 5"' if dash else ""
        ms = ' marker-start="url(#ah)"' if both else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2"{d} marker-end="url(#ah)"{ms}/>')
        return self

    def num(self, x, y, n, color="orange"):
        st, _ = C[color]
        self.add(f'<circle cx="{x}" cy="{y}" r="12" fill="{st}"/>')
        self.text(x, y + 1, str(n), 13, "#fff", weight=800)
        return self

    def rect(self, x, y, w, h, fill="#fff", stroke=LINE, r=8, sw=1.4, dash=False):
        d = ' stroke-dasharray="5 4"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        return self

    def save(self, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">'
               f'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>'
               f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.e) + "</svg>")
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)


def flow(name, steps, color="blue", h=210, top=None, colors=None):
    n = len(steps)
    w = 800
    gap = 34
    bw = (w - 40 - gap * (n - 1)) / n
    f = F(w, h)
    y = 60 if top else 45
    if top:
        f.text(w / 2, 26, top, 15, MUTED, weight=600)
    for i, s in enumerate(steps):
        x = 20 + i * (bw + gap)
        col = (colors or [color] * n)[i]
        f.box(x, y, bw, h - y - 30, s[0], s[1] if len(s) > 1 else None, col, tsize=15 if bw > 130 else 14)
        f.num(x + 16, y + 16, i + 1, col if col != "gray" else "gray")
        if i < n - 1:
            f.arrow(x + bw + 4, y + (h - y - 30) / 2, x + bw + gap - 4, y + (h - y - 30) / 2)
    f.save(name)


def main():
    # 작업 공간
    f = F(800, 260)
    f.rect(20, 20, 460, 220, "#fff", LINE, 16)
    f.rect(20, 20, 120, 220, C["gray"][1], LINE, 16)
    f.text(80, 50, "대화 목록", 13, MUTED)
    for i in range(4):
        f.rect(34, 70 + i * 30, 92, 20, "#fff", LINE, 6)
    f.rect(160, 40, 300, 46, C["blue"][1], C["blue"][0], 12)
    f.text(310, 63, "AI: 폴더의 파일 3개를 읽었어요", 13.5, C["blue"][0])
    f.rect(160, 100, 300, 46, "#fff", LINE, 12)
    f.text(310, 123, "나: 요약해서 '요약.docx'로 저장해줘", 13.5, INK)
    f.rect(160, 184, 300, 40, "#fff", C["blue"][0], 12)
    f.text(176, 204, "+  요청을 입력하세요", 13, MUTED, "start")
    f.box(560, 50, 220, 160, "📁 AI작업 폴더", "자료.pptx · 단원.pdf\n→ 요약.docx (새로 생김)", "teal")
    f.arrow(482, 120, 556, 120, both=True)
    f.text(520, 104, "읽기·저장", 12, MUTED)
    f.save("workspace")

    # 스킬 구조
    f = F(800, 300)
    f.rect(20, 20, 330, 260, "#fff", LINE, 16)
    f.text(40, 46, "📁 grill-me/   ← 스킬 폴더", 15, INK, "start", 700)
    rows = [("📄 SKILL.md", "이름 · 설명(언제 쓰는지) · 절차", "blue"), ("📁 scripts/", "필요하면 실행 도구", "gray"), ("📁 references/", "필요하면 참고 자료·양식", "gray")]
    for i, (a, b, col) in enumerate(rows):
        f.rect(46, 66 + i * 66, 280, 54, C[col][1], C[col][0], 10)
        f.text(62, 84 + i * 66, a, 14.5, C[col][0], "start", 700)
        f.text(62, 105 + i * 66, b, 12.5, MUTED, "start")
    f.text(570, 36, "설치하는 세 가지 방법", 15, MUTED, weight=700)
    ways = [("① 요청문으로", "Claude Code · Codex에\n'이 주소의 스킬 설치해줘'", "blue"), ("② ZIP 올리기", "Claude 앱 Customize → Skills\n→ Upload a skill", "teal"), ("③ 플러그인", "/plugin marketplace add\n저장소 → 골라 설치", "purple")]
    for i, (a, b, col) in enumerate(ways):
        y = 56 + i * 76
        f.rect(400, y, 370, 64, C[col][1], C[col][0], 12)
        f.text(416, y + 32, a, 15, C[col][0], "start", 800)
        f.text(530, y + 32, b, 12, INK, "start")
        f.arrow(352, 150, 396, y + 32, dash=True)
    f.save("skill-anatomy")

    # 고리
    f = F(800, 300)
    pts = [(400, 60, "관찰", "결과를 끝까지 본다", "blue"), (640, 150, "질문", "무엇이 어디서 이상한지", "orange"), (400, 240, "수정", "살릴 것은 두고 고친다", "purple"), (160, 150, "재확인", "말 말고 결과로 확인", "green")]
    for x, y, a, b, col in pts:
        f.box(x - 105, y - 34, 210, 68, a, b, col)
    f.arrow(505, 80, 600, 116)
    f.arrow(600, 184, 505, 226)
    f.arrow(295, 226, 200, 184)
    f.arrow(200, 116, 295, 80)
    f.text(400, 150, "두세 바퀴면\n결과가 달라져요", 15, MUTED, weight=600)
    f.save("loop")

    # 키
    f = F(800, 280)
    f.box(20, 30, 240, 150, "💻 내 컴퓨터", ".env 파일에만 키\n.gitignore로 업로드 막기", "green")
    f.box(280, 30, 240, 150, "⚙️ GitHub 자동 작업", "Settings → Secrets\n${{ secrets.이름 }}", "blue")
    f.box(540, 30, 240, 150, "🌐 웹 화면·채팅", "키를 넣으면 전부 공개\n채팅·슬라이드·config.js ✗", "red")
    f.text(140, 214, "✓ 안전", 15, C["green"][0], weight=800)
    f.text(400, 214, "✓ 안전 (기록에 *** 로 가림)", 15, C["blue"][0], weight=800)
    f.text(660, 214, "✗ 절대 금지", 15, C["red"][0], weight=800)
    f.text(400, 254, "새어 나가면: ① 키 삭제·재발급 → ② 파일 삭제·.gitignore → ③ 새 키는 .env/Secrets에만", 13.5, MUTED)
    f.save("key-safe")

    flow("pptx-flow", [("자료 올리기", "PDF·지난 PPT·메모"), ("구성안 확인", "장별 제목·핵심 한 줄"), ("pptx로 제작", "편집 가능한 도형"), ("그림으로 검수", "넘침·겹침·오류"), ("내려받기", "PPT에서 마무리")])
    flow("report-flow", [("원자료 엑셀", "그대로 보관", ), ("살펴보기", "빈칸·이상값"), ("분석표 .xlsx", "수식으로 계산"), ("한 칸 검산", "직접 확인"), ("보고서 .docx", "같은 숫자 인용")], colors=["gray", "blue", "green", "orange", "purple"])
    flow("hwpx-flow", [("메모·양식", "날짜·장소·회신"), ("hwpx 스킬", "코난쌤 hwpx-skill"), (".hwpx 생성", "표·글꼴 편집 가능"), ("검사·렌더", "쪽 넘김 확인"), ("한글에서 확인", "직접 다듬기")], colors=["gray", "teal", "teal", "orange", "blue"])
    flow("fill-flow", [("양식 1장", "첫 장은 예시로 채움"), ("명단 엑셀", "30명"), ("칸 짝 확인", "성명 ↔ E열"), ("1인 1장 생성", "서식 그대로"), ("세 장 확인", "앞·중간·끝")], colors=["gray", "gray", "orange", "teal", "blue"])
    flow("design-flow", [("진단", "전 화면 + 문제 5개"), ("분위기 고르기", "DESIGN.md"), ("다시 만들기", "frontend-design"), ("점검·마무리", "impeccable"), ("학생 눈으로", "휴대폰·어두운 화면")], colors=["gray", "purple", "blue", "orange", "green"])
    flow("video-pipeline", [("대본", "grill-me로 정하기"), ("AI 목소리", "VoiceStudio"), ("장면", "Remotion"), ("가로·세로 MP4", "16:9 · 9:16"), ("마무리", "Remotion·Canva")], colors=["purple", "pink", "pink", "pink", "teal"])
    flow("canva-steps", [("재료 받기", "장면·음성·자막 따로"), ("올리기", "업로드·재생"), ("자르기", "페이지 분할"), ("자막 맞추기", "캡션"), ("MP4 저장", "공유 → 다운로드")], colors=["gray", "teal", "teal", "teal", "blue"])
    flow("repo-pick", [("찾기 맡기기", "용도만 말하기"), ("3개만", "별·업데이트·라이선스"), ("미리보기", "데모·그림 비교"), ("하나만 적용", "전·후 장면 확인")], colors=["gray", "blue", "orange", "green"])
    flow("character-flow", [("사진 여러 장", "동의받은 것만"), ("캐릭터 시트", "각도·표정"), ("첫 장면", "얼굴·옷 유지"), ("5초 + 10초", "마지막 프레임 연장"), ("소리 합치기", "대사·효과음")], colors=["gray", "pink", "pink", "pink", "teal"])
    flow("pages-flow", [("index.html", "내 웹앱 폴더"), ("올리기(push)", "GitHub 저장소"), ("Pages 빌드", "Actions 탭 ✓"), ("주소로 열림", "아이디.github.io/앱")], colors=["gray", "purple", "orange", "green"])

    # API
    f = F(800, 250)
    f.box(20, 70, 140, 90, "나", "사진 + 요청", "gray")
    f.box(200, 70, 160, 90, "AI 앱", "Codex · Claude Code", "blue")
    f.box(400, 70, 160, 90, "생성 API", "키로 이용 허락", "orange")
    f.box(600, 70, 180, 90, "5초 영상", "→ Remotion으로 합치기", "pink")
    f.arrow(164, 115, 196, 115)
    f.arrow(364, 115, 396, 115)
    f.arrow(564, 115, 596, 115)
    f.rect(220, 186, 120, 34, C["green"][1], C["green"][0], 8)
    f.text(280, 203, "🔑 .env", 13.5, C["green"][0], weight=700)
    f.arrow(280, 184, 280, 164, dash=True)
    f.text(400, 36, "사이트에서 누르던 '생성'을 AI 대화에서 맡깁니다 · 5초 1개 약 3분 · 약 3,500크레딧(ray수학 기록)", 13, MUTED)
    f.save("api-flow")

    # 앱 시작
    f = F(800, 300)
    f.rect(20, 20, 760, 260, "#fff", LINE, 16)
    f.rect(20, 20, 200, 260, C["gray"][1], LINE, 16)
    f.rect(36, 44, 168, 34, "#fff", C["blue"][0], 8)
    f.text(120, 61, "✎ 새 채팅", 14, C["blue"][0], weight=700)
    f.num(212, 61, 2)
    f.text(44, 104, "프로젝트", 12, MUTED, "start")
    f.rect(36, 116, 168, 30, C["teal"][1], C["teal"][0], 8)
    f.text(52, 131, "📁 Downloads", 13.5, C["teal"][0], "start", 700)
    f.num(212, 131, 1)
    f.rect(36, 152, 168, 28, "#fff", LINE, 8, dash=True)
    f.text(120, 166, "+ 폴더 추가", 12.5, MUTED)
    f.rect(250, 206, 500, 52, "#fff", C["blue"][0], 12)
    f.text(268, 232, "여기에 설치 요청문을 붙여넣기", 14, MUTED, "start")
    f.num(740, 206, 3)
    f.text(500, 120, "① 다운로드 폴더를 프로젝트로 추가\n② 왼쪽 위 '새 채팅' → Downloads 선택\n③ 아래 입력창에 요청문", 15, INK, weight=600)
    f.save("app-start")

    # 목소리 속도
    f = F(800, 260)
    f.text(400, 26, "음성 10초를 만드는 데 걸린 시간 (같은 PC · 로딩 제외 · ray수학 기록)", 14, MUTED, weight=600)
    data = [("Windows 기본 음성", 0.6, "약 0.6초", "green"), ("Supertonic", 9.6, "약 9.6초", "blue"), ("OmniVoice", 41, "약 34~41초", "pink")]
    for i, (nm, v, lab, col) in enumerate(data):
        y = 60 + i * 62
        f.text(170, y + 18, nm, 14.5, INK, "end", 700)
        bw = max(6, v / 41 * 520)
        f.rect(186, y, bw, 36, C[col][1], C[col][0], 6)
        f.text(186 + bw + 10, y + 18, lab, 14, C[col][0], "start", 700)
    f.text(400, 244, "빠르다고 음질이 좋은 건 아니에요. 같은 문장으로 들어 보고 고르세요.", 13, MUTED)
    f.save("voice-speed")

    # Remotion Studio
    f = F(800, 330)
    f.rect(20, 20, 760, 290, "#fff", LINE, 14)
    f.rect(30, 30, 150, 200, C["gray"][1], LINE, 8)
    f.text(105, 50, "① 목록", 13.5, INK, weight=700)
    f.rect(42, 66, 126, 26, "#fff", C["pink"][0], 6); f.text(105, 79, "가로 16:9", 12.5, C["pink"][0])
    f.rect(42, 98, 126, 26, "#fff", LINE, 6); f.text(105, 111, "세로 9:16", 12.5, MUTED)
    f.rect(196, 30, 400, 200, "#1e222a", "#1e222a", 8)
    f.text(396, 110, "② 화면 (지금 장면)", 15, "#fff", weight=700)
    f.rect(300, 140, 190, 34, "none", "#e0762b", 4, sw=2.5); f.text(395, 157, "제목 (눌러서 선택)", 13, "#d5e3f2")
    f.rect(612, 30, 158, 200, C["gray"][1], LINE, 8)
    f.text(691, 50, "속성", 13.5, INK, weight=700)
    for i, nm in enumerate(["Scale 크기", "Color 색", "Text align 정렬"]):
        f.rect(624, 66 + i * 36, 134, 28, "#fff", LINE, 6); f.text(691, 80 + i * 36, nm, 12.5, MUTED)
    f.rect(690, 186, 70, 30, C["blue"][0], C["blue"][0], 6); f.text(725, 201, "Render", 12.5, "#fff", weight=700)
    f.text(640, 201, "⑥", 15, C["orange"][0], weight=800)
    f.text(46, 254, "③ ▶", 15, INK, "start", 700)
    f.rect(100, 248, 660, 12, C["gray"][1], LINE, 6); f.rect(100, 248, 230, 12, C["pink"][1], C["pink"][0], 6)
    f.text(430, 274, "④ 타임바 — 끌어서 시점 이동", 12.5, MUTED)
    for i, nm in enumerate(["배경", "제목", "음성"]):
        f.rect(100 + i * 222, 284, 210, 18, [C["teal"][1], C["blue"][1], C["pink"][1]][i], LINE, 4)
        f.text(205 + i * 222, 293, "⑤ 트랙: " + nm, 11.5, MUTED)
    f.save("remotion-studio")

    # 저장소 해부
    f = F(800, 320)
    f.rect(20, 20, 760, 280, "#fff", LINE, 12)
    f.text(40, 48, "anthropics / skills", 17, C["blue"][0], "start", 700); f.num(240, 48, 1)
    f.rect(560, 34, 90, 28, C["gray"][1], LINE, 6); f.text(605, 48, "⭐ 198k", 13, INK, weight=700); f.num(664, 48, 2)
    f.rect(40, 74, 480, 30, C["gray"][1], LINE, 6); f.text(52, 89, "최근 커밋 · 2 days ago", 12.5, MUTED, "start"); f.num(530, 89, 3)
    for i, nm in enumerate(["📁 skills", "📁 spec", "📄 README.md", "📄 LICENSE"]):
        f.rect(40, 112 + i * 30, 480, 28, "#fff", LINE, 4); f.text(54, 126 + i * 30, nm, 13, INK, "start")
    f.rect(560, 74, 200, 120, C["gray"][1], LINE, 8)
    f.text(576, 94, "About", 13.5, INK, "start", 700)
    f.text(576, 118, "한 줄 설명\n라이선스 · 웹사이트", 12.5, MUTED, "start"); f.num(744, 94, 4)
    f.rect(40, 240, 720, 48, C["blue"][1], C["blue"][0], 8)
    f.text(56, 264, "README — 설치·사용법 (제일 먼저 읽기)", 14, C["blue"][0], "start", 700); f.num(744, 264, 5)
    f.save("repo-anatomy")

    # 폴더 트리
    f = F(800, 360)
    rows = [("📄 index.html", "웹사이트 첫 화면"), ("📄 README.md", "설명서 — 먼저 읽기"), ("📄 CLAUDE.md · AGENTS.md", "AI에게 주는 작업 지침"), ("📄 .gitignore", "올리지 않을 파일(비밀 키 등)"), ("📁 .github/workflows/", "자동 작업(Actions) 설정"),
            ("📁 assets/", "CSS·JS·그림 재료"), ("📁 data/", "화면에 보일 내용(JSON)"), ("📁 media/", "영상·그림"), ("📁 tools/", "만들기·검사 프로그램"), ("📁 apps-script/", "구글 시트 연결 코드")]
    for i, (a, b) in enumerate(rows):
        y = 20 + i * 33
        col = "purple" if a.startswith("📁 .") or a.startswith("📄 .") else ("blue" if a.startswith("📄") else "teal")
        f.rect(30, y, 300, 28, C[col][1], C[col][0], 6)
        f.text(44, y + 14, a, 13.5, C[col][0], "start", 700)
        f.text(350, y + 14, "→ " + b, 13.5, INK, "start")
    f.save("folders")

    # 커밋 타임라인
    f = F(800, 230)
    f.add(f'<line x1="40" y1="110" x2="760" y2="110" stroke="{LINE}" stroke-width="4"/>')
    msgs = ["처음 올림", "카드 4장", "디자인", "오타 수정", "영상 추가", "되돌리기"]
    for i, m in enumerate(msgs):
        x = 70 + i * 128
        f.add(f'<circle cx="{x}" cy="110" r="11" fill="#fff" stroke="{C["purple"][0]}" stroke-width="3"/>')
        f.text(x, 146, m, 13, INK)
        f.text(x, 166, "커밋 " + "abcdef"[i] + "1f2", 11, MUTED)
    for i, lab in ((1, "v0.1.0"), (4, "v1.0.0")):
        x = 70 + i * 128
        f.rect(x - 38, 52, 76, 28, C["orange"][1], C["orange"][0], 6)
        f.text(x, 66, "🏷 " + lab, 12.5, C["orange"][0], weight=700)
        f.arrow(x, 82, x, 96)
    f.text(400, 206, "커밋 = 저장 한 번 · 태그/릴리스 = 그중 하나에 붙인 이름표 · 되돌리기(revert)도 새 커밋으로 남아요", 13, MUTED)
    f.save("git-timeline")

    # Actions
    f = F(800, 270)
    for i, (a, b, col) in enumerate([("on:", "언제 — push · 매일 06시 · 버튼", "purple"), ("runs-on:", "어디서 — ubuntu-latest", "blue"), ("steps:", "무엇을 — 받기 → 검사 → 배포", "teal")]):
        f.rect(20, 30 + i * 70, 400, 56, C[col][1], C[col][0], 10)
        f.text(40, 58 + i * 70, a, 16, C[col][0], "start", 800)
        f.text(140, 58 + i * 70, b, 13.5, INK, "start")
    f.arrow(430, 135, 490, 135)
    f.box(500, 40, 280, 60, "✓ 성공", "사이트가 새로 만들어짐", "green")
    f.box(500, 170, 280, 60, "✗ 실패", "어느 줄인지 기록 → AI에게", "red")
    f.text(640, 136, "Actions 탭에서 확인", 13, MUTED)
    f.save("actions-flow")

    # 시트 DB
    f = F(800, 250)
    f.box(20, 60, 220, 120, "웹앱", "GitHub Pages\n(누구나 접속)", "purple")
    f.box(290, 60, 220, 120, "Apps Script", "…/exec 주소\n받을 내용만 검사", "orange")
    f.box(560, 60, 220, 120, "구글 시트", "피드백 탭 · 추가자료 탭", "green")
    f.arrow(244, 100, 286, 100); f.text(265, 48, "의견 보내기 →", 11.5, MUTED)
    f.arrow(286, 142, 244, 142); f.text(265, 196, "← 자료 읽기", 11.5, MUTED)
    f.arrow(514, 120, 556, 120, both=True)
    f.text(400, 220, "키가 필요 없어요 · 주소는 공개 입구라서 개인정보는 받지 않기", 13.5, MUTED)
    f.save("sheet-db")

    # grill
    f = F(800, 280)
    qa = [("AI", "누가 이 웹앱을 쓰나요? 학생, 선생님, 둘 다?", "blue"), ("나", "학생이 쓰고, 나는 모아서 봐.", "gray"), ("AI", "학생은 로그인해야 하나요? 이름이 공개돼도 되나요?", "blue"), ("나", "모르겠어. 선택지 3개와 추천을 줘.", "gray")]
    for i, (who, s, col) in enumerate(qa):
        y = 20 + i * 62
        x = 30 if who == "AI" else 300
        f.rect(x, y, 470, 48, C[col][1], C[col][0], 14)
        f.text(x + 16, y + 24, who + "  " + s, 14, C[col][0] if who == "AI" else INK, "start", 600)
    f.save("grill")

    # 매트포콕 셋
    f = F(800, 230)
    for i, (a, b, c, col) in enumerate([("/teach", "여러 번에 나눠 배우기", "폴더에 진도 기록", "blue"), ("/handoff", "다음 대화로 넘기기", "인수인계 문서 한 장", "purple"), ("/to-questionnaire", "남에게 물을 것 정리", "선택지 있는 설문지", "teal")]):
        x = 20 + i * 260
        f.rect(x, 30, 240, 170, C[col][1], C[col][0], 14)
        f.text(x + 120, 72, a, 18, C[col][0], weight=800)
        f.text(x + 120, 122, b, 14.5, INK, weight=700)
        f.text(x + 120, 152, "→ " + c, 13, MUTED)
    f.save("matt")

    # AI와 GitHub
    f = F(800, 230)
    for i, (a, b, c, col) in enumerate([("AI에게 맡기기", "'고쳐서 올려줘'", "Claude Code · Codex", "blue"), ("웹에서 직접", "마침표(.) → github.dev", "설치 없음", "purple"), ("버튼으로", "GitHub Desktop", "Commit → Push", "teal")]):
        x = 20 + i * 260
        f.rect(x, 30, 240, 170, C[col][1], C[col][0], 14)
        f.text(x + 120, 72, a, 17, C[col][0], weight=800)
        f.text(x + 120, 122, b, 14.5, INK, weight=700)
        f.text(x + 120, 152, c, 13, MUTED)
    f.save("ai-github")

    # 검증 깊이
    f = F(800, 250)
    lv = [("혼자 보는 초안", "피해 큰 문장만\n원문 확인", "gray"), ("수업 자료", "숫자·사실 전부\n+ 교과서 대조", "blue"), ("평가·기록", "전부 확인\n+ 새 대화 검토", "orange"), ("공개·발행", "위 전부\n+ 인용·날짜 하나하나", "red")]
    for i, (a, b, col) in enumerate(lv):
        x = 20 + i * 192
        h = 110 + i * 25
        f.box(x, 220 - h, 176, h, a, b, col)
    f.arrow(40, 236, 760, 236)
    f.text(400, 24, "결과가 멀리 갈수록 깊게 확인합니다", 14, MUTED, weight=600)
    f.save("verify")

    flow("handover", [("엉킨 대화", "같은 지적 두 번"), ("정리문", "확정·버린 것·남은 일"), ("새 대화", "3줄 요청 + 재료"), ("프로젝트 지침", "반복 설명은 고정")], colors=["red", "orange", "blue", "green"])

    # 세특 경계
    f = F(800, 260)
    cols = [("맡김", "AI가 하고 내가 훑음", "맞춤법·어미 통일\nByte 세기·금지 표현 찾기", "green"), ("함께", "AI 후보, 내가 고름", "사실 후보 뽑기\n근거 대조 판정", "blue"), ("내가", "AI 안 씀", "관찰·사실 목록\n첫 초안·NEIS 입력", "orange"), ("하지 않음", "", "실명 넣기·키워드로 생성\n자기평가 대신 쓰기", "red")]
    for i, (a, b, c, col) in enumerate(cols):
        x = 20 + i * 192
        f.rect(x, 30, 176, 200, C[col][1], C[col][0], 14)
        f.text(x + 88, 64, a, 18, C[col][0], weight=800)
        if b:
            f.text(x + 88, 92, b, 12.5, MUTED)
        f.text(x + 88, 160, c, 13, INK, weight=600)
    f.save("seteuk")

    # 글만 쓰면 슬라이드
    f = F(800, 270)
    f.box(20, 85, 150, 100, "수업 노트", "메모·교과서 요약\n수식도 그대로", "gray")
    f.arrow(174, 135, 214, 135)
    f.box(218, 85, 160, 100, "slides.md", "--- 로 장 나누기\n글만 고치면 끝", "blue")
    f.arrow(382, 120, 432, 70)
    f.arrow(382, 150, 432, 200)
    f.box(436, 20, 190, 100, "Marp", "HTML · PDF로 나눠 주기\n가볍고 빠름", "teal")
    f.box(436, 150, 190, 100, "Slidev", "웹에서 클릭하며 발표\n발표자 화면 · Pages", "purple")
    f.box(650, 85, 130, 100, "pptx 카드", "PowerPoint에서\n고쳐야 하면", "orange", filled=False, tsize=15)
    f.arrow(630, 70, 680, 100, dash=True)
    f.save("md-slides")

    # 자료 묶음
    f = F(800, 280)
    files = [("PDF", "red"), ("PPT", "orange"), ("워드", "blue"), ("엑셀", "green")]
    for i, (a, col) in enumerate(files):
        f.rect(24, 30 + i * 56, 110, 44, C[col][1], C[col][0], 10)
        f.text(79, 52 + i * 56, a, 15, C[col][0], weight=800)
    f.text(79, 262, "자료 폴더", 13, MUTED, weight=600)
    f.arrow(140, 110, 196, 80)
    f.arrow(140, 170, 196, 200)
    f.box(200, 30, 200, 96, "MarkItDown", "워드·PPT(노트까지)·엑셀\n빠르고 가벼움", "blue")
    f.box(200, 154, 200, 96, "Docling", "표가 많은 PDF·스캔본\n표를 표 그대로", "purple")
    f.arrow(404, 78, 456, 130)
    f.arrow(404, 202, 456, 150)
    f.box(460, 90, 150, 100, "📁 변환/", "파일마다 .md\n글이라 검색·확인 쉬움", "teal")
    f.arrow(614, 140, 650, 140)
    f.box(654, 90, 126, 100, "AI 정리", "목록표 · 요약\n겹치는 내용", "green")
    f.save("doc-pack")

    flow("diagram", [("말로 설명", "개념과 관계"), ("Mermaid 코드", "AI가 글로 쓴 도식"), ("Excalidraw", "붙여넣고 삽입"), ("손보기", "색·위치·글자"), ("내보내기", "PNG · SVG")],
         colors=["gray", "blue", "purple", "orange", "green"])

    # 에이전트 팀
    f = F(800, 300)
    f.box(20, 110, 150, 80, "하네스 구성해줘", "내 일을 한 줄로", "gray", tsize=15)
    f.arrow(174, 150, 214, 150)
    f.rect(218, 20, 330, 260, "#fff", LINE, 16)
    f.text(383, 44, "AI가 설계한 팀 (예: 과학 소식지)", 13.5, MUTED, weight=700)
    f.box(318, 62, 130, 56, "편집장", "나누고 모으기", "purple", tsize=15)
    for i, (a, b, col) in enumerate([("조사", "자료 찾기", "blue"), ("작성", "글 쓰기", "teal"), ("검수", "사실 확인", "red")]):
        x = 232 + i * 106
        f.box(x, 170, 94, 90, a, b, col, tsize=15)
        f.arrow(383, 120, x + 47, 166)
    f.arrow(552, 150, 592, 150)
    f.box(596, 30, 184, 110, "📁 .claude/", "agents/ 역할 설명서\nskills/ 일하는 순서", "teal")
    f.box(596, 168, 184, 110, "하네스 회고해줘", "써 본 뒤 고친 점을\n다음 설계에 반영", "orange", tsize=15)
    f.save("agent-team")

    # 교사용 업무 하네스 폴더
    f = F(800, 300)
    f.rect(20, 20, 360, 260, "#fff", LINE, 16)
    f.text(40, 46, "📁 teacher-harness-release/", 15, INK, "start", 700)
    rows = [("📄 AGENTS.md", "매번 지킬 공통 원칙", "blue"), ("📁 .agents/skills/", "업무별 절차(공문·대조…)", "teal"),
            ("📁 .agent/shared/", "실제 실행 도구", "gray"), ("📁 .agent/index/", "내 컴퓨터의 경로·설정", "gray")]
    for i, (a, b, col) in enumerate(rows):
        f.rect(46, 62 + i * 52, 310, 44, C[col][1], C[col][0], 10)
        f.text(60, 84 + i * 52, a, 14, C[col][0], "start", 700)
        f.text(214, 84 + i * 52, b, 12, MUTED, "start")
    f.text(590, 36, "'설치해줘' 한마디면", 15, MUTED, weight=700)
    for i, (a, col) in enumerate([("① 지금 환경 점검", "gray"), ("② 실행 환경 설치", "blue"), ("③ 한글 예제로 읽기·저장 시험", "teal"), ("④ 한글 도구 연결(MCP)", "purple"), ("⑤ 완료·실패·미검증 보고", "green")]):
        f.rect(430, 54 + i * 46, 340, 38, C[col][1], C[col][0], 10)
        f.text(446, 73 + i * 46, a, 13.5, C[col][0], "start", 700)
    f.arrow(384, 150, 426, 150)
    f.save("harness-folder")

    flow("work-fill", [("작년 문서", "기존 양식 .hwpx"), ("올해 메모", "날짜·대상·장소"), ("하네스", "서식은 그대로\n내용만 바꿈"), ("Output 폴더", "00_제목.hwpx"), ("내가 대조", "없는 정보는\n'확인 필요'")],
         colors=["gray", "gray", "orange", "blue", "green"])

    # 스킬 다시 쓰기 고리
    f = F(800, 300)
    pts = [(400, 60, "SKILL.md", "언제 쓰나 + 처리 절차", "blue"), (640, 150, "첫 실행", "input → output", "orange"), (400, 240, "원문과 대조", "없는 내용·남은 흔적", "red"), (160, 150, "규칙 보태기", "놓친 확인 한 줄씩", "green")]
    for x, y, a, b, col in pts:
        f.box(x - 105, y - 34, 210, 68, a, b, col)
    f.arrow(505, 80, 600, 116)
    f.arrow(600, 184, 505, 226)
    f.arrow(295, 226, 200, 184)
    f.arrow(200, 116, 295, 80)
    f.text(400, 150, "다른 자료로\n한 번 더", 15, MUTED, weight=600)
    f.save("skill-loop")

    # 모델 고르기
    f = F(800, 270)
    cards = [("정해진 항목만\n많이 반복", "작은 모델\n낮은 생각 깊이", "green"), ("여러 자료의\n숫자·일정 맞추기", "중간 모델\nmedium부터", "blue"),
             ("만든 도구의\n오류 고치기", "코딩 강한 모델\nmedium부터", "purple"), ("조건이 충돌하는\n새 설계", "가장 큰 모델\nmedium → 높게", "orange")]
    for i, (a, b, col) in enumerate(cards):
        x = 20 + i * 192
        f.rect(x, 30, 176, 210, C[col][1], C[col][0], 14)
        f.text(x + 88, 82, a, 15, C[col][0], weight=800)
        f.arrow(x + 88, 116, x + 88, 146)
        f.text(x + 88, 186, b, 14, INK, weight=600)
    f.text(400, 258, "출발점일 뿐 — 같은 입력으로 두 설정을 비교해 정합니다", 13, MUTED, weight=600)
    f.save("model-pick")

    # 수업 웹앱
    flow("sim-verify", [("검증표 먼저", "이 값을 넣으면\n이 결과"), ("만들기", "HTML 한 파일\n+ 검증 모드"), ("새 대화 채점", "만든 대화가\n아닌 곳에서"), ("내가 3개만", "핵심 값 직접\n넣어 보기"), ("불합격만", "그 항목만\n돌려보내기")],
         colors=["orange", "blue", "purple", "green", "red"])
    flow("quiz-flow", [("문항 5개", "정답 근거\n한 줄씩"), ("한 파일 퀴즈", "index.html"), ("휴대폰으로", "엄지로\n눌러 보기"), ("고칠 곳만", "범위를 좁혀\n요청"), ("오답만 다시", "기능 하나씩\n더하기")],
         colors=["gray", "green", "blue", "orange", "purple"])
    flow("app-fix", [("증상·재현", "무엇을 하면\n무엇이 안 되나"), ("콘솔 오류", "F12 → Console\n빨간 줄"), ("원인 후보", "2~3개와\n확인 방법"), ("가장 작은 수정", "원인 한 곳만"), ("같은 순서로", "다시 눌러\n확인")],
         colors=["gray", "red", "orange", "blue", "green"])
    flow("app-share", [("배포 전 점검", "한 파일·외부 통신\n개인정보 칸 없음"), ("GitHub Pages", "누구나 여는\n주소"), ("QR 코드", "칠판·학습지에"), ("학교 기기로", "크롬북·태블릿\n와이파이에서")],
         colors=["red", "purple", "blue", "green"])

    # 논문·R&E
    flow("rs-search", [("관심 주제", "막연해도 OK"), ("질문 카드", "PICO 칸 채우기"), ("검색식 3단계", "넓게·중간·좁게"), ("직접 실행", "PubMed 고급 검색"), ("검색 기록표", "날짜·식·건수")],
         colors=["gray", "blue", "purple", "orange", "green"])
    f = F(800, 270)
    f.text(400, 24, "주장의 강도 사다리 — 위로 갈수록 원문에서 멀어집니다", 14, MUTED, weight=700)
    for i, (a, b, col) in enumerate([("③ 흔히 부풀려지는 말", "\"사람의 우울증을 고친다\" — 예상일 뿐", "red"), ("② 저자가 해석한 것", "\"장-뇌 축의 관련을 시사한다\"", "orange"), ("① 실제로 측정한 것", "쥐 12마리, 행동 점수 차이와 p값", "green")]):
        y = 44 + i * 74
        w = 460 + i * 120
        f.box(400 - w / 2, y, w, 62, a, b, col, tsize=15)
    f.save("claim-ladder")
    f = F(800, 250)
    for i, (a, b, c, col) in enumerate([("① 있는가", "DOI·PubMed로", "기록 없음 ≠ 가짜\nKCI·RISS도 찾기", "blue"), ("② 서지가 맞는가", "제목·저자·연도·학술지", "DOI는 진짜인데\n다른 논문일 때", "purple"), ("③ 그 말을 하는가", "본문 문장 ↔ 원문", "사람이 원문을\n직접 연다", "orange"), ("④ 철회되지 않았나", "Crossref 기록", "updated-by에\nRetraction?", "red")]):
        x = 20 + i * 192
        f.rect(x, 24, 176, 200, C[col][1], C[col][0], 14)
        f.text(x + 88, 58, a, 16, C[col][0], weight=800)
        f.text(x + 88, 88, b, 12.5, MUTED)
        f.text(x + 88, 160, c, 13, INK, weight=600)
    f.save("ref-check")
    flow("mini-review", [("종합 표", "논문 × 하위 질문"), ("합의·불일치·공백", "근거 논문 ID"), ("근거 붙인 초안", "문장마다 [ID]"), ("새 대화 심사", "적대적 심사자"), ("AI 사용 공개", "방법·감사의 글")],
         colors=["blue", "purple", "green", "red", "gray"])
    f = F(800, 260)
    cols = [("AI가", "튜터만", "질문하기 · 점검하기\n원문 위치 알려 주기", "green"), ("학생이", "직접", "검색 · 읽기 · 요약\n보고서 문장", "blue"), ("교사가", "확인", "기준표 · 면담\n생명윤리 심의", "orange"), ("하지 않음", "", "대필 · 판별기 점수로\n학생 판정", "red")]
    for i, (a, b, c, col) in enumerate(cols):
        x = 20 + i * 192
        f.rect(x, 30, 176, 200, C[col][1], C[col][0], 14)
        f.text(x + 88, 64, a, 18, C[col][0], weight=800)
        if b:
            f.text(x + 88, 92, b, 12.5, MUTED)
        f.text(x + 88, 160, c, 13, INK, weight=600)
    f.save("rne-roles")
    print("그림", len(os.listdir(OUT)), "개")


if __name__ == "__main__":
    main()

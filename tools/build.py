"""원본(tools/content/*.py) → data/catalog.json, data/tools.json, data/manuals/<id>.json
원칙·매뉴얼 원본(guide/) → data/prompts.json (프롬프트 탭: 원칙에 딸린 것 + 매뉴얼 부록 A)

    python3 tools/build.py

아직 녹화하지 않은 영상·그림은 매뉴얼에서 자동으로 빠지고(경고 출력), 카드의 '영상 N' 표시는 실제 파일 수로 셉니다.
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "content"))
import catalog, m_basic, m_skills, m_video, m_github, m_work, m_app, m_research  # noqa: E402

MANUALS = {}
for mod in (m_basic, m_skills, m_video, m_github, m_work, m_app, m_research):
    MANUALS.update(mod.M)

warn = []
tool_ids = {t["id"] for t in catalog.TOOLS}


def media_ok(md):
    if not md:
        return None
    if os.path.exists(os.path.join(ROOT, md["src"])):
        return md
    warn.append("파일 없음(빠짐): " + md["src"])
    return None


# 프롬프트 탭의 갈래: (id, 이름, 매뉴얼 부록 A의 절 번호)
GROUPS = [("ask", "질문하기", "A.1"), ("work", "일하기", "A.2"), ("verify", "검증하기", "A.3"), ("filter", "걸러 읽기", "A.4"),
          ("report", "리포트", "A.5"), ("video", "영상", "A.6"), ("agent", "에이전트", "A.7"), ("company", "기업·산업", "A.8"),
          ("seteuk", "생기부 세특", "A.9"), ("vscode", "VS Code", "A.14"), ("setup", "스킬 설치", "A.10")]


def text(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()


def prompts():
    """프롬프트를 두 원본에서 모은다. 번호만 남은 빈 항목은 뺀다."""
    with open(os.path.join(ROOT, "guide", "guide.json"), encoding="utf-8") as f:
        guide = json.load(f)
    core = [{"t": i.get("pl") or i["t"], "w": i["s"], "p": [i["p"]], "to": f"{s['id']}/{k}"}
            for s in guide["sections"] for k, i in enumerate(s["items"]) if i.get("p")]
    out = [{"id": "core", "name": "가장 먼저", "items": core}]
    with open(os.path.join(ROOT, "guide", "usage", "a.html"), encoding="utf-8") as f:
        src = f.read()
    secs = {re.match(r"<h2[^>]*>(A\.\d+)", x)[1]: x for x in re.split(r"(?=<h2[ >])", src) if re.match(r"<h2[^>]*>A\.\d+", x)}
    for gid, name, no in GROUPS:
        items = []
        for part in re.split(r"(?=<h3[ >])", secs[no])[1:]:
            title = text(re.match(r"<h3[^>]*>(.*?)</h3>", part, re.S)[1])
            m = re.match(r"(P[C\d]+-\w+)\s+(.*)", title)
            pres = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip("\n") for x in re.findall(r"<pre>(.*?)</pre>", part, re.S)]
            if not m or not pres or "번호만 남김" in title:
                continue
            why = re.search(r"<p>(.*?)</p>", part.split("<pre>")[0], re.S)
            items.append({"no": m[1], "t": m[2], "w": text(why[1]) if why else "", "p": pres})
        out.append({"id": gid, "name": name, "items": items})
    return out


def main():
    os.makedirs(os.path.join(ROOT, "data", "manuals"), exist_ok=True)
    cards = []
    for c in catalog.CARDS:
        c = dict(c)
        c.setdefault("status", "ready")
        c.setdefault("checked", catalog.CHECKED)
        if c["id"] in catalog.SHORT:
            c["name"], c["line"] = catalog.SHORT[c["id"]]
        else:
            warn.append(f"{c['id']}: 첫 화면용 짧은 이름 없음(catalog.SHORT)")
            c["name"], c["line"] = c["title"], c["result"]
        for u in c.get("uses", []):
            if u not in tool_ids:
                warn.append(f"{c['id']}: 도서관에 없는 도구 {u}")
        if c["status"] == "ready":
            m = MANUALS.get(c["id"])
            if not m:
                warn.append(f"{c['id']}: 매뉴얼 없음 → 준비 중으로 표시")
                c["status"] = "soon"
            else:
                m = json.loads(json.dumps(m))
                m["id"] = c["id"]
                if m.get("result", {}).get("media"):
                    m["result"]["media"] = media_ok(m["result"]["media"])
                nvid = 0
                for s in m["steps"]:
                    if s.get("media"):
                        s["media"] = media_ok(s["media"])
                        if s["media"] is None:
                            del s["media"]
                        elif s["media"]["type"] == "video":
                            nvid += 1
                for p in m.get("prep", []):
                    if p.get("tool") and p["tool"] not in tool_ids:
                        warn.append(f"{c['id']}: 준비물 도구 없음 {p['tool']}")
                c["videos"] = nvid
                c["steps"] = [s["title"] for s in m["steps"]]   # 카드 수가 적은 탭은 넓은 화면에서 따라 할 차례를 카드에 보여 준다
                with open(os.path.join(ROOT, "data", "manuals", c["id"] + ".json"), "w", encoding="utf-8") as f:
                    json.dump(m, f, ensure_ascii=False, indent=1)
        cards.append(c)

    data = {
        "updated": catalog.CHECKED,
        "starsAt": catalog.CHECKED,
        "hero": {"title": "대단해 보이는 것도, 카드 한 장씩이면 됩니다.",
                 "sub": "AI로 수업 자료·웹앱·논문 지도·학교 업무·영상을 만드는 과정을 30분짜리 카드로 쪼갰어요. 아래 탭에서 코스를 고르고, 카드의 번호대로 따라 하세요. 요청문은 복사 버튼 하나로."},
        "courses": [dict(c, tip=dict(zip(("h", "t", "to"), catalog.TIPS[c["id"]]))) for c in catalog.COURSES],
        "front": catalog.FRONT,
        "cards": cards,
        "areas": catalog.AREAS,
        "footer": "AI 잘 쓰는 법 · 영상·업무 코스 출처: ray수학 · 도구·스킬의 저작권은 각 저장소에 있어요 · [저장소](https://github.com/hangseokemail-spec/ai-manual)",
        "about": {
            "title": "이 앱 쓰는 법",
            "sub": "「AI 사용설명서」와 「AI 잘 쓰는 법」을 2026년 12월 24일에 하나로 합쳤어요. 번호대로 따라 하는 카드와 원칙, 프롬프트, 매뉴얼이 모두 들어 있어요.",
            "sections": [
                {"h": "카드 하나 = 30분 안팎의 결과물 하나", "p": ["카드를 열면 맨 위에 '이걸 하면' 얻는 결과가 먼저 나와요. 준비물을 체크하고, 단계마다 '이 단계 했어요'를 누르며 내려가세요.", "휴대폰에 띄워 놓고 PC로 작업할 때는 [[한 단계씩 보기]]가 편해요."]},
                {"h": "요청문 복사와 빈칸", "p": ["노란 칸이 있는 요청문은 위쪽 입력칸에 내 내용(주제·학년 등)을 쓰면 요청문에 바로 들어가요. [[복사]]를 눌러 AI 앱에 붙여넣으세요. 입력값은 이 기기에 기억돼요."]},
                {"h": "영상은 실제 화면 녹화", "p": ["어려운 화면 조작은 20초 이내 녹화로 넣었어요. 한 장면을 3초 안팎 보여 주며 위쪽 자막으로 설명하고, 주황 동그라미가 누르는 곳, 주황 상자가 볼 곳이에요."]},
                {"h": "원칙과 매뉴얼", "p": ["[[원칙]] 탭은 X에서 퍼진 AI 활용 글 8편과 연수 자료 1편을 사실 확인하고 Anthropic, OpenAI 공식 자료와 대조해 정리한 것이에요. 기준일은 2026년 11월 19~21일이에요.", "더 깊이 읽으려면 [AI 사용 매뉴얼](#/usage)과 [오케스트레이션 매뉴얼](#/manual), [지침서 전문](#/guide)을 보세요. 제품 기능과 숫자는 바뀔 수 있으니 쓰기 전에 [공식 자료](#/sources)를 다시 확인해요."]},
                {"h": "프롬프트", "p": ["[[프롬프트]] 탭에는 두 앱의 요청문을 갈래별로 모았어요. 밑줄 친 빈칸(___)과 괄호 안만 내 것으로 바꿔 쓰고, 학생 이름과 성적은 넣지 않아요."]},
                {"h": "도구·스킬", "p": ["카드에서 쓴 스킬·앱과 함께 볼 만한 자료(Claude 활용 매뉴얼, 하네스, 디자인, 한글 스킬)를 모았어요. 어느 카드에서 썼는지, 어디서 받는지, 설치 요청문까지 있어요. 별 수는 확인 날짜 기준이에요."]},
                {"h": "출처", "li": ["영상·업무 코스: ray수학. 그림은 이 사이트에 맞게 새로 그렸어요.",
                                     "한글 문서: [코난쌤 hwpx-skill](https://github.com/jkf87/hwpx-skill)", "공식 스킬: [anthropics/skills](https://github.com/anthropics/skills)", "일하는 방식: [mattpocock/skills](https://github.com/mattpocock/skills)",
                                     "도구 정보는 각 저장소 README와 공식 문서를 " + catalog.CHECKED + "에 확인했어요. 화면·가격은 바뀔 수 있어요."]},
                {"h": "이 앱을 고치려면", "p": ["카드 내용은 저장소의 `tools/content/*.py`에 있고 `python3 tools/build.py`로 `data/`를 만들어요. 원칙과 매뉴얼 글은 `guide/`에 있어요. AI 앱에 '이 저장소에서 ○○ 카드를 추가해줘'라고 하면 됩니다. 자세한 방법은 [GitHub 코스](#/c/gh-ai)."]},
            ],
        },
    }
    with open(os.path.join(ROOT, "data", "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "data", "tools.json"), "w", encoding="utf-8") as f:
        json.dump(catalog.TOOLS, f, ensure_ascii=False, indent=1)
    groups = prompts()
    with open(os.path.join(ROOT, "data", "prompts.json"), "w", encoding="utf-8") as f:
        json.dump(groups, f, ensure_ascii=False, indent=1)
    ready = sum(1 for c in cards if c["status"] == "ready")
    vids = sum(c.get("videos", 0) for c in cards)
    print(f"카드 {len(cards)}장(매뉴얼 {ready}), 도구 {len(catalog.TOOLS)}개, 영상 {vids}편, 프롬프트 {sum(len(g['items']) for g in groups)}개")
    for w in sorted(set(warn)):
        print("  ! " + w)


if __name__ == "__main__":
    main()

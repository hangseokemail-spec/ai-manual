"""사이트 검사 — GitHub Actions가 올릴 때마다 실행합니다(내 컴퓨터에서도 python3 tools/check.py).
1) data/ 의 모든 JSON 문법  2) 매뉴얼이 가리키는 그림·영상 파일이 실제로 있는지
3) 카드가 쓰는 도구가 도서관에 있는지  4) 영상이 20초를 넘지 않는지
5) 비밀 키처럼 생긴 문자열이 올라가지 않았는지"""
import json, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []


def load(p):
    try:
        with open(os.path.join(ROOT, p), encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:  # noqa: BLE001
        bad.append(f"{p}: JSON 오류 {e}")
        return None


def mp4_seconds(path):
    with open(path, "rb") as f:
        data = f.read()
    i = data.find(b"mvhd")
    if i < 0:
        return None
    ver = data[i + 4]
    if ver == 1:
        ts, dur = struct.unpack(">IQ", data[i + 24:i + 36])
    else:
        ts, dur = struct.unpack(">II", data[i + 16:i + 24])
    return dur / ts if ts else None


cat = load("data/catalog.json")
tools = load("data/tools.json")
n_json = 2
if cat and tools:
    tids = {t["id"] for t in tools}
    for c in cat["cards"]:
        for u in c.get("uses", []):
            if u not in tids:
                bad.append(f"카드 {c['id']}: 도서관에 없는 도구 '{u}'")
        if c.get("status") != "ready":
            continue
        m = load(f"data/manuals/{c['id']}.json")
        n_json += 1
        if not m:
            continue
        medias = [m.get("result", {}).get("media")] + [s.get("media") for s in m.get("steps", [])]
        for md in medias:
            if md and not os.path.exists(os.path.join(ROOT, md["src"])):
                bad.append(f"매뉴얼 {c['id']}: 파일 없음 {md['src']}")

vdir = os.path.join(ROOT, "media", "video")
n_vid = 0
if os.path.isdir(vdir):
    for fn in sorted(os.listdir(vdir)):
        if fn.endswith(".mp4"):
            n_vid += 1
            s = mp4_seconds(os.path.join(vdir, fn))
            if s and s > 20.5:
                bad.append(f"영상 {fn}: {s:.1f}초 (20초 넘음)")
            if not os.path.exists(os.path.join(vdir, fn[:-4] + ".jpg")):
                bad.append(f"영상 {fn}: 썸네일 jpg 없음")

KEY = re.compile(r"((?<![A-Za-z0-9])sk-[A-Za-z0-9_\-]{20,}|AIza[0-9A-Za-z_\-]{30,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "media")]
    for fn in files:
        if fn.endswith((".js", ".json", ".py", ".html", ".md", ".gs", ".yml")):
            p = os.path.join(base, fn)
            if KEY.search(open(p, encoding="utf-8", errors="ignore").read()):
                bad.append(f"비밀 키처럼 보이는 문자열: {os.path.relpath(p, ROOT)}")

if bad:
    print("문제:")
    for b in bad:
        print("  - " + b)
    sys.exit(1)
print(f"검사 통과: JSON {n_json}개, 영상 {n_vid}편, 키 노출 없음")

"""화면 캡처 여러 장을 20초 이내의 '따라하기 영상'으로 만듭니다.

사용법:  python3 tools/mkvideo.py tools/clips/skillpath.json

clip JSON 형식
{
  "name": "skillpath",              # 결과: media/video/skillpath.mp4, .jpg
  "crop": [0, 0, 800, 600],         # 캡처에서 잘라 쓸 영역 (x, y, w, h)
  "frames": [
    {"img": "../rec-raw/skillpath/1.jpg",
     "say": "화면 아래에 나오는 설명",
     "click": [63, 475],           # 이 화면에서 누를 곳 (없으면 생략)
     "type": "입력할 글자",          # 입력 장면이면 (선택)
     "boxes": [[x, y, w, h]],      # 강조 상자 (선택)
     "hold": 1.6}                  # 머무는 시간(초). 기본 2.8, 3.0을 넘으면 3.0으로 자릅니다.
  ]
}

규칙: 한 장면은 2.4~3초 머물고(자막을 읽을 시간), 3초를 넘겨 멈춰 있지 않습니다. 클릭 동작 0.8초, 장면 전환 0.3초.
전체 길이가 20초를 넘으면 hold를 비율대로 줄입니다.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FPS = 25
W, H = 800, 600
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ACCENT = (232, 93, 47)        # 클릭 표시 색
MAX_HOLD = 3.0
CLICK_T = 0.8                 # 커서가 움직이고 누르는 시간
FADE_T = 0.3
MAX_TOTAL = 20.0
MIN_HOLD = 2.4               # 자막을 읽을 수 있는 최소 시간

f_cap = ImageFont.truetype(FONT, 22)
f_step = ImageFont.truetype(FONT_B, 16)


def load(img, crop):
    im = Image.open(img).convert("RGB")
    x, y, w, h = crop
    # 캡처가 짧으면 흰색으로 채움
    canvas = Image.new("RGB", (w, h), "white")
    canvas.paste(im.crop((x, y, min(x + w, im.width), min(y + h, im.height))), (0, 0))
    if (w, h) != (W, H):
        canvas = canvas.resize((W, H), Image.LANCZOS)
    return canvas


def cursor(draw, x, y, s=1.0):
    pts = [(0, 0), (0, 22), (6, 17), (10, 26), (14, 24), (10, 15), (17, 15)]
    pts = [(x + px * s, y + py * s) for px, py in pts]
    draw.polygon(pts, fill="white", outline="black")


def caption(im, text, step, total):
    """자막은 위쪽에 둡니다(브라우저 영상 조작 막대가 아래를 가리기 때문). 앞에 '단계 번호/전체'를 붙입니다."""
    d = ImageDraw.Draw(im, "RGBA")
    lab = f"{step}/{total}"
    lw = d.textlength(lab, font=f_step) + 20
    tw = d.textlength(text, font=f_cap) if text else 0
    bw = min(W - 24, lw + tw + (28 if text else 8))
    x0 = (W - bw) / 2
    d.rounded_rectangle([x0, 12, x0 + bw, 58], radius=14, fill=(20, 24, 31, 232))
    d.rounded_rectangle([x0 + 8, 20, x0 + 8 + lw, 50], radius=9, fill=(232, 93, 47, 255))
    d.text((x0 + 8 + lw / 2, 35), lab, font=f_step, fill="white", anchor="mm")
    if text:
        d.text((x0 + 8 + lw + 12, 35), text, font=f_cap, fill="white", anchor="lm")
    return im


def scale_pt(pt, crop):
    x, y, w, h = crop
    return ((pt[0] - x) * W / w, (pt[1] - y) * H / h)


def render(spec, root):
    crop = spec.get("crop", [0, 0, 800, 600])
    frames = spec["frames"]
    n = len(frames)
    holds = [min(MAX_HOLD, f.get("hold", 2.8)) for f in frames]
    extra = sum(CLICK_T for f in frames if f.get("click")) + FADE_T * (n - 1)
    total = sum(holds) + extra
    if total > MAX_TOTAL:
        k = (MAX_TOTAL - extra) / sum(holds)
        holds = [max(MIN_HOLD, h * k) for h in holds]
        if sum(holds) + extra > MAX_TOTAL + 0.05:
            print(f"  ! {spec['name']}: 장면이 많아 20초를 넘어요. 장면 수를 줄이세요.")
    out = []  # list of PIL frames
    prev_last = None
    prev_pt = (W * 0.55, H * 0.55)
    for i, f in enumerate(frames):
        crop = f.get("crop", spec.get("crop", [0, 0, 800, 600]))
        base = load(os.path.join(root, f["img"]), crop)
        base = caption(base, f.get("say", ""), i + 1, n)
        # 앞 화면과 겹쳐 사라지기
        if prev_last is not None:
            for t in range(int(FADE_T * FPS)):
                a = (t + 1) / (FADE_T * FPS)
                out.append(Image.blend(prev_last, base, a))
        if f.get("boxes"):
            d = ImageDraw.Draw(base, "RGBA")
            for bx in f["boxes"]:
                (x0, y0) = scale_pt(bx[:2], crop)
                (x1, y1) = scale_pt([bx[0] + bx[2], bx[1] + bx[3]], crop)
                d.rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], radius=8, outline=ACCENT + (255,), width=4)
        for _ in range(int(holds[i] * FPS)):
            fr = base.copy()
            if f.get("click"):
                cursor(ImageDraw.Draw(fr), *prev_pt)
            out.append(fr)
        last = base
        if f.get("click"):
            tx, ty = scale_pt(f["click"], crop)
            steps = int(CLICK_T * FPS)
            for t in range(steps):
                fr = base.copy()
                d = ImageDraw.Draw(fr, "RGBA")
                p = min(1, t / (steps * 0.55))
                e = 1 - (1 - p) ** 3
                cx = prev_pt[0] + (tx - prev_pt[0]) * e
                cy = prev_pt[1] + (ty - prev_pt[1]) * e
                if p >= 1:
                    q = (t - steps * 0.55) / (steps * 0.45)
                    r = 8 + 26 * q
                    d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=ACCENT + (int(255 * (1 - q)),), width=4)
                    d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=ACCENT + (200,))
                cursor(d, cx, cy)
                out.append(fr)
                last = fr
            prev_pt = (tx, ty)
        prev_last = last
    return out


def main(path):
    spec = json.load(open(path, encoding="utf-8"))
    root = os.path.dirname(os.path.abspath(path))
    frames = render(spec, root)
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.join(here, "..", "media", "video")
    os.makedirs(outdir, exist_ok=True)
    mp4 = os.path.join(outdir, spec["name"] + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    for fr in frames:
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    frames[min(len(frames) - 1, int(FPS * 0.5))].save(os.path.join(outdir, spec["name"] + ".jpg"), quality=80)
    print(f"{spec['name']}: {len(frames) / FPS:.1f}s -> {mp4}")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        main(a)

"""Reel doua (sans voix) : fond nuit bleu, heros mains levees, texte ligne par ligne."""
import math, os, subprocess, sys
os.environ.setdefault("THEME", "p1")
os.environ.setdefault("LANGUE", "ar")
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
import adulte as D
from adulte import fig, pose, P, ACC, W, H

FPS, DUR = 30, 15.5
AMIRI = "/home/claude/proto/niche/fonts/Amiri-Bold.ttf"
GY = 1500
HEAD = "أكثر دعاء كان يدعو به النبي ﷺ"
LINES = ["رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً", "وَفِي الْآخِرَةِ حَسَنَةً", "وَقِنَا عَذَابَ النَّارِ"]
REF = "سورة البقرة · الآية 201"
AMEN = "اللهم آمين"
WHITE = (255, 255, 255); LAB = (200, 210, 230)
ACC8 = tuple(int(v * 255) for v in ACC[:3])


def layer(s, size, col, glow=0.55):
    f = ImageFont.truetype(AMIRI, size)
    l, t, r, b = f.getbbox(s, direction="rtl", language="ar")
    pad = 60
    w, h = r - l + 2 * pad, int(size * 2.4)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, h // 2), s, font=f, fill=255, anchor="lm", direction="rtl", language="ar")
    a = np.asarray(m)
    q = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    g = cv2.resize(cv2.GaussianBlur(q, (0, 0), 6), (w, h))
    bgr = np.zeros((h, w, 3), np.float32)
    af = a.astype(np.float32)[:, :, None] / 255
    gf = g.astype(np.float32)[:, :, None] / 255 * glow
    acc = np.array(ACC8[::-1], np.float32)
    c = np.array(col[::-1], np.float32)
    add = gf * acc * (1 - af)          # halo bleu (additif)
    return dict(a=af, col=c, add=add, w=w, h=h)


def put(fr, L, cx, cy, k):
    if k <= 0:
        return
    x0, y0 = int(cx - L["w"] / 2), int(cy - L["h"] / 2)
    x1, y1 = x0 + L["w"], y0 + L["h"]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    sub = fr[y0:y1, x0:x1].astype(np.float32)
    a = L["a"][sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0] * k
    add = L["add"][sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0] * k
    sub = sub * (1 - a) + L["col"] * a + add
    fr[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)


def fade(t, t0, d=0.7):
    return float(np.clip((t - t0) / d, 0, 1)) ** 0.8


BG = D.bg_outdoor(GY, moon=(170, 250))
BGA = np.dstack([BG, np.full((H, W), 255, np.uint8)])
LH = layer(HEAD, 58, LAB, 0.3)
LL = [layer(s, 96, WHITE) for s in LINES]
LR = layer(REF, 44, ACC8, 0.2)
LA = layer(AMEN, 84, ACC8, 0.5)
T_L = [4.8, 8.05, 10.2]; T_REF = 11.2; T_AMEN = 12.3
YS = [515, 650, 785]
RS = np.random.RandomState(3)
PART = [(RS.uniform(-90, 90), RS.uniform(0, 1), RS.uniform(0.12, 0.22), RS.uniform(2, 4.5)) for _ in range(26)]


def frame(t):
    buf = bytearray(BGA.tobytes())
    s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    br = math.sin(t * 1.6)
    p = pose(neck=(0.02, -5.9 - 0.03 * br), hd=(-0.08, -0.06), h1=(0.8, -5.3 - 0.05 * br), h2=(1.1, -5.2 - 0.05 * br), eb=-1)
    hx, hy = W / 2 + 70, GY - 5.25 * 88 * 0.8
    pul = 0.5 + 0.5 * math.sin(t * 2.2)
    g = cairo.RadialGradient(hx, hy - 30, 6, hx, hy - 30, 230 + 30 * pul)
    g.add_color_stop_rgba(0, 0.75, 0.86, 1, 0.38 + 0.12 * pul)
    g.add_color_stop_rgba(0.35, *ACC[:3], 0.16)
    g.add_color_stop_rgba(1, *ACC[:3], 0)
    c.set_source(g); c.paint()
    for dx, ph, sp, r in PART:
        u = (t * sp + ph) % 1.0
        y = hy - 40 - u * 520
        x = hx + dx * (0.3 + u) + 18 * math.sin(t * 1.3 + ph * 9)
        al = math.sin(u * math.pi) * 0.75
        D.circle(c, x, y, r, (0.8, 0.9, 1, al))
    fig(c, W / 2, GY, p, hero=True, s=0.8)
    s.flush()
    fr = np.ndarray((H, W, 4), np.uint8, buffer=buf)[:, :, :3].copy()
    kh = fade(t, 0.15, 0.5)
    ka = fade(t, T_AMEN)
    put(fr, LH, W / 2, 372, kh * (1 - ka))
    put(fr, LA, W / 2, 372, ka)
    for L, t0, y in zip(LL, T_L, YS):
        k = fade(t, t0)
        put(fr, L, W / 2, y + (1 - k) * 18, k)
    put(fr, LR, W / 2, 892, fade(t, T_REF))
    return fr


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in sys.argv[2:]:
            cv2.imwrite(f"doua_{t}.jpg", frame(float(t)))
        sys.exit()
    out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                            "-pix_fmt", "yuv420p", "douav_video.tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        out.stdin.write(frame(i / FPS).tobytes())
    out.stdin.close(); out.wait()
    os.replace("douav_video.tmp.mp4", "douav_video.mp4")

"""Reel arabe « أسعد رجل » (Relations) : voix enregistree par Zak, calee mot par mot.
Un homme marche sous la pluie avec ses fardeaux, une femme le rejoint : parapluie, rempart, appui.
Hadith : Sahih Muslim 1467. Usage : python3 rajul.py [stills t1 t2 ...] ; python3 rajul.py son <voix.m4a>"""
import math, os, subprocess, sys
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
import adulte as D
from adulte import fig, pose, P, ACC, W, H, rgb, text, rr, circle, ease, lerp, line, mix, walk, SAD, STAND
from doua import layer, put

FPS, DUR = 30, 22.4
GY = 1420
LALEZAR = "/home/claude/proto/ar/fonts/Lalezar-Regular.ttf"
WHITE = (255, 255, 255); BLUE = (255, 139, 61); GOLD = (78, 193, 242)        # BGR
T_CTA = 18.3
VOIX_DEBUT, VOIX_FIN = 7.75, 19.75        # morceau garde dans l'enregistrement de Zak


def k(t, a, b):
    return ease(float(np.clip((t - a) / (b - a), 0, 1)))


# ---------------------------------------------------------------- texte Lalezar (calques mis en cache)
_L = {}


def lz(s, size, col):
    key = (s, size, col)
    if key not in _L:
        f = ImageFont.truetype(LALEZAR, size)
        d0 = ImageDraw.Draw(Image.new("L", (10, 10)))
        l, t, r, b = d0.textbbox((0, 0), s, font=f, direction="rtl", language="ar", stroke_width=7)
        w, h = r - l + 20, int(size * 2.1)
        m = Image.new("L", (w, h), 0); st = Image.new("L", (w, h), 0)
        ImageDraw.Draw(st).text((10 - l, h // 2), s, font=f, fill=255, anchor="lm", direction="rtl", language="ar",
                                stroke_width=7, stroke_fill=255)
        ImageDraw.Draw(m).text((10 - l, h // 2), s, font=f, fill=255, anchor="lm", direction="rtl", language="ar")
        a = np.asarray(m).astype(np.float32)[:, :, None] / 255
        sa = np.asarray(st).astype(np.float32)[:, :, None] / 255
        _L[key] = dict(w=w, h=h, a=a, sa=sa, col=np.array(col, np.float32))
    return _L[key]


def blit(fr, L, cx, cy, kk):
    if kk <= 0:
        return
    x0, y0 = int(cx - L["w"] / 2), int(cy - L["h"] / 2 + (1 - kk) * 16)
    x1, y1 = x0 + L["w"], y0 + L["h"]
    if x0 < 0 or x1 > W:
        return
    sub = fr[y0:y1, x0:x1].astype(np.float32)
    sub = sub * (1 - L["sa"] * 0.85 * kk) + np.array((22, 10, 4), np.float32) * L["sa"] * 0.85 * kk
    sub = sub * (1 - L["a"] * kk) + L["col"] * L["a"] * kk
    fr[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)


def words(fr, ws, size, col, cy, t, out=99.0):
    """Mots reveles un par un (arabe : le premier a droite)."""
    Ls = [lz(w, size, col) for w, _ in ws]
    gap = size * 0.28
    tot = sum(L["w"] for L in Ls) + gap * (len(Ls) - 1)
    x = W / 2 + tot / 2
    for (w, t0), L in zip(ws, Ls):
        cx = x - L["w"] / 2
        kk = k(t, t0, t0 + 0.22) * (1 - k(t, out, out + 0.25))
        blit(fr, L, cx, cy, kk)
        x -= L["w"] + gap


# ---------------------------------------------------------------- decor fixe
def _decor():
    bg = D.bg_outdoor(GY, moon=(900, 780))
    a = np.dstack([bg, np.full((H, W), 255, np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    line(c, [(150, GY), (150, GY - 720)], 10, P["propline"])           # lampadaire
    line(c, [(150, GY - 720), (215, GY - 720)], 8, P["propline"])
    g = cairo.RadialGradient(215, GY - 700, 4, 215, GY - 700, 220)
    g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.55); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    c.set_source(g); c.arc(215, GY - 700, 220, 0, 2 * math.pi); c.fill()
    circle(c, 215, GY - 704, 16, rgb("#FFE2A8"))
    s.flush()
    return a[:, :, :3].copy()


BG = _decor()
DAWN = np.zeros_like(BG)                                                  # ciel d'aube, fondu a la fin
for y in range(GY):
    u = y / GY
    DAWN[y] = (lerp(120, 95, u), lerp(70, 140, u), lerp(60, 235, u))
SUN = np.zeros((H, W), np.float32)
yy, xx = np.mgrid[0:H, 0:W]
SUN = np.clip(1 - np.hypot(xx - 960, (yy - GY) * 1.2) / 520, 0, 1) ** 2 * (yy < GY)
VEIL = (np.clip(1 - np.abs(np.arange(H) - 500) / 420, 0, 1) ** 0.7)[:, None, None].astype(np.float32)
RS = np.random.RandomState(4)
RAIN = [(RS.uniform(-100, W + 100), RS.uniform(0, 1), RS.uniform(1500, 2100), RS.uniform(26, 46)) for _ in range(170)]
SACS = [("الهمّ", "h1"), ("الديون", "back"), ("التعب", "h2")]


def sac(c, x, y, sc=1.0, a=1.0, lab=None, la=1.0):
    if a <= 0 or sc <= 0.02:
        return
    w, h = 74 * sc, 92 * sc
    rr(c, x - w / 2, y - h / 2, w, h, 22 * sc, P["rim"][:3] + (a,))
    rr(c, x - w / 2 + 4, y - h / 2 + 4, w - 8, h - 8, 18 * sc, rgb("#2B3654", a))
    line(c, [(x - 14 * sc, y - h / 2 + 2), (x + 14 * sc, y - h / 2 + 2)], 6 * sc, rgb("#8E9BB8", a))
    if lab and la > 0:
        text(c, lab, x, y - h / 2 - 34, 30, rgb("#C8D2E6", a * la))


# ---------------------------------------------------------------- positions
def man_x(t):
    return lerp(140, 460, k(t, 0, 2.4)) + lerp(0, 130, k(t, 10.47, 12.2))


def wom_x(t):
    return lerp(1180, 650, k(t, 2.9, 4.9)) + lerp(0, 130, k(t, 10.47, 12.2))


def frame(t):
    if t >= T_CTA:
        a = scene(T_CTA - 0.01)
        b = cta_frame(t)
        m = k(t, T_CTA, T_CTA + 0.35)
        return cv2.addWeighted(a, 1 - m, b, m, 0) if m < 1 else b
    return scene(t)


def cta_frame(t):
    a = np.dstack([BG, np.full((H, W), 255, np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    D.cta(c, t - T_CTA, t, GY)
    s.flush()
    return a[:, :, :3].copy()


def scene(t):
    fr = BG.copy()
    dawn = k(t, 10.4, 13.0)
    if dawn > 0:
        fr[:GY] = cv2.addWeighted(fr[:GY], 1 - 0.55 * dawn, DAWN[:GY], 0.55 * dawn, 0)
        glow = (SUN * dawn * 0.9)[:, :, None]
        fr[:] = np.clip(fr.astype(np.float32) + glow * np.array((120, 200, 255), np.float32), 0, 255).astype(np.uint8)
    a = np.dstack([fr, np.full((H, W), 255, np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)

    mx, wx = man_x(t), wom_x(t)
    walking_m = t < 2.4 or 10.47 <= t < 12.2
    walking_w = 2.9 <= t < 4.9 or 10.47 <= t < 12.2

    # --- l'homme
    if walking_m:
        pm = walk(t * 7.0, load=1.0 if t < 2.4 else 0.0)
    elif t < 8.03:
        pm = mix(STAND, SAD, k(t, 2.4, 2.9))
    else:
        pm = mix(SAD, STAND, k(t, 8.03, 8.5))
    om = fig(c, mx, GY, pm, hero=True)

    # --- les fardeaux : portes, puis lâches, puis allegés et effaces
    drop = k(t, 2.45, 2.85)
    gone = [k(t, 8.89, 9.3), k(t, 9.63, 10.0), k(t, 9.63, 10.2)]
    shrink = [1 - 0.45 * k(t, 8.89, 9.2), 1 - 0.45 * k(t, 9.63, 9.9), 1 - 0.45 * k(t, 9.63, 9.95)]
    ground = [mx - 270, mx - 165, mx + 95]
    for i, (lab, where) in enumerate(SACS):
        if where == "back":
            hx, hy = om["sh"][0] - 46, om["sh"][1] + 50
        else:
            hp = om["hand1" if where == "h1" else "hand2"]
            hx, hy = hp[0] + (-10 if where == "h1" else 10), hp[1] + 52
        gx = ground[i] if t >= 2.45 else hx
        x = lerp(hx, gx, drop)
        y = lerp(hy, GY - 46, drop * drop)
        alpha = 1 - gone[i]
        sac(c, x, y, shrink[i], alpha, lab, 1 - k(t, 10.0, 10.3))
        if 0 < gone[i] < 1:                               # petites etincelles qui montent
            for j in range(6):
                ang = j * 1.05 + i
                circle(c, x + 40 * math.cos(ang) * gone[i], y - 120 * gone[i] - 10 * j,
                       5 * (1 - gone[i]), ACC[:3] + (1 - gone[i],))

    # --- la femme
    if t >= 2.9:
        if walking_w:
            pw = walk(t * 7.0 + 1.3)
            ow = fig(c, wx, GY, pw, s=0.94, flip=(t < 10.47), dress=True, head=rgb("#F2C14E"))
        else:
            up = k(t, 6.0, 6.35) * (1 - k(t, 10.2, 10.47))
            pw = pose(h2=(lerp(0.3, 0.55, up), lerp(-3.75, -6.6, up)), h1=(-0.3, -3.75), eb=1 if up > 0.5 else -1)
            ow = fig(c, wx, GY, pw, s=0.94, flip=True, dress=True, head=rgb("#F2C14E"))
            # parapluie (« جيشه »)
            if up > 0:
                hx, hy = ow["hand2"]
                cx, cy = (mx + wx) / 2, GY - 600
                line(c, [(hx, hy), (cx, cy)], 7, rgb("#C8D2E6", up))
                op = k(t, 6.19, 6.5) * (1 - k(t, 10.2, 10.47))
                if op > 0:
                    c.save(); c.translate(cx, cy); c.scale(max(op, 0.01), 1.0)
                    c.new_path(); c.arc(0, 0, 215, math.pi, 2 * math.pi); c.close_path()
                    c.set_source_rgba(*ACC[:3], 0.95); c.fill_preserve()
                    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5); c.stroke()
                    c.restore()

    # --- le rempart lumineux (« وحصنه »)
    dome = k(t, 7.13, 7.5) * (1 - k(t, 10.3, 10.8))
    if dome > 0:
        cx = (mx + wx) / 2
        pulse = 1 + 0.02 * math.sin(t * 6)
        for wdt, al in ((26, 0.10), (14, 0.22), (5, 0.9)):
            c.new_path(); c.arc(cx, GY, 390 * pulse, math.pi, 2 * math.pi)
            c.set_source_rgba(*ACC[:3], al * dome); c.set_line_width(wdt); c.stroke()

    # --- la pluie, arretee sous le parapluie, finie a l'aube
    rain = 1 - k(t, 9.8, 10.8)
    if rain > 0:
        umb = k(t, 6.19, 6.5) * (1 - k(t, 10.2, 10.47))
        ucx = (mx + wx) / 2
        c.set_line_width(2.4)
        for x0, ph, sp, ln in RAIN:
            y = (ph * (GY + 200) + t * sp) % (GY + 200) - 100
            x = x0 - 0.18 * y
            if umb > 0.5 and abs(x - ucx) < 215 * umb and y > GY - 620:
                continue
            c.move_to(x, y); c.line_to(x - 0.18 * ln, y + ln)
            c.set_source_rgba(0.75, 0.82, 0.95, 0.38 * rain); c.stroke()
    s.flush()
    fr = a[:, :, :3].copy()

    # --- textes
    if 12.3 <= t < T_CTA:                                       # voile sombre pour le hadith et la question
        v = k(t, 12.3, 12.7)
        fr[:] = (fr.astype(np.float32) * (1 - 0.5 * v * VEIL)).astype(np.uint8)
    hook = 1 - k(t, 2.1, 2.33)
    blit(fr, lz("مَن هو أسعدُ رجلٍ", 96, WHITE), W / 2, 330, k(t, 0.0, 0.25) * hook)
    blit(fr, lz("في هذه الدنيا؟", 104, BLUE), W / 2, 460, k(t, 0.15, 0.4) * hook)
    if 2.3 <= t < 5.3:
        out = 1 - k(t, 4.85, 5.05)
        blit(fr, lz("هو رجلٌ رزقه الله", 92, WHITE), W / 2, 330, k(t, 2.33, 2.55) * out)
        blit(fr, lz("زوجةً صالحة", 112, GOLD), W / 2, 460, k(t, 3.85, 4.1) * out)
    if 5.0 <= t < 10.8:
        out = 10.25
        words(fr, [("امرأةٌ", 5.01), ("تكون", 5.6)], 92, WHITE, 310, t, out)
        words(fr, [("جيشَه،", 6.19), ("وحصنَه،", 7.13)], 100, BLUE, 425, t, out)
        words(fr, [("وسندَه،", 8.03), ("وعضدَه،", 8.89), ("ونصيرَه", 9.63)], 92, BLUE, 535, t, out)
    if 10.4 <= t < 12.6:
        out = 1 - k(t, 12.1, 12.35)
        blit(fr, lz("في هذه الدنيا", 96, WHITE), W / 2, 340, k(t, 10.47, 10.7) * out)
        blit(fr, lz("بعد الله", 120, GOLD), W / 2, 475, k(t, 11.47, 11.7) * out)
    if 12.4 <= t < 16.4:
        o = 1 - k(t, 16.05, 16.35)
        put(fr, HAD0, W / 2, 270, k(t, 12.45, 12.9) * o)
        put(fr, HAD1, W / 2, 390, k(t, 12.8, 13.3) * o)
        put(fr, HAD2, W / 2, 515, k(t, 13.5, 14.0) * o)
        put(fr, HAD3, W / 2, 645, k(t, 14.0, 14.5) * o)
        put(fr, HADR, W / 2, 755, k(t, 14.6, 15.0) * o)
    if 16.3 <= t < T_CTA:
        blit(fr, lz("مَن هو جيشُك وحصنُك", 92, WHITE), W / 2, 360, k(t, 16.35, 16.6))
        blit(fr, lz("بعد الله؟", 124, BLUE), W / 2, 500, k(t, 16.6, 16.85))
    return fr


HAD0 = layer("قال رسول الله ﷺ", 48, (200, 210, 230), 0.2)
HAD1 = layer("«الدُّنْيَا مَتَاعٌ،", 88, WHITE)
HAD2 = layer("وَخَيْرُ مَتَاعِ الدُّنْيَا", 88, WHITE)
HAD3 = layer("الْمَرْأَةُ الصَّالِحَةُ»", 100, (242, 193, 78), 0.35)
HADR = layer("صحيح مسلم · 1467", 42, (220, 228, 245), 0.2)


def son(voix, out="rajul_son.m4a"):
    """Voix de Zak (nettoyee) + musique douce. La fin « تابعنا » est ecrite seulement, jamais prononcee."""
    fc = (f"[0:a]atrim={VOIX_DEBUT}:{VOIX_FIN},asetpts=PTS-STARTPTS,highpass=f=80,afftdn=nf=-28,"
          f"acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=7,"
          f"adelay=150|150[v];"
          f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{DUR},asetpts=PTS-STARTPTS,"
          f"volume='if(between(t,12.3,16.3),0.30,0.12)':eval=frame,afade=t=in:d=0.6,afade=t=out:st={DUR-1.2}:d=1.2[m];"
          f"[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR}[o]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voix, "-i", "musique7.wav",
                    "-filter_complex", fc, "-map", "[o]", "-ac", "2", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", out],
                   check=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in sys.argv[2:]:
            cv2.imwrite(f"rajul_{t}.jpg", frame(float(t)))
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == "son":
        son(sys.argv[2]); sys.exit()
    out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                            "-pix_fmt", "yuv420p", "rajul_video.tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        out.stdin.write(frame(i / FPS).tobytes())
    out.stdin.close(); out.wait()
    os.replace("rajul_video.tmp.mp4", "rajul_video.mp4")

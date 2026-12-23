"""Kik vs Grip : briques de decor pour les pays (dessin vectoriel simple, coordonnees 1080x1920)."""
import math

E = {}          # outils du moteur (rempli par pays.register)
HZ = 860
B = HZ + 4      # pied des decors
W = 1080


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for (x, y) in pts]


def mix(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def dark(c, t=0.18):
    return mix(c, (0, 0, 0), t)


def light(c, t=0.25):
    return mix(c, (255, 255, 255), t)


# ------------------------------------------------------------------ ciel et sol
def sun(s, x, y, r, col=(255, 222, 120), glow=None):
    if glow:
        s.circ((x, y), r * 1.35, fill=glow)
    s.circ((x, y), r, fill=col)


def moon(s, x, y, r, col=(250, 248, 230), sky=None):
    s.circ((x, y), r, fill=col)
    if sky:
        s.circ((x + r * 0.45, y - r * 0.2), r * 0.85, fill=sky)


def stars(s, rng, n=80, y1=820, col=(255, 255, 255)):
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(440, y1)
        s.circ((x, y), rng.choice((1.4, 2.0, 2.6)), fill=col)


def clouds(s, pts, col=(255, 255, 255)):
    for (x, y, sc) in pts:
        E["cloud"](s, x, y, sc, col)


def hills(s, col, y, amp=30, ph=0.0, f1=170.0, f2=97.0, x0=-30, x1=1110, base=B):
    pts = [(x0, base)]
    for i in range(61):
        x = x0 + (x1 - x0) * i / 60
        pts.append((x, y - amp * (0.6 * math.sin(x / f1 + ph) + 0.4 * math.sin(x / f2 + ph * 2.3))))
    pts.append((x1, base))
    s.poly(pts, fill=col)


def mtn(s, x, top, hw, col, shade=None, snow=None, base=B, skew=0.0):
    px = x + skew * hw
    s.poly([(x - hw, base), (px, top), (x + hw, base)], fill=col)
    if shade:
        s.poly([(px, top), (x + hw, base), (px + (x + hw - px) * 0.28, base)], fill=shade)
    if snow:
        h = base - top
        f = 0.3
        lx, rx = px - (px - (x - hw)) * f, px + (x + hw - px) * f
        yb = top + h * f
        s.poly([(lx, yb), (px, top), (rx, yb), (rx - (rx - px) * 0.35, yb - h * 0.05),
                (px + (rx - px) * 0.1, yb + h * 0.04), (px - (px - lx) * 0.4, yb - h * 0.06)], fill=snow)


def ridge(s, rng, col, y, amp=60, n=7, x0=-40, x1=1120, base=B, jag=0.5):
    pts = [(x0, base)]
    step = (x1 - x0) / n
    for i in range(n + 1):
        pts.append((x0 + i * step, y - rng.uniform(0, amp)))
        if i < n:
            pts.append((x0 + (i + 0.5) * step, y + amp * jag * rng.uniform(0.2, 0.8)))
    pts.append((x1, base))
    s.poly(pts, fill=col)


def sea(s, rng, y, col, glint=None, base=B, n=16):
    s.rect((-10, y, W + 10, base), fill=col)
    glint = glint or light(col, 0.45)
    for _ in range(n):
        x, yy = rng.uniform(0, W), rng.uniform(y + 6, base - 6)
        s.line([(x, yy), (x + rng.uniform(20, 46), yy)], fill=glint, width=4)


def dunes(s, cols, y=790):
    c1, c2 = cols
    s.ell((-320, y - 20, 720, y + 220), fill=c1)
    s.ell((280, y + 25, 1400, y + 260), fill=c2)


def field(s, y0, cols, base=B, dots=None, rng=None):
    n = len(cols)
    for i, c in enumerate(cols):
        a = y0 + (base - y0) * i / n
        b = y0 + (base - y0) * (i + 1) / n
        s.rect((-10, a, W + 10, b + 1), fill=c)
    if dots and rng:
        for _ in range(90):
            x, y = rng.uniform(0, W), rng.uniform(y0 + 4, base - 2)
            s.circ((x, y), rng.uniform(4, 7), fill=rng.choice(dots))


def aurora(img, k, cols=((90, 255, 170, 90), (120, 200, 255, 70))):
    from PIL import Image
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ls = E["SD"](lay, k)
    for j, c in enumerate(cols):
        y0 = 520 + j * 60
        pts_top, pts_bot = [], []
        for i in range(41):
            x = -20 + i * 28
            yy = y0 + 45 * math.sin(i * 0.33 + j * 1.7)
            pts_top.append((x, yy - 70))
            pts_bot.append((x, yy + 20))
        ls.poly(pts_top + pts_bot[::-1], fill=c)
    from PIL import ImageFilter
    lay = lay.filter(ImageFilter.GaussianBlur(10 * k))
    img.alpha_composite(lay)


def haze(img, k, y0, y1, col=(255, 255, 255, 70)):
    from PIL import Image
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    E["SD"](lay, k).rect((-10, y0, W + 10, y1), fill=col)
    img.alpha_composite(lay)


# ------------------------------------------------------------------ arbres et plantes
def palm(s, x, h=260, lean=0.2, base=B, **kw):
    E["palm"](s, x, base, h, lean, **kw)


def pine(s, x, h=150, col=(34, 96, 70), base=B):
    E["pine"](s, x, base, h, col)


def cypress(s, x, h=200, col=(40, 92, 52), base=B):
    w = h * 0.14
    s.poly([(x, base - h), (x + w * 0.8, base - h * 0.6), (x + w, base - h * 0.25), (x + w * 0.4, base),
            (x - w * 0.4, base), (x - w, base - h * 0.25), (x - w * 0.8, base - h * 0.6)], fill=col)


def round_tree(s, x, h=140, col=(60, 140, 70), trunk=(100, 70, 45), base=B):
    s.rect((x - h * 0.05, base - h * 0.45, x + h * 0.05, base), fill=trunk)
    s.circ((x, base - h * 0.62), h * 0.34, fill=col)
    s.circ((x - h * 0.2, base - h * 0.5), h * 0.22, fill=dark(col, 0.08))
    s.circ((x + h * 0.2, base - h * 0.52), h * 0.24, fill=col)


def acacia(s, x, h=170, col=(70, 110, 50), trunk=(70, 50, 35), base=B):
    s.line([(x, base), (x + 4, base - h * 0.55), (x - h * 0.25, base - h * 0.82)], fill=trunk, width=12)
    s.line([(x + 4, base - h * 0.55), (x + h * 0.3, base - h * 0.85)], fill=trunk, width=10)
    s.ell((x - h * 0.62, base - h * 1.02, x + h * 0.62, base - h * 0.78), fill=col)
    s.ell((x - h * 0.4, base - h * 1.1, x + h * 0.35, base - h * 0.9), fill=light(col, 0.08))


def baobab(s, x, h=220, col=(150, 110, 85), leaf=(90, 120, 60), base=B):
    w0, w1 = h * 0.24, h * 0.17
    s.poly([(x - w0, base), (x - w1, base - h * 0.7), (x + w1, base - h * 0.7), (x + w0, base)], fill=col)
    for (dx, dy) in ((-0.35, -0.95), (-0.12, -1.02), (0.12, -1.0), (0.36, -0.93)):
        s.line([(x + dx * h * 0.3, base - h * 0.7), (x + dx * h, base + dy * h)], fill=col, width=10)
        if leaf:
            s.circ((x + dx * h, base + dy * h), h * 0.07, fill=leaf)


def cactus(s, x, h=170, col=(70, 140, 80), base=B):
    w = h * 0.1
    s.rrect((x - w, base - h, x + w, base), w, fill=col)
    s.rrect((x - w * 3.2, base - h * 0.75, x - w * 1.6, base - h * 0.4), w * 0.8, fill=col)
    s.rect((x - w * 3.2, base - h * 0.48, x - w * 0.5, base - h * 0.38), fill=col)
    s.rrect((x + w * 1.6, base - h * 0.85, x + w * 3.2, base - h * 0.5), w * 0.8, fill=col)
    s.rect((x + w * 0.5, base - h * 0.58, x + w * 3.2, base - h * 0.48), fill=col)


def cedar(s, x, h=170, col=(40, 100, 60), trunk=(90, 60, 40), base=B):
    s.rect((x - 7, base - h * 0.5, x + 7, base), fill=trunk)
    for i, (wf, y) in enumerate(((0.9, 0.45), (0.75, 0.62), (0.55, 0.78), (0.32, 0.92))):
        s.ell((x - h * wf / 2, base - h * y - 14, x + h * wf / 2, base - h * y + 14), fill=col if i % 2 else
              dark(col, 0.1))


def bush_row(s, rng, y, col, x0=-20, x1=1100, r=(18, 34)):
    x = x0
    while x < x1:
        rr = rng.uniform(*r)
        s.circ((x, y), rr, fill=col)
        x += rr * 1.2


def flowers(s, rng, y0, y1, cols, n=70):
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(y0, y1)
        s.circ((x, y), rng.uniform(4, 8), fill=rng.choice(cols))


def sunflowers(s, rng, y0=790, n=46):
    for _ in range(n):
        x, y = rng.uniform(-10, W + 10), rng.uniform(y0, B - 6)
        r = 9 + (y - y0) * 0.12
        s.line([(x, y), (x, y + r * 1.6)], fill=(70, 120, 40), width=4)
        s.circ((x, y), r, fill=(250, 200, 30))
        s.circ((x, y), r * 0.45, fill=(110, 70, 30))


# ------------------------------------------------------------------ batiments generiques
def houses(s, rng, x0, x1, cols, hmin=70, hmax=140, roof="gable", roof_col=(170, 70, 50), win=(255, 240, 200),
           base=B, wmin=60, wmax=100, gap=2):
    x = x0
    while x < x1:
        w = rng.randint(wmin, wmax)
        h = rng.randint(hmin, hmax)
        c = rng.choice(cols)
        s.rect((x, base - h, x + w, base), fill=c)
        if roof == "gable":
            s.poly([(x - 4, base - h), (x + w / 2, base - h - w * 0.45), (x + w + 4, base - h)], fill=roof_col)
        elif roof == "step":
            for i in range(3):
                st = w * (0.5 - 0.15 * i) / 2
                s.rect((x + w / 2 - st, base - h - 16 * (i + 1), x + w / 2 + st, base - h - 16 * i), fill=c)
        elif roof == "flat":
            s.rect((x - 2, base - h - 8, x + w + 2, base - h), fill=dark(c, 0.15))
        if win:
            for wy in range(int(base - h + 16), int(base - 22), 32):
                for wx in range(int(x + 12), int(x + w - 18), 24):
                    s.rect((wx, wy, wx + 11, wy + 16), fill=win)
        x += w + gap


def skyline(s, rng, x0, x1, cols, hmin=120, hmax=320, win=(255, 232, 160), base=B, wmin=50, wmax=95, tops=True):
    x = x0
    while x < x1:
        w = rng.randint(wmin, wmax)
        h = rng.randint(hmin, hmax)
        c = rng.choice(cols)
        s.rect((x, base - h, x + w, base), fill=c)
        if tops and rng.random() < 0.3:
            s.rect((x + w * 0.4, base - h - 24, x + w * 0.6, base - h), fill=c)
        if win:
            for wy in range(int(base - h + 14), int(base - 16), 22):
                for wx in range(int(x + 8), int(x + w - 12), 16):
                    if rng.random() < 0.75:
                        s.rect((wx, wy, wx + 7, wy + 10), fill=win)
        x += w + 3


def white_village(s, rng, x0, x1, top, blue=(30, 90, 190), wall=(250, 250, 250), rock=(170, 130, 100), base=B):
    s.poly([(x0 - 30, base), (x0 + 20, top + 40), (x1, top + 20), (x1 + 40, base)], fill=rock)
    x = x0
    y = top + 30
    while x < x1:
        w = rng.randint(50, 80)
        h = rng.randint(40, 70)
        yy = y + rng.uniform(-14, 14)
        s.rect((x, yy - h, x + w, yy + 30), fill=wall)
        s.rect((x + w * 0.35, yy - h * 0.45, x + w * 0.55, yy - h * 0.1), fill=blue)
        if rng.random() < 0.35:
            s.chord((x + w * 0.15, yy - h - w * 0.35, x + w * 0.85, yy - h + w * 0.35), 180, 360, fill=blue)
        x += w - 6


def walls(s, x0, x1, top, col, merlon=22, base=B):
    s.rect((x0, top, x1, base), fill=col)
    x = x0
    while x < x1:
        s.rect((x, top - merlon, x + merlon, top), fill=col)
        x += merlon * 2


def tower(s, x, top, w, col, roof=None, roof_h=None, base=B, merlons=True, win=(60, 40, 30)):
    s.rect((x - w / 2, top, x + w / 2, base), fill=col)
    if roof:
        rh = roof_h or w * 1.1
        s.poly([(x - w / 2 - 8, top), (x, top - rh), (x + w / 2 + 8, top)], fill=roof)
    elif merlons:
        n = 4
        mw = w / (2 * n - 1)
        for i in range(n):
            s.rect((x - w / 2 + 2 * i * mw, top - mw * 1.1, x - w / 2 + (2 * i + 1) * mw, top), fill=col)
    if win:
        s.rrect((x - w * 0.12, top + w * 0.5, x + w * 0.12, top + w * 1.0), w * 0.1, fill=win)


def castle(s, x, base=B, w=300, h=150, wall=(200, 196, 186), roof=(70, 80, 140), flag=(220, 40, 50)):
    walls(s, x - w / 2, x + w / 2, base - h, wall, merlon=18, base=base)
    s.rrect((x - 26, base - 70, x + 26, base + 10), 24, fill=dark(wall, 0.45))
    for (dx, tw, th) in ((-w / 2, 60, h + 80), (w / 2, 60, h + 80), (-w * 0.18, 70, h + 150), (w * 0.2, 54, h + 110)):
        tower(s, x + dx, base - th, tw, light(wall, 0.05) if dx else wall, roof=roof, base=base)
    s.line([(x - w * 0.18, base - h - 150 - 78), (x - w * 0.18, base - h - 150 - 118)], fill=(60, 60, 60), width=4)
    s.poly([(x - w * 0.18, base - h - 268), (x - w * 0.18 + 40, base - h - 258), (x - w * 0.18, base - h - 248)],
           fill=flag)


def onion(s, cx, yb, r, col, spire=(230, 190, 60)):
    pts = []
    for i in range(25):
        t = i / 24
        a = math.pi * t
        yy = yb - r * 2.1 * t
        rr = r * math.sin(a * 0.95 + 0.15) * (1.15 - 0.6 * t) if t < 0.98 else 0
        pts.append((cx - rr, yy))
    pts += [(2 * cx - px, py) for (px, py) in reversed(pts)]
    s.poly(pts, fill=col)
    s.line([(cx, yb - r * 2.1), (cx, yb - r * 2.6)], fill=spire, width=5)
    s.line([(cx - r * 0.18, yb - r * 2.42), (cx + r * 0.18, yb - r * 2.42)], fill=spire, width=4)


def dome(s, cx, yb, r, col, finial=(230, 190, 60), h=1.0):
    s.chord((cx - r, yb - r * h, cx + r, yb + r * h), 180, 360, fill=col)
    if finial:
        s.line([(cx, yb - r * h), (cx, yb - r * h - r * 0.4)], fill=finial, width=5)
        s.circ((cx, yb - r * h - r * 0.42), max(4, r * 0.07), fill=finial)


def minaret(s, x, base, h, col, cap=None, w=22):
    cap = cap or dark(col, 0.2)
    s.rect((x - w / 2, base - h, x + w / 2, base), fill=col)
    for f in (0.55, 0.8):
        s.rect((x - w * 0.85, base - h * f - 6, x + w * 0.85, base - h * f + 4), fill=dark(col, 0.12))
    s.poly([(x - w / 2 - 2, base - h), (x, base - h - w * 2.6), (x + w / 2 + 2, base - h)], fill=cap)


def mosque(s, x, base=B, sc=1.0, wall=(225, 215, 200), domec=(150, 160, 175), n_min=4, minc=None):
    minc = minc or wall
    w = 330 * sc
    s.rect((x - w / 2, base - 90 * sc, x + w / 2, base), fill=wall)
    for dx in (-0.32, 0.32):
        dome(s, x + dx * w, base - 90 * sc, 46 * sc, domec, h=0.9)
    s.rect((x - 85 * sc, base - 140 * sc, x + 85 * sc, base - 88 * sc), fill=wall)
    dome(s, x, base - 138 * sc, 92 * sc, domec, h=0.95)
    for i in range(5):
        ax = x - w * 0.4 + i * w * 0.2
        s.rrect((ax - 12 * sc, base - 58 * sc, ax + 12 * sc, base - 10 * sc), 10 * sc, fill=dark(wall, 0.3))
    offs = (-0.62, 0.62, -0.78, 0.78)[:n_min]
    for i, dx in enumerate(offs):
        minaret(s, x + dx * w, base, (300 if i < 2 else 250) * sc, minc, cap=domec, w=20 * sc)


def gothic(s, x, base=B, w=160, h=170, col=(170, 150, 130), roof=(90, 90, 110), spires=2, spire_h=230,
           win=(90, 70, 90)):
    s.rect((x - w / 2, base - h, x + w / 2, base), fill=col)
    s.poly([(x - w / 2, base - h), (x, base - h - w * 0.45), (x + w / 2, base - h)], fill=roof)
    s.circ((x, base - h * 0.62), w * 0.13, fill=win)
    s.rrect((x - w * 0.12, base - h * 0.42, x + w * 0.12, base), w * 0.1, fill=win)
    if spires == 1:
        offs = (0,)
    else:
        offs = (-w / 2 + 18, w / 2 - 18)
    for dx in offs:
        tw = 44
        s.rect((x + dx - tw / 2, base - h - spire_h * 0.45, x + dx + tw / 2, base), fill=col)
        s.poly([(x + dx - tw / 2 - 4, base - h - spire_h * 0.45), (x + dx, base - h - spire_h),
                (x + dx + tw / 2 + 4, base - h - spire_h * 0.45)], fill=roof)


def church_onion(s, x, base=B, w=170, h=120, wall=(240, 232, 215), domes=((0, 1.0),), domec=(230, 180, 40),
                 drum=None):
    drum = drum or wall
    s.rect((x - w / 2, base - h, x + w / 2, base), fill=wall)
    s.rrect((x - 18, base - 60, x + 18, base), 16, fill=dark(wall, 0.4))
    for (dx, sc) in domes:
        dw = 34 * sc
        s.rect((x + dx - dw, base - h - 60 * sc, x + dx + dw, base - h + 2), fill=drum)
        onion(s, x + dx, base - h - 58 * sc, 40 * sc, domec)


def cone_church(s, x, base=B, sc=1.0, col=(190, 170, 140), roof=(120, 110, 100)):
    s.rect((x - 70 * sc, base - 80 * sc, x + 70 * sc, base), fill=col)
    s.poly([(x - 78 * sc, base - 80 * sc), (x, base - 125 * sc), (x + 78 * sc, base - 80 * sc)], fill=roof)
    s.rect((x - 24 * sc, base - 170 * sc, x + 24 * sc, base - 90 * sc), fill=col)
    s.poly([(x - 30 * sc, base - 170 * sc), (x, base - 230 * sc), (x + 30 * sc, base - 170 * sc)], fill=roof)


# ------------------------------------------------------------------ monuments
def leaning_tower(s, x, base=B, h=330, col=(240, 232, 214), line=(196, 184, 160), lean=5.0):
    w = h * 0.24
    n = 7
    th = h / (n + 0.6)
    polys = []
    for i in range(n):
        y1 = base - i * th
        y0 = y1 - th + 6
        polys.append(([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y1), (x - w / 2, y1)], col))
        polys.append(([(x - w / 2 - 5, y0 - 2), (x + w / 2 + 5, y0 - 2), (x + w / 2 + 5, y0 + 6),
                       (x - w / 2 - 5, y0 + 6)], line))
        for j in range(5):
            ax = x - w / 2 + w * (j + 0.5) / 5
            polys.append(([(ax - 4, y0 + 14), (ax + 4, y0 + 14), (ax + 4, y1 - 6), (ax - 4, y1 - 6)], line))
    yt = base - n * th
    tw = w * 0.62
    polys.append(([(x - tw / 2, yt - th * 0.6), (x + tw / 2, yt - th * 0.6), (x + tw / 2, yt), (x - tw / 2, yt)], col))
    polys.append(([(x - tw / 2 - 4, yt - th * 0.6 - 6), (x + tw / 2 + 4, yt - th * 0.6 - 6),
                   (x + tw / 2 + 4, yt - th * 0.6), (x - tw / 2 - 4, yt - th * 0.6)], line))
    for (p, c) in polys:
        s.poly(rot(p, x, base, lean), fill=c)


def liberty(s, x, base=B, sc=1.0, col=(110, 182, 160), ped=(150, 140, 120)):
    s.rect((x - 46 * sc, base - 80 * sc, x + 46 * sc, base), fill=ped)
    s.rect((x - 34 * sc, base - 150 * sc, x + 34 * sc, base - 80 * sc), fill=light(ped, 0.1))
    s.rect((x - 40 * sc, base - 160 * sc, x + 40 * sc, base - 148 * sc), fill=ped)
    s.poly([(x - 28 * sc, base - 160 * sc), (x - 18 * sc, base - 285 * sc), (x + 18 * sc, base - 285 * sc),
            (x + 28 * sc, base - 160 * sc)], fill=col)
    s.circ((x, base - 302 * sc), 15 * sc, fill=col)
    for a in range(-70, 80, 28):
        r = math.radians(a - 90)
        s.line([(x + 12 * sc * math.cos(r), base - 306 * sc + 12 * sc * math.sin(r)),
                (x + 30 * sc * math.cos(r), base - 306 * sc + 30 * sc * math.sin(r))], fill=col, width=5 * sc)
    s.line([(x + 14 * sc, base - 272 * sc), (x + 30 * sc, base - 352 * sc)], fill=col, width=12 * sc)
    s.rect((x + 25 * sc, base - 372 * sc, x + 37 * sc, base - 350 * sc), fill=col)
    s.ell((x + 22 * sc, base - 398 * sc, x + 40 * sc, base - 366 * sc), fill=(255, 190, 60))
    s.rect((x - 34 * sc, base - 250 * sc, x - 16 * sc, base - 218 * sc), fill=dark(col, 0.12))


def gate_columns(s, x, base=B, w=300, h=150, col=(214, 196, 160), quad=(70, 110, 90)):
    s.rect((x - w / 2 - 10, base - 14, x + w / 2 + 10, base), fill=dark(col, 0.1))
    n = 6
    for i in range(n):
        cx = x - w / 2 + 14 + i * (w - 28) / (n - 1)
        s.rect((cx - 10, base - h, cx + 10, base - 14), fill=col)
    s.rect((x - w / 2 - 6, base - h - 30, x + w / 2 + 6, base - h), fill=col)
    s.rect((x - w / 2 + 30, base - h - 52, x + w / 2 - 30, base - h - 30), fill=light(col, 0.08))
    s.rrect((x - 40, base - h - 92, x + 40, base - h - 52), 10, fill=quad)
    for dx in (-28, -10, 10, 28):
        s.poly([(x + dx - 7, base - h - 92), (x + dx, base - h - 112), (x + dx + 7, base - h - 92)], fill=quad)


def windmill(s, x, base=B, h=260, body=(120, 80, 60), cap=(70, 60, 60), blade=(245, 240, 230), ang=20):
    s.poly([(x - h * 0.17, base), (x - h * 0.1, base - h * 0.62), (x + h * 0.1, base - h * 0.62),
            (x + h * 0.17, base)], fill=body)
    s.chord((x - h * 0.13, base - h * 0.76, x + h * 0.13, base - h * 0.5), 180, 360, fill=cap)
    s.rrect((x - h * 0.03, base - h * 0.28, x + h * 0.03, base), 8, fill=dark(body, 0.35))
    hx, hy = x, base - h * 0.66
    L = h * 0.55
    for i in range(4):
        a = ang + 90 * i
        p = [(hx + 6, hy), (hx + L, hy - 4), (hx + L, hy + h * 0.08), (hx + 6, hy + h * 0.08)]
        s.poly(rot(p, hx, hy, a), fill=blade)
        s.line(rot([(hx, hy), (hx + L, hy)], hx, hy, a), fill=dark(body, 0.2), width=5)
    s.circ((hx, hy), 10, fill=(50, 40, 40))


def spires(s, x, base=B, h=380, col=(214, 190, 150), dot=(120, 100, 80)):
    for (dx, sh) in ((-70, 0.72), (-25, 0.92), (25, 1.0), (70, 0.78)):
        tw = 34
        top = base - h * sh
        s.poly([(x + dx - tw / 2, base), (x + dx - tw * 0.3, top + 40), (x + dx, top), (x + dx + tw * 0.3, top + 40),
                (x + dx + tw / 2, base)], fill=col)
        for j in range(4):
            yy = top + 70 + j * (base - top - 100) / 4
            s.circ((x + dx, yy), 4, fill=dot)
        s.circ((x + dx, top - 6), 9, fill=(230, 120, 80))
    s.rect((x - 110, base - 120, x + 110, base), fill=col)
    for i in range(5):
        s.rrect((x - 90 + i * 40, base - 90, x - 74 + i * 40, base - 20), 8, fill=dot)


def taj(s, x, base=B, sc=1.0, col=(250, 248, 242), shade=(220, 216, 210)):
    s.rect((x - 170 * sc, base - 20 * sc, x + 170 * sc, base), fill=shade)
    s.rect((x - 110 * sc, base - 120 * sc, x + 110 * sc, base - 20 * sc), fill=col)
    s.rrect((x - 30 * sc, base - 110 * sc, x + 30 * sc, base - 20 * sc), 26 * sc, fill=shade)
    for dx in (-80, 80):
        s.rrect((x + dx * sc - 16 * sc, base - 100 * sc, x + dx * sc + 16 * sc, base - 40 * sc), 14 * sc, fill=shade)
    s.rect((x - 50 * sc, base - 150 * sc, x + 50 * sc, base - 118 * sc), fill=col)
    onion(s, x, base - 148 * sc, 62 * sc, col, spire=(210, 180, 90))
    for dx in (-80, 80):
        s.rect((x + dx * sc - 16 * sc, base - 150 * sc, x + dx * sc + 16 * sc, base - 118 * sc), fill=col)
        dome(s, x + dx * sc, base - 150 * sc, 18 * sc, col, finial=(210, 180, 90))
    for dx in (-160, 160):
        minaret(s, x + dx * sc, base - 20 * sc, 190 * sc, col, cap=col, w=16 * sc)


def twin_towers(s, x, base=B, h=420, col=(196, 206, 222), shade=(150, 160, 180)):
    for dx in (-60, 60):
        cx = x + dx
        for i in range(6):
            w = 50 - i * 6
            y1 = base - i * h * 0.15
            y0 = base - (i + 1) * h * 0.15
            s.rect((cx - w / 2, y0, cx + w / 2, y1), fill=col if i % 2 == 0 else light(col, 0.12))
            s.rect((cx + w / 2 - 8, y0, cx + w / 2, y1), fill=shade)
        s.line([(cx, base - h * 0.9), (cx, base - h * 1.12)], fill=shade, width=6)
    s.rect((x - 40, base - h * 0.47, x + 40, base - h * 0.44), fill=shade)


def needle_tower(s, x, base=B, h=440, col=(190, 205, 220), shade=(140, 155, 175)):
    tiers = 8
    for i in range(tiers):
        w = 70 - i * 8
        y1 = base - h * 0.75 * i / tiers
        y0 = base - h * 0.75 * (i + 1) / tiers
        s.rect((x - w / 2, y0, x + w / 2, y1), fill=col)
        s.rect((x + w / 2 - 10, y0, x + w / 2, y1), fill=shade)
    s.poly([(x - 8, base - h * 0.75), (x, base - h), (x + 8, base - h * 0.75)], fill=col)


def tv_tower(s, x, base=B, h=320, col=(230, 230, 236), pod=(200, 60, 60)):
    s.poly([(x - 18, base), (x - 8, base - h * 0.75), (x + 8, base - h * 0.75), (x + 18, base)], fill=col)
    s.ell((x - 40, base - h * 0.8, x + 40, base - h * 0.68), fill=pod)
    s.line([(x, base - h * 0.8), (x, base - h)], fill=col, width=6)


def obelisk(s, x, base=B, h=300, col=(240, 236, 226), shade=(210, 204, 192)):
    s.poly([(x - 22, base), (x - 15, base - h * 0.88), (x + 15, base - h * 0.88), (x + 22, base)], fill=col)
    s.poly([(x + 4, base), (x + 6, base - h * 0.88), (x + 15, base - h * 0.88), (x + 22, base)], fill=shade)
    s.poly([(x - 15, base - h * 0.88), (x, base - h), (x + 15, base - h * 0.88)], fill=shade)


def step_pyramid(s, x, base=B, w=420, h=220, col=(196, 176, 140), shade=(160, 140, 108), temple=True):
    n = 7
    for i in range(n):
        ww = w * (1 - 0.62 * i / n)
        y1 = base - h * 0.82 * i / n
        y0 = base - h * 0.82 * (i + 1) / n
        s.rect((x - ww / 2, y0, x + ww / 2, y1), fill=col if i % 2 == 0 else light(col, 0.06))
        s.line([(x - ww / 2, y1 - 2), (x + ww / 2, y1 - 2)], fill=shade, width=3)
    s.poly([(x - 26, base), (x - 16, base - h * 0.82), (x + 16, base - h * 0.82), (x + 26, base)], fill=shade)
    if temple:
        tw = w * 0.22
        s.rect((x - tw / 2, base - h, x + tw / 2, base - h * 0.82), fill=col)
        s.rect((x - 12, base - h * 0.96, x + 12, base - h * 0.82), fill=dark(shade, 0.3))


def steep_pyramid(s, x, base=B, w=220, h=330, col=(150, 140, 120), shade=(120, 110, 95)):
    n = 9
    for i in range(n):
        ww = w * (1 - 0.6 * i / n)
        y1 = base - h * 0.8 * i / n
        y0 = base - h * 0.8 * (i + 1) / n
        s.rect((x - ww / 2, y0, x + ww / 2, y1), fill=col if i % 2 == 0 else shade)
    s.rect((x - w * 0.18, base - h, x + w * 0.18, base - h * 0.8), fill=col)
    s.rect((x - w * 0.12, base - h * 1.08, x + w * 0.12, base - h), fill=shade)


def stupa(s, x, base=B, sc=1.0, col=(230, 190, 70), shade=None):
    shade = shade or dark(col, 0.15)
    s.rect((x - 70 * sc, base - 30 * sc, x + 70 * sc, base), fill=shade)
    s.rect((x - 52 * sc, base - 56 * sc, x + 52 * sc, base - 30 * sc), fill=col)
    s.chord((x - 50 * sc, base - 126 * sc, x + 50 * sc, base - 10 * sc), 180, 360, fill=col)
    s.rect((x - 16 * sc, base - 136 * sc, x + 16 * sc, base - 116 * sc), fill=shade)
    s.poly([(x - 14 * sc, base - 136 * sc), (x, base - 250 * sc), (x + 14 * sc, base - 136 * sc)], fill=col)
    for i in range(4):
        y = base - 150 * sc - i * 22 * sc
        ww = 12 * sc * (1 - i / 5)
        s.line([(x - ww, y), (x + ww, y)], fill=shade, width=4)


def wat(s, x, base=B, sc=1.0, roof=(200, 60, 40), roof2=(230, 140, 40), wall=(245, 240, 230), gold=(230, 190, 70)):
    s.rect((x - 110 * sc, base - 70 * sc, x + 110 * sc, base), fill=wall)
    for i, (w, y, c) in enumerate(((150, 70, roof), (120, 110, roof2), (90, 148, roof))):
        yb = base - y * sc
        s.poly([(x - w * sc, yb), (x - w * sc * 0.55, yb - 40 * sc), (x + w * sc * 0.55, yb - 40 * sc),
                (x + w * sc, yb)], fill=c)
        s.line([(x - w * sc, yb), (x - w * sc - 14 * sc, yb - 26 * sc)], fill=gold, width=5)
        s.line([(x + w * sc, yb), (x + w * sc + 14 * sc, yb - 26 * sc)], fill=gold, width=5)
    s.poly([(x - 8 * sc, base - 188 * sc), (x, base - 250 * sc), (x + 8 * sc, base - 188 * sc)], fill=gold)


def hanok_gate(s, x, base=B, sc=1.0, roof=(60, 64, 70), wall=(200, 60, 50), stone=(200, 196, 186)):
    s.rect((x - 150 * sc, base - 60 * sc, x + 150 * sc, base), fill=stone)
    s.rrect((x - 30 * sc, base - 55 * sc, x + 30 * sc, base), 26 * sc, fill=dark(stone, 0.5))
    s.rect((x - 120 * sc, base - 110 * sc, x + 120 * sc, base - 60 * sc), fill=wall)
    for i in range(7):
        cx = x - 110 * sc + i * 36.6 * sc
        s.rect((cx - 4 * sc, base - 110 * sc, cx + 4 * sc, base - 60 * sc), fill=dark(wall, 0.3))
    for (w, y0, y1) in ((185, 110, 150), (140, 160, 195)):
        s.poly([(x - w * sc, base - y0 * sc + 6 * sc), (x - w * sc * 0.75, base - y1 * sc),
                (x + w * sc * 0.75, base - y1 * sc), (x + w * sc, base - y0 * sc + 6 * sc),
                (x + w * sc * 0.8, base - y0 * sc), (x - w * sc * 0.8, base - y0 * sc)], fill=roof)
    s.rect((x - 100 * sc, base - 160 * sc, x + 100 * sc, base - 150 * sc), fill=wall)


def pagoda(s, x, base=B, sc=1.0, roof=(60, 70, 80), wall=(200, 70, 50), tiers=5):
    y = base
    for i in range(tiers):
        w = (80 - i * 9) * sc
        hh = 42 * sc
        s.rect((x - w * 0.6, y - hh, x + w * 0.6, y), fill=wall)
        s.poly([(x - w - 16 * sc, y - hh + 6 * sc), (x - w * 0.6, y - hh - 18 * sc), (x + w * 0.6, y - hh - 18 * sc),
                (x + w + 16 * sc, y - hh + 6 * sc)], fill=roof)
        y -= hh + 18 * sc
    s.line([(x, y), (x, y - 50 * sc)], fill=roof, width=6)


def great_wall(s, rng, col=(190, 175, 150), shade=(150, 136, 115), y=760, amp=60):
    pts = []
    for i in range(41):
        xx = -20 + i * 28
        pts.append((xx, y - amp * math.sin(xx / 160.0) - 20 * math.sin(xx / 70.0)))
    top = [(px, py) for (px, py) in pts]
    bot = [(px, py + 34) for (px, py) in reversed(pts)]
    s.poly(top + bot, fill=col)
    for (px, py) in pts[::2]:
        s.rect((px - 5, py - 12, px + 5, py), fill=col)
    for i in (5, 17, 30):
        px, py = pts[i]
        s.rect((px - 30, py - 60, px + 30, py + 34), fill=shade)
        s.rect((px - 34, py - 68, px + 34, py - 58), fill=dark(shade, 0.1))
        s.rrect((px - 8, py - 44, px + 8, py - 24), 6, fill=dark(shade, 0.45))


def lanterns(s, x0, x1, y, col=(220, 40, 40), n=7, sag=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y + sag * math.sin(math.pi * t)))
    s.line(pts, fill=(60, 40, 30), width=3)
    for (px, py) in pts[1:-1]:
        s.line([(px, py), (px, py + 14)], fill=(60, 40, 30), width=3)
        s.ell((px - 20, py + 12, px + 20, py + 52), fill=col)
        s.rect((px - 10, py + 8, px + 10, py + 14), fill=(230, 180, 60))
        s.rect((px - 10, py + 50, px + 10, py + 56), fill=(230, 180, 60))


def moai(s, x, base=B, sc=1.0, col=(110, 105, 100), shade=(85, 80, 78)):
    s.poly([(x - 34 * sc, base), (x - 30 * sc, base - 150 * sc), (x - 22 * sc, base - 200 * sc),
            (x + 26 * sc, base - 200 * sc), (x + 34 * sc, base - 150 * sc), (x + 38 * sc, base)], fill=col)
    s.rect((x - 26 * sc, base - 160 * sc, x + 30 * sc, base - 150 * sc), fill=shade)
    s.poly([(x + 6 * sc, base - 150 * sc), (x + 22 * sc, base - 100 * sc), (x + 6 * sc, base - 96 * sc)], fill=shade)
    s.rect((x - 8 * sc, base - 82 * sc, x + 24 * sc, base - 74 * sc), fill=shade)


def mud_mosque(s, x, base=B, sc=1.0, col=(196, 140, 90), shade=(160, 108, 66)):
    s.rect((x - 170 * sc, base - 110 * sc, x + 170 * sc, base), fill=col)
    for dx in (-110, 0, 110):
        hh = 210 if dx == 0 else 170
        s.poly([(x + (dx - 34) * sc, base - 100 * sc), (x + (dx - 24) * sc, base - hh * sc),
                (x + (dx + 24) * sc, base - hh * sc), (x + (dx + 34) * sc, base - 100 * sc)], fill=col)
        s.ell((x + (dx - 24) * sc, base - (hh + 24) * sc, x + (dx + 24) * sc, base - (hh - 20) * sc), fill=col)
        for j in range(4):
            yy = base - (120 + j * 24) * sc
            s.line([(x + (dx - 40) * sc, yy), (x + (dx + 40) * sc, yy)], fill=shade, width=4)
    for i in range(9):
        px = x - 160 * sc + i * 40 * sc
        s.poly([(px - 10 * sc, base - 110 * sc), (px, base - 140 * sc), (px + 10 * sc, base - 110 * sc)], fill=col)
    s.rrect((x - 22 * sc, base - 70 * sc, x + 22 * sc, base), 20 * sc, fill=shade)


def flat_mountain(s, x0, x1, top, col, shade=None, base=B):
    s.poly([(x0, base), (x0 + 80, top + 10), (x0 + 110, top), (x1 - 110, top), (x1 - 80, top + 10), (x1, base)],
           fill=col)
    if shade:
        s.poly([(x1 - 110, top), (x1 - 80, top + 10), (x1, base), (x1 - 200, base)], fill=shade)


def arch_bridge(s, x0, x1, deck, col=(200, 190, 170), water=(70, 150, 130), base=B):
    s.rect((-10, deck + 70, W + 10, base), fill=water)
    cx = (x0 + x1) / 2
    r = (x1 - x0) / 2
    s.poly([(x0 - 40, deck + 90), (x0 - 40, deck), (x1 + 40, deck), (x1 + 40, deck + 90)], fill=col)
    s.chord((x0, deck + 20, x1, deck + 20 + r * 1.5), 180, 360, fill=water)
    s.line([(x0 - 40, deck), (cx, deck - 30), (x1 + 40, deck)], fill=col, width=18)
    for xx in (x0 - 60, x1 + 60):
        s.rect((xx - 36, deck - 70, xx + 36, deck + 90), fill=dark(col, 0.08))
        s.rect((xx - 40, deck - 80, xx + 40, deck - 66), fill=dark(col, 0.15))


def waterfall(s, x, top, w, h, col=(235, 245, 255), cliff=(110, 100, 120)):
    s.rect((x - w / 2, top, x + w / 2, top + h), fill=col)
    s.ell((x - w * 1.6, top + h - 18, x + w * 1.6, top + h + 18), fill=col)


def volcano(s, x, top, hw, col=(110, 90, 80), shade=(85, 70, 64), smoke=True, snow=None, lava=None, base=B):
    s.poly([(x - hw, base), (x - hw * 0.14, top), (x + hw * 0.14, top), (x + hw, base)], fill=col)
    s.poly([(x + hw * 0.02, top), (x + hw * 0.14, top), (x + hw, base), (x + hw * 0.35, base)], fill=shade)
    if snow:
        h = base - top
        s.poly([(x - hw * 0.14, top), (x + hw * 0.14, top), (x + hw * 0.3, top + h * 0.18),
                (x + hw * 0.12, top + h * 0.14), (x, top + h * 0.2), (x - hw * 0.15, top + h * 0.13),
                (x - hw * 0.3, top + h * 0.18)], fill=snow)
    if lava:
        s.poly([(x - hw * 0.08, top), (x + hw * 0.05, top), (x - hw * 0.02, top + 80), (x - hw * 0.1, top + 60)],
               fill=lava)
    if smoke:
        for i, (dx, dy, r) in enumerate(((0, -30, 30), (22, -70, 38), (52, -112, 46), (95, -150, 52))):
            s.circ((x + dx, top + dy), r, fill=(225, 225, 230) if i % 2 else (205, 205, 212))


def yurt(s, x, base=B, sc=1.0, col=(245, 240, 230), trim=(190, 60, 50)):
    s.rect((x - 60 * sc, base - 55 * sc, x + 60 * sc, base), fill=col)
    s.poly([(x - 66 * sc, base - 55 * sc), (x - 16 * sc, base - 92 * sc), (x + 16 * sc, base - 92 * sc),
            (x + 66 * sc, base - 55 * sc)], fill=col)
    s.rect((x - 60 * sc, base - 40 * sc, x + 60 * sc, base - 32 * sc), fill=trim)
    s.rect((x - 14 * sc, base - 40 * sc, x + 14 * sc, base), fill=trim)


def lighthouse(s, x, base=B, h=230, c1=(245, 245, 245), c2=(210, 40, 40)):
    for i in range(5):
        y1 = base - h * 0.78 * i / 5
        y0 = base - h * 0.78 * (i + 1) / 5
        w0 = 30 - i * 3
        s.poly([(x - w0, y1), (x - w0 + 3, y0), (x + w0 - 3, y0), (x + w0, y1)], fill=c1 if i % 2 == 0 else c2)
    s.rect((x - 20, base - h * 0.9, x + 20, base - h * 0.78), fill=(255, 230, 120))
    s.poly([(x - 24, base - h * 0.9), (x, base - h), (x + 24, base - h * 0.9)], fill=c2)


def sea_fort(s, x, base=B, sc=1.0, col=(226, 214, 190)):
    s.rect((x - 110 * sc, base - 70 * sc, x + 110 * sc, base), fill=col)
    walls(s, x - 110 * sc, x + 110 * sc, base - 70 * sc, col, merlon=14 * sc, base=base)
    tower(s, x, base - 220 * sc, 80 * sc, col, base=base, win=dark(col, 0.5))
    for dx in (-40, 40):
        s.circ((x + dx * sc, base - 230 * sc), 10 * sc, fill=col)
    dome(s, x, base - 226 * sc, 22 * sc, col, finial=None)


def petra(s, x0, x1, top, rock=(200, 120, 90), face=(220, 140, 105), dark_=(120, 60, 50), base=B):
    s.poly([(x0, base), (x0 + 30, top + 60), (x0 + 80, top), (x1 - 60, top + 20), (x1, top + 80), (x1 + 30, base)],
           fill=rock)
    cx = (x0 + x1) / 2
    s.rect((cx - 110, top + 90, cx + 110, base), fill=face)
    for i in range(6):
        px = cx - 95 + i * 38
        s.rect((px - 7, top + 150, px + 7, base - 4), fill=light(face, 0.12))
    s.poly([(cx - 115, top + 150), (cx, top + 118), (cx + 115, top + 150)], fill=light(face, 0.08))
    s.rect((cx - 25, top + 90, cx + 25, top + 118), fill=light(face, 0.12))
    s.rrect((cx - 20, base - 70, cx + 20, base), 6, fill=dark_)


def kuwait_towers(s, x, base=B, h=380, col=(225, 230, 236), ball=(40, 110, 170)):
    s.poly([(x - 10, base), (x - 4, base - h), (x + 4, base - h), (x + 10, base)], fill=col)
    s.circ((x, base - h * 0.55), 48, fill=ball)
    s.circ((x, base - h * 0.78), 30, fill=ball)
    for i in range(6):
        y = base - h * 0.55 - 40 + i * 14
        s.line([(x - 40 + abs(i - 2.5) * 6, y), (x + 40 - abs(i - 2.5) * 6, y)], fill=light(ball, 0.25), width=3)
    x2 = x + 110
    s.poly([(x2 - 8, base), (x2 - 3, base - h * 0.75), (x2 + 3, base - h * 0.75), (x2 + 8, base)], fill=col)
    s.circ((x2, base - h * 0.45), 38, fill=ball)


def marina_bay(s, x, base=B, sc=1.0, col=(215, 222, 232), shade=(170, 180, 195)):
    for dx in (-90, 0, 90):
        s.poly([(x + (dx - 30) * sc, base), (x + (dx - 24) * sc, base - 250 * sc), (x + (dx + 24) * sc, base - 250 * sc),
                (x + (dx + 30) * sc, base)], fill=col)
        s.rect((x + (dx + 14) * sc, base - 250 * sc, x + (dx + 24) * sc, base), fill=shade)
    s.poly([(x - 150 * sc, base - 262 * sc), (x + 150 * sc, base - 268 * sc), (x + 170 * sc, base - 252 * sc),
            (x - 140 * sc, base - 248 * sc)], fill=shade)


def karst(s, x, base=B, h=240, w=110, col=(70, 120, 90), shade=(55, 98, 74)):
    s.poly([(x - w / 2, base), (x - w * 0.55, base - h * 0.6), (x - w * 0.35, base - h), (x + w * 0.25, base - h * 0.96),
            (x + w * 0.5, base - h * 0.55), (x + w / 2, base)], fill=col)
    s.poly([(x + w * 0.05, base - h * 0.98), (x + w * 0.25, base - h * 0.96), (x + w * 0.5, base - h * 0.55),
            (x + w / 2, base), (x + w * 0.15, base)], fill=shade)


def terraces(s, x0, x1, top, cols, base=B, n=8):
    for i in range(n):
        y = top + (base - top) * i / n
        c = cols[i % len(cols)]
        inset = (n - i) * (x1 - x0) * 0.04
        s.chord((x0 + inset - 200, y, x1 - inset + 200, y + 120), 180, 360, fill=c)


def huts(s, x, base=B, sc=1.0, wall=(176, 120, 80), roof=(200, 170, 100)):
    s.rect((x - 34 * sc, base - 50 * sc, x + 34 * sc, base), fill=wall)
    s.poly([(x - 48 * sc, base - 46 * sc), (x, base - 110 * sc), (x + 48 * sc, base - 46 * sc)], fill=roof)
    s.rrect((x - 10 * sc, base - 34 * sc, x + 10 * sc, base), 8 * sc, fill=dark(wall, 0.45))


def boat(s, x, y, sc=1.0, hull=(160, 70, 50), sail=None, sail_col=(240, 236, 220), junk=False):
    s.poly([(x - 60 * sc, y - 20 * sc), (x + 60 * sc, y - 20 * sc), (x + 44 * sc, y), (x - 44 * sc, y)], fill=hull)
    if sail:
        s.line([(x, y - 20 * sc), (x, y - 110 * sc)], fill=(70, 50, 40), width=4)
        if junk:
            s.poly([(x - 4, y - 106 * sc), (x - 50 * sc, y - 92 * sc), (x - 56 * sc, y - 30 * sc), (x - 4, y - 28 * sc)],
                   fill=sail_col)
            for j in range(4):
                yy = y - (40 + j * 18) * sc
                s.line([(x - 54 * sc, yy), (x - 4, yy)], fill=dark(sail_col, 0.3), width=3)
        else:
            s.poly([(x + 3, y - 106 * sc), (x + 3, y - 28 * sc), (x + 50 * sc, y - 28 * sc)], fill=sail_col)


def ship(s, x, y, sc=1.0, hull=(40, 60, 90), boxes=((200, 60, 50), (60, 130, 190), (230, 170, 50), (80, 150, 90))):
    s.poly([(x - 200 * sc, y - 40 * sc), (x + 220 * sc, y - 40 * sc), (x + 190 * sc, y), (x - 180 * sc, y)], fill=hull)
    for i in range(10):
        for j in range(2):
            c = boxes[(i + j * 3) % len(boxes)]
            bx = x - 170 * sc + i * 32 * sc
            s.rect((bx, y - (40 + 18 * (j + 1)) * sc, bx + 30 * sc, y - (40 + 18 * j) * sc), fill=c)
    s.rect((x + 160 * sc, y - 110 * sc, x + 200 * sc, y - 40 * sc), fill=(240, 240, 240))


def car(s, x, base=B, sc=1.0, col=(220, 80, 90), wheel=(40, 40, 46)):
    s.rrect((x - 80 * sc, base - 50 * sc, x + 80 * sc, base - 16 * sc), 16 * sc, fill=col)
    s.rrect((x - 44 * sc, base - 80 * sc, x + 40 * sc, base - 46 * sc), 14 * sc, fill=col)
    s.rect((x - 34 * sc, base - 74 * sc, x + 30 * sc, base - 50 * sc), fill=(190, 230, 245))
    s.rect((x - 4 * sc, base - 76 * sc, x + 2 * sc, base - 48 * sc), fill=col)
    for dx in (-48, 48):
        s.circ((x + dx * sc, base - 16 * sc), 16 * sc, fill=wheel)
        s.circ((x + dx * sc, base - 16 * sc), 6 * sc, fill=(200, 200, 205))


def giraffe(s, x, base=B, sc=1.0, col=(226, 170, 80), spot=(150, 90, 40)):
    for dx in (-26, -12, 18, 30):
        s.line([(x + dx * sc, base - 60 * sc), (x + dx * sc, base)], fill=col, width=7 * sc)
    s.ell((x - 36 * sc, base - 90 * sc, x + 40 * sc, base - 50 * sc), fill=col)
    s.line([(x + 30 * sc, base - 80 * sc), (x + 56 * sc, base - 190 * sc)], fill=col, width=14 * sc)
    s.ell((x + 46 * sc, base - 204 * sc, x + 84 * sc, base - 184 * sc), fill=col)
    for (dx, dy) in ((-14, -72), (10, -66), (36, -120), (46, -160)):
        s.circ((x + dx * sc, base + dy * sc), 6 * sc, fill=spot)


def sheep(s, x, base=B, sc=1.0):
    s.line([(x - 10 * sc, base - 14 * sc), (x - 10 * sc, base)], fill=(60, 60, 60), width=5)
    s.line([(x + 10 * sc, base - 14 * sc), (x + 10 * sc, base)], fill=(60, 60, 60), width=5)
    s.ell((x - 24 * sc, base - 36 * sc, x + 24 * sc, base - 10 * sc), fill=(250, 250, 248))
    s.ell((x + 16 * sc, base - 36 * sc, x + 32 * sc, base - 22 * sc), fill=(60, 60, 60))


def camel(s, x, base=B, sc=1.0, col=(200, 150, 90)):
    for dx in (-26, -14, 16, 28):
        s.line([(x + dx * sc, base - 50 * sc), (x + dx * sc, base)], fill=col, width=6 * sc)
    s.ell((x - 36 * sc, base - 74 * sc, x + 36 * sc, base - 40 * sc), fill=col)
    s.ell((x - 18 * sc, base - 98 * sc, x + 14 * sc, base - 60 * sc), fill=col)
    s.line([(x + 30 * sc, base - 60 * sc), (x + 48 * sc, base - 92 * sc)], fill=col, width=10 * sc)
    s.ell((x + 40 * sc, base - 104 * sc, x + 66 * sc, base - 88 * sc), fill=col)


def elephant(s, x, base=B, sc=1.0, col=(140, 135, 140)):
    for dx in (-30, -12, 14, 30):
        s.rect((x + dx * sc - 8 * sc, base - 50 * sc, x + dx * sc + 8 * sc, base), fill=col)
    s.ell((x - 48 * sc, base - 100 * sc, x + 44 * sc, base - 36 * sc), fill=col)
    s.circ((x + 50 * sc, base - 80 * sc), 26 * sc, fill=col)
    s.ell((x + 30 * sc, base - 98 * sc, x + 52 * sc, base - 54 * sc), fill=dark(col, 0.1))
    s.line([(x + 70 * sc, base - 76 * sc), (x + 80 * sc, base - 30 * sc), (x + 88 * sc, base - 20 * sc)], fill=col,
           width=10 * sc)


def llama(s, x, base=B, sc=1.0, col=(240, 232, 214)):
    for dx in (-16, -6, 12, 20):
        s.line([(x + dx * sc, base - 40 * sc), (x + dx * sc, base)], fill=col, width=5 * sc)
    s.ell((x - 24 * sc, base - 60 * sc, x + 26 * sc, base - 34 * sc), fill=col)
    s.line([(x + 20 * sc, base - 50 * sc), (x + 24 * sc, base - 104 * sc)], fill=col, width=11 * sc)
    s.ell((x + 18 * sc, base - 114 * sc, x + 40 * sc, base - 98 * sc), fill=col)
    s.line([(x + 22 * sc, base - 112 * sc), (x + 20 * sc, base - 124 * sc)], fill=col, width=4 * sc)


def atomium(s, x, base=B, sc=1.0, col=(210, 215, 225)):
    pts = [(0, -300), (-70, -240), (70, -240), (0, -180), (-70, -120), (70, -120), (0, -60), (-90, -180),
           (90, -180)]
    P = [(x + dx * sc, base + dy * sc) for (dx, dy) in pts]
    for a in range(len(P)):
        for b in range(a + 1, len(P)):
            if math.dist(P[a], P[b]) < 110 * sc:
                s.line([P[a], P[b]], fill=dark(col, 0.15), width=8 * sc)
    s.line([P[6], (x, base)], fill=dark(col, 0.15), width=10 * sc)
    for (px, py) in P:
        s.circ((px, py), 24 * sc, fill=col)
        s.circ((px - 7 * sc, py - 7 * sc), 7 * sc, fill=light(col, 0.5))


def registan(s, x, base=B, sc=1.0, wall=(200, 170, 120), tile=(40, 130, 190), domec=(60, 160, 200)):
    for dx, ww in ((-170, 130), (170, 130), (0, 170)):
        cx = x + dx * sc
        s.rect((cx - ww / 2 * sc, base - 150 * sc, cx + ww / 2 * sc, base), fill=wall)
        s.rect((cx - ww * 0.32 * sc, base - 140 * sc, cx + ww * 0.32 * sc, base - 4 * sc), fill=tile)
        s.rrect((cx - ww * 0.2 * sc, base - 120 * sc, cx + ww * 0.2 * sc, base), ww * 0.18 * sc, fill=dark(wall, 0.4))
    dome(s, x + 60 * sc, base - 150 * sc, 46 * sc, domec, finial=None, h=1.15)
    for dx in (-240, -100, 100, 240):
        minaret(s, x + dx * sc, base, 220 * sc, wall, cap=tile, w=18 * sc)


def baiterek(s, x, base=B, h=380, col=(245, 245, 245), ball=(240, 190, 60)):
    for dx in (-26, -12, 0, 12, 26):
        s.line([(x + dx, base), (x + dx * 0.4, base - h * 0.75), (x + dx * 1.4, base - h * 0.85)], fill=col, width=6)
    s.circ((x, base - h * 0.9), 40, fill=ball)
    s.circ((x - 12, base - h * 0.9 - 12), 12, fill=light(ball, 0.4))


def faisal(s, x, base=B, sc=1.0, col=(240, 240, 238), shade=(205, 205, 210)):
    s.poly([(x - 110 * sc, base - 20 * sc), (x, base - 150 * sc), (x + 110 * sc, base - 20 * sc)], fill=col)
    s.poly([(x, base - 150 * sc), (x + 110 * sc, base - 20 * sc), (x + 20 * sc, base - 20 * sc)], fill=shade)
    s.rect((x - 130 * sc, base - 22 * sc, x + 130 * sc, base), fill=shade)
    for dx in (-170, 170, -230, 230):
        minaret(s, x + dx * sc, base, (240 if abs(dx) < 200 else 200) * sc, col, cap=col, w=14 * sc)


def angkor(s, x, base=B, sc=1.0, col=(150, 140, 120), shade=(120, 110, 95)):
    s.rect((x - 200 * sc, base - 50 * sc, x + 200 * sc, base), fill=shade)
    s.rect((x - 160 * sc, base - 90 * sc, x + 160 * sc, base - 50 * sc), fill=col)
    for (dx, hh, ww) in ((-130, 120, 40), (130, 120, 40), (-65, 150, 46), (65, 150, 46), (0, 210, 60)):
        cx = x + dx * sc
        yb = base - 90 * sc
        s.poly([(cx - ww * sc, yb), (cx - ww * 0.8 * sc, yb - hh * 0.5 * sc), (cx - ww * 0.5 * sc, yb - hh * 0.85 * sc),
                (cx, yb - hh * sc), (cx + ww * 0.5 * sc, yb - hh * 0.85 * sc), (cx + ww * 0.8 * sc, yb - hh * 0.5 * sc),
                (cx + ww * sc, yb)], fill=col)
        for j in range(4):
            yy = yb - hh * sc * (0.2 + 0.18 * j)
            s.line([(cx - ww * sc * (0.85 - 0.18 * j), yy), (cx + ww * sc * (0.85 - 0.18 * j), yy)], fill=shade,
                   width=3)


def opera(s, x, base=B, sc=1.0, col=(248, 246, 240), shade=(215, 212, 205)):
    s.rect((x - 190 * sc, base - 30 * sc, x + 170 * sc, base), fill=(200, 170, 140))
    for (dx, hh, ww) in ((-150, 90, 70), (-90, 140, 90), (-10, 170, 100), (70, 130, 85), (130, 90, 60)):
        cx = x + dx * sc
        s.poly([(cx - ww * 0.5 * sc, base - 30 * sc), (cx + ww * 0.2 * sc, base - hh * sc),
                (cx + ww * 0.5 * sc, base - 30 * sc)], fill=col)
        s.poly([(cx + ww * 0.05 * sc, base - 30 * sc), (cx + ww * 0.2 * sc, base - hh * sc),
                (cx + ww * 0.5 * sc, base - 30 * sc)], fill=shade)


def harbour_bridge(s, x0, x1, deck, col=(110, 116, 126)):
    cx = (x0 + x1) / 2
    r = (x1 - x0) / 2
    s.arc((x0, deck - r * 0.7, x1, deck + r * 0.7), 180, 360, fill=col, width=16)
    s.arc((x0 + 20, deck - r * 0.55, x1 - 20, deck + r * 0.55), 180, 360, fill=col, width=8)
    s.rect((x0 - 60, deck - 6, x1 + 60, deck + 8), fill=col)
    for xx in (x0 - 30, x1 + 30):
        s.rect((xx - 26, deck - 100, xx + 26, deck + 60), fill=(200, 190, 170))
    for i in range(1, 12):
        xx = x0 + (x1 - x0) * i / 12
        yy = deck - r * 0.7 * math.sqrt(max(0.0, 1 - ((xx - cx) / r) ** 2))
        s.line([(xx, yy), (xx, deck)], fill=col, width=4)


def basilica(s, x, base=B, sc=1.0, col=(240, 236, 228), domec=(150, 170, 200)):
    s.rect((x - 220 * sc, base - 60 * sc, x + 220 * sc, base), fill=col)
    for i in range(12):
        cx = x - 205 * sc + i * 37 * sc
        s.rect((cx - 6 * sc, base - 60 * sc, cx + 6 * sc, base), fill=dark(col, 0.1))
    s.rect((x - 90 * sc, base - 130 * sc, x + 90 * sc, base - 58 * sc), fill=col)
    dome(s, x, base - 128 * sc, 96 * sc, domec, finial=(230, 200, 100), h=1.1)
    s.rect((x - 12 * sc, base - 250 * sc, x + 12 * sc, base - 228 * sc), fill=col)


def parliament(s, x, base=B, sc=1.0, col=(230, 220, 200), roof=(200, 80, 60)):
    s.rect((x - 260 * sc, base - 90 * sc, x + 260 * sc, base), fill=col)
    for i in range(14):
        cx = x - 245 * sc + i * 37.5 * sc
        s.rrect((cx - 7 * sc, base - 75 * sc, cx + 7 * sc, base - 20 * sc), 6 * sc, fill=dark(col, 0.25))
    for dx in range(-240, 260, 60):
        s.poly([(x + (dx - 8) * sc, base - 90 * sc), (x + dx * sc, base - 130 * sc), (x + (dx + 8) * sc, base - 90 * sc)],
               fill=col)
    s.rect((x - 50 * sc, base - 150 * sc, x + 50 * sc, base - 88 * sc), fill=col)
    dome(s, x, base - 148 * sc, 60 * sc, roof, finial=None, h=1.2)
    s.poly([(x - 10 * sc, base - 220 * sc), (x, base - 270 * sc), (x + 10 * sc, base - 220 * sc)], fill=roof)


def clock_tower(s, x, base=B, h=300, col=(200, 180, 150), roof=(90, 100, 110), face=(250, 245, 230)):
    s.rect((x - 30, base - h * 0.8, x + 30, base), fill=col)
    s.circ((x, base - h * 0.68), 20, fill=face)
    s.line([(x, base - h * 0.68), (x, base - h * 0.68 - 14)], fill=(40, 40, 40), width=3)
    s.poly([(x - 36, base - h * 0.8), (x, base - h), (x + 36, base - h * 0.8)], fill=roof)


def statue_arms(s, x, top, sc=1.0, col=(235, 235, 230)):
    s.rect((x - 9 * sc, top + 30 * sc, x + 9 * sc, top + 120 * sc), fill=col)
    s.rect((x - 70 * sc, top + 34 * sc, x + 70 * sc, top + 46 * sc), fill=col)
    s.circ((x, top + 18 * sc), 14 * sc, fill=col)
    s.poly([(x - 16 * sc, top + 120 * sc), (x + 16 * sc, top + 120 * sc), (x + 22 * sc, top + 180 * sc),
            (x - 22 * sc, top + 180 * sc)], fill=col)


def chalet(s, x, base=B, sc=1.0, wood=(150, 95, 55), roof=(90, 60, 45), wall=(240, 236, 226)):
    s.rect((x - 70 * sc, base - 40 * sc, x + 70 * sc, base), fill=wall)
    s.rect((x - 70 * sc, base - 100 * sc, x + 70 * sc, base - 40 * sc), fill=wood)
    s.poly([(x - 100 * sc, base - 96 * sc), (x, base - 160 * sc), (x + 100 * sc, base - 96 * sc)], fill=roof)
    s.rect((x - 76 * sc, base - 54 * sc, x + 76 * sc, base - 46 * sc), fill=dark(wood, 0.3))
    for dx in (-40, 0, 40):
        s.rect((x + (dx - 10) * sc, base - 88 * sc, x + (dx + 10) * sc, base - 64 * sc), fill=(255, 240, 200))
        s.rect((x + (dx - 14) * sc, base - 64 * sc, x + (dx + 14) * sc, base - 58 * sc), fill=(210, 60, 60))


def cabin(s, x, base=B, sc=1.0, wall=(170, 40, 35), roof=(60, 60, 60), trim=(250, 250, 250)):
    s.rect((x - 60 * sc, base - 60 * sc, x + 60 * sc, base), fill=wall)
    s.poly([(x - 72 * sc, base - 58 * sc), (x, base - 110 * sc), (x + 72 * sc, base - 58 * sc)], fill=roof)
    s.rect((x - 36 * sc, base - 44 * sc, x - 14 * sc, base - 22 * sc), fill=trim)
    s.rect((x + 14 * sc, base - 44 * sc, x + 36 * sc, base - 22 * sc), fill=trim)
    s.rect((x - 8 * sc, base - 40 * sc, x + 8 * sc, base), fill=dark(wall, 0.4))


def fale(s, x, base=B, sc=1.0, roof=(190, 150, 90), post=(120, 80, 50)):
    for dx in (-50, -20, 20, 50):
        s.rect((x + dx * sc - 4, base - 50 * sc, x + dx * sc + 4, base), fill=post)
    s.chord((x - 80 * sc, base - 110 * sc, x + 80 * sc, base - 10 * sc), 180, 360, fill=roof)


def balloon(s, x, y, sc=1.0, col=(220, 80, 60)):
    s.ell((x - 30 * sc, y - 40 * sc, x + 30 * sc, y + 30 * sc), fill=col)
    s.line([(x - 12 * sc, y + 26 * sc), (x - 8 * sc, y + 46 * sc)], fill=(80, 60, 40), width=2)
    s.line([(x + 12 * sc, y + 26 * sc), (x + 8 * sc, y + 46 * sc)], fill=(80, 60, 40), width=2)
    s.rect((x - 9 * sc, y + 44 * sc, x + 9 * sc, y + 56 * sc), fill=(120, 80, 50))


def table_mountain(s, x0, x1, top, col=(110, 120, 110), shade=(90, 100, 92), cloud_col=(255, 255, 255)):
    flat_mountain(s, x0, x1, top, col, shade)
    s.rrect((x0 + 110, top - 14, x1 - 110, top + 10), 12, fill=cloud_col)


def rock_church(s, x, base=B, sc=1.0, col=(170, 100, 80), pit=(120, 70, 55)):
    s.rect((x - 120 * sc, base - 20 * sc, x + 120 * sc, base), fill=pit)
    s.rect((x - 80 * sc, base - 110 * sc, x + 80 * sc, base - 10 * sc), fill=col)
    s.rect((x - 12 * sc, base - 100 * sc, x + 12 * sc, base - 40 * sc), fill=pit)
    s.rect((x - 34 * sc, base - 82 * sc, x + 34 * sc, base - 66 * sc), fill=pit)


def citadel(s, x, base=B, sc=1.0, col=(150, 120, 100), hill=(70, 120, 70)):
    s.poly([(x - 260 * sc, base), (x - 60 * sc, base - 160 * sc), (x + 80 * sc, base - 170 * sc), (x + 280 * sc, base)],
           fill=hill)
    s.poly([(x - 90 * sc, base - 150 * sc), (x - 70 * sc, base - 260 * sc), (x + 60 * sc, base - 270 * sc),
            (x + 110 * sc, base - 160 * sc)], fill=col)
    s.rect((x - 50 * sc, base - 240 * sc, x + 40 * sc, base - 228 * sc), fill=dark(col, 0.2))


def wtc_bahrain(s, x, base=B, h=360, col=(200, 210, 220)):
    for dx in (-60, 60):
        s.poly([(x + dx - 40 * (1 if dx < 0 else -1), base), (x + dx, base - h), (x + dx + 30 * (1 if dx < 0 else -1),
                                                                                  base)], fill=col)
    for f in (0.3, 0.5, 0.7):
        y = base - h * f
        s.rect((x - 40, y - 8, x + 40, y + 8), fill=dark(col, 0.2))
        s.circ((x, y), 18, fill=(250, 250, 250))


def doha_tower(s, x, base=B, h=380, col=(160, 180, 200)):
    s.rrect((x - 34, base - h, x + 34, base), 34, fill=col)
    for i in range(10):
        y = base - h + 30 + i * (h - 40) / 10
        s.line([(x - 30, y), (x + 30, y + 8)], fill=light(col, 0.3), width=3)


def dhow(s, x, y, sc=1.0):
    s.poly([(x - 80 * sc, y - 26 * sc), (x + 90 * sc, y - 34 * sc), (x + 56 * sc, y), (x - 60 * sc, y)],
           fill=(130, 85, 50))
    s.line([(x, y - 26 * sc), (x - 10 * sc, y - 150 * sc)], fill=(80, 55, 35), width=4)
    s.poly([(x - 10 * sc, y - 150 * sc), (x + 80 * sc, y - 60 * sc), (x - 4 * sc, y - 40 * sc)], fill=(245, 238, 220))

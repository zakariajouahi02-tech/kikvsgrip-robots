"""Bonhommes a chandail et accessoires du style « histoire qui se retourne » (Red Kop)."""
import math

import cairocffi as cairo
import numpy as np

import anim as A

SS = A.SS
W, H = A.W, A.H
rgb = A.rgb
INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, NAVY, ICE = A.INK, A.WHITE, A.GOLD, A.RED, A.GREEN, A.CYAN, A.PINK, A.NAVY, A.ICE
SH_RED, SH_YEL, SH_BLUE, SH_PURP, SH_GREEN, SH_GREY = (rgb("#e8333f"), rgb("#ffc93a"), rgb("#3f8de0"),
                                                       rgb("#9b5de5"), rgb("#2bb673"), rgb("#5b6478"))
WOOD, WOOD_L = rgb("#8a5a35"), rgb("#c48a52")
FLOOR = 1300
SEG = []

POSES = {
    "sitpoint": dict(arms=[((-55, -205), (-75, -150)), ((90, -280), (175, -330))],
                     legs=[((75, -150), (85, -15)), ((95, -140), (115, -10))], tilt=-8),
    "sit": dict(arms=[((-55, -205), (-70, -150)), ((55, -205), (85, -160))],
                legs=[((75, -150), (85, -15)), ((95, -140), (115, -10))], tilt=-6),
    "sitdrink": dict(arms=[((-55, -205), (-70, -150)), ((70, -210), (60, -290))],
                     legs=[((75, -150), (85, -15)), ((95, -140), (115, -10))], tilt=-6),
    "dig": dict(arms=[((45, -215), (100, -165)), ((65, -245), (110, -215))],
                legs=[((-25, -75), (-45, 0)), ((40, -80), (55, 0))], tilt=10),
    "shiver": dict(arms=[((45, -215), (-25, -240)), ((-45, -215), (25, -245))],
                   legs=[((-14, -75), (-20, 0)), ((14, -75), (20, 0))], tilt=0),
    "knock": dict(arms=[((-50, -200), (-60, -140)), ((85, -265), (140, -320))],
                  legs=[((-25, -75), (-35, 0)), ((25, -75), (35, 0))], tilt=-4),
    "shrug": dict(arms=[((-80, -225), (-115, -290)), ((80, -225), (115, -290))],
                  legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=0),
    "laugh": dict(arms=[((-62, -212), (-12, -185)), ((62, -212), (12, -185))],
                  legs=[((-35, -75), (-55, 0)), ((35, -75), (55, 0))], tilt=-10),
    "present": dict(arms=[((-50, -200), (-60, -140)), ((95, -250), (180, -260))],
                    legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=-3),
    "dance": dict(arms=[((-75, -300), (-60, -390)), ((80, -240), (150, -230))],
                  legs=[((-35, -75), (-70, -10)), ((30, -75), (40, 0))], tilt=8),
    "kneel": dict(arms=[((-45, -200), (-40, -120)), ((50, -200), (75, -115))],
                  legs=[((-25, -75), (-95, -68)), ((25, -75), (-45, -70))], tilt=14),
    "fridge": dict(arms=[((-50, -200), (-55, -140)), ((90, -235), (165, -225))],
                   legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=4),
}


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def ease(x):
    return A.eout(x)


def person(c, x, y, mood="neutral", pose="neutral", shirt=SH_RED, s=1.0, flip=False, t=0.0, night=False,
           shades=False, tie=False, sweat=False, girl=False):
    base = POSES.get(pose) or A.EXTRA.get(pose) or SS.POSES.get(pose) or SS.POSES["neutral"]
    arms = [list(a) for a in base["arms"]]
    legs = [list(l) for l in base["legs"]]
    tilt = base["tilt"]
    if pose == "walk":
        ph = math.sin(t * 7)
        legs = [[(-12 + 22 * ph, -75), (-20 + 48 * ph, 0)], [(12 - 22 * ph, -75), (20 - 48 * ph, 0)]]
        arms = [[(-45 - 15 * ph, -205), (-48 - 40 * ph, -145)], [(45 + 15 * ph, -205), (48 + 40 * ph, -145)]]
    if pose == "wave":
        arms[1] = [(75, -300), (112 + 28 * math.sin(t * 10), -405)]
    if pose == "dig":
        d = 22 * math.sin(t * 5)
        arms = [[(e[0], e[1] + d * 0.5), (h[0], h[1] + d)] for (e, h) in arms]
    if pose == "laugh":
        tilt += 6 * math.sin(t * 14)
    if pose == "dance":
        tilt = 8 * math.sin(t * 6)
    if pose == "shiver":
        x += 3 * s * math.sin(t * 55)
    sitting = pose in ("sitpoint", "sit", "sitdrink")
    bob = 0 if sitting else 4 * s * math.sin(t * 3.2)
    fx = -1 if flip else 1
    T = lambda p: (x + fx * p[0] * s, y + p[1] * s + (bob if p[1] < -100 else 0))  # noqa: E731

    def limb(pts, sleeve=None):
        if night:
            SS.line(c, pts, 22 * s, INK)
            SS.line(c, pts, 12 * s, WHITE)
        else:
            SS.line(c, pts, 20 * s, INK)
        if sleeve:
            SS.line(c, pts[:2], (10 if not night else 9) * s, sleeve)

    HAIR = rgb("#1b1b2b")
    R0 = 76 * s
    if girl:  # cheveux longs derriere la tete et les epaules
        hx0, hy0 = T((0, -365))
        c.save()
        c.translate(hx0, hy0 + R0 * 0.55)
        c.scale(1.0, 1.35)
        SS.circle(c, 0, 0, R0 * 1.12, fill=HAIR)
        c.restore()
    for (k, f) in legs:
        limb([T(SS.HIP), T(k), T(f)])
    c.move_to(*T((-50, -292)))
    c.line_to(*T((50, -292)))
    if girl:  # robe evasee
        c.line_to(*T((88, -95)))
        c.line_to(*T((-88, -95)))
    else:
        c.line_to(*T((58, -138)))
        c.line_to(*T((-58, -138)))
    c.close_path()
    A.fill_stroke(c, shirt, INK, 7 * s)
    if tie:
        c.move_to(*T((-12, -290)))
        c.line_to(*T((12, -290)))
        c.line_to(*T((8, -175)))
        c.line_to(*T((0, -160)))
        c.line_to(*T((-8, -175)))
        c.close_path()
        A.fill_stroke(c, RED, INK, 4 * s)
    for (e, h) in arms:
        limb([T(SS.SHOULDER), T(e), T(h)], sleeve=shirt)
        SS.circle(c, *T(h), 11 * s, fill=WHITE, stroke=INK, width=5 * s)
    R = 76 * s
    hx, hy = T((0, -365))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(fx * tilt))
    SS.circle(c, 0, 0, R, fill=WHITE, stroke=INK, width=10 * s)
    SS.face(c, 0, 0, R, mood if mood in ("neutral", "happy", "shock", "think", "sad") else "neutral",
            INK, WHITE, PINK, eye="big")
    if girl:  # frange
        c.move_to(-R * 1.02, -R * 0.05)
        c.arc(0, 0, R * 1.02, math.pi * 1.0, math.pi * 2.0)
        c.curve_to(R * 0.6, -R * 0.55, -R * 0.2, -R * 0.75, -R * 1.02, -R * 0.05)
        c.close_path()
        c.set_source_rgba(*HAIR)
        c.fill()
    if shades:
        ex, ey = R * 0.36, -R * 0.08
        for sx in (-1, 1):
            A.rrect(c, sx * ex - 30 * s, ey - 20 * s, 60 * s, 40 * s, 12 * s)
            A.fill_stroke(c, INK, INK, 3)
        SS.line(c, [(-ex + 28 * s, ey - 6 * s), (ex - 28 * s, ey - 6 * s)], 6 * s, INK)
    if sweat:
        for k, (dx, dy) in enumerate(((R * 0.85, -R * 0.4), (-R * 0.9, -R * 0.1))):
            yy = dy + (t * 90 + k * 40) % 60
            c.move_to(dx, yy - 18 * s)
            c.curve_to(dx + 12 * s, yy, dx + 10 * s, yy + 14 * s, dx, yy + 14 * s)
            c.curve_to(dx - 10 * s, yy + 14 * s, dx - 12 * s, yy, dx, yy - 18 * s)
            A.fill_stroke(c, rgb("#8fd3ff"), INK, 3)
    c.restore()
    return {"rh": T(arms[1][1]), "lh": T(arms[0][1]), "head": (hx, hy), "R": R}


# ---------------------------------------------------------------- textes
def tag(c, x, y, label, lt, delay, col=INK, bg=WHITE, size=50, rot=0):
    with A.Pop(c, x, y, lt, delay, rot=rot) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(size)
            w = c.text_extents(label)[4] + 54
            A.rrect(c, x - w / 2, y - size * 0.78, w, size * 1.56, 20)
            A.fill_stroke(c, bg, INK, 7)
            A.txt(c, label, x, y - 2, size, col, None)


def big(c, s, x, y, size, col, lt, delay, ow=10):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            A.txt(c, s, x, y, size, col, INK, ow)


def say(c, x, y, lines, lt, delay, size=54, tail=(-1, 1), col=INK):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(size)
            w = max(c.text_extents(l)[4] for l in lines) + 90
            h = size * 1.25 * len(lines) + 60
            A.bubble(c, x, y, w, h, tail=tail)
            for i, l in enumerate(lines):
                A.txt(c, l, x, y + (i - (len(lines) - 1) / 2) * size * 1.25, size, col, None)


def qmark(c, x, y, lt, delay, t, col=PINK, size=230):
    if lt > delay - 0.05:
        with A.Pop(c, x, y, lt, delay) as ok:
            if ok:
                A.txt(c, "?", x, y + 8 * math.sin(t * 5), size, col, INK, 12)


# ---------------------------------------------------------------- objets du jardin
def lawn_chair(c, x, y):
    for wdt, col in ((16, INK), (8, rgb("#4aa3df"))):
        SS.line(c, [(x - 120, y), (x - 60, y - 120), (x + 90, y - 110), (x + 130, y)], wdt, col)
        SS.line(c, [(x - 60, y - 120), (x - 110, y - 260)], wdt, col)


def shovel(c, hand, t, k=1.0):
    hx, hy = hand
    tx, ty = hx + 40 * k, hy - 110
    bx, by = hx - 40 * k, hy + 170
    SS.line(c, [(tx, ty), (bx, by)], 14, INK)
    SS.line(c, [(tx, ty), (bx, by)], 7, rgb("#9a6a3a"))
    c.move_to(bx - 26, by - 6)
    c.line_to(bx + 24, by + 4)
    c.line_to(bx + 10, by + 62)
    c.line_to(bx - 30, by + 52)
    c.close_path()
    A.fill_stroke(c, rgb("#b8c2cc"), INK, 5)


def sprout(c, x, y, k, kind):
    if k <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    if kind == "corn":
        SS.line(c, [(0, 0), (0, -120)], 9, rgb("#3f9e3a"))
        for sx in (-1, 1):
            SS.line(c, [(0, -40), (sx * 40, -90)], 8, rgb("#3f9e3a"))
        SS.ellipse(c, 14, -95, 13, 30, fill=GOLD, stroke=INK, width=3)
    elif kind == "bean":
        SS.line(c, [(0, 0), (0, -130)], 6, WOOD)
        for k2 in range(4):
            SS.ellipse(c, (-1) ** k2 * 16, -25 - k2 * 28, 14, 9, fill=rgb("#3f9e3a"), stroke=INK, width=3)
    else:
        for dx, dy in ((-16, -10), (16, -10), (0, -30)):
            SS.circle(c, dx, dy, 17, fill=rgb("#3f9e3a"), stroke=INK, width=3)
    c.restore()


def garden_rows(c, x0=570, y0=1120, n=3, grow=1.0, t=0.0):
    kinds = ("corn", "bean", "potato")
    for i in range(n):
        y = y0 + i * 100
        A.rrect(c, x0, y, 450, 46, 20)
        A.fill_stroke(c, WOOD, INK, 4)
        for k in range(5):
            g = ease(grow * 5 - (i * 5 + k) * 0.32)
            sprout(c, x0 + 45 + k * 90, y + 14, g, kinds[i])


def jar(c, x, y, col, s=1.0):
    A.rrect(c, x - 22 * s, y - 52 * s, 44 * s, 52 * s, 10 * s)
    A.fill_stroke(c, col, INK, 4 * s)
    A.rrect(c, x - 18 * s, y - 64 * s, 36 * s, 14 * s, 4 * s)
    A.fill_stroke(c, GOLD, INK, 3 * s)
    SS.line(c, [(x - 10 * s, y - 42 * s), (x - 10 * s, y - 14 * s)], 4 * s, (1, 1, 1, 0.6))


def shelves(c, x, y, w, h, fill, glow=False):
    """(x, y) = coin haut gauche."""
    if glow:
        for r, a in ((1.25, 0.10), (1.1, 0.16)):
            A.rrect(c, x - w * (r - 1) / 2, y - h * (r - 1) / 2, w * r, h * r, 30)
            c.set_source_rgba(1, 0.85, 0.4, a)
            c.fill()
    A.rrect(c, x, y, w, h, 12)
    A.fill_stroke(c, rgb("#e9d3b0"), INK, 7)
    cols = (rgb("#ff8c42"), rgb("#3f9e3a"), rgb("#e8333f"), GOLD)
    rows = 3
    per = int((w - 30) // 58)
    n = 0
    tot = rows * per
    for r in range(rows):
        yy = y + (r + 1) * h / rows
        c.rectangle(x + 6, yy - 10, w - 12, 12)
        A.fill_stroke(c, WOOD_L, INK, 4)
        for k in range(per):
            if n < fill * tot:
                jar(c, x + 40 + k * 58, yy - 10, cols[(r + k) % 4], 1.0)
            n += 1


def speaker(c, x, y, t, s=1.0):
    A.rrect(c, x - 70 * s, y - 200 * s, 140 * s, 200 * s, 16 * s)
    A.fill_stroke(c, INK, INK, 5)
    pul = 1 + 0.08 * max(0, math.sin(t * 12))
    SS.circle(c, x, y - 70 * s, 44 * s * pul, fill=rgb("#3a3f55"), stroke=CYAN, width=5)
    SS.circle(c, x, y - 155 * s, 22 * s * pul, fill=rgb("#3a3f55"), stroke=CYAN, width=4)
    for k in range(3):
        p = (t * 0.8 + k / 3) % 1
        nx, ny = x + 90 * s + 60 * p * (1 if k % 2 else -0.4), y - 220 * s - 160 * p
        note(c, nx, ny, 1.0 * s, (PINK[0], PINK[1], PINK[2], 1 - p))


def note(c, x, y, s, col):
    a = col[3] if len(col) > 3 else 1
    SS.ellipse(c, x, y, 16 * s, 12 * s, fill=col, stroke=(INK[0], INK[1], INK[2], a), width=4 * s, rot=-20)
    SS.line(c, [(x + 14 * s, y - 4 * s), (x + 14 * s, y - 62 * s)], 6 * s, (INK[0], INK[1], INK[2], a))
    SS.line(c, [(x + 14 * s, y - 62 * s), (x + 36 * s, y - 44 * s)], 6 * s, (INK[0], INK[1], INK[2], a))


def star(c, x, y, r, col):
    c.move_to(x, y - r)
    for k in range(1, 10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path()
    A.fill_stroke(c, col, (INK[0], INK[1], INK[2], col[3] if len(col) > 3 else 1), 4)


def snow(c, t, n=70, seed=4, alpha=1.0):
    rs = np.random.RandomState(seed)
    for i in range(n):
        x0, sp, r = rs.uniform(0, W), rs.uniform(60, 140), rs.uniform(4, 9)
        y = (rs.uniform(0, H) + t * sp) % (H - 300) + 300
        x = x0 + 18 * math.sin(t * 1.5 + i)
        SS.circle(c, x, y, r, fill=(1, 1, 1, 0.9 * alpha))


def leaves(c, t, n=10, seed=7):
    rs = np.random.RandomState(seed)
    for i in range(n):
        x0, sp = rs.uniform(80, 1000), rs.uniform(60, 110)
        y = (rs.uniform(0, 900) + t * sp) % 900 + 500
        x = x0 + 40 * math.sin(t * 2 + i)
        c.save()
        c.translate(x, y)
        c.rotate(t * 2 + i)
        SS.ellipse(c, 0, 0, 16, 9, fill=rgb("#ff8c42") if i % 2 else rgb("#e8333f"), stroke=INK, width=3)
        c.restore()


def fridge(c, x, y, open_k, t):
    """(x, y) = bas gauche du frigo, 260 x 520."""
    w, h = 260, 520
    A.rrect(c, x, y - h, w, h, 22)
    A.fill_stroke(c, rgb("#dfe7ee"), INK, 8)
    if open_k > 0:
        A.rrect(c, x + 14, y - h + 14, w - 28, h - 28, 14)
        g = cairo.RadialGradient(x + w / 2, y - h + 60, 10, x + w / 2, y - h + 60, 320)
        g.add_color_stop_rgba(0, 1, 0.98, 0.85, 1)
        g.add_color_stop_rgba(1, 0.78, 0.82, 0.86, 1)
        c.set_source(g)
        c.fill()
        for k in range(1, 4):
            SS.line(c, [(x + 20, y - h + k * 125), (x + w - 20, y - h + k * 125)], 5, (0.5, 0.55, 0.6, 1))
        SS.circle(c, x + w / 2, y - h + 34, 10, fill=rgb("#fff3a8"))
        # toile d'araignee dans le coin
        cx, cy = x + w - 16, y - h + 16
        for a in range(4):
            SS.line(c, [(cx, cy), (cx - 70 * math.cos(a * 0.5), cy + 70 * math.sin(a * 0.5))], 2, (0.3, 0.3, 0.3, 0.7))
        for r in (25, 45, 65):
            c.arc(cx, cy, r, math.pi / 2, math.pi)
            c.set_source_rgba(0.3, 0.3, 0.3, 0.6)
            c.set_line_width(2)
            c.stroke()
    dw = w * (1 - 1.3 * open_k) if open_k < 0.75 else -w * 0.25 * (open_k - 0.75) / 0.25 - w * 0.05
    if open_k <= 0.001:
        SS.line(c, [(x + 6, y - h * 0.62), (x + w - 6, y - h * 0.62)], 6, INK)
        SS.line(c, [(x + w - 40, y - h * 0.9), (x + w - 40, y - h * 0.7)], 10, rgb("#8a93ad"))
    else:
        ww = max(30, w * (1 - open_k)) if open_k < 0.95 else 30
        c.move_to(x, y - h)
        c.line_to(x - ww * 0.9, y - h - 20)
        c.line_to(x - ww * 0.9, y + 20)
        c.line_to(x, y)
        c.close_path()
        A.fill_stroke(c, rgb("#c9d3dc"), INK, 7)
    return dw


def door(c, x, y, w, h, open_k, warm=True, fill=True):
    """(x, y) = bas gauche de la porte."""
    if open_k > 0 and fill:
        A.rrect(c, x, y - h, w, h, 8)
        if warm:
            g = cairo.LinearGradient(0, y - h, 0, y)
            g.add_color_stop_rgba(0, 1, 0.86, 0.5, 1)
            g.add_color_stop_rgba(1, 1, 0.7, 0.35, 1)
            c.set_source(g)
        else:
            c.set_source_rgba(0.1, 0.1, 0.15, 1)
        c.fill()
    ww = w * (1 - open_k)
    if ww > 4:
        A.rrect(c, x, y - h, ww, h, 8)
        A.fill_stroke(c, rgb("#7a3e22"), INK, 7)
        if open_k < 0.2:
            SS.circle(c, x + ww - 30, y - h / 2, 10, fill=GOLD, stroke=INK, width=3)
    c.rectangle(x - 14, y - h - 14, w + 28, h + 14)
    c.set_line_width(14)
    c.set_source_rgba(*INK)
    c.stroke()


# ---------------------------------------------------------------- fonds (BGR, sans les persos)
def _bgr(surf):
    surf.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    return arr[:, :, :3].copy()


def _cloud(c, x, y, s):
    for dx, dy, r in ((0, 0, 50), (55, -20, 60), (115, 0, 48), (60, 18, 52)):
        SS.circle(c, x + dx * s, y + dy * s, r * s, fill=rgb("#ffffff"))


def bg_garden(dusk=0.0, winter=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1000)
    if winter:
        g.add_color_stop_rgba(0, *rgb("#9aa7b8"))
        g.add_color_stop_rgba(1, *rgb("#dfe5ec"))
    elif dusk:
        g.add_color_stop_rgba(0, *rgb("#6f7fd1"))
        g.add_color_stop_rgba(1, *rgb("#ffb38a"))
    else:
        g.add_color_stop_rgba(0, *rgb("#7fc8f8"))
        g.add_color_stop_rgba(1, *rgb("#d9f1ff"))
    c.set_source(g)
    c.paint()
    if not winter:
        SS.circle(c, 880, 600, 70, fill=rgb("#fff3a8") if not dusk else rgb("#ffcf7a"))
        for x, y, sc in ((90, 560, 1.0), (560, 650, 0.8)):
            _cloud(c, x, y, sc)
    ground = rgb("#f4f7fb") if winter else (rgb("#a3b86a") if dusk else rgb("#8bc86a"))
    ground2 = rgb("#e6ecf3") if winter else (rgb("#86a052") if dusk else rgb("#6fae4f"))
    c.set_source_rgba(*ground)
    c.move_to(0, 960)
    c.curve_to(300, 880, 700, 1000, W, 900)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.fill()
    c.set_source_rgba(*ground2)
    c.rectangle(0, 1060, W, H - 1060)
    c.fill()
    for x in range(20, W, 90):
        A.rrect(c, x, 960, 26, 150, 6)
        A.fill_stroke(c, rgb("#b07a45"), INK, 4)
        if winter:
            SS.ellipse(c, x + 13, 958, 20, 9, fill=WHITE)
    for y in (990, 1060):
        c.rectangle(0, y, W, 18)
        A.fill_stroke(c, WOOD_L, INK, 4)
    return _bgr(s)


def bg_kitchen():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb("#3b3f5c"))
    g.add_color_stop_rgba(1, *rgb("#5a5f7d"))
    c.set_source(g)
    c.paint()
    c.set_source_rgba(*rgb("#4a3a33"))
    c.rectangle(0, 1300, W, H - 1300)
    c.fill()
    A.rrect(c, 80, 560, 220, 300, 12)
    A.fill_stroke(c, rgb("#1d2a5c"), INK, 10)
    SS.circle(c, 230, 630, 30, fill=rgb("#f4f1d0"))
    for k in range(8):
        SS.circle(c, 110 + k * 25, 600 + (k * 37) % 220, 3, fill=WHITE)
    return _bgr(s)


def bg_house_night():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb("#1b2347"))
    g.add_color_stop_rgba(1, *rgb("#3b4a7a"))
    c.set_source(g)
    c.paint()
    c.set_source_rgba(*rgb("#b5875f"))
    c.rectangle(420, 480, 660, 840)
    c.fill()
    for y in range(500, 1320, 44):
        c.rectangle(420, y, 660, 3)
    c.set_source_rgba(0, 0, 0, 0.15)
    c.fill()
    A.rrect(c, 860, 640, 160, 200, 10)
    A.fill_stroke(c, rgb("#ffd27a"), INK, 8)
    SS.line(c, [(940, 640), (940, 840)], 6, INK)
    c.set_source_rgba(*rgb("#f4f7fb"))
    c.rectangle(0, 1300, W, H - 1300)
    c.fill()
    for k in range(40):
        SS.circle(c, (k * 211) % W, 520 + (k * 97) % 300 if (k * 211) % W < 420 else 300, 3, fill=(1, 1, 1, 0.8))
    return _bgr(s)

"""Scenes de « The Seed » (identite adulte) : la graine qui fait ses racines en silence."""
import math

import numpy as np

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, ell, rr, circle, text, rgb, P, ACC

SEG = []
GY = 1090
S = 0.8
SEED = (540, GY + 55)


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


_BG = {}


def fond_scene(sid):
    return D.bg_outdoor(GY, moon=(880, 560), under=True)


# ---------------------------------------------------------------- racines
def _gen():
    rs = np.random.RandomState(11)
    out = []

    def grow(x, y, ang, ln, depth):
        if depth > 6 or ln < 12:
            return
        x1, y1 = x + ln * math.cos(ang), y + ln * math.sin(ang)
        if y1 > GY + 285:
            k = (GY + 285 - y) / max(1e-3, y1 - y)
            x1, y1 = x + (x1 - x) * k, GY + 285
        x1 = max(120, min(960, x1))
        out.append((x, y, x1, y1, depth))
        n = 2 if depth < 5 else 1
        for i in range(n):
            grow(x1, y1, ang + rs.uniform(-0.6, 0.6) + (0.35 if i else -0.35), ln * rs.uniform(0.62, 0.8), depth + 1)

    for a in (math.pi / 2, math.pi / 2 - 0.75, math.pi / 2 + 0.75, math.pi / 2 - 1.25, math.pi / 2 + 1.25):
        grow(SEED[0], SEED[1], a, 110 if abs(a - math.pi / 2) < 0.1 else 95, 0)
    return out


ROOTS = _gen()


def roots(c, g, glow=1.0):
    lvl = g * 7.0
    if lvl <= 0:
        return
    for (x0, y0, x1, y1, d) in ROOTS:
        if d > lvl:
            continue
        k = min(1.0, lvl - d)
        xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
        w = max(2.5, 10 - 1.3 * d)
        line(c, [(x0, y0), (xe, ye)], w + 8, ACC[:3] + (0.12 * glow,))
        line(c, [(x0, y0), (xe, ye)], w, ACC[:3] + (0.9,))


def seed(c, lt=99, delay=0.0):
    k = ease((lt - delay) / 0.4)
    if k <= 0:
        return
    circle(c, SEED[0], SEED[1], 40 * k, ACC[:3] + (0.18,))
    ell(c, SEED[0], SEED[1], 15 * k, 10 * k, ACC, 0.4)


def houses(c, x0=60):
    for x, h in ((x0 + 40, 170), (x0 + 180, 140)):
        rr(c, x - 60, GY - h, 120, h, 4, P["prop"])
        c.move_to(x - 74, GY - h + 4)
        c.line_to(x, GY - h - 70)
        c.line_to(x + 74, GY - h + 4)
        c.close_path()
        c.set_source_rgba(*P["prop2"])
        c.fill()
        rr(c, x - 18, GY - h + 50, 36, 40, 4, rgb("#F4E3B5"))


def tree(c, h, t=0.0):
    if h <= 0:
        return
    top = GY - h
    w0, w1 = 14 + 26 * min(1, h / 500), 6 + 12 * min(1, h / 500)
    c.move_to(SEED[0] - w0, GY)
    c.curve_to(SEED[0] - w0 * 0.6, GY - h * 0.5, SEED[0] - w1, top + 40, SEED[0] - w1 * 0.5, top)
    c.line_to(SEED[0] + w1 * 0.5, top)
    c.curve_to(SEED[0] + w1, top + 40, SEED[0] + w0 * 0.6, GY - h * 0.5, SEED[0] + w0, GY)
    c.close_path()
    c.set_source_rgba(*P["body"])
    c.fill()
    r = 40 + 190 * min(1, h / 560)
    rs = np.random.RandomState(3)
    pts = [(rs.uniform(-1, 1), rs.uniform(-0.6, 0.5)) for _ in range(9)]
    for i, (dx, dy) in enumerate(pts):
        sw = 4 * math.sin(t * 1.2 + i)
        circle(c, SEED[0] + dx * r * 0.85 + sw, top + 120 + dy * r * 0.7, r * (0.55 + 0.1 * (i % 3)),
               (rgb("#C4C4C4") if i % 2 else rgb("#B2B2B2")) if D.LINE else (rgb("#2B3038") if i % 2 else rgb("#363C46")))
    for i in range(14):
        dx, dy = rs.uniform(-1, 1), rs.uniform(-0.8, 0.4)
        circle(c, SEED[0] + dx * r, top + 120 + dy * r * 0.8, 7, ACC[:3] + (0.85,))


def can(c, hand, tilt=0.5):
    c.save()
    c.translate(*hand)
    c.rotate(tilt)
    rr(c, -10, -18, 70, 50, 8, P["prop"])
    line(c, [(56, -6), (100, -30)], 8, P["prop"])
    c.restore()
    tip = (hand[0] + 100 * math.cos(tilt) + 30 * math.sin(tilt), hand[1] + 100 * math.sin(tilt) - 30 * math.cos(tilt))
    return tip


def drops(c, tip, t, x_to=SEED[0]):
    for i in range(6):
        ph = (t * 1.6 + i / 6) % 1
        x = tip[0] + (x_to - tip[0]) * ph * 0.4
        y = tip[1] + (GY - tip[1]) * ph
        ell(c, x, y, 4, 7, ACC[:3] + (0.8,))


def lantern(c, hand):
    line(c, [hand, (hand[0], hand[1] + 26)], 3, P["propline"])
    circle(c, hand[0], hand[1] + 50, 46, P["gold"][:3] + (0.18,))
    rr(c, hand[0] - 15, hand[1] + 26, 30, 44, 6, P["gold"])


def him(c, x, p, flip=False, lab=True):
    h = fig(c, x, GY, p, hero=True, s=S, flip=flip)
    if lab:
        label(c, h["head"][0], h["head"][1] - 66, "HIM", hero=True, size=26)
    return h


def her(c, x, p, flip=True, lab=True):
    h = fig(c, x, GY, p, hero=True, s=S, flip=flip, dress=True, hair=True)
    if lab:
        label(c, h["head"][0], h["head"][1] - 66, "HER", hero=True, size=26)
    return h


def neighbors(c, t, p=None, lab=True, x0=150):
    out = []
    for i, x in enumerate((x0, x0 + 120)):
        q = p if p is not None else D.laugh(t + i * 0.3)
        out.append(fig(c, x, GY, q, s=0.72, flip=False))
    if lab:
        label(c, x0 + 60, out[0]["head"][1] - 70, "NEIGHBORS", size=24)
    return out


def year(c, n, lt, delay=0.1):
    tagbox(c, 900, 495, f"YEAR {n}", lt, delay, size=40)


def under_label(c, lt, delay, s="NOBODY SEES THIS"):
    tagbox(c, 820, GY + 240, s, lt, delay, size=28)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    houses(c)
    seed(c, lt, 0.8)
    him(c, 400, D.CROUCH)
    if lt > seg(1, 3.2):
        neighbors(c, t)
        bubble(c, 250, 560, ["Nothing grows", "here!"], lt, seg(1, 3.2) + 0.2, tail=-1, size=36)


def s_water(c, lt, t):
    houses(c)
    roots(c, 0.06 * ease(lt / 4))
    seed(c)
    h = him(c, 410, D.WATER)
    tip = can(c, h["hand2"])
    drops(c, tip, t)
    if lt > seg(1, 2.15):
        k = ease((lt - seg(1, 2.15)) / 1.0)
        s_ = her(c, 900 - 150 * k, D.LANTERN if k >= 1 else D.walk(t * 6), flip=True)
        lantern(c, s_["hand2"])


def s_year1(c, lt, t):
    houses(c)
    roots(c, 0.1 + 0.12 * ease(lt / 3))
    seed(c)
    h = him(c, 410, D.WATER)
    drops(c, can(c, h["hand2"]), t)
    neighbors(c, t)
    year(c, 1, lt)
    if lt > seg(1, 1.55):
        bubble(c, 200, 520, ["Still watering", "dirt?"], lt, seg(1, 1.55), tail=-1, size=36)
    under_label(c, lt, 0.6)


def s_year2(c, lt, t):
    houses(c)
    roots(c, 0.24 + 0.16 * ease(lt / 4))
    seed(c)
    h = him(c, 410, D.WATER)
    drops(c, can(c, h["hand2"]), t)
    s_ = her(c, 660, D.LANTERN, flip=True)
    lantern(c, s_["hand2"])
    year(c, 2, lt)
    under_label(c, lt, 0.3)


def s_year3(c, lt, t):
    houses(c)
    roots(c, 0.42 + 0.4 * ease(lt / 6), glow=1.5)
    seed(c)
    him(c, 400, D.pose(hip=(0, -0.35), neck=(0.45, -2.7), hd=(0.25, 0.25), f1=(1.25, 0), f2=(1.45, 0),
                       h1=(1.15, -1.05), h2=(1.3, -1.0)))
    rr(c, 300, GY - 40, 70, 40, 8, P["prop"])
    if lt > seg(2, 3.35) - 0.4:
        k = ease((lt - seg(2, 3.35) + 0.4) / 0.8)
        her(c, 700 - 130 * k, D.SHOULDER if k >= 1 else D.walk(t * 6), flip=True)
    if lt > seg(2, 3.35):
        bubble(c, 540, 545, ["Keep going.", "I believe in it."], lt, seg(2, 3.35), tail=1, size=36)
    year(c, 3, lt)
    under_label(c, lt, 0.4, "STILL GROWING")


def s_year5(c, lt, t):
    houses(c)
    roots(c, 1.0, glow=1.3)
    k = ease((lt - seg(1, 1.35)) / 2.2) if lt > seg(1, 1.35) else 0.0
    tree(c, 40 + 500 * k, t)
    look = D.pose(neck=(-0.15, -5.9), hd=(-0.15, -0.25))
    neighbors(c, t, p=look if k > 0.2 else D.STAND)
    him(c, 720, look, flip=True)
    her(c, 830, look, flip=True)
    year(c, 5, lt)


def s_truth(c, lt, t):
    houses(c)
    tree(c, 540, t)
    c.save()
    c.rectangle(0, 0, D.W, GY)
    c.set_source_rgba(1, 1, 1, 0.35 * ease(lt / 0.8))
    c.fill()
    c.restore()
    roots(c, 1.0, glow=1.5 + math.sin(t * 3) * 0.5)
    under_label(c, lt, seg(1, 2.15), "5 YEARS OF ROOTS")


def s_shade(c, lt, t):
    houses(c)
    ell(c, SEED[0], GY + 6, 300, 26, (0, 0, 0, 0.18))
    tree(c, 540, t)
    neighbors(c, t, p=D.SITFLOOR if lt > seg(1, 1.85) else D.walk(t * 6), lab=True,
              x0=150 + int(170 * ease((lt - 0.3) / 1.4)))
    him(c, 800, D.STAND, flip=True)
    her(c, 900, D.STAND, flip=True)


def s_end(c, lt, t):
    ell(c, SEED[0], GY + 6, 300, 26, (0, 0, 0, 0.18))
    tree(c, 540, t)
    roots(c, 1.0, glow=1.0)
    him(c, 420, D.SITFLOOR, lab=False)
    her(c, 700, D.SITFLOOR, flip=True, lab=False)
    rs = np.random.RandomState(5)
    for i in range(8):
        ph = (t * 0.25 + i / 8) % 1
        x = rs.uniform(250, 830) + 40 * math.sin(t * 2 + i)
        ell(c, x, 520 + 560 * ph, 9, 5, ACC[:3] + (0.8 * (1 - ph),), t + i)
    qmark(c, 900, 820, lt, seg(1, 2.7), t, size=190)


FN = {"hook": s_hook, "water": s_water, "year1": s_year1, "year2": s_year2, "year3": s_year3, "year5": s_year5,
      "truth": s_truth, "shade": s_shade, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

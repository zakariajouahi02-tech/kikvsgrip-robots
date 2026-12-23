"""Scenes de « He Carried It Alone » (style clair, couple : Malik porte des roches, Nia l'aide)."""
import math

import cairocffi as cairo

import anim as A
import bf
from bf import SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, SH_BLUE, SH_PURP, tag, big, say, qmark, ease, person, rgb

SEG = []
_BG = {}
W, H = A.W, A.H
ROCK = rgb("#9aa0a8")
LABELS = ["RENT", "MOM'S BILLS", "DREAM", "WORK", "FAMILY", "EXPECTATIONS"]
# positions des roches sur le dos (relatives a l'epaule gauche), de bas en haut
SLOTS = [(-70, -40, 120, 80), (-40, -115, 150, 85), (-95, -190, 130, 80), (-30, -260, 150, 85),
         (-110, -335, 140, 80), (-50, -410, 190, 85)]


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def bg_path(dusk=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1150)
    if dusk:
        g.add_color_stop_rgba(0, *rgb("#3b3f6e"))
        g.add_color_stop_rgba(1, *rgb("#f0a37a"))
    else:
        g.add_color_stop_rgba(0, *rgb("#bfe3f5"))
        g.add_color_stop_rgba(1, *rgb("#fff6e3"))
    c.set_source(g)
    c.paint()
    if not dusk:
        for x, y, sc in ((70, 560, 0.8), (640, 640, 0.65)):
            bf._cloud(c, x, y, sc)
    c.set_source_rgba(*(rgb("#7fae5a") if dusk else rgb("#9fd07a")))
    c.move_to(0, 1080)
    c.curve_to(350, 1020, 700, 1100, W, 1040)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.fill()
    c.set_source_rgba(*rgb("#e6cfa3"))
    c.move_to(0, 1250)
    c.curve_to(400, 1210, 700, 1290, W, 1240)
    c.line_to(W, 1400)
    c.curve_to(700, 1440, 400, 1370, 0, 1420)
    c.close_path()
    c.fill()
    for x in range(30, W, 110):
        A.rrect(c, x, 1000, 18, 110, 5)
        A.fill_stroke(c, rgb("#b07a45"), INK, 3)
    c.rectangle(0, 1030, W, 12)
    A.fill_stroke(c, bf.WOOD_L, INK, 3)
    return bf._bgr(s)


def fond_scene(sid):
    key = "dusk" if sid in ("noticed", "fall") else "day"
    if key not in _BG:
        _BG[key] = bg_path(dusk=key == "dusk")
    return _BG[key]


def rock(c, x, y, w, h, label, rot=0.0, s=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.move_to(-w / 2, 0)
    c.curve_to(-w / 2, -h * 0.7, -w * 0.2, -h, w * 0.1, -h * 0.95)
    c.curve_to(w * 0.45, -h * 0.9, w / 2, -h * 0.4, w / 2, 0)
    c.curve_to(w * 0.4, h * 0.35, -w * 0.4, h * 0.35, -w / 2, 0)
    c.close_path()
    A.fill_stroke(c, ROCK, INK, 6)
    SS.line(c, [(-w * 0.25, -h * 0.55), (-w * 0.1, -h * 0.4)], 4, (0.35, 0.37, 0.4, 0.6))
    fs = 30 if len(label) < 8 else (24 if len(label) < 11 else 20)
    A.txt(c, label, 0, -h * 0.28, fs, INK, None)
    c.restore()


def rocks_on(c, r, n, t, shake=0.0, flip=False):
    """pile de roches sur le dos ; r = retour de person() (epaule a partir de la tete)."""
    hx, hy = r["head"]
    fx = -1 if flip else 1
    bx, by = hx - fx * 60, hy + 40
    for i in range(min(n, len(SLOTS))):
        dx, dy, w, h = SLOTS[i]
        k = 1.0 if isinstance(n, int) else 1.0
        jit = shake * math.sin(t * 30 + i)
        rock(c, bx + fx * dx * 1.25 + jit, by + dy * 1.22, w, h, LABELS[i], rot=0.05 * math.sin(i * 2.1), s=1.3)


def malik(c, x, mood="happy", pose="walk", t=0.0, flip=False, y=1330, s=1.1, **kw):
    return person(c, x, y, mood, pose, SH_BLUE, s=s, flip=flip, t=t, **kw)


def nia(c, x, mood="happy", pose="walk", t=0.0, flip=False, y=1330, s=1.05, **kw):
    return person(c, x, y, mood, pose, SH_PURP, s=s, flip=flip, t=t + 0.3, girl=True, **kw)


def hearts(c, x, y, t, n=3, alpha=1.0):
    for k in range(n):
        p = (t * 0.6 + k / n) % 1
        hx, hy, r = x + 40 * math.sin(t * 2 + k * 2), y - 160 * p, 18 + 6 * k
        c.save()
        c.translate(hx, hy)
        c.move_to(0, r * 0.9)
        c.curve_to(-r * 1.4, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.45)
        c.curve_to(r * 0.6, -r * 1.3, r * 1.4, -r * 0.2, 0, r * 0.9)
        c.close_path()
        A.fill_stroke(c, (PINK[0], PINK[1], PINK[2], (1 - p) * alpha), (INK[0], INK[1], INK[2], (1 - p) * alpha), 3)
        c.restore()


def couple_walk(c, t, n_rocks, mood_m="happy", shake=0.0, sweat=False, xm=420, xn=650):
    r = malik(c, xm, mood_m, "walk", t, sweat=sweat)
    rocks_on(c, r, n_rocks, t, shake)
    malik(c, xm, mood_m, "walk", t, sweat=sweat)  # redessine le perso devant la pile
    nia(c, xn, "happy", "walk", t)
    return r


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    couple_walk(c, t, 4)
    qmark(c, 540, 660, lt, seg(1, 2.9), t)


def s_meet(c, lt, t):
    malik(c, 420, "happy", "laugh", t)
    nia(c, 650, "happy", "laugh", t)
    hearts(c, 540, 860, t)
    tag(c, 420, 760, "MALIK", lt, seg(0, 0.05), col=SH_BLUE, size=52)
    tag(c, 680, 700, "NIA", lt, seg(0, 0.05) + 0.3, col=SH_PURP, size=52)


def s_rocks(c, lt, t):
    n = 1 + sum(lt > seg(i, d) for i, d in ((1, 1.85), (2, 3.15), (3, 4.95)))
    r = malik(c, 420, "neutral", "neutral", t, sweat=n >= 3)
    rocks_on(c, r, min(n, 3) if n > 1 else 0, t)
    malik(c, 420, "neutral", "neutral", t, sweat=n >= 3)
    nia(c, 680, "happy", "neutral", t, flip=True)
    tag(c, 700, 700, "SHE DOESN'T SEE IT", lt, 0.3, size=44)


def s_smile(c, lt, t):
    r = malik(c, 420, "happy", "neutral", t, sweat=True)
    rocks_on(c, r, 3, t, shake=2)
    malik(c, 420, "happy", "neutral", t, sweat=True)
    nia(c, 690, "think", "neutral", t, flip=True)
    say(c, 760, 640, ["YOU OKAY?"], lt, seg(0, 0.05) + 0.2, size=48, tail=(-1, 1))
    say(c, 330, 600, ["I'M FINE, BABE."], lt, seg(1, 2.45), size=50, tail=(1, 1))


def s_more(c, lt, t):
    n = 3 + sum(lt > seg(1, 2.15) + k * 0.45 for k in range(3))
    shake = 2 + 6 * ease((lt - seg(2, 3.65)) / 0.5)
    r = malik(c, 420, "sad", "neutral", t, sweat=True)
    rocks_on(c, r, n, t, shake)
    malik(c, 420 + shake * math.sin(t * 35) * 0.5, "sad", "neutral", t, sweat=True)
    nia(c, 700, "neutral", "neutral", t, flip=True)


def s_noticed(c, lt, t):
    r = malik(c, 400, "happy", "neutral", t, sweat=True)
    rocks_on(c, r, 6, t, 3)
    malik(c, 400, "happy", "neutral", t, sweat=True)
    rn = nia(c, 720, "think", "think", t, flip=True)
    hx, hy = rn["head"]
    with A.Pop(c, hx, hy - 150, lt, seg(1, 2.4)) as ok:
        if ok:
            A.txt(c, "!", hx, hy - 150, 140, RED, INK, 10)


def kneel(c, x, t, mood="sad"):
    return person(c, x, 1330 + 82, mood, "kneel", SH_BLUE, s=1.1, t=t, sweat=True)


def s_fall(c, lt, t):
    p = ease(lt / 0.5)
    if p < 1:
        r = malik(c, 420, "shock", "shock", t, y=1330 + 90 * p)
    else:
        r = kneel(c, 420, t)
    falling = lt > seg(1, 2.95) - 0.2
    for i in range(6):
        dx, dy, w, h = SLOTS[i]
        if not falling:
            rx, ry = 360 + dx, 950 + dy
        else:
            q = ease((lt - seg(1, 2.95) + 0.2 - i * 0.06) / 0.5)
            rx = 360 + dx + (i - 2.5) * 110 * q
            ry = 950 + dy + (1330 - 950 - dy) * q
        rock(c, rx, ry, w, h, LABELS[i], rot=(i - 2.5) * 0.25 * (1 if falling else 0), s=1.25)
    nia(c, 720, "shock", "shock", t, flip=True)


def s_twist(c, lt, t):
    kneel(c, 330, t, "sad")
    for i in (0, 1, 3, 4):
        dx, dy, w, h = SLOTS[i]
        rock(c, 150 + i * 105, 1335, w, h, LABELS[i], rot=(i - 2) * 0.2, s=1.15)
    lift = ease((lt - seg(1, 2.1)) / 0.8)
    onback = lt > seg(2, 4.5)
    rn = nia(c, 740, "happy" if onback else "neutral", "hold" if lift > 0 and not onback else "neutral", t, flip=True)
    hx, hy = rn["head"]
    if onback:
        rock(c, hx + 80, hy + 40, 190, 90, "EXPECTATIONS", rot=0.1, s=1.3)
        nia(c, 740, "happy", "neutral", t, flip=True)
    else:
        rock(c, 820 - 60 * lift, 1330 - 300 * lift, 190, 90, "EXPECTATIONS", s=1.3)


def s_together(c, lt, t):
    r = malik(c, 400, "happy", "walk", t)
    rocks_on(c, r, 3, t)
    malik(c, 400, "happy", "walk", t)
    rn = nia(c, 660, "happy", "walk", t)
    hx, hy = rn["head"]
    rock(c, hx - 85, hy + 40, 170, 80, "EXPECTATIONS", s=1.3)
    rock(c, hx - 60, hy - 60, 130, 75, "WORK", s=1.3)
    nia(c, 660, "happy", "walk", t)
    hearts(c, 540, 820, t, alpha=ease((lt - seg(1, 1.85)) / 0.4))
    tag(c, 540, 640, "HALF AS HEAVY", lt, seg(1, 1.85), col=WHITE, bg=GREEN, size=50)


def s_end(c, lt, t):
    couple_walk(c, t * 0.0 + 0.1, 3)
    qmark(c, 540, 680, lt, seg(1, 3.3), t)


FN = {"hook": s_hook, "meet": s_meet, "rocks": s_rocks, "smile": s_smile, "more": s_more, "noticed": s_noticed,
      "fall": s_fall, "twist": s_twist, "together": s_together, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

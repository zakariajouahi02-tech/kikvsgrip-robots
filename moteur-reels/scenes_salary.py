"""Scenes de « Same salary, 10 years later » (style clair, deux bonhommes : Leo et Max)."""
import math

import anim as A

SS = A.SS
INK, WHITE, PINK, CYAN, GOLD, RED, GREEN, NAVY, ICE = A.INK, A.WHITE, A.PINK, A.CYAN, A.GOLD, A.RED, A.GREEN, A.NAVY, A.ICE
rgb = A.rgb
CX, FLOOR = 540, 1320
GOLD_D = rgb("#d99a16")
WOOD = rgb("#9b5e3c")
GREY = rgb("#8a93ad")
SEG = []  # debuts des segments de la ligne en cours (temps local), rempli par anim


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def ease(x):
    return A.eout(x)


# ---------------------------------------------------------------- outils
def floor(c):
    SS.line(c, [(60, FLOOR), (1020, FLOOR)], 5, (INK[0], INK[1], INK[2], 0.25))


def tag(c, x, y, label, lt, delay, col=INK, bg=WHITE, size=50):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(size)
            w = c.text_extents(label)[4] + 54
            A.rrect(c, x - w / 2, y - size * 0.78, w, size * 1.56, 20)
            A.fill_stroke(c, bg, INK, 7)
            A.txt(c, label, x, y - 2, size, col, None)


def big(c, s, x, y, size, col, lt, delay):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            A.txt(c, s, x, y, size, col, INK, 10)


def leo(c, x, mood="happy", pose="hold", t=0.0, flip=False):
    return A.perso(c, x, FLOOR, mood, 1.0, pose=pose, t=t, flip=flip)


def max_(c, x, mood="happy", pose="hold", t=0.0, flip=True):
    return A.perso(c, x, FLOOR, mood, 1.0, pose=pose, t=t + 0.5, cap=True, flip=flip)


def phone(c, x, y, s=1.0, rot=0, scr=CYAN):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    A.rrect(c, -36 * s, -66 * s, 72 * s, 132 * s, 14 * s)
    A.fill_stroke(c, INK, INK, 5 * s)
    A.rrect(c, -28 * s, -54 * s, 56 * s, 104 * s, 8 * s)
    A.fill_stroke(c, scr, INK, 3 * s)
    c.restore()


def cup(c, x, y, s=1.0):
    """Cafe pour emporter ; (x, y) = bas du gobelet."""
    c.move_to(x - 30 * s, y - 112 * s)
    c.line_to(x + 30 * s, y - 112 * s)
    c.line_to(x + 22 * s, y)
    c.line_to(x - 22 * s, y)
    c.close_path()
    A.fill_stroke(c, WHITE, INK, 6 * s)
    c.move_to(x - 27 * s, y - 78 * s)
    c.line_to(x + 27 * s, y - 78 * s)
    c.line_to(x + 24 * s, y - 42 * s)
    c.line_to(x - 24 * s, y - 42 * s)
    c.close_path()
    A.fill_stroke(c, WOOD, INK, 4 * s)
    A.rrect(c, x - 36 * s, y - 130 * s, 72 * s, 20 * s, 8 * s)
    A.fill_stroke(c, INK, INK, 3 * s)


def mug(c, x, y, s=1.0):
    A.rrect(c, x - 34 * s, y - 80 * s, 68 * s, 80 * s, 10 * s)
    A.fill_stroke(c, CYAN, INK, 6 * s)
    c.set_line_width(9 * s)
    c.set_source_rgba(*INK)
    c.arc(x + 40 * s, y - 42 * s, 18 * s, -math.pi / 2, math.pi / 2)
    c.stroke()
    for k in range(2):
        xx = x - 12 * s + k * 24 * s
        SS.line(c, [(xx, y - 92 * s), (xx + 8 * s, y - 112 * s), (xx, y - 132 * s)], 5 * s, (INK[0], INK[1], INK[2], 0.5))


def car(c, x, y, s=1.0, col=RED, old=False):
    """(x, y) = sol sous le milieu de l'auto."""
    c.move_to(x - 95 * s, y - 92 * s)
    c.line_to(x - 60 * s, y - 150 * s)
    c.line_to(x + 55 * s, y - 150 * s)
    c.line_to(x + 100 * s, y - 92 * s)
    c.close_path()
    A.fill_stroke(c, col, INK, 7 * s)
    for (a, b) in ((-52, -6), (6, 50)):
        c.move_to(x + a * s, y - 140 * s)
        c.line_to(x + b * s, y - 140 * s)
        c.line_to(x + (b + (25 if b > 0 else 0)) * s, y - 98 * s)
        c.line_to(x + (a - (25 if a < 0 else 0)) * s, y - 98 * s)
        c.close_path()
        A.fill_stroke(c, ICE, INK, 4 * s)
    A.rrect(c, x - 150 * s, y - 98 * s, 300 * s, 64 * s, 20 * s)
    A.fill_stroke(c, col, INK, 7 * s)
    for wx in (-88, 88):
        SS.circle(c, x + wx * s, y - 30 * s, 30 * s, fill=INK)
        SS.circle(c, x + wx * s, y - 30 * s, 12 * s, fill=WHITE if not old else GREY)
    if old:
        for (dx, dy, r) in ((-110, -70, 9), (40, -60, 7), (120, -80, 6)):
            SS.circle(c, x + dx * s, y + dy * s, r * s, fill=rgb("#b5651d"))
        SS.line(c, [(x - 20 * s, y - 75 * s), (x + 5 * s, y - 60 * s), (x + 25 * s, y - 72 * s)], 4 * s, INK)
    else:
        for k in range(3):
            a = k * 2.1 + 0.4
            sx, sy = x + 120 * s * math.cos(a), y - 150 * s + 40 * s * math.sin(a)
            SS.line(c, [(sx - 12 * s, sy), (sx + 12 * s, sy)], 5 * s, GOLD)
            SS.line(c, [(sx, sy - 12 * s), (sx, sy + 12 * s)], 5 * s, GOLD)


def bank(c, x, y, w, h, who, amount, amt_col, lt, delay):
    with A.Pop(c, x, y, lt, delay) as ok:
        if not ok:
            return
        A.rrect(c, x - w / 2, y - h / 2, w, h, 26)
        A.fill_stroke(c, WHITE, INK, 8)
        A.rrect(c, x - w / 2, y - h / 2, w, 86, 26)
        A.fill_stroke(c, NAVY, INK, 8)
        A.txt(c, f"{who} - BALANCE", x, y - h / 2 + 43, 40, WHITE, None)
        if amount:
            A.txt(c, amount, x, y + 30, 104, amt_col, INK, 8)


def jar(c, x, top, bot, w, level):
    A.rrect(c, x - w / 2, top, w, bot - top, 34)
    c.set_source_rgba(ICE[0], ICE[1], ICE[2], 0.55)
    c.fill()
    if level > 0.01:
        yl = bot - 14 - (bot - top - 28) * level
        c.save()
        A.rrect(c, x - w / 2 + 8, top + 8, w - 16, bot - top - 16, 28)
        c.clip()
        c.rectangle(x - w / 2, yl, w, bot - yl)
        c.set_source_rgba(*GOLD)
        c.fill()
        r = 22
        row = 0
        yy = bot - 26
        while yy > yl + 8:
            for k in range(-3, 4):
                SS.circle(c, x + k * 2 * r + (r if row % 2 else 0), yy, r - 3, stroke=GOLD_D, width=4)
            yy -= r * 1.6
            row += 1
        c.restore()
    A.rrect(c, x - w / 2, top, w, bot - top, 34)
    c.set_line_width(8)
    c.set_source_rgba(*INK)
    c.stroke()
    A.rrect(c, x - w / 2 - 12, top - 30, w + 24, 38, 12)
    A.fill_stroke(c, GOLD_D, INK, 7)


def silhouette(c, draw_fn, alpha):
    c.push_group()
    draw_fn()
    pat = c.pop_group()
    c.set_source_rgba(INK[0], INK[1], INK[2], alpha)
    c.mask(pat)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    floor(c)
    xs = (330, 750)

    heads = []

    def figs():
        heads.clear()
        for i, x in enumerate(xs):
            r = A.perso(c, x, FLOOR, "happy", 1.0, pose="hold2", t=t + i * 0.4, flip=(i == 1))
            heads.append(r["head"])

    figs()
    a = ease((lt - seg(2, 1.9)) / 0.35)
    if a > 0:
        silhouette(c, figs, a)
    for i, (x, hy) in enumerate(zip(xs, [h[1] for h in heads])):
        dy = -60 * (1 - ease(lt / 0.35)) + 6 * math.sin(t * 3 + i)
        A.cash(c, x, hy - 150 + dy, 0.85, rot=-6 if i == 0 else 6)
    if lt > seg(3, 4.3) - 0.05:
        for i, x in enumerate(xs):
            with A.Pop(c, x, 700, lt, seg(3, 4.3) + 0.08 * i) as ok:
                if ok:
                    A.txt(c, "?", x, 700 + 8 * math.sin(t * 6 + i * 2), 220, PINK, INK, 12)


def s_meet(c, lt, t):
    floor(c)
    leo(c, 340, "happy", pose="wave" if lt < 1.6 else "hold", t=t)
    max_(c, 760, "happy", pose="wave" if 0.5 < lt < 2.2 else "hold", t=t)
    for x, name, d in ((340, "LEO", 0.05), (760, "MAX", 0.45)):
        tag(c, x, 600, name, lt, seg(0, 0) + d, col=PINK, size=56)
        tag(c, x, 712, "AGE 25", lt, seg(1, 1.6) + d * 0.5, size=44)
        tag(c, x, 818, "$3,000/MO", lt, seg(2, 2.6) + d * 0.5, col=GREEN, size=44)


def s_coffee(c, lt, t):
    floor(c)
    r1 = leo(c, 300, "happy", pose="hold", t=t)
    r2 = max_(c, 780, "happy", pose="hold", t=t)
    with A.Pop(c, r1["rh"][0], r1["rh"][1], lt, seg(0, 0) + 0.1) as ok:
        if ok:
            cup(c, r1["rh"][0] + 6, r1["rh"][1] + 40, 0.9)
    for k in range(8):
        tk = seg(0, 0) + 0.7 + k * 0.8
        p = (lt - tk) / 1.0
        if 0 <= p <= 1:
            col = (RED[0], RED[1], RED[2], 1 - p * 0.8)
            A.txt(c, "-$6", r1["rh"][0] + 40, r1["rh"][1] - 80 - 160 * p, 62, col, INK, 6)
    with A.Pop(c, r2["rh"][0], r2["rh"][1], lt, seg(1, 2.4)) as ok:
        if ok:
            mug(c, r2["rh"][0] - 6, r2["rh"][1] + 38, 0.9)
    tag(c, 780, 690, "HOME", lt, seg(1, 2.4) + 0.2, size=44)
    if lt > seg(2, 4.2):
        with A.Pop(c, CX, 720, lt, seg(2, 4.2)) as ok:
            if ok:
                A.txt(c, "?", CX, 720 + 8 * math.sin(t * 5), 230, PINK, INK, 12)


def s_stuff(c, lt, t):
    floor(c)
    p2 = seg(2, 3.6) - 0.1
    if lt < p2:
        r1 = leo(c, 300, "happy", pose="hold", t=t)
        r2 = max_(c, 780, "happy", pose="hold", t=t)
        phone(c, r1["rh"][0] + 4, r1["rh"][1] - 10, 0.9, rot=-8)
        phone(c, r2["rh"][0] - 4, r2["rh"][1] - 10, 0.9, rot=8, scr=GREY)
        for k, (px, py, rot) in enumerate(((290, 690, -14), (380, 640, 6), (470, 690, -4))):
            with A.Pop(c, px, py, lt, seg(0, 0) + 0.3 + k * 0.4, rot=rot) as ok:
                if ok:
                    phone(c, px, py, 0.8)
                    A.txt(c, "NEW", px, py, 30, PINK, INK, 4)
        tag(c, 780, 690, "3 YEARS", lt, seg(1, 1.8), col=GREEN, size=48)
    else:
        lt2 = lt - p2
        leo(c, 200, "neutral", pose="hold", t=t)
        max_(c, 900, "happy", pose="hold", t=t)
        with A.Pop(c, 400, FLOOR - 80, lt2, 0.0) as ok:
            if ok:
                car(c, 400, FLOOR, 0.72, RED)
        tag(c, 400, 1080, "LOAN", lt2, 0.45, col=WHITE, bg=RED, size=46)
        d3 = seg(3, p2 + 1.8) - p2
        with A.Pop(c, 680, FLOOR - 80, lt2, d3) as ok:
            if ok:
                car(c, 680, FLOOR, 0.72, GREY, old=True)
        tag(c, 680, 1080, "USED", lt2, d3 + 0.35, col=INK, size=46)


def s_years(c, lt, t):
    floor(c)
    leo(c, 270, "happy", pose="wave" if lt > 2.0 else "hold", t=t)
    max_(c, 810, "happy", pose="wave" if lt > 2.2 else "hold", t=t)
    if lt < seg(1, 1.0):
        big(c, "YEAR 1", CX, 760, 120, GOLD, lt, 0.0)
    else:
        big(c, "YEAR 5", CX, 760, 120, GOLD, lt, seg(1, 1.0))
    if lt > seg(2, 2.0):
        big(c, "=", CX, 1080, 200, CYAN, lt, seg(2, 2.0))


def s_leo10(c, lt, t):
    floor(c)
    sad = lt > seg(2, 3.0) + 0.2
    r = leo(c, 280, "sad" if sad else "neutral", pose="hold", t=t)
    phone(c, r["rh"][0] + 4, r["rh"][1] - 10, 0.9, rot=-8)
    show = lt > seg(2, 3.0)
    bank(c, 740, 960, 440, 330, "LEO", "$43" if show else "", RED, lt, seg(1, 1.2))
    tag(c, 740, 1210, "CAR LOAN", lt, seg(2, 3.0) + 0.5, col=WHITE, bg=RED, size=48)


def s_max10(c, lt, t):
    floor(c)
    s1 = seg(1, 1.4)
    p = ease((lt - s1) / 1.4)
    r = max_(c, 830, "happy" if p > 0.95 else "neutral", pose="hold", t=t)
    phone(c, r["rh"][0] - 4, r["rh"][1] - 10, 0.9, rot=8)
    amt = f"${int(round(36500 * p / 10) * 10):,}" if lt > s1 else "$0"
    bank(c, 380, 960, 480, 330, "MAX", amt, GREEN, lt, 0.05)
    if p > 0.97:
        for k in range(10):
            a = k * 0.63 + 0.3
            q = ease((lt - s1 - 1.4) / 0.6)
            A.coin(c, 380 + math.cos(a) * 300 * q, 960 + math.sin(a) * 230 * q, 26)


def s_first(c, lt, t):
    floor(c)
    s1 = seg(1, 1.2)
    max_(c, 190, "happy", pose="point", t=t, flip=False)
    with A.Pop(c, 500, 830, lt, 0.0) as ok:
        if ok:
            A.cash(c, 500, 830, 1.1)
            A.txt(c, "PAYDAY", 500, 730, 52, INK, None)
    level = 0.88 * ease((lt - s1) / max(0.5, 6.6 - s1))
    jar(c, 830, 860, 1290, 250, level)
    tag(c, 830, 790, "SAVED FIRST", lt, s1, col=GREEN, size=42)
    if lt > s1:
        for k in range(40):
            tk = s1 + k * 0.17
            q = (lt - tk) / 0.45
            if 0 <= q <= 1:
                x = 500 + (830 - 500) * q
                y = 830 - 220 * math.sin(math.pi * q) + (1000 - 830) * q
                A.coin(c, x, y, 24)
        n = int(1 + 3649 * ease((lt - s1) / max(0.5, seg(4, 5.6) - s1 + 0.6)))
        A.txt(c, f"DAY {n:,}", 560, 1070, 64, NAVY, INK, 6)
    tag(c, CX, 640, "$10 x 3,650 DAYS = $36,500", lt, seg(4, 5.6) + 0.3, col=GREEN, size=46)


def s_end(c, lt, t):
    floor(c)
    leo(c, 270, "sad", pose=None, t=t)
    max_(c, 810, "happy", pose="hold", t=t)
    tag(c, 270, 600, "LEO", lt, 0.05, col=PINK, size=54)
    tag(c, 810, 600, "MAX", lt, 0.2, col=PINK, size=54)
    tag(c, 270, 710, "$43", lt, seg(1, 1.2), col=RED, size=48)
    tag(c, 810, 710, "$36,500", lt, seg(1, 1.2) + 0.15, col=GREEN, size=48)
    if lt > seg(2, 2.4) - 0.05:
        with A.Pop(c, CX, 1000, lt, seg(2, 2.4)) as ok:
            if ok:
                A.txt(c, "?", CX, 1000 + 8 * math.sin(t * 5), 230, PINK, INK, 12)


FN = {"hook": s_hook, "meet": s_meet, "coffee": s_coffee, "stuff": s_stuff, "years": s_years,
      "leo10": s_leo10, "max10": s_max10, "first": s_first, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

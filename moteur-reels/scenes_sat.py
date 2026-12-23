"""« The Man Who Lived for Saturdays » : 5 jours gris a attendre, 2 jours qui brillent. Bleu nuit, bonhommes adultes."""
import math

import adulte as D
from adulte import fig as _fig, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC

SEG = []
GY = 1250
SA = 0.82
GOLD = P["gold"]
RED = rgb("#E5484D")
GREY = rgb("#5A6788")
DAYS = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
GLOWDAYS = {1: "WALK", 2: "CALL DAD", 3: "DINNER"}


def fig(*a, **k):
    k.setdefault("mature", True)
    return _fig(*a, **k)


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("week", "math", "years"):
        return D.bg_room(GY, window=False)
    return D.bg_outdoor(GY, moon=(900, 930))


def week(c, lt, y=560, glow=(5, 6), lit=(), dim=1.0, pop=True, labels=True):
    w, gap = 128, 14
    x0 = (1080 - (7 * w + 6 * gap)) / 2
    for i in range(7):
        k = ease((lt - 0.07 * i) / 0.3) if pop else 1.0
        if k <= 0:
            continue
        x = x0 + i * (w + gap)
        hh = 120 * k
        on = i in glow or i in lit
        col = (GOLD if i in glow else ACC) if on else GREY
        if on:
            circle(c, x + w / 2, y + 60, 90, col[:3] + (0.18 * dim,))
        rr(c, x, y + 60 - hh / 2, w, hh, 18, col[:3] + ((1.0 if on else 0.75) * dim,))
        if labels:
            D.text(c, DAYS[i], x + w / 2, y + 60, 34, rgb("#0B0E16") if on else rgb("#C9CFDA"))
    return x0, w, gap


def desk(c, x, y):
    rr(c, x - 150, y - 300, 300, 22, 8, rgb("#2E3F63"))
    line(c, [(x - 130, y - 280), (x - 130, y)], 10, rgb("#2E3F63"))
    line(c, [(x + 130, y - 280), (x + 130, y)], 10, rgb("#2E3F63"))
    rr(c, x - 70, y - 420, 150, 110, 10, rgb("#0E1626"))
    rr(c, x - 62, y - 412, 134, 94, 8, rgb("#5A6788"))


def clock(c, x, y, r, t, col=None):
    circle(c, x, y, r + 6, rgb("#0B0E16"))
    circle(c, x, y, r, col or rgb("#DCE8FF"))
    a = t * 2.0
    line(c, [(x, y), (x + r * 0.75 * math.sin(a), y - r * 0.75 * math.cos(a))], 6, rgb("#0B0E16"))
    line(c, [(x, y), (x + r * 0.5 * math.sin(a / 12), y - r * 0.5 * math.cos(a / 12))], 8, rgb("#0B0E16"))


def s_hook(c, lt, t):
    t1 = seg(1, 2.0)
    week(c, lt)
    fig(c, 540, GY, D.pose(h2=(1.4, -6.6), eb=1), hero=True, s=SA)
    if lt > t1:
        tagbox(c, 300, 800, "SO SHORT?", lt, t1, bg=RED, size=42)


def s_week(c, lt, t):
    i = min(4, int(lt / 0.9))
    week(c, lt, glow=(), lit=(i,), pop=False)
    desk(c, 640, GY)
    fig(c, 520, GY, D.LAPTOP, hero=True, s=SA)
    clock(c, 900, 820, 50, t * 3)
    tagbox(c, 360, 800, "WAITING...", lt, seg(1, 1.4), bg=GREY, size=34)


def s_weekend(c, lt, t):
    week(c, lt, pop=False)
    for i in range(10):
        a = t * 0.8 + i * 0.63
        circle(c, 540 + 330 * math.cos(a), 960 + 130 * math.sin(a), 10, GOLD[:3] + (0.6,))
    fig(c, 540, GY - 20 * abs(math.sin(t * 5)), D.ARMSUP, hero=True, s=SA)
    tagbox(c, 840, 800, "ALIVE", lt, 0.4, bg=GOLD, fg=rgb("#0B0E16"), size=46)


def s_blink(c, lt, t):
    t1 = seg(1, 2.4)
    fade = 1 - ease((lt - 0.6) / 0.6)
    week(c, lt, glow=(5, 6), dim=max(0.15, fade), pop=False)
    fig(c, 540, GY, D.SAD, hero=True, s=SA)
    clock(c, 840, 960, 46, t * 6)
    tagbox(c, 820, 830, "SUNDAY 10 PM", lt, 0.9, bg=rgb("#DCE8FF"), size=38)
    if lt > t1:
        tagbox(c, 290, 860, "DREAD", lt, t1, bg=RED, size=36)


def s_twist(c, lt, t):
    week(c, lt, pop=False)
    qmark(c, 540, 920, lt, 0.3, t, size=230)


def s_math(c, lt, t):
    t1 = seg(1, 1.8)
    x0, w, gap = week(c, lt, pop=False)
    if lt > t1:
        k = ease((lt - t1) / 0.4)
        c.set_dash([14, 10])
        rr(c, x0 - 10, 540, 5 * w + 4 * gap + 20, 160, 26, None)
        c.set_source_rgba(*RED[:3], k)
        c.set_line_width(6)
        c.stroke()
        c.set_dash([])
        D.text(c, "5 / 7", 540, 830, 110 * (0.7 + 0.3 * k), RED[:3] + (k,))
    fig(c, 300, GY, D.pose(neck=(0.15, -5.85), hd=(0.1, 0.15), h2=(0.6, -4.3)), hero=True, s=SA)


def s_years(c, lt, t):
    t1 = seg(1, 2.6)
    n, cols = 40, 10
    for i in range(n):
        x, y = 175 + (i % cols) * 81, 620 + (i // cols) * 81
        k = ease((lt - 0.03 * i) / 0.2)
        if k <= 0:
            continue
        on = lt > t1 - 0.3
        col = RED if on and i < 29 else ACC
        rr(c, x - 32 * k, y - 32 * k, 64 * k, 64 * k, 12, col[:3] + (0.85,))
        if on and i == 28:
            rr(c, x - 32 + 38, y - 32, 26, 64, 8, ACC[:3] + (0.95,))
    D.text(c, "40 YEARS OF WORK", 540, 545, 34, P["label"], spacing=4)
    if lt > t1:
        tagbox(c, 540, 975, "28+ YEARS WAITING", lt, t1, bg=RED, size=44)


def s_reveal(c, lt, t):
    x0, w, gap = week(c, lt, pop=False)
    k = ease((lt - 0.5) / 1.4)
    sx, sy = x0 + 5 * (w + gap) + w / 2, 620
    ex, ey = x0 + 1 * (w + gap) + w / 2, 620
    x = sx + (ex - sx) * k
    y = sy - 160 * math.sin(math.pi * k)
    circle(c, x, y, 34, GOLD[:3] + (0.35,))
    circle(c, x, y, 18, GOLD)
    fig(c, 540, GY, D.REACH, hero=True, s=SA)


def s_glow(c, lt, t):
    t1 = seg(1, 4.4)
    lit = tuple(i for i in (1, 2, 3) if lt > 0.3 + 1.3 * (i - 1))
    if lt > t1:
        lit = (0, 1, 2, 3, 4)
    x0, w, gap = week(c, lt, lit=lit, pop=False)
    for i in (1, 2, 3):
        if i in lit:
            tagbox(c, x0 + i * (w + gap) + w / 2, 730 + 52 * (i - 1), GLOWDAYS[i], lt, 0.3 + 1.3 * (i - 1), bg=ACC, size=28)
    fig(c, 540, GY, D.walk(t * 6), hero=True, s=SA)


def s_truth(c, lt, t):
    t1 = seg(1, 1.8)
    week(c, lt, lit=(0, 1, 2, 3, 4) if lt > t1 else (), pop=False)
    fig(c, 540, GY, D.pose(h1=(-0.9, -5.0), h2=(0.9, -5.0), eb=1), hero=True, s=SA)
    if lt > t1:
        tagbox(c, 840, 820, "THE 5 DAYS", lt, t1, bg=ACC, size=44)


def s_end(c, lt, t):
    week(c, lt, glow=(), pop=False)
    fig(c, 380, GY, D.pose(neck=(0.15, -5.85), hd=(0.1, -0.15)), hero=True, s=SA)
    qmark(c, 790, 860, lt, 0.4, t, size=210)


FN = {"hook": s_hook, "week": s_week, "weekend": s_weekend, "blink": s_blink, "twist": s_twist, "math": s_math,
      "years": s_years, "reveal": s_reveal, "glow": s_glow, "truth": s_truth, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

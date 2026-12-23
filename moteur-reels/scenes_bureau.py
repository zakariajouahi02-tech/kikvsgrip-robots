"""Scenes de « The quiet guy » (style nuit neon Red Kop : Rico le voleur d'idees et Ben le tranquille)."""
import math

import anim as A
import bf
from bf import SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, SH_RED, SH_YEL, SH_GREY, SH_GREEN, tag, big, say, qmark, ease, rgb

SEG = []
BULB = rgb("#ffe066")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def P(c, x, mood, pose, shirt, t, flip=False, s=1.0, y=1300, **kw):
    return bf.person(c, x, y, mood, pose, shirt, s=s, flip=flip, t=t, night=True, **kw)


def rico(c, x, mood="happy", pose="neutral", t=0.0, flip=False, **kw):
    return P(c, x, mood, pose, SH_RED, t, flip, **kw)


def ben(c, x, mood="neutral", pose="neutral", t=0.0, flip=True, **kw):
    return P(c, x, mood, pose, SH_YEL, t + 0.6, flip, **kw)


def boss(c, x, mood="neutral", pose="neutral", t=0.0, flip=True, **kw):
    return P(c, x, mood, pose, SH_GREY, t + 1.1, flip, tie=True, **kw)


# ---------------------------------------------------------------- decor
def office(c, t, moon=False):
    for wdt, al in ((14, 0.10), (4, 0.55)):
        c.set_source_rgba(CYAN[0], CYAN[1], CYAN[2], al)
        c.set_line_width(wdt)
        x = 0
        for k, (bw, bh) in enumerate(((120, 260), (90, 380), (140, 220), (110, 320), (160, 250), (100, 400), (130, 280),
                                      (120, 340), (150, 230))):
            c.rectangle(x + 10, 1300 - bh, bw - 20, bh)
            x += bw
        c.stroke()
    for k in range(26):
        wx, wy = 40 + (k * 137) % 1000, 960 + (k * 71) % 300
        SS.circle(c, wx, wy, 4, fill=(1, 0.88, 0.4, 0.5 + 0.4 * math.sin(t * 2 + k)))
    if moon:
        SS.circle(c, 900, 620, 55, fill=rgb("#f4f1d0"))
        SS.circle(c, 925, 605, 50, fill=(0.03, 0.05, 0.12, 1))
    SS.line(c, [(0, 1300), (1080, 1300)], 6, (CYAN[0], CYAN[1], CYAN[2], 0.8))


def bulb(c, x, y, s=1.0, on=1.0):
    if on > 0:
        for r, a in ((70, 0.12), (52, 0.22)):
            SS.circle(c, x, y, r * s, fill=(1, 0.9, 0.4, a * on))
    SS.circle(c, x, y, 34 * s, fill=BULB if on > 0.5 else rgb("#8a93ad"), stroke=INK, width=5 * s)
    A.rrect(c, x - 16 * s, y + 26 * s, 32 * s, 26 * s, 5 * s)
    A.fill_stroke(c, rgb("#b8c2cc"), INK, 4 * s)
    SS.line(c, [(x - 10 * s, y + 6 * s), (x, y - 8 * s), (x + 10 * s, y + 6 * s)], 4 * s, rgb("#d99a16"))


def desk(c, x, w=300, y=1150):
    A.rrect(c, x - w / 2, y, w, 34, 8)
    A.fill_stroke(c, rgb("#2a3a6b"), INK, 6)
    for dx in (-w / 2 + 24, w / 2 - 24):
        SS.line(c, [(x + dx, y + 30), (x + dx, 1300)], 12, INK)
        SS.line(c, [(x + dx, y + 30), (x + dx, 1300)], 5, CYAN)


def laptop(c, x, y=1150, glow=1.0):
    c.move_to(x - 70, y)
    c.line_to(x - 55, y - 100)
    c.line_to(x + 55, y - 100)
    c.line_to(x + 70, y)
    c.close_path()
    A.fill_stroke(c, rgb("#c9d3dc"), INK, 5)
    c.move_to(x - 48, y - 10)
    c.line_to(x - 40, y - 88)
    c.line_to(x + 40, y - 88)
    c.line_to(x + 48, y - 10)
    c.close_path()
    A.fill_stroke(c, (0.35, 0.88, 1.0, 0.6 + 0.4 * glow), INK, 3)


def screen(c, lt, t, mode="chart", k=1.0):
    x0, y0, w, h = 70, 560, 420, 290
    A.rrect(c, x0, y0, w, h, 16)
    A.fill_stroke(c, rgb("#10183a"), CYAN, 7)
    if mode == "chart":
        A.txt(c, "RICO'S PLAN", x0 + w / 2, y0 + 45, 42, GOLD, None)
        for i, hh in enumerate((70, 110, 150, 200)):
            c.rectangle(x0 + 70 + i * 80, y0 + h - 30 - hh, 50, hh)
            A.fill_stroke(c, PINK if i == 3 else CYAN, INK, 4)
    elif mode == "blank":
        A.txt(c, "?", x0 + w / 2, y0 + h / 2 + 6 * math.sin(t * 6), 170, PINK, INK, 8)
    else:
        for i in range(4):
            q = ease(k * 4 - i)
            if q > 0:
                yy = y0 + 50 + i * 62
                A.txt(c, f"STEP {i + 1}", x0 + 150, yy, 44, WHITE, None)
                with A.Pop(c, x0 + 320, yy, q, 0.0) as ok:
                    if ok:
                        SS.line(c, [(x0 + 300, yy), (x0 + 318, yy + 18), (x0 + 350, yy - 18)], 12, GREEN)


def table(c, x0, x1, y=1150):
    A.rrect(c, x0, y, x1 - x0, 40, 12)
    A.fill_stroke(c, rgb("#2a3a6b"), INK, 6)
    SS.line(c, [(x0 + 20, y + 4), (x1 - 20, y + 4)], 4, CYAN)


def clock(c, x, y, r, t, fast=1.0, label=None):
    SS.circle(c, x, y, r, fill=WHITE, stroke=INK, width=6)
    for k in range(12):
        a = k * math.pi / 6
        SS.line(c, [(x + 0.8 * r * math.cos(a), y + 0.8 * r * math.sin(a)), (x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a))], 3, INK)
    a1 = -math.pi / 2 + t * fast
    a2 = -math.pi / 2 + t * fast / 12 + 5.8
    SS.line(c, [(x, y), (x + 0.75 * r * math.cos(a1), y + 0.75 * r * math.sin(a1))], 5, INK)
    SS.line(c, [(x, y), (x + 0.5 * r * math.cos(a2), y + 0.5 * r * math.sin(a2))], 7, INK)
    if label:
        A.txt(c, label, x, y + r + 40, 40, CYAN, INK, 5)


def crickets(c, lt, d, t):
    for i, (x, y) in enumerate(((620, 760), (900, 680))):
        with A.Pop(c, x, y, lt, d + i * 0.4, rot=-8 if i else 6) as ok:
            if ok:
                A.txt(c, "*CRICKETS*", x, y + 4 * math.sin(t * 9 + i), 44, GREEN, INK, 6)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    office(c, t)
    desk(c, 820)
    r_b = ben(c, 820, "neutral", "hold2", t)
    laptop(c, 820)
    desk(c, 820)
    bx0, by0 = r_b["head"][0], r_b["head"][1] - 160
    p = ease((lt - 0.9) / 1.0)
    happy = p > 0.95
    r_r = rico(c, 260, "happy", "happy" if happy else "point", t)
    hx, hy = r_r["rh"] if not happy else r_r["rh"]
    bx, by = bx0 + (hx - bx0) * p, by0 + (hy - 60 - by0) * p - 120 * math.sin(math.pi * p)
    bulb(c, bx, by, 1.0)
    tag(c, 540, 570, "1 YEAR", lt, 0.5, col=WHITE, bg=RED, size=52, rot=-5)
    s1 = seg(1, 3.23)
    if lt > s1 - 0.05:
        with A.Pop(c, 540, 1300, lt, s1) as ok:
            if ok:
                boss(c, 540, "think", "think", t, flip=False, s=0.9)
    qmark(c, 540, 770, lt, seg(2, 5.55), t)


def s_meet(c, lt, t):
    office(c, t)
    rico(c, 270, "happy", "wave", t)
    tag(c, 270, 700, "RICO", lt, seg(0, 0.05), col=SH_RED, size=60)
    tag(c, 200, 810, "LOUD", lt, seg(1, 1.16), size=44, rot=-6)
    tag(c, 350, 880, "FUNNY", lt, seg(1, 1.16) + 0.3, size=44, rot=5)
    desk(c, 800)
    ben(c, 800, "neutral", "hold2", t)
    laptop(c, 800)
    tag(c, 800, 640, "BEN", lt, seg(2, 3.34), col=rgb("#d99a16"), size=60)
    tag(c, 800, 750, "QUIET", lt, seg(3, 4.61), size=44)
    with A.Pop(c, 960, 860, lt, seg(3, 4.61) + 0.4) as ok:
        if ok:
            clock(c, 960, 860, 55, t, 1.0)
            A.txt(c, "11:47 PM", 960, 950, 36, CYAN, INK, 5)


def s_steal(c, lt, t):
    office(c, t)
    sw = seg(1, 2.82) - 0.15
    if lt < sw:
        table(c, 260, 860)
        rico(c, 380, "think", "think", t)
        r = ben(c, 720, "happy", "present", t)
        with A.Pop(c, 720, r["head"][1] - 160, lt, 0.3) as ok:
            if ok:
                bulb(c, 720, r["head"][1] - 160)
        table(c, 260, 860)
        tag(c, 560, 1250, "LUNCH", lt, 0.1, size=40)
    else:
        lt2 = lt - sw
        boss(c, 820, "happy", "neutral", t, flip=True)
        r = rico(c, 330, "happy", "present", t)
        bulb(c, r["rh"][0] + 10, r["rh"][1] - 70)
        tag(c, 820, 760, "WOW!", lt2, 0.6, col=GOLD, size=50)
        tag(c, 380, 700, "AS HIS OWN", lt, seg(2, 5.24), col=WHITE, bg=RED, size=58, rot=-6)


def s_mock(c, lt, t):
    office(c, t)
    ben(c, 800, "sad", "neutral", t)
    rico(c, 300, "happy", "laugh", t)
    with A.Pop(c, 300, 830, lt, 0.2) as ok:
        if ok:
            A.txt(c, "HA HA!", 300 + 6 * math.sin(t * 18), 830, 70, GOLD, INK, 8)
    say(c, 470, 640, ["RELAX, BRO.", "WE'RE A TEAM."], lt, seg(1, 2.56), size=56, tail=(-1, 1))


def s_promo(c, lt, t):
    office(c, t)
    r = rico(c, 280, "happy", "happy", t)
    for k in range(6):
        p = (t * 0.9 + k / 6) % 1
        bf.star(c, 280 + 160 * math.cos(k * 1.05 + t), 860 - 90 * p, 24, (1, 0.85, 0.3, 1 - p))
    tag(c, 210, 730, "PRAISE", lt, seg(0, 0.05), col=GOLD, size=46, rot=-5)
    with A.Pop(c, 470, 1010, lt, seg(1, 1.56)) as ok:
        if ok:
            for k in range(3):
                A.cash(c, 470, 1040 - k * 26, 0.75, rot=-6 + k * 5)
            A.txt(c, "BONUS", 470, 950, 42, GREEN, INK, 5)
    with A.Pop(c, 600, 590, lt, seg(2, 2.33)) as ok:
        if ok:
            A.rrect(c, 460, 540, 280, 100, 14)
            A.fill_stroke(c, GOLD, INK, 7)
            A.txt(c, "BIG OFFICE", 600, 590, 50, INK, None)
    desk(c, 830, w=220)
    rb = ben(c, 830, "sad", "hold2", t)
    laptop(c, 830)
    tag(c, 830, 760, "NOTHING", lt, seg(3, 3.46), col=WHITE, bg=rgb("#5b6478"), size=50)
    s4 = seg(4, 4.71)
    with A.Pop(c, 950, 860, lt, s4) as ok:
        if ok:
            A.bubble(c, 950, 860, 150, 100, tail=(-1, 1))
            A.txt(c, "...", 950, 850, 60, INK, None)


def s_ready(c, lt, t):
    office(c, t, moon=True)
    with A.Pop(c, 290, 780, lt, 0.05) as ok:
        if ok:
            A.rrect(c, 90, 600, 400, 340, 16)
            A.fill_stroke(c, rgb("#10183a"), CYAN, 6)
            n = int(1 + 8 * ease(lt / 2.6))
            pts = [(150 + (i % 3) * 140, 670 + (i // 3) * 100) for i in range(9)]
            for i in range(n - 1):
                SS.line(c, [pts[i], pts[i + 1]], 4, (CYAN[0], CYAN[1], CYAN[2], 0.7))
            for i in range(n):
                bulb(c, pts[i][0], pts[i][1], 0.5)
            A.txt(c, "MY WORK", 290, 975, 40, GOLD, INK, 5)
    desk(c, 760, w=320)
    ben(c, 760, "think", "hold2", t)
    laptop(c, 760, glow=0.5 + 0.5 * math.sin(t * 4))
    for k in range(4):
        A.rrect(c, 860, 1150 - 18 * (k + 1), 120, 16, 3)
        A.fill_stroke(c, WHITE, INK, 3)
    clock(c, 940, 860, 50, t * 8, 1.0)
    tag(c, 760, 720, "READY", lt, seg(1, 1.91), col=INK, bg=GOLD, size=58, rot=-4)


def s_meeting(c, lt, t):
    office(c, t)
    screen(c, lt, t, "chart")
    if lt < seg(2, 4.34) - 0.1:
        tag(c, 790, 610, "BIG MEETING", lt, seg(0, 0.05), col=WHITE, bg=PINK, size=50, rot=4)
    rico(c, 300, "happy", "present", t, s=0.95)
    turned = lt > seg(1, 2.7)
    boss(c, 760, "neutral", "neutral", t, flip=turned)
    ben(c, 950, "neutral", "neutral", t, s=0.9)
    table(c, 620, 1070)
    say(c, 640, 640, ["YOUR PLAN.", "EXPLAIN HOW IT WORKS."], lt, seg(2, 4.34), size=48, tail=(1, 1))


def s_fail(c, lt, t):
    office(c, t)
    screen(c, lt, t, "blank" if lt > seg(2, 3.2) else "chart")
    rico(c, 300, "shock", "shock", t, s=0.95, sweat=lt > 0.5)
    boss(c, 760, "think", "neutral", t, flip=True)
    ben(c, 950, "neutral", "neutral", t, s=0.9)
    table(c, 620, 1070)
    with A.Pop(c, 470, 880, lt, 0.5) as ok:
        if ok:
            A.bubble(c, 470, 880, 170, 110, tail=(-1, 1))
            A.txt(c, "...", 470, 868, 64, INK, None)
    crickets(c, lt, seg(1, 1.93), t)


def s_ben(c, lt, t):
    office(c, t)
    k = ease((lt - seg(1, 1.37)) / 2.6)
    screen(c, lt, t, "steps", k)
    rico(c, 300, "sad", "neutral", t, s=0.9, sweat=True)
    silent = lt > seg(2, 4.09)
    boss(c, 600, "shock" if silent else "neutral", "neutral", t, flip=True)
    up = ease(lt / 0.5)
    ben(c, 900, "happy", "point" if lt > 0.6 else "neutral", t, flip=True, y=1300 + 40 * (1 - up))
    table(c, 600, 1070)
    tag(c, 900, 760, "NO NOTES", lt, seg(1, 1.37) + 1.0, size=44, col=GREEN)
    big(c, "SILENCE", 760, 640, 110, WHITE, lt, seg(2, 4.09))


def s_end(c, lt, t):
    office(c, t)
    rico(c, 250, "sad", "neutral", t, sweat=True)
    boss(c, 540, "think", "neutral", t, flip=True)
    ben(c, 840, "neutral", "neutral", t)
    qmark(c, 540, 700, lt, seg(1, 1.76), t)


FN = {"hook": s_hook, "meet": s_meet, "steal": s_steal, "mock": s_mock, "promo": s_promo, "ready": s_ready,
      "meeting": s_meeting, "fail": s_fail, "ben": s_ben, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

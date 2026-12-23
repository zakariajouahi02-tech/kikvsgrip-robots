"""Scenes de « Who gets your 100% ? » (style nuit neon Red Kop : Tony, son fils et sa batterie)."""
import math

import anim as A
import bf
from bf import SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, SH_RED, SH_YEL, SH_GREY, SH_GREEN, SH_PURP, SH_BLUE, tag, big, say, qmark, ease, rgb
from scenes_bureau import office, desk, laptop, table

SEG = []


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def P(c, x, mood, pose, shirt, t, flip=False, s=1.0, y=1300, **kw):
    return bf.person(c, x, y, mood, pose, shirt, s=s, flip=flip, t=t, night=True, **kw)


def tony(c, x, mood="happy", pose="neutral", t=0.0, flip=False, **kw):
    return P(c, x, mood, pose, SH_BLUE, t, flip, **kw)


def son(c, x, mood="happy", pose="neutral", t=0.0, flip=True, **kw):
    return P(c, x, mood, pose, SH_YEL, t + 0.4, flip, s=0.62, **kw)


def battery(c, x, y, pct, t, s=1.0):
    w, h = 170 * s, 80 * s
    col = GREEN if pct > 50 else (GOLD if pct > 20 else RED)
    if pct <= 5 and math.sin(t * 9) < 0:
        col = (0.5, 0.1, 0.1, 1)
    A.rrect(c, x - w / 2, y - h / 2, w, h, 14 * s)
    A.fill_stroke(c, rgb("#10183a"), WHITE, 7 * s)
    A.rrect(c, x + w / 2, y - h / 5, 14 * s, 2 * h / 5, 4 * s)
    A.fill_stroke(c, WHITE, WHITE, 2)
    fw = (w - 22 * s) * max(0.03, pct / 100)
    A.rrect(c, x - w / 2 + 11 * s, y - h / 2 + 11 * s, fw, h - 22 * s, 8 * s)
    A.fill_stroke(c, col, col, 1)
    A.txt(c, f"{int(round(pct))}%", x, y + 4 * s, 44 * s, WHITE, INK, 6)


def bat_over(c, r, pct, t):
    hx, hy = r["head"]
    battery(c, hx, hy - 150, pct, t)


def paper(c, x, y, w, h, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    A.rrect(c, -w / 2, -h / 2, w, h, 10)
    A.fill_stroke(c, rgb("#fffdf5"), INK, 7)
    c.restore()


def kid_fig(c, x, y, col, s=1.0, mood="happy", lying=False):
    """bonhomme dessine au crayon (trait tremble)."""
    if lying:
        SS.line(c, [(x - 90 * s, y), (x + 40 * s, y + 4 * s)], 9 * s, col)
        SS.circle(c, x + 75 * s, y - 6 * s, 30 * s, stroke=col, width=7 * s)
        SS.line(c, [(x + 62 * s, y - 8 * s), (x + 74 * s, y - 8 * s)], 5 * s, col)
        SS.line(c, [(x + 82 * s, y - 8 * s), (x + 94 * s, y - 8 * s)], 5 * s, col)
        return
    SS.circle(c, x, y - 120 * s, 32 * s, stroke=col, width=7 * s)
    SS.line(c, [(x, y - 88 * s), (x + 3 * s, y - 20 * s)], 8 * s, col)
    SS.line(c, [(x - 40 * s, y - 70 * s), (x + 42 * s, y - 66 * s)], 8 * s, col)
    SS.line(c, [(x - 30 * s, y + 30 * s), (x + 3 * s, y - 20 * s), (x + 32 * s, y + 30 * s)], 8 * s, col)
    SS.circle(c, x - 11 * s, y - 126 * s, 4 * s, fill=col)
    SS.circle(c, x + 11 * s, y - 126 * s, 4 * s, fill=col)
    if mood == "happy":
        c.set_line_width(5 * s)
        c.set_source_rgba(*col)
        c.arc(x, y - 116 * s, 14 * s, 0.2, math.pi - 0.2)
        c.stroke()


def couch(c, x, y, w=300, col=rgb("#7a4fd6")):
    A.rrect(c, x - w / 2, y - 120, w, 70, 20)
    A.fill_stroke(c, col, INK, 6)
    A.rrect(c, x - w / 2 - 20, y - 80, w + 40, 70, 20)
    A.fill_stroke(c, col, INK, 6)
    for dx in (-w / 2, w / 2):
        SS.line(c, [(x + dx, y - 10), (x + dx, y)], 10, INK)


def phone_glow(c, x, y):
    for r, a in ((60, 0.12), (35, 0.25)):
        SS.circle(c, x, y, r, fill=(0.35, 0.88, 1.0, a))
    A.rrect(c, x - 16, y - 28, 32, 56, 6)
    A.fill_stroke(c, CYAN, INK, 4)


def house(c):
    for wdt, al in ((14, 0.10), (5, 0.6)):
        c.set_source_rgba(1, 0.75, 0.4, al)
        c.set_line_width(wdt)
        c.move_to(80, 1300)
        c.line_to(80, 760)
        c.line_to(540, 520)
        c.line_to(1000, 760)
        c.line_to(1000, 1300)
        c.stroke()
    SS.line(c, [(0, 1300), (1080, 1300)], 6, (1, 0.75, 0.4, 0.8))


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    office(c, t)
    P(c, 170, "happy", "laugh", SH_GREY, t, s=0.9, tie=True)
    tony(c, 400, "happy", "happy", t)
    with A.Pop(c, 800, 900, lt, seg(1, 2.02), rot=6) as ok:
        if ok:
            paper(c, 800, 900, 380, 300, rot=6)
            A.txt(c, "?", 800, 910 + 6 * math.sin(t * 5), 200, PINK, INK, 10)
    tag(c, 400, 620, "EVERYBODY'S FAVORITE", lt, 0.3, col=GOLD, size=42)


def s_meet(c, lt, t):
    office(c, t)
    r = tony(c, 540, "happy", "wave", t)
    tag(c, 540, 600, "TONY", lt, 0.05, col=SH_BLUE, size=60)
    with A.Pop(c, 540, r["head"][1] - 150, lt, seg(1, 0.88)) as ok:
        if ok:
            bat_over(c, r, 100, t)


def s_work(c, lt, t):
    office(c, t)
    desk(c, 540, w=340)
    laptop(c, 540)
    pct = 100 - 30 * ease(lt / 6.0)
    r = tony(c, 540, "happy", "present", t)
    bat_over(c, r, pct, t)
    for k, (x, sh) in enumerate(((210, SH_GREY), (870, SH_PURP))):
        P(c, x, "happy" if lt > seg(2, 4.35) else "think", "neutral", sh, t + k, flip=k == 1, s=0.9)
        if lt < seg(2, 4.35):
            A.txt(c, "?", x, 760 + 6 * math.sin(t * 5 + k), 90, PINK, INK, 6)
        else:
            with A.Pop(c, x, 760, lt, seg(2, 4.35) + 0.15 * k) as ok:
                if ok:
                    SS.line(c, [(x - 30, 760), (x - 6, 785), (x + 36, 735)], 14, GREEN)
    if seg(1, 2.46) < lt < seg(2, 4.35):
        with A.Pop(c, 540, 650, lt, seg(1, 2.46)) as ok:
            if ok:
                A.txt(c, "HA HA!", 540, 650, 70, GOLD, INK, 8)


def s_friends(c, lt, t):
    office(c, t)
    A.rrect(c, 90, 560, 380, 240, 16)
    A.fill_stroke(c, rgb("#10183a"), CYAN, 7)
    for k in range(5):
        SS.circle(c, 160 + k * 60, 700 + 30 * math.sin(t * 4 + k), 14, fill=PINK if k % 2 else CYAN)
    A.txt(c, "GAME ON", 280, 610, 40, GOLD, None)
    pct = 70 - 52 * ease(lt / 5.5)
    for k, (x, sh) in enumerate(((180, SH_RED), (360, SH_PURP))):
        P(c, x, "happy", "laugh" if k == 0 else "happy", sh, t + k, s=0.9)
    r = tony(c, 760, "neutral", "hold", t, flip=True)
    hx, hy = r["rh"]
    A.rrect(c, hx - 24, hy - 76, 48, 76, 8)
    A.fill_stroke(c, rgb("#ffb347"), INK, 5)
    bat_over(c, r, pct, t)
    say(c, 300, 900, ["ONE MORE GAME, BRO!"], lt, seg(1, 2.01), size=44, tail=(1, 1))


def s_home(c, lt, t):
    house(c)
    x = 300 + 120 * ease(lt / 1.4)
    r = tony(c, x, "sad", "walk" if lt < 1.4 else "neutral", t)
    bat_over(c, r, 2, t)
    s1 = seg(1, 2.22)
    if lt > s1 - 0.1:
        with A.Pop(c, 800, 1300, lt, s1) as ok:
            if ok:
                rs = son(c, 800, "happy", "wave", t)
                SS.circle(c, 870, 1270, 26, fill=RED, stroke=INK, width=5)
        say(c, 800, 860, ["PLAY?"], lt, s1 + 0.3, size=50, tail=(-1, 1))
    say(c, 470, 640, ["NOT TONIGHT, BUDDY."], lt, seg(2, 3.6), size=46, tail=(-1, 1))


def s_score(c, lt, t):
    house(c)
    couch(c, 300, 1300)
    tony(c, 300, "neutral", "sit", t, y=1240, s=0.9)
    phone_glow(c, 360, 1050)
    son(c, 800, "sad", "neutral", t)
    with A.Pop(c, 780, 760, lt, 0.2) as ok:
        if ok:
            A.rrect(c, 640, 640, 280, 220, 12)
            A.fill_stroke(c, rgb("#fffdf5"), INK, 6)
            n = int(1 + 11 * ease(lt / 3.4))
            for i in range(n):
                g, j = divmod(i, 5)
                xx = 680 + g * 80 + j * 14
                if j < 4:
                    SS.line(c, [(xx, 690), (xx + 3, 800)], 7, RED)
                else:
                    SS.line(c, [(xx - 62, 760), (xx + 4, 720)], 7, RED)


def s_nights(c, lt, t):
    house(c)
    couch(c, 300, 1300)
    tony(c, 300, "neutral", "sit", t, y=1240, s=0.9)
    phone_glow(c, 360, 1050)
    days = ("MON", "TUE", "WED", "THU", "FRI")
    n = min(len(days) - 1, int(lt / 0.95))
    A.rrect(c, 640, 560, 340, 300, 16)
    A.fill_stroke(c, WHITE, INK, 7)
    A.rrect(c, 640, 560, 340, 80, 16)
    A.fill_stroke(c, RED, INK, 7)
    A.txt(c, days[n], 810, 600, 54, WHITE, None)
    c.save()
    c.translate(810, 740)
    c.rotate(math.radians(-10))
    A.rrect(c, -150, -40, 300, 80, 10)
    c.set_source_rgba(0.9, 0.2, 0.25, 0.9)
    c.set_line_width(7)
    c.stroke()
    A.txt(c, "NOT TONIGHT", 0, 0, 46, RED, None)
    c.restore()
    son(c, 820 + 40 * math.sin(lt), "sad", "walk", t)


def s_drawing(c, lt, t):
    house(c)
    with A.Pop(c, 540, 900, lt, 0.2, rot=-3) as ok:
        if ok:
            paper(c, 540, 900, 760, 600, rot=-3)
            if lt > seg(1, 2.48) - 0.05:
                with A.Pop(c, 540, 660, lt, seg(1, 2.48)) as ok2:
                    if ok2:
                        A.txt(c, "MY FAMILY", 540, 660, 90, rgb("#e8333f"), None)
    son(c, 900, "neutral", "neutral", t, flip=True)


def s_reveal(c, lt, t):
    house(c)
    paper(c, 540, 900, 760, 600, rot=-3)
    A.txt(c, "MY FAMILY", 540, 660, 90, rgb("#e8333f"), None)
    with A.Pop(c, 300, 1000, lt, 0.2) as ok:
        if ok:
            kid_fig(c, 300, 1020, rgb("#d6336c"), 1.0)
    with A.Pop(c, 480, 1080, lt, 1.2) as ok:
        if ok:
            SS.ellipse(c, 480, 1060, 60, 34, stroke=rgb("#8a5a35"), width=7)
            SS.circle(c, 535, 1030, 22, stroke=rgb("#8a5a35"), width=7)
            c.set_line_width(5)
            c.set_source_rgba(*rgb("#8a5a35"))
            c.arc(535, 1036, 10, 0.2, math.pi - 0.2)
            c.stroke()
    s1 = seg(1, 3.42)
    with A.Pop(c, 740, 1000, lt, s1) as ok:
        if ok:
            A.rrect(c, 600, 985, 300, 80, 16)
            c.set_source_rgba(*rgb("#7a4fd6"))
            c.set_line_width(8)
            c.stroke()
            kid_fig(c, 735, 975, rgb("#1d2a5c"), 1.45, lying=True)
            A.rrect(c, 840, 905, 34, 54, 6)
            c.set_source_rgba(*rgb("#59b8ff"))
            c.fill()
            A.txt(c, "Z z z", 760, 870, 56, rgb("#1d2a5c"), None)


def s_end(c, lt, t):
    house(c)
    r = tony(c, 360, "sad", "neutral", t)
    son(c, 700, "neutral", "neutral", t)
    battery(c, 540, 640, 100, t)
    qmark(c, 860, 760, lt, seg(1, 3.01), t)


FN = {"hook": s_hook, "meet": s_meet, "work": s_work, "friends": s_friends, "home": s_home, "score": s_score,
      "nights": s_nights, "drawing": s_drawing, "reveal": s_reveal, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

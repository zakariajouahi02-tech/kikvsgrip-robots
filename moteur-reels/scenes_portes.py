"""Scenes de « Two Doors » (style jour : Mike prend la porte facile, Dre la porte difficile)."""
import math

import cairocffi as cairo

import anim as A
import bf
from bf import SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, SH_RED, SH_YEL, SH_GREY, SH_PURP, SH_BLUE, tag, big, say, qmark, ease, person, rgb

SEG = []
_BG = {}
W, H = A.W, A.H
GOLD_D = rgb("#d99a16")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def _surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def bg_field():
    s, c = _surf()
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgba(0, *rgb("#7fc8f8"))
    g.add_color_stop_rgba(1, *rgb("#d9f1ff"))
    c.set_source(g)
    c.paint()
    SS.circle(c, 900, 560, 60, fill=rgb("#fff3a8"))
    for x, y, sc in ((80, 540, 0.9), (600, 620, 0.7)):
        bf._cloud(c, x, y, sc)
    c.set_source_rgba(*rgb("#8bc86a"))
    c.move_to(0, 1160)
    c.curve_to(300, 1120, 700, 1180, W, 1130)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.fill()
    return bf._bgr(s)


def bg_room(top, bot, floor):
    s, c = _surf()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb(top))
    g.add_color_stop_rgba(1, *rgb(bot))
    c.set_source(g)
    c.paint()
    c.set_source_rgba(*rgb(floor))
    c.rectangle(0, 1300, W, H - 1300)
    c.fill()
    return bf._bgr(s)


def fond_scene(sid):
    key = {"mike": "party", "dre": "study", "narrow": "hall", "wide": "hall"}.get(sid, "field")
    if key not in _BG:
        _BG[key] = {"field": bg_field, "party": lambda: bg_room("#3a1d6e", "#6b2fa0", "#2a1450"),
                    "study": lambda: bg_room("#c9c2b5", "#e8e1d4", "#8a6a4a"),
                    "hall": lambda: bg_room("#e9e4dc", "#d6cfc4", "#8a6a4a")}[key]()
    return _BG[key]


# ---------------------------------------------------------------- portes
def gold_door(c, t, open_k=0.0, x=300, top=740, w=280, bot=1240, back_text=None):
    for k in range(7):
        a = k * 0.9 + t * 0.6
        rr = 190 + 20 * math.sin(t * 3 + k)
        SS.line(c, [(x + 120 * math.cos(a), (top + bot) / 2 + 120 * math.sin(a)),
                    (x + rr * math.cos(a), (top + bot) / 2 + rr * math.sin(a))], 6, (1, 0.85, 0.3, 0.5))
    c.move_to(x - w / 2, bot)
    c.line_to(x - w / 2, top + w / 2)
    c.arc(x, top + w / 2, w / 2, math.pi, 0)
    c.line_to(x + w / 2, bot)
    c.close_path()
    A.fill_stroke(c, GOLD if not back_text else rgb("#c9a227"), INK, 9)
    if open_k > 0:
        c.save()
        c.move_to(x - w / 2 + 20, bot)
        c.line_to(x - w / 2 + 20, top + w / 2)
        c.arc(x, top + w / 2, w / 2 - 20, math.pi, 0)
        c.line_to(x + w / 2 - 20, bot)
        c.close_path()
        c.set_source_rgba(1, 0.95, 0.7, open_k)
        c.fill()
        c.restore()
    else:
        for yy in (top + w / 2 + 40, top + w / 2 + 200):
            A.rrect(c, x - w / 2 + 40, yy, w - 80, 120, 14)
            c.set_source_rgba(*GOLD_D)
            c.set_line_width(6)
            c.stroke()
        SS.circle(c, x + w / 2 - 40, (top + bot) / 2 + 60, 14, fill=WHITE, stroke=INK, width=4)
    if back_text:
        for i, ln in enumerate(back_text[0].split("|")):
            A.txt(c, ln, x, (top + bot) / 2 + 10 + i * 70, 62, back_text[1], INK, 7)


def heavy_door(c, open_k=0.0, x=780, top=1000, w=190, bot=1240, back_text=None):
    A.rrect(c, x - w / 2, top, w, bot - top, 8)
    A.fill_stroke(c, rgb("#5c3a24") if not back_text else rgb("#7a5a40"), INK, 8)
    if open_k > 0:
        A.rrect(c, x - w / 2 + 14, top + 14, (w - 28), bot - top - 14, 4)
        c.set_source_rgba(0.12, 0.1, 0.1, open_k)
        c.fill()
    else:
        for yy in (top + 50, bot - 60):
            c.rectangle(x - w / 2, yy, w, 18)
            A.fill_stroke(c, rgb("#6b7280"), INK, 4)
            for rx in (x - w / 2 + 20, x + w / 2 - 20):
                SS.circle(c, rx, yy + 9, 5, fill=INK)
        SS.circle(c, x + w / 2 - 30, (top + bot) / 2, 11, fill=rgb("#6b7280"), stroke=INK, width=4)
    if back_text:
        for i, ln in enumerate(back_text[0].split("|")):
            A.txt(c, ln, x, (top + bot) / 2 - 25 + i * 55, 48, back_text[1], INK, 6)


def notes(c, x, y, t):
    for k in range(3):
        p = (t * 0.8 + k / 3) % 1
        bf.note(c, x + 60 * p * (1 if k % 2 else -1), y - 160 * p, 1.0, (PINK[0], PINK[1], PINK[2], 1 - p))


def mike(c, x, mood="happy", pose="neutral", t=0.0, flip=False, s=0.85, y=1360, **kw):
    return person(c, x, y, mood, pose, SH_RED, s=s, flip=flip, t=t, **kw)


def dre(c, x, mood="neutral", pose="neutral", t=0.0, flip=True, s=0.85, y=1360, **kw):
    return person(c, x, y, mood, pose, SH_YEL, s=s, flip=flip, t=t + 0.5, **kw)


def both_doors(c, t, gopen=0.0, hopen=0.0):
    gold_door(c, t, gopen)
    notes(c, 300, 760, t)
    heavy_door(c, hopen)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    both_doors(c, t)
    mike(c, 450, "happy", "point", t, flip=True)
    dre(c, 640, "think", "think", t)
    qmark(c, 540, 640, lt, seg(1, 2.3), t)


def s_doors(c, lt, t):
    both_doors(c, t)
    tag(c, 300, 700, "EASY NOW", lt, seg(0, 0.05), col=INK, bg=GOLD, size=56)
    tag(c, 780, 930, "HARD NOW", lt, seg(2, 3.2), col=WHITE, bg=rgb("#5c3a24"), size=48)
    mike(c, 450, "happy", "neutral", t, flip=True)
    dre(c, 640, "neutral", "neutral", t)


def s_choose(c, lt, t):
    s1 = seg(1, 2.3)
    gopen = ease(lt / 0.6)
    hopen = ease((lt - s1) / 0.8)
    both_doors(c, t, gopen, hopen)
    p = ease((lt - 0.2) / 1.2)
    if p < 0.98:
        mike(c, 450 - 150 * p, "happy", "walk", t, flip=True, s=0.85 - 0.25 * p, y=1360 - 110 * p)
    q = ease((lt - s1) / 1.4)
    dre(c, 640 + 140 * q, "neutral", "present" if q > 0.2 else "neutral", t, flip=False, s=0.85 - 0.15 * q, y=1360 - 90 * q)


def s_mike(c, lt, t):
    SS.circle(c, 540, 600, 60, fill=rgb("#c9d3dc"), stroke=INK, width=6)
    for k in range(8):
        a = k * math.pi / 4 + t
        SS.line(c, [(540, 600), (540 + 400 * math.cos(a), 600 + 400 * math.sin(a))], 30, (1, 0.4 + 0.3 * (k % 2), 0.8, 0.10))
    bf.speaker(c, 120, 1300, t, 0.9)
    for k, (x, lab) in enumerate(((800, "SALE"), (930, "NEW"))):
        with A.Pop(c, x, 1180, lt, 0.4 + k * 0.3) as ok:
            if ok:
                A.rrect(c, x - 55, 1100, 110, 140, 12)
                A.fill_stroke(c, PINK if k else CYAN, INK, 6)
                A.txt(c, lab, x, 1170, 36, WHITE, INK, 4)
    person(c, 480, 1300, "happy", "dance", SH_RED, s=1.0, t=t, shades=True)
    say(c, 560, 760, ["BRO, WHY MAKE", "LIFE HARD?"], lt, seg(1, 3.0), size=54, tail=(-1, 1))


def s_dre(c, lt, t):
    # reveil qui sonne
    sh = 6 * math.sin(t * 40) if lt < 1.2 else 0
    SS.circle(c, 200 + sh, 760, 70, fill=WHITE, stroke=INK, width=7)
    A.txt(c, "5:00", 200 + sh, 760, 44, RED, None)
    for sx in (-1, 1):
        SS.circle(c, 200 + sh + sx * 50, 690, 22, fill=GOLD, stroke=INK, width=5)
    A.desk(c, 640, 1300, 1.6)
    A.rrect(c, 520, 1045, 120, 60, 6)
    A.fill_stroke(c, rgb("#3f8de0"), INK, 5)
    A.txt(c, "CLASS", 580, 1075, 26, WHITE, None)
    person(c, 760, 1300, "think", "hold", SH_YEL, s=1.0, t=t)
    # tirelire qui se remplit
    SS.ellipse(c, 880, 1220, 80, 60, fill=PINK, stroke=INK, width=6)
    n = int(1 + 6 * ease(lt / 4.0))
    for k in range(n):
        A.coin(c, 840 + (k % 3) * 40, 1130 - (k // 3) * 36, 20)
    tag(c, 540, 640, "APPLAUSE: 0", lt, seg(1, 4.0), col=WHITE, bg=rgb("#6b7280"), size=56, rot=-4)


def s_secret(c, lt, t):
    gold_door(c, t, 0.0, back_text=("? ? ?", rgb("#5c3a24")))
    heavy_door(c, 0.0, back_text=("? ? ?", WHITE))
    tag(c, 540, 660, "THE OTHER SIDE", lt, 0.2, size=52)
    qmark(c, 540, 900, lt, seg(1, 1.8), t, size=200)


def hallway(c, k, sky=0.0):
    """couloir en perspective ; k < 1 retrecit, k > 1 s'elargit."""
    cx, cy = 540, 900
    hw, hh = 300 * k, 360 * k
    fw, fh = 110 * k, 140 * k
    for pts, col in ((((0, 1600), (cx - hw, cy + hh), (cx - fw, cy + fh), (0, 400)), rgb("#c7bfb2")),
                     (((W, 1600), (cx + hw, cy + hh), (cx + fw, cy + fh), (W, 400)), rgb("#bdb4a6")),
                     (((0, 400), (cx - fw, cy - fh), (cx + fw, cy - fh), (W, 400)), rgb("#ddd6cb"))):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        A.fill_stroke(c, col, INK, 5)
    A.rrect(c, cx - fw, cy - fh, 2 * fw, 2 * fh, 4)
    if sky > 0:
        g = cairo.LinearGradient(0, cy - fh, 0, cy + fh)
        g.add_color_stop_rgba(0, 0.5, 0.78, 0.97, 1)
        g.add_color_stop_rgba(1, 0.85, 0.95, 1, 1)
        c.set_source(g)
        c.fill_preserve()
    else:
        c.set_source_rgba(0.2, 0.18, 0.2, 1)
        c.fill_preserve()
    c.set_line_width(5)
    c.set_source_rgba(*INK)
    c.stroke()


def s_narrow(c, lt, t):
    k = 1.0 - 0.45 * ease(lt / 5.0)
    hallway(c, k)
    person(c, 540, 1330, "sad", "walk", SH_RED, s=0.9 * (0.75 + 0.25 * k), t=t)
    for i in range(6):
        p = ((lt - seg(1, 2.6)) * 0.6 + i / 6) % 1 if lt > seg(1, 2.6) else -1
        if p >= 0:
            x = 200 + i * 130
            y = 500 + 700 * p
            c.save()
            c.translate(x, y)
            c.rotate(math.sin(t * 3 + i) * 0.4)
            A.rrect(c, -50, -36, 100, 72, 6)
            A.fill_stroke(c, WHITE, INK, 4)
            A.txt(c, "BILL", 0, -8, 28, RED, None)
            A.txt(c, "$$$", 0, 18, 22, INK, None)
            c.restore()


def s_wide(c, lt, t):
    k = 1.0 + 0.9 * ease(lt / 3.6)
    sky = ease((lt - seg(1, 1.8)) / 0.8)
    hallway(c, k, sky)
    if sky > 0:
        SS.circle(c, 600, 820, 40 * sky, fill=rgb("#fff3a8"))
    person(c, 540, 1330, "happy", "walk" if lt < 3 else "happy", SH_YEL, s=0.95, t=t)


def s_backs(c, lt, t):
    s1 = seg(1, 2.6)
    gold_door(c, t, 0.0, back_text=("HARD|LATER", RED) if lt > 0.3 else ("? ? ?", rgb("#5c3a24")))
    heavy_door(c, 0.0, back_text=("EASY|LATER", GREEN) if lt > s1 else ("? ? ?", WHITE))
    if lt > 0.3:
        mike(c, 560, "sad", "neutral", t, flip=True)
    if lt > s1:
        dre(c, 970, "happy", "happy", t)


def s_end(c, lt, t):
    both_doors(c, t)
    tag(c, 300, 700, "EASY NOW", lt, 0.1, col=INK, bg=GOLD, size=50)
    tag(c, 780, 930, "HARD NOW", lt, 0.25, col=WHITE, bg=rgb("#5c3a24"), size=44)
    person(c, 540, 1380, "think", "think", SH_GREY, s=0.9, t=t)
    tag(c, 540, 945, "YOU", lt, 0.4, size=44)
    qmark(c, 540, 820, lt, seg(1, 2.0), t, size=180)


FN = {"hook": s_hook, "doors": s_doors, "choose": s_choose, "mike": s_mike, "dre": s_dre, "secret": s_secret,
      "narrow": s_narrow, "wide": s_wide, "backs": s_backs, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

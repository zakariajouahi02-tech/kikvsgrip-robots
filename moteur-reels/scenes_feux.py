"""Scenes de « Fireworks or Campfire » (style clair, deux couples : le feu d'artifice et le feu de camp)."""
import math

import cairocffi as cairo
import numpy as np

import anim as A
import bf
from bf import SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, SH_RED, SH_GREEN, SH_YEL, SH_GREY, tag, big, say, qmark, ease, person, rgb

SEG = []
_BG = {}
W, H = A.W, A.H
DRESS_F, DRESS_C = rgb("#ff5fa2"), rgb("#ffc93a")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def _bg(top, bot, ground, ground2, snowy=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1150)
    g.add_color_stop_rgba(0, *rgb(top))
    g.add_color_stop_rgba(1, *rgb(bot))
    c.set_source(g)
    c.paint()
    rs = np.random.RandomState(3)
    for _ in range(40):
        SS.circle(c, rs.uniform(0, W), rs.uniform(480, 950), rs.uniform(1.5, 3.5), fill=(1, 1, 1, 0.6))
    c.set_source_rgba(*rgb(ground))
    c.move_to(0, 1120)
    c.curve_to(350, 1080, 700, 1150, W, 1100)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.fill()
    c.set_source_rgba(*rgb(ground2))
    c.rectangle(0, 1300, W, H - 1300)
    c.fill()
    if snowy:
        for x in range(0, W, 140):
            SS.ellipse(c, x + 60, 1118, 80, 14, fill=(1, 1, 1, 0.9))
    return bf._bgr(s)


def fond_scene(sid):
    key = {"dark": "night", "winter": "winter", "warm": "winter", "end": "winter"}.get(sid, "dusk")
    if key not in _BG:
        _BG[key] = {"dusk": lambda: _bg("#2d3366", "#f2a27a", "#6f9a55", "#5c8447"),
                    "night": lambda: _bg("#0d1024", "#25284a", "#2c3a2a", "#222e20"),
                    "winter": lambda: _bg("#3a4a72", "#aab8d0", "#eef3f8", "#dfe7f0", snowy=True)}[key]()
    return _BG[key]


# ---------------------------------------------------------------- feux
def fireworks(c, t, cx, cy, spread=1.0, alpha=1.0, n=3):
    cols = (GOLD, PINK, CYAN, rgb("#ff8c42"))
    for b in range(n):
        period = 1.6
        ph = ((t + b * 0.55) % period) / period
        bx = cx + (b - (n - 1) / 2) * 150 * spread + 30 * math.sin(b * 3.1 + math.floor((t + b * 0.55) / period))
        by = cy - 60 * (b % 2)
        r = 40 + 160 * ease(ph) * spread
        a = (1 - ph) * alpha
        col = cols[b % 4]
        for k in range(14):
            ang = k * 2 * math.pi / 14 + b
            x1, y1 = bx + r * 0.6 * math.cos(ang), by + r * 0.6 * math.sin(ang)
            x2, y2 = bx + r * math.cos(ang), by + r * math.sin(ang)
            SS.line(c, [(x1, y1), (x2, y2)], 7, (col[0], col[1], col[2], a))
            SS.circle(c, x2, y2, 6, fill=(1, 1, 1, a))


def campfire(c, x, y, t, s=1.0, glow=1.0):
    for r, a in ((190, 0.10), (120, 0.16)):
        SS.circle(c, x, y - 40 * s, r * s, fill=(1, 0.7, 0.3, a * glow))
    for rot in (-0.35, 0.35):
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        A.rrect(c, -95 * s, -18 * s, 190 * s, 36 * s, 14 * s)
        A.fill_stroke(c, bf.WOOD, INK, 5)
        c.restore()
    for k, (col, h, w) in enumerate(((rgb("#e8333f"), 150, 70), (rgb("#ff8c42"), 115, 55), (GOLD, 75, 36))):
        fl = 1 + 0.12 * math.sin(t * 9 + k * 2)
        hh, ww = h * s * fl * glow, w * s
        c.move_to(x - ww, y - 10 * s)
        c.curve_to(x - ww, y - hh * 0.5, x - ww * 0.2, y - hh * 0.7, x + 5 * math.sin(t * 7 + k) * s, y - hh)
        c.curve_to(x + ww * 0.2, y - hh * 0.7, x + ww, y - hh * 0.5, x + ww, y - 10 * s)
        c.close_path()
        A.fill_stroke(c, col, INK, 4)


def cup(c, x, y):
    c.save()
    c.translate(x, y)
    c.scale(1.7, 1.7)
    c.translate(-x, -y)
    A.rrect(c, x - 20, y - 40, 40, 40, 6)
    A.fill_stroke(c, WHITE, INK, 4)
    for k in range(2):
        SS.line(c, [(x - 6 + k * 12, y - 48), (x - 2 + k * 12, y - 70)], 4, (0.6, 0.6, 0.6, 0.7))
    c.restore()


def couple_f(c, t, x=180, mood="happy", pose_m="happy", pose_w="happy", s=0.85, apart=0.0, shiver=False):
    person(c, x - apart, 1330, mood, "shiver" if shiver else pose_m, SH_RED, s=s, t=t, flip=apart > 0)
    person(c, x + 170 + apart, 1330, mood, "shiver" if shiver else pose_w, DRESS_F, s=s * 0.95, t=t + 0.4, girl=True,
           flip=apart <= 0)


def couple_c(c, t, x=740, mood="happy", s=0.85):
    person(c, x, 1300, mood, "sit", SH_GREEN, s=s, t=t)
    person(c, x + 230, 1300, mood, "sit", DRESS_C, s=s * 0.95, t=t + 0.4, girl=True, flip=True)


def heart_count(c, x, y, label):
    c.save()
    c.translate(x - 70, y)
    r = 26
    c.move_to(0, r * 0.9)
    c.curve_to(-r * 1.4, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.45)
    c.curve_to(r * 0.6, -r * 1.3, r * 1.4, -r * 0.2, 0, r * 0.9)
    c.close_path()
    A.fill_stroke(c, RED, INK, 4)
    c.restore()
    A.txt(c, label, x + 20, y, 54, WHITE, INK, 6)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    fireworks(c, t, 280, 700)
    couple_f(c, t)
    campfire(c, 855, 1290, t, 0.8)
    couple_c(c, t)
    qmark(c, 540, 640, lt, seg(1, 4.13), t)


def s_meet(c, lt, t):
    fireworks(c, t, 280, 760, 0.8)
    couple_f(c, t)
    campfire(c, 855, 1290, t, 0.8)
    couple_c(c, t)
    tag(c, 270, 560, "FIREWORKS", lt, seg(0, 0.05), col=WHITE, bg=PINK, size=52)
    for k, lab in enumerate(("BIG GIFTS", "BIG POSTS", "BIG FIGHTS")):
        tag(c, 270, 650 + k * 70, lab, lt, seg(1, 1.88) + k * 0.35, size=34)
    tag(c, 830, 560, "CAMPFIRE", lt, seg(2, 5.04), col=WHITE, bg=rgb("#ff8c42"), size=52)
    tag(c, 830, 650, "SMALL. QUIET. WARM.", lt, seg(3, 7.23), size=34)


def s_show(c, lt, t):
    fireworks(c, t, 540, 700, 1.3, n=4)
    couple_f(c, t, x=455)
    for k, x in enumerate((140, 300, 780, 940)):
        A.rrect(c, x - 36, 1180 - 20 * (k % 2), 72, 120, 10)
        A.fill_stroke(c, INK, INK, 4)
        A.rrect(c, x - 28, 1190 - 20 * (k % 2), 56, 96, 6)
        A.fill_stroke(c, rgb("#59b8ff"), INK, 2)
    with A.Pop(c, 540, 1000, lt, 0.4) as ok:
        if ok:
            heart_count(c, 540, 1000, f"{int(2 + 48 * ease(lt / 3))}K")
    say(c, 760, 860, ["WOW.", "GOALS!"], lt, seg(1, 2.24), size=50, tail=(-1, 1))


def s_camp(c, lt, t):
    campfire(c, 540, 1290, t, 1.0)
    person(c, 330, 1300, "happy", "hold" if lt < seg(2, 6.23) else "sit", SH_GREEN, s=1.0, t=t)
    person(c, 760, 1300, "happy", "sit", DRESS_C, s=0.95, t=t + 0.4, girl=True, flip=True)
    if lt > seg(1, 2.24):
        cup(c, 440 + 160 * ease((lt - seg(1, 2.24)) / 1.0), 1080)
    tag(c, 540, 700, "EVERY SINGLE DAY", lt, seg(2, 5.15), col=INK, bg=GOLD, size=50)


def s_problem(c, lt, t):
    fireworks(c, t, 400, 720, 1.0, alpha=1 - 0.6 * ease(lt / 4))
    couple_f(c, t, x=360)
    qmark(c, 820, 760, lt, seg(1, 2.85), t)


def s_dark(c, lt, t):
    flash = max(0.0, 1 - lt / 0.6)
    fireworks(c, t, 540, 700, 1.8, alpha=max(0, 1 - lt / 2.5), n=5)
    if flash > 0:
        c.rectangle(0, 0, W, H)
        c.set_source_rgba(1, 1, 0.9, 0.5 * flash)
        c.fill()
    argue = lt > seg(2, 6.17)
    couple_f(c, t, x=420, mood="sad" if not argue else "shock", pose_m="point" if argue else "neutral",
             pose_w="point" if argue else "neutral", apart=40 if argue else 0)
    if seg(1, 3.62) < lt < seg(2, 6.17):
        for k, x in enumerate((380, 640)):
            with A.Pop(c, x, 900, lt, seg(1, 3.62) + 0.3 * k) as ok:
                if ok:
                    A.bubble(c, x, 900, 140, 90, tail=(1 if k == 0 else -1, 1))
                    A.txt(c, "...", x, 890, 56, INK, None)
    if argue:
        for k, (x, w_) in enumerate(((330, "#@!"), (720, "?!%"))):
            with A.Pop(c, x, 880, lt, seg(2, 6.17) + 0.2 * k) as ok:
                if ok:
                    A.bubble(c, x, 880, 170, 100, tail=(1 if k == 0 else -1, 1))
                    A.txt(c, w_, x, 870, 56, RED, None)


def s_winter(c, lt, t):
    for k, x in enumerate((190, 260, 860)):
        A.rrect(c, x - 18, 1230, 36, 80, 4)
        A.fill_stroke(c, rgb("#7a7f8c"), INK, 4)
        SS.line(c, [(x, 1230), (x + 4 * math.sin(t * 2 + k), 1180)], 3, (0.4, 0.4, 0.45, 0.6))
    couple_f(c, t, x=440, mood="sad", apart=90, shiver=True)
    bf.snow(c, t)


def s_warm(c, lt, t):
    campfire(c, 540, 1290, t, 1.0)
    person(c, 300, 1300, "happy", "sit", SH_GREEN, s=1.0, t=t)
    person(c, 780, 1300, "happy", "sit", DRESS_C, s=0.95, t=t + 0.4, girl=True, flip=True)
    p = (lt * 0.8) % 1
    if p < 0.6:
        q = ease(p / 0.6)
        c.save()
        c.translate(400 + 120 * q, 1150 + 110 * q)
        c.rotate(0.3)
        A.rrect(c, -60, -14, 120, 28, 10)
        A.fill_stroke(c, bf.WOOD, INK, 4)
        c.restore()
    yr = min(10, 1 + int(lt * 9 / max(1.0, seg(1, 4.04))))
    tag(c, 540, 660, f"YEAR {yr}", lt, 0.1, col=INK, bg=GOLD, size=56)
    tag(c, 540, 760, "STILL WARM", lt, seg(1, 4.04), col=WHITE, bg=rgb("#ff8c42"), size=50)
    bf.snow(c, t, n=40)


def s_end(c, lt, t):
    c.save()
    c.rectangle(0, 0, 540, H)
    c.clip()
    c.rectangle(0, 0, 540, H)
    c.set_source_rgba(0.05, 0.06, 0.12, 0.45)
    c.fill()
    couple_f(c, t, x=170, mood="sad", apart=40, shiver=True, s=0.75)
    c.restore()
    SS.line(c, [(540, 480), (540, 1400)], 6, (1, 1, 1, 0.8))
    campfire(c, 810, 1290, t, 0.75)
    person(c, 670, 1300, "happy", "sit", SH_GREEN, s=0.75, t=t)
    person(c, 950, 1300, "happy", "sit", DRESS_C, s=0.72, t=t + 0.4, girl=True, flip=True)
    qmark(c, 540, 700, lt, seg(1, 2.85), t)
    bf.snow(c, t, n=30)


FN = {"hook": s_hook, "meet": s_meet, "show": s_show, "camp": s_camp, "problem": s_problem, "dark": s_dark,
      "winter": s_winter, "warm": s_warm, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

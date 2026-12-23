"""« The Bridge » (sans voix) : il attend un pont des annees, le pont apparait seulement quand il avance. Bleu nuit."""
import math

import cairocffi as cairo
import numpy as np

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC, W, H

SEG = []
GY = 1150                    # dessus des falaises
XL0, XR = 380, 720           # bord de l'ile SAFE, bord de l'ile DREAM
PW = 56                      # largeur d'une planche
SA = 0.8
GOLD = P["gold"]


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, GY)
    g.add_color_stop_rgba(0, *P["sky0"])
    g.add_color_stop_rgba(1, *P["sky1"])
    c.set_source(g)
    c.paint()
    g = cairo.LinearGradient(0, GY, 0, H)
    g.add_color_stop_rgba(0, *rgb("#0A0F1C"))
    g.add_color_stop_rgba(0.4, *rgb("#03050A"))
    g.add_color_stop_rgba(1, *rgb("#000000"))
    c.rectangle(0, GY, W, H - GY)
    c.set_source(g)
    c.fill()
    rs = np.random.RandomState(5)
    for _ in range(80):
        circle(c, rs.uniform(0, W), rs.uniform(480, GY - 80), rs.uniform(1.2, 3.0), (1, 1, 1, rs.uniform(0.15, 0.55)))
    D._moon(c, 880, 610, 40)
    return D._to_bgr(s)


def cliffs(c, xl=XL0, glow=1.0, t=0.0):
    # ile SAFE (gauche)
    c.move_to(0, GY)
    c.line_to(xl, GY)
    c.line_to(xl - 40, GY + 120)
    c.line_to(xl - 20, H)
    c.line_to(0, H)
    c.close_path()
    c.set_source_rgba(*P["prop"])
    c.fill_preserve()
    c.set_source_rgba(*P["propline"])
    c.set_line_width(4)
    c.stroke()
    line(c, [(0, GY), (xl, GY)], 7, rgb("#6B7FA8"))
    # ile DREAM (droite)
    c.move_to(W, GY)
    c.line_to(XR, GY)
    c.line_to(XR + 40, GY + 140)
    c.line_to(XR + 20, H)
    c.line_to(W, H)
    c.close_path()
    c.set_source_rgba(*P["prop2"])
    c.fill_preserve()
    c.set_source_rgba(*GOLD[:3], 0.5)
    c.set_line_width(4)
    c.stroke()
    p = 0.85 + 0.15 * math.sin(t * 2.5)
    g = cairo.RadialGradient(900, GY - 60, 20, 900, GY - 60, 380)
    g.add_color_stop_rgba(0, *GOLD[:3], 0.45 * glow * p)
    g.add_color_stop_rgba(1, *GOLD[:3], 0)
    c.set_source(g)
    c.arc(900, GY - 60, 380, 0, 2 * math.pi)
    c.fill()
    line(c, [(XR, GY), (W, GY)], 5, GOLD[:3] + (0.9,))
    # petit arbre et lumiere sur l'ile DREAM
    line(c, [(930, GY), (930, GY - 120)], 12, rgb("#2A3350"))
    circle(c, 930, GY - 165, 70, rgb("#2E4A7A"))
    circle(c, 900, GY - 150, 50, rgb("#35558A"))
    circle(c, 820, GY - 40, 12, GOLD)


def plank(c, i, k=1.0, ghost=False):
    x = XL0 + 4 + i * (PW + 6)
    if ghost:
        c.set_dash([8, 8])
        c.set_line_width(4)
        c.set_source_rgba(*ACC[:3], 0.75)
        c.rectangle(x, GY - 2, PW, 22)
        c.stroke()
        c.set_dash([])
        return
    if k <= 0:
        return
    with_y = GY - 2 + 30 * (1 - k)
    rr(c, x, with_y, PW, 22, 5, ACC[:3] + (k,))
    rr(c, x + 6, with_y + 5, PW - 12, 6, 3, rgb("#DCE8FF")[:3] + (0.6 * k,))


NPL = int((XR - XL0) / (PW + 6)) + 1


def labels(c, lt):
    tagbox(c, 160, GY + 110, "SAFE", lt, 0.0, bg=rgb("#6B7FA8"), fg=rgb("#0B0E16"), size=42)
    tagbox(c, 900, GY + 110, "DREAM", lt, 0.15, bg=GOLD, size=46)


def s_hook(c, lt, t):
    cliffs(c, t=t)
    labels(c, lt)
    look = 0.15 * math.sin(t * 3)
    fig(c, 340, GY, D.pose(hd=(0.1 + look, 0)), hero=True, s=SA)


def s_wait(c, lt, t):
    cliffs(c, t=t)
    labels(c, lt)
    fig(c, 300, GY, D.SITFLOOR, hero=True, s=SA)
    yr = (1, 3, 7)[min(2, int(3 * lt / 2.2))]
    tagbox(c, 540, 640, f"YEAR {yr}", lt, 0.1, size=48)


def s_warn(c, lt, t):
    cliffs(c, t=t)
    labels(c, lt)
    fig(c, 90, GY, D.REACH, s=SA * 0.95)
    fig(c, 190, GY, D.STAND, s=SA * 0.95)
    fig(c, 320, GY, D.SITFLOOR, hero=True, s=SA)
    bubble(c, 300, 700, ["Too far.", "Stay safe."], lt, 0.15, size=44, tail=-1)


def s_shrink(c, lt, t):
    k = ease(lt / 1.8)
    xl = XL0 - 130 * k
    cliffs(c, xl=xl, t=t)
    for i in range(4):
        fk = (lt - 0.2 * i) / 1.2
        if 0 < fk < 1:
            y = GY + 20 + 600 * fk * fk
            rr(c, xl + 10 + 25 * i, y, 34, 24, 4, P["prop"])
    labels(c, lt)
    fig(c, xl - 60, GY, D.STAND, hero=True, s=SA)


def s_twist(c, lt, t):
    cliffs(c, xl=XL0 - 130, glow=1.2, t=t)
    labels(c, lt)
    a = 0.4 + 0.4 * math.sin(t * 4)
    for i in range(NPL):
        if XL0 - 130 + 4 + i * (PW + 6) < XR:
            pass
    c.save()
    c.push_group()
    for i in range(-2, NPL):
        plank(c, i, ghost=True)
    c.pop_group_to_source()
    c.paint_with_alpha(0.4 + 0.6 * a)
    c.restore()
    fig(c, XL0 - 190, GY, D.STAND, hero=True, s=SA)
    qmark(c, 545, 820, lt, 0.4, t, size=170)


def s_step(c, lt, t):
    xl = XL0 - 130
    cliffs(c, xl=xl, t=t)
    labels(c, lt)
    t1 = seg(1, 2.1)
    for i in range(-2, 0):
        plank(c, i, ease((lt - t1) / 0.3))
    k = ease(lt / max(0.5, t1))
    x = xl - 60 + 120 * k
    fig(c, x, GY, D.walk(t * 5) if 0 < k < 1 else D.STAND, hero=True, s=SA)
    if lt > t1:
        circle(c, xl + 40, GY + 10, 70 * ease((lt - t1) / 0.4), ACC[:3] + (0.25,))


def s_planks(c, lt, t):
    cliffs(c, xl=XL0 - 130, t=t)
    labels(c, lt)
    k = ease(lt / 1.6)
    x = XL0 - 70 + 170 * k
    n = int((x + 60 - XL0) / (PW + 6)) + 1
    for i in range(-2, n):
        plank(c, i, ease((lt - 0.12 * max(0, i)) / 0.25) if i >= 0 else 1.0)
    fig(c, x, GY, D.walk(t * 6), hero=True, s=SA)


def s_truth(c, lt, t):
    cliffs(c, xl=XL0 - 130, glow=1.3, t=t)
    labels(c, lt)
    k = ease(lt / 2.4)
    x = XL0 + 100 + 330 * k
    n = int((x + 60 - XL0) / (PW + 6)) + 1
    for i in range(-2, min(n, NPL)):
        plank(c, i, 1.0)
    fig(c, x, GY, D.walk(t * 6) if k < 1 else D.ARMSUP, hero=True, s=SA)


def s_end(c, lt, t):
    cliffs(c, xl=XL0, glow=1.3, t=t)
    labels(c, lt)
    for i in range(NPL):
        plank(c, i, ghost=True)
    fig(c, 860, GY, D.ARMSUP, hero=True, s=SA)
    fig(c, 320, GY, D.SITFLOOR, s=SA)
    qmark(c, 330, 800, lt, seg(1, 0.4), t, size=170)


def s_cta(c, lt, t):
    D.cta(c, lt, t, GY)


FN = {"hook": s_hook, "wait": s_wait, "warn": s_warn, "shrink": s_shrink, "twist": s_twist, "step": s_step,
      "planks": s_planks, "truth": s_truth, "end": s_end, "cta": s_cta}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

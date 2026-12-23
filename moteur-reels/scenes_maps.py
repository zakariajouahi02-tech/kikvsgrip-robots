"""« Too Many Maps » : il demande son chemin a tout le monde, aucun d'eux n'etait jamais alle la. Identite bleu nuit."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC

SEG = []
GY = 1250
SA, SB = 0.8, 0.66
PAPER, INK2 = rgb("#DCE8FF"), rgb("#2A3350")
GREY = rgb("#8E9BB8")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    return D.bg_outdoor(GY, moon=(900, 600))


def arrow(c, x, y, ang, L, col, w=10):
    ex, ey = x + L * math.cos(ang), y + L * math.sin(ang)
    line(c, [(x, y), (ex, ey)], w, col)
    a1, a2 = ang + 2.55, ang - 2.55
    line(c, [(ex + 26 * math.cos(a1), ey + 26 * math.sin(a1)), (ex, ey),
             (ex + 26 * math.cos(a2), ey + 26 * math.sin(a2))], w, col)


def mapsheet(c, x, y, s, ang, k=1.0, route=0, hero=False):
    """Petite carte pliee avec un trajet pointille et une fleche de direction."""
    if k <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s * k, s * k)
    w, h = 150, 110
    rr(c, -w / 2, -h / 2, w, h, 8, PAPER)
    for fx in (-w / 6, w / 6):
        line(c, [(fx, -h / 2 + 4), (fx, h / 2 - 4)], 2, rgb("#AEBBD6"))
    c.set_dash([10, 8])
    pts = [(-55, 30), (-20, 10), (10, 25), (45, -25)] if route % 2 == 0 else [(-55, -30), (-15, 20), (20, -10), (50, 30)]
    line(c, pts, 6, ACC if hero else rgb("#E5484D"))
    c.set_dash([])
    circle(c, pts[-1][0], pts[-1][1], 9, ACC if hero else rgb("#E5484D"))
    c.restore()


def advisors(c, lt, t, xs, poses, flips, delay=0.0):
    out = []
    for i, (x, p, f) in enumerate(zip(xs, poses, flips)):
        out.append(fig(c, x, GY, p, s=SB, flip=f))
    return out


POINTL, POINTR = D.REACH, D.REACH
UP = D.pose(h2=(0.9, -7.0), h1=(-0.3, -3.75), eb=1)
SHRUG = D.pose(h1=(-0.9, -5.0), h2=(0.9, -5.0), eb=1)
LOOKDOWN = D.pose(neck=(0.25, -5.75), hd=(0.2, 0.3), h1=(0.0, -3.6), h2=(0.2, -3.6))


def s_hook(c, lt, t):
    k = ease(lt / 0.6)
    angs = (-2.6, -1.9, -1.25, -0.55, 0.2, 3.0)
    for i, a in enumerate(angs):
        kk = ease((lt - 0.12 * i) / 0.4)
        if kk > 0:
            arrow(c, 540, 760, a, 140 + 50 * kk, GREY[:3] + (0.55 + 0.45 * kk,), 10)
    fig(c, 130, GY, POINTL, s=SB, flip=True)
    fig(c, 290, GY, UP, s=SB)
    fig(c, 790, GY, POINTR, s=SB)
    fig(c, 950, GY, D.REACH, s=SB, flip=True)
    look = math.sin(t * 5) * 0.2
    fig(c, 540, GY, D.pose(hd=(look, 0.05)), hero=True, s=SA)
    tagbox(c, 540, 1330, "LOST", lt, seg(1, 1.9), size=40)


def s_ask(c, lt, t):
    t1 = seg(1, 2.7)
    fig(c, 220, GY, POINTL, s=SB, flip=True)
    label(c, 220, GY + 50, "UNCLE", lt, 0.1, size=32)
    if lt > t1 - 0.3:
        fig(c, 860, GY, POINTR, s=SB)
        label(c, 860, GY + 50, "FRIEND", lt, t1 - 0.3, size=32)
    side = -1 if lt < t1 else 1
    fig(c, 540, GY, D.pose(hd=(0.15 * side, 0.05)), hero=True, s=SA, flip=side < 0)
    bubble(c, 290, 640, ["Go left.", "Trust me."], lt, 0.2, size=40, tail=-1)
    bubble(c, 790, 860, ["No. Go right."], lt, t1, size=40, tail=1)


def s_online(c, lt, t):
    t1 = seg(1, 2.2)
    h = fig(c, 380, GY, D.PHONE, hero=True, s=SA)
    px, py = h["hand2"]
    rr(c, px - 16, py - 30, 32, 52, 6, rgb("#0B0E16"))
    rr(c, px - 12, py - 26, 24, 40, 4, ACC[:3] + (0.9,))
    bubble(c, 720, 700, ["Go back."], lt, 0.3, size=44, tail=-1)
    label(c, 720, 595, "@GUY_ONLINE", lt, 0.2, size=30)
    for i, x in enumerate((640, 780, 920)):
        fig(c, x, GY, D.STAND, s=SB * 0.9)
        tagbox(c, x, GY - 420 * SB, "SURE.", lt, t1 + 0.18 * i, size=28)


def s_maps(c, lt, t):
    h = fig(c, 540, GY, D.pose(h1=(-0.9, -4.6), h2=(0.9, -4.6), eb=1), hero=True, s=SA)
    pos = [(250, 720, -0.25), (420, 620, -0.1), (660, 620, 0.1), (830, 720, 0.25), (300, 900, -0.15), (780, 900, 0.15)]
    for i, (x, y, a) in enumerate(pos):
        k = ease((lt - 0.25 * i) / 0.35)
        mapsheet(c, x, y, 1.05, a, k, route=i)
        if lt > seg(1, 2.2) + 0.1 * i:
            ang = (-2.4, -1.6, -1.0, -0.4, 2.6, 0.5)[i]
            arrow(c, x, y + 75, ang, 60, rgb("#E5484D"), 7)


def s_circle(c, lt, t):
    cx, cy, rx, ry = 540, GY - 40, 360, 120
    c.set_dash([16, 18])
    c.new_path()
    c.save()
    c.translate(cx, cy)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    c.set_line_width(5)
    c.set_source_rgba(*GREY[:3], 0.6)
    c.stroke()
    c.set_dash([])
    a = t * 1.1
    x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
    fig(c, x, y, D.walk(t * 8), hero=True, s=SA * (0.85 + 0.15 * math.sin(a)), flip=math.sin(a) > 0)
    for i in range(1, 9):
        b = a - 0.32 * i
        circle(c, cx + rx * math.cos(b), cy + ry * math.sin(b) + 6, 7, ACC[:3] + (0.5 - 0.05 * i,))
    yr = 1 + int(4 * min(1.0, lt / max(1.0, seg(1, 1.6) + 1.8)))
    tagbox(c, 540, 650, f"YEAR {yr}", lt, 0.2, size=44)


def s_twist(c, lt, t):
    p = 0.5 + 0.5 * math.sin(t * 4)
    circle(c, 540, GY - 220, 230 + 20 * p, ACC[:3] + (0.10,))
    for i, (x, a) in enumerate(((430, -0.3), (540, 0.05), (650, 0.3))):
        mapsheet(c, x, GY - 230 + 30 * abs(i - 1), 1.5, a, 1.0, route=i)
    qmark(c, 860, 760, lt, 0.5, t, size=200)


def s_question(c, lt, t):
    for x in (620, 750, 880, 1010):
        h = fig(c, x, GY, D.pose(h2=(0.8, -4.2)), s=SB, flip=True)
        mapsheet(c, h["hand2"][0], h["hand2"][1] - 30, 0.45, 0.0, 1.0)
    fig(c, 260, GY, D.REACH, hero=True, s=SA)
    bubble(c, 330, 660, ["Have you ever", "been there?"], lt, seg(1, 2.6), size=42, tail=-1)


def s_silence(c, lt, t):
    t1 = seg(1, 0.9)
    for i, x in enumerate((560, 700, 840, 980)):
        k = ease((lt - 0.3 - 0.1 * i) / 0.6)
        fig(c, x, GY, D.mix(D.pose(h2=(0.8, -4.2)), LOOKDOWN, k), s=SB, flip=True)
        drop = 340 * ease((lt - 0.4 - 0.1 * i) / 0.7)
        mapsheet(c, x - 60, GY - 300 + drop * 0.85, 0.45, 0.6 * ease((lt - 0.4) / 0.7), 1.0)
    fig(c, 230, GY, D.STAND, hero=True, s=SA)
    label(c, 770, 760, ". . .", lt, 0.2, size=60)
    tagbox(c, 770, 880, "NEVER BEEN THERE", lt, t1, size=36)


def flag(c, x, y, col):
    line(c, [(x, y), (x, y - 160)], 6, rgb("#DCE8FF"))
    c.move_to(x, y - 160)
    c.line_to(x + 80, y - 132)
    c.line_to(x, y - 104)
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()


def s_truth(c, lt, t):
    t1 = seg(1, 1.3)
    if lt < t1:
        for i, (x, a) in enumerate(((380, -0.3), (540, 0.0), (700, 0.3))):
            mapsheet(c, x, GY - 70, 1.2, a, 1.0, route=i)
        tagbox(c, 540, 860, "FREE", lt, 0.1, size=48)
        return
    lt2 = lt - t1
    flag(c, 1000, GY, P["gold"])
    k = ease(lt2 / 3.0)
    g = fig(c, 700 + 120 * k, GY, D.walk(t * 6), s=SA, head=rgb("#C9CFDA"))
    tagbox(c, g["head"][0], g["head"][1] - 90, "BEEN THERE", lt2, 0.1, bg=P["gold"], size=30)
    fig(c, 470 + 120 * k, GY, D.walk(t * 6 + 1.3), hero=True, s=SA)


def s_end(c, lt, t):
    h = fig(c, 430, GY, D.pose(h2=(0.8, -4.4)), hero=True, s=SA)
    mapsheet(c, h["hand2"][0] + 20, h["hand2"][1] - 40, 0.8, -0.1, 1.0, hero=True)
    qmark(c, 820, 800, lt, seg(1, 1.3), t, size=200)


FN = {"hook": s_hook, "ask": s_ask, "online": s_online, "maps": s_maps, "circle": s_circle, "twist": s_twist,
      "question": s_question, "silence": s_silence, "truth": s_truth, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

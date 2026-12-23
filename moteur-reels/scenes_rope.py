"""« The Rope » (sans voix, couple) : il grimpe vers le succes, elle tient la corde 10 ans en bas. Bleu nuit, bonhommes adultes."""
import math

import cairocffi as cairo
import numpy as np

import adulte as D
from adulte import fig as _fig, pose, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC

SEG = []
TOP = 820          # dessus de la falaise (SUCCESS)
GY = 1250          # sol en bas (elle)
FACE = 520         # paroi
W, H = 1080, 1920
GOLD = P["gold"]
ROPE = rgb("#E9EDF6")
FMT_YEAR = "YEAR {}"
SH, SW = 0.52, 0.5     # tailles lui / elle
HER_X = 760
ANCHOR = (FACE + 30, TOP + 6)

CLIMB = pose(hip=(-0.15, -3.3), neck=(0.15, -5.6), hd=(0.12, -0.05), f1=(0.75, -0.1), f2=(0.6, -1.2),
             h1=(0.9, -7.0), h2=(1.05, -4.9), kb=-1, eb=1)
CLIMB2 = pose(hip=(-0.15, -3.3), neck=(0.15, -5.6), hd=(0.12, -0.05), f1=(0.6, -1.2), f2=(0.75, -0.1),
              h1=(1.05, -4.9), h2=(0.9, -7.0), kb=-1, eb=1)
BELAY = pose(hip=(0.0, -3.4), neck=(-0.6, -5.6), hd=(-0.05, 0.0), f1=(0.55, 0), f2=(-0.3, 0),
             h1=(0.85, -4.3), h2=(1.15, -4.9), kb=1, eb=-1)
LOOKUP = pose(neck=(0.05, -5.9), hd=(0.05, -0.25), h1=(0.85, -4.3), h2=(1.15, -4.9), eb=-1)
PULL = pose(hip=(0.0, -3.4), neck=(-0.5, -5.6), f1=(0.5, 0), f2=(-0.4, 0), h1=(0.9, -3.9), h2=(1.1, -4.5), eb=-1)
LOOKDOWN = pose(neck=(0.35, -5.75), hd=(0.35, 0.35), h1=(0.2, -3.7), h2=(0.6, -3.9))


def fig(*a, **k):
    k.setdefault("mature", True)
    return _fig(*a, **k)


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *P["sky0"])
    g.add_color_stop_rgba(1, *P["sky1"])
    c.set_source(g)
    c.paint()
    rs = np.random.RandomState(7)
    for _ in range(90):
        circle(c, rs.uniform(0, W), rs.uniform(480, 1200), rs.uniform(1.2, 3.0), (1, 1, 1, rs.uniform(0.15, 0.5)))
    D._moon(c, 990, 600, 26)
    pts = [(0, TOP), (FACE + 40, TOP), (FACE + 10, TOP + 70), (FACE + 35, TOP + 150), (FACE - 5, TOP + 230),
           (FACE + 25, TOP + 310), (FACE - 10, TOP + 370), (FACE + 15, GY - 30), (FACE, GY + 40), (0, GY + 40)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*P["prop"])
    c.fill_preserve()
    c.set_source_rgba(*P["propline"])
    c.set_line_width(4)
    c.stroke()
    line(c, [(0, TOP), (FACE + 40, TOP)], 6, GOLD[:3] + (0.9,))
    for y, s_ in ((GY - 80, "WORK"), (GY - 210, "BUSINESS"), (TOP + 95, "PROMOTION")):
        line(c, [(FACE - 60, y), (FACE + 8, y)], 5, P["propline"])
        D.text(c, s_, FACE - 190, y, 32, P["label"], spacing=6)
    D.text(c, "SUCCESS", 190, TOP - 205, 36, GOLD, spacing=8)
    c.rectangle(FACE, GY, W - FACE, H - GY)
    c.set_source_rgba(*P["ground"])
    c.fill()
    line(c, [(FACE, GY), (W, GY)], 5, P["gline"])
    c.rectangle(0, GY + 40, FACE, H)
    c.set_source_rgba(*P["ground2"])
    c.fill()
    return D._to_bgr(s)


def summit(c, t, glow=1.0):
    p = 0.85 + 0.15 * math.sin(t * 2.5)
    g = cairo.RadialGradient(230, TOP - 70, 20, 230, TOP - 70, 330)
    g.add_color_stop_rgba(0, *GOLD[:3], 0.38 * glow * p)
    g.add_color_stop_rgba(1, *GOLD[:3], 0)
    c.set_source(g)
    c.arc(230, TOP - 70, 330, 0, 2 * math.pi)
    c.fill()
    c.move_to(100, TOP)
    c.line_to(100, TOP - 100)
    c.line_to(170, TOP - 160)
    c.line_to(240, TOP - 100)
    c.line_to(240, TOP)
    c.close_path()
    c.set_source_rgba(*P["prop2"])
    c.fill_preserve()
    c.set_source_rgba(*GOLD[:3], 0.8)
    c.set_line_width(4)
    c.stroke()
    rr(c, 125, TOP - 85, 32, 32, 4, GOLD[:3] + (0.9,))
    rr(c, 180, TOP - 85, 32, 32, 4, GOLD[:3] + (0.9,))
    circle(c, 300, TOP - 34, 34, GOLD)
    D.text(c, "$", 300, TOP - 32, 36, rgb("#0B0E16"))


def climber(c, p, t, moving=True):
    """p : 0 = en bas, 1 = juste sous le bord."""
    gy = (GY - 40) + ((TOP + 290) - (GY - 40)) * p
    step = (math.sin(t * 6) > 0) if moving else True
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H))
    pts = fig(tmp, FACE + 60, gy, CLIMB if step else CLIMB2, hero=True, s=SH, flip=True)
    return gy, CLIMB if step else CLIMB2, pts


def her_pts(pz=BELAY, x=HER_X):
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H))
    return fig(tmp, x, GY, pz, s=SW, flip=True, dress=True, hair=True)


def draw_her(c, pz=BELAY, x=HER_X, alpha=1.0):
    return fig(c, x, GY, pz, s=SW, flip=True, dress=True, hair=True, alpha=alpha)


def ropes(c, him_hip=None, her=None):
    if him_hip is not None:
        line(c, [ANCHOR, him_hip], 4, ROPE)
    if her is not None:
        hx, hy = her["hand2"]
        lx, ly = her["hand1"]
        line(c, [ANCHOR, (hx, hy), (lx, ly)], 4, ROPE)
        line(c, [(lx, ly), (lx - 18, ly + 110), (lx - 30, GY - 5), (lx - 120, GY - 5)], 4, ROPE)
    circle(c, *ANCHOR, 9, GOLD)


def climb_scene(c, t, p, extra=None):
    summit(c, t)
    gy, pz, pts = climber(c, p, t)
    her = her_pts()
    ropes(c, pts["hip"], her)
    fig(c, FACE + 60, gy, pz, hero=True, s=SH, flip=True)
    draw_her(c)
    return her


def s_hook(c, lt, t):
    climb_scene(c, t, 0.45 + 0.03 * math.sin(t))
    tagbox(c, 930, 1010, "10 YEARS", lt, 0.3, bg=GOLD, fg=rgb("#0B0E16"), size=34)


def s_climb(c, lt, t):
    p = 0.05 + 0.45 * ease(lt / 4.5)
    climb_scene(c, t, p)


def s_hold(c, lt, t):
    climb_scene(c, t, 0.5 + 0.06 * ease(lt / 2.0))
    yr = 1 + int(min(9, lt * 3.2))
    tagbox(c, 930, 1010, FMT_YEAR.format(yr), lt, 0.1, bg=GOLD, fg=rgb("#0B0E16"), size=34)


def s_flowers(c, lt, t):
    t1 = seg(1, 2.4)
    climb_scene(c, t, 0.58)
    k = ease(lt / 1.4)
    x = 1150 - 200 * k
    g = fig(c, x, GY, D.walk(t * 6) if k < 1 else D.pose(h2=(0.9, -4.6), eb=1), s=SW * 1.02, head=rgb("#C9CFDA"))
    fx, fy = g["hand2"]
    for i, (dx, dy) in enumerate(((-14, -18), (6, -28), (18, -12))):
        circle(c, fx + dx, fy + dy, 12, (rgb("#E5484D"), GOLD, rgb("#F28AB2"))[i])
    line(c, [(fx, fy), (fx + 4, fy + 34)], 4, rgb("#4CAF50"))
    if lt > t1 - 0.1:
        bubble(c, 820, 820, ["Let go.", "Come with me."], lt, t1 - 0.1, size=36, tail=1)


def s_refuse(c, lt, t):
    climb_scene(c, t, 0.62 + 0.05 * ease(lt / 1.5))
    k = ease(lt / 1.2)
    fig(c, 950 + 200 * k, GY, D.walk(t * 6), s=SW * 1.02, head=rgb("#C9CFDA"), alpha=1 - 0.6 * k)
    tagbox(c, 900, 1010, "SHE STAYED", lt, 0.3, bg=GOLD, fg=rgb("#0B0E16"), size=34)


def s_top(c, lt, t):
    t1 = seg(1, 2.2)
    summit(c, t, 1.0 + 0.6 * ease((lt - t1) / 0.6))
    her = her_pts()
    if lt < 1.2:
        gy, pz, pts = climber(c, 0.7 + 0.3 * ease(lt / 1.2), t)
        ropes(c, pts["hip"], her)
        fig(c, FACE + 60, gy, pz, hero=True, s=SH, flip=True)
    else:
        top_x = 430
        ropes(c, (top_x, TOP - 150), her)
        fig(c, top_x, TOP, D.ARMSUP if lt > t1 else D.STAND, hero=True, s=SH)
    draw_her(c)


def s_phone(c, lt, t):
    t1 = seg(1, 2.4)
    summit(c, t, 1.4)
    her = her_pts(LOOKUP)
    ropes(c, (430, TOP - 150), her)
    h = fig(c, 430, TOP, D.PHONE, hero=True, s=SH)
    px, py = h["hand2"]
    rr(c, px - 12, py - 24, 24, 42, 5, rgb("#0B0E16"))
    rr(c, px - 9, py - 21, 18, 34, 4, ACC[:3] + (0.9,))
    for i in range(3):
        r = 30 + ((lt * 80 + i * 30) % 90)
        c.new_path()
        c.arc(px, py, r, -2.4, -0.7)
        c.set_source_rgba(*ACC[:3], max(0.0, 0.7 - r / 130))
        c.set_line_width(4)
        c.stroke()
    draw_her(c, LOOKUP)
    if lt > t1:
        qmark(c, 900, 900, lt, t1, t, size=160)


def s_pull(c, lt, t):
    t1 = seg(1, 1.5)
    summit(c, t, 1.4)
    if lt < t1:
        her = her_pts(LOOKUP)
        ropes(c, (430, TOP - 150), her)
        fig(c, 430, TOP, LOOKDOWN, hero=True, s=SH)
        draw_her(c, LOOKUP)
        return
    k = ease((lt - t1) / 2.2)
    fig(c, 400, TOP, PULL, hero=True, s=SH)
    hx = 560
    hy = GY - 60 + (TOP + 40 - (GY - 60)) * k
    line(c, [ANCHOR, (hx + 20, hy - 100)], 4, ROPE)
    circle(c, *ANCHOR, 9, GOLD)
    fig(c, hx + 40, hy, CLIMB if math.sin(t * 6) > 0 else CLIMB2, s=SW, flip=True, dress=True, hair=True)


def s_end(c, lt, t):
    summit(c, t, 1.6)
    fig(c, 380, TOP, D.pose(h2=(0.55, -3.6)), hero=True, s=SH)
    fig(c, 455, TOP, D.pose(h1=(-0.55, -3.6)), s=SW, dress=True, hair=True, flip=True)
    tagbox(c, 820, 950, "10 YEARS", lt, seg(1, 0.6), bg=GOLD, fg=rgb("#0B0E16"), size=40)
    qmark(c, 820, 1130, lt, seg(2, 2.2), t, size=160)


FN = {"hook": s_hook, "climb": s_climb, "hold": s_hold, "flowers": s_flowers, "refuse": s_refuse,
      "top": s_top, "phone": s_phone, "pull": s_pull, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

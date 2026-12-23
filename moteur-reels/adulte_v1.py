"""Identite adulte : bonhomme sans visage articule (cinematique inverse) + 3 palettes.
THEME=p1 nuit + bleu electrique, p2 nuit + cyan, p3 brume claire + bleu."""
import math
import os

import cairocffi as cairo
import numpy as np

import anim as A

W, H = A.W, A.H
THEME = os.environ.get("THEME", "p1")


def rgb(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


_NUIT = dict(sky0=rgb("#0D1426"), sky1=rgb("#1D2944"), hills=rgb("#1F2D4A"), hills2=rgb("#18233B"),
             ground=rgb("#121A2D"), ground2=rgb("#0E1424"), gline=rgb("#33456B"), body=rgb("#070A11"),
             rim=rgb("#3F4D6E"), head=rgb("#9AA3B5"), label=rgb("#A8B1C4"), bub=rgb("#F4F6FB"),
             bubtxt=rgb("#0F1628"), moon=rgb("#EAF0FF"), prop=rgb("#24324F"), prop2=rgb("#2E3F63"),
             propline=rgb("#4A5F8C"), wall=rgb("#16203A"), wall2=rgb("#1B2746"), floor=rgb("#0F1626"),
             gold=rgb("#F2C14E"), dirt=rgb("#1A2236"), dark=True, rimw=5)
PAL = {
    "p1": dict(_NUIT, acc=rgb("#3D8BFF")),
    "p2": dict(_NUIT, acc=rgb("#2FD4C8")),
    "p3": dict(sky0=rgb("#EEF0F2"), sky1=rgb("#CBD1D8"), hills=rgb("#B4BBC4"), hills2=rgb("#A3AAB4"),
               ground=rgb("#8E959F"), ground2=rgb("#7E858F"), gline=rgb("#6E7580"), body=rgb("#121418"),
               rim=rgb("#121418"), head=rgb("#6B717B"), label=rgb("#3E444D"), bub=rgb("#FFFFFF"),
               bubtxt=rgb("#15171C"), moon=rgb("#FFFFFF"), prop=rgb("#4A5059"), prop2=rgb("#5D646E"),
               propline=rgb("#2A2E35"), wall=rgb("#E3E6EA"), wall2=rgb("#D5D9DE"), floor=rgb("#B9BEC5"),
               gold=rgb("#E0A82E"), dirt=rgb("#6F6658"), dark=False, rimw=0, acc=rgb("#2F6BFF")),
}
P = PAL.get(THEME, PAL["p1"])
ACC = P["acc"]
U0 = 88.0


def lerp(a, b, k):
    return a + (b - a) * k


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def line(c, pts, w, col):
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgba(*col)
    c.stroke()


def circle(c, x, y, r, col):
    c.new_sub_path()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgba(*col)
    c.fill()


def ell(c, x, y, rx, ry, col, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(rx, ry)
    c.new_sub_path()
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgba(*col)
    c.fill()


def rr(c, x, y, w, h, r, col=None):
    A.rrect(c, x, y, w, h, min(r, w / 2, h / 2))
    if col is not None:
        c.set_source_rgba(*col)
        c.fill()


# ---------------------------------------------------------------- poses (unites u, y vers le haut negatif)
def pose(**kw):
    base = dict(hip=(0, -3.45), neck=(0, -5.9), f1=(-0.25, 0), f2=(0.25, 0), h1=(-0.3, -3.75), h2=(0.3, -3.75),
                kb=1, eb=-1, hd=(0, 0))
    base.update(kw)
    return base


STAND = pose()
ARMSUP = pose(h1=(-0.7, -7.3), h2=(0.7, -7.3), eb=1)
SIT = pose(hip=(0, -1.85), neck=(0.1, -4.3), f1=(0.75, 0), f2=(0.95, 0), h1=(0.85, -2.1), h2=(1.0, -2.05))
SITFLOOR = pose(hip=(0, -0.35), neck=(0.05, -2.8), f1=(1.25, 0), f2=(1.45, 0), h1=(1.15, -1.05), h2=(1.3, -1.0))
SAD = pose(neck=(0.35, -5.75), hd=(0.25, 0.25), h1=(0.05, -3.6), h2=(0.25, -3.6))
SITSAD = pose(hip=(0, -1.85), neck=(0.45, -4.1), hd=(0.3, 0.3), f1=(0.75, 0), f2=(0.95, 0), h1=(1.0, -2.6),
              h2=(1.15, -2.6))
PHONE = pose(neck=(0.1, -5.9), hd=(0.12, 0.12), h1=(-0.3, -3.75), h2=(0.75, -4.75))
LAPTOP = pose(hip=(0, -1.85), neck=(0.25, -4.3), hd=(0.15, 0.15), f1=(0.75, 0), f2=(0.95, 0), h1=(1.05, -2.45),
              h2=(1.25, -2.4))
REACH = pose(neck=(0.15, -5.9), h1=(-0.2, -3.8), h2=(1.75, -4.9))
WALL = pose(neck=(0.25, -5.85), h1=(1.1, -5.3), h2=(1.15, -4.6))
CROUCH = pose(hip=(-0.35, -1.55), neck=(1.4, -3.3), f1=(-0.55, 0), f2=(0.6, 0), h1=(1.9, -0.75), h2=(2.1, -0.8))
WATER = pose(neck=(0.12, -5.85), h1=(0.95, -4.35), h2=(1.05, -4.2))
LANTERN = pose(h2=(0.9, -4.6), h1=(-0.3, -3.75))
SHOULDER = pose(neck=(0.12, -5.85), h1=(-0.3, -3.75), h2=(1.25, -5.3))


def walk(ph, load=0.0):
    s, co = math.sin(ph), math.cos(ph)
    bob = -0.07 * abs(co) + 0.12 * load
    p = pose(hip=(0.05, -3.45 - bob), neck=(0.18 + 0.15 * load, -5.9 - bob),
             f1=(0.55 * s, -0.2 * max(0.0, co)), f2=(-0.55 * s, -0.2 * max(0.0, -co)))
    if load > 0:
        p["h1"], p["h2"] = (0.05, -3.65 - bob), (0.25, -3.65 - bob)
    else:
        p["h1"], p["h2"] = (-0.45 * s, -3.8 - bob), (0.45 * s, -3.8 - bob)
    return p


def dig(k):
    """k 0..1 : pousser la pelle."""
    return pose(hip=(-0.2, -3.25), neck=(0.6, -5.45), f1=(-0.6, 0), f2=(0.55, 0),
                h1=(lerp(0.75, 1.05, k), lerp(-4.45, -3.6, k)), h2=(lerp(1.05, 1.35, k), lerp(-3.65, -2.8, k)))


def laugh(t):
    b = 0.12 * abs(math.sin(t * 9))
    return pose(neck=(-0.2, -5.85 - b), hd=(-0.15, -0.05), h1=(0.25, -4.3 - b), h2=(1.6, -5.1 - b), eb=1)


def old(t):
    return pose(hip=(0, -3.2), neck=(0.85, -5.3), hd=(0.25, 0.25), f1=(-0.3, 0), f2=(0.3, 0),
                h1=(0.95, -3.4), h2=(1.15, -3.3))


def mix(a, b, k):
    out = {}
    for key in a:
        if isinstance(a[key], tuple):
            out[key] = (lerp(a[key][0], b[key][0], k), lerp(a[key][1], b[key][1], k))
        else:
            out[key] = a[key] if k < 0.5 else b[key]
    return out


def _ik(a, t, l1, l2, bend):
    dx, dy = t[0] - a[0], t[1] - a[1]
    d = math.hypot(dx, dy)
    d2 = min(d, (l1 + l2) * 0.999)
    if d < 1e-6:
        return a, a
    ux, uy = dx / d, dy / d
    tx, ty = a[0] + ux * d2, a[1] + uy * d2
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend), (tx, ty)


def fig(c, x, gy, p, hero=False, s=1.0, flip=False, head=None, alpha=1.0, glow=True):
    """Dessine le bonhomme. Renvoie les points absolus (mains, tete...)."""
    u = U0 * s
    f = -1 if flip else 1

    def X(pt):
        return (x + f * pt[0] * u, gy + pt[1] * u)

    hip, neck = X(p["hip"]), X(p["neck"])
    tx, ty = neck[0] - hip[0], neck[1] - hip[1]
    tl = math.hypot(tx, ty)
    ux, uy = tx / tl, ty / tl
    sh = (neck[0] - ux * 0.3 * u, neck[1] - uy * 0.3 * u)
    hdp = (neck[0] + ux * 0.6 * u + f * p["hd"][0] * u, neck[1] + uy * 0.6 * u + p["hd"][1] * u)
    kb, eb = p["kb"] * f, p["eb"] * f
    out = {}
    legs, arms = [], []
    for k in ("1", "2"):
        kn, ft = _ik(hip, X(p["f" + k]), 1.72 * u, 1.72 * u, -kb)
        legs.append([hip, kn, ft])
        el, hd = _ik(sh, X(p["h" + k]), 1.02 * u, 0.95 * u, -eb)
        arms.append([sh, el, hd])
        out["hand" + k], out["foot" + k] = hd, ft
    out["head"], out["neck"], out["hip"], out["sh"] = hdp, neck, hip, sh
    body = P["body"][:3] + (alpha,)
    rim = (ACC if hero else P["rim"])[:3] + (alpha,)
    headc = (head or (ACC if hero else P["head"]))[:3] + (alpha,)
    rw = P["rimw"]
    if hero and glow:
        g = cairo.RadialGradient(hdp[0], hdp[1], 0, hdp[0], hdp[1], u * 1.7)
        g.add_color_stop_rgba(0, *ACC[:3], 0.32 * alpha if P["dark"] else 0.22 * alpha)
        g.add_color_stop_rgba(1, *ACC[:3], 0)
        c.set_source(g)
        c.arc(hdp[0], hdp[1], u * 1.7, 0, 2 * math.pi)
        c.fill()

    def limb(pts, w):
        if rw:
            line(c, pts, w + rw, rim)
        line(c, pts, w, body)

    def foot(ft):
        ell(c, ft[0] + f * 0.1 * u, ft[1] - 0.06 * u, 0.25 * u + rw / 2, 0.11 * u + rw / 2, rim if rw else body)
        ell(c, ft[0] + f * 0.1 * u, ft[1] - 0.06 * u, 0.25 * u, 0.11 * u, body)

    limb(arms[0], 0.25 * u)
    limb(legs[0], 0.3 * u)
    foot(legs[0][2])
    limb(legs[1], 0.3 * u)
    foot(legs[1][2])
    limb([hip, neck], 0.64 * u)
    limb(arms[1], 0.25 * u)
    if hero:
        line(c, arms[1], 0.09 * u, ACC[:3] + (alpha,))
    if rw:
        circle(c, hdp[0], hdp[1], 0.5 * u + rw / 2, rim)
    circle(c, hdp[0], hdp[1], 0.5 * u, headc)
    return out


# ---------------------------------------------------------------- texte
_FONT = "Poppins"


def text(c, s, x, y, size, col, anchor="c", spacing=0.0, weight=cairo.FONT_WEIGHT_BOLD, font=_FONT):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    if spacing:
        ws = [c.text_extents(ch)[4] for ch in s]
        w = sum(ws) + spacing * (len(s) - 1)
    else:
        w = c.text_extents(s)[4]
    ox = {"c": -w / 2, "l": 0, "r": -w}[anchor]
    c.set_source_rgba(*col)
    if spacing:
        xx = x + ox
        for ch, wch in zip(s, ws):
            c.move_to(xx, y + size * 0.36)
            c.show_text(ch)
            xx += wch + spacing
    else:
        c.move_to(x + ox, y + size * 0.36)
        c.show_text(s)
    return w


def label(c, x, y, s, lt=99, delay=0.0, hero=False, col=None, size=30):
    k = ease((lt - delay) / 0.3)
    if k <= 0:
        return
    col = col or (ACC if hero else P["label"])
    text(c, s, x, y - 14 * (1 - k), size, col[:3] + (k,), spacing=size * 0.22)


def tagbox(c, x, y, s, lt=99, delay=0.0, bg=None, fg=None, size=34):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face(_FONT, 0, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(size)
            w = c.text_extents(s)[4] + size * 1.3
            rr(c, x - w / 2, y - size * 0.85, w, size * 1.7, size * 0.85, bg or ACC)
            text(c, s, x, y, size, fg or (rgb("#0B0E16") if P["dark"] else rgb("#FFFFFF")))


def bubble(c, x, y, lines, lt=99, delay=0.0, size=40, tail=-1, w=None):
    if isinstance(lines, str):
        lines = [lines]
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face(_FONT, 0, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(size)
            bw = w or max(c.text_extents(l)[4] for l in lines) + size * 1.6
            bh = size * 1.32 * len(lines) + size * 0.9
            if not P["dark"]:
                rr(c, x - bw / 2 + 6, y - bh / 2 + 8, bw, bh, 26, (0, 0, 0, 0.12))
            rr(c, x - bw / 2, y - bh / 2, bw, bh, 26, P["bub"])
            tx = x + tail * bw * 0.22
            c.move_to(tx - 18, y + bh / 2 - 2)
            c.line_to(tx + tail * 6, y + bh / 2 + 30)
            c.line_to(tx + 18, y + bh / 2 - 2)
            c.close_path()
            c.set_source_rgba(*P["bub"])
            c.fill()
            for i, l in enumerate(lines):
                text(c, l, x, y + (i - (len(lines) - 1) / 2) * size * 1.32, size, P["bubtxt"])


def coin(c, x, y, r=22):
    ell(c, x, y + 4, r, r * 0.36, P["gold"][:3] + (1,), 0)
    circle(c, x, y, r, rgb("#B8862A"))
    circle(c, x, y - 2, r * 0.86, P["gold"])
    text(c, "$", x, y - 2, r * 1.0, rgb("#8A6416"))


def plus(c, x, y, s, lt, delay, col=None, size=40):
    k = (lt - delay) / 0.9
    if 0 < k < 1:
        text(c, s, x, y - 70 * ease(k), size, (col or P["gold"])[:3] + (1 - k * k,))


def qmark(c, x, y, lt, delay, t, size=220):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.save()
            c.translate(x, y)
            c.rotate(0.06 * math.sin(t * 3))
            text(c, "?", 0, 0, size, ACC, font="Anton", weight=cairo.FONT_WEIGHT_NORMAL)
            c.restore()


# ---------------------------------------------------------------- fonds
def _to_bgr(s):
    s.flush()
    a = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data()).copy()
    return a[:, :, :3].copy()


def _sky(c, gy):
    g = cairo.LinearGradient(0, 0, 0, gy)
    g.add_color_stop_rgba(0, *P["sky0"])
    g.add_color_stop_rgba(1, *P["sky1"])
    c.set_source(g)
    c.paint()
    if P["dark"]:
        rs = np.random.RandomState(5)
        for _ in range(70):
            circle(c, rs.uniform(0, W), rs.uniform(480, gy - 120), rs.uniform(1.2, 3.0), (1, 1, 1, rs.uniform(0.15, 0.55)))


def _moon(c, x, y, r=46):
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 5)
    g.add_color_stop_rgba(0, *P["moon"][:3], 0.28 if P["dark"] else 0.6)
    g.add_color_stop_rgba(1, *P["moon"][:3], 0)
    c.set_source(g)
    c.arc(x, y, r * 5, 0, 2 * math.pi)
    c.fill()
    circle(c, x, y, r, P["moon"])


def _hills(c, gy, col, amp, ph, off):
    c.move_to(0, gy)
    for i in range(0, W + 40, 40):
        c.line_to(i, gy - off - amp * (0.6 * math.sin(i / 170.0 + ph) + 0.4 * math.sin(i / 61.0 + ph * 2)))
    c.line_to(W, gy)
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()


def bg_outdoor(gy=1300, moon=(820, 640), under=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    _sky(c, gy)
    if moon:
        _moon(c, *moon)
    _hills(c, gy, P["hills"], 55, 0.4, 120)
    _hills(c, gy, P["hills2"], 30, 2.0, 45)
    c.rectangle(0, gy, W, H - gy)
    c.set_source_rgba(*(P["dirt"] if under else P["ground"]))
    c.fill()
    if under:
        rs = np.random.RandomState(8)
        for _ in range(140):
            ell(c, rs.uniform(0, W), rs.uniform(gy + 30, H), rs.uniform(4, 12), rs.uniform(3, 7),
                (0, 0, 0, 0.12) if P["dark"] else (0, 0, 0, 0.08), rs.uniform(0, 3))
        c.rectangle(0, gy, W, 22)
        c.set_source_rgba(*P["ground"])
        c.fill()
    else:
        c.rectangle(0, gy + 70, W, H)
        c.set_source_rgba(*P["ground2"])
        c.fill()
    line(c, [(0, gy), (W, gy)], 3, P["gline"])
    return _to_bgr(s)


def bg_room(gy=1300, window=True):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, gy)
    g.add_color_stop_rgba(0, *P["wall"])
    g.add_color_stop_rgba(1, *P["wall2"])
    c.set_source(g)
    c.paint()
    if window:
        rr(c, 700, 560, 260, 340, 10, P["propline"])
        rr(c, 712, 572, 236, 316, 6, P["sky0"])
        _moon(c, 860, 650, 28)
        line(c, [(830, 572), (830, 888)], 8, P["propline"])
        line(c, [(712, 730), (948, 730)], 8, P["propline"])
    c.rectangle(0, gy, W, H - gy)
    c.set_source_rgba(*P["floor"])
    c.fill()
    line(c, [(0, gy), (W, gy)], 3, P["gline"])
    for x in range(-200, W, 180):
        line(c, [(x, gy + 6), (x + 120, H)], 2, P["gline"][:3] + (0.35,))
    return _to_bgr(s)

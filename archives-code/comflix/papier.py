"""Moteur 'papier' pour Comflix : fond papier, titres arabes noir et rouge, dessins au trait qui se tracent.
Usage : python3 papier.py still <scene> <t>   -> still_<scene>.jpg
        python3 papier.py scene <i>           -> parts/s<i>.mp4
        python3 papier.py final               -> comflix_awf.mp4 (scenes + voix)
"""
import json
import math
import os
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image

import txt

W, H, FPS = 1080, 1920, 30
ROOT = "/home/claude/comflix"
PAPER = (243, 239, 230)
INK = (36, 33, 30)
FAINT = (214, 206, 193)
RED = (200, 30, 36)
GOLD = (236, 186, 64)
GOLD_D = (196, 140, 34)
WOOD = (190, 146, 98)
SUN = (250, 208, 92)
WHITE = (252, 250, 245)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def back(x):
    x = clamp(x)
    c = 1.6
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------- formes ----------
def circle(cx, cy, r, n=72, a0=-math.pi / 2):
    a = a0 + np.linspace(0, 2 * math.pi, n + 1)
    return np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]


def ellipse(cx, cy, rx, ry, n=72, a0=0.0, a1=2 * math.pi):
    a = np.linspace(a0, a1, n + 1)
    return np.c_[cx + rx * np.cos(a), cy + ry * np.sin(a)]


def line(x1, y1, x2, y2, n=16):
    t = np.linspace(0, 1, n)
    return np.c_[x1 + (x2 - x1) * t, y1 + (y2 - y1) * t]


def poly(*pts, closed=False, n=10):
    pts = list(pts) + ([pts[0]] if closed else [])
    out = [line(*pts[i], *pts[i + 1], n=n)[:-1] for i in range(len(pts) - 1)]
    return np.vstack(out + [np.array([pts[-1]])])


def rrect(x, y, w, h, r, n=8):
    segs = []
    for (cx, cy, a0) in [(x + w - r, y + r, -math.pi / 2), (x + w - r, y + h - r, 0),
                         (x + r, y + h - r, math.pi / 2), (x + r, y + r, math.pi)]:
        a = a0 + np.linspace(0, math.pi / 2, n)
        segs.append(np.c_[cx + r * np.cos(a), cy + r * np.sin(a)])
    p = np.vstack(segs)
    return np.vstack([p, p[:1]])


def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def rot(pts, ang, cx, cy):
    c, s = math.cos(ang), math.sin(ang)
    d = pts - [cx, cy]
    return np.c_[cx + d[:, 0] * c - d[:, 1] * s, cy + d[:, 0] * s + d[:, 1] * c]


class Art:
    """Liste de traits ; le tremblement depend de l'ordre (stable d'une image a l'autre)."""

    def __init__(self, seed=1, wob=1.4):
        self.items = []
        self.seed = seed
        self.wob = wob

    def add(self, pts, w=6, col=INK, fill=None, wob=None, alpha=1.0):
        pts = np.asarray(pts, float)
        amp = self.wob if wob is None else wob
        if amp > 0 and len(pts) > 3:
            rng = np.random.default_rng(self.seed * 1000 + len(self.items))
            k = 7
            s = np.linspace(0, 1, len(pts))
            ctrl = rng.normal(0, amp, (k, 2))
            off = np.c_[np.interp(s, np.linspace(0, 1, k), ctrl[:, 0]), np.interp(s, np.linspace(0, 1, k), ctrl[:, 1])]
            pts = pts + off
        self.items.append(dict(pts=pts, w=w, col=col, fill=fill, alpha=alpha))
        return self


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)


def draw(ctx, art, p=1.0):
    """Trace les traits jusqu'a la fraction p de la longueur totale ; les remplissages arrivent ensuite."""
    items = art.items if isinstance(art, Art) else art
    lens = [float(np.sum(np.hypot(*np.diff(it["pts"], axis=0).T))) if len(it["pts"]) > 1 else 0 for it in items]
    total = sum(lens) or 1
    budget = clamp(p) * total / 0.85
    cum = 0
    for it, L in zip(items, lens):
        end = cum + L
        fa = clamp((budget - end) / (0.12 * total)) if p < 1 else 1
        if it["fill"] is not None and fa > 0:
            _path(ctx, it["pts"])
            ctx.close_path()
            r, g, b = [c / 255 for c in it["fill"]]
            ctx.set_source_rgba(r, g, b, fa * it["alpha"])
            ctx.fill()
        if it["w"] > 0 and budget > cum:
            pts = it["pts"]
            if budget < end:
                seg = np.hypot(*np.diff(pts, axis=0).T)
                cs = np.r_[0, np.cumsum(seg)]
                lim = budget - cum
                k = int(np.searchsorted(cs, lim))
                part = pts[:k]
                if k < len(pts) and k > 0:
                    f = (lim - cs[k - 1]) / max(seg[k - 1], 1e-6)
                    part = np.vstack([part, pts[k - 1] + (pts[k] - pts[k - 1]) * f])
                pts = part
            if len(pts) > 1:
                _path(ctx, pts)
                r, g, b = [c / 255 for c in it["col"]]
                ctx.set_source_rgba(r, g, b, it["alpha"])
                ctx.set_line_width(it["w"])
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                ctx.stroke()
        cum = end


# ---------- objets ----------
def coin(a, x, y, rx=62, ry=17, th=13, face=GOLD):
    lower = ellipse(x, y + th, rx, ry, 36, 0, math.pi)
    body = np.vstack([[x + rx, y], lower, [x - rx, y]])
    a.add(body, 4, INK, GOLD_D, wob=0.4)
    a.add(ellipse(x, y, rx, ry, 48), 4, INK, face, wob=0.4)


def stack(a, x, ybase, n, **k):
    for i in range(n):
        coin(a, x, ybase - i * 15, **k)


def pile(a, cx, ybase, heights, dx=88, shift=None):
    """Tas de piles de pieces ; shift(i) -> decalage x de la pile i."""
    n = len(heights)
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:
        x = cx + (i - (n - 1) / 2) * dx + (shift(i) if shift else 0)
        stack(a, x, ybase + abs(i - (n - 1) / 2) * 6, heights[i])


def palm(a, x, y, h=260, lean=30, col=INK, w=5):
    trunk = bez((x, y), (x + lean * 0.2, y - h * 0.4), (x + lean * 0.8, y - h * 0.8), (x + lean, y - h))
    a.add(trunk, w, col)
    tx, ty = x + lean, y - h
    for ang, ln in [(-160, 120), (-120, 105), (-60, 105), (-20, 120), (-95, 80), (200, 90), (-5, 80)]:
        r = math.radians(ang)
        ex, ey = tx + ln * math.cos(r), ty + ln * math.sin(r) + 30
        mx, my = tx + ln * 0.5 * math.cos(r), ty + ln * 0.5 * math.sin(r) - 22
        a.add(bez((tx, ty), (mx, my), (mx + (ex - mx) * 0.3, my), (ex, ey), 20), w - 1, col)


def gate(a, cx, y, w=220, h=330, col=INK, lw=6):
    r = w / 2
    a.add(poly((cx - r, y), (cx - r, y - h + r)), lw, col)
    a.add(ellipse(cx, y - h + r, r, r, 40, math.pi, 2 * math.pi), lw, col)
    a.add(poly((cx + r, y - h + r), (cx + r, y)), lw, col)
    r2 = r - 38
    a.add(poly((cx - r2, y), (cx - r2, y - h + r + 20)), lw - 2, col)
    a.add(ellipse(cx, y - h + r + 20, r2, r2, 32, math.pi, 2 * math.pi), lw - 2, col)
    a.add(poly((cx + r2, y - h + r + 20), (cx + r2, y)), lw - 2, col)


def dome(a, cx, y, w=180, col=FAINT, lw=4):
    a.add(rrect(cx - w / 2, y - 120, w, 120, 4), lw, col)
    a.add(ellipse(cx, y - 120, w * 0.42, w * 0.42, 30, math.pi, 2 * math.pi), lw, col)
    a.add(line(cx, y - 120 - w * 0.42, cx, y - 160 - w * 0.42), lw, col)


def walker(a, x, y, t, col=INK):
    s = math.sin(t * 7)
    a.add(circle(x, y - 205, 24, 36), 5, col)
    a.add(line(x, y - 180, x + 4, y - 85), 6, col)
    a.add(line(x + 4, y - 85, x - 30 * s, y), 6, col)
    a.add(line(x + 4, y - 85, x + 30 * s, y), 6, col)
    a.add(line(x + 2, y - 160, x - 46, y - 118 + 6 * s), 5, col)
    a.add(line(x - 46, y - 210, x - 46, y + 2), 4, WOOD)
    a.add(circle(x + 30, y - 150, 30, 30), 5, col, (232, 220, 196))


def scale(a, cx, y, ang, w=420, col=INK):
    """Balance : y = sol ; ang = inclinaison du fleau (positif : plateau droit descend). Renvoie (gauche, droite)."""
    top = y - 330
    a.add(poly((cx - 90, y), (cx + 90, y)), 7, col)
    a.add(poly((cx - 50, y), (cx, y - 40), (cx + 50, y)), 6, col, WOOD)
    a.add(line(cx, y - 40, cx, top), 8, col)
    a.add(circle(cx, top - 6, 12, 24), 5, col, RED)
    ends = []
    for sgn in (-1, 1):
        ex = cx + sgn * (w / 2) * math.cos(ang)
        ey = top + sgn * (w / 2) * math.sin(ang)
        ends.append((ex, ey))
    a.add(poly(ends[0], ends[1]), 8, col)
    pans = []
    for ex, ey in ends:
        py = ey + 150
        a.add(line(ex, ey, ex - 70, py), 3, col)
        a.add(line(ex, ey, ex + 70, py), 3, col)
        a.add(np.vstack([ellipse(ex, py, 90, 42, 30, 0, math.pi), [[ex - 90, py], [ex + 90, py]]]), 5, col, (230, 220, 200))
        pans.append((ex, py))
    return pans


def stall(a, cx, y, w=560):
    x0, x1 = cx - w / 2, cx + w / 2
    top = y - 420
    a.add(line(x0 + 30, y, x0 + 30, top + 60), 8, INK, wob=0.6)
    a.add(line(x1 - 30, y, x1 - 30, top + 60), 8, INK, wob=0.6)
    n = 7
    sw = w / n
    for i in range(n):
        xa, xb = x0 + i * sw, x0 + (i + 1) * sw
        sc = ellipse((xa + xb) / 2, top + 70, sw / 2, 26, 16, 0, math.pi)
        a.add(np.vstack([[xa, top], [xb, top], [xb, top + 70], sc[::-1], [xa, top + 70]]), 5, INK, RED if i % 2 == 0 else WHITE, wob=0.5)
    a.add(rrect(x0 + 10, y - 170, w - 20, 50, 6), 6, INK, WOOD, wob=0.6)
    a.add(rrect(x0 + 40, y - 120, w - 80, 120, 4), 5, INK, (226, 210, 184), wob=0.6)
    # marchandise sur le comptoir
    jar(a, cx - 170, y - 170, 0.8)
    jar(a, cx - 90, y - 170, 0.65)
    a.add(np.vstack([ellipse(cx + 60, y - 200, 60, 34, 30, math.pi, 2 * math.pi), [[cx + 120, y - 170], [cx, y - 170]]]), 5, INK, (222, 196, 150))
    a.add(np.vstack([ellipse(cx + 170, y - 205, 50, 40, 30, math.pi, 2 * math.pi), [[cx + 220, y - 170], [cx + 120, y - 170]]]), 5, INK, (240, 232, 206))


def jar(a, x, ybase, s=1.0, fill=(214, 160, 92)):
    w, h = 70 * s, 110 * s
    body = np.vstack([ellipse(x, ybase - h * 0.45, w * 0.55, h * 0.45, 40, -math.pi * 0.1, math.pi * 1.1)])
    a.add(np.vstack([[x - w * 0.3, ybase - h * 0.85], [x - w * 0.3, ybase - h * 0.78], body[::-1],
                     [x + w * 0.3, ybase - h * 0.78], [x + w * 0.3, ybase - h * 0.85]]), 5, INK, fill, wob=0.5)
    a.add(rrect(x - w * 0.36, ybase - h * 0.98, w * 0.72, h * 0.14, 4), 5, INK, (240, 228, 200), wob=0.4)


def sun(a, x, y, r=34, col=INK):
    a.add(circle(x, y, r, 40), 5, col, SUN)
    for k in range(8):
        an = k * math.pi / 4
        a.add(line(x + (r + 10) * math.cos(an), y + (r + 10) * math.sin(an),
                   x + (r + 26) * math.cos(an), y + (r + 26) * math.sin(an), 4), 4, col)


def chart(a, x, y, w, h):
    a.add(rrect(x, y, w, h, 16), 5, INK, WHITE)
    a.add(line(x + 40, y + h - 50, x + w - 30, y + h - 50), 4, (150, 142, 132))
    a.add(line(x + 40, y + h - 50, x + 40, y + 30), 4, (150, 142, 132))


def phone(a, cx, cy, w=320, h=600):
    a.add(rrect(cx - w / 2, cy - h / 2, w, h, 44), 8, INK, (40, 38, 36))
    a.add(rrect(cx - w / 2 + 18, cy - h / 2 + 50, w - 36, h - 100, 18), 4, INK, WHITE)
    a.add(rrect(cx - 40, cy - h / 2 + 20, 80, 14, 7), 3, (90, 86, 80), (90, 86, 80))


def cart(a, x, y, s=1.0, col=RED):
    a.add(poly((x - 90 * s, y - 80 * s), (x - 60 * s, y - 80 * s), (x - 35 * s, y), (x + 70 * s, y), (x + 90 * s, y - 60 * s), (x - 50 * s, y - 60 * s)), 7, col)
    a.add(circle(x - 25 * s, y + 25 * s, 12 * s, 20), 6, col)
    a.add(circle(x + 55 * s, y + 25 * s, 12 * s, 20), 6, col)


def signpost(a, cx, y):
    a.add(rrect(cx - 18, y - 520, 36, 520, 6), 6, INK, WOOD, wob=0.6)
    a.add(poly((cx + 200, y - 500), (cx - 170, y - 500), (cx - 250, y - 430), (cx - 170, y - 360), (cx + 200, y - 360), closed=True), 7, INK, WHITE, wob=0.8)


def card(a, cx, cy, ang, w=170, h=250):
    pts = rrect(cx - w / 2, cy - h / 2, w, h, 18)
    a.add(rot(pts, ang, cx, cy), 5, INK, WHITE)
    a.add(rot(rrect(cx - w / 2 + 14, cy - h / 2 + 14, w - 28, h - 28, 12), ang, cx, cy), 3, RED)
    a.add(circle(cx, cy, 44, 40), 5, RED, None)


def nawat(a, x, y, s=1.0):
    pts = []
    for k in range(61):
        t = k / 60 * 2 * math.pi
        pts.append((x + 58 * s * math.cos(t) * (1 - 0.12 * math.cos(t) ** 2), y + 24 * s * math.sin(t) * (1 + 0.15 * abs(math.cos(t)))))
    a.add(np.array(pts), 5, INK, GOLD)
    a.add(line(x - 40 * s, y, x + 40 * s, y, 8), 3, GOLD_D)


def red_x(a, cx, cy, r=150):
    a.add(line(cx - r, cy - r, cx + r, cy + r, 20), 22, RED, wob=2)
    a.add(line(cx + r, cy - r, cx - r, cy + r, 20), 22, RED, wob=2)


# ---------- fond ----------
def background():
    rng = np.random.default_rng(7)
    img = np.zeros((H, W, 4), np.uint8)
    img[:, :, 0], img[:, :, 1], img[:, :, 2], img[:, :, 3] = PAPER[2], PAPER[1], PAPER[0], 255
    noise = rng.normal(0, 5, (H // 2, W // 2)).astype(np.float32)
    noise = cv2.resize(cv2.GaussianBlur(noise, (0, 0), 0.8), (W, H))
    for c in range(3):
        img[:, :, c] = np.clip(img[:, :, c].astype(np.float32) + noise, 0, 255).astype(np.uint8)
    surf = cairo.ImageSurface.create_for_data(memoryview(img.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    a = Art(seed=99, wob=1.8)
    gy = 1790
    a.add(line(40, gy, 1040, gy, 40), 4, FAINT)
    dome(a, 210, gy, 200)
    dome(a, 880, gy, 150)
    for x, h, l in [(90, 230, -20), (380, 190, 25), (650, 250, -30), (1000, 210, 20)]:
        palm(a, x, gy, h, l, FAINT, 4)
    for x in (505, 560):
        a.add(np.vstack([[x - 20, gy], ellipse(x, gy - 90, 20, 20, 20, math.pi, 2 * math.pi)[::-1][::-1], [x + 20, gy]]), 3, FAINT)
    for x, y in [(120, 160), (960, 260), (70, 700), (1010, 820), (90, 1260), (1000, 1330)]:
        a.add(circle(x, y, 5, 10), 3, FAINT)
        a.add(line(x - 14, y, x - 26, y, 3), 3, FAINT)
        a.add(line(x + 14, y, x + 26, y, 3), 3, FAINT)
    draw(ctx, a, 1)
    surf.flush()
    return img


# ---------- textes ----------
_tcache = {}


def timg(key, maker):
    if key not in _tcache:
        im = maker()
        arr = np.array(im)  # RGBA
        bgra = arr[:, :, [2, 1, 0, 3]].astype(np.float32)
        al = bgra[:, :, 3:4] / 255.0
        _tcache[key] = (bgra[:, :, :3] * al, al[:, :, 0])
    return _tcache[key]


def head(s, size=132, maxw=960, fname="lalezar"):
    def mk():
        sz = size
        while True:
            im = txt.rich(txt.parse(s), fname, sz, lead=0.84 if fname == "lalezar" else 1.15)
            if im.width <= maxw or sz < 60:
                return im
            sz -= 6
    return timg(("h", s, size, fname), mk)


def small(s, size=58, col=txt.NOIR, fname="titre"):
    return timg(("s", s, size, col, fname), lambda: txt.rich(txt.parse(s, col), fname, size, lead=1.2))


def paste(frame, ti, cx, top, alpha=1.0, sc=1.0, anchor="top"):
    pre, al = ti
    if alpha <= 0.01:
        return
    if abs(sc - 1) > 0.005:
        nw, nh = max(1, int(pre.shape[1] * sc)), max(1, int(pre.shape[0] * sc))
        pre = cv2.resize(pre, (nw, nh), interpolation=cv2.INTER_LINEAR)
        al = cv2.resize(al, (nw, nh), interpolation=cv2.INTER_LINEAR)
    h, w = al.shape
    x0 = int(round(cx - w / 2))
    y0 = int(round(top - (h / 2 if anchor == "center" else 0)))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    sp = pre[ya - y0:yb - y0, xa - x0:xb - x0] * alpha
    sa = al[ya - y0:yb - y0, xa - x0:xb - x0, None] * alpha
    roi = frame[ya:yb, xa:xb, :3].astype(np.float32)
    frame[ya:yb, xa:xb, :3] = np.clip(roi * (1 - sa) + sp, 0, 255).astype(np.uint8)


def pop(frame, ti, cx, top, t, t0, anchor="top", cold=False):
    """Apparition : petit rebond. cold=True : deja la au debut."""
    if cold and t0 <= 0:
        x = 1.0 if t < 0 else clamp(0.6 + t / 0.5)
        paste(frame, ti, cx, top, 1.0, 0.97 + 0.03 * ease(x), anchor)
        return
    x = (t - t0) / 0.28
    if x <= 0:
        return
    paste(frame, ti, cx, top, ease(x * 1.6), 0.86 + 0.14 * back(x), anchor)


def dots(ctx, frame, k, t):
    xs = [702, 594, 486, 378]
    y = 212
    a = Art(seed=5, wob=0.6)
    a.add(line(xs[0], y, xs[-1], y, 20), 4, (150, 142, 132))
    draw(ctx, a, 1)
    for i, x in enumerate(xs):
        b = Art(seed=10 + i, wob=0.5)
        if i + 1 < k:
            b.add(circle(x, y, 26, 36), 4, INK, INK)
        elif i + 1 == k:
            r = 26 + 6 * math.sin(clamp(t / 0.4) * math.pi)
            b.add(circle(x, y, r, 36), 4, RED, RED)
        else:
            b.add(circle(x, y, 26, 36), 4, (150, 142, 132), PAPER)
        draw(ctx, b, 1)
    return [(small(str(i + 1), 38, (255, 255, 255) if i + 1 <= k else txt.GRIS, "lalezar"), x, y) for i, x in enumerate(xs)]


# ---------- scenes ----------
def S(t, T, f, ctx):
    """Chaque scene : renvoie la liste des textes a poser apres le dessin."""
    return []


def sc00(t, T, ctx, fr):
    a = Art(seed=1)
    gy = 1450
    a.add(line(150, gy, 930, gy, 30), 5, INK)
    gate(a, 330, gy, 230, 360)
    palm(a, 560, gy, 280, 35)
    palm(a, 640, gy, 220, -25)
    draw(ctx, a, 1)
    w = Art(seed=2)
    walker(w, 900 - 150 * ease(t / T), gy, t)
    draw(ctx, w, 1)
    return [("pop", head("وصل المدينة|*مُهاجـرًا*"), 540, 360, 0.0, True),
            ("pop", small("يحتاج *المالَ والبيت*", 72, fname="titre"), 540, 1520, 2.45, False)]


def coins_split(ctx, t, t0, t1, cx=540, yb=1400, heights=(3, 5, 7, 8, 7, 5, 3), gap=150, seed=3, p=1.0):
    n = len(heights)
    sp = ease((t - t0) / (t1 - t0))
    a = Art(seed=seed, wob=0.5)
    pile(a, cx, yb, list(heights), 84, shift=lambda i: (-gap if i < n / 2 - 0.1 else gap if i > n / 2 - 0.6 else 0) * sp)
    draw(ctx, a, p)
    return sp


def sc01(t, T, ctx, fr):
    heights = (3, 5, 7, 8, 8, 7, 5, 3)
    sp = coins_split(ctx, t, 1.6, 2.8, heights=heights, gap=120, p=ease(t / 0.8))
    if t > 0.9:
        d = Art(seed=4, wob=0.3)
        for k in range(10):
            ya = 900 + k * 58
            d.add(line(540, ya, 540, ya + 30, 4), 7, RED)
        draw(ctx, d, ease((t - 0.9) / 0.4))
    out = [("pop", head("نصفُ ماله..."), 540, 360, 0.0, True),
           ("pop", head("*فرفـض*", 170), 540, 560, 3.6, False)]
    if t > 3.6:
        x = Art(seed=6)
        red_x(x, 760, 1190, 120)
        draw(ctx, x, ease((t - 3.6) / 0.35))
    if sp > 0.3:
        out.append(("paste", small("50%", 80, txt.ROUGE, "lalezar"), 300, 860, ease((sp - 0.3) / 0.3)))
        out.append(("paste", small("50%", 80, txt.ROUGE, "lalezar"), 780, 860, ease((sp - 0.3) / 0.3)))
    return out


def sc02(t, T, ctx, fr):
    out = [("pop", small("الصحابي", 60, txt.GRIS), 540, 300, 0.0, True),
           ("pop", head("*عبد الرحمن*|*بن عوف*", 150), 540, 380, 0.0, True)]
    if t > 2.0:
        a = Art(seed=7)
        a.add(circle(735, 1160, 150, 70), 6, INK, WHITE)
        a.add(circle(345, 1160, 150, 70), 6, INK, WHITE)
        a.add(line(495, 1160, 585, 1160, 10), 7, RED)
        a.add(circle(540, 1160, 22, 30), 6, RED, RED)
        draw(ctx, a, ease((t - 2.0) / 0.9))
        out += [("pop", small("آخى النبي ﷺ بينهما", 62), 540, 880, 2.2, False),
                ("pop", small("عبد الرحمن", 54), 735, 1160, 2.7, False, "center"),
                ("pop", small("سعد بن|الربيع", 54), 345, 1160, 3.6, False, "center")]
    out.append(("note", "رواه البخاري"))
    return out


def sc03(t, T, ctx, fr):
    heights = (3, 5, 7, 8, 8, 7, 5, 3)
    sp = coins_split(ctx, t, 1.3, 2.5, heights=heights, gap=150, p=ease(t / 0.6), seed=8)
    out = [("pop", small("فقال له سعد:", 62, txt.GRIS), 540, 300, 0.0, True),
           ("pop", head("أُقاسِمُك مالي|*نصفيـن*"), 540, 380, 0.0, True)]
    if sp > 0.5:
        out.append(("paste", small("لك", 70, txt.ROUGE, "lalezar"), 820, 1450, ease((sp - 0.5) / 0.3)))
        out.append(("paste", small("لي", 70, txt.NOIR, "lalezar"), 260, 1450, ease((sp - 0.5) / 0.3)))
    out.append(("note", "رواه البخاري"))
    return out


def sc04(t, T, ctx, fr):
    out = [("pop", small("فأجابه بجملة واحدة:", 62, txt.GRIS), 540, 300, 0.0, True),
           ("pop", small("بارك الله لك في أهلك ومالك...", 72, fname="titre"), 540, 400, 2.2, False),
           ("pop", head("*دُلَّني على السوق*", 150), 540, 520, 4.75, False)]
    a = Art(seed=9)
    signpost(a, 560, 1500)
    draw(ctx, a, ease((t - 0.2) / 1.2))
    if t > 4.75:
        out.append(("pop", small("السوق", 92, txt.ROUGE, "lalezar"), 545, 1070, 4.8, False, "center"))
    out.append(("note", "رواه البخاري"))
    return out


def sc05(t, T, ctx, fr):
    out = [("pop", small("وفي هذه الجملة...", 62, txt.GRIS), 540, 300, 0.0, True),
           ("pop", head("أربـع *قواعد*", 150), 540, 400, 1.45, False)]
    xs = [780, 620, 460, 300]
    angs = [0.12, 0.04, -0.04, -0.12]
    for i, (x, an) in enumerate(zip(xs, angs)):
        t0 = 1.45 + i * 0.22
        if t > t0:
            k = ease((t - t0) / 0.3)
            a = Art(seed=20 + i, wob=0.6)
            card(a, x, 1150 + 40 * (1 - k) + abs(i - 1.5) * 18, an)
            draw(ctx, a, k)
            out.append(("paste", small(str(i + 1), 80, txt.ROUGE, "lalezar"), x, 1150 + abs(i - 1.5) * 18, k, "center"))
    return out


def rule_base(k, t, label, ctx):
    return [("dots", k), ("pop", small(label, 60, txt.ROUGE), 540, 300, 0.0, True)]


def sc06(t, T, ctx, fr):
    out = rule_base(1, t, "القاعدة الأولى", ctx)
    out.append(("pop", head("لا تأخذ ما تستطيع|*أن تكسبه*"), 540, 390, 1.5, False))
    ang = -0.22 * ease((t - 4.1) / 0.8)
    a = Art(seed=30)
    pans = scale(a, 540, 1480, ang)
    draw(ctx, a, ease(t / 1.0))
    (lx, ly), (rx, ry) = pans
    c = Art(seed=31, wob=0.4)
    stack(c, rx, ry - 10, 3, rx=46, ry=12, th=10)
    draw(ctx, c, ease((t - 0.6) / 0.5))
    if t > 4.1:
        out.append(("paste", small("الكرامة", 64, txt.ROUGE, "lalezar"), lx, ly - 40, ease((t - 4.1) / 0.3), "center"))
    out.append(("paste", small("المال", 52, txt.NOIR, "lalezar"), rx, ry + 80, ease((t - 0.8) / 0.4), "center"))
    out.append(("pop", small("الكرامة قبل *المال*", 72), 540, 1560, 4.1, False))
    return out


def sc07(t, T, ctx, fr):
    out = rule_base(2, t, "القاعدة الثانية", ctx)
    out.append(("pop", head("اسأل عن|*السوق*"), 540, 390, 1.65, False))
    a = Art(seed=40)
    stall(a, 540, 1440)
    draw(ctx, a, ease((t - 0.2) / 1.6))
    if t > 3.0:
        b = Art(seed=41, wob=0.8)
        arc1 = ellipse(540, 1170, 360, 330, 40, math.pi * 1.15, math.pi * 1.85)
        arc2 = ellipse(540, 1170, 360, 330, 40, math.pi * 0.15, math.pi * 0.85)
        for arc in (arc1, arc2):
            b.add(arc, 7, RED)
            e, d = arc[-1], arc[-1] - arc[-4]
            d = d / (np.hypot(*d) + 1e-6)
            nrm = np.array([-d[1], d[0]])
            b.add(np.vstack([e - d * 30 + nrm * 18, e, e - d * 30 - nrm * 18]), 7, RED)
        draw(ctx, b, ease((t - 3.0) / 1.0))
        out.append(("pop", small("يُباع", 60, txt.ROUGE, "lalezar"), 160, 990, 3.4, False, "center"))
        out.append(("pop", small("يُشترى", 60, txt.ROUGE, "lalezar"), 920, 1330, 4.5, False, "center"))
    out.append(("pop", small("سوق بني *قينقاع*", 70), 540, 1540, 5.8, False))
    out.append(("note", "رواه البخاري"))
    return out


def sc08(t, T, ctx, fr):
    out = rule_base(3, t, "القاعدة الثالثة", ctx)
    out.append(("pop", head("ابدأ|*صغيرًا*"), 540, 390, 1.65, False))
    a = Art(seed=50)
    a.add(np.vstack([ellipse(540, 1000, 250, 40, 40, 0, math.pi), [[290, 1000], [790, 1000]]]), 5, INK, (226, 210, 184))
    jar(a, 450, 990, 1.0)
    a.add(np.vstack([ellipse(640, 960, 70, 44, 30, math.pi, 2 * math.pi), [[710, 990], [570, 990]]]), 5, INK, (240, 232, 206))
    draw(ctx, a, ease((t - 3.0) / 0.8))
    if t > 3.0:
        out.append(("pop", small("سمن", 50, txt.GRIS, "lalezar"), 450, 1060, 5.8, False))
        out.append(("pop", small("أقط", 50, txt.GRIS, "lalezar"), 640, 1060, 5.3, False))
    if t > 6.1:
        c = Art(seed=51)
        chart(c, 250, 1150, 580, 340)
        draw(ctx, c, ease((t - 6.1) / 0.5))
        d = Art(seed=52, wob=0.6)
        d.add(poly((290, 1440), (560, 1440), (600, 1405), (780, 1395)), 9, RED)
        draw(ctx, d, ease((t - 6.3) / 1.6))
        out.append(("pop", small("رِبحٌ صغير...|لكنّه *رِبح*", 60), 540, 1530, 6.3, False))
    return out


def sc09(t, T, ctx, fr):
    out = rule_base(4, t, "القاعدة الرابعة", ctx)
    out.append(("pop", head("*داوِم*", 190), 540, 380, 1.6, False))
    c = Art(seed=60)
    chart(c, 210, 880, 660, 560)
    draw(ctx, c, ease(t / 0.5))
    n = 7
    prog = ease((t - 2.6) / 3.0)
    xs = np.linspace(260, 830, n + 1)
    ys = [1380 - 20 * i - 4.5 * i * i for i in range(n + 1)]
    pts = [(xs[0], ys[0])]
    for i in range(n):
        pts.append((xs[i + 1] - 10, ys[i]))
        pts.append((xs[i + 1], ys[i + 1]))
    d = Art(seed=61, wob=0.5)
    d.add(poly(*pts, n=6), 9, RED)
    draw(ctx, d, prog)
    for i in range(n):
        ti = 2.6 + 3.0 * (i + 0.5) / n
        if t > ti:
            s = Art(seed=70 + i, wob=0.4)
            k = back((t - ti) / 0.3)
            sun(s, (xs[i] + xs[i + 1]) / 2, 960, 22 * k)
            draw(ctx, s, 1)
    out.append(("pop", small("كلَّ صباحٍ إلى *السوق*", 72), 540, 1520, 4.0, False))
    out.append(("note", "رواه البخاري"))
    return out


def sc10(t, T, ctx, fr):
    out = [("pop", small("بعد أيامٍ قليلة... تزوّج", 64, txt.GRIS), 540, 300, 0.0, True),
           ("pop", head("مهرُها: وزنُ نواةٍ|من *ذهب*"), 540, 390, 2.55, False)]
    ang = 0.18 * ease((t - 2.9) / 0.7)
    a = Art(seed=80)
    pans = scale(a, 540, 1500, ang, 440)
    draw(ctx, a, ease(t / 1.0))
    if t > 2.6:
        (lx, ly), (rx, ry) = pans
        n = Art(seed=81, wob=0.3)
        nawat(n, rx, ry - 30 - 60 * (1 - ease((t - 2.6) / 0.3)), 0.9)
        draw(ctx, n, 1)
    out.append(("note", "رواه البخاري"))
    return out


def sc11(t, T, ctx, fr):
    out = [("pop", head("من *أغنى*|الصحابة", 160), 540, 380, 0.0, True)]
    a = Art(seed=90, wob=0.4)
    for j, (x, nmax) in enumerate([(320, 14), (540, 22), (760, 17)]):
        n = int(round(nmax * ease((t - 0.1 * j) / 1.5)))
        stack(a, x, 1480, max(1, n))
    draw(ctx, a, 1)
    return out


def sc12(t, T, ctx, fr):
    out = [("pop", small("واليوم...", 64, txt.GRIS), 540, 300, 0.0, True),
           ("pop", head("السوق|في *جيبك*", 160), 540, 390, 0.9, False)]
    a = Art(seed=100)
    phone(a, 540, 1190, 330, 620)
    draw(ctx, a, ease(t / 0.6))
    if t > 0.6:
        b = Art(seed=101, wob=0.6)
        x0, top, w = 410, 990, 260
        for i in range(5):
            xa, xb = x0 + i * w / 5, x0 + (i + 1) * w / 5
            sc = ellipse((xa + xb) / 2, top + 40, w / 10, 14, 12, 0, math.pi)
            b.add(np.vstack([[xa, top], [xb, top], [xb, top + 40], sc[::-1], [xa, top + 40]]), 4, INK, RED if i % 2 == 0 else WHITE)
        b.add(rrect(430, 1060, 220, 110, 8), 4, INK, (226, 210, 184))
        cart(b, 540, 1330, 0.9)
        draw(ctx, b, ease((t - 0.6) / 0.9))
    return out


def sc13(t, T, ctx, fr):
    out = [("pop", head("لو عرض عليك أحدٌ|نصفَ ماله اليوم...", 112), 540, 330, 0.0, True),
           ("pop", small("هل كنتَ ستقول:", 76, txt.NOIR, "lalezar"), 540, 720, 2.9, False),
           ("pop", head("*دُلَّني على السوق؟*", 150), 540, 840, 4.1, False)]
    if t > 4.1:
        a = Art(seed=110)
        signpost(a, 560, 1560)
        draw(ctx, a, ease((t - 4.1) / 0.8))
        out.append(("pop", small("السوق", 80, txt.ROUGE, "lalezar"), 545, 1130, 4.7, False, "center"))
    out.append(("pop", small("قل لنا في التعليقات", 54, txt.GRIS), 540, 1640, 5.0, False))
    return out


SCENES = [sc00, sc01, sc02, sc03, sc04, sc05, sc06, sc07, sc08, sc09, sc10, sc11, sc12, sc13]
BG = None


def durations():
    d = []
    for i in range(len(SCENES)):
        p = f"{ROOT}/voix_mazen/{i:02d}_n.wav"
        d.append(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])))
    d[-1] += 1.4
    return d


def frame_at(i, t, T):
    global BG
    if BG is None:
        BG = background()
    fr = BG.copy()
    surf = cairo.ImageSurface.create_for_data(memoryview(fr.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    out = SCENES[i](t, T, ctx, fr)
    texts = []
    for o in out:
        if o[0] == "dots":
            texts += [("paste", ti, x, y, 1.0, "center") for ti, x, y in dots(ctx, fr, o[1], t)]
        else:
            texts.append(o)
    surf.flush()
    del ctx, surf
    paste(fr, small("Comflix", 40, txt.GRIS, "lalezar"), 540, 80, 0.8)
    for o in texts:
        if o[0] == "pop":
            anchor = o[6] if len(o) > 6 else "top"
            pop(fr, o[1], o[2], o[3], t, o[4], anchor, o[5])
        elif o[0] == "paste":
            anchor = o[5] if len(o) > 5 else "top"
            paste(fr, o[1], o[2], o[3], o[4], 1.0, anchor)
        elif o[0] == "note":
            paste(fr, small(o[1], 40, txt.GRIS, "texte"), 540, 1680, 0.9)
    z = 1.0 + 0.03 * t / max(T, 0.1)
    if z > 1.001:
        M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * 0.45 * (1 - z)]])
        fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return fr


def render_scene(i, d=None):
    d = d or durations()
    starts = np.r_[0, np.cumsum(d)]
    f0, f1 = int(round(starts[i] * FPS)), int(round(starts[i + 1] * FPS))
    T = d[i]
    os.makedirs(f"{ROOT}/parts", exist_ok=True)
    tmp = f"{ROOT}/parts/s{i:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for k in range(f1 - f0):
        t = (f0 + k) / FPS - starts[i]
        p.stdin.write(frame_at(i, t, T).tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode == 0:
        os.replace(tmp, f"{ROOT}/parts/s{i:02d}.mp4")


def final():
    n = len(SCENES)
    with open(f"{ROOT}/parts/list.txt", "w") as f:
        for i in range(n):
            f.write(f"file 's{i:02d}.mp4'\n")
    ins = []
    for i in range(n):
        ins += ["-i", f"{ROOT}/voix_mazen/{i:02d}_n.wav"]
    filt = "".join(f"[{k}:a]" for k in range(n)) + f"concat=n={n}:v=0:a=1,apad=pad_dur=1.4,loudnorm=I=-15:TP=-1.5[a]"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", filt, "-map", "[a]", "-ar", "44100", f"{ROOT}/parts/voix.m4a"])
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{ROOT}/parts/list.txt", "-i", f"{ROOT}/parts/voix.m4a",
                           "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                           f"{ROOT}/comflix_awf_mazen.mp4"])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "still":
        d = durations()
        for spec in sys.argv[2:]:
            i, t = spec.split("@")
            i, t = int(i), float(t)
            fr = frame_at(i, t, d[i])
            cv2.imwrite(f"{ROOT}/still_{i:02d}_{t:.1f}.jpg", fr[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
    elif cmd == "scene":
        d = durations()
        for i in sys.argv[2:]:
            render_scene(int(i), d)
    elif cmd == "final":
        final()

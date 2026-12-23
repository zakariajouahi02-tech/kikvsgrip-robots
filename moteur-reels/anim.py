#!/usr/bin/env python3
"""Moteur des prototypes « psychologie » et « histoire » en style D (bonhomme encre + nuit neon).
Usage : python3 anim.py psy|hist [STILLS=t1,t2 pour des images fixes]"""
import json
import math
import os
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "/home/claude/proto/stick")
import stickstyles as SS  # noqa: E402
from scripts import PSY, HIST  # noqa: E402

W, H, FPS = 1080, 1920, 30
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
LALEZAR = "/home/claude/proto/ar/fonts/Lalezar-Regular.ttf"
TAJAWAL = "/home/claude/proto/ar/fonts/Tajawal-ExtraBold.ttf"
MODE, SEGT = "psy", []
THEME = os.environ.get("THEME", "nuit")
AR = os.environ.get("LANGUE") == "ar"
AR_LAB = {"CASH": "كاش", "CARD": "كارت", "AVERAGE BID": "متوسط المزايدة", "PAIN": "الوجع", "OFF": "اتطفى",
          "DEBT": "ديون", "24H": "24 ساعة", "OR": "ولا", "HA": "هه"}
_lab = {}


def ar_label(c, s, x, y, size, col, outline, ow):
    key_ = (s, int(size), col, outline, ow)
    if key_ not in _lab:
        f = ImageFont.truetype(LALEZAR, int(size * 1.05))
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bb = d0.textbbox((0, 0), s, font=f, stroke_width=int(ow * 0.8), direction="rtl")
        w_, h_ = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
        im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), s, font=f, direction="rtl",
                                fill=tuple(int(v * 255) for v in col[:3]) + (255,),
                                stroke_width=int(ow * 0.8) if outline else 0,
                                stroke_fill=tuple(int(v * 255) for v in (outline or INK)[:3]) + (255,))
        a = np.asarray(im).astype(np.uint16)
        bgra = np.empty((h_, w_, 4), np.uint8)
        bgra[:, :, 0] = (a[:, :, 2] * a[:, :, 3] // 255)
        bgra[:, :, 1] = (a[:, :, 1] * a[:, :, 3] // 255)
        bgra[:, :, 2] = (a[:, :, 0] * a[:, :, 3] // 255)
        bgra[:, :, 3] = a[:, :, 3]
        buf = bytearray(bgra.tobytes())
        surf_ = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w_, h_, w_ * 4)
        _lab[key_] = (surf_, buf, w_, h_)
    surf_, _, w_, h_ = _lab[key_]
    c.set_source_surface(surf_, x - w_ / 2, y - h_ / 2)
    c.paint()
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
rgb = SS.rgb
INK, WHITE = rgb("#11121c"), rgb("#ffffff")
PINK, CYAN, GOLD = rgb("#ff4fd8"), rgb("#59e1ff"), rgb("#ffcf3a")
GREEN, RED, ICE, NAVY = rgb("#3ddc84"), rgb("#ff4a5a"), rgb("#c8f3ff"), rgb("#1d2a5c")
CX, FEET = 540, 1290


# ---------------------------------------------------------------- petits outils
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def eout(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):
    x = clamp(x)
    c1 = 1.9
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


class Pop:
    """with Pop(c, x, y, lt, delay): dessine un objet qui apparait en rebondissant."""

    def __init__(self, c, x, y, lt, delay=0.0, d=0.38, rot=0.0):
        self.c, self.x, self.y = c, x, y
        self.k = back((lt - delay) / d)
        self.rot = rot

    def __enter__(self):
        c = self.c
        c.save()
        c.translate(self.x, self.y)
        c.scale(max(self.k, 0.0001), max(self.k, 0.0001))
        if self.rot:
            c.rotate(math.radians(self.rot))
        c.translate(-self.x, -self.y)
        return self.k > 0.001

    def __exit__(self, *a):
        self.c.restore()


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def fill_stroke(c, fill, stroke=INK, width=7):
    c.set_source_rgba(*fill)
    c.fill_preserve()
    c.set_line_width(width)
    c.set_source_rgba(*stroke)
    c.stroke()


def txt(c, s, x, y, size, col=WHITE, outline=INK, ow=8, font="Anton", anchor="c"):
    if MODE == "ar" and s in AR_LAB:
        return ar_label(c, AR_LAB[s], x, y, size, col, outline, ow)
    c.select_font_face(font, 0, 0)
    c.set_font_size(size)
    ext = c.text_extents(s)
    w = ext[4]
    ox = {"c": -w / 2, "l": 0, "r": -w}[anchor]
    c.move_to(x + ox, y + size * 0.36)
    c.text_path(s)
    if outline:
        c.set_line_width(ow)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgba(*outline)
        c.stroke_preserve()
    c.set_source_rgba(*col)
    c.fill()


# ---------------------------------------------------------------- le bonhomme
EXTRA = {
    "hold": dict(arms=[((-55, -205), (-70, -140)), ((75, -235), (150, -258))],
                 legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=-3),
    "hold2": dict(arms=[((-75, -235), (-150, -258)), ((75, -235), (150, -258))],
                  legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=0),
    "point": dict(arms=[((-55, -205), (-70, -140)), ((90, -280), (175, -330))],
                  legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=-6),
}


def perso(c, x, y, mood="neutral", s=1.0, pose=None, t=0.0, robe=False, cap=False, flip=False):
    base = EXTRA.get(pose) or SS.POSES.get(pose or mood) or SS.POSES["neutral"]
    arms = [list(a) for a in base["arms"]]
    legs = [list(l) for l in base["legs"]]
    tilt = base["tilt"]
    if pose == "wave":
        arms[1] = [(75, -300), (112 + 28 * math.sin(t * 10), -405)]
    if pose == "walk":
        ph = math.sin(t * 7)
        legs = [[(-12 + 22 * ph, -75), (-20 + 48 * ph, 0)], [(12 - 22 * ph, -75), (20 - 48 * ph, 0)]]
        arms = [[(-45 - 15 * ph, -205), (-48 - 40 * ph, -145)], [(45 + 15 * ph, -205), (48 + 40 * ph, -145)]]
    bob = 4 * s * math.sin(t * 3.2)
    fx = -1 if flip else 1
    T = lambda p: (x + fx * p[0] * s, y + p[1] * s + (bob if p[1] < -100 else 0))  # noqa: E731
    body = [[T(SS.NECK), T(SS.HIP)]] + [[T(SS.HIP), T(k), T(f)] for (k, f) in legs]
    armsegs = [[T(SS.SHOULDER), T(e), T(h)] for (e, h) in arms]
    ink_style = THEME in ("encre", "trait")
    for sg in body:
        SS.line(c, sg, (14 if ink_style else 22) * s, INK)
    if not ink_style:
        for sg in body:
            SS.line(c, sg, 12 * s, WHITE)
    if robe:
        c.move_to(*T((-48, -282)))
        c.line_to(*T((48, -282)))
        c.line_to(*T((88, -40)))
        c.line_to(*T((-88, -40)))
        c.close_path()
        fill_stroke(c, RED, INK, 7 * s)
        SS.line(c, [T((-20, -282)), T((0, -200)), T((20, -282))], 9 * s, GOLD)
        SS.line(c, [T((0, -200)), T((0, -45))], 5 * s, rgb("#a8122a"))
    for sg in armsegs:
        SS.line(c, sg, (14 if ink_style and not robe else 22) * s, INK)
    if not ink_style or robe:
        for sg in armsegs:
            SS.line(c, sg, 12 * s, RED if robe else WHITE)
    for (e, h) in arms:
        if ink_style:
            SS.circle(c, *T(h), 10 * s, fill=INK)
        else:
            SS.circle(c, *T(h), 10 * s, fill=WHITE, stroke=INK, width=5 * s)
    R = 72 * s
    hx, hy = T((0, -360))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(fx * tilt))
    SS.circle(c, 0, 0, R, fill=WHITE, stroke=INK, width=11 * s)
    SS.face(c, 0, 0, R, mood if mood in ("neutral", "happy", "shock", "think", "sad") else "neutral",
            INK, WHITE, PINK, eye="big")
    if cap:
        c.move_to(-R * 1.02, -R * 0.42)
        c.curve_to(-R * 0.9, -R * 1.25, R * 0.9, -R * 1.25, R * 1.02, -R * 0.42)
        c.close_path()
        fill_stroke(c, NAVY, INK, 6 * s)
        c.rectangle(-R * 1.05, -R * 0.55, R * 2.1, R * 0.2)
        fill_stroke(c, INK, INK, 2)
        c.move_to(-R * 0.2, -R * 0.38)
        c.curve_to(R * 0.4, -R * 0.2, R * 1.2, -R * 0.25, R * 1.35, -R * 0.45)
        c.line_to(R * 0.9, -R * 0.42)
        c.close_path()
        fill_stroke(c, INK, INK, 3)
        SS.circle(c, 0, -R * 0.78, R * 0.14, fill=GOLD, stroke=INK, width=3)
    c.restore()
    return {"rh": T(arms[1][1]), "lh": T(arms[0][1]), "head": (hx, hy), "R": R}


# ---------------------------------------------------------------- objets
def coin(c, x, y, r):
    SS.circle(c, x, y, r, fill=GOLD, stroke=INK, width=max(3, r * 0.2))
    txt(c, "$", x, y - r * 0.08, r * 1.2, INK, None)


def wallet(c, x, y, s=1.0, rot=-12):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    rrect(c, -70 * s, -45 * s, 140 * s, 95 * s, 14 * s)
    fill_stroke(c, rgb("#9b5e3c"), INK, 7 * s)
    rrect(c, -70 * s, -45 * s, 140 * s, 38 * s, 12 * s)
    fill_stroke(c, rgb("#b8744d"), INK, 6 * s)
    SS.circle(c, 52 * s, -26 * s, 8 * s, fill=GOLD, stroke=INK, width=3)
    c.restore()


def cash(c, x, y, s=1.0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    rrect(c, -85 * s, -45 * s, 170 * s, 90 * s, 8 * s)
    fill_stroke(c, GREEN, INK, 7 * s)
    rrect(c, -68 * s, -30 * s, 136 * s, 60 * s, 6 * s)
    c.set_line_width(4 * s)
    c.set_source_rgba(*rgb("#0f7a44"))
    c.stroke()
    SS.circle(c, 0, 0, 22 * s, fill=rgb("#bff5d4"), stroke=rgb("#0f7a44"), width=4 * s)
    txt(c, "$", 0, -2 * s, 34 * s, rgb("#0f7a44"), None)
    c.restore()


def card(c, x, y, s=1.0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    rrect(c, -95 * s, -60 * s, 190 * s, 120 * s, 14 * s)
    g = cairo.LinearGradient(-95 * s, -60 * s, 95 * s, 60 * s)
    g.add_color_stop_rgba(0, *PINK)
    g.add_color_stop_rgba(1, *rgb("#7b5cff"))
    c.set_source(g)
    c.fill_preserve()
    c.set_line_width(7 * s)
    c.set_source_rgba(*INK)
    c.stroke()
    rrect(c, -70 * s, -25 * s, 38 * s, 30 * s, 5 * s)
    fill_stroke(c, GOLD, INK, 4 * s)
    for i in range(4):
        c.rectangle((-70 + i * 36) * s, 25 * s, 26 * s, 8 * s)
    c.set_source_rgba(1, 1, 1, 0.85)
    c.fill()
    c.restore()


def brain(c, x, y, s=1.0, k=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s * k, s * k)
    for sx in (-1, 1):
        c.move_to(0, -95)
        c.curve_to(sx * 70, -125, sx * 150, -80, sx * 140, -10)
        c.curve_to(sx * 160, 50, sx * 100, 105, sx * 30, 90)
        c.curve_to(sx * 10, 95, 0, 80, 0, 70)
        c.close_path()
        fill_stroke(c, rgb("#ff8fd9"), INK, 8)
    for (px, py, r, a0, a1) in ((-75, -40, 35, 200, 380), (-60, 30, 30, 160, 340), (75, -45, 35, 160, 340),
                                (60, 25, 30, 200, 380), (-105, 5, 22, 250, 420), (105, 0, 22, 120, 290)):
        c.set_line_width(7)
        c.set_source_rgba(*rgb("#c2187f"))
        c.arc(px, py, r, math.radians(a0), math.radians(a1))
        c.stroke()
    SS.line(c, [(0, -90), (0, 75)], 7, INK)
    c.restore()


def bolt(c, x, y, s=1.0, col=GOLD):
    pts = [(0, -60), (-28, 8), (-4, 8), (-18, 62), (30, -14), (4, -14), (16, -60)]
    c.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for p in pts[1:]:
        c.line_to(x + p[0] * s, y + p[1] * s)
    c.close_path()
    fill_stroke(c, col, INK, 5 * s)


def ticket(c, x, y, s=1.0, rot=0, col=rgb("#ff9f43")):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    c.move_to(-110 * s, -55 * s)
    c.line_to(110 * s, -55 * s)
    c.line_to(110 * s, -15 * s)
    c.arc_negative(110 * s, 0, 15 * s, -math.pi / 2, math.pi / 2)
    c.line_to(110 * s, 55 * s)
    c.line_to(-110 * s, 55 * s)
    c.line_to(-110 * s, 15 * s)
    c.arc_negative(-110 * s, 0, 15 * s, math.pi / 2, -math.pi / 2)
    c.close_path()
    fill_stroke(c, col, INK, 7 * s)
    SS.line(c, [(55 * s, -45 * s), (55 * s, 45 * s)], 4 * s, INK)
    txt(c, "ADMIT", -25 * s, -14 * s, 34 * s, INK, None)
    txt(c, "TWO", -25 * s, 22 * s, 34 * s, INK, None)
    c.restore()


def ball(c, x, y, r, rot=0):
    SS.circle(c, x, y, r, fill=rgb("#ff8a2a"), stroke=INK, width=r * 0.1)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.set_line_width(r * 0.07)
    c.set_source_rgba(*INK)
    c.move_to(-r, 0)
    c.line_to(r, 0)
    c.move_to(0, -r)
    c.line_to(0, r)
    c.stroke()
    for sx in (-1, 1):
        c.arc(sx * r * 1.25, 0, r * 0.85, math.pi / 2 + (0 if sx < 0 else math.pi), 3 * math.pi / 2 + (0 if sx < 0 else math.pi))
        c.stroke()
    c.restore()


def chair(c, x, y, s=1.0, fancy=False):
    col = rgb("#b5332e") if fancy else rgb("#c8a06a")
    c.rectangle(x - 60 * s, y - 70 * s, 120 * s, 25 * s)
    fill_stroke(c, col, INK, 6 * s)
    c.rectangle(x - 55 * s, y - 210 * s, 110 * s, 140 * s)
    fill_stroke(c, col, INK, 6 * s)
    for lx in (-50, 50):
        SS.line(c, [(x + lx * s, y - 45 * s), (x + lx * s, y)], 10 * s, INK)


def desk(c, x, y, s=1.0):
    c.rectangle(x - 120 * s, y - 120 * s, 240 * s, 28 * s)
    fill_stroke(c, rgb("#6b3f2a"), INK, 6 * s)
    c.rectangle(x + 30 * s, y - 92 * s, 80 * s, 92 * s)
    fill_stroke(c, rgb("#7d4b31"), INK, 6 * s)
    SS.line(c, [(x - 105 * s, y - 92 * s), (x - 105 * s, y)], 12 * s, INK)
    SS.circle(c, x + 70 * s, y - 60 * s, 6 * s, fill=GOLD)


def frame(c, x, y, s=1.0):
    c.rectangle(x - 80 * s, y - 60 * s, 160 * s, 120 * s)
    fill_stroke(c, GOLD, INK, 7 * s)
    c.rectangle(x - 60 * s, y - 42 * s, 120 * s, 84 * s)
    fill_stroke(c, rgb("#7ec8ff"), INK, 4 * s)
    c.move_to(x - 60 * s, y + 42 * s)
    c.line_to(x - 15 * s, y - 10 * s)
    c.line_to(x + 15 * s, y + 20 * s)
    c.line_to(x + 35 * s, y)
    c.line_to(x + 60 * s, y + 42 * s)
    c.close_path()
    c.set_source_rgba(*rgb("#2e8b57"))
    c.fill()


def tag(c, x, y, s, label):
    rrect(c, x - 70 * s, y - 28 * s, 140 * s, 56 * s, 12 * s)
    fill_stroke(c, WHITE, INK, 5 * s)
    txt(c, label, x, y, 36 * s, RED, None)


def bag(c, x, y, s=1.0, col=PINK):
    c.move_to(x - 60 * s, y - 120 * s)
    c.line_to(x + 60 * s, y - 120 * s)
    c.line_to(x + 75 * s, y)
    c.line_to(x - 75 * s, y)
    c.close_path()
    fill_stroke(c, col, INK, 6 * s)
    c.set_line_width(8 * s)
    c.set_source_rgba(*INK)
    c.arc(x, y - 120 * s, 32 * s, math.pi, 2 * math.pi)
    c.stroke()


def bubble(c, x, y, w, h, tail=(-1, 1)):
    rrect(c, x - w / 2, y - h / 2, w, h, 40)
    fill_stroke(c, WHITE, INK, 8)
    c.move_to(x + tail[0] * w * 0.15, y + h / 2 - 4)
    c.line_to(x + tail[0] * w * 0.32, y + h / 2 + 60)
    c.line_to(x + tail[0] * w * 0.02, y + h / 2 - 4)
    c.close_path()
    fill_stroke(c, WHITE, INK, 8)
    c.rectangle(x + tail[0] * w * 0.15 - 2, y + h / 2 - 12, abs(tail[0] * w * 0.13) + 6, 14)
    c.set_source_rgba(*WHITE)
    c.fill()


def stars(c, t, n=40, seed=3, top=470, bottom=1250):
    rs = np.random.RandomState(seed)
    for i in range(n):
        x, y = rs.uniform(60, 1020), rs.uniform(top, bottom)
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 2.5 + i))
        SS.circle(c, x, y, rs.uniform(2, 4.5), fill=(1, 1, 1, a))


def sea(c, y, t, col=rgb("#14306b")):
    c.move_to(-300, y)
    for x in range(0, W + 40, 40):
        c.line_to(x, y + 10 * math.sin(x / 70 + t * 2))
    c.line_to(W + 300, y)
    c.line_to(W + 300, H + 400)
    c.line_to(-300, H + 400)
    c.line_to(-300, y)
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()
    for k in range(3):
        yy = y + 50 + k * 60
        c.move_to(40, yy)
        for x in range(40, W - 40, 30):
            c.line_to(x, yy + 6 * math.sin(x / 45 + t * 3 + k))
        c.set_line_width(4)
        c.set_source_rgba(*CYAN[:3], 0.35)
        c.stroke()


def ship(c, x, y, s=1.0, tilt=0.0):
    """Paquebot a 4 cheminees vu de cote ; (x, y) = milieu de la ligne de flottaison."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(tilt))
    c.scale(s, s)
    c.move_to(-430, -120)
    c.line_to(440, -120)
    c.line_to(400, 0)
    c.line_to(-400, 0)
    c.close_path()
    fill_stroke(c, rgb("#14141c"), INK, 6)
    c.rectangle(-405, -18, 808, 18)
    c.set_source_rgba(*rgb("#b3202a"))
    c.fill()
    c.rectangle(-330, -175, 600, 55)
    fill_stroke(c, WHITE, INK, 5)
    for i in range(14):
        SS.circle(c, -310 + i * 44, -148, 7, fill=rgb("#ffd27a"))
    for i, fx in enumerate((-230, -90, 50, 190)):
        c.move_to(fx - 30, -175)
        c.line_to(fx - 22, -320)
        c.line_to(fx + 30, -320)
        c.line_to(fx + 34, -175)
        c.close_path()
        fill_stroke(c, rgb("#e8b04a"), INK, 5)
        c.rectangle(fx - 22, -320, 52, 30)
        c.set_source_rgba(*INK)
        c.fill()
    SS.line(c, [(-380, -120), (-360, -380)], 6, INK)
    SS.line(c, [(380, -120), (360, -380)], 6, INK)
    for i in range(16):
        SS.circle(c, -370 + i * 50, -70, 6, fill=rgb("#ffd27a"))
    c.restore()


def dock(c):
    c.rectangle(-300, 1300, CX + 340, 110)
    fill_stroke(c, rgb("#7a5a3a"), INK, 8)
    for i in range(0, CX + 40, 90):
        SS.line(c, [(i, 1305), (i, 1405)], 5, INK)
    for px in (60, 320, CX):
        c.rectangle(px - 16, 1405, 32, 200)
        fill_stroke(c, rgb("#5c4029"), INK, 6)


def key(c, x, y, s=1.0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    c.scale(s, s)
    iron, dark = rgb("#c9cdd8"), rgb("#7f8696")
    c.arc(-170, 0, 85, 0, 2 * math.pi)
    c.arc_negative(-170, 0, 45, 2 * math.pi, 0)
    fill_stroke(c, iron, INK, 9)
    c.rectangle(-95, -22, 300, 44)
    fill_stroke(c, iron, INK, 9)
    c.move_to(150, 22)
    c.line_to(150, 105)
    c.line_to(185, 105)
    c.line_to(185, 75)
    c.line_to(205, 75)
    c.line_to(205, 22)
    c.close_path()
    fill_stroke(c, iron, INK, 9)
    SS.line(c, [(-100, -10), (190, -10)], 6, (1, 1, 1, 0.6))
    SS.circle(c, -170, -50, 10, fill=(1, 1, 1, 0.5))
    c.set_source_rgba(*dark[:3], 0.5)
    c.rectangle(-95, 8, 300, 10)
    c.fill()
    c.restore()


def binoculars(c, x, y, s=1.0, crossed=False):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sx in (-1, 1):
        rrect(c, sx * 70 - 50, -70, 100, 150, 30)
        fill_stroke(c, rgb("#2b2f3d"), INK, 8)
        SS.circle(c, sx * 70, 80, 48, fill=rgb("#3d4357"), stroke=INK, width=8)
        SS.circle(c, sx * 70, 80, 30, fill=CYAN, stroke=INK, width=5)
        SS.circle(c, sx * 70 - 10, 70, 9, fill=(1, 1, 1, 0.8))
    c.rectangle(-25, -30, 50, 40)
    fill_stroke(c, rgb("#2b2f3d"), INK, 7)
    c.restore()
    if crossed:
        for d in (-1, 1):
            SS.line(c, [(x - 140 * s, y - 120 * s * d), (x + 140 * s, y + 120 * s * d)], 30 * s, INK)
            SS.line(c, [(x - 140 * s, y - 120 * s * d), (x + 140 * s, y + 120 * s * d)], 18 * s, RED)


def iceberg(c, x, y, s=1.0):
    pts = [(-260, 0), (-200, -140), (-150, -120), (-90, -300), (-20, -250), (40, -420), (110, -260),
           (170, -300), (230, -120), (280, 0)]
    c.move_to(x + pts[0][0] * s, y + pts[0][1] * s)
    for p in pts[1:]:
        c.line_to(x + p[0] * s, y + p[1] * s)
    c.close_path()
    fill_stroke(c, ICE, INK, 8)
    c.move_to(x + 40 * s, y - 420 * s)
    c.line_to(x + 10 * s, y - 200 * s)
    c.line_to(x + 90 * s, y - 120 * s)
    c.line_to(x + 110 * s, y - 260 * s)
    c.close_path()
    c.set_source_rgba(*rgb("#8fd8f0"))
    c.fill()


def gavel(c, x, y, s=1.0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    c.scale(s, s)
    c.rectangle(-12, -10, 24, 200)
    fill_stroke(c, rgb("#8a5a35"), INK, 6)
    rrect(c, -90, -70, 180, 70, 18)
    fill_stroke(c, rgb("#a8693d"), INK, 7)
    c.restore()


def clipboard(c, x, y, s, lt):
    rrect(c, x - 170 * s, y - 220 * s, 340 * s, 440 * s, 20 * s)
    fill_stroke(c, rgb("#c8a06a"), INK, 8 * s)
    rrect(c, x - 145 * s, y - 180 * s, 290 * s, 380 * s, 10 * s)
    fill_stroke(c, WHITE, INK, 5 * s)
    rrect(c, x - 60 * s, y - 240 * s, 120 * s, 50 * s, 12 * s)
    fill_stroke(c, rgb("#9aa3b5"), INK, 6 * s)
    txt(c, "CREW", x, y - 135 * s, 46 * s, INK, None)
    for i in range(5):
        yy = y + (-70 + i * 58) * s
        SS.line(c, [(x - 115 * s, yy), (x + (115 - (i % 2) * 40) * s, yy)], 9 * s, rgb("#9aa3b5"))
    yy = y + (-70 + 2 * 58) * s
    p = eout((lt - 0.9) / 0.5)
    if p > 0:
        SS.line(c, [(x - 125 * s, yy), (x + (-125 + 250 * p) * s, yy)], 14 * s, RED)


def locker(c, x, y, s, lt):
    rrect(c, x - 200 * s, y - 230 * s, 400 * s, 460 * s, 18 * s)
    fill_stroke(c, rgb("#4a5068"), INK, 9 * s)
    rrect(c, x - 170 * s, y - 200 * s, 340 * s, 260 * s, 12 * s)
    fill_stroke(c, rgb("#0d1130"), INK, 6 * s)
    binoculars(c, x, y - 85 * s, 0.75 * s)
    for i in range(4):
        SS.line(c, [(x - 150 * s, y + (95 + i * 30) * s), (x + 150 * s, y + (95 + i * 30) * s)], 7 * s, rgb("#3a3f54"))
    # cadenas
    px, py = x + 150 * s, y - 20 * s
    c.set_line_width(14 * s)
    c.set_source_rgba(*INK)
    c.arc(px, py - 40 * s, 32 * s, math.pi, 2 * math.pi)
    c.stroke()
    c.set_line_width(7 * s)
    c.set_source_rgba(*rgb("#c9cdd8"))
    c.arc(px, py - 40 * s, 32 * s, math.pi, 2 * math.pi)
    c.stroke()
    rrect(c, px - 48 * s, py - 42 * s, 96 * s, 80 * s, 12 * s)
    fill_stroke(c, GOLD, INK, 7 * s)
    SS.circle(c, px, py - 8 * s, 10 * s, fill=INK)


def clock24(c, x, y, r, p):
    SS.circle(c, x, y, r, fill=rgb("#0d1130"), stroke=INK, width=14)
    c.set_line_width(22)
    c.set_source_rgba(*CYAN)
    c.arc(x, y, r - 26, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p)
    c.stroke()
    SS.circle(c, x, y, r, stroke=WHITE, width=6)
    for i in range(24):
        a = -math.pi / 2 + i * 2 * math.pi / 24
        r1 = r - 60 if i % 6 == 0 else r - 50
        SS.line(c, [(x + math.cos(a) * r1, y + math.sin(a) * r1), (x + math.cos(a) * (r - 40), y + math.sin(a) * (r - 40))],
                6 if i % 6 == 0 else 3, WHITE)
    a = -math.pi / 2 + 2 * math.pi * p
    SS.line(c, [(x, y), (x + math.cos(a) * (r - 80), y + math.sin(a) * (r - 80))], 12, PINK)
    SS.circle(c, x, y, 14, fill=PINK, stroke=INK, width=4)
    txt(c, "24H", x, y + r * 0.42, 70, WHITE, INK, 8)


def crowsnest(c, x, y, s, t, lt):
    SS.line(c, [(x, y + 120 * s), (x, H + 300)], 26 * s, INK)
    SS.line(c, [(x, y + 120 * s), (x, H + 300)], 14 * s, rgb("#8a6a4a"))
    # deux vigies
    perso(c, x - 75 * s, y + 140 * s, "think" if lt < 2 else "neutral", 0.72 * s, pose="neutral", t=t)
    perso(c, x + 75 * s, y + 140 * s, "neutral", 0.72 * s, pose="neutral", t=t + 1, flip=True)
    c.move_to(x - 190 * s, y - 20 * s)
    c.line_to(x + 190 * s, y - 20 * s)
    c.line_to(x + 160 * s, y + 130 * s)
    c.line_to(x - 160 * s, y + 130 * s)
    c.close_path()
    fill_stroke(c, rgb("#7a5a3a"), INK, 9 * s)
    for i in range(5):
        SS.line(c, [(x + (-150 + i * 75) * s, y - 15 * s), (x + (-130 + i * 65) * s, y + 125 * s)], 5 * s, INK)
    rrect(c, x - 200 * s, y - 40 * s, 400 * s, 34 * s, 10 * s)
    fill_stroke(c, rgb("#8f6c48"), INK, 8 * s)


# ---------------------------------------------------------------- scenes
def scene(c, sid, lt, t, mode):
    acc = PINK if mode == "psy" else GOLD
    if sid == "wallet":
        perso(c, CX - 150, FEET, "sad", 1.25, pose="hold", t=t)
        wallet(c, CX - 150 + 160 * 1.25, FEET - 265 * 1.25, 1.2)
        for i, (dx, dy, r) in enumerate(((120, -60, 30), (230, -140, 26), (330, -40, 34), (420, -190, 24), (300, -260, 22))):
            p = clamp((lt - 0.15 * i) / 1.2)
            if p <= 0:
                continue
            bx, by = CX + 90 + dx * p, FEET - 360 + dy * p - 160 * math.sin(p * math.pi) + 260 * p * p
            coin(c, bx, by, r)
        with Pop(c, CX + 220, FEET - 60, lt, 0.6) as ok:
            if ok:
                txt(c, "$0.00", CX + 220, FEET - 60, 120, acc, INK, 12)
    elif sid == "karma":
        t1 = (SEGT[1] - SEGT[0]) if len(SEGT) > 2 else 2.6
        t2 = (SEGT[2] - SEGT[0]) if len(SEGT) > 2 else 4.2
        late = lt > t2
        info = perso(c, CX - 250, FEET, "happy" if late else "neutral", 1.05, pose="hold", t=t)
        cash(c, info["rh"][0] + 30, info["rh"][1] - 10, 0.9, -8)
        info2 = perso(c, CX + 250, FEET, "sad" if late else "happy", 1.05,
                      pose="sad" if late else "point", t=t + 1, flip=True)
        if not late:
            for i in range(3):
                txt(c, "HA", CX + 330 + i * 40, 760 - i * 70 - 10 * math.sin(t * 8 + i), 56, GOLD, INK, 6)
        if lt > t1:
            with Pop(c, CX, 700, lt, t1):
                rrect(c, CX - 95, 600, 190, 200, 16)
                fill_stroke(c, WHITE, INK, 8)
                c.rectangle(CX - 95, 600, 190, 55)
                c.set_source_rgba(*RED)
                c.fill()
                rrect(c, CX - 95, 600, 190, 200, 16)
                c.set_line_width(8)
                c.set_source_rgba(*INK)
                c.stroke()
                txt(c, "30", CX, 735, 110, INK, None)
        if late:
            with Pop(c, CX + 250, 720, lt, t2):
                card(c, CX + 250, 720, 1.0, 8)
                SS.line(c, [(CX + 160, 640), (CX + 340, 800)], 22, INK)
                SS.line(c, [(CX + 160, 640), (CX + 340, 800)], 12, RED)
                SS.line(c, [(CX + 340, 640), (CX + 160, 800)], 22, INK)
                SS.line(c, [(CX + 340, 640), (CX + 160, 800)], 12, RED)
    elif sid == "brain":
        info = perso(c, CX, FEET + 30, "think", 1.1, pose="think", t=t)
        with Pop(c, CX + 40, 650, lt, 0.2) as ok:
            if ok:
                brain(c, CX + 40, 650, 1.2, 1 + 0.04 * math.sin(t * 6))
        for i in range(3):
            a = clamp((lt - 0.6 - i * 0.2) / 0.3)
            if a > 0:
                SS.circle(c, CX + 70 - i * 18, 790 + i * 30, 16 - i * 4, fill=WHITE, stroke=INK, width=4)
    elif sid == "cashpain":
        mood = "shock" if lt > 1.2 else "neutral"
        info = perso(c, CX - 120, FEET, mood, 1.3, pose="hold", t=t)
        hx, hy = info["rh"]
        slide = eout(lt / 0.7)
        cash(c, hx + 60 + 120 * slide, hy - 10, 1.2, -8)
        cash(c, hx + 80 + 150 * slide, hy - 40, 1.2, 6)
        if lt > 1.2:
            k = 1 + 0.08 * math.sin(t * 20)
            bolt(c, info["head"][0] - 170, info["head"][1] - 60, 1.4 * k)
            bolt(c, info["head"][0] + 170, info["head"][1] - 90, 1.2 * k, RED)
            bolt(c, info["head"][0] - 120, info["head"][1] - 190, 0.9 * k)
    elif sid == "tickets":
        with Pop(c, CX, 760, lt, 0.0):
            ticket(c, CX - 60, 740, 1.5, -10)
            ticket(c, CX + 60, 800, 1.5, 6, rgb("#ffd166"))
        with Pop(c, CX + 290, 640, lt, 0.4):
            ball(c, CX + 290, 640, 90, t * 2)
        for i, x in enumerate((CX - 330, CX - 110, CX + 110, CX + 330)):
            up = lt > 0.8 + i * 0.25
            perso(c, x, FEET + 40, "happy" if up else "neutral", 0.78, pose="point" if up else "neutral",
                  t=t + i, flip=i % 2 == 1)
    elif sid == "split":
        SS.line(c, [(CX, 560), (CX, 1330)], 8, CYAN)
        with Pop(c, 290, FEET, lt, 0.0):
            info = perso(c, 290, FEET, "neutral", 1.0, pose="hold", t=t)
            cash(c, info["rh"][0] + 40, info["rh"][1] - 20, 0.9, -8)
        with Pop(c, 790, FEET, lt, 0.9):
            info = perso(c, 790, FEET, "happy", 1.0, pose="hold", t=t + 1, flip=True)
            card(c, info["rh"][0] - 50, info["rh"][1] - 20, 0.85, 10)
        txt(c, "CASH", 290, 640, 90, GREEN, INK, 10)
        if lt > 0.9:
            txt(c, "CARD", 790, 640, 90, acc, INK, 10)
    elif sid == "bars":
        base_y, hmax = 1250, 470
        for i, (lab, val, col, x) in enumerate((("CASH", 29, GREEN, CX - 200), ("CARD", 61, acc, CX + 200))):
            p = eout((lt - 0.2 - i * 0.5) / 1.3)
            hh = hmax * val / 61 * p
            rrect(c, x - 110, base_y - hh, 220, max(hh, 1), 16)
            fill_stroke(c, col, INK, 9)
            txt(c, f"${int(round(val * p))}", x, base_y - hh - 70, 110, WHITE, INK, 12)
            txt(c, lab, x, base_y + 70, 80, col, INK, 9)
        txt(c, "AVERAGE BID", CX, 560, 58, WHITE, INK, 8)
        if lt > 2.2:
            with Pop(c, CX + 330, 820, lt, 2.2):
                SS.circle(c, CX + 330, 820, 95, fill=RED, stroke=INK, width=9)
                txt(c, "2X+", CX + 330, 815, 80, WHITE, INK, 6)
    elif sid == "painoff":
        info = perso(c, CX - 220, FEET, "happy", 1.15, pose="hold", t=t)
        card(c, info["rh"][0] + 40, info["rh"][1] - 20, 0.9, -12)
        mx, my = CX + 230, 900
        rrect(c, mx - 150, my - 300, 300, 600, 40)
        fill_stroke(c, rgb("#0d1130"), INK, 10)
        txt(c, "PAIN", mx, my - 240, 70, WHITE, INK, 8)
        p = 1 - eout((lt - 0.4) / 1.6)
        hh = 430 * p
        col = (RED[0] * p + GREEN[0] * (1 - p), RED[1] * p + GREEN[1] * (1 - p), RED[2] * p + GREEN[2] * (1 - p), 1)
        rrect(c, mx - 100, my + 250 - hh, 200, max(hh, 2), 20)
        fill_stroke(c, col, INK, 6)
        if lt > 2.0:
            txt(c, "OFF", mx, my + 160, 100, GREEN, INK, 10)
    elif sid == "robe":
        perso(c, CX, FEET, "happy", 1.35, pose="happy", t=t, robe=True)
        txt(c, "1769", CX + 300, 680, 120, acc, INK, 12)
        for i in range(6):
            a = t * 1.5 + i * 1.05
            sx, sy = CX + math.cos(a) * 330, 1000 + math.sin(a) * 260
            k = 0.6 + 0.4 * math.sin(t * 5 + i)
            SS.line(c, [(sx - 22 * k, sy), (sx + 22 * k, sy)], 7, GOLD)
            SS.line(c, [(sx, sy - 22 * k), (sx, sy + 22 * k)], 7, GOLD)
    elif sid == "upgrades":
        perso(c, CX, FEET, "think", 1.05, pose="think", t=t, robe=True)
        items = ((0.3, CX - 330, 1290, chair, "$$"), (1.9, CX + 300, 1290, desk, "$$$"), (3.5, CX + 280, 760, frame, "$$$"))
        for (d, x, y, fn, price) in items:
            with Pop(c, x, y - 100, lt, d) as ok:
                if ok:
                    if fn is chair:
                        chair(c, x, y, 1.15, fancy=True)
                    else:
                        fn(c, x, y if fn is desk else y, 1.15)
                    tag(c, x + 30, y - (300 if fn is chair else 190 if fn is desk else 110), 0.9, price)
    elif sid == "debt":
        perso(c, CX - 120, FEET, "sad", 1.25, pose="sad", t=t, robe=True)
        with Pop(c, CX + 240, 820, lt, 0.5, rot=-14) as ok:
            if ok:
                rrect(c, CX + 240 - 230, 820 - 85, 460, 170, 20)
                c.set_line_width(16)
                c.set_source_rgba(*RED)
                c.stroke()
                txt(c, "DEBT", CX + 240, 815, 140, RED, None)
    elif sid == "bags":
        perso(c, CX - 260, FEET, "shock", 1.05, pose="hold2", t=t)
        cols = (PINK, CYAN, GOLD, GREEN, rgb("#7b5cff"), RED)
        for i in range(6):
            x = CX + 10 + (i % 3) * 170
            y = FEET - (i // 3) * 210
            with Pop(c, x, y - 60, lt, 0.25 + i * 0.45) as ok:
                if ok:
                    bag(c, x, y, 1.1, cols[i])
    elif sid == "clock":
        p = clamp(lt / 6.0)
        clock24(c, CX + 140, 860, 290, p)
        perso(c, CX - 300, FEET + 20, "happy" if lt > 4 else "neutral", 0.95, pose="neutral", t=t)
    elif sid == "question":
        info = perso(c, CX, FEET, "think", 1.2, pose="think", t=t)
        if mode == "psy":
            with Pop(c, CX - 260, 720, lt, 0.2):
                card(c, CX - 260, 720, 1.2, -10)
            with Pop(c, CX + 300, 820, lt, 0.6):
                ship_free = None  # noqa: F841
                perso(c, CX + 300, 1000, "happy", 0.72, pose="happy", t=t, robe=True)
            txt(c, "OR", CX, 700, 90, WHITE, INK, 10)
        else:
            with Pop(c, CX + 220, 700, lt, 0.2):
                binoculars(c, CX + 220, 700, 1.0)
            with Pop(c, CX - 250, 640, lt, 0.5):
                txt(c, "?", CX - 250, 640, 260, acc, INK, 14)
    elif sid == "follow":
        perso(c, CX, FEET, "happy", 1.3, pose="wave", t=t)
        if mode == "psy":
            with Pop(c, CX + 300, 700, lt, 0.2):
                brain(c, CX + 300, 700, 0.8, 1 + 0.05 * math.sin(t * 6))
        else:
            with Pop(c, CX + 290, 760, lt, 0.2):
                key(c, CX + 290, 760, 0.6, -20 + 8 * math.sin(t * 2))
    # ---------------- histoire
    elif sid == "key":
        ship(c, CX, 1220, 0.85)
        sea(c, 1220, t)
        k = 0.65 + 0.35 * back(lt / 0.45)
        key(c, CX + 20, 660, 1.3 * k, -12 + 6 * math.sin(t * 1.6))
    elif sid == "officer":
        ship(c, CX + 260, 1180, 0.75)
        sea(c, 1180, t)
        dock(c)
        perso(c, CX - 260, 1300, "happy", 1.15, pose="point", t=t, cap=True)
    elif sid == "crewlist":
        perso(c, CX + 250, FEET + 40, "sad", 1.0, pose="sad", t=t, cap=True, flip=True)
        with Pop(c, CX - 160, 900, lt, 0.1):
            clipboard(c, CX - 160, 900, 1.1, lt)
    elif sid == "leave":
        ship(c, CX + 260, 1180, 0.75)
        sea(c, 1180, t)
        dock(c)
        x = CX - 170 - 55 * lt
        perso(c, x, 1300, "neutral", 1.05, pose="walk", t=t, cap=True, flip=True)
        glow_k = 0.5 + 0.5 * math.sin(t * 5)
        kx, ky = x + 120, 1300 - 210 * 1.05
        SS.circle(c, kx, ky, 62 + 10 * glow_k, fill=GOLD[:3] + (0.35,))
        key(c, kx, ky, 0.3, -20)
        SS.line(c, [(kx + 60, ky - 120), (kx + 20, ky - 70)], 9, GOLD)
        txt(c, "THE KEY", kx + 110, ky - 160, 64, GOLD, INK, 8)
    elif sid == "locker":
        with Pop(c, CX, 880, lt, 0.0):
            locker(c, CX, 880, 1.25, lt)
        with Pop(c, CX - 260, 1250, lt, 0.7):
            key(c, CX - 260, 1250, 0.45, -30)
    elif sid == "nest":
        stars(c, t)
        crowsnest(c, CX, 760, 1.25, t, lt)
        if lt > 2.5:
            with Pop(c, CX + 300, 1080, lt, 2.5):
                binoculars(c, CX + 300, 1080, 0.6, crossed=True)
    elif sid == "iceberg":
        stars(c, t, 25, seed=5, bottom=900)
        k = 0.55 + 0.5 * eout(lt / 2.5)
        iceberg(c, CX + 120, 1130, k)
        sea(c, 1130, t)
        ship(c, CX - 330, 1170, 0.55)
        with Pop(c, CX - 300, 850, lt, 0.8):
            txt(c, "!", CX - 300, 850, 200, RED, INK, 14)
    elif sid == "lost":
        stars(c, t, 30, seed=9, bottom=1000)
        c.save()
        c.rectangle(0, 0, W, 1120)
        c.clip()
        ship(c, CX, 1120 + 160 * eout(lt / 4), 0.85, tilt=-8 * eout(lt / 4))
        c.restore()
        sea(c, 1120, t)
    elif sid == "inquiry":
        info = perso(c, CX - 200, FEET, "neutral", 1.1, pose="point", t=t)
        rrect(c, CX - 420, FEET - 230, 440, 260, 14)
        fill_stroke(c, rgb("#6b3f2a"), INK, 9)
        txt(c, "1912", CX - 200, FEET - 110, 70, GOLD, INK, 8)
        with Pop(c, CX + 220, 760, lt, 0.4):
            bubble(c, CX + 220, 760, 460, 330)
            binoculars(c, CX + 220, 740, 0.7)
            txt(c, "YES", CX + 220, 870, 70, GREEN, INK, 6)
    elif sid == "auction":
        with Pop(c, CX - 120, 1120, lt, 0.0):
            rrect(c, CX - 320, 1080, 400, 120, 40)
            fill_stroke(c, rgb("#a3122e"), INK, 9)
            key(c, CX - 120, 1060, 0.55, -8)
        hit = lt > 0.9 and lt < 1.15
        with Pop(c, CX + 260, 1000, lt, 0.3):
            gavel(c, CX + 300, 900, 1.2, -35 if not hit else -5)
        p = eout((lt - 0.5) / 1.6)
        txt(c, f"£{int(90000 * p):,}", CX, 740, 150, GOLD, INK, 14)
    else:
        perso(c, CX, FEET, "neutral", 1.2, t=t)


# ---------------------------------------------------------------- textes (images PIL mises en cache)
_cache = {}


def _premul(im):
    a = np.asarray(im).astype(np.uint16)
    al = a[:, :, 3:4]
    bgr = (a[:, :, [2, 1, 0]] * al // 255).astype(np.uint8)
    return bgr, a[:, :, 3].astype(np.uint8)


GOLD_BGR = np.array([59, 190, 240], np.uint8)
EDGE_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
TRAIT_LUT = (np.clip(np.arange(256) / 255.0, 0, 1) ** 0.6 * 255).astype(np.uint8)


def trait(arr):
    """Style Trumind : les traits d'encre deviennent blancs sur fond noir, les jaunes et ors restent en couleur."""
    a = arr[:, :, 3]
    col = arr[:, :, :3]
    v = cv2.LUT(cv2.subtract(a, cv2.cvtColor(col, cv2.COLOR_BGR2GRAY)), TRAIT_LUT)
    un = cv2.divide(col, cv2.merge([a, a, a]), scale=255)
    # contours de toutes les formes (verre du bocal, objets pales) : le rendu « dessin au trait »
    ed = cv2.Canny(cv2.cvtColor(un, cv2.COLOR_BGR2GRAY), 40, 120) | cv2.Canny(a, 60, 160)
    ed = cv2.dilate(ed, EDGE_K)
    v = cv2.max(v, cv2.multiply(ed, 0.92))
    out = cv2.merge([v, v, v])
    hsv = cv2.cvtColor(un, cv2.COLOR_BGR2HSV)
    h, s_, vv = cv2.split(hsv)
    gold = (h >= 12) & (h <= 36) & (s_ > 90) & (vv > 120) & (a > 128)
    out[gold] = GOLD_BGR
    return out


_K3 = np.ones((3, 3), np.uint8)


def ligne(arr, base):
    """Style trait fin + rouge : formes -> creme + contour noir, rouge garde, noir garde."""
    a = arr[:, :, 3]
    col = arr[:, :, :3]
    a3 = cv2.merge([a, a, a])
    un = cv2.divide(col, cv2.max(a3, 1), scale=255)
    hsv = cv2.cvtColor(un, cv2.COLOR_BGR2HSV)
    h, s_, v = cv2.split(hsv)
    red = (((h <= 8) | (h >= 170)) & (s_ > 110) & (v > 80)).astype(np.uint8)
    blk = (v < 70).astype(np.uint8)
    cream = np.empty_like(un)
    cream[:] = (235, 244, 247)
    ink = np.empty_like(un)
    ink[:] = (23, 23, 23)
    colored = np.where(red[:, :, None] > 0, un, np.where(blk[:, :, None] > 0, ink, cream))
    af = a3.astype(np.float32) / 255.0
    out = base.astype(np.float32) * (1 - af) + colored.astype(np.float32) * af
    gray = cv2.cvtColor(un, cv2.COLOR_BGR2GRAY)
    gray[a < 120] = 0
    e = cv2.Canny(a, 60, 160) | cv2.Canny(gray, 6, 18)
    redz = cv2.dilate(red * 255, _K3, iterations=3)
    blkz = cv2.erode(blk * 255, _K3, iterations=1)
    e[(redz > 0) | (blkz > 0)] = 0
    e = cv2.dilate(e, _K3, iterations=1)
    ef = cv2.GaussianBlur(e, (3, 3), 0).astype(np.float32)[:, :, None] / 255.0
    out = out * (1 - ef) + np.float32(23) * ef
    return out.clip(0, 255).astype(np.uint8)


def headline(s, acc):
    key_ = ("h", s, acc)
    if key_ in _cache:
        return _cache[key_]
    l1, l2 = (s.split("|") + [""])[:2]
    if THEME == "trait":
        im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for txt_, y, size, col in ((l1, 95, 100, (245, 245, 245)), (l2, 222, 118, (240, 190, 59))):
            f = ImageFont.truetype(ANTON, size)
            while d.textlength(txt_, font=f) > 960:
                size -= 6
                f = ImageFont.truetype(ANTON, size)
            d.text((W // 2, y), txt_, font=f, fill=col + (255,), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
        _cache[key_] = _premul(im)
        return _cache[key_]
    im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fnt = LALEZAR if MODE == "ar" or AR else ANTON
    c1 = (17, 18, 28) if THEME in ("clair", "p3") else (255, 255, 255)
    c2 = (232, 51, 107) if THEME == "clair" else tuple(int(v * 255) for v in acc[:3])
    sf_ = (255, 255, 255, 255) if THEME in ("clair", "p3") else (10, 12, 30, 255)
    if THEME == "jour":
        c2, sf_ = (255, 201, 58), (17, 18, 28, 255)
    if THEME == "p4":
        c1, sf_ = (23, 23, 23), (247, 244, 235, 255)
    for txt_, y, size, col in ((l1, 95, 104, c1), (l2, 225, 124, c2)):
        f = ImageFont.truetype(fnt, size)
        while d.textlength(txt_, font=f) > 980:
            size -= 6
            f = ImageFont.truetype(fnt, size)
        d.text((W // 2, y), txt_, font=f, fill=col + (255,), anchor="mm", stroke_width=4 if THEME == "p4" else 9 if THEME in ("clair", "jour", "p3") else 7,
               stroke_fill=sf_)
    if THEME == "encre":
        im = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for txt_, y, size, col in ((l1, 95, 100, (17, 18, 28)), (l2, 222, 118, (17, 18, 28))):
            f = ImageFont.truetype(fnt, size)
            while d.textlength(txt_, font=f) > 940:
                size -= 6
                f = ImageFont.truetype(fnt, size)
            tw = d.textlength(txt_, font=f)
            d.rectangle((W / 2 - tw / 2 - 26, y - size * 0.52, W / 2 + tw / 2 + 26, y + size * 0.50),
                        fill=(255, 212, 59, 255))
            d.text((W // 2, y), txt_, font=f, fill=col + (255,), anchor="mm")
        _cache[key_] = _premul(im)
        return _cache[key_]
    if THEME in ("clair", "jour", "p3", "p4"):
        _cache[key_] = _premul(im)
        return _cache[key_]
    g = im.split()[3].filter(ImageFilter.GaussianBlur(14))
    glow = Image.new("RGBA", im.size, tuple(int(v * 255) for v in acc[:3]) + (0,))
    gk = 0.5 if THEME in ("p1", "p2") else 0.9
    glow.putalpha(g.point(lambda v: min(255, int(v * gk))))
    out = Image.alpha_composite(glow, im)
    _cache[key_] = _premul(out)
    return _cache[key_]


def ep_pill(n):
    """Pastille de série en haut de l'écran : « شفرة العقل · الحلقة n » (variable EPISODE)."""
    key_ = ("ep", n)
    if key_ in _cache:
        return _cache[key_]
    txt_ = f"حكايات شفرة العقل · الحلقة {n}"
    im = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(LALEZAR, 38)
    tw_ = d.textlength(txt_, font=f, direction="rtl")
    d.rounded_rectangle((W / 2 - tw_ / 2 - 30, 14, W / 2 + tw_ / 2 + 30, 76), radius=31, fill=(14, 22, 44, 215),
                        outline=(61, 139, 255, 255), width=3)
    d.text((W // 2, 46), txt_, font=f, fill=(234, 240, 255, 255), anchor="mm", direction="rtl")
    _cache[key_] = _premul(im)
    return _cache[key_]


def caption(s):
    key_ = ("c", s)
    if key_ in _cache:
        return _cache[key_]
    if "||" in s:  # sans voix : texte anglais en gros, francais en dessous
        en, fr_ = [x.strip() for x in s.split("||", 1)]
        if os.environ.get("FR") != "1":  # decision de Zak (17 dec.) : une seule langue, l'anglais
            fr_ = ""
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(TAJAWAL, 64) if AR else ImageFont.truetype(POP, 60)
        words, lines, cur = en.split(), [], ""
        for w_ in words:
            if d.textlength((cur + " " + w_).strip(), font=f) > 960:
                lines.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        lines.append(cur)
        lines = lines[:2]
        y0 = (70 if len(lines) == 2 else 100) + (0 if fr_ else 25)
        ink_ = THEME == "p4"
        for i, ln in enumerate(lines):
            d.text((W // 2, y0 + i * 74), ln, font=f, fill=(23, 23, 23, 255) if ink_ else (255, 255, 255, 255),
                   anchor="mm", stroke_width=4 if ink_ else 7,
                   stroke_fill=(247, 244, 235, 255) if ink_ else (8, 10, 24, 255))
        fs = 42
        ff = ImageFont.truetype(POP, fs)
        while fr_ and d.textlength(fr_, font=ff) > 1010 and fs > 28:
            fs -= 2
            ff = ImageFont.truetype(POP, fs)
        d.text((W // 2, y0 + len(lines) * 74 + 6), fr_, font=ff,
               fill=(120, 120, 120, 255) if ink_ else (255, 214, 90, 255), anchor="mm",
               stroke_width=4 if ink_ else 5, stroke_fill=(247, 244, 235, 255) if ink_ else (8, 10, 24, 255))
        _cache[key_] = _premul(im)
        return _cache[key_]
    f = ImageFont.truetype(TAJAWAL if MODE == "ar" else POP, 66 if MODE == "ar" else 62)
    im = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        if d.textlength((cur + " " + w_).strip(), font=f) > 900:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    lines = lines[:2]
    for i, ln in enumerate(lines):
        y = 115 + (i - (len(lines) - 1) / 2) * 80
        if THEME == "encre":
            d.text((W // 2, y), ln, font=f, fill=(17, 18, 28, 255), anchor="mm", stroke_width=6,
                   stroke_fill=(246, 241, 230, 255))
        else:
            d.text((W // 2, y), ln, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=7,
                   stroke_fill=(8, 10, 24, 255))
    _cache[key_] = _premul(im)
    return _cache[key_]


def chunks(text, n=6):
    if "||" in text:
        return [text]
    w = text.split()
    out, cur = [], []
    for x in w:
        cur.append(x)
        if len(cur) >= n or x[-1] in ".?!:," and len(cur) >= 3:
            out.append(" ".join(cur))
            cur = []
    if cur:
        if out and len(cur) <= 2:
            out[-1] += " " + " ".join(cur)
        else:
            out.append(" ".join(cur))
    return out


def over(base, layer, y, alpha=1.0, dy=0):
    bgr, a = layer
    h = bgr.shape[0]
    y0 = int(y + dy)
    if alpha < 1:
        bgr = (bgr.astype(np.float32) * alpha).astype(np.uint8)
        a = (a.astype(np.float32) * alpha).astype(np.uint8)
    roi = base[y0:y0 + h]
    inv = cv2.merge([255 - a] * 3)
    roi[:] = cv2.add(cv2.multiply(roi, inv, scale=1 / 255.0), bgr)


# ---------------------------------------------------------------- fond
def fond_clair():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb("#fdf6ea"))
    g.add_color_stop_rgba(1, *rgb("#f1dfc3"))
    c.set_source(g)
    c.paint()
    # carreaux de cuisine
    c.set_source_rgba(0.55, 0.42, 0.3, 0.10)
    for y in range(900, 1340, 60):
        c.rectangle(0, y, W, 3)
        off = 0 if (y // 60) % 2 == 0 else 60
        for x in range(off, W, 120):
            c.rectangle(x, y, 3, 60)
    c.fill()
    # fenetre
    rrect(c, 40, 560, 200, 300, 14)
    gs = cairo.LinearGradient(0, 560, 0, 860)
    gs.add_color_stop_rgba(0, *rgb("#8fd3ff"))
    gs.add_color_stop_rgba(1, *rgb("#d8f1ff"))
    c.set_source(gs)
    c.fill_preserve()
    c.set_line_width(12)
    c.set_source_rgba(*rgb("#ffffff"))
    c.stroke_preserve()
    c.set_line_width(4)
    c.set_source_rgba(*INK)
    c.stroke()
    for (a, b) in (((140, 560), (140, 860)), ((40, 710), (240, 710))):
        SS.line(c, [a, b], 10, WHITE)
    SS.circle(c, 95, 620, 22, fill=rgb("#fff3a8"))
    # plan de travail et armoires
    c.rectangle(0, 1340, W, 70)
    fill_stroke(c, rgb("#c8915c"), INK, 6)
    c.rectangle(0, 1410, W, H - 1410)
    c.set_source_rgba(*rgb("#9b6a45"))
    c.fill()
    for x in range(20, W, 270):
        rrect(c, x, 1440, 240, 440, 16)
        fill_stroke(c, rgb("#a8774f"), rgb("#6e4a30"), 6)
        SS.circle(c, x + 120, 1470, 10, fill=rgb("#e8c27a"), stroke=INK, width=3)
    # plante
    c.move_to(905, 1340)
    c.line_to(985, 1340)
    c.line_to(975, 1250)
    c.line_to(915, 1250)
    c.close_path()
    fill_stroke(c, rgb("#e07a4f"), INK, 6)
    for (dx, dy, rot) in ((-40, -60, -30), (0, -95, 0), (40, -60, 30), (-20, -40, -60), (25, -40, 60)):
        ellipse(c, 945 + dx, 1250 + dy, 22, 48, fill=rgb("#4caf50"), stroke=INK, width=5, rot=rot)
    s.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data()).copy()
    return arr[:, :, :3].copy()


def ellipse(c, x, y, rx, ry, fill=None, stroke=None, width=0, rot=0):
    SS.ellipse(c, x, y, rx, ry, fill=fill, stroke=stroke, width=width, rot=rot)


def fond_encre():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgba(*rgb("#f6f1e6"))
    c.paint()
    c.set_source_rgba(0, 0, 0, 0.035)
    for i in range(0, H, 46):
        c.rectangle(0, i, W, 2)
    c.fill()
    s.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data()).copy()
    return arr[:, :, :3].copy()


def fond():
    if THEME in ("clair", "jour"):
        return fond_clair()
    if THEME in ("encre", "trait"):
        return fond_encre()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.RadialGradient(W / 2, H * 0.42, 60, W / 2, H * 0.5, H * 0.75)
    g.add_color_stop_rgba(0, *rgb("#1c2a6b"))
    g.add_color_stop_rgba(1, *rgb("#060918"))
    c.set_source(g)
    c.paint()
    c.set_source_rgba(0.4, 0.6, 1, 0.07)
    for i in range(0, W, 54):
        c.rectangle(i, 0, 1.5, H)
    for i in range(0, H, 54):
        c.rectangle(0, i, W, 1.5)
    c.fill()
    s.flush()
    arr = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data()).copy()
    return arr[:, :, :3].copy()


def main():
    mode = sys.argv[1]
    global MODE, SEGT
    MODE = mode
    scene_fn = scene
    SR_ = None
    if mode not in ("ar", "rat", "plant", "salary", "psy", "hist"):
        import importlib
        SRC_LINES = getattr(importlib.import_module("scripts_" + mode), mode.upper())
        SR_ = importlib.import_module("scenes_" + mode)
        scene_fn = SR_.scene
        lines = [(" ".join(x.lstrip("@").lstrip("+-") for x in segs if x not in ("/", "//")), head, sid)
                 for segs, head, sid in SRC_LINES]
    elif mode in ("ar", "rat", "plant", "salary"):
        if mode == "ar":
            from scripts_ar import AR as SRC_LINES
        elif mode == "salary":
            from scripts_salary import SALARY as SRC_LINES
            import scenes_salary as SR_
            scene_fn = SR_.scene
        elif mode == "plant":
            from scripts_plant import PLANT as SRC_LINES
            import scenes_plant as SR_
            scene_fn = SR_.scene
        elif mode == "rat":
            from scripts_rat import RAT as SRC_LINES
            import scenes_rat as SR_
            scene_fn = SR_.scene
        lines = [(" ".join(x.lstrip("@").lstrip("+-") for x in segs if x not in ("/", "//")), head, sid)
                 for segs, head, sid in SRC_LINES]
    else:
        lines = PSY if mode == "psy" else HIST
    acc = GOLD if mode == "hist" or SR_ is not None and mode not in ("rat", "plant", "salary") else PINK
    PACC = {"p1": rgb("#3D8BFF"), "p2": rgb("#2FD4C8"), "p3": rgb("#2F6BFF"), "p4": rgb("#D43C35")}
    if THEME in PACC:
        acc = PACC[THEME]
    times = json.load(open(f"temps_{mode}.json"))
    total = times[-1][1] + 0.7
    starts = [0.0] + [tm[0] - 0.05 for tm in times[1:]]
    punches = json.load(open(f"punch_{mode}.json"))
    caps = []
    for (s0, s1, seg) in json.load(open(f"caps_{mode}.json")):
        ch = chunks(seg, 6)
        L = sum(len(x) for x in ch)
        tt = s0
        for x in ch:
            d = (s1 - s0) * len(x) / L
            caps.append((tt, tt + d + 0.05, x))
            tt += d
    caps[0] = (0.0, caps[0][1], caps[0][2])
    SEGT = [c[0] for c in json.load(open(f"caps_{mode}.json"))]
    segrel = [[c0 - starts[i] for (c0, _, _) in json.load(open(f"caps_{mode}.json")) if t0 - 0.01 <= c0 <= t1 + 0.01]
              for i, (t0, t1) in enumerate(times)]
    BG = fond()
    BGS = {}
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    arr = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    glow_col = (1.0, 0.88, 0.35) if mode == "psy" else (1.0, 0.85, 0.40)
    if THEME in ("p1", "p2"):
        glow_col = (0.20, 0.13, 0.05) if THEME == "p1" else (0.13, 0.14, 0.04)
    stills = os.environ.get("STILLS")
    if stills:
        frames = [int(float(x) * FPS) for x in stills.split(",")]
        out = None
    else:
        frames = range(int(total * FPS))
        out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                "-crf", "19", "-pix_fmt", "yuv420p",
                                f"{mode}_video.mp4" if THEME == "nuit" else f"{mode}_{THEME}_video.mp4"], stdin=subprocess.PIPE)
    for fi in frames:
        t = fi / FPS
        si = max(i for i, s0 in enumerate(starts) if s0 <= t)
        lt = t - starts[si]
        txt_, head, sid = lines[si]
        c.save()
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.paint()
        c.restore()
        c.save()
        k = 0.93 + 0.07 * eout(lt / 0.28) + 0.012 * lt
        for tp in punches:
            if 0 <= t - tp < 0.8:
                k *= 1 + 0.06 * math.exp(-(t - tp) * 6) * min(1, (t - tp) / 0.06)
        c.translate(CX, 950)
        c.scale(k, k)
        c.translate(-CX, -950)
        if SR_ is not None:
            SR_.SEG = segrel[si]
        scene_fn(c, sid, lt, t, "psy" if SR_ is not None or mode == "ar" else mode)
        c.restore()
        surf.flush()
        fs = getattr(SR_, "fond_scene", None)
        if fs is not None:
            if sid not in BGS:
                BGS[sid] = fs(sid)
            base = BGS[sid].copy()
        else:
            base = BG.copy()
        a = arr[:, :, 3]
        sm = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
        gl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
        if THEME in ("encre", "trait", "p4"):
            pass
        elif THEME in ("clair", "jour", "p3"):
            sh = np.zeros_like(gl)
            sh[18:, 12:] = gl[:-18, :-12]
            sh3 = cv2.merge([sh, sh, sh])
            k_ = (0.16, 0.17, 0.19, 0) if THEME == "p3" else (0.32, 0.36, 0.42, 0)
            base = cv2.subtract(base, cv2.multiply(sh3, k_, scale=1.0))
        else:
            gl3 = cv2.multiply(cv2.merge([gl, gl, gl]), glow_col, scale=1.1)
            base = cv2.add(base, gl3)
        if THEME == "p4":
            base = ligne(arr, base)
        else:
            inv = cv2.merge([255 - a] * 3)
            base = cv2.add(cv2.multiply(base, inv, scale=1 / 255.0), arr[:, :, :3])
        if THEME == "trait":
            base = trait(arr)
        ha = 1.0 if si == 0 else eout(lt / 0.25)
        over(base, headline(head, acc), 150, ha, dy=-30 * (1 - ha))
        if os.environ.get("EPISODE"):
            over(base, ep_pill(os.environ["EPISODE"]), 70)
        cur = [] if os.environ.get("NOCAP") else [x for x in caps if x[0] <= t < x[1]]
        if cur:
            ca = eout((t - cur[0][0]) / 0.12)
            over(base, caption(cur[0][2]), 1395, ca, dy=12 * (1 - ca))
        if out:
            out.stdin.write(base.tobytes())
        else:
            cv2.imwrite(f"still_{mode}{'' if THEME == 'nuit' else '_' + THEME}_{t:05.1f}.jpg", base,
                        [cv2.IMWRITE_JPEG_QUALITY, 88])
    if out:
        out.stdin.close()
        out.wait()


if __name__ == "__main__":
    main()

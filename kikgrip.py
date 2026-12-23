#!/usr/bin/env python3
"""
Kik vs Grip : moteur d'episodes 2D (Pillow + numpy + FFmpeg, 100 % gratuit).

Un episode = un fichier JSON (titre + liste de niveaux "pays + gag").
Le script dessine tout en code (personnages, decors, effets, texte),
genere les sons et la musique, puis sort un MP4 vertical 1080x1920 30 fps.

Usage :
  python3 kikgrip.py                         # episode par defaut -> kikgrip_episode.mp4
  python3 kikgrip.py episode.json -o out.mp4
  python3 kikgrip.py --preview 0:70,3:60     # images PNG de controle (niveau:image)

Dependances : Python 3.10+, Pillow, numpy, ffmpeg dans le PATH.
"""
import argparse
import json
import math
import os
import random
import shutil
import subprocess
import sys
import wave
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pays  # noqa: E402
import pays_drapeaux  # noqa: E402
import etats_usa  # noqa: E402,F401  (tournee des Etats americains)

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SR = 44100
HZ = 860                      # horizon
GOAL_LINE = 1078              # ligne de but (pieds de Grip)
KIK_Y, KIK_R0 = 1420, 110     # position de depart de Kik (centre) et rayon
KIK_GROUND = KIK_Y + KIK_R0
LANCZOS = Image.Resampling.LANCZOS
BICUBIC = Image.Resampling.BICUBIC
OUT = (22, 22, 22, 255)
WHITE = (255, 255, 255, 255)
YELLOW = (255, 210, 63, 255)
LIMEC = (150, 228, 40, 255)

FONT_FILE = os.path.join(HERE, "fonts", "LuckiestGuy-Regular.ttf")
FALLBACK_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


@lru_cache(maxsize=None)
def font(size):
    for path in (FONT_FILE, FALLBACK_FONT):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.9):
    t = clamp(t)
    c3 = s + 1
    return 1 + c3 * (t - 1) ** 3 + s * (t - 1) ** 2


# ---------------------------------------------------------------- dessin
class SD:
    """Dessin en coordonnees 1080x1920 sur une image k fois plus grande (anti-crenelage)."""

    def __init__(self, im, k):
        self.d = ImageDraw.Draw(im)
        self.k = k

    def _p(self, pts):
        return [(x * self.k, y * self.k) for (x, y) in pts]

    def _b(self, b):
        return [v * self.k for v in b]

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon(self._p(pts), fill=fill, outline=outline, width=int(width * self.k) if outline else 0)

    def ell(self, b, fill=None, outline=None, width=0):
        self.d.ellipse(self._b(b), fill=fill, outline=outline, width=int(width * self.k))

    def circ(self, c, r, fill=None, outline=None, width=0):
        self.ell((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill, outline, width)

    def rect(self, b, fill=None, outline=None, width=0):
        self.d.rectangle(self._b(b), fill=fill, outline=outline, width=int(width * self.k))

    def rrect(self, b, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle(self._b(b), radius=r * self.k, fill=fill, outline=outline,
                                 width=int(width * self.k))

    def line(self, pts, fill, width):
        self.d.line(self._p(pts), fill=fill, width=max(1, int(width * self.k)), joint="curve")

    def arc(self, b, a0, a1, fill, width):
        self.d.arc(self._b(b), a0, a1, fill=fill, width=int(width * self.k))

    def chord(self, b, a0, a1, fill):
        self.d.chord(self._b(b), a0, a1, fill=fill)


def capsule(d, p0, p1, w, fill):
    d.line([p0, p1], fill=fill, width=int(w))
    r = w / 2
    for (x, y) in (p0, p1):
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def star_pts(cx, cy, r, rot=0.0, inner=0.45):
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i + rot)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def place(base, spr, pivot, pos, sx=1.0, sy=None, angle=0.0, alpha=1.0):
    """Colle un sprite RGBA : pivot (coords du sprite) place en pos, avec echelle et rotation."""
    if sy is None:
        sy = sx
    w, h = spr.size
    nw, nh = max(1, int(w * sx)), max(1, int(h * sy))
    im = spr.resize((nw, nh), LANCZOS)
    dx, dy = pivot[0] * sx - nw / 2, pivot[1] * sy - nh / 2
    cx, cy = nw / 2, nh / 2
    if abs(angle) > 0.05:
        im = im.rotate(angle, resample=BICUBIC, expand=True)
        a = math.radians(angle)
        dx, dy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        cx, cy = im.size[0] / 2, im.size[1] / 2
    if alpha < 0.999:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    base.paste(im, (int(round(pos[0] - (cx + dx))), int(round(pos[1] - (cy + dy)))), im)


def text_sprite(text, size, fill, stroke=12, stroke_fill=OUT, shadow=True):
    f = font(size)
    bb = f.getbbox(text, stroke_width=stroke)
    pad = stroke + 16
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad + 12
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x, y = pad - bb[0], pad - bb[1]
    if shadow:
        d.text((x, y + 10), text, font=f, fill=(0, 0, 0, 120), stroke_width=stroke, stroke_fill=(0, 0, 0, 120))
    d.text((x, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


# ---------------------------------------------------------------- personnages
KIK_CANVAS, KIK_C, KIK_R = 780, (390, 410), 270
PENTS = [(0.0, 0.86, 0.30, 0), (-0.88, 0.32, 0.28, 10), (0.88, 0.32, 0.28, -10),
         (-0.64, -0.80, 0.26, 20), (0.64, -0.80, 0.26, -20)]
KIK_BROWS = {
    "happy": ((-0.50, -0.46), (-0.14, -0.52)),
    "determined": ((-0.50, -0.57), (-0.12, -0.41)),
    "shocked": ((-0.48, -0.64), (-0.14, -0.70)),
    "dizzy": ((-0.48, -0.44), (-0.14, -0.58)),
    "cheer": ((-0.50, -0.52), (-0.14, -0.60)),
}


# tuques de couleur : "tuque" (rouge, Canada), et deux equipes pour rejouer une seance de tirs au but
TUQUES = {"tuque": (205, 30, 40, 255), "tuque_red": (205, 30, 40, 255), "tuque_blue": (22, 70, 170, 255)}


@lru_cache(maxsize=64)
def kik_sprite(expr="determined", look=(0.0, -1.0), hat=None):
    S, (cx, cy), R = KIK_CANVAS, KIK_C, KIK_R
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - R - 13, cy - R - 13, cx + R + 13, cy + R + 13), fill=OUT)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(250, 250, 250, 255))
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(214, 220, 232, 255))
    ld.ellipse((cx - R - 55, cy - R - 60, cx + R - 55, cy + R - 60), fill=(0, 0, 0, 0))
    for (dx, dy, sz, rot) in PENTS:
        pts = [(cx + dx * R + sz * R * math.cos(math.radians(-90 + 72 * k + rot)),
                cy + dy * R + sz * R * math.sin(math.radians(-90 + 72 * k + rot))) for k in range(5)]
        ld.polygon(pts, fill=(32, 32, 36, 255))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), mask))
    im = Image.alpha_composite(im, lay)
    d = ImageDraw.Draw(im)

    ew, eh, ey = 0.21 * R, 0.27 * R, cy - 0.08 * R
    for side in (-1, 1):
        x = cx + side * 0.30 * R
        if expr == "cheer":
            d.arc((x - ew, ey - eh * 0.5, x + ew, ey + eh * 1.1), 200, 340, fill=OUT, width=int(0.08 * R))
            continue
        d.ellipse((x - ew - 9, ey - eh - 9, x + ew + 9, ey + eh + 9), fill=OUT)
        d.ellipse((x - ew, ey - eh, x + ew, ey + eh), fill=WHITE)
        if expr == "dizzy":
            w, a = int(0.055 * R), 0.6
            d.line((x - ew * a, ey - eh * a, x + ew * a, ey + eh * a), fill=OUT, width=w)
            d.line((x - ew * a, ey + eh * a, x + ew * a, ey - eh * a), fill=OUT, width=w)
            continue
        pr = 0.08 * R if expr == "shocked" else 0.12 * R
        px, py = x + look[0] * 0.08 * R, ey + look[1] * 0.12 * R
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=OUT)
        hr = 0.045 * R
        d.ellipse((px - 0.04 * R - hr, py - 0.05 * R - hr, px - 0.04 * R + hr, py - 0.05 * R + hr), fill=WHITE)

    (x1, y1), (x2, y2) = KIK_BROWS.get(expr, KIK_BROWS["happy"])
    for side in (-1, 1):
        m = 1 if side == -1 else -1
        capsule(d, (cx + m * x1 * R, cy + y1 * R), (cx + m * x2 * R, cy + y2 * R), 0.085 * R, OUT)

    mw = int(0.06 * R)
    if expr == "happy":
        d.arc((cx - 0.16 * R, cy + 0.14 * R, cx + 0.16 * R, cy + 0.40 * R), 20, 160, fill=OUT, width=mw)
    elif expr == "determined":
        d.arc((cx - 0.04 * R, cy + 0.16 * R, cx + 0.24 * R, cy + 0.38 * R), 15, 150, fill=OUT, width=mw)
    elif expr == "cheer":
        d.chord((cx - 0.21 * R, cy + 0.05 * R, cx + 0.21 * R, cy + 0.49 * R), 0, 180, fill=(110, 20, 30, 255),
                outline=OUT, width=int(0.035 * R))
        d.ellipse((cx - 0.09 * R, cy + 0.33 * R, cx + 0.09 * R, cy + 0.44 * R), fill=(240, 110, 125, 255))
    elif expr == "shocked":
        d.ellipse((cx - 0.075 * R, cy + 0.19 * R, cx + 0.075 * R, cy + 0.41 * R), fill=(110, 20, 30, 255),
                  outline=OUT, width=int(0.03 * R))
    elif expr == "dizzy":
        pts = [(cx - 0.16 * R + i * 0.064 * R, cy + 0.32 * R + (0.035 * R if i % 2 else -0.035 * R)) for i in range(6)]
        d.line(pts, fill=OUT, width=mw, joint="curve")

    if hat in TUQUES:
        top, ybase = cy - R - 95, cy - 0.70 * R
        hh = ybase - top
        for grow, col in ((12, OUT), (0, TUQUES[hat])):
            d.chord((cx - 0.72 * R - grow, top - grow, cx + 0.72 * R + grow, ybase + hh + grow), 180, 360, fill=col)
        d.rounded_rectangle((cx - 0.76 * R - 12, cy - 0.86 * R - 12, cx + 0.76 * R + 12, cy - 0.64 * R + 12),
                            radius=0.12 * R, fill=OUT)
        d.rounded_rectangle((cx - 0.76 * R, cy - 0.86 * R, cx + 0.76 * R, cy - 0.64 * R), radius=0.1 * R, fill=WHITE)
        d.ellipse((cx - 0.17 * R - 10, top - 0.17 * R - 10, cx + 0.17 * R + 10, top + 0.17 * R + 10), fill=OUT)
        d.ellipse((cx - 0.17 * R, top - 0.17 * R, cx + 0.17 * R, top + 0.17 * R), fill=WHITE)
    return im


GRIP_CANVAS, GRIP_C, GRIP_FEET = (700, 900), (350, 450), 872
LIME, LIME_D = (160, 226, 48, 255), (118, 184, 30, 255)
DARK = (26, 26, 26, 255)
FINGERS = [((250, 480), (226, 185), 76), ((322, 470), (316, 135), 82),
           ((392, 470), (402, 152), 80), ((456, 490), (484, 226), 70)]
THUMB = ((210, 620), (112, 480), 86)
PALM, PALM_R = (190, 395, 510, 725), 100
CUFF = (196, 690, 504, 792)
GEYES = [(285, 525), (415, 525)]
GRIP_BROWS = {
    "grumpy": ((232, 452), (322, 480)),
    "squint": ((232, 458), (322, 488)),
    "panicked": ((234, 462), (322, 438)),
    "dizzy": ((234, 456), (322, 452)),
}


def finger_x(fg, y):
    (x0, y0), (x1, y1), _ = fg
    t = (y0 - y) / (y0 - y1)
    return x0 + t * (x1 - x0)


@lru_cache(maxsize=64)
def grip_sprite(expr="grumpy", look=(0.0, 0.3), hat=None):
    im = Image.new("RGBA", GRIP_CANVAS, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    capsule(d, (292, 770), (286, 850), 32, DARK)
    capsule(d, (408, 770), (414, 850), 32, DARK)
    d.ellipse((236, 830, 306, 872), fill=DARK)
    d.ellipse((394, 830, 464, 872), fill=DARK)
    o = 13
    capsule(d, THUMB[0], THUMB[1], THUMB[2] + 2 * o, OUT)
    for p0, p1, w in FINGERS:
        capsule(d, p0, p1, w + 2 * o, OUT)
    d.rounded_rectangle((PALM[0] - o, PALM[1] - o, PALM[2] + o, PALM[3] + o), PALM_R + o, fill=OUT)
    d.rounded_rectangle((CUFF[0] - o, CUFF[1] - o, CUFF[2] + o, CUFF[3] + o), 40, fill=OUT)
    capsule(d, THUMB[0], THUMB[1], THUMB[2], LIME)
    for p0, p1, w in FINGERS:
        capsule(d, p0, p1, w, LIME)
    d.rounded_rectangle(PALM, PALM_R, fill=LIME)
    d.rounded_rectangle((470, 500, 505, 640), 17, fill=LIME_D)
    # separations entre les doigts
    for a, b in zip(FINGERS, FINGERS[1:]):
        ytop = max(a[1][1], b[1][1]) + 34
        pts = [((finger_x(a, y) + finger_x(b, y)) / 2, y) for y in (398, ytop)]
        d.line(pts, fill=OUT, width=8)
    for fg in FINGERS:
        x = finger_x(fg, 374)
        w = fg[2]
        d.arc((x - w * 0.28, 364, x + w * 0.28, 384), 200, 340, fill=LIME_D, width=5)
    d.rounded_rectangle(CUFF, 34, fill=DARK)
    d.rectangle((CUFF[0] + 8, 730, CUFF[2] - 8, 750), fill=(72, 72, 72, 255))

    gew, geh = 50, 56
    for i, (x, y) in enumerate(GEYES):
        inner = 1 if i == 0 else -1
        d.ellipse((x - gew - 10, y - geh - 10, x + gew + 10, y + geh + 10), fill=OUT)
        d.ellipse((x - gew, y - geh, x + gew, y + geh), fill=WHITE)
        if expr == "dizzy":
            a = 0.6
            d.line((x - gew * a, y - geh * a, x + gew * a, y + geh * a), fill=OUT, width=11)
            d.line((x - gew * a, y + geh * a, x + gew * a, y - geh * a), fill=OUT, width=11)
            continue
        pr = 13 if expr == "panicked" else 20
        drop = 20 if expr in ("grumpy", "smug", "squint") else 0
        px, py = x + look[0] * 16, y + drop + look[1] * 10
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=OUT)
        d.ellipse((px - 9, py - 11, px - 1, py - 3), fill=WHITE)
        lid = {"grumpy": (-0.05, 0.25), "smug": (-0.08, -0.08), "squint": (0.55, 0.62)}.get(expr)
        if lid:
            yo, yi = y + lid[0] * geh, y + lid[1] * geh
            xo, xi = x - inner * (gew + 12), x + inner * (gew + 12)
            d.polygon([(xo, y - geh - 16), (xi, y - geh - 16), (xi, yi), (xo, yo)], fill=LIME)
            d.line([(x - inner * gew, yo), (x + inner * gew, yi)], fill=OUT, width=11)

    if expr == "smug":
        brows = (((234, 462), (322, 466)), ((466, 438), (378, 454)))
    else:
        (a, b) = GRIP_BROWS.get(expr, GRIP_BROWS["grumpy"])
        brows = ((a, b), ((700 - a[0], a[1]), (700 - b[0], b[1])))
    for p0, p1 in brows:
        capsule(d, p0, p1, 24, OUT)

    if expr == "grumpy":
        d.arc((318, 622, 382, 662), 200, 340, fill=OUT, width=10)
    elif expr == "smug":
        d.arc((330, 596, 402, 634), 20, 160, fill=OUT, width=10)
    elif expr == "panicked":
        d.ellipse((333, 604, 367, 652), fill=(110, 20, 30, 255), outline=OUT, width=7)
    elif expr == "squint":
        d.line([(326, 632), (374, 628)], fill=OUT, width=10)
    elif expr == "dizzy":
        d.line([(318 + i * 13, 632 + (6 if i % 2 else -6)) for i in range(6)], fill=OUT, width=9, joint="curve")

    if hat == "beret":
        d.ellipse((226, 68, 470, 152), fill=OUT)
        d.ellipse((238, 80, 458, 140), fill=(30, 30, 44, 255))
        d.ellipse((334, 54, 362, 82), fill=OUT)
    elif hat == "headband":
        for grow, col in ((8, OUT), (0, WHITE)):
            d.polygon([(176 - grow, 318 - grow), (522 + grow, 296 - grow), (524 + grow, 340 + grow),
                       (178 - grow, 362 + grow)], fill=col)
            d.polygon([(512, 302 - grow), (612 + grow, 268 - grow), (602 + grow, 304 + grow), (516, 334 + grow)], fill=col)
            d.polygon([(512, 328 - grow), (604 + grow, 350 - grow), (588 + grow, 376 + grow), (516, 348 + grow)], fill=col)
        d.ellipse((333, 311, 367, 345), fill=(200, 20, 40, 255))
    elif hat in TUQUES:
        for grow, col in ((12, OUT), (0, TUQUES[hat])):
            d.chord((214 - grow, 22 - grow, 486 + grow, 262 + grow), 180, 360, fill=col)
        d.rounded_rectangle((200, 124, 500, 182), 24, fill=OUT)
        d.rounded_rectangle((210, 132, 490, 172), 18, fill=WHITE)
        d.ellipse((312, -6, 388, 64), fill=OUT)
        d.ellipse((322, 4, 378, 56), fill=WHITE)
    elif hat == "viking":
        for grow, col in ((12, OUT), (0, (150, 156, 170, 255))):
            d.chord((214 - grow, 40 - grow, 486 + grow, 300 + grow), 180, 360, fill=col)
        d.rounded_rectangle((200, 152, 500, 190), 16, fill=OUT)
        d.rounded_rectangle((210, 160, 490, 182), 10, fill=(196, 160, 80, 255))
        for sgn in (-1, 1):
            bx = 350 + sgn * 128
            pts = [(bx, 140), (bx + sgn * 60, 110), (bx + sgn * 92, 40), (bx + sgn * 70, 100), (bx + sgn * 10, 104)]
            d.polygon(pts, fill=OUT)
            pts2 = [(bx + sgn * 4, 130), (bx + sgn * 56, 104), (bx + sgn * 84, 52), (bx + sgn * 64, 96),
                    (bx + sgn * 12, 112)]
            d.polygon(pts2, fill=(250, 244, 226, 255))
    elif hat == "sombrero":
        d.ellipse((60, 120, 640, 200), fill=OUT)
        d.ellipse((72, 130, 628, 190), fill=(236, 196, 90, 255))
        d.chord((222, 10, 478, 300), 180, 360, fill=OUT)
        d.chord((234, 22, 466, 290), 180, 360, fill=(236, 196, 90, 255))
        d.rectangle((236, 118, 464, 136), fill=(206, 40, 50, 255))
        d.rectangle((236, 136, 464, 146), fill=(30, 140, 80, 255))
    elif hat == "conical":
        d.polygon([(90, 190), (350, 10), (610, 190)], fill=OUT)
        d.polygon([(112, 178), (350, 28), (588, 178)], fill=(236, 214, 150, 255))
        for t in (0.35, 0.6, 0.82):
            d.line([(350 - 238 * t, 28 + 150 * t), (350 + 238 * t, 28 + 150 * t)], fill=(200, 170, 100, 255), width=5)
    elif hat == "fez":
        d.polygon([(282, 156), (418, 156), (400, 50), (300, 50)], fill=OUT)
        d.polygon([(292, 148), (408, 148), (392, 58), (308, 58)], fill=(190, 25, 40, 255))
        d.line([(350, 58), (352, 42), (420, 96)], fill=OUT, width=7)
        d.ellipse((406, 88, 430, 124), fill=OUT)
    return im


# ---------------------------------------------------------------- accessoires
@lru_cache(maxsize=None)
def baguette_sprite():
    im = Image.new("RGBA", (560, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 36, 544, 124), 44, fill=(90, 55, 20, 255))
    d.rounded_rectangle((26, 46, 534, 114), 36, fill=(222, 168, 86, 255))
    for x in (130, 210, 290, 370, 450):
        d.line([(x - 18, 62), (x + 18, 98)], fill=(246, 214, 150, 255), width=12)
    return im


@lru_cache(maxsize=None)
def umbrella_sprite():
    im = Image.new("RGBA", (440, 440), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = 220, 190
    d.ellipse((c - r - 10, c - r - 10, c + r + 10, c + r + 10), fill=OUT)
    for i in range(8):
        col = (34, 46, 96, 255) if i % 2 == 0 else (238, 238, 244, 255)
        d.pieslice((c - r, c - r, c + r, c + r), i * 45 - 90, (i + 1) * 45 - 90, fill=col)
    for i in range(8):
        a = math.radians(i * 45 - 90)
        d.line([(c, c), (c + r * math.cos(a), c + r * math.sin(a))], fill=OUT, width=5)
    d.ellipse((c - 13, c - 13, c + 13, c + 13), fill=OUT)
    return im


@lru_cache(maxsize=None)
def puff_sprite():
    im = Image.new("RGBA", (300, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [(90, 135, 58), (150, 105, 74), (214, 135, 58), (150, 152, 62), (108, 92, 44), (196, 94, 44)]
    for (x, y, r) in blobs:
        d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=(185, 185, 198, 255))
    for (x, y, r) in blobs:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 252, 255))
    return im


@lru_cache(maxsize=None)
def shadow_sprite():
    im = Image.new("RGBA", (240, 90), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((20, 20, 220, 70), fill=(0, 0, 0, 90))
    return im.filter(ImageFilter.GaussianBlur(5))


@lru_cache(maxsize=None)
def helmet_sprite():
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 390, 390), fill=(190, 225, 255, 45), outline=(235, 245, 255, 230), width=10)
    d.arc((60, 50, 260, 250), 190, 260, fill=(255, 255, 255, 230), width=14)
    return im


@lru_cache(maxsize=None)
def tbc_sprite():
    im = Image.new("RGBA", (720, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(6, 75), (86, 6), (86, 32), (712, 32), (712, 118), (86, 118), (86, 144)]
    d.polygon(pts, fill=(224, 176, 64, 255), outline=OUT, width=7)
    f = font(58)
    t = "TO BE CONTINUED"
    bb = f.getbbox(t)
    d.text((400 - (bb[2] - bb[0]) / 2 - bb[0], 75 - (bb[3] - bb[1]) / 2 - bb[1]), t, font=f, fill=(70, 40, 16, 255))
    return im


# ---------------------------------------------------------------- drapeaux
MAPLE = [(0, -1), (.15, -.65), (.35, -.75), (.3, -.35), (.62, -.55), (.55, -.35), (.85, -.38), (.7, -.12), (.78, 0),
         (.35, .18), (.4, .32), (.05, .28), (.05, .62), (-.05, .62), (-.05, .28), (-.4, .32), (-.35, .18), (-.78, 0),
         (-.7, -.12), (-.85, -.38), (-.55, -.35), (-.62, -.55), (-.3, -.35), (-.35, -.75), (-.15, -.65)]


@lru_cache(maxsize=None)
def flag_img(theme, w=96, h=64):
    k = 4
    W2, H2 = w * k, h * k
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def hb(cols):
        for i, c in enumerate(cols):
            d.rectangle((0, i * H2 / len(cols), W2, (i + 1) * H2 / len(cols)), fill=c)

    def vb(cols):
        for i, c in enumerate(cols):
            d.rectangle((i * W2 / len(cols), 0, (i + 1) * W2 / len(cols), H2), fill=c)

    if theme == "brazil":
        d.rectangle((0, 0, W2, H2), fill=(0, 156, 59))
        d.polygon([(W2 * .08, H2 / 2), (W2 / 2, H2 * .1), (W2 * .92, H2 / 2), (W2 / 2, H2 * .9)], fill=(255, 223, 0))
        r = H2 * .24
        d.ellipse((W2 / 2 - r, H2 / 2 - r, W2 / 2 + r, H2 / 2 + r), fill=(0, 39, 118))
    elif theme == "france":
        vb([(0, 85, 164), (255, 255, 255), (239, 65, 53)])
    elif theme == "egypt":
        hb([(206, 17, 38), (255, 255, 255), (20, 20, 20)])
        d.rectangle((W2 * .45, H2 * .38, W2 * .55, H2 * .62), fill=(192, 160, 98))
    elif theme == "japan":
        d.rectangle((0, 0, W2, H2), fill=(255, 255, 255))
        r = H2 * .3
        d.ellipse((W2 / 2 - r, H2 / 2 - r, W2 / 2 + r, H2 / 2 + r), fill=(188, 0, 45))
    elif theme == "canada":
        vb([(216, 6, 33), (255, 255, 255), (255, 255, 255), (216, 6, 33)])
        s = H2 * .36
        d.polygon([(W2 / 2 + x * s, H2 / 2 + y * s) for (x, y) in MAPLE], fill=(216, 6, 33))
    elif theme == "england":
        d.rectangle((0, 0, W2, H2), fill=(255, 255, 255))
        t = H2 * .1
        d.rectangle((W2 / 2 - t, 0, W2 / 2 + t, H2), fill=(206, 17, 38))
        d.rectangle((0, H2 / 2 - t, W2, H2 / 2 + t), fill=(206, 17, 38))
    elif theme == "morocco":
        d.rectangle((0, 0, W2, H2), fill=(193, 39, 45))
        pts = star_pts(W2 / 2, H2 / 2 + H2 * .02, H2 * .32, inner=0.38)
        outer = pts[0::2]
        order = [outer[i % 5] for i in (0, 2, 4, 1, 3, 0)]
        d.line(order, fill=(0, 98, 51), width=int(H2 * .06), joint="curve")
    elif theme == "moon":
        d.rectangle((0, 0, W2, H2), fill=(20, 24, 54))
        r = H2 * .32
        d.ellipse((W2 / 2 - r, H2 / 2 - r, W2 / 2 + r, H2 / 2 + r), fill=(205, 205, 212))
        for (x, y, cr) in ((-.1, -.08, .07), (.09, .08, .05), (-.02, .14, .035)):
            d.ellipse((W2 / 2 + x * W2 - cr * W2, H2 / 2 + y * H2 - cr * W2, W2 / 2 + x * W2 + cr * W2,
                       H2 / 2 + y * H2 + cr * W2), fill=(160, 160, 170))
    elif not pays_drapeaux.draw(theme, d, W2, H2):
        d.rectangle((0, 0, W2, H2), fill=(200, 200, 200))
    m = Image.new("L", (W2, H2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, W2 - 1, H2 - 1), radius=10 * k, fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, W2 - 1, H2 - 1), radius=10 * k, outline=OUT, width=3 * k)
    return im.resize((w, h), LANCZOS)


# ---------------------------------------------------------------- decors
def cloud(sd, x, y, s, col):
    for (dx, dy, r) in ((-60, 10, 42), (-15, -18, 55), (40, 0, 46), (75, 18, 32)):
        sd.circ((x + dx * s, y + dy * s), r * s, fill=col)
    sd.rrect((x - 100 * s, y + 5 * s, x + 105 * s, y + 50 * s), 22 * s, fill=col)


def palm(sd, x, base, h, lean, trunk=(120, 80, 45), leaf=(40, 140, 60), leaf2=(30, 112, 50)):
    pts = [(x + lean * h * (i / 8) ** 2, base - h * i / 8) for i in range(9)]
    sd.line(pts, fill=trunk, width=20)
    tx, ty = pts[-1]
    for j, a in enumerate((-170, -138, -105, -72, -40, -8)):
        ar = math.radians(a)
        L = 120
        dx, dy = math.cos(ar), math.sin(ar)
        px, py = -dy, dx
        tip = (tx + dx * L, ty + dy * L + 55)
        mid = (tx + dx * L * 0.55, ty + dy * L * 0.55)
        sd.poly([(tx, ty), (mid[0] + px * 24, mid[1] + py * 24), tip, (mid[0] - px * 8, mid[1] - py * 8)],
                fill=leaf if j % 2 else leaf2)
    sd.circ((tx, ty), 12, fill=(100, 70, 40))


def pine(sd, x, base, h, col):
    sd.rect((x - 6, base - h * 0.18, x + 6, base), fill=(80, 55, 40))
    for i, (wf, y0, y1) in enumerate(((0.55, 0.15, 0.55), (0.44, 0.4, 0.8), (0.32, 0.65, 1.0))):
        sd.poly([(x - h * wf / 2, base - h * y0), (x + h * wf / 2, base - h * y0), (x, base - h * y1)], fill=col)


def pyramid(sd, cx, base, hw, h, lit, shade):
    sd.poly([(cx - hw, base), (cx, base - h), (cx + hw * 0.22, base)], fill=lit)
    sd.poly([(cx, base - h), (cx + hw * 0.22, base), (cx + hw, base)], fill=shade)
    for i in range(1, 5):
        y = base - h * i / 5
        f = 1 - i / 5
        sd.line([(cx - hw * f, y), (cx + hw * 0.22 * f, y)], fill=(250, 210, 140), width=2)


def lm_brazil(sd, rng):
    sd.circ((140, 545), 55, fill=(255, 226, 80))
    cloud(sd, 300, 560, 0.9, (255, 255, 255))
    cloud(sd, 900, 500, 0.75, (255, 255, 255))
    sd.poly([(600, 800), (660, 640), (720, 560), (790, 530), (850, 545), (900, 600), (960, 700), (1030, 800)],
            fill=(72, 124, 92))
    sd.poly([(790, 530), (850, 545), (900, 600), (960, 700), (1030, 800), (880, 800)], fill=(56, 102, 76))
    sd.poly([(470, 800), (515, 725), (568, 692), (622, 702), (664, 760), (694, 800)], fill=(86, 140, 104))
    sd.rect((0, 790, W, HZ + 4), fill=(30, 150, 205))
    for _ in range(14):
        x, y = rng.uniform(0, W), rng.uniform(800, 852)
        sd.line([(x, y), (x + rng.uniform(25, 50), y)], fill=(170, 225, 248), width=4)
    palm(sd, 80, HZ + 4, 310, 0.25)
    palm(sd, 1010, HZ + 4, 260, -0.22)


def lm_france(sd, rng):
    cloud(sd, 250, 540, 0.85, (255, 236, 236))
    cloud(sd, 620, 600, 0.6, (255, 236, 236))
    x = -10
    while x < 650:
        w = rng.randint(75, 120)
        h = rng.randint(70, 150)
        sd.rect((x, HZ - h, x + w, HZ + 4), fill=(112, 122, 172))
        sd.poly([(x - 4, HZ - h), (x + w + 4, HZ - h), (x + w - 12, HZ - h - 30), (x + 12, HZ - h - 30)],
                fill=(78, 88, 128))
        for wy in range(int(HZ - h + 18), HZ - 20, 34):
            for wx in range(x + 14, x + w - 14, 28):
                sd.rect((wx, wy, wx + 12, wy + 18), fill=(255, 230, 170))
        x += w + 4
    cx, base, top, col = 830, HZ + 4, 470, (45, 55, 95)
    L = [(cx - 4, top), (cx - 10, top + 40), (cx - 22, top + 130), (cx - 42, top + 230), (cx - 72, top + 300),
         (cx - 125, base)]
    R = [(2 * cx - x, y) for (x, y) in reversed(L)]
    sd.poly(L + R, fill=col)
    sd.chord((cx - 78, base - 75, cx + 78, base + 75), 180, 360, fill=(255, 214, 196))
    sd.rect((cx - 56, top + 222, cx + 56, top + 238), fill=col)
    sd.rect((cx - 34, top + 128, cx + 34, top + 140), fill=col)
    sd.line([(cx, top - 26), (cx, top)], fill=col, width=5)


def lm_egypt(sd, rng):
    sd.circ((250, 610), 125, fill=(255, 214, 140))
    sd.circ((250, 610), 95, fill=(255, 244, 196))
    sd.ell((-220, 790, 620, 990), fill=(238, 198, 128))
    sd.ell((380, 805, 1320, 1010), fill=(232, 190, 118))
    pyramid(sd, 230, HZ + 4, 165, 225, (236, 188, 108), (204, 148, 78))
    pyramid(sd, 720, HZ + 4, 215, 305, (238, 190, 110), (202, 146, 76))
    pyramid(sd, 965, HZ + 4, 140, 190, (236, 188, 108), (204, 148, 78))


def lm_japan(sd, rng):
    sd.circ((185, 590), 72, fill=(226, 60, 76))
    sd.ell((-150, 780, 520, 940), fill=(130, 176, 116))
    sd.poly([(380, HZ + 4), (640, 600), (700, 560), (760, 560), (820, 600), (1080, HZ + 4)], fill=(96, 112, 176))
    sd.poly([(730, 560), (760, 560), (820, 600), (1080, HZ + 4), (800, HZ + 4)], fill=(80, 96, 156))
    sd.poly([(640, 600), (700, 560), (760, 560), (820, 600), (792, 632), (760, 612), (730, 642), (700, 614),
             (668, 640)], fill=(250, 250, 255))
    for (x, s) in ((95, 1.0), (300, 0.8), (980, 0.9)):
        sd.poly([(x - 10 * s, HZ + 4), (x + 10 * s, HZ + 4), (x + 6 * s, HZ - 120 * s), (x - 6 * s, HZ - 120 * s)],
                fill=(110, 70, 62))
        for (dx, dy, r) in ((-60, -150, 55), (0, -185, 62), (60, -150, 55), (-30, -120, 45), (35, -118, 45)):
            sd.circ((x + dx * s, HZ + dy * s), r * s, fill=(255, 176, 204) if dx % 2 == 0 else (248, 150, 186))


def lm_canada(sd, rng):
    for (x0, x1, ax, ay) in ((-80, 520, 220, 590), (420, 1160, 800, 545)):
        sd.poly([(x0, HZ + 4), (ax, ay), (x1, HZ + 4)], fill=(122, 142, 178))
        sd.poly([(ax, ay), (x1, HZ + 4), (ax + (x1 - ax) * 0.35, HZ + 4)], fill=(104, 124, 160))
        sd.poly([(ax, ay), (ax + (x1 - ax) * 0.22, ay + 70), (ax + 25, ay + 55), (ax - 15, ay + 78),
                 (ax - (ax - x0) * 0.22, ay + 70)], fill=(248, 252, 255))
    sd.ell((-60, 832, 1140, 896), fill=(240, 248, 255))
    x = -20
    while x < 1100:
        pine(sd, x + rng.uniform(-10, 10), HZ + 2, rng.uniform(110, 190), (34, 96, 70))
        x += rng.uniform(55, 85)


def lm_england(sd, rng):
    for (x, y, s) in ((180, 520, 1.1), (520, 500, 1.3), (900, 540, 1.0), (700, 600, 0.8)):
        cloud(sd, x, y, s, (168, 176, 190))
    sd.rect((300, 760, W + 10, HZ + 4), fill=(96, 96, 112))
    for x in range(310, W, 58):
        sd.poly([(x, 760), (x + 11, 730), (x + 22, 760)], fill=(96, 96, 112))
        sd.rect((x + 6, 780, x + 16, 840), fill=(70, 70, 84))
    sd.rect((130, 600, 250, HZ + 4), fill=(82, 82, 96))
    sd.rect((118, 558, 262, 652), fill=(92, 92, 106))
    sd.poly([(118, 558), (262, 558), (190, 470)], fill=(72, 72, 86))
    sd.circ((190, 605), 40, fill=(236, 226, 190), outline=(60, 60, 70), width=5)
    sd.line([(190, 605), (190, 578)], fill=(40, 40, 50), width=5)
    sd.line([(190, 605), (210, 612)], fill=(40, 40, 50), width=5)
    sd.rrect((955, 735, 1015, HZ + 4), 10, fill=(200, 30, 36), outline=(60, 10, 14), width=4)
    sd.rect((967, 762, 1003, 806), fill=(255, 230, 190))


def lm_morocco(sd, rng):
    sd.circ((250, 790), 120, fill=(255, 205, 120))
    sd.rect((560, 690, W + 10, HZ + 4), fill=(196, 110, 72))
    for x in range(560, W, 40):
        sd.rect((x, 666, x + 22, 692), fill=(196, 110, 72))
    sd.rect((560, 712, W + 10, 724), fill=(40, 120, 96))
    sd.circ((800, 768), 74, fill=(232, 168, 116))
    sd.rect((726, 768, 874, HZ + 4), fill=(232, 168, 116))
    sd.circ((800, 768), 57, fill=(96, 46, 30))
    sd.rect((743, 768, 857, HZ + 4), fill=(96, 46, 30))
    sd.ell((-320, 770, 720, 1010), fill=(228, 152, 86))
    sd.ell((280, 815, 1400, 1050), fill=(238, 166, 96))
    palm(sd, 470, HZ + 4, 270, 0.2, trunk=(92, 60, 40), leaf=(56, 112, 58), leaf2=(44, 92, 48))
    palm(sd, 60, HZ + 4, 230, 0.3, trunk=(92, 60, 40), leaf=(56, 112, 58), leaf2=(44, 92, 48))


def lm_moon(sd, rng, img=None, k=2):
    for _ in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, HZ - 20)
        r = rng.choice((1.2, 1.6, 2.2, 3.0))
        sd.circ((x, y), r, fill=(255, 255, 255))
    for _ in range(6):
        x, y = rng.uniform(40, W - 40), rng.uniform(480, 800)
        sd.poly(star_pts(x, y, 11, inner=0.25), fill=(255, 255, 230))
    sd.circ((230, 610), 104, fill=(40, 62, 130))
    if img is not None:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = SD(lay, k)
        ld.circ((230, 610), 86, fill=(46, 112, 222))
        for (x, y, rx, ry) in ((190, 575, 40, 28), (262, 640, 34, 40), (205, 655, 22, 16), (282, 568, 18, 14)):
            ld.ell((x - rx, y - ry, x + rx, y + ry), fill=(70, 172, 96))
        ld.arc((150, 560, 300, 640), 200, 330, fill=(255, 255, 255), width=8)
        m = Image.new("L", img.size, 0)
        SD(m, k).circ((230, 610), 86, fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m))
        img.alpha_composite(lay)
    sd.poly([(-10, HZ + 4), (-10, 830), (160, 812), (330, 828), (520, 806), (700, 826), (880, 808), (1090, 826),
             (1090, HZ + 4)], fill=(112, 112, 124))


THEMES = {
    "brazil": dict(name="BRAZIL", sky=((70, 175, 255), (195, 236, 255)), pitch=((92, 182, 72), (80, 166, 62)),
                   lines=(245, 250, 245), lm=lm_brazil, weather=None,
                   confetti=[(0, 156, 59), (255, 223, 0), (0, 39, 118), (255, 255, 255)]),
    "france": dict(name="FRANCE", sky=((120, 170, 255), (255, 214, 196)), pitch=((90, 178, 72), (78, 162, 62)),
                   lines=(245, 250, 245), lm=lm_france, weather=None, hat_grip="beret",
                   confetti=[(0, 85, 164), (255, 255, 255), (239, 65, 53)]),
    "egypt": dict(name="EGYPT", sky=((255, 170, 70), (255, 232, 164)), pitch=((228, 194, 124), (216, 180, 108)),
                  lines=(255, 252, 240), lm=lm_egypt, weather="sand",
                  confetti=[(206, 17, 38), (255, 255, 255), (20, 20, 20), (192, 160, 98)]),
    "japan": dict(name="JAPAN", sky=((255, 188, 206), (255, 238, 242)), pitch=((92, 180, 76), (80, 164, 66)),
                  lines=(245, 250, 245), lm=lm_japan, weather="petals", hat_grip="headband",
                  confetti=[(188, 0, 45), (255, 255, 255), (255, 175, 200)]),
    "canada": dict(name="CANADA", sky=((140, 200, 255), (226, 245, 255)), pitch=((216, 239, 251), (200, 228, 246)),
                   lines=(84, 146, 214), lm=lm_canada, weather="snow", hat_grip="tuque", hat_kik="tuque",
                   confetti=[(216, 6, 33), (255, 255, 255)]),
    "england": dict(name="ENGLAND", sky=((128, 138, 154), (198, 206, 216)), pitch=((72, 154, 74), (62, 140, 64)),
                    lines=(236, 242, 236), lm=lm_england, weather="rain",
                    confetti=[(206, 17, 38), (255, 255, 255), (1, 33, 105)]),
    "morocco": dict(name="MOROCCO", sky=((255, 138, 92), (255, 216, 142)), pitch=((96, 172, 74), (84, 158, 64)),
                    lines=(245, 250, 245), lm=lm_morocco, weather=None, hat_grip="fez",
                    confetti=[(193, 39, 45), (0, 98, 51), (255, 255, 255)]),
    "moon": dict(name="THE MOON", sky=((6, 8, 24), (28, 32, 66)), pitch=((150, 150, 158), (138, 138, 147)),
                 lines=(208, 208, 216), lm=lm_moon, weather=None, helmet=True, crowd=False,
                 confetti=[(255, 255, 255), (160, 226, 48)]),
}

pays.register(THEMES, globals())


@lru_cache(maxsize=None)
def build_bg(theme_key):
    th = THEMES[theme_key]
    k = 2
    img = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 255))
    t = np.linspace(0, 1, HZ * k)[:, None, None]
    c0, c1 = np.array(th["sky"][0], float), np.array(th["sky"][1], float)
    sky = (c0 * (1 - t) + c1 * t).astype(np.uint8)
    img.paste(Image.fromarray(np.ascontiguousarray(np.broadcast_to(sky, (HZ * k, W * k, 3)))).convert("RGBA"), (0, 0))
    sd = SD(img, k)
    rng = random.Random(theme_key)
    # pelouse en bandes avec perspective
    N = 10
    for i in range(N):
        y0 = HZ + (H - HZ) * (i / N) ** 1.7
        y1 = HZ + (H - HZ) * ((i + 1) / N) ** 1.7
        sd.rect((0, y0, W, y1 + 1), fill=th["pitch"][i % 2])
    if theme_key == "moon":
        th["lm"](sd, rng, img, k)
        for _ in range(9):
            x, y = rng.uniform(0, W), rng.uniform(900, 1700)
            if abs(x - 540) < 230 and y > 1250:
                continue
            rx = rng.uniform(30, 85) * (0.5 + (y - HZ) / (H - HZ))
            sd.ell((x - rx, y - rx * 0.32, x + rx, y + rx * 0.32), fill=(124, 124, 134))
            sd.arc((x - rx, y - rx * 0.32, x + rx, y + rx * 0.32), 0, 180, fill=(176, 176, 186), width=4)
    elif th.get("proc"):
        th["lm"](sd, rng, img, k)
    else:
        th["lm"](sd, rng)
    lc = th["lines"]
    sd.line([(-10, GOAL_LINE), (W + 10, GOAL_LINE)], fill=lc, width=8)
    sd.poly([(170, GOAL_LINE), (910, GOAL_LINE), (982, 1184), (98, 1184)], fill=None, outline=lc, width=8)
    sd.line([(-10, 1332), (W + 10, 1332)], fill=lc, width=9)
    sd.arc((330, 1272, 750, 1420), 20, 160, fill=lc, width=9)
    # ombres des poteaux et filet
    for x in (209, 871):
        sd.ell((x - 34, GOAL_LINE - 8, x + 34, GOAL_LINE + 10), fill=(0, 0, 0, 0) if False else None)
    net = Image.new("RGBA", img.size, (0, 0, 0, 0))
    nd = SD(net, k)
    nd.rect((222, 792, 858, GOAL_LINE), fill=(255, 255, 255, 46))
    for x in range(222, 860, 30):
        nd.line([(x, 792), (x, GOAL_LINE)], fill=(255, 255, 255, 120), width=3)
    for y in range(792, GOAL_LINE, 30):
        nd.line([(222, y), (858, y)], fill=(255, 255, 255, 120), width=3)
    img.alpha_composite(net)
    return img.resize((W, H), LANCZOS).convert("RGB")


@lru_cache(maxsize=None)
def goal_frame():
    k = 2
    im = Image.new("RGBA", (720 * k, 340 * k), (0, 0, 0, 0))
    sd = SD(im, k)
    ox, oy = 180, 760          # origine de ce calque dans l'image
    def r(b):
        return (b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy)
    for b in ((196, 766, 884, 792), (196, 766, 222, 1084), (858, 766, 884, 1084)):
        sd.rect(r((b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4)), fill=(40, 40, 44, 255))
    for b in ((196, 766, 884, 792), (196, 766, 222, 1084), (858, 766, 884, 1084)):
        sd.rect(r(b), fill=(250, 250, 250, 255))
    sd.rect(r((196, 784, 884, 792)), fill=(214, 218, 226, 255))
    return im.resize((720, 340), LANCZOS), (ox, oy)


# ---------------------------------------------------------------- HUD
@lru_cache(maxsize=None)
def title_sprite(l1, l2):
    s1 = text_sprite(l1, 76, WHITE, stroke=10)
    s2 = text_sprite(l2, 88, YELLOW, stroke=11)
    sc = min(1.0, 1000 / max(s1.width, s2.width))
    s1 = s1.resize((int(s1.width * sc), int(s1.height * sc)), LANCZOS)
    s2 = s2.resize((int(s2.width * sc), int(s2.height * sc)), LANCZOS)
    im = Image.new("RGBA", (W, s1.height + s2.height - 30), (0, 0, 0, 0))
    im.alpha_composite(s1, ((W - s1.width) // 2, 0))
    im.alpha_composite(s2, ((W - s2.width) // 2, s1.height - 30))
    return im


DEFAULT_HOOK = ("CAN GRIP", "STOP THIS?")
DEFAULT_TEASE = "WATCH TILL THE END: WHO WINS?"
DEFAULT_OUTRO = "COMMENT YOUR COUNTRY!"


@lru_cache(maxsize=None)
def hook_sprite(l1, l2):
    """Grosse accroche du debut (seul texte a l'ecran pendant le premier tir)."""
    s1 = text_sprite(l1, 128, WHITE, stroke=15)
    s2 = text_sprite(l2, 168, YELLOW, stroke=17)
    sc = min(1.0, 1000 / max(s1.width, s2.width))
    s1 = s1.resize((int(s1.width * sc), int(s1.height * sc)), LANCZOS)
    s2 = s2.resize((int(s2.width * sc), int(s2.height * sc)), LANCZOS)
    im = Image.new("RGBA", (W, s1.height + s2.height - 40), (0, 0, 0, 0))
    im.alpha_composite(s1, ((W - s1.width) // 2, 0))
    im.alpha_composite(s2, ((W - s2.width) // 2, s1.height - 40))
    return im


@lru_cache(maxsize=None)
def tag_chip(text):
    im = chip([("txt", text, YELLOW, 40)], height=64, pad=24)
    if im.width > 980:
        im = im.resize((980, int(im.height * 980 / im.width)), LANCZOS)
    return im


def chip(parts, height=78, pad=26, gap=14):
    """parts : liste de ('img', Image) ou ('txt', texte, couleur, taille)."""
    rendered = []
    for p in parts:
        if p[0] == "img":
            rendered.append(p[1])
        else:
            rendered.append(text_sprite(p[1], p[3], p[2], stroke=7, shadow=False))
    w = sum(r.width for r in rendered) + gap * (len(rendered) - 1) + 2 * pad
    im = Image.new("RGBA", (w, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, height - 1), radius=height // 2, fill=(14, 14, 20, 215),
                        outline=(255, 255, 255, 90), width=3)
    x = pad
    for r in rendered:
        im.alpha_composite(r, (int(x), int((height - r.height) / 2)))
        x += r.width + gap
    return im


@lru_cache(maxsize=None)
def level_chip(theme_key, name, idx, total):
    im = chip([("img", flag_img(theme_key, 84, 56)), ("txt", name, WHITE, 50),
               ("txt", f"{idx + 1}/{total}", YELLOW, 50)])
    if im.width > 1000:
        im = im.resize((1000, int(im.height * 1000 / im.width)), LANCZOS)
    return im


def names_score_chip(ep, a, b):
    """Score entre deux equipes nommees (seance de tirs au but rejouee), sans ecusson."""
    n1, n2 = ep["score_names"]
    c1, c2 = [tuple(c) for c in ep.get("score_cols", [WHITE, WHITE])]
    return chip([("txt", n1, c1, 46), ("txt", f"{a} - {b}", YELLOW, 50), ("txt", n2, c2, 46)], height=72)


@lru_cache(maxsize=None)
def score_chip(k, g):
    kik = kik_sprite("happy", (0.0, 0.0), None).resize((56, 56), LANCZOS)
    gr = grip_sprite("grumpy", (0.0, 0.3), None)
    gr = gr.resize((int(gr.width * 66 / gr.height), 66), LANCZOS)
    return chip([("img", kik), ("txt", "KIK", WHITE, 46), ("txt", f"{k} - {g}", YELLOW, 50),
                 ("txt", "GRIP", LIMEC, 46), ("img", gr)], height=72)


# ---------------------------------------------------------------- gags
GAGS = {
    "goal_corner": dict(outcome="goal", flight=14, target=(335, 862), arc=110, grip="dive", dive_dir=1, dive_off=2,
                        ease="fast"),
    "save_baguette": dict(outcome="save", flight=12, target=(780, 900), arc=90, grip="baguette", bounce_to=320,
                          ease="fast"),
    "goal_wind": dict(outcome="goal", flight=14, target=(370, 935), arc=90, grip="wind", ease="fast"),
    "save_clones": dict(outcome="save", flight=12, target=(328, 905), arc=90, grip="clones", bounce_to=760,
                        ease="fast"),
    "goal_slip": dict(outcome="goal", flight=24, target=(520, 1012), arc=16, grip="slip", ease="roll"),
    "save_umbrella": dict(outcome="save", flight=12, target=(392, 905), arc=90, grip="umbrella", bounce_to=760,
                          ease="fast"),
    "goal_panenka": dict(outcome="goal", flight=24, target=(540, 960), arc=430, grip="dive", dive_dir=1, dive_off=-6,
                         ease="linear"),
    "goal_curve": dict(outcome="goal", flight=20, target=(790, 880), arc=70, curve=-330, grip="dive", dive_dir=-1,
                       dive_off=5, ease="linear"),
    "goal_nutmeg": dict(outcome="goal", flight=20, target=(540, 1030), arc=6, grip="jump", ease="roll"),
    "save_high": dict(outcome="save", flight=22, target=(560, 818), arc=320, grip="leap", bounce_to=780,
                      ease="linear"),
    "save_leap": dict(outcome="save", flight=14, target=(560, 818), arc=120, grip="leap", bounce_to=300,
                      ease="fast"),
    # arrets valables dans n'importe quel pays (ajoutes le 10 decembre 2026)
    "save_parry_left": dict(outcome="save", flight=14, target=(318, 990), arc=80, grip="parry", dive_dir=-1,
                            bounce_to=190, ease="fast"),
    "save_parry_right": dict(outcome="save", flight=14, target=(762, 990), arc=80, grip="parry", dive_dir=1,
                             bounce_to=890, ease="fast"),
    "save_punch": dict(outcome="save", flight=16, target=(540, 836), arc=210, grip="punch", bounce_to=640,
                       ease="linear"),
    "save_face": dict(outcome="save", flight=14, target=(540, 950), arc=50, grip="face", bounce_to=400,
                      ease="fast"),
    "save_catch": dict(outcome="save", flight=16, target=(598, 1008), arc=150, grip="catch", bounce_to=760,
                       ease="fast", hold=20),
    "miss_wide": dict(outcome="save", flight=16, target=(930, 900), arc=110, grip="dive", dive_dir=-1, dive_off=2,
                      bounce_to=1250, ease="fast"),
    "goal_top_corner": dict(outcome="goal", flight=16, target=(268, 818), arc=170, grip="dive", dive_dir=-1,
                            dive_off=15, ease="linear"),
    "cliffhanger_float": dict(outcome="cliff", flight=80, target=(560, 930), arc=60, grip="float", ease="linear",
                              freeze_off=36),
}

GRIP_S = 0.36
GX, GY = 540, GOAL_LINE - (GRIP_FEET - GRIP_C[1]) * GRIP_S


class Level:
    def __init__(self, idx, total, spec, score_before, prev, episode):
        self.idx, self.total, self.spec, self.prev, self.ep = idx, total, spec, prev, episode
        self.tk = spec["theme"]
        self.th = THEMES[self.tk]
        self.g = GAGS[spec["gag"]]
        self.name = spec.get("name") or self.th["name"]
        lowg = self.g["grip"] == "float"
        self.K = spec.get("kick") or (60 if lowg else (max(8, 27 - self.g["flight"]) if idx == 0 else 22))
        self.imp = self.K + self.g["flight"]
        self.freeze = self.K + self.g["freeze_off"] if "freeze_off" in self.g else None
        self.T = (self.freeze + 44) if self.freeze else (self.imp + 40 + self.g.get("hold", 0))
        # 1er niveau : l'accroche reste jusqu'au premier but ou arret (environ 1 s), puis titre et score arrivent
        self.reveal = self.imp + 3 if idx == 0 else 0
        self.score_before = tuple(score_before)
        k, gg = score_before
        if self.g["outcome"] == "goal":
            k += 1
        elif self.g["outcome"] == "save":
            gg += 1
        self.score_after = tuple(spec["score"]) if spec.get("score") else (k, gg)
        self.rng = random.Random(f"{idx}-{self.tk}-{spec['gag']}")
        self.bg = build_bg(self.tk)
        self._last = None
        self._frozen = None
        self.particles = self._make_particles()

    # ------------------------------------------------ etats
    def kik(self, f):
        g = self.g
        kick, fl, imp = self.K, g["flight"], self.imp
        tx, ty = g["target"]
        lowg = g["grip"] == "float"
        st = dict(x=540.0, y=float(KIK_Y), r=float(KIK_R0), sx=1.0, sy=1.0, ang=0.0, expr="determined",
                  look=(0.0, -1.0), behind=False, sh=(540, KIK_GROUND, 170), dizzy=False)
        if f < kick - 8:
            if lowg:
                hop = 150 * max(0.0, math.sin(math.pi * clamp((f - 10) / (kick - 18)))) if f >= 10 else 0
            else:
                h0 = 0 if self.idx == 0 else 8  # 1er niveau : ca bouge des la premiere image
                hop = 45 * abs(math.sin(math.pi * (f - h0) / 9)) if f >= h0 else 0
            st["y"] = KIK_Y - hop
            if f >= (0 if self.idx == 0 else 8) and hop < 10 and not lowg:
                q = 1 - hop / 10
                st["sy"], st["sx"] = 1 - 0.12 * q, 1 + 0.08 * q
                st["y"] = KIK_Y + KIK_R0 * (1 - st["sy"])
            if self.tk == "brazil":
                st["ang"] = 9 * math.sin(f * 0.45)
            st["sh"] = (540, KIK_GROUND, 170 * max(0.4, 1 - hop / 400))
        elif f < kick:
            e = ease_out((f - (kick - 8)) / 8)
            st["sy"], st["sx"] = 1 - 0.25 * e, 1 + 0.18 * e
            st["y"] = KIK_Y + KIK_R0 * (1 - st["sy"])
        elif f <= imp:
            t = (f - kick) / fl
            p = {"fast": 1 - (1 - t) ** 1.5, "roll": 1 - (1 - t) ** 2, "linear": t}[g["ease"]]
            end_r = 50 if lowg else 44
            cv = g.get("curve", 0) * math.sin(math.pi * t)
            st["x"] = lerp(540, tx, p) + cv
            st["y"] = lerp(KIK_Y, ty, p) - g["arc"] * math.sin(math.pi * t)
            st["r"] = lerp(KIK_R0, end_r, p)
            st["ang"] = -360 * t * (0.4 if lowg else 1.0)
            if t < 0.25 and not lowg:
                st["sx"], st["sy"] = 0.9, 1.1
            if g["outcome"] == "save" and t > 0.65:
                st["expr"] = "shocked"
            st["sh"] = (lerp(540, tx, p) + cv, lerp(KIK_GROUND, GOAL_LINE - 4, p), lerp(170, 64, p))
        elif g["outcome"] == "goal":
            t2 = f - imp
            dd = ease_out(t2 / 8)
            st.update(x=tx, y=ty - 16 * dd, r=44 - 5 * dd, behind=True, ang=-360)
            if t2 > 4:
                st["expr"], st["look"] = "cheer", (0.0, 0.0)
            if t2 > 10:
                st["y"] -= 14 * abs(math.sin(math.pi * (t2 - 10) / 7))
            st["sh"] = (tx, min(GOAL_LINE - 6, ty + 40), 56)
        elif g["outcome"] == "save":
            rx = g["bounce_to"]
            hold = g.get("hold", 0)
            if f - imp < hold:  # Grip garde le ballon dans ses doigts avant de le relancer
                bob = 6 * math.sin((f - imp) * 0.5)
                st.update(x=tx, y=ty + bob, r=44, ang=0.0, expr="shocked", look=(0.0, 0.0))
                st["sh"] = (tx, GOAL_LINE - 4, 64)
                return st
            imp = imp + hold
            t2 = (f - imp) / 16
            if t2 <= 1:
                p = ease_out(t2)
                st.update(x=lerp(tx, rx, p), y=lerp(ty, KIK_Y + 20, p) - 280 * math.sin(math.pi * t2),
                          r=lerp(44, 100, p), ang=540 * t2, expr="shocked", look=(0.0, 0.0))
                st["sh"] = (lerp(tx, rx, p), lerp(GOAL_LINE, KIK_Y + 120, p), lerp(64, 160, p))
            else:
                tt = f - imp - 16
                hop = 45 * abs(math.sin(math.pi * tt / 9)) * math.exp(-tt / 12)
                st.update(x=rx, y=KIK_Y + 20 - hop, r=100, ang=10 * math.sin(tt * 0.4), expr="dizzy", dizzy=True)
                st["sh"] = (rx, KIK_Y + 120, 160)
        return st

    def grips(self, f):
        g, mode = self.g, self.g["grip"]
        hat = self.spec.get("hat_grip", self.th.get("hat_grip"))
        idle_dx = 55 * math.sin(2 * math.pi * f / 38)
        st = dict(x=GX + idle_dx, y=GY - 8 * abs(math.sin(2 * math.pi * f / 19)), s=GRIP_S,
                  ang=4 * math.sin(2 * math.pi * f / 38), expr="grumpy", look=(0.0, 0.3), hat=hat)
        imp, K = self.imp, self.K
        if mode == "dive":
            ds, dr = K + g["dive_off"], g["dive_dir"]
            if f >= ds:
                t = clamp((f - ds) / 10)
                e = ease_out(t)
                x0 = GX + 55 * math.sin(2 * math.pi * ds / 38)
                st.update(x=x0 + dr * 300 * e, y=GY - 110 * math.sin(math.pi * t) * (1 - 0.3 * t) + 80 * e,
                          ang=-dr * 85 * e, expr="panicked", look=(-float(dr), 0.0))
            return [st]
        if mode in ("baguette", "umbrella"):
            dest = GX + (40 if mode == "baguette" else 70)
            w = ease_in_out((f - (K - 14)) / 8)
            st["x"] = lerp(st["x"], dest, w)
            st["ang"] = lerp(st["ang"], 0, w)
            if f >= K - 6:
                st["expr"] = "smug"
            return [st]
        if mode == "clones":
            if f < K - 4:
                return [st]
            if f < K - 2:
                return []
            out = []
            for j, dx in enumerate((-215, 0, 215)):
                out.append(dict(x=GX + dx, y=GY + 10 - 8 * abs(math.sin(2 * math.pi * (f + j * 6) / 19)),
                                s=GRIP_S * 0.9, ang=5 * math.sin(2 * math.pi * (f + j * 9) / 30), expr="smug",
                                look=(0.0, 0.3), hat=hat))
            return out
        if mode == "wind":
            if f >= K - 26:
                push = 170 * ease_in_out((f - (K - 24)) / 28)
                st.update(x=GX + push + 6 * math.sin(f * 1.7), ang=12 * ease_in_out((f - (K - 26)) / 10),
                          expr="squint")
            if f >= imp:
                st["expr"], st["look"] = "panicked", (-1.0, 0.0)
            return [st]
        if mode == "slip":
            s0 = K + 2
            if f >= s0:
                t = clamp((f - s0) / 34)
                e = ease_in_out(t)
                x50 = GX + 55 * math.sin(2 * math.pi * s0 / 38)
                st.update(x=x50 + 360 * e, ang=-720 * e, y=GY - 30 * math.sin(math.pi * t), expr="panicked")
                if t >= 1:
                    st["expr"] = "dizzy"
            return [st]
        if mode == "jump":
            s0 = K + 1
            if f >= s0:
                t = clamp((f - s0) / 22)
                st.update(y=GY - 270 * math.sin(math.pi * t), ang=8 * math.sin(math.pi * t),
                          expr="panicked" if t < 1 else "dizzy", look=(0.0, 1.0))
            return [st]
        if mode == "leap":
            s0 = imp - 12
            if f >= s0:
                t = clamp((f - s0) / 24)
                x0 = GX + 55 * math.sin(2 * math.pi * s0 / 38)
                st.update(x=lerp(x0, 560, ease_out(min(1.0, t * 2))), y=GY - 200 * math.sin(math.pi * t),
                          ang=-14 * math.sin(math.pi * t), expr="smug" if f >= imp else "squint", look=(0.0, -1.0))
            return [st]
        if mode == "parry":  # plongeon a temps : le bout des doigts touche le ballon pile a l'impact
            dr = g["dive_dir"]
            ds = imp - 9
            tx, ty = g["target"]
            if f >= ds - 8:
                st.update(expr="squint", look=(float(dr), 0.0))
            if f >= ds:
                t = clamp((f - ds) / 9)
                e = ease_out(t)
                x0 = GX + 55 * math.sin(2 * math.pi * ds / 38)
                x1 = tx - dr * 100
                st.update(x=lerp(x0, x1, e), y=GY - 120 * math.sin(math.pi * t) * (1 - 0.4 * t) + 72 * e,
                          ang=-dr * 85 * e, expr="panicked", look=(float(dr), 0.0))
                if f >= imp + 6:
                    st.update(expr="smug", look=(0.0, 0.0))
                    st["y"] -= 10 * abs(math.sin(math.pi * (f - imp - 6) / 10)) * math.exp(-(f - imp - 6) / 14)
            return [st]
        if mode == "punch":  # petit saut et coup de poing, le gant grossit au moment du coup
            s0 = imp - 10
            w = ease_in_out((f - (K - 14)) / 10)
            st["x"] = lerp(st["x"], GX, w)
            st["ang"] = lerp(st["ang"], 0, w)
            if f >= K - 4:
                st["expr"], st["look"] = "squint", (0.0, -1.0)
            if f >= s0:
                t = clamp((f - s0) / 22)
                st["y"] = GY - 95 * math.sin(math.pi * t)
                pk = math.exp(-((f - imp) / 3.0) ** 2)
                st["s"] = GRIP_S * (1 + 0.28 * pk)
                st["ang"] = -10 * pk
                if f >= imp:
                    st.update(expr="smug", look=(0.0, 0.0))
            return [st]
        if mode == "face":  # Grip regarde ailleurs et arrete le ballon... avec sa face
            w = ease_in_out((f - (K - 16)) / 10)
            st["x"] = lerp(st["x"], GX, w)
            st["ang"] = lerp(st["ang"], 0, w)
            if f >= K - 12:
                st["look"] = (1.0, -0.2)
            if f >= imp:
                t = f - imp
                sq = math.exp(-t / 5) * math.cos(t * 0.9)
                st.update(sx=GRIP_S * (1 + 0.22 * sq), sy=GRIP_S * (1 - 0.18 * sq), expr="dizzy",
                          look=(0.0, 0.0), ang=6 * math.sin(t * 0.35), dizzy=t > 3)
                st["y"] = GY + GRIP_S * 450 * 0.18 * max(0.0, sq)
            return [st]
        if mode == "catch":  # Grip attrape le ballon, le garde, puis le relance d'un coup de doigts
            hold = g.get("hold", 0)
            w = ease_in_out((f - (K - 14)) / 10)
            st["x"] = lerp(st["x"], GX, w)
            st["ang"] = lerp(st["ang"], 0, w)
            if f >= K - 4:
                st["expr"], st["look"] = "squint", (0.0, -1.0)
            if f >= imp - 2:
                st.update(expr="smug", look=(0.0, 0.0))
                st["y"] = GY + 14 * math.exp(-((f - imp) / 3.0) ** 2)
            if imp <= f < imp + hold:
                st["ang"] = 4 * math.sin((f - imp) * 0.6)
            if f >= imp + hold - 4:
                t = clamp((f - (imp + hold - 4)) / 12)
                st["ang"] = 22 * math.sin(math.pi * t)
                st["y"] = GY - 40 * math.sin(math.pi * t)
            return [st]
        if mode == "float":
            st.update(x=GX + 40 * math.sin(2 * math.pi * f / 70), y=GY - 15 * math.sin(2 * math.pi * f / 50),
                      ang=5 * math.sin(2 * math.pi * f / 70))
            if f >= K + 6:
                t = clamp((f - (K + 6)) / 40)
                st.update(y=GY - 300 * ease_out(t), ang=25 * math.sin(f * 0.08), expr="panicked")
            return [st]
        return [st]

    # ------------------------------------------------ particules
    def _make_particles(self):
        rng = self.rng
        P = {}
        P["confetti"] = [dict(x0=rng.choice((40, 1040)), y0=1000, vx=0, vy=rng.uniform(-36, -18),
                              c=rng.choice(self.th["confetti"]), rot=rng.uniform(0, 360), vr=rng.uniform(-20, 20),
                              sw=rng.uniform(0, 6.28)) for _ in range(90)]
        for p in P["confetti"]:
            p["vx"] = rng.uniform(6, 20) * (1 if p["x0"] < 540 else -1)
        P["crumbs"] = [dict(vx=rng.uniform(-14, 14), vy=rng.uniform(-18, -4), s=rng.uniform(5, 11)) for _ in range(22)]
        P["weather"] = [dict(x=rng.uniform(0, 1400), y=rng.uniform(0, 2100), sp=rng.uniform(0.7, 1.3),
                             ph=rng.uniform(0, 6.28), s=rng.uniform(0.6, 1.4)) for _ in range(120)]
        return P

    def draw_weather(self, d, f):
        w = self.th.get("weather")
        if not w:
            return
        for i, p in enumerate(self.particles["weather"]):
            if w == "rain":
                x = (p["x"] - 8 * f) % 1120 - 20
                y = (p["y"] + 46 * p["sp"] * f) % 2050 - 60
                d.line([(x, y), (x - 7, y + 38)], fill=(206, 216, 236), width=3)
            elif w == "snow" and i < 80:
                x = (p["x"] + 22 * math.sin(f * 0.06 + p["ph"])) % 1100
                y = (p["y"] + 4.5 * p["sp"] * f) % 2000 - 40
                r = 4 + 4 * p["s"]
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
            elif w == "petals" and i < 45:
                x = (p["x"] + 5 * f + 30 * math.sin(f * 0.05 + p["ph"])) % 1120 - 20
                y = (p["y"] + 4 * p["sp"] * f) % 2000 - 40
                a = f * 0.1 + p["ph"]
                pts = [(x + 12 * p["s"] * math.cos(a + q), y + 6 * p["s"] * math.sin(a + q))
                       for q in (0, 1.57, 3.14, 4.71)]
                d.polygon(pts, fill=(255, 178, 206))
            elif w == "sand":
                inten = self.sand_level(f)
                if i > 120 * inten:
                    continue
                x = (p["x"] + 52 * p["sp"] * f) % 1400 - 160
                y = 480 + (p["y"] % 1150) + 10 * math.sin(f * 0.3 + p["ph"])
                ln = 45 + 70 * p["s"]
                d.line([(x, y), (x + ln, y)], fill=(250, 222, 160) if i % 2 else (196, 146, 78), width=7)

    def sand_level(self, f):
        K = self.K
        return clamp((f - (K - 30)) / 14) * (1 - 0.7 * clamp((f - (K + 24)) / 24))

    def draw_confetti(self, d, t):
        for p in self.particles["confetti"]:
            x = p["x0"] + p["vx"] * t + 20 * math.sin(t * 0.15 + p["sw"])
            y = p["y0"] + p["vy"] * t + 0.55 * t * t
            if y > H + 20:
                continue
            a = math.radians(p["rot"] + p["vr"] * t)
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in ((-9, -5), (9, -5), (9, 5), (-9, 5))]
            d.polygon(pts, fill=p["c"])

    # ------------------------------------------------ rendu
    def render(self, f):
        g = self.g
        fz = self.freeze
        if fz is not None and f > fz:
            return self._render_frozen(f)
        img = self._render_scene(f)
        if f < 10 and self.prev is not None:
            img = self._wipe(img, f)
        return img

    def _render_scene(self, f):
        g, th = self.g, self.th
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        K = self.kik(f)
        G = self.grips(f)
        imp, KF = self.imp, self.K
        sh = shadow_sprite()
        for gs in G:
            lift = max(0.3, 1 - (GY - gs["y"]) / 420)
            place(img, sh, (120, 45), (gs["x"], GOAL_LINE + 2), 0.75 * lift * gs["s"] / GRIP_S, 0.75 * lift)
        place(img, sh, (120, 45), (K["sh"][0], K["sh"][1]), K["sh"][2] / 200, K["sh"][2] / 200)

        kik_hat = self.spec.get("hat_kik", th.get("hat_kik"))
        if K["behind"]:
            self._draw_kik(img, K, kik_hat)
        gf, (ox, oy) = goal_frame()
        img.paste(gf, (ox, oy), gf)

        if g["grip"] == "umbrella" and f >= KF - 6 and ease_out_back((f - (KF - 6)) / 8) > 0.4:
            gs = G[0]
            ux, uy = g["target"]
            d.line([(ux, uy), (gs["x"] - 70, gs["y"] + 40)], fill=(30, 30, 34), width=9)
        for gs in G:
            place(img, grip_sprite(gs["expr"], gs["look"], gs["hat"]), GRIP_C, (gs["x"], gs["y"]),
                  gs.get("sx", gs["s"]), gs.get("sy", gs["s"]), gs["ang"])
            if th.get("helmet"):
                place(img, helmet_sprite(), (200, 200), (gs["x"], gs["y"] - 25), 0.95 * gs["s"] / GRIP_S)

        if g["grip"] == "baguette" and f >= KF - 6:
            gs = G[0]
            pop = ease_out_back((f - (KF - 6)) / 6)
            ang = 75 + 5 * math.sin(f * 0.3)
            if f >= imp - 4:
                ang = lerp(75, 15, ease_in_out((f - (imp - 4)) / 4))
            if f >= imp:
                ang = lerp(15, -10, ease_out((f - imp) / 4))
            if f >= imp + 8:
                ang = lerp(-10, 60, ease_in_out((f - imp - 8) / 12))
            place(img, baguette_sprite(), (60, 80), (gs["x"] + 55, gs["y"] + 12), 0.45 * pop, 0.45 * pop, ang)
        if g["grip"] == "umbrella" and f >= KF - 6:
            pop = ease_out_back((f - (KF - 6)) / 8)
            wob = 10 * math.sin((f - imp) * 0.8) * math.exp(-(f - imp) / 10) if f >= imp else 0
            place(img, umbrella_sprite(), (220, 220), g["target"], 0.62 * pop, 0.62 * pop, wob)
        if g["grip"] == "clones" and KF - 4 <= f < KF + 10:
            t = (f - (KF - 4)) / 14
            for dx in (-215, 0, 215):
                place(img, puff_sprite(), (150, 125), (GX + dx, GY), 0.6 * (0.6 + 0.7 * t), alpha=1 - t)

        if not K["behind"]:
            self._draw_kik(img, K, kik_hat)

        # effets
        if KF <= f < imp and not th.get("helmet"):
            tx, ty = g["target"]
            vx, vy = 540 - tx, KIK_Y - ty
            n = math.hypot(vx, vy) or 1
            vx, vy = vx / n, vy / n
            for j in (-1, 0, 1):
                ox2, oy2 = -vy * j * K["r"] * 0.6, vx * j * K["r"] * 0.6
                sx = K["x"] + vx * K["r"] * 1.2 + ox2
                sy = K["y"] + vy * K["r"] * 1.2 + oy2
                d.line([(sx, sy), (sx + vx * K["r"] * 1.1, sy + vy * K["r"] * 1.1)], fill=(255, 255, 255),
                       width=max(3, int(K["r"] / 14)))
        if g["grip"] == "baguette" and imp <= f < imp + 24:
            t = f - imp
            tx, ty = g["target"]
            for p in self.particles["crumbs"]:
                x, y = tx + p["vx"] * t, ty + p["vy"] * t + 0.7 * t * t
                s = p["s"]
                d.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=(214, 160, 80))
        if g["grip"] == "punch" and imp <= f < imp + 7:
            tx, ty = g["target"]
            t = (f - imp) / 7
            d.polygon(star_pts(tx, ty, 70 + 60 * t, rot=12, inner=0.5), fill=(255, 214, 40), outline=(60, 40, 0))
            d.polygon(star_pts(tx, ty, 34 + 30 * t, rot=-8, inner=0.5), fill=(255, 255, 255))
        for gs in G:
            if gs.get("dizzy"):
                for j in range(3):
                    a = f * 0.25 + j * 2.094
                    sx = gs["x"] + 85 * math.cos(a)
                    sy = gs["y"] - 150 + 22 * math.sin(a)
                    d.polygon(star_pts(sx, sy, 20, rot=f * 6), fill=(255, 214, 40), outline=(60, 40, 0))
        if K["dizzy"]:
            for j in range(3):
                a = f * 0.25 + j * 2.094
                sx = K["x"] + 1.05 * K["r"] * math.cos(a)
                sy = K["y"] - 1.05 * K["r"] + 0.28 * K["r"] * math.sin(a)
                d.polygon(star_pts(sx, sy, 0.24 * K["r"], rot=f * 6), fill=(255, 214, 40), outline=(60, 40, 0))
        if g["outcome"] == "goal" and f >= imp:
            self.draw_confetti(d, f - imp)
        if th.get("weather") == "sand":
            lvl = self.sand_level(f)
            if lvl > 0.01:
                img = Image.blend(img, Image.new("RGB", (W, H), (222, 178, 110)), 0.42 * lvl)
                d = ImageDraw.Draw(img)
        self.draw_weather(d, f)

        if f > imp and g["outcome"] in ("goal", "save"):
            t = f - imp - 1
            if self.spec.get("label"):
                spr = text_sprite(self.spec["label"], 180, WHITE, stroke=15)
            else:
                spr = text_sprite("GOAL!", 200, YELLOW, stroke=15) if g["outcome"] == "goal" else \
                    text_sprite("SAVED!", 180, LIMEC, stroke=15)
            sc = ease_out_back(t / 9)
            place(img, spr, (spr.width / 2, spr.height / 2), (540, 690), max(0.01, sc), max(0.01, sc),
                  -5 + 3 * math.sin(f * 0.4))

        self._draw_hud(img, f)
        return img

    def _draw_kik(self, img, K, hat):
        s = K["r"] / KIK_R
        spr = kik_sprite(K["expr"], K["look"], hat)
        place(img, spr, KIK_C, (K["x"], K["y"]), s * K["sx"], s * K["sy"], K["ang"])
        if self.th.get("helmet"):
            place(img, helmet_sprite(), (200, 200), (K["x"], K["y"] - K["r"] * 0.05), K["r"] * 1.3 / 190)

    def _draw_hud(self, img, f):
        if self.ep.get("mode") == "pays":
            series_hud(self, img, f)
            return
        reveal = self.reveal
        if self.idx == 0 and f < reveal:
            self._draw_hooks(img, f)
            return
        intro = max(0.01, ease_out_back((f - reveal) / 8)) if self.idx == 0 else 1.0
        title = title_sprite(*self.ep["title"])
        if intro >= 0.999:
            img.paste(title, (0, 110), title)
        else:
            place(img, title, (title.width / 2, title.height / 2), (540, 110 + title.height / 2), intro, intro)
        ch = level_chip(self.tk, self.name, self.idx, self.total)
        s = 0.35 + 0.65 * ease_out_back((f - 2) / 10) if self.idx > 0 else intro
        place(img, ch, (ch.width / 2, ch.height / 2), (540, 412), s, s)
        upd = self.imp + 2
        sc = self.score_after if (f >= upd and self.g["outcome"] != "cliff") else self.score_before
        spr = score_chip(*sc)
        pop = 1 + 0.25 * math.sin(math.pi * clamp((f - upd) / 8)) if (f >= upd and self.g["outcome"] != "cliff") else 1
        if self.idx == 0:
            pop *= intro
        place(img, spr, (spr.width / 2, spr.height / 2), (540, 500), pop, pop)
        self._draw_hooks(img, f)

    def _draw_hooks(self, img, f):
        ep = self.ep
        levels = ep.get("levels", [])
        last = self.total - (2 if levels and levels[-1].get("gag") == "cliffhanger_float" else 1)
        if self.idx == 0 and f < self.reveal:
            hk = hook_sprite(*(ep.get("hook") or DEFAULT_HOOK))
            punch = 1 + 0.14 * (1 - ease_out(f / 6)) if f < 6 else 1 + 0.03 * math.sin((f - 6) * 0.6)
            place(img, hk, (hk.width / 2, hk.height / 2), (540, 440), punch, punch)
            return
        text = (ep.get("outro") or DEFAULT_OUTRO) if self.idx >= last else (ep.get("tease") or DEFAULT_TEASE)
        tg = tag_chip(text)
        s = 1.0
        if self.idx == 0:
            s = max(0.01, ease_out_back((f - self.reveal) / 8))
        elif self.idx == last and self.idx > 0:
            s = 0.35 + 0.65 * ease_out_back((f - 4) / 10)
        place(img, tg, (tg.width / 2, tg.height / 2), (540, 574), s, s)

    def _wipe(self, img, f):
        prev = self.prev.last_frame()
        t = ease_in_out(f / 10)
        bx = -330 + (W + 660) * t
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(-10, -10), (bx + 260, -10), (bx - 260, H + 10), (-10, H + 10)], fill=255)
        out = prev.copy()
        out.paste(img, (0, 0), mask)
        ImageDraw.Draw(out).polygon([(bx + 250, -10), (bx + 300, -10), (bx - 220, H + 10), (bx - 270, H + 10)],
                                    fill=(255, 255, 255))
        return out

    def _render_frozen(self, f):
        fz = self.freeze
        if self._frozen is None:
            base = self._render_scene(fz)
            gray = ImageOps.grayscale(base)
            sep = ImageOps.colorize(gray, (44, 28, 12), (255, 236, 204))
            self._frozen = Image.blend(base, sep, 0.78)
        img = self._frozen.copy()
        t = ease_out((f - fz - 2) / 8)
        spr = tbc_sprite()
        img.paste(spr, (int(lerp(-760, 40, t)), 1230), spr)
        return img

    def last_frame(self):
        if self._last is None:
            self._last = self.render(self.T - 1)
        return self._last

    # ------------------------------------------------ sons
    def sound_events(self):
        g, imp, K = self.g, self.imp, self.K
        ev = []
        if self.idx > 0:
            ev.append((0, "whoosh", 0.55))
            ev.append((6, "whistle", 0.4))
        else:
            ev.append((0, "whistle", 0.5))  # le son part avec la premiere image
        if g["grip"] == "float":
            ev.append((K - 8, "boop", 0.35))
        else:
            ev += [(fr, "boop", 0.25) for fr in (17, 26) if fr < K - 8]
        ev.append((K, "kick", 0.95))
        if g["outcome"] == "goal":
            ev += [(imp, "swish", 0.6), (imp, "cheer", 0.8), (imp + 2, "pop", 0.4)]
        elif g["outcome"] == "save":
            hold = g.get("hold", 0)
            ev += [(imp, "boing", 0.75), (imp + 2, "pop", 0.4), (imp + hold + 12, "trombone", 0.55)]
        mode = g["grip"]
        if mode == "parry":
            ev.append((imp - 9, "dive", 0.5))
        elif mode == "punch":
            ev += [(imp - 10, "boop", 0.4), (imp, "crunch", 0.45)]
        elif mode == "face":
            ev.append((imp + 1, "boing", 0.6))
        elif mode == "catch":
            ev += [(imp, "fwump", 0.6), (imp + g.get("hold", 0), "whoosh", 0.55)]
        if mode == "baguette":
            ev += [(K - 6, "pop", 0.5), (imp, "crunch", 0.6)]
        elif mode == "clones":
            ev.append((K - 4, "poof", 0.7))
        elif mode == "wind":
            ev.append((max(0, K - 32), "wind", 0.8))
        elif mode == "slip":
            ev.append((K + 2, "slide", 0.5))
        elif mode == "umbrella":
            ev.append((K - 6, "fwump", 0.8))
        elif mode == "dive":
            ev.append((K + g["dive_off"], "dive", 0.4))
        elif mode == "jump":
            ev.append((K + 1, "boop", 0.5))
        elif mode == "leap":
            ev.append((imp - 12, "dive", 0.5))
        if self.freeze:
            ev += [(self.freeze, "scratch", 0.85), (self.freeze + 8, "sting", 0.7)]
        beds = []
        if self.th.get("crowd", True):
            beds.append((0, self.T, "crowd", 0.10))
        if self.th.get("weather") == "rain":
            beds.append((0, self.T, "rain", 0.16))
        return ev, beds


# ---------------------------------------------------------------- serie « TODAY, KIK PLAYS IN ... »
# Un pays par video : vignette fixe (meme gabarit a chaque fois), 5 tirs dans ce pays,
# puis la question « WHERE DOES KIK PLAY NEXT? ». Inspire des comptes « Today, Tom is a ... fan »
# et « 1 day in ... » : le spectateur reconnait la serie et commente son pays.
import pays_local  # noqa: E402

_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)


def _sat(c):
    mx, mn = max(c), min(c)
    return 0 if mx == 0 else (mx - mn) / mx


def main_color(tk):
    """Couleur dominante du drapeau pour le fond (pas de blanc ni de noir)."""
    cols = [tuple(c[:3]) for c in THEMES[tk].get("confetti", [])]
    good = [c for c in cols if _sat(c) > 0.35 and max(c) > 70]
    return good[0] if good else (40, 90, 200)


def flag_colors(tk, n=3):
    out = []
    for c in THEMES[tk].get("confetti", []):
        c = tuple(c[:3])
        if c not in out:
            out.append(c)
    return out[:n] or [(200, 30, 40), (255, 255, 255)]


def is_light(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] > 165


def rays_bg(tk, rot=0.0, cy=1150, n=18):
    """Fond en rayons de soleil aux couleurs du pays, lumiere au centre, bords plus sombres."""
    c = np.array(main_color(tk), np.float32)
    dark = c * 0.80
    ang = np.arctan2(_YY - cy, _XX - 540) + math.radians(rot)
    sector = (np.floor(ang / (2 * math.pi / n)) % 2).astype(np.float32)[..., None]
    img = c * (1 - sector) + dark * sector
    r2 = ((_XX - 540) ** 2 + ((_YY - cy) * 0.8) ** 2) / (520.0 ** 2)
    glow = np.exp(-r2)[..., None]
    img = img * (1 - 0.45 * glow) + 255 * 0.45 * glow
    vig = np.clip(1 - 0.35 * (np.sqrt(((_XX - 540) / 760) ** 2 + ((_YY - 960) / 1150) ** 2)), 0.55, 1)[..., None]
    img = np.clip(img * vig, 0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGB")


@lru_cache(maxsize=16)
def scarf_kik_sprite(expr, tk, look=(0.0, 0.0)):
    """Kik avec un foulard de supporter aux couleurs du pays."""
    im = kik_sprite(expr, look, None).copy()
    d = ImageDraw.Draw(im)
    S, (cx, cy), R = KIK_CANVAS, KIK_C, KIK_R
    cols = [c + (255,) for c in flag_colors(tk)]
    e, t0, t1, th = 0.90 * R, 0.40 * R, 0.64 * R, 0.24 * R

    def top(x):
        return cy + t1 - (t1 - t0) * (x / e) ** 2

    xs = np.linspace(-e, e, 60)
    contour = [(cx + x, top(x)) for x in xs] + [(cx + x, top(x) + th) for x in xs[::-1]]
    d.polygon(contour, fill=OUT)
    seg = 0.20 * R
    k, xa = 0, -e
    while xa < e - 1:
        xb = min(e, xa + seg)
        sub = np.linspace(xa, xb, 6)
        pts = [(cx + x, top(x) + 7) for x in sub] + [(cx + x, top(x) + th - 7) for x in sub[::-1]]
        d.polygon(pts, fill=cols[k % len(cols)])
        k, xa = k + 1, xb
    d.line(contour + [contour[0]], fill=OUT, width=12, joint="curve")
    # les deux bouts qui pendent, avec franges
    for (x0, lean, ln) in ((0.40 * R, 6, 0.62 * R), (0.58 * R, -4, 0.52 * R)):
        y0 = top(x0) + th * 0.6
        w = 0.17 * R
        tail = Image.new("RGBA", (int(w + 40), int(ln + 80)), (0, 0, 0, 0))
        td = ImageDraw.Draw(tail)
        td.rectangle((14, 6, 14 + w, 6 + ln), fill=OUT)
        nb = 4
        for j in range(nb):
            td.rectangle((20, 12 + j * (ln - 12) / nb, 8 + w, 12 + (j + 1) * (ln - 12) / nb - 2),
                         fill=cols[(j + 1) % len(cols)])
        for fx in np.linspace(22, 6 + w, 5):
            td.line([(fx, 6 + ln), (fx, 6 + ln + 34)], fill=cols[0], width=7)
            td.line([(fx, 6 + ln + 30), (fx, 6 + ln + 38)], fill=OUT, width=7)
        tail = tail.rotate(lean, resample=BICUBIC, expand=True)
        im.alpha_composite(tail, (int(cx + x0 - tail.width / 2), int(y0)))
    return im


@lru_cache(maxsize=None)
def badge_flag(tk, w=330, h=220):
    fl = flag_img(tk, w, h)
    pad = 18
    im = Image.new("RGBA", (w + 2 * pad + 20, h + 2 * pad + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 22, w + 2 * pad + 10, h + 2 * pad + 22), radius=34, fill=(0, 0, 0, 90))
    d.rounded_rectangle((4, 4, w + 2 * pad + 4, h + 2 * pad + 4), radius=34, fill=OUT)
    d.rounded_rectangle((10, 10, w + 2 * pad - 2, h + 2 * pad - 2), radius=28, fill=WHITE)
    im.alpha_composite(fl, (pad + 4, pad + 4))
    return im


@lru_cache(maxsize=None)
def series_title(tk, line1="TODAY, KIK PLAYS IN", name=None):
    name = name or (THEMES[tk].get("label") or THEMES[tk]["name"]).upper() + "!"
    c2 = WHITE if is_light(main_color(tk)) else YELLOW
    s1 = text_sprite(line1, 92, WHITE, stroke=13)
    s2 = text_sprite(name, 236, c2, stroke=20)
    sc2 = min(1.0, 1000 / s2.width)
    s2 = s2.resize((int(s2.width * sc2), int(s2.height * sc2)), LANCZOS)
    sc1 = min(1.0, 1000 / s1.width)
    s1 = s1.resize((int(s1.width * sc1), int(s1.height * sc1)), LANCZOS)
    im = Image.new("RGBA", (W, s1.height + s2.height - 34), (0, 0, 0, 0))
    im.alpha_composite(s1, ((W - s1.width) // 2, 0))
    im.alpha_composite(s2, ((W - s2.width) // 2, s1.height - 34))
    return im


@lru_cache(maxsize=None)
def big_chip(text, size=56, col=YELLOW):
    im = chip([("txt", text, col, size)], height=int(size * 1.55), pad=34)
    if im.width > 1000:
        im = im.resize((1000, int(im.height * 1000 / im.width)), LANCZOS)
    return im


@lru_cache(maxsize=None)
def shot_chip(tk, k, n):
    im = chip([("img", flag_img(tk, 84, 56)), ("txt", f"SHOT {k}/{n}", WHITE, 50)])
    return im


def falling_confetti(d, rng_items, f, cols):
    for p in rng_items:
        y = (p["y"] + p["v"] * f) % (H + 60) - 30
        x = p["x"] + 18 * math.sin(p["ph"] + f * 0.12)
        a = p["rot"] + p["vr"] * f
        w, h = p["w"], p["w"] * 0.5
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for (dx, dy) in
               ((-w, -h), (w, -h), (w, h), (-w, h))]
        d.polygon(pts, fill=cols[p["c"] % len(cols)])


class SeriesCard:
    """Base des cartes plein ecran de la serie (vignette du debut et fin)."""
    freeze = None

    def __init__(self, ep, T, seed):
        self.ep = ep
        self.tk = ep["country"]
        self.th = THEMES[self.tk]
        self.T = T
        self._last = None
        rng = random.Random(seed)
        self.conf = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), v=rng.uniform(5, 11), ph=rng.uniform(0, 6.3),
                          rot=rng.uniform(0, 360), vr=rng.uniform(-8, 8), w=rng.uniform(9, 16),
                          c=rng.randrange(6)) for _ in range(70)]
        self.cols = [tuple(c) for c in flag_colors(self.tk)] + [(255, 255, 255)]

    def base(self, f):
        img = rays_bg(self.tk, rot=0.35 * f)
        d = ImageDraw.Draw(img)
        falling_confetti(d, self.conf, f, self.cols)
        return img

    def last_frame(self):
        if self._last is None:
            self._last = self.render(self.T - 1)
        return self._last


class CoverCard(SeriesCard):
    """Vignette de la serie : la premiere image sert de couverture sur TikTok, Reels et Shorts."""

    def __init__(self, ep):
        super().__init__(ep, int(ep.get("cover_frames", 36)), f"cover-{ep['country']}")

    def render(self, f):
        tk = self.tk
        img = self.base(f)
        # sol eclaire sous Kik
        sh = shadow_sprite()
        place(img, sh, (120, 45), (540, 1478), 2.4, 1.5, alpha=0.8)
        # titre fixe en haut (dans la zone visible de la grille du profil)
        title = series_title(tk, self.ep.get("cover_line1") or "TODAY, KIK PLAYS IN", self.ep.get("cover_name"))
        pulse = 1 + 0.015 * math.sin(f * 0.35)
        place(img, title, (title.width / 2, title.height / 2), (540, 300 + title.height / 2), pulse, pulse)
        # drapeau en badge
        bf = badge_flag(tk)
        place(img, bf, (bf.width / 2, bf.height / 2), (540, 808 + 6 * math.sin(f * 0.2)), 0.78, 0.78, -5)
        # Grip a droite, grognon, avec le chapeau du pays
        gr = grip_sprite("grumpy", (-0.6, 0.2), self.ep.get("cover_hat_grip") or self.th.get("hat_grip"))
        place(img, gr, GRIP_C, (865, 1330 + 6 * math.sin(f * 0.3)), 0.40, 0.40, -8 + 3 * math.sin(f * 0.2))
        # Kik au centre avec son foulard
        hop = abs(math.sin(math.pi * f / 16))
        sq = 1 - 0.06 * (1 - hop)
        kk = scarf_kik_sprite("happy", tk, (0.0, 0.0))
        place(img, kk, KIK_C, (500, 1205 - 40 * hop), 0.92 * (2 - sq), 0.92 * sq)
        pill = big_chip(self.ep.get("cover_pill") or ("YOU ASKED FOR IT!" if self.ep.get("requested") else "CAN GRIP STOP HIM?"), 54, YELLOW)
        place(img, pill, (pill.width / 2, pill.height / 2), (540, 1610), 1.0, 1.0)
        return img

    def sound_events(self):
        return [(0, "whistle", 0.5), (0, "cheer", 0.55), (2, "pop", 0.45)], [(0, self.T, "crowd", 0.10)]


class OutroCard(SeriesCard):
    """Fin : qui gagne dans ce pays, puis la question pour faire commenter le prochain pays."""

    def __init__(self, ep, score, prev):
        super().__init__(ep, int(ep.get("outro_frames", 75)), f"outro-{ep['country']}")
        self.score = score
        self.prev = prev
        self.kik_wins = ep["outro_kik_wins"] if "outro_kik_wins" in ep else score[0] > score[1]

    def render(self, f):
        tk = self.tk
        img = self.base(f)
        name = (self.th.get("label") or self.th["name"]).upper()
        who = self.ep.get("outro_line1") or ("KIK WINS IN" if self.kik_wins else "GRIP WINS IN")
        title = series_title(tk, who, self.ep.get("outro_name"))
        s = max(0.01, ease_out_back((f - 6) / 9))
        place(img, title, (title.width / 2, title.height / 2), (540, 190 + title.height / 2), s, s)
        sc = names_score_chip(self.ep, *self.score) if self.ep.get("score_names") else score_chip(*self.score)
        s2 = max(0.01, ease_out_back((f - 12) / 9)) * (1.2 if self.ep.get("score_names") else 1.45)
        place(img, sc, (sc.width / 2, sc.height / 2), (540, 700), s2, s2)
        sh = shadow_sprite()
        place(img, sh, (120, 45), (540, 1285), 2.6, 1.4, alpha=0.8)
        ks = max(0.01, ease_out_back((f - 8) / 10))
        bounce = 30 * abs(math.sin(math.pi * f / 12))
        if self.kik_wins:
            gr = grip_sprite("dizzy", (0.0, 0.0), self.th.get("hat_grip"))
            place(img, gr, GRIP_C, (850, 1150), 0.34 * ks, 0.34 * ks, -18)
            kk = scarf_kik_sprite("cheer", tk)
            place(img, kk, KIK_C, (470, 1050 - bounce), 0.80 * ks, 0.80 * ks, 6 * math.sin(f * 0.3))
        else:
            kk = scarf_kik_sprite("dizzy", tk)
            place(img, kk, KIK_C, (260, 1150), 0.50 * ks, 0.50 * ks, 12)
            gr = grip_sprite("smug", (0.0, 0.3), self.th.get("hat_grip"))
            place(img, gr, GRIP_C, (600, 1020 - bounce), 0.58 * ks, 0.58 * ks, 5 * math.sin(f * 0.3))
        q = hook_sprite(*(self.ep.get("outro_question") or ("WHERE DOES KIK", "PLAY NEXT?")))
        qs = max(0.01, ease_out_back((f - 26) / 10)) * 0.80
        if f >= 26:
            place(img, q, (q.width / 2, q.height / 2), (540, 1440), qs, qs)
        if f >= 34:
            cs = max(0.01, ease_out_back((f - 34) / 8))
            cc = big_chip(self.ep.get("cta_chip", "COMMENT YOUR COUNTRY"), 50, YELLOW)
            place(img, cc, (cc.width / 2, cc.height / 2), (540, 1640), cs, cs)
        if f < 10 and self.prev is not None:
            img = Level._wipe(self, img, f)
        return img

    def sound_events(self):
        ev = [(0, "whoosh", 0.55), (8, "pop", 0.45)]
        ev += [(10, "cheer", 0.85)] if self.kik_wins else [(10, "trombone", 0.6)]
        ev += [(26, "pop", 0.5), (34, "boop", 0.4)]
        return ev, [(0, self.T, "crowd", 0.08)]


def series_hud(L, img, f):
    """HUD des tirs dans la serie : titre fixe, drapeau + numero du tir, score, compteur local."""
    ep = L.ep
    tk = ep["country"]
    title = series_title(tk, ep.get("hud_line1") or "TODAY, KIK PLAYS IN", ep.get("hud_name"))
    place(img, title, (title.width / 2, title.height / 2), (540, 70 + 0.31 * title.height), 0.62, 0.62)
    k, n = L.spec.get("shot", 1), ep.get("shots", 3)
    ch = big_chip(L.spec["chip"], 50, tuple(L.spec.get("chip_col", WHITE))) if L.spec.get("chip") else shot_chip(tk, k, n)
    s = 0.35 + 0.65 * ease_out_back((f - 2) / 10)
    place(img, ch, (ch.width / 2, ch.height / 2), (540, 402), s, s)
    upd = L.imp + 2
    sc = L.score_after if f >= upd else L.score_before
    spr = names_score_chip(ep, *sc) if ep.get("score_names") else score_chip(*sc)
    pop = 1 + 0.25 * math.sin(math.pi * clamp((f - upd) / 8)) if f >= upd else 1
    place(img, spr, (spr.width / 2, spr.height / 2), (540, 490), pop, pop)
    food = ep.get("local")
    text = f"{food} POWER x{k}" if food else ("FINAL SHOT!" if k == n else "CAN GRIP STOP HIM?")
    text = L.spec.get("tag") or text
    tg = tag_chip(text)
    s = 0.35 + 0.65 * ease_out_back((f - 4) / 10)
    place(img, tg, (tg.width / 2, tg.height / 2), (540, 566), s, s)


def build_series(ep):
    """Episode de la serie : vignette, les tirs dans le meme pays (5 par defaut), fin."""
    cover = CoverCard(ep)
    out, score, prev = [cover], (0, 0), cover
    shots = ep["levels"]
    ep.setdefault("shots", len(shots))
    for i, spec in enumerate(shots):
        spec = dict(spec, theme=ep["country"], shot=i + 1)
        L = Level(i + 1, len(shots) + 1, spec, score, prev, ep)
        out.append(L)
        score, prev = L.score_after, L
    out.append(OutroCard(ep, score, prev))
    return out


# ---------------------------------------------------------------- audio
class Synth:
    def __init__(self, seed=7):
        self.rng = np.random.default_rng(seed)

    def t(self, dur):
        return np.arange(int(dur * SR)) / SR

    def noise(self, dur):
        return self.rng.uniform(-1, 1, int(dur * SR))

    @staticmethod
    def band(x, lo, hi):
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        X[(fr < lo) | (fr > hi)] = 0
        return np.fft.irfft(X, len(x))

    @staticmethod
    def norm(x, peak=1.0):
        m = np.max(np.abs(x)) or 1
        return x / m * peak

    @staticmethod
    def phase(freq):
        return 2 * np.pi * np.cumsum(freq) / SR

    def sfx(self):
        S = {}
        t = self.t(0.25)
        f = 55 + 110 * np.exp(-t * 32)
        S["kick"] = self.norm(np.sin(self.phase(f)) * np.exp(-t * 12) + 0.6 * self.noise(0.25) * np.exp(-t * 260))
        t = self.t(0.34)
        f = 2900 + 160 * np.sign(np.sin(2 * np.pi * 26 * t))
        env = np.minimum(1, t / 0.01) * np.minimum(1, (0.34 - t) / 0.05)
        S["whistle"] = self.norm(np.sin(self.phase(f)) * env + 0.15 * self.band(self.noise(0.34), 2000, 5000) * env)
        t = self.t(0.4)
        S["whoosh"] = self.norm(self.band(self.noise(0.4), 500, 4500) * np.sin(np.pi * t / 0.4) ** 2)
        S["dive"] = self.norm(self.band(self.noise(0.3), 300, 2500) * np.sin(np.pi * self.t(0.3) / 0.3) ** 2)
        t = self.t(0.1)
        S["pop"] = self.norm(np.sin(self.phase(400 * (3 ** (t / 0.1)))) * np.exp(-t * 30))
        t = self.t(0.13)
        S["boop"] = self.norm(np.sin(self.phase(260 * (0.65 ** (t / 0.13)))) * np.exp(-t * 22))
        t = self.t(0.45)
        S["swish"] = self.norm(self.band(self.noise(0.45), 2500, 12000) * np.exp(-t * 7) * np.minimum(1, t / 0.02))
        t = self.t(2.3)
        crowd = self.band(self.noise(2.3), 300, 3200)
        am = 1 + 0.25 * np.sin(2 * np.pi * 3.1 * t) + 0.2 * np.sin(2 * np.pi * 5.3 * t + 1)
        env = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.8) * 1.6)
        woo = sum(np.sin(self.phase(np.full(len(t), f0) * (1 + 0.04 * np.sin(2 * np.pi * 5 * t + i))))
                  for i, f0 in enumerate((310, 390, 470, 540)))
        S["cheer"] = self.norm(crowd * am * env + 0.08 * woo * env)
        t = self.t(0.55)
        f = 190 + 90 * np.exp(-t * 5) * np.sin(2 * np.pi * 15 * t)
        S["boing"] = self.norm((np.sin(self.phase(f)) + 0.3 * np.sin(2 * self.phase(f))) * np.exp(-t * 5))
        notes = [(233.1, 0.24), (220.0, 0.24), (207.7, 0.24), (196.0, 0.8)]
        parts = []
        for fr, du in notes:
            tt = self.t(du)
            fq = fr * (1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if du > 0.5 else 0))
            ph = self.phase(np.full(len(tt), fq) if np.isscalar(fq) else fq)
            wave_ = sum(np.sin(k * ph) / k for k in range(1, 9))
            env = np.minimum(1, tt / 0.03) * np.minimum(1, (du - tt) / 0.06)
            parts.append(wave_ * env)
        S["trombone"] = self.norm(self.band(np.concatenate(parts), 80, 2200))
        t = self.t(0.35)
        S["poof"] = self.norm(self.band(self.noise(0.35), 80, 1800) * np.exp(-t * 9) * np.minimum(1, t / 0.01))
        t = self.t(0.75)
        S["slide"] = self.norm(np.sin(self.phase(500 * (3 ** (t / 0.75)))) * np.minimum(1, t / 0.05) *
                               np.minimum(1, (0.75 - t) / 0.1))
        t = self.t(0.3)
        S["fwump"] = self.norm(self.band(self.noise(0.3), 90, 900) * np.exp(-t * 14) +
                               0.8 * np.sin(self.phase(np.full(len(t), 85.0))) * np.exp(-t * 18))
        t = self.t(0.3)
        S["crunch"] = self.norm(self.band(self.noise(0.3), 1500, 7000) * (self.rng.uniform(0, 1, len(t)) > 0.6) *
                                np.exp(-t * 12))
        t = self.t(2.0)
        S["wind"] = self.norm(self.band(self.noise(2.0), 120, 1100) * np.sin(np.pi * t / 2.0) ** 2 *
                              (1 + 0.3 * np.sin(2 * np.pi * 1.7 * t)))
        t = self.t(0.6)
        car = np.sin(self.phase(900 + 700 * np.sin(2 * np.pi * 2.6 * t)))
        S["scratch"] = self.norm(self.band(self.noise(0.6), 300, 5000) * (0.5 + 0.5 * car) *
                                 np.minimum(1, (0.6 - t) / 0.08))
        parts = []
        for fr, du in ((146.83, 0.22), (146.83, 0.22), (138.59, 0.9)):
            tt = self.t(du)
            ph = 2 * np.pi * fr * tt
            wave_ = sum(np.sin(k * ph) / k for k in range(1, 7)) + 0.6 * np.sin(ph / 2)
            parts.append(wave_ * np.minimum(1, tt / 0.01) * np.exp(-tt * (1.5 if du > 0.5 else 6)))
            parts.append(np.zeros(int(0.06 * SR)))
        S["sting"] = self.norm(self.band(np.concatenate(parts), 40, 3000))
        return S

    def bed(self, kind, n):
        t = np.arange(n) / SR
        if kind == "crowd":
            x = self.band(self.rng.uniform(-1, 1, n), 200, 1500)
            return self.norm(x * (1 + 0.3 * np.sin(2 * np.pi * 0.4 * t)))
        if kind == "rain":
            return self.norm(self.band(self.rng.uniform(-1, 1, n), 900, 9000))
        return np.zeros(n)

    def music(self, dur):
        n = int(dur * SR)
        out = np.zeros(n)
        beat = 60 / 124
        s16 = beat / 4

        def add(sig, at, g=1.0):
            i = int(at * SR)
            if i >= n:
                return
            j = min(n, i + len(sig))
            out[i:j] += g * sig[: j - i]

        t = self.t(0.25)
        kickd = np.sin(self.phase(50 + 110 * np.exp(-t * 35))) * np.exp(-t * 9)
        t = self.t(0.15)
        clap = self.band(self.noise(0.15), 900, 3500) * np.exp(-t * 25)
        t = self.t(0.05)
        hat = self.band(self.noise(0.05), 7000, 14000) * np.exp(-t * 80)

        def bass(f):
            tt = self.t(0.26)
            ph = 2 * np.pi * f * tt
            return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.exp(-tt * 9) * np.minimum(1, tt / 0.005)

        def mar(f):
            tt = self.t(0.32)
            return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 12) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 40)

        def pad(freqs, du):
            tt = self.t(du)
            env = np.minimum(1, tt / 0.12) * np.minimum(1, (du - tt) / 0.3)
            return sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in freqs) * env

        chords = [(130.81, (261.63, 329.63, 392.0)), (110.0, (220.0, 261.63, 329.63)),
                  (87.31, (174.61, 220.0, 261.63)), (98.0, (196.0, 246.94, 293.66))]
        motif = [(0, 659.25), (2, 783.99), (4, 880.0), (6, 783.99), (8, 659.25), (10, 587.33), (12, 523.25),
                 (14, 587.33), (16, 659.25), (18, 659.25), (20, 783.99), (22, 659.25), (24, 587.33), (26, 523.25),
                 (28, 587.33), (31, 392.0)]
        tb, bar = 0.0, 0
        while tb < dur:
            root, triad = chords[bar % 4]
            for b in range(4):
                tt = tb + b * beat
                add(kickd, tt, 0.55)
                if b in (1, 3):
                    add(clap, tt, 0.30)
                add(hat, tt + beat / 2, 0.16)
                for e in range(2):
                    add(bass(root * (2 if (b * 2 + e) % 4 == 3 else 1)), tt + e * beat / 2, 0.38)
            add(pad(triad, 4 * beat), tb, 0.035)
            if bar % 2 == 0:
                for (s, fq) in motif:
                    add(mar(fq), tb + s * s16, 0.20)
            tb += 4 * beat
            bar += 1
        return out

    def space_pad(self, dur):
        tt = self.t(dur)
        env = np.minimum(1, tt / 1.0) * np.minimum(1, (dur - tt) / 0.05)
        x = sum(np.sin(2 * np.pi * f * tt * (1 + 0.003 * np.sin(2 * np.pi * 0.3 * tt + i)))
                for i, f in enumerate((261.63, 329.63, 392.0, 493.88, 523.25)))
        return self.norm(x * env)


def build_audio(levels, path):
    syn = Synth()
    S = syn.sfx()
    total_f = sum(L.T for L in levels)
    n = int(total_f / FPS * SR) + SR
    mix = np.zeros(n)
    music_end = None
    off = 0
    for L in levels:
        ev, beds = L.sound_events()
        for (fr, name, gain) in ev:
            i = int((off + fr) / FPS * SR)
            s = S[name]
            j = min(n, i + len(s))
            mix[i:j] += gain * s[: j - i]
        for (f0, f1, name, gain) in beds:
            i, j = int((off + f0) / FPS * SR), int((off + f1) / FPS * SR)
            b = syn.bed(name, j - i)
            fade = np.minimum(1, np.minimum(np.arange(j - i), (j - i) - np.arange(j - i)) / (0.15 * SR))
            mix[i:j] += gain * b * fade
        if L.th.get("helmet") and music_end is None:
            music_end = off
            fz = L.freeze or L.T
            i, j = int(off / FPS * SR), int((off + fz) / FPS * SR)
            mix[i:j] += 0.16 * syn.space_pad((j - i) / SR)[: j - i]
        off += L.T
    if music_end is None:
        music_end = total_f
    mdur = music_end / FPS + 0.6
    m = syn.music(mdur)
    fade_n = int(0.6 * SR)
    m[-fade_n:] *= np.linspace(1, 0, fade_n)
    mix[: len(m)] += 0.30 * syn.norm(m)
    mix = np.tanh(mix * 1.1)
    mix = syn.norm(mix, 0.9)[: int(total_f / FPS * SR)]
    pcm = (mix * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


# ---------------------------------------------------------------- pipeline
DEFAULT_EPISODE = {
    "title": ["CAN KIK SCORE IN", "EVERY COUNTRY?"],
    "levels": [
        {"theme": "japan", "gag": "save_clones"},
        {"theme": "brazil", "gag": "goal_corner"},
        {"theme": "france", "gag": "save_baguette"},
        {"theme": "egypt", "gag": "goal_wind"},
        {"theme": "england", "gag": "save_umbrella"},
        {"theme": "canada", "gag": "goal_slip"},
        {"theme": "morocco", "gag": "goal_panenka"},
        {"theme": "moon", "gag": "cliffhanger_float"},
    ],
}


def build_levels(ep):
    if ep.get("mode") == "pays":
        return build_series(ep)
    levels, score, prev = [], (0, 0), None
    for i, spec in enumerate(ep["levels"]):
        L = Level(i, len(ep["levels"]), spec, score, prev, ep)
        levels.append(L)
        score, prev = L.score_after, L
    return levels


def render_scene(L, path):
    tmp = path[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(L.T):
        p.stdin.write(L.render(f).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg a echoue pour {path}")
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description="Kik vs Grip : generateur d'episodes 2D")
    ap.add_argument("episode", nargs="?", help="fichier JSON de l'episode")
    ap.add_argument("-o", "--out", default="kikgrip_episode.mp4")
    ap.add_argument("--preview", help="images de controle, ex. 0:60,3:62")
    ap.add_argument("--work", default="kikgrip_build")
    a = ap.parse_args()
    ep = DEFAULT_EPISODE
    if a.episode:
        with open(a.episode, encoding="utf-8") as fh:
            ep = json.load(fh)
    levels = build_levels(ep)
    os.makedirs(a.work, exist_ok=True)
    if a.preview:
        for item in a.preview.split(","):
            li, fr = (int(v) for v in item.split(":"))
            out = os.path.join(a.work, f"preview_L{li}_F{fr}.png")
            levels[li].render(fr).save(out)
            print(out)
        return
    scenes = []
    for i, L in enumerate(levels):
        path = os.path.join(a.work, f"scene_{i:02d}.mp4")
        render_scene(L, path)
        scenes.append(path)
        print(f"scene {i + 1}/{len(levels)} ok", flush=True)
    lst = os.path.join(a.work, "scenes.txt")
    with open(lst, "w") as fh:
        for s in scenes:
            fh.write(f"file '{os.path.abspath(s)}'\n")
    video = os.path.join(a.work, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    video], check=True)
    audio = os.path.join(a.work, "audio.wav")
    build_audio(levels, audio)
    tmp = a.out[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp],
                   check=True)
    os.replace(tmp, a.out)
    print("OK", a.out)


if __name__ == "__main__":
    main()

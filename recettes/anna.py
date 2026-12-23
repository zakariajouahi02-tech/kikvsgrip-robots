#!/usr/bin/env python3
"""
Anna Recipes : moteur de Reels recettes en 2D (Pillow + numpy + FFmpeg, 100 % gratuit).

Une recette = un objet JSON (voir recettes/recipes.json) : ingredients, etapes, plat final.
Le script dessine tout en code (cuisine, ingredients, ustensiles, plat), genere la musique
et les bruitages, puis sort un MP4 vertical 1080x1920 30 fps d'environ 18 a 24 secondes.

Usage :
  python3 recettes/anna.py --recipe banana-bread -o out.mp4
  python3 recettes/anna.py --recipe banana-bread --preview 0:40,2:50
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys
import wave
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from kikgrip import (FPS, H, LANCZOS, OUT, SR, W, WHITE, YELLOW, Synth, clamp, ease_in_out,  # noqa: E402
                     ease_out, ease_out_back, font, lerp, place, star_pts, text_sprite)

RECIPES = os.path.join(HERE, "recipes.json")

# ---------------------------------------------------------------- couleurs
def C(*v, a=255):
    return (v[0], v[1], v[2], v[3] if len(v) > 3 else a)


WALL = C(255, 245, 230)
TILE = C(246, 231, 212)
WOOD = C(214, 160, 108)
WOOD_D = C(184, 128, 84)
WOOD_L = C(234, 188, 140)
CORAL = C(255, 92, 92)
MINT = C(46, 196, 166)
PINK = C(255, 120, 160)
GOLD = C(255, 196, 40)
STEEL = C(198, 206, 214)
STEEL_D = C(150, 160, 172)
PLATE = C(252, 252, 252)
PLATE_R = C(228, 230, 236)
GLASS = C(220, 240, 255, a=110)
TRANSP = (0, 0, 0, 0)

STAGE_Y0, STAGE_H = 560, 1240         # zone animee (y 560 a 1800), dessinee en 2x
COUNTER = 1372                        # dessus du comptoir
CX = 540
K = 2


def col(v, a=255):
    if v is None:
        return None
    if isinstance(v, str):
        v = v.lstrip("#")
        v = [int(v[i:i + 2], 16) for i in (0, 2, 4)]
    v = list(v)
    return (int(v[0]), int(v[1]), int(v[2]), v[3] if len(v) > 3 else a)


def mixc(a, b, t):
    return tuple(int(lerp(a[i], b[i], clamp(t))) for i in range(4))


def shade(c, f):
    return (int(clamp(c[0] * f, 0, 255)), int(clamp(c[1] * f, 0, 255)), int(clamp(c[2] * f, 0, 255)), c[3])


# ---------------------------------------------------------------- crayon 2x
class Pen:
    """Dessin en coordonnees de l'ecran 1080x1920, sur une image k fois plus grande decalee de (ox, oy)."""

    def __init__(self, im, k=K, ox=0, oy=0, z=1.0):
        self.im, self.k, self.ox, self.oy, self.z = im, k, ox, oy, z
        # Sur une image RGB, le mode "RGBA" melange les couleurs transparentes
        self._d = ImageDraw.Draw(im, "RGBA" if im.mode == "RGB" else None)

    @property
    def d(self):
        return self._d

    def _soft(self, *inks):
        """Sur un sprite transparent, une couleur semi-transparente doit passer par un calque."""
        return self.im.mode == "RGBA" and any(c is not None and len(c) == 4 and c[3] < 255 for c in inks)

    def _layer_draw(self, fn, *a, **kw):
        layer = Image.new("RGBA", self.im.size, TRANSP)
        getattr(ImageDraw.Draw(layer), fn)(*a, **kw)
        self.im.alpha_composite(layer)

    def _do(self, fn, *a, fill=None, outline=None, **kw):
        if self._soft(fill, outline):
            self._layer_draw(fn, *a, fill=fill, outline=outline, **kw)
        else:
            getattr(self._d, fn)(*a, fill=fill, outline=outline, **kw)

    def X(self, x):
        return (CX + (x - CX) * self.z - self.ox) * self.k

    def Y(self, y):
        return (COUNTER + (y - COUNTER) * self.z - self.oy) * self.k

    def P(self, pts):
        return [(self.X(x), self.Y(y)) for (x, y) in pts]

    def B(self, b):
        x0, y0, x1, y1 = b
        return [self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)]

    def w(self, v):
        return max(1, int(round(v * self.k * self.z)))

    def poly(self, pts, fill=None, ol=OUT, w=6):
        self._do("polygon", self.P(pts), fill=fill, outline=ol, width=self.w(w) if ol else 0)

    def ell(self, b, fill=None, ol=OUT, w=6):
        self._do("ellipse", self.B(b), fill=fill, outline=ol, width=self.w(w) if ol else 0)

    def circ(self, c, r, fill=None, ol=OUT, w=6):
        self.ell((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill, ol, w)

    def rect(self, b, fill=None, ol=OUT, w=6):
        self._do("rectangle", self.B(b), fill=fill, outline=ol, width=self.w(w) if ol else 0)

    def rrect(self, b, r, fill=None, ol=OUT, w=6):
        self._do("rounded_rectangle", self.B(b), radius=r * self.k * self.z, fill=fill, outline=ol,
                 width=self.w(w) if ol else 0)

    def line(self, pts, fill=OUT, w=6):
        r = w / 2
        if self._soft(fill):
            layer = Image.new("RGBA", self.im.size, TRANSP)
            dl = ImageDraw.Draw(layer)
        else:
            layer, dl = None, self._d
        dl.line(self.P(pts), fill=fill, width=self.w(w), joint="curve")
        for (x, y) in (pts[0], pts[-1]):
            dl.ellipse(self.B((x - r, y - r, x + r, y + r)), fill=fill)
        if layer is not None:
            self.im.alpha_composite(layer)

    def chord(self, b, a0, a1, fill=None, ol=OUT, w=6):
        self._do("chord", self.B(b), a0, a1, fill=fill, outline=ol, width=self.w(w) if ol else 0)

    def pie(self, b, a0, a1, fill=None, ol=OUT, w=6):
        self._do("pieslice", self.B(b), a0, a1, fill=fill, outline=ol, width=self.w(w) if ol else 0)

    def arc(self, b, a0, a1, fill=OUT, w=6):
        if self._soft(fill):
            self._layer_draw("arc", self.B(b), a0, a1, fill=fill, width=self.w(w))
        else:
            self._d.arc(self.B(b), a0, a1, fill=fill, width=self.w(w))

    def text(self, xy, s, size, fill=OUT, anchor="mm", stroke=0, stroke_fill=OUT):
        self.d.text((self.X(xy[0]), self.Y(xy[1])), s, font=font(int(size * self.k * self.z)),
                    fill=fill, anchor=anchor, stroke_width=int(stroke * self.k * self.z), stroke_fill=stroke_fill)

    def paste(self, spr, center, scale=1.0, angle=0.0, alpha=1.0):
        """Colle un sprite dessine en 2x (pivot au centre)."""
        place(self.im, spr, (spr.width / 2, spr.height / 2),
              (self.X(center[0]), self.Y(center[1])), scale * self.z, None, angle, alpha)


def fit_label(text, maxw, size):
    """Une ligne si possible (jusqu'a 70 % de la taille), sinon 2 lignes equilibrees."""
    words = text.split()
    for s in range(size, int(size * 0.7) - 1, -2):
        if font(s).getlength(text) <= maxw:
            return [text], s
    if len(words) > 1:
        splits = sorted(((max(font(size).getlength(" ".join(words[:i])), font(size).getlength(" ".join(words[i:]))), i)
                         for i in range(1, len(words))))
        i = splits[0][1]
        a, b = " ".join(words[:i]), " ".join(words[i:])
        for s in range(size, 9, -2):
            if max(font(s).getlength(a), font(s).getlength(b)) <= maxw:
                return [a, b], s
    for s in range(size, 9, -2):
        if font(s).getlength(text) <= maxw:
            return [text], s
    return [text], 10


def label(p, cx, cy, text, maxw, size=30, fill=OUT):
    lines, s = fit_label(text, maxw, size)
    if len(lines) == 1:
        p.text((cx, cy), lines[0], s, fill)
    else:
        p.text((cx, cy - s * 0.55), lines[0], s, fill)
        p.text((cx, cy + s * 0.55), lines[1], s, fill)


# ---------------------------------------------------------------- ingredients (sprites 2x, boite 240x240)
def _spr():
    im = Image.new("RGBA", (240 * K, 240 * K), TRANSP)
    return im, Pen(im)


def ing_box(p, lab, c, txt=OUT):
    p.rrect((52, 52, 188, 218), 14, c)
    p.rect((52, 52, 188, 76), shade(c, 0.82), w=6)
    p.rrect((66, 108, 174, 178), 12, WHITE, w=4)
    label(p, 120, 143, lab, 96, 30, txt)


def ing_bag(p, lab, c, dots=None):
    p.poly([(62, 64), (178, 64), (196, 214), (44, 214)], c)
    p.rect((58, 44, 182, 70), shade(c, 0.8))
    for i in range(7):
        x = 64 + i * 17
        p.line([(x, 46), (x + 8, 68)], shade(c, 0.6), 3)
    p.ell((66, 112, 174, 186), WHITE, w=4)
    label(p, 120, 149, lab, 88, 28)
    for (dx, dy, dc) in dots or []:
        p.circ((dx, dy), 9, col(dc), w=3)


def ing_jar(p, lab, fill, lid=CORAL, dots=None):
    p.rrect((56, 74, 184, 218), 26, fill)
    p.rrect((70, 86, 86, 200), 8, C(255, 255, 255, 110), ol=None)
    p.rrect((60, 44, 180, 80), 10, lid)
    p.rrect((60, 118, 180, 172), 6, WHITE, w=4)
    label(p, 120, 145, lab, 108, 28)
    for (dx, dy, dc) in dots or []:
        p.circ((dx, dy), 8, col(dc), w=3)


def ing_bottle(p, lab, c, liquid=None):
    p.rrect((84, 92, 156, 220), 22, liquid or c)
    p.rect((104, 40, 136, 96), liquid or c)
    p.rrect((100, 26, 140, 48), 6, CORAL)
    p.rect((84, 128, 156, 184), WHITE, w=4)
    label(p, 120, 156, lab, 62, 24)


def ing_carton(p, lab, c):
    p.poly([(68, 84), (120, 40), (172, 84)], WHITE)
    p.rect((68, 84, 172, 220), WHITE)
    p.rect((68, 120, 172, 190), c, w=4)
    p.rect((108, 30, 132, 46), shade(c, 0.85), w=4)
    label(p, 120, 155, lab, 92, 28, WHITE)


def ing_can(p, lab, c):
    p.rect((66, 70, 174, 210), c)
    p.ell((66, 56, 174, 84), STEEL)
    p.chord((66, 196, 174, 224), 0, 180, STEEL_D)
    p.rect((66, 110, 174, 170), WHITE, w=4)
    label(p, 120, 140, lab, 96, 26)


def ing_spice(p, lab, c):
    p.rrect((82, 100, 158, 216), 14, c)
    p.rrect((80, 72, 160, 104), 8, CORAL)
    p.rect((82, 134, 158, 184), WHITE, w=4)
    label(p, 120, 159, lab, 68, 22)


def ing_block(p, lab, c):
    p.poly([(36, 128), (176, 110), (206, 128), (66, 148)], shade(c, 1.12))
    p.poly([(36, 128), (66, 148), (66, 202), (36, 182)], shade(c, 0.85))
    p.poly([(66, 148), (206, 128), (206, 182), (66, 202)], c)
    label(p, 136, 166, lab, 118, 26)


def ing_pack(p, lab, meat):
    p.rrect((30, 116, 210, 206), 18, C(240, 240, 240))
    p.ell((50, 122, 190, 196), meat, w=5)
    for i in range(6):
        p.circ((70 + i * 20, 150 + (i % 2) * 18), 6, shade(meat, 0.85), ol=None)
    p.rrect((140, 90, 210, 130), 8, YELLOW, w=4)
    label(p, 175, 110, lab, 62, 20)


def ing_egg(p):
    for (cx, cy, s) in ((92, 140, 1.0), (148, 150, 1.0)):
        p.ell((cx - 44 * s, cy - 58 * s, cx + 44 * s, cy + 52 * s), C(255, 247, 232))
        p.ell((cx - 26, cy - 40, cx - 8, cy - 14), C(255, 255, 255, 200), ol=None)


def ing_banana(p, c=C(255, 214, 60)):
    outer = [(40 + i * 16, 90 + 70 * math.sin(math.pi * i / 10)) for i in range(11)]
    inner = [(40 + i * 16, 128 + 46 * math.sin(math.pi * i / 10)) for i in range(11)][::-1]
    p.poly(outer + inner, c)
    p.line([(36, 94), (42, 120)], C(120, 80, 40), 12)
    p.line([(200, 92), (206, 112)], C(120, 80, 40), 10)


def ing_strawberry(p):
    p.poly([(60, 96), (120, 80), (180, 96), (172, 150), (120, 214), (68, 150)], C(232, 48, 64))
    for (x, y) in ((96, 120), (130, 110), (150, 140), (110, 160), (130, 180), (88, 146)):
        p.ell((x - 4, y - 6, x + 4, y + 6), C(255, 230, 120), ol=None)
    p.poly([(80, 92), (100, 60), (120, 82), (140, 56), (160, 92), (120, 104)], C(70, 170, 70), w=5)


def ing_berries(p, c):
    for (x, y) in ((86, 150), (130, 140), (106, 106), (152, 104), (160, 168), (110, 186)):
        p.circ((x, y), 30, c)
        p.circ((x, y - 6), 7, shade(c, 0.6), ol=None)


def ing_round(p, c, leaf=C(70, 170, 70), r=74):
    p.circ((120, 140), r, c)
    p.ell((84, 96, 110, 120), C(255, 255, 255, 140), ol=None)
    p.poly([(120, 70), (150, 52), (140, 80)], leaf, w=5)


def ing_cherry_tomatoes(p):
    for (x, y) in ((88, 150), (150, 150), (120, 100)):
        p.circ((x, y), 44, C(230, 50, 40))
        p.poly([(x - 16, y - 40), (x, y - 52), (x + 16, y - 40), (x, y - 34)], C(70, 160, 70), w=4)


def ing_onion(p):
    p.poly([(120, 40), (132, 70), (186, 120), (180, 180), (120, 214), (60, 180), (54, 120), (108, 70)],
           C(232, 196, 120))
    p.line([(120, 74), (100, 200)], C(190, 150, 80), 4)
    p.line([(120, 74), (140, 200)], C(190, 150, 80), 4)


def ing_garlic(p):
    p.poly([(120, 46), (128, 80), (180, 120), (176, 182), (120, 210), (64, 182), (60, 120), (112, 80)],
           C(250, 244, 230))
    for x in (96, 120, 144):
        p.line([(120, 84), (x, 200)], C(214, 204, 190), 4)


def ing_avocado(p):
    p.poly([(120, 40), (160, 70), (190, 150), (160, 214), (80, 214), (50, 150), (80, 70)], C(60, 120, 50))
    p.poly([(120, 58), (150, 82), (174, 150), (150, 200), (90, 200), (66, 150), (90, 82)], C(206, 230, 120), ol=None)
    p.circ((120, 150), 32, C(140, 90, 50))


def ing_potato(p):
    p.ell((40, 80, 200, 200), C(200, 150, 90))
    for (x, y) in ((80, 120), (140, 110), (160, 160), (100, 170)):
        p.circ((x, y), 6, C(150, 105, 60), ol=None)


def ing_carrot(p):
    p.poly([(60, 70), (110, 60), (196, 200), (180, 206)], C(255, 140, 40))
    p.poly([(60, 70), (40, 40), (70, 56), (78, 30), (92, 58), (110, 60)], C(80, 170, 70), w=5)


def ing_leaves(p, c):
    for (x, y, a) in ((90, 140, -30), (150, 130, 30), (120, 100, 0)):
        pts = []
        for i in range(13):
            t = i / 12 * 2 * math.pi
            px, py = 30 * math.sin(t), 56 * math.cos(t)
            ar = math.radians(a)
            pts.append((x + px * math.cos(ar) - py * math.sin(ar), y + px * math.sin(ar) + py * math.cos(ar)))
        p.poly(pts, c, w=5)


def ing_chicken(p):
    p.poly([(40, 150), (70, 100), (140, 86), (196, 110), (200, 160), (150, 196), (80, 196)], C(250, 196, 186))
    p.line([(80, 130), (160, 120)], C(230, 160, 150), 5)


def ing_bread(p):
    p.poly([(50, 210), (50, 110), (60, 70), (100, 52), (140, 52), (180, 70), (190, 110), (190, 210)],
           C(196, 128, 64))
    p.poly([(64, 198), (64, 112), (72, 82), (104, 66), (136, 66), (168, 82), (176, 112), (176, 198)],
           C(250, 226, 170), ol=None)


def ing_tortilla(p):
    p.circ((120, 140), 84, C(244, 214, 150))
    for (x, y) in ((90, 110), (150, 120), (110, 170), (160, 170), (80, 150)):
        p.circ((x, y), 7, C(214, 170, 100), ol=None)


def ing_balls(p, c, n=5):
    pos = [(84, 160), (130, 164), (176, 156), (106, 116), (152, 112)][:n]
    for (x, y) in pos:
        p.circ((x, y), 32, c)
        p.circ((x - 10, y - 10), 8, C(255, 255, 255, 160), ol=None)


def ing_oreo(p):
    for i, y in enumerate((170, 120)):
        p.ell((48, y - 30, 192, y + 30), C(40, 30, 30))
        p.ell((52, y - 34, 188, y + 6), C(60, 46, 44), w=4)
    p.rect((54, 142, 186, 152), WHITE, ol=None)


def ing_candy_cane(p):
    pts = [(150, 210), (150, 90)]
    p.line(pts, CORAL, 26)
    p.arc((90, 50, 150, 130), 180, 360, CORAL, 26)
    p.line([(92, 92), (92, 116)], CORAL, 26)
    for y in range(100, 210, 26):
        p.line([(138, y + 10), (162, y)], WHITE, 8)


def ing_marshmallow(p):
    for (x, y) in ((86, 150), (148, 156), (118, 104)):
        p.rrect((x - 34, y - 30, x + 34, y + 30), 14, C(255, 250, 250))
        p.ell((x - 34, y - 34, x + 34, y - 14), C(255, 255, 255), w=4)


def ing_bar(p, c):
    p.rrect((42, 70, 198, 200), 10, c)
    for i in range(1, 4):
        p.line([(42 + i * 39, 74), (42 + i * 39, 196)], shade(c, 0.75), 4)
    p.line([(46, 135), (194, 135)], shade(c, 0.75), 4)
    p.poly([(42, 150), (198, 120), (198, 200), (42, 200)], C(200, 40, 50))
    label(p, 120, 176, "CHOCO", 120, 24, WHITE)


def ing_slices(p, c):
    for (x, y) in ((86, 150), (150, 150), (118, 100)):
        p.circ((x, y), 42, c)
        for (dx, dy) in ((-12, -10), (14, 6), (-4, 16)):
            p.circ((x + dx, y + dy), 5, shade(c, 0.7), ol=None)


def ing_citrus(p, c):
    p.circ((120, 140), 78, c)
    p.circ((120, 140), 62, shade(c, 1.15), w=4)
    for i in range(8):
        a = i * math.pi / 4
        p.line([(120, 140), (120 + 56 * math.cos(a), 140 + 56 * math.sin(a))], shade(c, 0.85), 4)


def ing_celery(p):
    for i, x in enumerate((90, 120, 150)):
        p.rrect((x - 14, 70 + i * 6, x + 14, 214), 12, C(150, 210, 110))
    p.poly([(70, 76), (120, 30), (170, 76)], C(90, 180, 80), w=5)


ITEMS = {
    "flour": ("bag", "FLOUR", (250, 250, 248), (245, 240, 230)),
    "sugar": ("bag", "SUGAR", (130, 190, 240), (255, 255, 255)),
    "brown_sugar": ("bag", "BROWN SUGAR", (200, 140, 80), (176, 110, 60)),
    "powdered_sugar": ("bag", "POWDERED SUGAR", (255, 190, 210), (255, 255, 255)),
    "cereal": ("box", "RICE CEREAL", (255, 190, 50), (240, 210, 150)),
    "crackers": ("box", "CRACKERS", (230, 60, 60), (230, 196, 130)),
    "pancake_mix": ("box", "PANCAKE MIX", (255, 170, 60), (245, 220, 170)),
    "brownie_mix": ("box", "BROWNIE MIX", (110, 60, 40), (90, 50, 35)),
    "baking_soda": ("box", "BAKING SODA", (255, 150, 40), (250, 250, 250)),
    "pasta": ("box", "PASTA", (40, 110, 200), (250, 220, 130)),
    "noodles": ("bag", "NOODLES", (250, 220, 120), (250, 220, 130)),
    "rice": ("bag", "RICE", (240, 240, 235), (250, 250, 245)),
    "oats": ("jar", "OATS", (226, 196, 140), (230, 200, 150)),
    "honey": ("jar", "HONEY", (255, 176, 30), (255, 180, 40)),
    "peanut_butter": ("jar", "PEANUT BUTTER", (200, 140, 70), (190, 130, 70)),
    "choco_spread": ("jar", "CHOCO SPREAD", (110, 60, 40), (100, 55, 35)),
    "pizza_sauce": ("jar", "PIZZA SAUCE", (210, 50, 40), (210, 60, 45)),
    "sprinkles": ("jar", "SPRINKLES", (255, 255, 255), (255, 120, 160)),
    "molasses": ("jar", "MOLASSES", (90, 40, 20), (80, 40, 20)),
    "milk": ("carton", "MILK", (60, 140, 230), (250, 250, 255)),
    "heavy_cream": ("carton", "CREAM", (120, 170, 230), (255, 252, 245)),
    "broth": ("carton", "BROTH", (230, 150, 60), (230, 190, 120)),
    "orange_juice": ("carton", "ORANGE JUICE", (255, 150, 30), (255, 170, 40)),
    "oil": ("bottle", "OIL", (230, 210, 80), (240, 210, 70)),
    "soy_sauce": ("bottle", "SOY SAUCE", (60, 40, 30), (70, 40, 25)),
    "vanilla": ("bottle", "VANILLA", (120, 70, 40), (120, 70, 40)),
    "food_color": ("bottle", "GREEN COLOR", (60, 170, 70), (50, 170, 70)),
    "balsamic": ("bottle", "BALSAMIC", (60, 30, 30), (60, 30, 30)),
    "cranberry_juice": ("bottle", "CRANBERRY JUICE", (200, 30, 60), (200, 30, 60)),
    "soda": ("bottle", "LEMON SODA", (120, 210, 120), (220, 250, 220)),
    "condensed_milk": ("can", "CONDENSED MILK", (60, 120, 200), (250, 240, 210)),
    "canned_tomatoes": ("can", "TOMATOES", (220, 50, 40), (220, 60, 40)),
    "beans": ("can", "BEANS", (150, 60, 50), (140, 60, 50)),
    "biscuits": ("can", "BISCUIT DOUGH", (40, 90, 180), (245, 225, 180)),
    "cocoa": ("can", "COCOA", (110, 60, 40), (110, 60, 40)),
    "cinnamon": ("spice", "CINNAMON", (160, 90, 40), (170, 100, 50)),
    "ginger": ("spice", "GINGER", (210, 160, 80), (210, 170, 90)),
    "chili_powder": ("spice", "CHILI", (200, 60, 30), (200, 70, 40)),
    "paprika": ("spice", "PAPRIKA", (220, 70, 40), (220, 80, 40)),
    "salt": ("spice", "SALT", (240, 240, 240), (250, 250, 250)),
    "baking_powder": ("spice", "BAKING POWDER", (240, 240, 240), (250, 250, 250)),
    "butter": ("block", "BUTTER", (255, 222, 110), (255, 226, 120)),
    "cream_cheese": ("block", "CREAM CHEESE", (250, 250, 245), (252, 250, 240)),
    "cheese": ("block", "CHEDDAR", (255, 176, 40), (255, 190, 60)),
    "parmesan": ("block", "PARMESAN", (250, 230, 170), (250, 235, 180)),
    "ground_beef": ("pack", "BEEF", (190, 70, 70), (150, 80, 60)),
    "chicken": ("chicken", None, None, (250, 220, 200)),
    "egg": ("egg", None, None, (255, 214, 90)),
    "banana": ("banana", None, None, (250, 230, 160)),
    "strawberry": ("strawberry", None, None, (240, 80, 100)),
    "blueberries": ("berries", None, (70, 90, 200), (90, 90, 190)),
    "cranberries": ("berries", None, (200, 30, 50), (200, 40, 60)),
    "cherry_tomatoes": ("cherry_tomatoes", None, None, (230, 60, 50)),
    "onion": ("onion", None, None, (240, 220, 170)),
    "garlic": ("garlic", None, None, (250, 245, 230)),
    "avocado": ("avocado", None, None, (170, 210, 100)),
    "potato": ("potato", None, None, (240, 220, 160)),
    "carrot": ("carrot", None, None, (255, 150, 50)),
    "celery": ("celery", None, None, (150, 210, 110)),
    "spinach": ("leaves", None, (60, 150, 60), (60, 150, 60)),
    "basil": ("leaves", None, (70, 170, 70), (70, 170, 70)),
    "bread": ("bread", None, None, (240, 210, 150)),
    "tortilla": ("tortilla", None, None, (244, 214, 150)),
    "mozzarella": ("balls", None, (252, 250, 240), (252, 250, 240)),
    "oreos": ("oreo", None, None, (50, 40, 40)),
    "candy_canes": ("candy_cane", None, None, (240, 80, 80)),
    "marshmallows": ("marshmallow", None, None, (255, 250, 250)),
    "chocolate": ("bar", None, (110, 60, 40), (110, 60, 40)),
    "white_chocolate": ("bar", None, (250, 240, 220), (250, 240, 220)),
    "chocolate_chips": ("bag", "CHOCO CHIPS", (110, 60, 40), (110, 60, 40)),
    "mms": ("bag", "CANDIES", (255, 210, 60), (230, 60, 60)),
    "pepperoni": ("slices", None, (200, 50, 40), (200, 60, 40)),
    "yogurt": ("jar", "YOGURT", (250, 250, 250), (250, 250, 250)),
    "peas_carrots": ("bag", "PEAS & CARROTS", (60, 170, 70), (120, 180, 80)),
    "lime": ("citrus", None, (110, 200, 60), (170, 220, 120)),
    "orange": ("citrus", None, (255, 160, 40), (255, 170, 60)),
    "cherries": ("berries", None, (190, 20, 40), (190, 20, 40)),
    "graham": ("box", "GRAHAM CRACKERS", (60, 120, 200), (210, 160, 100)),
}
DOTS = {"sprinkles": [(84, 196, (230, 50, 60)), (120, 204, (60, 170, 70)), (156, 196, (255, 210, 60))],
        "mms": [(80, 92, (230, 50, 60)), (120, 92, (60, 170, 70)), (160, 92, (60, 120, 220))]}


@lru_cache(maxsize=None)
def ing_sprite(name):
    kind, lab, c, _ = ITEMS[name]
    im, p = _spr()
    c = col(c) if c else None
    if kind == "box":
        ing_box(p, lab, c, WHITE if sum(c[:3]) < 400 else OUT)
    elif kind == "bag":
        ing_bag(p, lab, c, DOTS.get(name))
    elif kind == "jar":
        ing_jar(p, lab, col(ITEMS[name][3]), dots=DOTS.get(name))
    elif kind == "bottle":
        ing_bottle(p, lab, c)
    elif kind == "carton":
        ing_carton(p, lab, c)
    elif kind == "can":
        ing_can(p, lab, c)
    elif kind == "spice":
        ing_spice(p, lab, c)
    elif kind == "block":
        ing_block(p, lab, c)
    elif kind == "pack":
        ing_pack(p, lab, c)
    elif kind == "berries":
        ing_berries(p, c)
    elif kind == "leaves":
        ing_leaves(p, c)
    elif kind == "balls":
        ing_balls(p, c)
    elif kind == "bar":
        ing_bar(p, c)
    elif kind == "slices":
        ing_slices(p, c)
    elif kind == "citrus":
        ing_citrus(p, c)
    else:
        {"chicken": ing_chicken, "egg": ing_egg, "banana": ing_banana, "strawberry": ing_strawberry,
         "cherry_tomatoes": ing_cherry_tomatoes, "onion": ing_onion, "garlic": ing_garlic,
         "avocado": ing_avocado, "potato": ing_potato, "carrot": ing_carrot, "celery": ing_celery,
         "bread": ing_bread, "tortilla": ing_tortilla, "oreo": ing_oreo, "candy_cane": ing_candy_cane,
         "marshmallow": ing_marshmallow}[kind](p)
    return im


def blob_color(name):
    return col(ITEMS[name][3])


# ---------------------------------------------------------------- decor
@lru_cache(maxsize=None)
def kitchen_bg(k=1):
    """Mur carrele + comptoir en bois, a l'echelle k (1 ou 2)."""
    im = Image.new("RGB", (W * k, H * k), WALL[:3])
    p = Pen(im, k)
    for y in range(0, COUNTER, 90):
        off = 0 if (y // 90) % 2 == 0 else 90
        p.line([(0, y), (W, y)], TILE, 4)
        for x in range(-off, W, 180):
            p.line([(x, y), (x, y + 90)], TILE, 4)
    p.rect((0, COUNTER - 6, W, COUNTER + 28), WOOD_L, ol=None)
    p.rect((0, COUNTER + 28, W, H), WOOD, ol=None)
    for y in range(COUNTER + 80, H, 70):
        p.line([(0, y), (W, y)], WOOD_D, 5)
    p.line([(0, COUNTER - 6), (W, COUNTER - 6)], OUT, 6)
    p.line([(0, COUNTER + 28), (W, COUNTER + 28)], WOOD_D, 6)
    return im


@lru_cache(maxsize=None)
def stage_bg():
    return kitchen_bg(K).crop((0, STAGE_Y0 * K, W * K, (STAGE_Y0 + STAGE_H) * K))


def new_stage(z=1.0):
    im = stage_bg().copy()
    return im, Pen(im, K, 0, STAGE_Y0, z)


# ---------------------------------------------------------------- ustensiles et appareils
def shadow(p, cx, y, rx):
    p.ell((cx - rx, y - 14, cx + rx, y + 14), C(120, 80, 50, 70), ol=None)


def bowl(p, cx=CX, base=1360, r=230, fill=None, level=1.0, bowl_c=C(120, 200, 230), blobs=None, swirl=0.0):
    rim = base - r * 0.86
    shadow(p, cx, base, r * 0.8)
    p.chord((cx - r, rim - r * 0.9, cx + r, rim + r * 0.9), 0, 180, bowl_c)
    p.ell((cx - r, rim - r * 0.2, cx + r, rim + r * 0.2), shade(bowl_c, 0.8))
    if fill and level > 0:
        ir = r * 0.9
        h = r * 0.17
        y = rim + (1 - level) * r * 0.25
        p.ell((cx - ir, y - h, cx + ir, y + h), fill, w=4)
        for (bx, by, br, bc) in blobs or []:
            p.circ((cx + bx * ir, y + by * h), br, bc, ol=None)
        if swirl > 0:
            for i in range(3):
                a0 = (swirl * 360 + i * 120) % 360
                p.arc((cx - ir * (0.3 + i * 0.2), y - h * (0.3 + i * 0.2), cx + ir * (0.3 + i * 0.2),
                       y + h * (0.3 + i * 0.2)), a0, a0 + 100, shade(fill, 0.8), 5)
    p.arc((cx - r, rim - r * 0.2, cx + r, rim + r * 0.2), 0, 180, OUT, 6)
    return rim


def whisk(p, x, y, ang):
    a = math.radians(ang)
    hx, hy = x + 170 * math.sin(a), y - 170 * math.cos(a)
    p.line([(x + 40 * math.sin(a), y - 40 * math.cos(a)), (hx, hy)], C(90, 90, 100), 18)
    for d in (-26, -9, 9, 26):
        p.ell((x - abs(d) - 16 + d * 0.4, y - 60, x + abs(d) + 16 + d * 0.4, y + 20), None, STEEL_D, 5)


def spoon(p, x, y, ang, c=C(200, 150, 100)):
    a = math.radians(ang)
    hx, hy = x + 220 * math.sin(a), y - 220 * math.cos(a)
    p.line([(x, y), (hx, hy)], c, 18)
    p.ell((x - 28, y - 18, x + 28, y + 30), c)


def pan(p, cx=CX, y=1250, r=250, flame=1.0, t=0):
    if flame > 0:
        for i in range(7):
            fx = cx - 150 + i * 50
            fh = (36 + 16 * math.sin(t * 0.7 + i * 1.7)) * flame
            p.poly([(fx - 16, y + 92), (fx, y + 92 - fh), (fx + 16, y + 92)], C(70, 130, 255), ol=None)
            p.poly([(fx - 8, y + 92), (fx, y + 92 - fh * 0.55), (fx + 8, y + 92)], C(255, 190, 60), ol=None)
    p.rect((cx - 210, y + 92, cx + 210, y + 116), C(60, 60, 70))
    p.rrect((cx + r - 20, y - 14, cx + r + 200, y + 14), 12, C(50, 50, 56))
    p.ell((cx - r, y - r * 0.32, cx + r, y + r * 0.32 + 40), C(56, 56, 64))
    p.ell((cx - r + 22, y - r * 0.32 + 8, cx + r - 22, y + r * 0.32 + 12), C(84, 84, 96), w=4)
    return y


def pot(p, cx=CX, base=1360, r=210, h=230, fill=None, level=0.8, bubbles=0.0, t=0):
    shadow(p, cx, base, r)
    top = base - h
    p.rrect((cx - r, top, cx + r, base), 30, C(200, 60, 60))
    p.rrect((cx - r - 46, top + 40, cx - r + 6, top + 74), 14, C(50, 50, 56))
    p.rrect((cx + r - 6, top + 40, cx + r + 46, top + 74), 14, C(50, 50, 56))
    p.ell((cx - r, top - 34, cx + r, top + 34), C(170, 40, 40))
    if fill:
        p.ell((cx - r + 18, top - 24, cx + r - 18, top + 24), fill, w=4)
        rng = random.Random(7)
        for i in range(int(14 * bubbles)):
            ph = (t * 0.08 + rng.random()) % 1.0
            bx = cx + (rng.random() - 0.5) * (r * 1.5)
            by = top + (rng.random() - 0.5) * 30
            p.circ((bx, by), 6 + 10 * ph, shade(fill, 1.15), ol=shade(fill, 0.8), w=3)
    return top


def steam(p, cx, y, t, n=4, spread=200, c=C(255, 255, 255, 120)):
    for i in range(n):
        ph = (t * 0.03 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * spread / max(1, n - 1) + 18 * math.sin(t * 0.15 + i)
        p.circ((x, y - ph * 220), 18 + 30 * ph, (c[0], c[1], c[2], int(c[3] * (1 - ph))), ol=None)


def tray(p, cx=CX, base=1350, w=360, fill_c=C(170, 176, 186)):
    shadow(p, cx, base + 4, w * 0.95)
    p.poly([(cx - w, base), (cx - w + 70, base - 110), (cx + w - 70, base - 110), (cx + w, base)], fill_c)
    p.poly([(cx - w + 22, base - 12), (cx - w + 84, base - 98), (cx + w - 84, base - 98), (cx + w - 22, base - 12)],
           shade(fill_c, 1.08), w=4)
    return base - 55


def tray_slots(cx=CX, base=1350, n=6, cols=3):
    rows = (n + cols - 1) // cols
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        y = base - 82 + r * (60 / max(1, rows - 1) if rows > 1 else 0) - (0 if rows > 1 else 20)
        span = 420 - (rows - 1 - r) * 60
        x = cx - span / 2 + c * span / max(1, cols - 1)
        out.append((x, y))
    return out


def loaf_pan(p, cx=CX, base=1350, fill=None, level=0.0, dome=0.0):
    shadow(p, cx, base, 240)
    p.poly([(cx - 230, base - 190), (cx + 230, base - 190), (cx + 200, base), (cx - 200, base)], STEEL)
    if fill and level > 0:
        top = base - 190 * level
        if dome > 0:
            p.chord((cx - 220, top - 80 * dome, cx + 220, top + 80 * dome), 180, 360, fill, w=5)
        p.poly([(cx - 220 + 30 * (1 - level), top), (cx + 220 - 30 * (1 - level), top), (cx + 200, base - 8),
                (cx - 200, base - 8)], fill, ol=None)
    p.poly([(cx - 230, base - 190), (cx + 230, base - 190), (cx + 200, base), (cx - 200, base)], None)
    p.line([(cx - 246, base - 190), (cx + 246, base - 190)], STEEL_D, 14)


def mug(p, cx=CX, base=1360, fill=None, level=0.0, mug_c=C(255, 110, 140), dome=0.0, top_c=None):
    shadow(p, cx, base, 150)
    p.ell((cx + 80, base - 190, cx + 210, base - 70), None, OUT, 30)
    p.ell((cx + 80, base - 190, cx + 210, base - 70), None, mug_c, 18)
    p.rrect((cx - 140, base - 260, cx + 140, base), 36, mug_c)
    p.ell((cx - 140, base - 290, cx + 140, base - 230), shade(mug_c, 0.75))
    if fill and level > 0:
        y = base - 260 + (1 - level) * 120
        if dome > 0:
            p.chord((cx - 132, y - 110 * dome, cx + 132, y + 110 * dome), 180, 360, fill)
        else:
            p.ell((cx - 124, y - 22, cx + 124, y + 22), fill, w=4)
        if top_c:
            p.ell((cx - 90, y - 70 * dome - 20, cx + 90, y - 70 * dome + 14), top_c, ol=None)


def glass(p, cx=CX, base=1360, h=380, fill=None, level=0.0, layers=None, ice=False, straw=None):
    top = base - h
    shadow(p, cx, base, 130)
    poly = [(cx - 130, top), (cx + 130, top), (cx + 100, base), (cx - 100, base)]
    if layers:
        acc = 0.0
        for (lc, amount) in layers:
            if amount <= 0:
                continue
            y1 = base - acc * h
            y0 = base - (acc + amount) * h
            f0, f1 = 1 - (base - y0) / h, 1 - (base - y1) / h
            p.poly([(cx - 100 - 30 * (1 - f0) + 8, y0), (cx + 100 + 30 * (1 - f0) - 8, y0),
                    (cx + 100 + 30 * (1 - f1) - 8, y1 - 6), (cx - 100 - 30 * (1 - f1) + 8, y1 - 6)], lc, ol=None)
            acc += amount
    elif fill and level > 0:
        y0 = base - level * h * 0.92
        f0 = 1 - (base - y0) / h
        p.poly([(cx - 100 - 30 * (1 - f0) + 8, y0), (cx + 100 + 30 * (1 - f0) - 8, y0), (cx + 92, base - 6),
                (cx - 92, base - 6)], fill, ol=None)
        if ice:
            for (ix, iy) in ((-50, 40), (30, 70), (-10, 120)):
                yy = y0 + iy
                if yy < base - 30:
                    p.rrect((cx + ix - 34, yy - 30, cx + ix + 34, yy + 30), 10, C(230, 248, 255, 200), w=4)
    if straw:
        p.line([(cx + 40, base - 60), (cx + 110, top - 120)], straw, 20)
    p.poly(poly, C(220, 240, 255, 60))
    p.line([(cx - 92, top + 30), (cx - 74, base - 30)], C(255, 255, 255, 150), 10)


def blender(p, cx=CX, base=1360, fill=None, level=0.0, spin=0.0, t=0):
    shadow(p, cx, base, 180)
    p.rrect((cx - 160, base - 110, cx + 160, base), 24, C(60, 60, 70))
    p.circ((cx, base - 55), 22, C(240, 90, 90))
    top = base - 520
    jar = [(cx - 150, top), (cx + 150, top), (cx + 110, base - 110), (cx - 110, base - 110)]
    if fill and level > 0:
        y0 = base - 110 - level * 380
        f0 = (y0 - top) / 410
        p.poly([(cx - 150 + 40 * f0 + 8, y0), (cx + 150 - 40 * f0 - 8, y0), (cx + 104, base - 116),
                (cx - 104, base - 116)], fill, ol=None)
        if spin > 0:
            for i in range(3):
                yy = y0 + 40 + i * 90
                if yy < base - 130:
                    ph = t * 0.6 + i
                    p.arc((cx - 90, yy - 20, cx + 90, yy + 20), (ph * 80) % 360, (ph * 80) % 360 + 140,
                          shade(fill, 0.8), 6)
    p.poly(jar, C(220, 240, 255, 60))
    p.rrect((cx - 162, top - 40, cx + 162, top + 6), 12, C(60, 60, 70))
    p.line([(cx - 120, top + 40), (cx - 96, base - 140)], C(255, 255, 255, 140), 10)


def appliance_timer(p, x, y, text, color=C(80, 255, 160)):
    p.rrect((x - 110, y - 40, x + 110, y + 40), 12, C(20, 26, 30))
    p.text((x, y + 2), text, 46, color)


def oven(p, cx=CX, base=1360, glow=0.0, timer="20:00", inner=None, t=0):
    x0, x1, top = cx - 330, cx + 330, base - 560
    p.rrect((x0, top, x1, base), 30, C(236, 238, 242))
    p.rect((x0, top, x1, top + 110), C(60, 64, 72))
    for i, kx in enumerate((x0 + 70, x0 + 160, x1 - 160, x1 - 70)):
        p.circ((kx, top + 55), 28, C(200, 204, 210))
        p.line([(kx, top + 55), (kx + 16 * math.cos(i + t * 0.0), top + 40)], OUT, 6)
    appliance_timer(p, cx, top + 55, timer)
    p.rrect((x0 + 60, top + 150, x1 - 60, top + 190), 14, C(170, 176, 186))
    win = (x0 + 80, top + 230, x1 - 80, base - 60)
    g = clamp(glow)
    p.rrect(win, 24, mixc(C(40, 30, 30), C(255, 150, 60), g * (0.75 + 0.25 * math.sin(t * 0.4))))
    if inner:
        inner(p, cx, base - 120)
    p.rrect(win, 24, C(255, 255, 255, 30))
    p.line([(win[0] + 40, win[1] + 30), (win[0] + 120, win[1] + 30)], C(255, 255, 255, 120), 10)


def microwave(p, cx=CX, base=1360, timer="1:00", glow=0.0, inner=None, t=0):
    x0, x1, top = cx - 340, cx + 340, base - 400
    shadow(p, cx, base, 320)
    p.rrect((x0, top, x1, base), 28, C(236, 238, 242))
    win = (x0 + 40, top + 40, x1 - 210, base - 40)
    p.rrect(win, 18, mixc(C(40, 40, 48), C(255, 230, 140), glow * 0.8))
    if inner:
        inner(p, (win[0] + win[2]) / 2, win[3] - 30)
    p.rrect(win, 18, C(255, 255, 255, 30))
    appliance_timer(p, x1 - 105, top + 90, timer)
    for r in range(3):
        for c in range(3):
            p.rrect((x1 - 170 + c * 44, top + 170 + r * 50, x1 - 136 + c * 44, top + 202 + r * 50), 6, C(200, 204, 210),
                    w=4)


def fridge(p, cx=CX, base=1360, t=0, timer="2 HRS"):
    x0, x1, top = cx - 230, cx + 230, base - 600
    shadow(p, cx, base, 260)
    p.rrect((x0, top, x1, base), 36, C(170, 220, 240))
    p.line([(x0, top + 260), (x1, top + 260)], OUT, 6)
    p.rrect((x1 - 70, top + 60, x1 - 46, top + 200), 10, C(240, 240, 245))
    p.rrect((x1 - 70, top + 300, x1 - 46, top + 520), 10, C(240, 240, 245))
    appliance_timer(p, cx - 40, top + 130, timer, C(140, 220, 255))
    rng = random.Random(3)
    for i in range(16):
        ph = (t * 0.012 + rng.random()) % 1.0
        x = x0 - 60 + rng.random() * (x1 - x0 + 120)
        y = top + ph * (base - top)
        r = 10 + rng.random() * 10
        for a in range(3):
            ang = math.radians(a * 60 + t * 3)
            p.line([(x - r * math.cos(ang), y - r * math.sin(ang)), (x + r * math.cos(ang), y + r * math.sin(ang))],
                   C(255, 255, 255, 220), 4)


def plate(p, cx=CX, base=1360, s=1.0):
    shadow(p, cx, base, 280 * s)
    p.ell((cx - 280 * s, base - 120 * s, cx + 280 * s, base), PLATE)
    p.ell((cx - 220 * s, base - 104 * s, cx + 220 * s, base - 22 * s), PLATE_R, w=4)
    return base - 62 * s


def sparkles(p, t, n=6, cx=CX, cy=1060, rx=360, ry=260, c=YELLOW):
    rng = random.Random(11)
    for i in range(n):
        ph = (t * 0.05 + rng.random()) % 1.0
        x, y = cx + (rng.random() - 0.5) * 2 * rx, cy + (rng.random() - 0.5) * 2 * ry
        s = math.sin(ph * math.pi)
        if s > 0.05:
            p.poly(star_pts(x, y, 30 * s, rot=t * 4, inner=0.4), c, w=4)


# ---------------------------------------------------------------- plats finis
def _dots(p, cx, cy, rx, ry, cols, n, seed=1, r=8):
    rng = random.Random(seed)
    for i in range(n):
        a = rng.random() * 2 * math.pi
        d = math.sqrt(rng.random())
        p.circ((cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d), r, col(cols[i % len(cols)]), ol=None)


def dish(p, d, cx=CX, base=1360, s=1.0, t=0, partial=1.0):
    """Dessine le plat fini. partial < 1 cache les garnitures (pour l'etape 'top')."""
    kind = d["type"]
    c1 = col(d.get("color", (230, 170, 90)))
    c2 = col(d.get("color2", (255, 255, 255)))
    tops = d.get("toppings", [])
    ntop = int(len(tops) and 18 * partial)
    if kind in ("pancakes", "tree"):
        y = plate(p, cx, base, s)
        widths = [330, 300, 280, 260] if kind == "pancakes" else [330, 260, 190, 120, 60]
        for i, wd in enumerate(widths):
            wd *= s
            yy = y - 10 * s - i * 44 * s
            p.ell((cx - wd / 2, yy - 18 * s, cx + wd / 2, yy + 34 * s), shade(c1, 0.8))
            p.ell((cx - wd / 2, yy - 30 * s, cx + wd / 2, yy + 22 * s), c1, w=5)
        ytop = y - 10 * s - (len(widths) - 1) * 44 * s
        if kind == "tree":
            p.poly(star_pts(cx, ytop - 60 * s, 46 * s, inner=0.45), GOLD, w=5)
            for i in range(ntop):
                lvl = i % (len(widths) - 1)
                wd = widths[lvl] * s * 0.4
                p.circ((cx - wd + (i * 37 % 100) / 100 * 2 * wd, y - 20 * s - lvl * 44 * s), 9 * s,
                       col(tops[i % len(tops)]), ol=None)
        else:
            p.poly([(cx - 110 * s, ytop - 20 * s), (cx + 120 * s, ytop - 26 * s), (cx + 150 * s, ytop + 40 * s),
                    (cx + 130 * s, ytop + 90 * s), (cx + 100 * s, ytop + 30 * s), (cx - 90 * s, ytop + 20 * s)],
                   c2 if partial > 0.5 else None, ol=None)
            p.rrect((cx - 34 * s, ytop - 46 * s, cx + 34 * s, ytop - 8 * s), 8, C(255, 236, 140))
            for i in range(min(ntop, 6)):
                p.circ((cx - 90 * s + i * 36 * s, ytop - 12 * s + (i % 2) * 14 * s), 16 * s, col(tops[i % len(tops)]))
    elif kind == "cookies":
        y = plate(p, cx, base, s)
        style = d.get("style", "chips")
        for i, (dx, dy) in enumerate(((-150, 0), (0, 14), (150, 0), (-76, -60), (76, -60))):
            x0, y0 = cx + dx * s, y + dy * s - 20 * s
            p.ell((x0 - 92 * s, y0 - 48 * s, x0 + 92 * s, y0 + 48 * s), c1)
            if style == "criss":
                for k in (-1, 1):
                    p.line([(x0 - 50 * s, y0 + k * 12 * s), (x0 + 50 * s, y0 - k * 12 * s)], shade(c1, 0.75), 5)
            if tops and partial > 0:
                _dots(p, x0, y0, 60 * s, 26 * s, tops, int(8 * partial), seed=i, r=7 * s)
    elif kind == "bark":
        y = plate(p, cx, base, s)
        pieces = [[(-230, 0), (-90, -40), (-40, 30), (-180, 50)], [(-60, -50), (90, -70), (120, 10), (-20, 30)],
                  [(110, -40), (240, -10), (200, 50), (90, 30)], [(-120, -110), (40, -120), (10, -60), (-100, -50)]]
        for i, pc in enumerate(pieces):
            pts = [(cx + x * s, y + yy * s - 20 * s) for (x, yy) in pc]
            p.poly(pts, c1)
            if d.get("color2"):
                p.line([pts[0], ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)], c2, 10)
            if tops and partial > 0:
                mx = sum(q[0] for q in pts) / 4
                my = sum(q[1] for q in pts) / 4
                _dots(p, mx, my, 50 * s, 16 * s, tops, int(6 * partial), seed=i, r=8 * s)
    elif kind == "bars":
        y = plate(p, cx, base, s)
        for r_ in range(2):
            for c_ in range(3):
                x0 = cx + (c_ - 1) * 150 * s
                y0 = y - 30 * s - (1 - r_) * 70 * s
                p.poly([(x0 - 64 * s, y0 - 30 * s), (x0 + 64 * s, y0 - 30 * s), (x0 + 74 * s, y0 + 10 * s),
                        (x0 - 54 * s, y0 + 10 * s)], c2 if d.get("color2") else shade(c1, 1.1))
                p.rect((x0 - 54 * s, y0 + 10 * s, x0 + 74 * s, y0 + 50 * s), c1)
                if tops and partial > 0:
                    _dots(p, x0 + 6 * s, y0 - 10 * s, 50 * s, 12 * s, tops, int(4 * partial), seed=r_ * 3 + c_,
                          r=6 * s)
    elif kind == "bowl":
        bc = col(d.get("bowl", (250, 250, 250)))
        r = 250 * s
        rim = base - r * 0.86
        shadow(p, cx, base, r * 0.8)
        p.chord((cx - r, rim - r * 0.9, cx + r, rim + r * 0.9), 0, 180, bc)
        style = d.get("style", "soup")
        if style in ("soup", "chili"):
            p.ell((cx - r * 0.92, rim - r * 0.18, cx + r * 0.92, rim + r * 0.18), c1, w=5)
            if style == "soup" and d.get("color2"):
                p.arc((cx - 80 * s, rim - 24 * s, cx + 80 * s, rim + 24 * s), 20, 300, c2, 10)
        else:
            p.chord((cx - r * 0.92, rim - r * 0.5, cx + r * 0.92, rim + r * 0.3), 180, 360, c1, w=5)
            p.ell((cx - r * 0.92, rim - r * 0.16, cx + r * 0.92, rim + r * 0.16), c1, ol=None)
            if style in ("pasta", "mac"):
                rng = random.Random(4)
                for i in range(14):
                    x0 = cx + (rng.random() - 0.5) * r * 1.4
                    y0 = rim - rng.random() * r * 0.35
                    if style == "mac":
                        p.arc((x0 - 22 * s, y0 - 14 * s, x0 + 22 * s, y0 + 14 * s), 180, 360, shade(c1, 0.8), 6)
                    else:
                        p.arc((x0 - 50 * s, y0 - 16 * s, x0 + 50 * s, y0 + 16 * s), 200, 340, shade(c1, 0.85), 6)
            if style == "clusters":
                rng = random.Random(9)
                for i in range(18):
                    x0 = cx + (rng.random() - 0.5) * r * 1.4
                    y0 = rim - rng.random() * r * 0.38
                    p.circ((x0, y0), 22 * s, c1, ol=shade(c1, 0.85), w=4)
        if tops and partial > 0:
            _dots(p, cx, rim - 40 * s, r * 0.6, 40 * s, tops, int(16 * partial), seed=5, r=11 * s)
        p.arc((cx - r, rim - r * 0.2, cx + r, rim + r * 0.2), 0, 180, OUT, 6)
    elif kind == "glass":
        glass(p, cx, base, 400 * s, c1, 0.92, ice=True, straw=col(d.get("straw", (255, 90, 120))))
        if d.get("garnish"):
            g = col(d["garnish"])
            p.pie((cx - 190 * s, base - 470 * s, cx - 50 * s, base - 330 * s), 180, 360, g)
        if tops and partial > 0:
            _dots(p, cx, base - 330 * s, 70 * s, 20 * s, tops, int(5 * partial), seed=2, r=12 * s)
    elif kind == "parfait":
        layers = [(col(c), 0.88 / len(d["layers"])) for c in d["layers"]]
        glass(p, cx, base, 360 * s, layers=layers)
        if tops and partial > 0:
            _dots(p, cx, base - 330 * s, 90 * s, 22 * s, tops, int(8 * partial), seed=3, r=14 * s)
    elif kind == "mug_drink":
        mug(p, cx, base, c1, 0.95, mug_c=col(d.get("mug", (220, 50, 60))))
        if tops and partial > 0:
            for i in range(int(6 * partial)):
                x0 = cx - 80 + (i % 3) * 70
                y0 = base - 262 - (i // 3) * 26
                p.rrect((x0 - 26, y0 - 20, x0 + 26, y0 + 20), 10, col(tops[i % len(tops)]), w=4)
        steam(p, cx, base - 300, t, 3, 160)
    elif kind == "mug_cake":
        mug(p, cx, base, c1, 1.0, mug_c=col(d.get("mug", (90, 160, 220))), dome=1.0,
            top_c=c2 if (d.get("color2") and partial > 0.5) else None)
        if tops and partial > 0:
            _dots(p, cx, base - 330, 80, 16, tops, int(6 * partial), seed=8, r=10)
    elif kind == "balls":
        y = plate(p, cx, base, s)
        pos = [(-150, 0), (-50, 6), (50, 6), (150, 0), (-100, -70), (0, -66), (100, -70), (-50, -130), (50, -130)]
        for i, (dx, dy) in enumerate(pos):
            x0, y0 = cx + dx * s, y + dy * s - 30 * s
            p.circ((x0, y0), 50 * s, c1)
            p.circ((x0 - 16 * s, y0 - 16 * s), 12 * s, C(255, 255, 255, 140), ol=None)
            if tops and partial > 0:
                _dots(p, x0, y0, 30 * s, 30 * s, tops, int(4 * partial), seed=i, r=6 * s)
    elif kind == "bundt":
        y = plate(p, cx, base, s)
        p.chord((cx - 240 * s, y - 260 * s, cx + 240 * s, y + 60 * s), 180, 360, c1)
        p.rect((cx - 240 * s, y - 100 * s, cx + 240 * s, y + 0 * s), c1, ol=None)
        p.line([(cx - 240 * s, y - 100 * s), (cx - 240 * s, y)], OUT, 6)
        p.line([(cx + 240 * s, y - 100 * s), (cx + 240 * s, y)], OUT, 6)
        p.ell((cx - 60 * s, y - 240 * s, cx + 60 * s, y - 200 * s), shade(c1, 0.6))
        rng = random.Random(2)
        for i in range(9):
            x0 = cx - 210 * s + i * 52 * s
            p.circ((x0, y - 150 * s + rng.random() * 40 * s), 28 * s, shade(c1, 1.12), ol=shade(c1, 0.8), w=4)
        if d.get("color2") and partial > 0.5:
            for i in range(6):
                x0 = cx - 180 * s + i * 72 * s
                p.line([(x0, y - 200 * s), (x0, y - 120 * s - (i % 2) * 40 * s)], c2, 14)
    elif kind == "loaf":
        y = plate(p, cx, base, s)
        p.rrect((cx - 230 * s, y - 230 * s, cx + 130 * s, y - 10 * s), 50 * s, c1)
        p.rrect((cx - 230 * s, y - 230 * s, cx + 130 * s, y - 150 * s), 40 * s, shade(c1, 0.82))
        p.line([(cx - 170 * s, y - 196 * s), (cx + 70 * s, y - 204 * s)], shade(c1, 0.6), 8)
        for i in range(2):
            x0 = cx + 170 * s + i * 60 * s
            p.rrect((x0 - 20 * s, y - 180 * s, x0 + 40 * s, y - 10 * s), 20, col(d.get("crumb", (240, 210, 150))))
            p.rrect((x0 - 20 * s, y - 180 * s, x0 + 40 * s, y - 10 * s), 20, None, shade(c1, 0.8), 10)
        if tops and partial > 0:
            _dots(p, cx - 50 * s, y - 230 * s, 150 * s, 12 * s, tops, int(10 * partial), seed=4, r=10 * s)
    elif kind == "chicken":
        y = plate(p, cx, base, s)
        for i, (dx, dy) in enumerate(((-140, -10), (0, 0), (140, -10), (-70, -70), (70, -70))):
            x0, y0 = cx + dx * s, y + dy * s - 20 * s
            p.ell((x0 - 80 * s, y0 - 44 * s, x0 + 80 * s, y0 + 44 * s), c1)
            p.line([(x0 - 40 * s, y0 - 10 * s), (x0 + 30 * s, y0 - 20 * s)], shade(c1, 1.2), 6)
        if tops and partial > 0:
            _dots(p, cx, y - 40 * s, 200 * s, 60 * s, tops, int(20 * partial), seed=6, r=6 * s)
    elif kind == "quesadilla":
        y = plate(p, cx, base, s)
        for i, a in enumerate((-50, -15, 20)):
            ar = math.radians(a)
            x0, y0 = cx + (i - 1) * 120 * s, y - 30 * s
            pts = [(x0, y0 + 40 * s), (x0 - 110 * s, y0 - 70 * s), (x0 + 110 * s, y0 - 70 * s)]
            pts = [(x0 + (px - x0) * math.cos(ar) - (py - y0) * math.sin(ar),
                    y0 + (px - x0) * math.sin(ar) + (py - y0) * math.cos(ar)) for (px, py) in pts]
            p.poly(pts, c1)
            p.line([pts[1], pts[2]], c2, 10)
        p.circ((cx + 210 * s, y - 90 * s), 50 * s, C(250, 250, 250))
        p.circ((cx + 210 * s, y - 92 * s), 38 * s, C(220, 60, 40), ol=None)
    elif kind == "muffins":
        y = plate(p, cx, base, s)
        for i, dx in enumerate((-150, 0, 150)):
            x0 = cx + dx * s
            y0 = y - 40 * s - (20 * s if i == 1 else 0)
            p.poly([(x0 - 70 * s, y0 - 40 * s), (x0 + 70 * s, y0 - 40 * s), (x0 + 56 * s, y0 + 40 * s),
                    (x0 - 56 * s, y0 + 40 * s)], c2 if d.get("color2") else C(250, 250, 250))
            p.chord((x0 - 84 * s, y0 - 110 * s, x0 + 84 * s, y0 + 20 * s), 180, 360, c1)
            if tops and partial > 0:
                _dots(p, x0, y0 - 70 * s, 50 * s, 20 * s, tops, int(5 * partial), seed=i, r=9 * s)
    elif kind == "toast":
        y = plate(p, cx, base, s)
        style = d.get("style", "pizza")
        n = 2 if style != "french" else 3
        for i in range(n):
            if style == "french":
                x0, y0 = cx, y - 30 * s - i * 40 * s
            else:
                x0, y0 = cx + (i - 0.5) * 220 * s, y - 40 * s
            p.rrect((x0 - 120 * s, y0 - 50 * s, x0 + 120 * s, y0 + 30 * s), 30, C(200, 140, 70))
            p.rrect((x0 - 104 * s, y0 - 42 * s, x0 + 104 * s, y0 + 18 * s), 24, c1, ol=None)
            if style == "pizza":
                p.rrect((x0 - 96 * s, y0 - 38 * s, x0 + 96 * s, y0 + 12 * s), 20, c2, ol=None)
            if style == "avocado":
                p.ell((x0 - 60 * s, y0 - 70 * s, x0 + 60 * s, y0 + 4 * s), WHITE, w=4)
                p.circ((x0, y0 - 34 * s), 24 * s, C(255, 190, 40), w=4)
            if tops and partial > 0 and style != "french":
                _dots(p, x0, y0 - 14 * s, 80 * s, 20 * s, tops, int(6 * partial), seed=i, r=13 * s)
        if style == "french" and partial > 0:
            ytop = y - 30 * s - (n - 1) * 40 * s
            p.poly([(cx - 90 * s, ytop - 40 * s), (cx + 100 * s, ytop - 44 * s), (cx + 130 * s, ytop + 40 * s),
                    (cx - 70 * s, ytop + 20 * s)], C(190, 110, 30, 200), ol=None)
            _dots(p, cx, ytop - 30 * s, 100 * s, 14 * s, tops or [(255, 255, 255)], int(14 * partial), seed=3,
                  r=5 * s)
    elif kind == "wedges":
        y = plate(p, cx, base, s)
        rng = random.Random(5)
        for i in range(11):
            x0 = cx + (rng.random() - 0.5) * 380 * s
            y0 = y - 30 * s - rng.random() * 90 * s
            a = rng.random() * 360
            ar = math.radians(a)
            pts = [(x0 + 70 * s * math.cos(ar), y0 + 24 * s * math.sin(ar)),
                   (x0 - 70 * s * math.cos(ar), y0 - 24 * s * math.sin(ar)),
                   (x0 - 20 * s * math.sin(ar), y0 + 30 * s * math.cos(ar))]
            p.poly(pts, c1)
        p.circ((cx + 200 * s, y - 70 * s), 54 * s, C(250, 250, 250))
        p.circ((cx + 200 * s, y - 72 * s), 42 * s, c2 if d.get("color2") else C(220, 60, 40), ol=None)
    elif kind == "wreath":
        y = plate(p, cx, base, s)
        n = 18
        shown = int(n * partial) if d.get("build") else n
        for i in range(shown):
            a = 2 * math.pi * i / n
            x0, y0 = cx + 165 * s * math.cos(a), y - 60 * s + 52 * s * math.sin(a)
            p.ell((x0 - 30 * s, y0 - 18 * s, x0 + 30 * s, y0 + 18 * s), C(70, 170, 70))
            p.circ((x0, y0 - 14 * s), 22 * s, C(230, 50, 40) if i % 2 else C(252, 250, 240))
        p.poly([(cx - 30 * s, y + 10 * s), (cx, y - 30 * s), (cx + 30 * s, y + 10 * s), (cx, y + 40 * s)], CORAL)
    else:
        y = plate(p, cx, base, s)
        p.circ((cx, y - 60 * s), 120 * s, c1)


# ---------------------------------------------------------------- textes
@lru_cache(maxsize=None)
def headline(text, size, color, maxw=980, stroke=12):
    """Texte gras centre sur 1 ou 2 lignes, retaille pour tenir dans maxw."""
    words = text.split()
    for s in range(size, 40, -4):
        f = font(s)
        lines = [text]
        if f.getlength(text) > maxw - 2 * stroke and len(words) > 1:
            best = None
            for i in range(1, len(words)):
                a, b = " ".join(words[:i]), " ".join(words[i:])
                m = max(f.getlength(a), f.getlength(b))
                if best is None or m < best[0]:
                    best = (m, [a, b])
            lines = best[1]
        if max(f.getlength(ln) for ln in lines) <= maxw - 2 * stroke:
            break
    sprs = [text_sprite(ln, s, color, stroke=stroke) for ln in lines]
    w = max(sp.width for sp in sprs)
    h = sum(sp.height for sp in sprs) - 26 * (len(sprs) - 1)
    im = Image.new("RGBA", (w, h), TRANSP)
    y = 0
    for sp in sprs:
        im.alpha_composite(sp, ((w - sp.width) // 2, y))
        y += sp.height - 26
    return im


@lru_cache(maxsize=None)
def pill(text, fill, size=48, txt=WHITE):
    sp = text_sprite(text, size, txt, stroke=0, shadow=False)
    w, h = sp.width + 40, int(size * 1.7)
    im = Image.new("RGBA", (w, h + 8), TRANSP)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, w - 1, h + 7), radius=h // 2, fill=(0, 0, 0, 70))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill, outline=OUT, width=5)
    im.alpha_composite(sp, ((w - sp.width) // 2, (h - sp.height) // 2 + 2))
    return im


@lru_cache(maxsize=None)
def brand_chip():
    return pill("ANNA RECIPES", C(255, 255, 255), 34, CORAL)


def paste_center(frame, spr, cx, cy, scale=1.0, alpha=1.0):
    place(frame, spr, (spr.width / 2, spr.height / 2), (cx, cy), scale, None, 0.0, alpha)


def stack(frame, parts, top=300, gap=6):
    """parts : liste de (sprite, debut_animation). Empile les textes du haut vers le bas sans chevauchement."""
    y = top
    for spr, a in parts:
        h = spr.height
        if a > 0:
            paste_center(frame, spr, CX, y + h / 2, a)
        y += h + gap
    return y


def pop(f, start, dur=8):
    return ease_out_back(clamp((f - start) / dur))


# ---------------------------------------------------------------- scenes
class Scene:
    T = 84
    zoom = 1.25

    def __init__(self, rec, data=None, idx=0):
        self.rec, self.data, self.idx = rec, data or {}, idx

    def sounds(self):
        return []

    def overlay(self, frame, f):
        pass

    def stage(self, p, f):
        pass

    def render(self, f):
        frame = kitchen_bg(1).copy()
        st, p = new_stage(self.zoom)
        self.stage(p, f)
        frame.paste(st.reduce(K), (0, STAGE_Y0))
        paste_center(frame, brand_chip(), CX, 236)
        self.overlay(frame, f)
        return frame.convert("RGB")


class HookScene(Scene):
    T = 66

    def stage(self, p, f):
        s = 1.25 * pop(f, 0, 10)
        if s > 0.02:
            dish(p, self.rec["dish"], CX, 1370, s, f)
        sparkles(p, f, 7, CX, 1020, 400, 280)

    def overlay(self, frame, f):
        r = self.rec
        stack(frame, [(headline(r["hook"], 84, YELLOW), pop(f, 4)), (headline(r["name"], 112, WHITE), pop(f, 10)),
                      (pill(f"READY IN {r['time']}", MINT, 46), pop(f, 18))], top=290, gap=0)

    def sounds(self):
        return [(0, "whoosh", 0.5), (4, "pop", 0.6), (10, "pop", 0.6), (18, "ding", 0.35), (24, "sparkle", 0.4)]


class IngredientsScene(Scene):
    zoom = 1.0

    def __init__(self, rec, data=None, idx=0):
        super().__init__(rec, data, idx)
        self.items = rec["ingredients"]
        self.T = 12 + 12 * len(self.items) + 24

    def slots(self):
        n = len(self.items)
        rows = (n + 1) // 2
        ys = {1: [1000], 2: [820, 1240], 3: [760, 1090, 1420]}[rows]
        out = []
        for i in range(n):
            r, c = divmod(i, 2)
            in_row = min(2, n - r * 2)
            x = CX + (c - (in_row - 1) / 2) * 470
            out.append((x, ys[r]))
        return out

    def stage(self, p, f):
        n = len(self.items)
        sc = 1.2 if n <= 4 else 1.0
        for i, ((x, y), it) in enumerate(zip(self.slots(), self.items)):
            a = pop(f, 12 + 12 * i, 9)
            if a <= 0:
                continue
            p.paste(ing_sprite(it["item"]), (x, y - 30), sc * a)
            ly = y + 120 * sc
            p.rrect((x - 220, ly - 40, x + 220, ly + 40), 34, WHITE, w=5)
            label(p, x, ly, it["label"], 400, 44)

    def overlay(self, frame, f):
        a = pop(f, 0)
        paste_center(frame, headline("YOU NEED", 100, YELLOW), CX, 400, a)
        paste_center(frame, pill(f"{len(self.items)} INGREDIENTS", CORAL, 42), CX, 520, pop(f, 6))

    def sounds(self):
        return [(0, "whoosh", 0.4)] + [(12 + 12 * i, "pop", 0.55) for i in range(len(self.items))]


class StepScene(Scene):
    T = 84

    def overlay(self, frame, f):
        stack(frame, [(pill(f"STEP {self.idx}", CORAL, 46), pop(f, 0)),
                      (headline(self.data["text"], 86, WHITE), pop(f, 4))], top=300, gap=4)

    # ---- actions
    def stage(self, p, f):
        getattr(self, "a_" + self.data["action"])(p, f, self.data)

    def a_mix(self, p, f, d):
        items = d.get("items", [])
        n = max(1, len(items))
        mixcol = col(d.get("color", (230, 200, 140)))
        t_in = 8 + 10 * n
        level = clamp(0.2 + 0.8 * min(1.0, (f - 4) / max(1, t_in)))
        prog = clamp((f - t_in) / (self.T - t_in - 10))
        blobs = []
        rng = random.Random(1)
        for i, it in enumerate(items):
            if f > 8 + 10 * i + 10:
                bc = mixc(blob_color(it), mixcol, prog)
                blobs.append((rng.uniform(-0.6, 0.6), rng.uniform(-0.5, 0.5), 34 * (1 - prog * 0.7), bc))
        fill = mixc(C(245, 235, 220), mixcol, prog) if f > 18 else None
        bowl(p, fill=fill, level=level, blobs=blobs, swirl=prog * 3 if prog > 0 else 0)
        for i, it in enumerate(items):
            t0 = 8 + 10 * i
            q = clamp((f - t0) / 10)
            if 0 < q < 1:
                y = lerp(780, 1150, ease_in_out(q))
                p.paste(ing_sprite(it), (CX + (i % 3 - 1) * 90, y), 0.62, angle=(q - 0.5) * 40)
        if prog > 0:
            whisk(p, CX + 40 * math.sin(f * 0.9), 1130, 20 * math.sin(f * 0.9))

    def a_microwave(self, p, f, d):
        secs = int(d.get("seconds", 60))
        q = clamp(f / (self.T - 12))
        left = int(round(secs * (1 - q)))
        timer = f"{left // 60}:{left % 60:02d}"
        fill = mixc(col(d.get("from", (110, 60, 40))), col(d.get("color", (90, 50, 30))), q)

        def inner(pp, x, y):
            dx = 40 * math.sin(f * 0.25)
            if d.get("container") == "mug":
                mug(pp, x + dx, y + 10, fill, 0.6 + 0.4 * q * (1 if d.get("rise") else 0), dome=q if d.get("rise") else 0)
            else:
                bowl(pp, x + dx, y + 10, 170, fill, 0.9)
        microwave(p, glow=1.0 if f < self.T - 12 else 0.2, timer=timer, inner=inner, t=f)

    def a_pour(self, p, f, d):
        c = col(d.get("color", (230, 200, 140)))
        target = d.get("into", "loaf")
        q = clamp((f - 10) / (self.T - 24))
        if target == "loaf":
            loaf_pan(p, fill=c, level=0.15 + 0.6 * q)
            ty = 1190
        elif target == "tray":
            tray(p)
            if q > 0:
                p.poly([(CX - 300 * q, 1300), (CX - 260 * q, 1250), (CX + 260 * q, 1250), (CX + 300 * q, 1300)], c, w=4)
            ty = 1270
        elif target == "mug":
            mug(p, fill=c, level=0.2 + 0.7 * q)
            ty = 1120
        elif target == "glass":
            glass(p, fill=c, level=0.15 + 0.8 * q, ice=True)
            ty = 1000
        elif target == "muffins":
            tray(p)
            for i, (x, y) in enumerate(tray_slots(n=6)):
                p.ell((x - 52, y - 22, x + 52, y + 22), C(250, 250, 250), w=4)
                if q > i / 6:
                    p.ell((x - 42, y - 16, x + 42, y + 14), c, ol=None)
            ty = 1240
        else:
            pan(p, t=f)
            if q > 0:
                p.ell((CX - 180 * q, 1250 - 60 * q, CX + 180 * q, 1250 + 60 * q), c, w=4)
            ty = 1230
        ang = -60 * ease_in_out(clamp(f / 10)) * (1 if q < 1 else 0.6)
        bx, by = CX + 240, 820
        p.paste(bowl_sprite(c), (bx, by), 0.6, angle=ang)
        if 0 < q < 1:
            p.line([(bx - 110, by + 30), (CX + 10 * math.sin(f), ty)], c, 30)

    def a_bake(self, p, f, d):
        mins = int(d.get("minutes", 20))
        q = clamp(f / (self.T - 14))
        left = int(round(mins * (1 - q)))
        raw, done = col(d.get("from", (240, 210, 150))), col(d.get("color", (200, 130, 60)))
        c = mixc(raw, done, q)
        what = d.get("what", "tray")

        def inner(pp, x, y):
            if what == "loaf":
                loaf_pan(pp, x, y + 20, c, 0.75, dome=q)
            elif what == "muffins":
                tray(pp, x, y + 20, 300)
                for (mx, my) in tray_slots(x, y + 20, 6):
                    pp.chord((mx - 50, my - 40 - 30 * q, mx + 50, my + 20), 180, 360, c)
            elif what == "bundt":
                pp.chord((x - 200, y - 220 - 40 * q, x + 200, y + 40), 180, 360, c)
            else:
                tray(pp, x, y + 20, 300)
                for (mx, my) in tray_slots(x, y + 20, 6):
                    pp.ell((mx - 46 - 6 * q, my - 18, mx + 46 + 6 * q, my + 18), c, w=4)
        oven(p, glow=1.0 if f < self.T - 14 else 0.3, timer=f"{left:02d}:00", inner=inner, t=f)
        if f >= self.T - 14:
            steam(p, CX, 860, f, 3, 300)

    def a_chill(self, p, f, d):
        fridge(p, t=f, timer=d.get("time", "2 HRS"))

    def a_fry(self, p, f, d):
        raw, done = col(d.get("from", (245, 220, 160))), col(d.get("color", (220, 150, 70)))
        q = clamp(f / (self.T - 8))
        y = pan(p, t=f)
        shape = d.get("shape", "pancake")
        flip = d.get("flip", True)
        fl = clamp((q - 0.45) / 0.15) if flip else 0
        sy = abs(math.cos(fl * math.pi)) if 0 < fl < 1 else 1
        lift = math.sin(fl * math.pi) * 120
        c = mixc(raw, done, q * 1.3)
        if shape == "pancake":
            for (dx, r_) in ((-110, 80), (100, 80)):
                p.ell((CX + dx - r_, y - lift - 30 * sy, CX + dx + r_, y - lift + 30 * sy + 8), c)
        elif shape == "egg":
            p.ell((CX - 150, y - 50, CX + 150, y + 50), WHITE)
            p.circ((CX, y - 6), 40, C(255, 190, 40))
        elif shape == "pieces":
            rng = random.Random(3)
            for i in range(7):
                x0 = CX + (rng.random() - 0.5) * 300
                y0 = y + (rng.random() - 0.5) * 70 - lift * (i % 2)
                p.ell((x0 - 54, y0 - 26 * sy, x0 + 54, y0 + 26 * sy), c)
        elif shape == "scramble":
            rng = random.Random(4)
            for i in range(16):
                x0 = CX + (rng.random() - 0.5) * 320
                y0 = y + (rng.random() - 0.5) * 80
                p.circ((x0, y0), 18 + rng.random() * 14, c if i % 3 else col(d.get("color2", (255, 214, 80))), ol=None)
        elif shape == "toast":
            p.rrect((CX - 130, y - lift - 50 * sy, CX + 130, y - lift + 50 * sy), 30, c)
        elif shape == "tortilla":
            p.ell((CX - 190, y - lift - 56 * sy, CX + 190, y - lift + 56 * sy), c)
            if sy > 0.6:
                p.line([(CX - 150, y - lift), (CX + 150, y - lift)], C(255, 200, 60), 10)
        elif shape == "garlic":
            p.ell((CX - 170, y - 50, CX + 170, y + 50), C(255, 220, 120, 200), ol=None)
            rng = random.Random(5)
            for i in range(14):
                p.circ((CX + (rng.random() - 0.5) * 280, y + (rng.random() - 0.5) * 60), 9, c, ol=None)
        rng = random.Random(f // 2)
        for i in range(8):
            x0 = CX + (rng.random() - 0.5) * 380
            y0 = y - 40 - rng.random() * 120
            p.circ((x0, y0), 5, C(255, 240, 200, 200), ol=None)
        steam(p, CX, y - 60, f, 3, 260)

    def a_boil(self, p, f, d):
        c = col(d.get("color", (230, 240, 250)))
        top = pot(p, fill=mixc(C(200, 225, 245), c, clamp(f / 60)), bubbles=1.0, t=f)
        for i, it in enumerate(d.get("items", [])):
            t0 = 4 + 10 * i
            q = clamp((f - t0) / 10)
            if 0 < q < 1:
                p.paste(ing_sprite(it), (CX + (i % 3 - 1) * 90, lerp(800, top, ease_in_out(q))), 0.6)
        steam(p, CX, top - 40, f, 4, 300)
        if d.get("stir"):
            spoon(p, CX + 60 * math.sin(f * 0.4), top + 10, 25 + 15 * math.sin(f * 0.4))

    def a_blend(self, p, f, d):
        items = d.get("items", [])
        n = len(items)
        c = col(d.get("color", (240, 150, 170)))
        t_in = 6 + 10 * n
        q = clamp((f - t_in) / (self.T - t_in - 6))
        fill = mixc(C(240, 240, 240), c, q)
        shake = 6 * math.sin(f * 2.3) if q > 0 else 0
        blender(p, CX + shake, fill=fill, level=clamp(0.2 + (f / max(1, t_in)) * 0.6, 0, 0.85), spin=q, t=f)
        for i, it in enumerate(items):
            t0 = 6 + 10 * i
            qq = clamp((f - t0) / 10)
            if 0 < qq < 1:
                p.paste(ing_sprite(it), (CX, lerp(760, 1000, ease_in_out(qq))), 0.55)

    def a_layer(self, p, f, d):
        cols_ = [col(c) for c in d["layers"]]
        n = len(cols_)
        per = (self.T - 14) / n
        layers = []
        for i, c in enumerate(cols_):
            q = clamp((f - i * per) / per)
            layers.append((c, 0.86 / n * q))
        container = d.get("into", "glass")
        if container == "glass":
            glass(p, layers=layers)
        else:
            glass(p, h=320, layers=layers)
        cur = int(min(n - 1, f // per))
        if f < self.T - 14:
            p.line([(CX + 160, 720), (CX + 10, 1000 - sum(l[1] for l in layers) * 300)], cols_[cur], 26)

    def a_shape(self, p, f, d):
        c = col(d.get("color", (120, 70, 40)))
        n = int(d.get("count", 6))
        base_kind = d.get("on", "tray")
        if base_kind == "plate":
            plate(p, CX, 1360, 1.1)
            spots = [(CX + (i % 3 - 1) * 140, 1250 - (i // 3) * 70) for i in range(n)]
        else:
            tray(p)
            spots = tray_slots(n=n)
        per = (self.T - 12) / n
        style = d.get("style", "ball")
        for i, (x, y) in enumerate(spots):
            a = pop(f, i * per, 7)
            if a <= 0:
                continue
            if style == "flat":
                p.ell((x - 50 * a, y - 20 * a, x + 50 * a, y + 20 * a), c, w=4)
            else:
                p.circ((x, y - 26 * a), 38 * a, c)
                p.circ((x - 12, y - 38 * a), 9 * a, C(255, 255, 255, 140), ol=None)
        hand_x = spots[min(n - 1, int(f // per))][0] if n else CX
        p.circ((hand_x, 900 + 30 * math.sin(f * 0.6)), 56, c)

    def a_spread(self, p, f, d):
        c = col(d.get("color", (110, 60, 40)))
        q = clamp(f / (self.T - 12))
        on = d.get("on", "tray")
        if on == "bread":
            plate(p, CX, 1370, 1.05)
            p.rrect((CX - 200, 1180, CX + 200, 1300), 40, C(200, 140, 70))
            p.rrect((CX - 180, 1192, CX + 180, 1288), 32, C(250, 226, 170), ol=None)
            if q > 0:
                p.rrect((CX - 170, 1200, CX - 170 + 340 * q, 1280), 28, c, ol=None)
            kx = CX - 170 + 340 * q
            ky = 1200
        else:
            tray(p)
            if q > 0:
                x1 = CX - 280 + 560 * q
                p.poly([(CX - 300, 1300), (CX - 260, 1252), (x1, 1252), (x1 + 20, 1300)], c, w=4)
                if d.get("color2"):
                    for i in range(int(5 * q)):
                        p.arc((CX - 240 + i * 100, 1258, CX - 160 + i * 100, 1294), 200, 340, col(d["color2"]), 8)
            kx = CX - 280 + 560 * q
            ky = 1240
        p.line([(kx, ky), (kx + 180, ky - 160)], C(120, 120, 130), 18)
        p.rrect((kx - 40, ky - 14, kx + 40, ky + 14), 8, STEEL)

    def a_top(self, p, f, d):
        q = clamp(f / (self.T - 10))
        dish(p, self.rec["dish"], CX, 1370, 1.15, f, partial=q)
        tops = self.rec["dish"].get("toppings") or [(255, 255, 255)]
        rng = random.Random(f)
        if q < 1:
            for i in range(10):
                x0 = CX + (rng.random() - 0.5) * 300
                y0 = 700 + rng.random() * 380
                p.circ((x0, y0), 9, col(tops[i % len(tops)]), ol=None)

    def a_arrange(self, p, f, d):
        q = clamp(f / (self.T - 10))
        dd = dict(self.rec["dish"])
        dd["build"] = True
        dish(p, dd, CX, 1370, 1.15, f, partial=q)

    def a_serve(self, p, f, d):
        dish(p, self.rec["dish"], CX, 1370, 1.15 * pop(f, 0, 10), f)
        sparkles(p, f, 5)

    def sounds(self):
        a = self.data["action"]
        ev = [(0, "whoosh", 0.35), (2, "pop", 0.4)]
        T = self.T
        if a == "mix":
            n = len(self.data.get("items", []))
            ev += [(8 + 10 * i + 9, "plop", 0.5) for i in range(n)]
            ev += [(8 + 10 * n + k * 9, "swish", 0.25) for k in range(int((T - 18 - 10 * n) / 9))]
        elif a in ("microwave", "bake"):
            ev += [(k, "tick", 0.18) for k in range(6, T - 14, 10)] + [(T - 12, "ding", 0.55)]
        elif a == "fry":
            ev += [(4, "sizzle", 0.35)]
        elif a == "boil":
            ev += [(4, "bubble", 0.35)]
        elif a == "blend":
            ev += [(6 + 10 * len(self.data.get("items", [])), "blend", 0.35)]
        elif a == "chill":
            ev += [(6, "chime", 0.35)]
        elif a in ("shape", "arrange", "top"):
            ev += [(k, "pop", 0.3) for k in range(8, T - 10, 12)]
        elif a == "pour":
            ev += [(10, "pour", 0.35)]
        elif a == "spread":
            ev += [(6, "swish", 0.3), (36, "swish", 0.3)]
        return ev


@lru_cache(maxsize=None)
def bowl_sprite(c):
    im = Image.new("RGBA", (520 * K, 420 * K), TRANSP)
    p = Pen(im, K, 0, 0)
    bowl(p, 260, 380, 200, c, 0.9)
    return im


class ResultScene(Scene):
    T = 90

    def stage(self, p, f):
        s = 1.25 * (1 + 0.04 * math.sin(f * 0.2)) * pop(f, 0, 10)
        dish(p, self.rec["dish"], CX, 1370, s, f)
        sparkles(p, f, 8, CX, 1000, 420, 300)

    def overlay(self, frame, f):
        r = self.rec
        paste_center(frame, headline(r.get("outro", "SO EASY!"), 120, YELLOW), CX, 380, pop(f, 2))
        paste_center(frame, pill(r.get("series", "EASY RECIPE"), CORAL, 46), CX, 530, pop(f, 8))
        b = pop(f, 26)
        if b > 0:
            paste_center(frame, pill("SAVE IT FOR LATER", MINT, 50), CX, 1560, b)
        c = pop(f, 34)
        if c > 0:
            paste_center(frame, headline("FOLLOW FOR MORE", 64, WHITE, stroke=9), CX, 1690, c)

    def sounds(self):
        return [(0, "whoosh", 0.4), (2, "sparkle", 0.5), (26, "pop", 0.5), (34, "pop", 0.4)]


def build_scenes(rec):
    scenes = [HookScene(rec), IngredientsScene(rec)]
    for i, st in enumerate(rec["steps"]):
        scenes.append(StepScene(rec, st, i + 1))
    scenes.append(ResultScene(rec))
    return scenes


# ---------------------------------------------------------------- son
class KitchenSynth(Synth):
    def sfx(self):
        S = super().sfx()
        t = self.t(1.4)
        S["ding"] = self.norm(sum(np.sin(2 * np.pi * f0 * t) * np.exp(-t * d0)
                                  for f0, d0 in ((1568, 2.5), (2349, 3.5), (3136, 5.0))))
        t = self.t(0.18)
        S["plop"] = self.norm(np.sin(self.phase(300 * (0.4 ** (t / 0.18)))) * np.exp(-t * 18))
        t = self.t(0.05)
        S["tick"] = self.norm(self.band(self.noise(0.05), 2500, 8000) * np.exp(-t * 120))
        t = self.t(2.4)
        crack = (self.rng.uniform(0, 1, len(t)) > 0.985) * self.rng.uniform(-1, 1, len(t))
        S["sizzle"] = self.norm((self.band(self.noise(2.4), 3000, 11000) * 0.5 + self.band(crack, 1500, 9000)) *
                                np.minimum(1, t / 0.1) * np.minimum(1, (2.4 - t) / 0.3))
        parts = np.zeros(len(self.t(2.4)))
        for k in range(14):
            i0 = int(self.rng.uniform(0, 2.2) * SR)
            tt = self.t(0.09)
            b = np.sin(self.phase(200 + 500 * (tt / 0.09))) * np.exp(-tt * 40)
            parts[i0:i0 + len(b)] += b[: len(parts) - i0]
        S["bubble"] = self.norm(parts)
        t = self.t(2.0)
        S["blend"] = self.norm(self.band(self.noise(2.0), 150, 2500) * (1 + 0.5 * np.sin(2 * np.pi * 28 * t)) *
                               np.minimum(1, t / 0.15) * np.minimum(1, (2.0 - t) / 0.2))
        t = self.t(1.6)
        S["pour"] = self.norm(self.band(self.noise(1.6), 400, 3000) * np.sin(np.pi * t / 1.6))
        notes = (1046.5, 1318.5, 1568.0, 2093.0)
        out = np.zeros(int(0.9 * SR))
        for i, fr in enumerate(notes):
            tt = self.t(0.5)
            s = np.sin(2 * np.pi * fr * tt) * np.exp(-tt * 7)
            i0 = int(i * 0.08 * SR)
            out[i0:i0 + len(s)] += s[: len(out) - i0]
        S["sparkle"] = self.norm(out)
        S["chime"] = S["sparkle"]
        return S


def build_audio(scenes, path):
    syn = KitchenSynth(5)
    S = syn.sfx()
    total = sum(s.T for s in scenes)
    n = int(total / FPS * SR) + SR
    mix = np.zeros(n)
    off = 0
    for sc in scenes:
        for (fr, name, g) in sc.sounds():
            i = int((off + fr) / FPS * SR)
            s = S[name]
            j = min(n, i + len(s))
            mix[i:j] += g * s[: j - i]
        off += sc.T
    m = syn.music(total / FPS + 0.5)
    fade = int(0.6 * SR)
    m[-fade:] *= np.linspace(1, 0, fade)
    mix[: len(m)] += 0.32 * syn.norm(m)
    mix = np.tanh(mix * 1.1)
    mix = syn.norm(mix, 0.9)[: int(total / FPS * SR)]
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())


# ---------------------------------------------------------------- rendu
def render_scene(sc, path):
    tmp = path[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-g", "60",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(sc.T):
        pr.stdin.write(sc.render(f).tobytes())
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError(f"ffmpeg a echoue pour {path}")
    os.replace(tmp, path)


def load_recipe(rid):
    with open(RECIPES, encoding="utf-8") as fh:
        lib = json.load(fh)
    for r in lib["recipes"]:
        if r["id"] == rid:
            return r
    raise SystemExit(f"Recette inconnue : {rid}")


def make_video(rec, out, work):
    scenes = build_scenes(rec)
    os.makedirs(work, exist_ok=True)
    paths = []
    for i, sc in enumerate(scenes):
        pth = os.path.join(work, f"scene_{i:02d}.mp4")
        render_scene(sc, pth)
        paths.append(pth)
        print(f"scene {i + 1}/{len(scenes)} ok", flush=True)
    lst = os.path.join(work, "scenes.txt")
    with open(lst, "w") as fh:
        for s in paths:
            fh.write(f"file '{os.path.abspath(s)}'\n")
    video = os.path.join(work, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    video], check=True)
    audio = os.path.join(work, "audio.wav")
    build_audio(scenes, audio)
    tmp = out[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out)
    print("OK", out, f"{sum(s.T for s in scenes) / FPS:.1f} s")


def main():
    ap = argparse.ArgumentParser(description="Anna Recipes : Reels recettes 2D")
    ap.add_argument("--recipe", help="id de la recette dans recettes/recipes.json")
    ap.add_argument("--json", help="fichier JSON d'une recette (au lieu de --recipe)")
    ap.add_argument("-o", "--out", default="anna_recipe.mp4")
    ap.add_argument("--work", default="anna_build")
    ap.add_argument("--preview", help="images de controle, ex. 0:40,2:50 (scene:image)")
    a = ap.parse_args()
    if a.json:
        with open(a.json, encoding="utf-8") as fh:
            rec = json.load(fh)
    else:
        rec = load_recipe(a.recipe)
    if a.preview:
        scenes = build_scenes(rec)
        os.makedirs(a.work, exist_ok=True)
        for item in a.preview.split(","):
            si, fr = (int(v) for v in item.split(":"))
            pth = os.path.join(a.work, f"preview_{rec['id']}_S{si}_F{fr}.png")
            scenes[si].render(min(fr, scenes[si].T - 1)).save(pth)
            print(pth)
        return
    make_video(rec, a.out, a.work)


if __name__ == "__main__":
    main()

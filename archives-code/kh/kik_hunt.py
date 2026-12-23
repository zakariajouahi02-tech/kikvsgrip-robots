#!/usr/bin/env python3
"""Prototype arabe « fouiller dans le drapeau » : Egypte, 4 drapeaux caches.

Personnages : Kouri (Kik, voix Sara) et Qaffouz (Grip, voix Haytham, accent egyptien). La loupe est un objet.
Regles : on coupe, on tourne, on enleve un signe. Pas de coloriage.
Usage : python egypt_hunt.py out.mp4 [--stills]
"""
import json
import math
import re
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402  sons

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SR = 44100
Image.MAX_IMAGE_PIXELS = None

# ---------------------------------------------------------------- couleurs et polices
RED, WHITE, BLACK, GOLD = (206, 17, 38), (255, 255, 255), (0, 0, 1), (192, 147, 0)
YEL, INK, BLUE = (255, 212, 0), (24, 18, 40), (24, 119, 242)
GREEN_OK, RED_NO = (46, 204, 113), (231, 52, 52)
F_TITLE = os.path.join(HERE, "fonts", "Lalezar-Regular.ttf")
F_BODY = os.path.join(HERE, "fonts", "Tajawal-ExtraBold.ttf")
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return _fonts[k]


_txt = {}


def ar_text(s, size, fill=WHITE, path=F_BODY, stroke=8, stroke_fill=INK, shadow=True):
    """Texte arabe (ou latin) en sprite RGBA, avec contour et ombre."""
    k = (s, size, fill, path, stroke, stroke_fill, shadow)
    if k in _txt:
        return _txt[k]
    f = font(path, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    rtl = any("؀" <= c <= "ۿ" for c in s)
    kw = {"direction": "rtl", "language": "ar"} if rtl else {}
    bb = d0.textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    pad = stroke + 18
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - bb[0], pad - bb[1] + 6), s, font=f, fill=(0, 0, 0, 150), stroke_width=stroke,
                                stroke_fill=(0, 0, 0, 150), **kw)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), s, font=f, fill=fill, stroke_width=stroke,
                            stroke_fill=stroke_fill, **kw)
    _txt[k] = im
    return im


def paste_c(dst, spr, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
    if spr is None or scale <= 0.01 or alpha <= 0.01:
        return
    s = spr
    if abs(scale - 1) > 1e-3:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    if abs(angle) > 0.1:
        s = s.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def back(t, s=1.7):
    t = clamp(t) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(t, a, b):
    return ease((t - a) / max(1e-6, b - a))


# ---------------------------------------------------------------- le drapeau d'Egypte, a n'importe quel zoom
EAGLE = Image.open(os.path.join(HERE, "eagle_xl.png")).convert("RGBA")
EH = 0.95 / 3                       # hauteur de l'aigle / hauteur du drapeau
EW = EH * (EAGLE.width / EAGLE.height) * (2 / 3)  # largeur / largeur du drapeau (drapeau 3:2)
EAGLE_BOX = (0.5 - EW / 2, 0.5 - EH / 2, 0.5 + EW / 2, 0.5 + EH / 2)
# bouclier : bande or + bande blanche a parts egales (coordonnees dans l'aigle)
SH_BOX_E = (0.34, 0.345, 0.50, 0.345 + 0.16 * EAGLE.width / EAGLE.height)


def eagle_to_flag(box):
    x0, y0, x1, y1 = EAGLE_BOX
    return (x0 + box[0] * (x1 - x0), y0 + box[1] * (y1 - y0), x0 + box[2] * (x1 - x0), y0 + box[3] * (y1 - y0))


SHIELD = eagle_to_flag(SH_BOX_E)


def flag_view(u0, v0, u1, v1, ow, oh, eagle=1.0, eagle_dy=0.0, eagle_dx=0.0, eagle_rot=0.0, eagle_scale=1.0):
    """Le morceau [u0,u1]x[v0,v1] du drapeau (coordonnees 0..1), dessine net a la taille ow x oh."""
    im = Image.new("RGBA", (ow, oh), BLACK + (255,))
    d = ImageDraw.Draw(im)
    for k, col in enumerate((RED, WHITE, BLACK)):
        a, b = (k / 3 - v0) / (v1 - v0) * oh, ((k + 1) / 3 - v0) / (v1 - v0) * oh
        d.rectangle((0, math.floor(a), ow, math.ceil(b)), fill=col + (255,))
    if eagle > 0.01:
        ex0, ey0, ex1, ey1 = EAGLE_BOX
        cxu, cyv = (ex0 + ex1) / 2 + eagle_dx, (ey0 + ey1) / 2 + eagle_dy
        hw, hh = (ex1 - ex0) / 2 * eagle_scale, (ey1 - ey0) / 2 * eagle_scale
        X0, Y0 = (cxu - hw - u0) / (u1 - u0) * ow, (cyv - hh - v0) / (v1 - v0) * oh
        X1, Y1 = (cxu + hw - u0) / (u1 - u0) * ow, (cyv + hh - v0) / (v1 - v0) * oh
        if abs(eagle_rot) < 0.1:
            cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(ow, X1), min(oh, Y1)
            if cx1 - cx0 > 1 and cy1 - cy0 > 1:
                s = (X1 - X0) / EAGLE.width
                src = EAGLE.crop((int((cx0 - X0) / s), int((cy0 - Y0) / s),
                                  int(math.ceil((cx1 - X0) / s)), int(math.ceil((cy1 - Y0) / s))))
                src = src.resize((max(1, int(round(cx1 - cx0))), max(1, int(round(cy1 - cy0)))), Image.LANCZOS)
                if eagle < 0.999:
                    src.putalpha(src.getchannel("A").point(lambda v: int(v * eagle)))
                im.alpha_composite(src, (int(round(cx0)), int(round(cy0))))
        else:
            spr = EAGLE.resize((max(1, int(X1 - X0)), max(1, int(Y1 - Y0))), Image.LANCZOS)
            paste_c(im, spr, (X0 + X1) / 2, (Y0 + Y1) / 2, alpha=eagle, angle=eagle_rot)
    return im


# ---------------------------------------------------------------- les vrais drapeaux (proportions officielles)
def bands_h(cols, w, h, weights=None):
    weights = weights or [1] * len(cols)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    y = 0
    for c, wt in zip(cols, weights):
        y2 = y + h * wt / sum(weights)
        d.rectangle((0, round(y), w, round(y2)), fill=c + (255,))
        y = y2
    return im


VA = Image.open(os.path.join(HERE, "va.png")).convert("RGBA")


def real_flag(code, h):
    if code == "id":
        return bands_h([(231, 0, 17), WHITE], int(h * 1.5), h)
    if code == "mc":
        return bands_h([(243, 24, 48), WHITE], int(h * 1.25), h)
    if code == "pl":
        return bands_h([WHITE, (220, 20, 60)], int(h * 1.6), h)
    if code == "ye":
        return bands_h([(241, 6, 0), WHITE, BLACK], int(h * 1.5), h)
    if code == "va":
        return VA.resize((h, h), Image.LANCZOS)
    if code == "eg":
        return flag_view(0, 0, 1, 1, int(h * 1.5), h)
    raise KeyError(code)


def framed(im, border=8, radius=10, shadow=True):
    w, h = im.width + 2 * border, im.height + 2 * border
    pad = 30
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 12, pad + w, pad + h + 12), radius, fill=(0, 0, 0, 140))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(out).rounded_rectangle((pad, pad, pad + w, pad + h), radius, fill=WHITE + (255,))
    out.alpha_composite(im, (pad + border, pad + border))
    return out


# ---------------------------------------------------------------- personnages
def lens_sprite(R, expr="normal", mouth=0.0, look=(0.0, 0.0), blink=False, mag=None):
    """Adasa la loupe. mag = image (RGBA, carree 2R) montree dans le verre a la place du visage."""
    S = 2
    r = R * S
    size = int(r * 2 + 280 * S)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size // 2 - 50 * S
    d = ImageDraw.Draw(im)
    # manche
    a = math.radians(45)
    hx0, hy0 = c + (r + 6 * S) * math.cos(a), c + (r + 6 * S) * math.sin(a)
    hx1, hy1 = c + (r + 120 * S) * math.cos(a), c + (r + 120 * S) * math.sin(a)
    d.line((hx0, hy0, hx1, hy1), fill=(60, 30, 10, 255), width=44 * S)
    d.line((hx0, hy0, hx1, hy1), fill=(150, 90, 45, 255), width=32 * S)
    for k in (0.45, 0.62, 0.79):
        x, y = lerp(hx0, hx1, k), lerp(hy0, hy1, k)
        d.line((x - 12 * S, y + 12 * S, x + 12 * S, y - 12 * S), fill=(110, 62, 28, 255), width=5 * S)
    d.ellipse((hx1 - 22 * S, hy1 - 22 * S, hx1 + 22 * S, hy1 + 22 * S), fill=(60, 30, 10, 255))
    d.ellipse((hx1 - 16 * S, hy1 - 16 * S, hx1 + 16 * S, hy1 + 16 * S), fill=(150, 90, 45, 255))
    # cerclage
    rr = r + 18 * S
    d.ellipse((c - rr - 5 * S, c - rr - 5 * S, c + rr + 5 * S, c + rr + 5 * S), fill=(70, 45, 0, 255))
    d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=(245, 190, 20, 255))
    d.ellipse((c - rr + 6 * S, c - rr + 6 * S, c + rr - 2 * S, c + rr - 2 * S), fill=(255, 220, 90, 255))
    d.ellipse((c - r - 3 * S, c - r - 3 * S, c + r + 3 * S, c + r + 3 * S), fill=(70, 45, 0, 255))
    if mag is not None:
        m = mag.resize((2 * r, 2 * r), Image.LANCZOS)
        mask = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
        im.paste(m, (c - r, c - r), mask)
    else:
        d.ellipse((c - r, c - r, c + r, c + r), fill=(205, 238, 255, 255))
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.arc((c - r * 0.78, c - r * 0.78, c + r * 0.78, c + r * 0.78), 200, 250, fill=(255, 255, 255, 200), width=14 * S)
    gd.ellipse((c - r * 0.62, c - r * 0.5, c - r * 0.5, c - r * 0.38), fill=(255, 255, 255, 210))
    im.alpha_composite(gl)
    d = ImageDraw.Draw(im)
    # visage
    if mag is None:
        ex, ey, er = r * 0.34, -r * 0.12, r * 0.24
        big = 1.15 if expr in ("excited",) else 1.0
        for sgn in (-1, 1):
            x, y = c + sgn * ex, c + ey
            rx, ry = er * big, er * 1.22 * big
            if blink or expr == "sigh":
                lid = 0.15 if blink else 0.55
                d.ellipse((x - rx, y - ry * lid, x + rx, y + ry * lid), fill=(255, 255, 255, 255), outline=INK + (255,), width=4 * S)
                d.line((x - rx, y, x + rx, y), fill=INK + (255,), width=5 * S)
            else:
                d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 255), outline=INK + (255,), width=4 * S)
                pr = er * (0.5 if expr != "sneaky" else 0.45)
                px, py = x + look[0] * rx * 0.45, y + look[1] * ry * 0.4
                if expr == "sneaky":
                    py = y + ry * 0.25
                d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK + (255,))
                d.ellipse((px - pr * 0.25 - pr * 0.35, py - pr * 0.6, px + pr * 0.25 - pr * 0.35, py - pr * 0.1),
                          fill=(255, 255, 255, 255))
                if expr == "sneaky":
                    d.rectangle((x - rx - 4, y - ry - 4, x + rx + 4, y - ry * 0.15), fill=(205, 238, 255, 255))
                    d.line((x - rx, y - ry * 0.15, x + rx, y - ry * 0.15), fill=INK + (255,), width=5 * S)
            # sourcils
            by = y - er * 1.55 * big
            if expr == "curious":
                tilt = -14 * S if sgn > 0 else 4 * S
                d.line((x - rx * 0.8, by + tilt * (-sgn) * 0.0 + (tilt if sgn > 0 else 0), x + rx * 0.8, by + (0 if sgn > 0 else tilt)),
                       fill=INK + (255,), width=6 * S)
            elif expr == "sneaky":
                d.line((x - rx * 0.8, by + (sgn * 8 * S), x + rx * 0.8, by - (sgn * 8 * S)), fill=INK + (255,), width=6 * S)
            elif expr == "sigh":
                d.line((x - rx * 0.8, by - (sgn * 6 * S), x + rx * 0.8, by + (sgn * 6 * S)), fill=INK + (255,), width=6 * S)
            else:
                lift = 10 * S if expr == "excited" else 0
                d.arc((x - rx * 0.9, by - 10 * S - lift, x + rx * 0.9, by + 14 * S - lift), 200, 340, fill=INK + (255,), width=6 * S)
        my = c + r * 0.42
        if mouth > 0.08:
            mh = r * (0.08 + 0.22 * min(1, mouth))
            mw = r * (0.22 + 0.06 * min(1, mouth))
            d.ellipse((c - mw, my - mh, c + mw, my + mh), fill=(120, 20, 40, 255), outline=INK + (255,), width=4 * S)
            d.ellipse((c - mw * 0.55, my + mh * 0.25, c + mw * 0.55, my + mh * 0.95), fill=(240, 100, 120, 255))
        elif expr == "sneaky":
            d.arc((c - r * 0.25, my - r * 0.2, c + r * 0.3, my + r * 0.12), 20, 140, fill=INK + (255,), width=5 * S)
        elif expr == "sigh":
            d.line((c - r * 0.15, my, c + r * 0.15, my), fill=INK + (255,), width=5 * S)
        else:
            d.arc((c - r * 0.25, my - r * 0.22, c + r * 0.25, my + r * 0.12), 20, 160, fill=INK + (255,), width=5 * S)
        # joues
        for sgn in (-1, 1):
            x = c + sgn * r * 0.6
            d.ellipse((x - r * 0.12, my - r * 0.18, x + r * 0.12, my - r * 0.04), fill=(255, 150, 160, 150))
    elif False:
        for sgn in (-1, 1):
            x, y = c + sgn * r * 0.3, c - rr - 2 * S
            d.ellipse((x - 24 * S, y - 26 * S, x + 24 * S, y + 22 * S), fill=(255, 255, 255, 255), outline=INK + (255,), width=4 * S)
            d.ellipse((x - 10 * S, y - 4 * S, x + 10 * S, y + 16 * S), fill=INK + (255,))
    out = im.resize((size // S, size // S), Image.LANCZOS)
    return out, (c // S, c // S)   # centre du verre dans le sprite


BALL_CACHE = {}


def ball_base(r, eagle_on):
    k = (r, eagle_on)
    if k not in BALL_CACHE:
        S = 2
        rr = r * S
        f = flag_view(0.5 - 0.42, 0.0, 0.5 + 0.42, 1.0, 2 * rr, 2 * rr, eagle=1.0 if eagle_on else 0.0)
        im = Image.new("RGBA", (2 * rr + 40, 2 * rr + 40), (0, 0, 0, 0))
        mask = Image.new("L", (2 * rr, 2 * rr), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=255)
        im.paste(f, (20, 20), mask)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse((20 + rr * 0.25, 20 + rr * 0.25, 20 + rr * 2.1, 20 + rr * 2.1), fill=(0, 0, 0, 60))
        sh = sh.filter(ImageFilter.GaussianBlur(rr * 0.25))
        m2 = Image.new("L", im.size, 0)
        ImageDraw.Draw(m2).ellipse((20, 20, 20 + 2 * rr - 1, 20 + 2 * rr - 1), fill=255)
        im.paste(Image.alpha_composite(im, sh), (0, 0), m2)
        ImageDraw.Draw(im).ellipse((20, 20, 20 + 2 * rr - 1, 20 + 2 * rr - 1), outline=INK + (255,), width=7 * S)
        BALL_CACHE[k] = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    return BALL_CACHE[k]


def ball_sprite(r, expr, eagle_on=True, look=0.0, t=0.0):
    base = ball_base(r, eagle_on).copy()
    d = ImageDraw.Draw(base)
    c = base.width / 2
    eyes = [(-0.36 + 0.08 * look, -0.08, 0.17, 0.21), (0.34 + 0.08 * look, -0.1, 0.15, 0.19)]
    for k, (ex, ey, rx, ry) in enumerate(eyes):
        x, y, rx, ry = c + ex * r, c + ey * r, rx * r, ry * r
        if expr in ("laugh", "happy"):
            d.arc((x - rx, y - ry * 0.6, x + rx, y + ry * 1.2), 200, 340, fill=INK + (255,), width=8)
        elif expr == "dizzy":
            ang = t * 9 + k
            pts = []
            for i in range(40):
                a = ang + i * 0.45
                rad = rx * (i / 40)
                pts.append((x + rad * math.cos(a), y + rad * math.sin(a)))
            d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=WHITE + (255,), outline=INK + (255,), width=6)
            d.line(pts, fill=INK + (255,), width=5)
        else:
            d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=WHITE + (255,), outline=INK + (255,), width=6)
            if expr == "angry":
                sgn = -1 if k == 0 else 1
                d.polygon([(x - rx - 6, y - ry - 8 + (sgn * -10)), (x + rx + 6, y - ry - 8 + (sgn * 10)),
                           (x + rx + 6, y - ry * 0.2), (x - rx - 6, y - ry * 0.2)], fill=RED + (255,))
                d.line((x - rx - 6, y - ry * 0.2 + (sgn * -6), x + rx + 6, y - ry * 0.2 + (sgn * 6)), fill=INK + (255,), width=7)
            if expr == "sad":
                sgn = -1 if k == 0 else 1
                d.line((x - rx, y - ry - 4 + sgn * 8, x + rx, y - ry - 4 - sgn * 8), fill=INK + (255,), width=6)
    if expr == "sad":
        x, y = c + eyes[0][0] * r, c + eyes[0][1] * r + eyes[0][3] * r
        d.ellipse((x - 9, y + 6, x + 9, y + 30), fill=(120, 200, 255, 255), outline=INK + (255,), width=3)
    return base


# ---------------------------------------------------------------- la ligne du temps (voix + pauses)
TURNS = json.load(open(os.path.join(HERE, "turns3.json")))
SPK = ["L", "E", "L", "L", "E", "L", "E", "L", "E", "L", "E", "L", "L", "E", "L", "E", "L", "E", "L", "E"]
LINES = [
    "أربعةُ أعلامٍ مُخَبَّأة! هيّا نُفَتِّش!",
    "فتّشوا... بس بالرّاحة عليّا!",
    "نَقُصُّ الأحمرَ والأبيضَ... وهذه إندونيسيا!",
    "الألوانُ نَفْسُها بشكلٍ مُرَبَّع... موناكو!",
    "دول توأم!",
    "والآنَ نَقْلِبُها رَأْسًا على عَقِب... بولندا!",
    "يا دماغي... دوّختوني!",
    "والآنَ نَدْخُلُ إلى قَلْبِ النَّسْر...",
    "هههه! لأ لأ... بيزغزغني!",
    "ذَهَبِيٌّ وأبيض... هل هذا الفاتيكان؟",
    "لأ! فين المفتاحين؟",
    "مَعَكَ حَقّ... هذا لا يُحْسَب.",
    "سَأَرْسُمُ المِفْتَاحَيْنِ بِنَفْسِي!",
    "لأ! التلوين ممنوع! نقصّ، نلفّ، ونشيل وبس!",
    "إِذَنْ... نُزِيلُ النَّسْر!",
    "لأ! نسري الدهبي!",
    "اُنْظُرْ! إِنَّهُ اليَمَن!",
    "أخويا اليمن!",
    "وَجَدْنَا أَرْبَعَةَ أعلام! اُكْتُبُوهُ في التَّعْلِيقَات!",
    "ومتنسوش تتابعونا!",
]
GAP = {0: 0.15, 1: 0.25, 2: 0.75, 3: 0.1, 4: 0.35, 5: 0.15, 6: 0.4, 7: 0.15, 8: 0.2, 9: 0.25, 10: 0.15, 11: 0.3,
       12: 0.1, 13: 0.45, 14: 0.1, 15: 0.9, 16: 0.15, 17: 0.5, 18: 0.2, 19: 1.6}
S, E = [], []
_t = 0.15
for i, (a, dur) in enumerate(TURNS):
    S.append(_t)
    E.append(_t + dur)
    _t += dur + GAP[i]
TOTAL = _t
NF = int(TOTAL * FPS)


def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice_egypt3.wav"), "-f", "s16le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    out = np.zeros(int((TOTAL + 1) * SR), np.float32)
    for i, (a, dur) in enumerate(TURNS):
        seg = v[int(a * SR): int((a + dur) * SR)]
        j = int(S[i] * SR)
        out[j:j + len(seg)] += seg
    return out


VOICE = load_voice()
_hop = SR // FPS
ENV = np.array([np.sqrt(np.mean(VOICE[k * _hop:(k + 1) * _hop] ** 2) + 1e-12) for k in range(NF + 2)])
ENV = np.clip(ENV / (np.percentile(ENV[ENV > 0.01], 90) + 1e-6), 0, 1.2)


def speaking(t):
    for i in range(len(S)):
        if S[i] <= t < E[i]:
            return i
    return None


# moments cles
R_ID = S[2] + 2.2
R_MC = S[3] + 2.45
ROT0, ROT1 = S[5] + 0.6, S[5] + 1.8
R_PL = S[5] + 2.75
POP_CLOSE1 = E[6] + 0.2
MAG0, MAG1 = S[7] + 0.3, S[7] + 1.7
Z0, Z1 = S[7] + 1.4, E[7] + 0.35
CROP_V0 = S[9] + 0.1
R_VA = S[9] + 1.6
X_VA = S[10] + 0.3
NOCOUNT = S[11] + 1.2
BRUSH0 = S[12] + 0.4
STAMP = S[13] + 0.1
RULES = S[13] + 1.6
POP_CLOSE2 = E[13] + 0.35
ZOUT0, ZOUT1 = E[13] + 0.35, E[13] + 1.0
FLY0, FLY1 = S[15] + 1.0, E[15] + 0.9
R_YE = S[16] + 0.15
POP_CLOSE3 = E[17] + 0.15
BACK0, BACK1 = E[17] + 0.4, E[17] + 1.0
GRID0 = S[18] + 0.1
QUEST = S[18] + 1.75
FOLLOW0, TAP = S[19] - 0.2, S[19] + 0.9
MIDF0, MIDTAP, MIDF1 = POP_CLOSE1 + 0.45, POP_CLOSE1 + 1.35, POP_CLOSE1 + 2.6
SLOT_FILL = {0: S[3] + 0.2, 1: S[5] + 0.2, 2: POP_CLOSE1, 3: POP_CLOSE3}
HITS = [R_ID, R_MC, R_PL, X_VA, STAMP, R_YE, GRID0 + 0.3, TAP]

# ---------------------------------------------------------------- mise en page
SX, SY, SW, SH = 90, 430, 900, 600   # le drapeau
ID_BOX = (0.03, 1 / 3 - 0.1667, 0.03 + 0.25 * 0.6667 / 0.6667 * 1.0, 1 / 3 + 0.1667)  # sera recalcule plus bas


def crop_rect_id():
    hgt = 1 / 3          # rouge du haut + moitie du blanc ? non : moitie rouge + moitie blanc, hauteur 1/3 du drapeau
    v0, v1 = 1 / 3 - hgt / 2, 1 / 3 + hgt / 2
    wpx = (v1 - v0) * SH * 1.5
    u0 = 0.035
    return (u0, v0, u0 + wpx / SW, v1)


CR_ID = crop_rect_id()
CR_MC = (CR_ID[0], CR_ID[1], CR_ID[0] + (CR_ID[3] - CR_ID[1]) * SH * 1.25 / SW, CR_ID[3])
CR_PL = (CR_ID[0], CR_ID[1], CR_ID[0] + (CR_ID[3] - CR_ID[1]) * SH * 1.6 / SW, CR_ID[3])


GROUND = 1560


def bg_build():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([86, 164, 236]), np.array([205, 236, 255])
    arr = np.zeros((H, W, 3), np.float32)
    for k in range(3):
        arr[..., k] = top[k] * (1 - y) + bot[k] * y
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - 880) / 520) ** 2 + ((yy - 180) / 420) ** 2))
    arr += glow[..., None] * np.array([40, 30, 5])
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for (cx, cy, rx, ry) in ((140, 250, 90, 34), (230, 232, 70, 30), (860, 1180, 110, 40), (960, 1160, 80, 34)):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(255, 255, 255, 200))
    for (cx, cy, rx, ry, col) in ((180, GROUND - 15, 420, 230, (140, 205, 120)), (760, GROUND + 5, 520, 260, (120, 192, 104)),
                                  (1100, GROUND - 25, 300, 170, (150, 210, 128))):
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col + (255,))
    d.rectangle((0, GROUND, W, H), fill=(150, 92, 52, 255))
    for row, yv in enumerate(range(GROUND + 34, H, 56)):
        d.line([(0, yv), (W, yv)], fill=(112, 66, 36, 255), width=5)
        off = 0 if row % 2 else 60
        for x in range(-off, W, 120):
            d.line([(x, yv), (x, yv + 56)], fill=(112, 66, 36, 255), width=5)
    d.rectangle((0, GROUND, W, GROUND + 34), fill=(98, 190, 70, 255))
    d.rectangle((0, GROUND + 28, W, GROUND + 38), fill=(70, 150, 50, 255))
    for x in range(0, W, 26):
        d.polygon([(x, GROUND + 2), (x + 8, GROUND - 14), (x + 14, GROUND + 2)], fill=(110, 200, 80, 255))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((SX - 16, SY - 16 + 18, SX + SW + 16, SY + SH + 16 + 18), 30, fill=(20, 40, 80, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle((SX - 16, SY - 16, SX + SW + 16, SY + SH + 16), 30, fill=(32, 51, 84, 255))
    ImageDraw.Draw(im).rounded_rectangle((SX - 8, SY - 8, SX + SW + 8, SY + SH + 8), 22, fill=(255, 255, 255, 255))
    return im


BG = bg_build()


def rays_build(n_frames=24, n=16):
    out = []
    big = 2400
    for k in range(n_frames):
        im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = big / 2
        off = k / n_frames * (360 / n)
        for j in range(n):
            a0 = math.radians(off + j * 360 / n)
            a1 = a0 + math.radians(360 / n / 2)
            d.polygon([(c, c), (c + big * math.cos(a0), c + big * math.sin(a0)), (c + big * math.cos(a1), c + big * math.sin(a1))],
                      fill=(255, 220, 120, 22))
        cx, cy = SX + SW / 2, SY + SH / 2
        crop = im.crop((int(c - cx), int(c - cy), int(c - cx) + W, int(c - cy) + H))
        ImageDraw.Draw(crop).rectangle((SX - 16, SY - 16, SX + SW + 16, SY + SH + 16), fill=(0, 0, 0, 0))
        out.append(crop)
    return out


RAYS = rays_build()
REVEALS = []   # rempli plus bas : moments ou les personnages sautent et l'image cogne


def bump(t, times, dur=0.45):
    v = 0.0
    for tp in times:
        dt = t - tp
        if 0 <= dt < dur:
            v = max(v, math.sin(math.pi * dt / dur) * (1 - dt / dur * 0.3))
    return v


def uv_to_screen(u, v, view):
    u0, v0, u1, v1 = view
    return SX + (u - u0) / (u1 - u0) * SW, SY + (v - v0) / (v1 - v0) * SH


def dashed_rect(d, box, col, w=6, dash=22, phase=0.0):
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = math.hypot(bx - ax, by - ay)
        if L < 1:
            continue
        n = int(L / dash)
        for k in range(n + 1):
            s0 = (k * dash + phase) % (2 * dash * 1.0)
            a, b = k * dash, min(L, k * dash + dash * 0.6)
            if k % 2 == 0:
                d.line((ax + (bx - ax) * a / L, ay + (by - ay) * a / L, ax + (bx - ax) * b / L, ay + (by - ay) * b / L),
                       fill=col, width=w)
    for (cx, cy) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        d.rectangle((cx - 9, cy - 9, cx + 9, cy + 9), fill=col, outline=INK + (255,), width=3)


def scissors(layer, x, y, open_=0.5, scale=1.0):
    d = ImageDraw.Draw(layer)
    s = scale
    a = 0.35 * open_
    for sgn in (-1, 1):
        ang = sgn * a
        bx, by = x + 70 * s * math.cos(ang), y + 70 * s * math.sin(ang)
        d.line((x, y, bx, by), fill=(220, 220, 230, 255), width=int(10 * s))
        hx, hy = x - 34 * s * math.cos(-ang), y - 34 * s * math.sin(-ang)
        d.ellipse((hx - 16 * s, hy - 16 * s, hx + 16 * s, hy + 16 * s), outline=(255, 90, 90, 255), width=int(8 * s))
    d.ellipse((x - 5 * s, y - 5 * s, x + 5 * s, y + 5 * s), fill=INK + (255,))


def follow_button(scale, done):
    S2 = 2
    w, h = 360 * S2, 92 * S2
    pad = 30 * S2
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10 * S2, pad + w, pad + h + 10 * S2), h // 2, fill=(0, 0, 0, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12 * S2)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), h // 2, fill=(WHITE if done else BLUE) + (255,),
                        outline=WHITE + (255,), width=4 * S2)
    label = "تمّت المتابعة" if done else "+ تابِعنا"
    f = font(F_BODY, 46 * S2)
    col = BLUE if done else WHITE
    d.text((pad + w / 2, pad + h / 2 + 4 * S2), label, font=f, fill=col + (255,), anchor="mm", direction="rtl", language="ar")
    out = im.resize((int(im.width * scale / S2), int(im.height * scale / S2)), Image.LANCZOS)
    return out


def follow_anim(img, t, cx, cy, t0, tap, t1, size=1.0):
    if t < t0 or t >= t1:
        return
    k = (t - t0) / 0.35
    pop = 1.0 if k >= 1 else max(0.02, back(k))
    pulse = 1 + 0.05 * math.sin((t - t0) * 2 * math.pi * 1.7) if t < tap else 1.0
    press = max(0.0, 1 - abs(t - tap) / 0.12)
    fade = min(1.0, (t1 - t) / 0.25)
    b = follow_button(size * pop * pulse * (1 - 0.08 * press), t >= tap + 0.05)
    paste_c(img, b, cx, cy, alpha=fade)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    p = (t - tap) / 0.6
    if 0 < p < 1:
        r = 30 + 130 * p
        d.ellipse((cx + 40 - r, cy + 10 - r, cx + 40 + r, cy + 10 + r), outline=(255, 255, 255, int(220 * (1 - p))), width=6)
    if tap - 0.55 <= t <= tap + 0.35:
        if t < tap:
            q = ease((t - (tap - 0.55)) / 0.55)
            fx, fy = cx + 40 + (1 - q) * 220, cy + 10 + (1 - q) * 300
        else:
            q = ease((t - tap) / 0.35)
            fx, fy = cx + 40 + q * 160, cy + 10 + q * 220
        rr = 34 - 8 * press
        d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), fill=(255, 255, 255, 215), outline=(0, 0, 0, 90), width=3)
    img.alpha_composite(L)


def star_burst(layer, cx, cy, p, col=YEL, n=10, rad=170):
    if not 0 < p < 1:
        return
    d = ImageDraw.Draw(layer)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.3
        r = rad * ease(p)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        s = 14 * (1 - p) + 3
        d.polygon(kg.star_pts(x, y, s, rot=p * 3, inner=0.45), fill=col + (int(255 * (1 - p)),))


NAMES = {"id": ("إندونيسيا", ""), "mc": ("موناكو", ""), "pl": ("بولندا", ""),
         "ye": ("اليمن", ""), "va": ("الفاتيكان؟", "")}


def slot_flag(code, h=74):
    return framed(real_flag(code, h), border=4, radius=6, shadow=False)


SLOTS_X = [804, 612, 420, 228]   # de droite a gauche (lecture arabe)
SLOT_Y = 318


def hud(img, t):
    title = ar_text("فَتِّشْ في عَلَمِ مِصْر", 92, YEL, path=F_TITLE, stroke=10)
    pop = back((t - 0.05) / 0.4)
    paste_c(img, title, 540, 175, scale=max(0.02, pop))
    codes = ["id", "mc", "pl", "ye"]
    for k in range(4):
        x = SLOTS_X[k]
        a = clamp((t - 0.25 - 0.08 * k) / 0.3)
        if a <= 0:
            continue
        box = Image.new("RGBA", (156, 104), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((2, 2, 153, 101), 16, fill=(255, 255, 255, 40), outline=(255, 255, 255, 150), width=4)
        filled = t >= SLOT_FILL[k] + 0.55
        if not filled:
            q = ar_text("؟", 64, WHITE, path=F_TITLE, stroke=0, shadow=False)
            paste_c(box, q, 78, 52)
        paste_c(img, box, x, SLOT_Y, scale=back(a), alpha=a)
        if filled:
            k2 = (t - SLOT_FILL[k] - 0.55) / 0.3
            paste_c(img, slot_flag(codes[k]), x, SLOT_Y, scale=0.6 + 0.4 * back(k2))
            if k2 < 1:
                L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                star_burst(L, x, SLOT_Y, k2 * 1.5, n=8, rad=110)
                img.alpha_composite(L)


def subtitle(img, t):
    i = speaking(t)
    if i is None:
        return
    a = clamp((t - S[i]) / 0.15) * clamp((E[i] + 0.1 - t) / 0.15)
    col = YEL if SPK[i] == "L" else WHITE
    parts = [p.strip() for p in re.findall(r"[^!؟.]+[!؟.]+|[^!؟.]+$", LINES[i]) if p.strip()]
    merged = []
    for p in parts:   # on garde ensemble les bouts courts
        if merged and len(merged[-1]) + len(p) < 34:
            merged[-1] += " " + p
        else:
            merged.append(p)
    tot = sum(len(p) for p in merged)
    frac = (t - S[i]) / max(1e-6, E[i] - S[i])
    acc, cur, c0 = 0, merged[-1], 0.0
    for p in merged:
        if frac < acc + len(p) / tot:
            cur, c0 = p, acc
            break
        acc += len(p) / tot
    t_chunk = S[i] + c0 * (E[i] - S[i])
    popk = 1 + 0.16 * (1 - ease((t - t_chunk) / 0.18))
    s = ar_text(cur, 60, col, stroke=9)
    if s.width > W - 60:
        sc = (W - 60) / s.width
    else:
        sc = 1.0
    paste_c(img, s, 540, 1108, scale=sc * popk, alpha=a)


# ---------------------------------------------------------------- le popup (morceau trouve + vrai drapeau)
def piece_img(box, h, eagle=1.0):
    u0, v0, u1, v1 = box
    w = int(round(h * (u1 - u0) * SW / ((v1 - v0) * SH)))
    return flag_view(u0, v0, u1, v1, w, h, eagle=eagle)


def popup(img, t, piece, real, name, t_in, t_real, t_out, piece_rot=0.0, wrong=None, extra=None, name_off=1e9):
    if t < t_in or t >= t_out + 0.5:
        return
    a_in = clamp((t - t_in) / 0.35)
    a_out = 1 - clamp((t - t_out) / 0.45)
    dim = Image.new("RGBA", (W, H), (10, 6, 30, int(170 * a_in * a_out)))
    img.alpha_composite(dim)
    p = framed(piece, border=8)
    if abs(piece_rot) > 0.1:
        p = p.rotate(piece_rot, resample=Image.BICUBIC, expand=True)
    cx_piece = lerp(540, 290, ease((t - t_real) / 0.35)) if real is not None else 540
    paste_c(img, p, cx_piece, 700, scale=max(0.02, back(a_in)) * (0.6 + 0.4 * a_out), alpha=a_out)
    if real is not None and t >= t_real:
        k = clamp((t - t_real) / 0.35)
        rf = framed(real, border=8)
        paste_c(img, rf, lerp(1150, 790, ease(k)), 700, alpha=a_out)
        if wrong is None:
            sym = ar_text("=", 120, WHITE, path=F_BODY, stroke=8)
        elif t >= wrong:
            sym = ar_text("≠", 120, RED_NO, path=F_BODY, stroke=8)
        else:
            sym = ar_text("؟", 120, YEL, path=F_TITLE, stroke=8)
        paste_c(img, sym, 540, 700, scale=back(k), alpha=a_out * k)
        nm = ar_text(name[0], 96, YEL, path=F_TITLE, stroke=10)
        en = ar_text(name[1], 40, WHITE, path=F_BODY, stroke=6) if name[1] else None
        kk = clamp((t - t_real - 0.15) / 0.3)
        no = 1 - ramp(t, name_off, name_off + 0.25)
        paste_c(img, nm, 540, 905, scale=max(0.02, back(kk)), alpha=a_out * no)
        paste_c(img, en, 540, 985, alpha=a_out * kk * no)
        if wrong is None:
            ok = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
            od = ImageDraw.Draw(ok)
            od.ellipse((4, 4, 106, 106), fill=GREEN_OK + (255,), outline=WHITE + (255,), width=6)
            od.line((30, 58, 48, 76, 82, 36), fill=WHITE + (255,), width=12, joint="curve")
            paste_c(img, ok, 900, 555, scale=max(0.02, back(clamp((t - t_real - 0.3) / 0.3))), alpha=a_out)
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            star_burst(L, 540, 700, (t - t_real - 0.2) / 0.8, n=14, rad=330)
            img.alpha_composite(L)
    if extra:
        extra(img, t, a_out)


# ---------------------------------------------------------------- une image
def camera(t):
    """vue (u0, v0, u1, v1) du drapeau : 1 = tout le drapeau ; zoom vers le bouclier pendant la fouille."""
    cx, cy = (SHIELD[0] + SHIELD[2]) / 2, (SHIELD[1] + SHIELD[3]) / 2
    zmax = 0.42 / (SHIELD[2] - SHIELD[0])   # le bouclier prend ~42 % de la largeur
    k = ramp(t, Z0, Z1) * (1 - ramp(t, ZOUT0, ZOUT1))
    z = math.exp(lerp(0, math.log(zmax), k))
    ux, uy = lerp(0.5, cx, k), lerp(0.5, cy, k)
    # chatouilles : petite vibration pendant que l'Egypte rit
    if S[8] <= t < E[8]:
        ux += 0.004 / z * math.sin(t * 50)
        uy += 0.004 / z * math.cos(t * 43)
    hw, hh = 0.5 / z, 0.5 / z
    ux, uy = clamp(ux, hw, 1 - hw), clamp(uy, hh, 1 - hh)
    return (ux - hw, uy - hh, ux + hw, uy + hh), z


def eagle_state(t):
    if t < FLY0:
        return 1.0, 0, 0, 0, 1.0
    if t < BACK0:
        k = ramp(t, FLY0, FLY1)
        wob = math.sin((t - FLY0) * 14) * 8 * (1 - k)
        return 1 - ramp(t, FLY1 - 0.3, FLY1), -0.75 * k ** 1.4, 0.35 * k ** 1.2, wob - 25 * k, 1 - 0.4 * k
    k = ramp(t, BACK0, BACK1)
    return k, -0.6 * (1 - k), -0.3 * (1 - k), 0, 0.6 + 0.4 * k


LENS_IDLE = (515, 1395)


def lens_pos(t):
    if FLY0 - 0.05 <= t < FLY1:
        ea, edy, edx, erot, esc = eagle_state(t)
        return SX + (0.5 + edx) * SW, SY + (0.5 + edy) * SH - 95 * esc - 125
    if FLY1 <= t < FLY1 + 0.7:
        k = back((t - FLY1) / 0.7)
        return lerp(1250, LENS_IDLE[0], k), lerp(-200, LENS_IDLE[1], k)
    keys = [(0.0, (1300, 700)), (0.6, LENS_IDLE), (S[2], LENS_IDLE), (S[2] + 0.5, (560, 560)), (R_ID - 0.2, (560, 560)),
            (R_ID + 0.2, LENS_IDLE), (MAG0 - 0.6, LENS_IDLE), (MAG0, (540, 735)), (MAG1, (540, 735)),
            (MAG1 + 0.6, LENS_IDLE), (S[14], LENS_IDLE), (S[14] + 0.5, (540, 510)), (FLY0 - 0.05, (540, 510)), (TOTAL, LENS_IDLE)]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = back((t - t0) / max(1e-6, t1 - t0), 1.2)
            x, y = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
            if p0 != p1:   # petit arc en sautant
                y -= 90 * math.sin(math.pi * clamp((t - t0) / max(1e-6, t1 - t0)))
            return x, y
    return LENS_IDLE


def lens_expr(t):
    i = speaking(t)
    if i in (0, 16) or (i in (2, 5) and t > (R_ID - 0.4 if i == 2 else R_PL - 0.4)):
        return "excited"
    if i in (7, 9):
        return "curious"
    if i == 11:
        return "sigh"
    if i == 12 or (BRUSH0 <= t < STAMP):
        return "sneaky"
    if STAMP <= t < E[13]:
        return "sigh"
    return "normal"


def ball_expr(t):
    i = speaking(t)
    if ROT0 + 0.3 <= t < E[6] + 0.5:
        return "dizzy"
    if i in (1, 4, 8):
        return "laugh"
    if i == 13 or i == 10:
        return "angry"
    if (i == 15) or (S[15] <= t < S[16]):
        return "sad"
    if i in (17, 19) or t >= E[18]:
        return "happy"
    return "normal"


def blink_at(t, seed):
    rng = np.random.default_rng(seed)
    times = np.cumsum(rng.uniform(2.2, 4.5, 40))
    return any(0 <= t - x < 0.12 for x in times)



def grip_flag(expr, look, eagle_on=True):
    """Qaffouz habille du drapeau du jour (Egypte) : rouge sur les doigts, blanc sur le visage, noir en bas + le poignet.
    L'aigle est sur le pouce, et il disparait quand on l'enleve du drapeau."""
    import cv2
    spr = kg.grip_sprite(expr, look, None)
    a = np.array(spr).copy()
    hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV)
    g = (hsv[..., 0] >= 28) & (hsv[..., 0] <= 52) & (hsv[..., 1] > 60) & (a[..., 3] > 0)
    shade = np.clip(hsv[..., 2].astype(np.float32) / 226.0, 0.45, 1.15)
    yy = np.arange(a.shape[0])[:, None].repeat(a.shape[1], 1)
    col = np.zeros(a.shape[:2] + (3,), np.float32)
    col[:] = (255, 255, 255)
    col[yy < 410] = (206, 17, 38)
    col[yy >= 632] = (28, 28, 32)
    out = (col * shade[..., None]).clip(0, 255).astype(np.uint8)
    a[..., :3][g] = out[g]
    im = Image.fromarray(a)
    if eagle_on:
        eg = EAGLE.resize((int(118 * EAGLE.width / EAGLE.height), 118), Image.LANCZOS)
        im.alpha_composite(eg, (int(138 - eg.width / 2), int(548 - eg.height / 2)))
    return im

STAGE_CACHE = {}
LENS_CACHE = {}


def frame(t, fi):
    img = BG.copy()
    view, z = camera(t)
    ea, edy, edx, erot, esc = eagle_state(t)
    flying = FLY0 <= t < BACK1
    key = (tuple(round(x, 5) for x in view), 0 if flying else round(ea, 3))
    if STAGE_CACHE.get("k") != key:
        STAGE_CACHE["k"] = key
        STAGE_CACHE["im"] = flag_view(*view, SW, SH, eagle=0.0 if flying else ea)
    stage = STAGE_CACHE["im"]
    img.alpha_composite(stage, (SX, SY))
    if flying and ea > 0.01:
        eh_px = EH * SH * esc
        if "eagle_small" not in STAGE_CACHE:
            STAGE_CACHE["eagle_small"] = EAGLE.resize((int(EH * SH * EAGLE.width / EAGLE.height), int(EH * SH)), Image.LANCZOS)
        spr = STAGE_CACHE["eagle_small"]
        paste_c(img, spr, SX + (0.5 + edx) * SW, SY + (0.5 + edy) * SH, scale=esc, alpha=ea, angle=erot)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)

    # --- crochets de decoupe : Indonesie -> Monaco (sur le drapeau entier)
    if S[2] - 0.1 <= t < R_ID + 0.2:
        k = ramp(t, S[2], S[2] + 1.3)
        full = (0.0, 0.0, 1.0, 1.0)
        box = tuple(lerp(full[j], CR_ID[j], k) for j in range(4))
        p0, p1 = uv_to_screen(box[0], box[1], view), uv_to_screen(box[2], box[3], view)
        dim = Image.new("RGBA", (SW, SH), (0, 0, 0, int(150 * k)))
        ImageDraw.Draw(dim).rectangle((p0[0] - SX, p0[1] - SY, p1[0] - SX, p1[1] - SY), fill=(0, 0, 0, 0))
        L.alpha_composite(dim, (SX, SY))
        dashed_rect(d, (p0[0], p0[1], p1[0], p1[1]), YEL + (255,), phase=t * 60)
        if k > 0.95:
            scissors(L, p1[0] + 10, p0[1] - 30, open_=abs(math.sin(t * 9)), scale=0.9)

    # --- fouille de l'aigle : loupe puis cadre sur le bouclier
    if CROP_V0 <= t < R_VA + 0.2:
        k = ramp(t, CROP_V0, CROP_V0 + 1.0)
        p0, p1 = uv_to_screen(SHIELD[0], SHIELD[1], view), uv_to_screen(SHIELD[2], SHIELD[3], view)
        full = (SX, SY, SX + SW, SY + SH)
        box = tuple(lerp(full[j], (p0[0], p0[1], p1[0], p1[1])[j], k) for j in range(4))
        dim = Image.new("RGBA", (SW, SH), (0, 0, 0, int(150 * k)))
        ImageDraw.Draw(dim).rectangle((box[0] - SX, box[1] - SY, box[2] - SX, box[3] - SY), fill=(0, 0, 0, 0))
        L.alpha_composite(dim, (SX, SY))
        dashed_rect(d, box, YEL + (255,), phase=t * 60)
    img.alpha_composite(L)

    # --- popups
    h_piece = 220
    # Indonesie -> Monaco -> Pologne : un seul popup qui change
    if R_ID - 0.35 <= t < POP_CLOSE1 + 0.5:
        if t < S[3] + 0.3:
            box, real, name, t_real = CR_ID, real_flag("id", h_piece), NAMES["id"], R_ID
        elif t < ROT0:
            k = ramp(t, S[3] + 0.3, S[3] + 1.6)
            box = (CR_ID[0], CR_ID[1], lerp(CR_ID[2], CR_MC[2], k), CR_ID[3])
            real, name, t_real = (real_flag("mc", h_piece), NAMES["mc"], R_MC) if t >= R_MC else (None, None, 0)
        else:
            k = ramp(t, ROT1, ROT1 + 0.4)
            box = (CR_ID[0], CR_ID[1], lerp(CR_MC[2], CR_PL[2], k), CR_ID[3])
            real, name, t_real = (real_flag("pl", h_piece), NAMES["pl"], R_PL) if t >= R_PL else (None, None, 0)
        rot = 180 * ease((t - ROT0) / (ROT1 - ROT0)) if t >= ROT0 else 0.0
        popup(img, t, piece_img(box, h_piece), real, name, R_ID - 0.35, t_real if real is not None else 1e9,
              POP_CLOSE1, piece_rot=rot)
    # Vatican rate
    if R_VA - 0.35 <= t < POP_CLOSE2 + 0.5:
        pva = flag_view(*SHIELD, h_piece, h_piece)

        def extra(im2, tt, a_out):
            if tt >= X_VA:
                k = clamp((tt - X_VA) / 0.3)
                ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                rd = ImageDraw.Draw(ring)
                cx, cy = 790 + 60, 700 + 20
                rd.ellipse((cx - 85, cy - 95, cx + 85, cy + 95), outline=RED_NO + (int(255 * a_out),), width=10)
                im2.alpha_composite(ring)
                miss = ar_text("ناقص المفتاحين!", 58, RED_NO, path=F_TITLE, stroke=9)
                paste_c(im2, miss, 790, 500, scale=max(0.02, back(k)), alpha=a_out * (1 - ramp(tt, BRUSH0, BRUSH0 + 0.25)))
            if tt >= NOCOUNT:
                k = clamp((tt - NOCOUNT) / 0.25)
                st = ar_text("لا يُحسب", 110, WHITE, path=F_TITLE, stroke=0, shadow=False)
                stamp = Image.new("RGBA", (st.width + 60, st.height + 20), (0, 0, 0, 0))
                sd = ImageDraw.Draw(stamp)
                sd.rounded_rectangle((4, 4, stamp.width - 4, stamp.height - 4), 24, fill=RED_NO + (235,), outline=WHITE + (255,), width=8)
                stamp.alpha_composite(st, (30, 10))
                paste_c(im2, stamp, 540, 700, scale=lerp(2.2, 1.0, ease(k)), alpha=a_out * k * (1 - ramp(tt, BRUSH0 - 0.3, BRUSH0)), angle=-8)
            if tt >= BRUSH0:
                k = clamp((tt - BRUSH0) / 0.4)
                bx, by = lerp(1000, 360, ease(k)), lerp(1250, 640, ease(k))
                if tt < STAMP + 0.6:
                    br = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    bd = ImageDraw.Draw(br)
                    wig = math.sin(tt * 18) * 14
                    if tt > BRUSH0 + 0.5:
                        prog = clamp((tt - BRUSH0 - 0.5) / 1.2)
                        bd.line((300, 640, 300 + 70 * prog, 640 + 25 * math.sin(prog * 6)), fill=(255, 224, 0, 230), width=18)
                    bd.line((bx + wig, by, bx + 150 + wig, by + 150), fill=(150, 90, 45, 255), width=22)
                    bd.polygon([(bx - 18 + wig, by - 6), (bx + 6 + wig, by - 22), (bx - 30 + wig, by - 60)], fill=(255, 224, 0, 255))
                    bd.rectangle((bx - 6 + wig, by - 10, bx + 18 + wig, by + 14), fill=(200, 200, 210, 255))
                    im2.alpha_composite(br)
            if tt >= STAMP:
                k = clamp((tt - STAMP) / 0.25)
                no = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
                nd = ImageDraw.Draw(no)
                nd.ellipse((20, 20, 400, 400), outline=RED_NO + (255,), width=46)
                nd.line((80, 340, 340, 80), fill=RED_NO + (255,), width=46)
                paste_c(im2, no, 360, 660, scale=lerp(2.0, 1.0, ease(k)), alpha=a_out * k * (1 - ramp(tt, RULES, RULES + 0.3) * 0.0))
                tx = ar_text("التلوين ممنوع!", 96, WHITE, path=F_TITLE, stroke=12, stroke_fill=RED_NO)
                paste_c(im2, tx, 540, 470, scale=max(0.02, back(k)), alpha=a_out)
            if tt >= RULES:
                chips = [("قَصّ", GREEN_OK), ("لَفّ", GREEN_OK), ("حَذْف", GREEN_OK), ("تلوين", RED_NO)]
                for j, (s_, colr) in enumerate(chips):
                    kj = clamp((tt - RULES - 0.15 * j) / 0.3)
                    if kj <= 0:
                        continue
                    tx = ar_text(s_, 46, WHITE, path=F_BODY, stroke=0, shadow=False)
                    chip = Image.new("RGBA", (tx.width + 96, tx.height + 10), (0, 0, 0, 0))
                    cd = ImageDraw.Draw(chip)
                    cd.rounded_rectangle((0, 0, chip.width - 1, chip.height - 1), chip.height // 2, fill=colr + (255,))
                    chip.alpha_composite(tx, (66, 5))
                    ix, iy = 40, chip.height / 2
                    if colr == GREEN_OK:
                        cd.line((ix - 16, iy, ix - 4, iy + 12, ix + 16, iy - 12), fill=WHITE + (255,), width=8, joint="curve")
                    else:
                        cd.line((ix - 13, iy - 13, ix + 13, iy + 13), fill=WHITE + (255,), width=8)
                        cd.line((ix - 13, iy + 13, ix + 13, iy - 13), fill=WHITE + (255,), width=8)
                    x = [885, 655, 425, 195][j]
                    paste_c(im2, chip, x, 930, scale=max(0.02, back(kj)), alpha=a_out)

        popup(img, t, pva, real_flag("va", h_piece), NAMES["va"], R_VA - 0.35, R_VA, POP_CLOSE2, wrong=X_VA, extra=extra,
              name_off=RULES - 0.3)
    # Yemen
    if R_YE - 0.35 <= t < POP_CLOSE3 + 0.5:
        pye = flag_view(0, 0, 1, 1, int(h_piece * 1.5), h_piece, eagle=0.0)
        popup(img, t, pye, real_flag("ye", h_piece), NAMES["ye"], R_YE - 0.35, R_YE, POP_CLOSE3)

    # --- les morceaux qui volent vers leurs cases
    for k, code in enumerate(["id", "mc", "pl", "ye"]):
        t0 = SLOT_FILL[k]
        if t0 <= t < t0 + 0.55:
            q = ease((t - t0) / 0.55)
            x, y = lerp(540, SLOTS_X[k], q), lerp(700, SLOT_Y, q) - 120 * math.sin(q * math.pi)
            paste_c(img, slot_flag(code, 120), x, y, scale=lerp(1.0, 0.62, q))
    hud(img, t)

    # --- accroche au debut
    if t < S[2] - 0.2:
        a = clamp(t / 0.3) * (1 - ramp(t, S[2] - 0.7, S[2] - 0.2))
        badge = ar_text("٤ أعلام مخبّأة!", 104, WHITE, path=F_TITLE, stroke=12, stroke_fill=RED)
        paste_c(img, badge, 540, 730, scale=max(0.02, back(clamp(t / 0.4))) * (1 + 0.04 * math.sin(t * 7)), alpha=a)

    # --- fin : la grille des 4 drapeaux + question
    if t >= GRID0:
        a = clamp((t - GRID0) / 0.35)
        img.alpha_composite(Image.new("RGBA", (W, H), (10, 6, 30, int(185 * a))))
        pos = [(790, 520), (290, 520), (790, 790), (290, 790)]
        for k, code in enumerate(["id", "mc", "pl", "ye"]):
            kk = clamp((t - GRID0 - 0.15 * k) / 0.35)
            if kk <= 0:
                continue
            fl = framed(real_flag(code, 150), border=6)
            paste_c(img, fl, pos[k][0], pos[k][1], scale=max(0.02, back(kk)))
            nm = ar_text(NAMES[code][0].rstrip("؟"), 50, YEL, path=F_TITLE, stroke=7)
            paste_c(img, nm, pos[k][0], pos[k][1] + 122, alpha=kk)
        if t >= QUEST:
            k = clamp((t - QUEST) / 0.35)
            q1 = ar_text("أَيَّ عَلَمٍ عَرَبِيٍّ نُفَتِّشُ غَدًا؟", 70, WHITE, path=F_TITLE, stroke=10)
            paste_c(img, q1, 540, 1045, scale=max(0.02, back(k)))
            arr = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
            ad = ImageDraw.Draw(arr)
            ad.polygon([(60, 110), (15, 55), (45, 55), (45, 8), (75, 8), (75, 55), (105, 55)], fill=YEL + (255,), outline=INK + (255,))
            paste_c(img, arr, 540, 1150 + 14 * math.sin(t * 6), alpha=k)

    # --- boutons suivre
    follow_anim(img, t, 300, 480, MIDF0, MIDTAP, MIDF1)
    follow_anim(img, t, 530, 1300, FOLLOW0, TAP, TOTAL + 1, size=0.85)

    # --- sous-titres
    if t < QUEST:
        subtitle(img, t)

    # --- personnages
    env = ENV[min(fi, len(ENV) - 1)]
    i = speaking(t)
    # Qaffouz (Grip), a gauche
    ex = ball_expr(t)
    g_talk = i is not None and SPK[i] == "E"
    gexpr = {"normal": "squint" if g_talk else "grumpy", "laugh": "smug", "angry": "panicked", "sad": "grumpy",
             "happy": "smug", "dizzy": "dizzy"}[ex]
    if i in (0, 2, 3) and not g_talk and any(abs(t - r) < 0.7 for r in (R_ID, R_MC)):
        gexpr = "panicked"
    gb = (14 * abs(math.sin(t * 11)) + 14 * env) if g_talk else 6 * abs(math.sin(t * 4))
    if ex == "laugh":
        gb += 10 * abs(math.sin(t * 14))
    gb += 70 * bump(t, HITS)
    gang = -9 + 2 * math.sin(t * 3)   # penche vers le drapeau
    if ex == "dizzy":
        gang = 12 * math.sin(t * 5)
    if ROT0 <= t < ROT1 + 0.3:
        gang += 360 * ease((t - ROT0) / (ROT1 + 0.3 - ROT0))
    gx = 230 + (5 * math.sin(t * 40) if ex == "angry" else 0)
    # Qaffouz regarde toujours le drapeau : la loupe quand elle fouille, sinon le centre du drapeau
    lxq, lyq = lens_pos(t)
    tx, ty = (lxq, lyq) if (SY - 50 <= lyq <= SY + SH + 50) else (540, SY + SH / 2)
    dx, dy = tx - 230, ty - (GROUND - 330)
    nn = max(1.0, math.hypot(dx, dy))
    glook = (round(0.95 * dx / nn, 1), round(0.95 * dy / nn, 1))
    g_eagle = not (FLY0 + 0.15 <= t < BACK1 - 0.3)
    gk = ("g", gexpr, glook, g_eagle)
    if gk not in LENS_CACHE:
        LENS_CACHE[gk] = grip_flag(gexpr, glook, g_eagle)
    GS = 0.5
    sh = Image.new("RGBA", (300, 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((40, 16, 260, 44), fill=(30, 40, 30, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (int(gx - 150), GROUND - 30))
    kg.place(img, LENS_CACHE[gk], kg.GRIP_C, (gx, GROUND - (kg.GRIP_FEET - kg.GRIP_C[1]) * GS - gb), GS, GS, gang)
    if ex == "dizzy":
        L2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(L2)
        for k in range(4):
            a_ = t * 4 + k * math.pi / 2
            x, y = gx + 110 * math.cos(a_), GROUND - 430 - gb + 22 * math.sin(a_)
            dd.polygon(kg.star_pts(x, y, 16, rot=t * 3, inner=0.45), fill=YEL + (255,), outline=INK + (255,))
        img.alpha_composite(L2)
    if t < 3.4:
        paste_c(img, ar_text("قَفُّوز", 46, (232, 88, 40), path=F_TITLE, stroke=7), gx, GROUND + 70)
    # Kouri (Kik), a droite
    k_talk = i is not None and SPK[i] == "L"
    lx_, ly_ = lens_pos(t)
    lexp = lens_expr(t)
    kexpr = {"excited": "cheer", "curious": "determined", "sigh": "determined", "sneaky": "happy", "normal": "determined"}[lexp]
    if k_talk and kexpr == "determined":
        kexpr = "happy"
    if any(0 <= t - r < 0.9 for r in (R_ID, R_MC, R_PL, R_YE)):
        kexpr = "cheer"
    if X_VA <= t < S[11]:
        kexpr = "shocked"
    if g_talk:
        klook = (-0.8, -0.1)
    elif math.hypot(lx_ - LENS_IDLE[0], ly_ - LENS_IDLE[1]) > 60:
        klook = (max(-1, min(1, (lx_ - 845) / 400)), -0.9)
    else:
        klook = (-0.3, -0.5)
    klook = (round(klook[0], 1), round(klook[1], 1))
    kk = ("k", kexpr, klook)
    if kk not in LENS_CACHE:
        LENS_CACHE[kk] = kg.kik_sprite(kexpr, klook, None)
    kb = (20 * abs(math.sin(t * 10)) + 16 * env) if k_talk else 8 * abs(math.sin(t * 5))
    kb += 90 * bump(t, HITS)
    KR = 0.55
    sh2 = Image.new("RGBA", (300, 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).ellipse((50, 16, 250, 44), fill=(30, 40, 30, 90))
    img.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(6)), (845 - 150, GROUND - 30))
    kg.place(img, LENS_CACHE[kk], kg.KIK_C, (845, GROUND - kg.KIK_R * KR - kb), KR * (1 + 0.06 * env * k_talk),
             KR / (1 + 0.06 * env * k_talk), 4 * math.sin(t * 6) + (8 * math.sin(t * 22) if kexpr == "cheer" else 0))
    if t < 3.4:
        paste_c(img, ar_text("كُورِي", 46, (36, 120, 230), path=F_TITLE, stroke=7), 845, GROUND + 70)
    # la loupe (objet, sans visage)
    lx, ly = lx_, ly_
    moving = math.hypot(lx - LENS_IDLE[0], ly - LENS_IDLE[1]) > 5
    if not moving:
        ly -= abs(math.sin(t * 4.2)) * 14
    ly -= 50 * bump(t, HITS)
    R = 104 if not (MAG0 <= t < MAG1 + 0.2) else 132
    if MAG0 <= t < MAG1 + 0.2 and z < 1.05:
        u, v = (lx - SX) / SW, (ly - SY) / SH
        hw = (R / SW) / 2.2
        hh = (R / SH) / 2.2
        mag = flag_view(u - hw, v - hh, u + hw, v + hh, 2 * R * 2, 2 * R * 2, eagle=ea)
    else:
        if "glass" not in LENS_CACHE:
            gl = Image.new("RGBA", (4 * R, 4 * R), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            for k in range(60):
                c_ = int(200 + 45 * k / 60)
                rr = 2 * R * (1 - k / 75)
                gd.ellipse((2 * R - rr, 2 * R - rr, 2 * R + rr, 2 * R + rr), fill=(c_ - 30, c_ - 6, 255, 255))
            gd.ellipse((R * 0.9, R * 0.7, R * 1.9, R * 1.3), fill=(255, 255, 255, 170))
            LENS_CACHE["glass"] = gl
        mag = LENS_CACHE["glass"]
    spr, (gx_, gy_) = lens_sprite(R, "normal", mouth=0.0, look=(0, 0), blink=False, mag=mag)
    out_k = clamp((t - (GRID0 + 0.2)) / 0.35)   # la loupe s'en va a la fin, pour laisser voir le bouton
    if out_k < 1:
        if out_k > 0:
            sc_ = 1 - out_k
            spr = spr.resize((max(1, int(spr.width * sc_)), max(1, int(spr.height * sc_))), Image.BILINEAR)
            gx_, gy_ = gx_ * sc_, gy_ * sc_
        img.alpha_composite(spr, (int(lx - gx_), int(ly - gy_)))
    for tp in HITS:
        dt = t - tp
        if 0 <= dt < 0.22:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - dt / 0.22)))))
    b = bump(t, HITS, dur=0.4)
    out = img.convert("RGB")
    if b > 0.01:
        sc = 1 + 0.045 * b
        big = out.resize((int(W * sc), int(H * sc)), Image.BILINEAR)
        ox = (big.width - W) / 2 + 14 * b * math.sin(t * 70)
        oy = (big.height - H) / 2 + 10 * b * math.cos(t * 63)
        out = big.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    return out


# ---------------------------------------------------------------- son
def bell(freq, dur=0.9, vol=0.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * freq * m * tt) * np.exp(-tt * (3 + 2 * m)) for m, a in ((1, 1), (2, 0.5), (3, 0.25), (4.2, 0.15)))
    return vol * s / 1.9


def chime():
    a, b = bell(1046.5, 0.8, 0.45), bell(1568.0, 0.9, 0.4)
    out = np.zeros(len(b) + int(0.09 * SR))
    out[:len(a)] += a
    out[int(0.09 * SR):int(0.09 * SR) + len(b)] += b
    return out


def music(dur):
    """Boucle energique, 132 bpm, majeur : grosse caisse a chaque temps, clap 2 et 4, charleston, basse qui rebondit,
    arpeges en doubles croches. Pour enfants et adultes, facon jeu televise."""
    bpm = 132
    beat = 60 / bpm
    n = int(dur * SR) + SR
    out = np.zeros(n)
    rng = np.random.default_rng(11)

    def add(sig, at, g):
        i = int(at * SR)
        j = min(n, i + len(sig))
        if j > i:
            out[i:j] += g * sig[:j - i]

    tk = np.arange(int(0.32 * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-tk * 28)) / SR) * np.exp(-tk * 11)
    nz = rng.normal(0, 1, int(0.18 * SR))
    clap_env = np.exp(-np.arange(len(nz)) / SR * 22)
    for off in (0.0, 0.011, 0.022):
        clap_env[int(off * SR):] += 0.0
    clap = np.diff(np.concatenate([[0], nz])) * clap_env * 0.5
    hn = rng.normal(0, 1, int(0.05 * SR))
    hat = np.diff(np.concatenate([[0], hn])) * np.exp(-np.arange(len(hn)) / SR * 70)
    chords = [(146.83, 185.0, 220.0), (110.0, 138.59, 164.81), (123.47, 146.83, 185.0), (98.0, 123.47, 146.83)]

    def sq(f, length, dec):
        tt = np.arange(int(length * SR)) / SR
        w = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 3, 5, 7))
        return w * np.exp(-tt * dec)

    nb = int(dur / beat) + 2
    for b in range(nb):
        at = b * beat
        bar = (b // 4) % 4
        ch = chords[bar]
        add(kick, at, 0.55)
        if b % 2 == 1:
            add(clap, at, 0.35)
        add(hat, at + beat / 2, 0.10)
        for e, mult in enumerate((1, 2)):
            add(sq(ch[0] / 2 * (1 if (b + e) % 4 != 3 else 2), beat / 2 * 0.9, 7), at + e * beat / 2, 0.16)
        arp = [ch[0], ch[1], ch[2], ch[1] * 2] if b % 2 == 0 else [ch[2], ch[1] * 2, ch[2] * 2, ch[1] * 2]
        for k, f in enumerate(arp):
            add(sq(f * 2, beat / 4 * 0.95, 16), at + k * beat / 4, 0.045)
    out = out[:int(dur * SR)]
    return out / (np.max(np.abs(out)) + 1e-9)


def sound_events():
    ev = [(0.05, "pop", 0.5), (0.3, "boop", 0.4), (0.45, "boop", 0.4), (0.6, "boop", 0.4), (0.75, "boop", 0.4),
          (S[2], "whoosh", 0.5), (S[2] + 1.3, "scratch", 0.35), (R_ID, "pop", 0.6), (R_ID + 0.15, chime(), 0.55),
          (S[3] + 0.3, "slide", 0.4), (R_MC, "pop", 0.6), (R_MC + 0.15, chime(), 0.55),
          (ROT0, "swish", 0.6), (ROT0 + 0.5, "boing", 0.4), (R_PL, "pop", 0.6), (R_PL + 0.15, chime(), 0.55),
          (MAG0 - 0.4, "whoosh", 0.35), (Z0, "dive", 0.45), (CROP_V0, "scratch", 0.3), (R_VA, "pop", 0.5),
          (X_VA + 0.1, "trombone", 0.45), (NOCOUNT, "fwump", 0.6), (BRUSH0, "slide", 0.4), (STAMP, "crunch", 0.6),
          (STAMP + 0.05, "fwump", 0.6), (ZOUT0, "whoosh", 0.4), (FLY0, "whoosh", 0.55), (FLY1 - 0.3, "poof", 0.5),
          (R_YE, "pop", 0.6), (R_YE + 0.15, chime(), 0.6), (BACK0, "swish", 0.4), (GRID0, "cheer", 0.35),
          (MIDTAP, "pop", 0.5), (TAP, "pop", 0.6), (TAP + 0.1, chime(), 0.45)]
    for k in range(4):
        ev.append((SLOT_FILL[k] + 0.5, "boop", 0.45))
    return ev


def build_audio(path):
    syn = kg.Synth()
    SFX = syn.sfx()
    n = int((TOTAL + 0.5) * SR)
    m = np.zeros(n)
    for sec, sig, gain in sound_events():
        if isinstance(sig, str):
            sig = SFX[sig]
        i = int(sec * SR)
        j = min(n, i + len(sig))
        if j > i:
            m[i:j] += gain * sig[: j - i]
    mu = music(TOTAL + 0.5)
    fade = np.minimum(1, np.arange(len(mu)) / (0.3 * SR)) * np.minimum(1, (len(mu) - np.arange(len(mu))) / (1.0 * SR))
    # la musique baisse quand quelqu'un parle, remonte entre les repliques
    hop = int(0.01 * SR)
    v = np.abs(VOICE[:len(mu)])
    env = np.array([v[k:k + hop].max() if k < len(v) else 0 for k in range(0, len(mu), hop)])
    sm = np.zeros_like(env)
    for k in range(1, len(env)):
        a = 0.5 if env[k] > sm[k - 1] else 0.04
        sm[k] = sm[k - 1] + a * (env[k] - sm[k - 1])
    duck = 1 - 0.5 * np.clip(sm / 0.15, 0, 1)
    duck = np.repeat(duck, hop)[:len(mu)]
    m[:len(mu)] += 0.42 * mu * fade * duck
    v = VOICE[:n]
    m[:len(v)] += 1.0 * v
    m = syn.norm(np.tanh(m * 1.05), 0.92)
    pcm = (m * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "egypt_hunt.mp4"
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        ims = [frame(t, int(t * FPS)).resize((W // 3, H // 3)) for t in ts]
        cs = Image.new("RGB", (len(ims) * (W // 3 + 10) + 10, H // 3 + 20), (240, 240, 240))
        for k, s in enumerate(ims):
            cs.paste(s, (10 + k * (W // 3 + 10), 10))
        cs.save(out, quality=86)
        return
    tmp = out[:-4] + ".video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(NF):
        p.stdin.write(frame(fi / FPS, fi).tobytes())
        if fi % 150 == 0:
            print(f"{fi}/{NF}", flush=True)
    p.stdin.close()
    p.wait()
    wav = out[:-4] + ".wav"
    build_audio(wav)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
    os.remove(tmp)
    os.remove(wav)
    print("ok", out, TOTAL)


if __name__ == "__main__":
    main()

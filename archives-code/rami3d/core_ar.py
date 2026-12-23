"""Outils communs du prototype arabe (drapeaux, textes, boutons, musique), repris du prototype Egypte."""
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

HERE = '/home/claude/proto/ar'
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



HERE = '/home/claude/proto/ar'
SX, SY, SW, SH = 90, 310, 900, 600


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


def slot_flag(code, h=74):
    return framed(real_flag(code, h), border=4, radius=6, shadow=False)


def piece_img(box, h, eagle=1.0):
    u0, v0, u1, v1 = box
    w = int(round(h * (u1 - u0) * SW / ((v1 - v0) * SH)))
    return flag_view(u0, v0, u1, v1, w, h, eagle=eagle)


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

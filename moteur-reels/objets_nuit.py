"""Objets communs (style nuit شفرة العقل) pour les épisodes 4 à 6 et رزق الطير : portes, batterie, téléphone,
voiture, tasse, billets, canapé, dessin d'enfant, oiseau, nid, arbre, fenêtre."""
import math

import cairocffi as cairo

import adulte as D
from adulte import label, ease, line, rr, circle, ell, rgb, P, ACC, text

RED = rgb("#E5484D")
GREEN = rgb("#3DDC84")
PAPER = rgb("#EEF2FA")
INKD = rgb("#0F1628")


# ---------------------------------------------------------------- portes
def door(c, x, gy, w, h, gold=True, open_k=0.0, glow=0.0, t=0.0, back=None, back_col=None):
    """Porte posée au sol, centre bas (x, gy). open_k 0..1 : la porte pivote (s'écrase en largeur).
    back : texte écrit au dos (affiché quand on voit le dos)."""
    if glow > 0:
        ell(c, x, gy - h * 0.55, w * 0.95, h * 0.62, (P["gold"] if gold else ACC)[:3] + (0.09 * glow,))
    # encadrement
    rr(c, x - w / 2 - 14, gy - h - 14, w + 28, h + 14, 16 if gold else 6, P["propline"])
    rr(c, x - w / 2, gy - h, w, h, 12 if gold else 4, rgb("#05070D"))
    if open_k > 0:  # lumière derrière
        rr(c, x - w / 2, gy - h, w, h, 12 if gold else 4, (P["gold"] if gold else ACC)[:3] + (0.55 * open_k,))
    ww = w * (1 - 0.85 * open_k)
    x0 = x - w / 2
    if gold:
        col, col2 = P["gold"], rgb("#C99A2E")
    else:
        col, col2 = rgb("#3A4A6E"), rgb("#26324F")
    rr(c, x0, gy - h, ww, h, 12 if gold else 4, col)
    if gold:
        for (yy, hh) in ((0.10, 0.36), (0.54, 0.36)):
            rr(c, x0 + ww * 0.14, gy - h + h * yy, ww * 0.72, h * hh, 8, col2)
        circle(c, x0 + ww * 0.84, gy - h * 0.47, max(4, 11 * (1 - open_k)), rgb("#FFF4CF"))
    else:
        for yy in (0.18, 0.5, 0.82):
            rr(c, x0, gy - h + h * yy - 9, ww, 18, 3, col2)
            for k in (0.12, 0.88):
                circle(c, x0 + ww * k, gy - h + h * yy, 5, P["propline"])
        rr(c, x0 + ww * 0.72, gy - h * 0.52, 20 * (1 - open_k) + 2, 34, 4, P["propline"])
    if back:
        text(c, back, x, gy - h * 0.55, 40, back_col or rgb("#FFFFFF"))


def note(c, x, y, t, k=0, col=None):
    """Note de musique qui flotte."""
    ph = (t * 0.6 + k * 0.33) % 1
    yy = y - 120 * ph
    a = math.sin(math.pi * ph)
    col = (col or P["gold"])[:3] + (a,)
    ell(c, x + 18 * math.sin(t * 2 + k), yy, 13, 10, col, -0.4)
    line(c, [(x + 18 * math.sin(t * 2 + k) + 11, yy - 2), (x + 18 * math.sin(t * 2 + k) + 11, yy - 46)], 4, col)


# ---------------------------------------------------------------- batterie
def battery(c, x, y, level, w=150, h=70, blink_t=None, show_pct=True):
    """Batterie horizontale centrée en (x, y). level 0..1."""
    col = ACC if level > 0.5 else P["gold"] if level > 0.15 else RED
    if blink_t is not None and level <= 0.05 and (blink_t * 3) % 1 < 0.35:
        col = col[:3] + (0.25,)
    rr(c, x - w / 2, y - h / 2, w, h, 12, P["propline"])
    rr(c, x - w / 2 + 6, y - h / 2 + 6, w - 12, h - 12, 8, rgb("#05070D"))
    rr(c, x + w / 2, y - h * 0.18, 12, h * 0.36, 4, P["propline"])
    fw = max(0.0, (w - 20) * level)
    if fw > 1:
        rr(c, x - w / 2 + 10, y - h / 2 + 10, fw, h - 20, 6, col)
    if show_pct:
        text(c, f"{round(level * 100)}%", x, y + h * 0.95, 34, col[:3] + (1,))


# ---------------------------------------------------------------- objets du quotidien
def phone(c, x, y, s=1.0, lit=True, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rr(c, -24 * s, -42 * s, 48 * s, 84 * s, 9 * s, P["propline"])
    rr(c, -19 * s, -36 * s, 38 * s, 70 * s, 6 * s, ACC[:3] + (0.9,) if lit else rgb("#05070D"))
    c.restore()
    if lit:
        circle(c, x, y, 60 * s, ACC[:3] + (0.10,))


def cup(c, x, y, s=1.0, steam_t=None, paper=True):
    """Tasse posée en (x, y) = bas."""
    if paper:
        c.move_to(x - 26 * s, y - 70 * s)
        c.line_to(x + 26 * s, y - 70 * s)
        c.line_to(x + 19 * s, y)
        c.line_to(x - 19 * s, y)
        c.close_path()
        c.set_source_rgba(*PAPER)
        c.fill()
        rr(c, x - 30 * s, y - 82 * s, 60 * s, 14 * s, 5 * s, P["propline"])
        rr(c, x - 22 * s, y - 50 * s, 44 * s, 20 * s, 3 * s, rgb("#8A6A4A"))
    else:
        rr(c, x - 26 * s, y - 56 * s, 52 * s, 56 * s, 10 * s, PAPER)
        c.set_line_width(7 * s)
        c.set_source_rgba(*PAPER)
        c.arc(x + 28 * s, y - 30 * s, 13 * s, -math.pi / 2, math.pi / 2)
        c.stroke()
    if steam_t is not None:
        for k in range(2):
            ph = (steam_t * 0.7 + k * 0.5) % 1
            line(c, [(x - 8 + 16 * k, y - 90 * s - 50 * ph * s), (x - 2 + 16 * k + 6 * math.sin(steam_t * 4 + k),
                                                                   y - 120 * s - 50 * ph * s)],
                 4 * s, rgb("#DCE8FF")[:3] + (0.6 * math.sin(math.pi * ph),))


def car(c, x, gy, s=1.0, new=True):
    col = ACC if new else rgb("#4A5A7E")
    rr(c, x - 150 * s, gy - 90 * s, 300 * s, 62 * s, 22 * s, col)
    c.move_to(x - 85 * s, gy - 88 * s)
    c.line_to(x - 50 * s, gy - 140 * s)
    c.line_to(x + 55 * s, gy - 140 * s)
    c.line_to(x + 95 * s, gy - 88 * s)
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()
    for xx in (-48, 30):
        rr(c, x + (xx - 30) * s, gy - 130 * s, 70 * s, 36 * s, 6 * s, rgb("#0B1324"))
    for xx in (-90, 90):
        circle(c, x + xx * s, gy - 26 * s, 28 * s, rgb("#05070D"))
        circle(c, x + xx * s, gy - 26 * s, 12 * s, P["propline"])
    if new:
        for k in range(3):
            a = 0.5 + 0.5 * math.sin(k * 2.1)
            circle(c, x + (-110 + 90 * k) * s, gy - 160 * s - 20 * k * s, 6 * s, rgb("#FFFFFF")[:3] + (0.8 * a,))
    else:
        line(c, [(x - 60 * s, gy - 70 * s), (x - 20 * s, gy - 50 * s)], 3, rgb("#2B3654"))


def bill(c, x, y, rot=0.0, s=1.0, txt="فاتورة"):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rr(c, -70 * s, -46 * s, 140 * s, 92 * s, 6 * s, PAPER)
    text(c, txt, 0, -14 * s, 26 * s, RED)
    for k in range(2):
        line(c, [(-48 * s, (12 + 18 * k) * s), (48 * s, (12 + 18 * k) * s)], 3, rgb("#9AA6BF"))
    c.restore()


def couch(c, x, gy, w=420):
    rr(c, x - w / 2, gy - 170, w, 90, 26, rgb("#2E3F63"))
    rr(c, x - w / 2 - 20, gy - 130, w + 40, 80, 24, rgb("#3A4E7A"))
    for xx in (x - w / 2 - 10, x + w / 2 - 10):
        rr(c, xx, gy - 60, 20, 60, 6, P["prop2"])


def desk(c, x, gy, w=360):
    rr(c, x - w / 2, gy - 230, w, 22, 6, P["prop2"])
    for xx in (x - w / 2 + 16, x + w / 2 - 36):
        rr(c, xx, gy - 210, 20, 210, 4, P["prop"])


def lamp(c, x, y, on=1.0):
    if on:
        c.move_to(x - 70, y + 150)
        c.line_to(x + 70, y + 150)
        c.line_to(x + 30, y + 10)
        c.line_to(x - 30, y + 10)
        c.close_path()
        c.set_source_rgba(*P["gold"][:3] + (0.12 * on,))
        c.fill()
    line(c, [(x, y + 160), (x, y + 30)], 6, P["propline"])
    c.move_to(x - 36, y + 30)
    c.line_to(x + 36, y + 30)
    c.line_to(x + 18, y - 10)
    c.line_to(x - 18, y - 10)
    c.close_path()
    c.set_source_rgba(*P["gold"])
    c.fill()


def clock(c, x, y, txt="5:00", r=58, ring_t=None):
    sh = 4 * math.sin(ring_t * 50) if ring_t is not None else 0
    for dx in (-0.7, 0.7):
        circle(c, x + dx * r + sh, y - r * 0.85, r * 0.28, P["gold"])
    circle(c, x + sh, y, r, PAPER)
    text(c, txt, x + sh, y + 2, r * 0.62, RED)


def jar(c, x, gy, level, w=110, h=150):
    rr(c, x - w / 2, gy - h, w, h, 18, rgb("#DCE8FF")[:3] + (0.18,))
    if level > 0:
        rr(c, x - w / 2 + 8, gy - 8 - (h - 22) * level, w - 16, (h - 22) * level, 12, P["gold"])
    rr(c, x - w / 2 - 6, gy - h - 16, w + 12, 20, 6, P["propline"])
    c.set_line_width(4)
    c.set_source_rgba(*rgb("#DCE8FF")[:3] + (0.5,))
    c.move_to(x - w / 2, gy - h + 18)
    c.line_to(x - w / 2, gy - 18)
    c.stroke()


def paper(c, x, y, w, h, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rr(c, -w / 2 + 8, -h / 2 + 10, w, h, 8, (0, 0, 0, 0.35))
    rr(c, -w / 2, -h / 2, w, h, 8, PAPER)
    c.restore()


def crayon_line(c, pts, col, w=7, t=0.0):
    """Trait tremblé façon dessin d'enfant."""
    pp = [(x + 2.5 * math.sin(i * 1.7 + x * 0.05), y + 2.5 * math.cos(i * 1.3 + y * 0.05)) for i, (x, y) in enumerate(pts)]
    line(c, pp, w, col)


def kid_person(c, x, y, s, col, smile=True, dress=False):
    """Personnage dessiné par un enfant : (x, y) = pieds."""
    hx, hy = x, y - 210 * s
    c.set_line_width(7)
    c.set_source_rgba(*col)
    c.arc(hx, hy, 42 * s, 0, 2 * math.pi)
    c.stroke()
    circle(c, hx - 14 * s, hy - 8 * s, 5 * s, col)
    circle(c, hx + 14 * s, hy - 8 * s, 5 * s, col)
    c.set_line_width(5)
    if smile:
        c.arc(hx, hy + 4 * s, 20 * s, 0.2, math.pi - 0.2)
    else:
        c.arc(hx, hy + 30 * s, 16 * s, math.pi + 0.3, 2 * math.pi - 0.3)
    c.stroke()
    if dress:
        crayon_line(c, [(hx, hy + 42 * s), (x - 60 * s, y - 50 * s), (x + 60 * s, y - 50 * s), (hx, hy + 42 * s)], col)
    else:
        crayon_line(c, [(hx, hy + 42 * s), (x, y - 70 * s)], col)
    crayon_line(c, [(x - 70 * s, y - 140 * s), (x + 70 * s, y - 140 * s)], col)
    crayon_line(c, [(x, y - 70 * s), (x - 40 * s, y)], col)
    crayon_line(c, [(x, y - 70 * s), (x + 40 * s, y)], col)


def kid_cat(c, x, y, s, col):
    c.set_line_width(7)
    c.set_source_rgba(*col)
    c.save()
    c.translate(x, y - 50 * s)
    c.scale(1.5, 1.0)
    c.arc(0, 0, 50 * s, 0, 2 * math.pi)
    c.restore()
    c.stroke()
    hx, hy = x + 80 * s, y - 110 * s
    c.arc(hx, hy, 34 * s, 0, 2 * math.pi)
    c.stroke()
    crayon_line(c, [(hx - 28 * s, hy - 18 * s), (hx - 22 * s, hy - 56 * s), (hx - 6 * s, hy - 32 * s)], col, 5)
    crayon_line(c, [(hx + 6 * s, hy - 32 * s), (hx + 22 * s, hy - 56 * s), (hx + 28 * s, hy - 18 * s)], col, 5)
    c.set_line_width(4)
    c.arc(hx, hy + 2 * s, 14 * s, 0.2, math.pi - 0.2)
    c.stroke()
    circle(c, hx - 11 * s, hy - 8 * s, 4 * s, col)
    circle(c, hx + 11 * s, hy - 8 * s, 4 * s, col)


# ---------------------------------------------------------------- oiseau, nid, arbre, fenetre
BIRD = rgb("#C9D6F2")
BIRD2 = rgb("#8EA2CC")


def bird(c, x, y, s, t, fly=False, sleep=False, fat=0.0, flip=False, glow=0.0):
    """Petit oiseau centre (x, y). fat 0..1 : ventre plein."""
    f = -1 if flip else 1
    if glow:
        circle(c, x, y, 90 * s, ACC[:3] + (0.18 * glow,))
    rx, ry = (46 + 14 * fat) * s, (34 + 14 * fat) * s
    # queue
    c.move_to(x - f * rx * 0.8, y - 4 * s)
    c.line_to(x - f * (rx + 34 * s), y - 22 * s)
    c.line_to(x - f * (rx + 28 * s), y + 10 * s)
    c.close_path()
    c.set_source_rgba(*BIRD2)
    c.fill()
    ell(c, x, y, rx, ry, BIRD)
    ell(c, x + f * 6 * s, y + ry * 0.35, rx * 0.62, ry * 0.5, rgb("#E9EEFA"))
    hx, hy = x + f * rx * 0.78, y - ry * 0.78
    circle(c, hx, hy, 24 * s, BIRD)
    c.move_to(hx + f * 20 * s, hy - 6 * s)
    c.line_to(hx + f * 42 * s, hy + 2 * s)
    c.line_to(hx + f * 20 * s, hy + 8 * s)
    c.close_path()
    c.set_source_rgba(*P["gold"])
    c.fill()
    if sleep:
        line(c, [(hx + f * 2 * s, hy - 4 * s), (hx + f * 14 * s, hy - 4 * s)], 3 * s, INKD)
    else:
        circle(c, hx + f * 8 * s, hy - 5 * s, 5 * s, INKD)
    # aile
    if fly:
        a = math.sin(t * 18)
        c.move_to(x - f * 18 * s, y - 6 * s)
        c.line_to(x + f * 10 * s, y - 70 * s * a - 10 * s)
        c.line_to(x + f * 34 * s, y - 2 * s)
        c.close_path()
        c.set_source_rgba(*BIRD2)
        c.fill()
    else:
        ell(c, x - f * 4 * s, y - 2 * s, rx * 0.55, ry * 0.42, BIRD2, -0.25 * f)
        for dx in (-8, 8):
            line(c, [(x + dx * s, y + ry * 0.9), (x + dx * s, y + ry + 16 * s)], 3 * s, P["gold"])


def nest(c, x, y, s=1.0):
    ell(c, x, y, 95 * s, 34 * s, rgb("#2B3654"))
    for k in range(7):
        a = k / 7 * math.pi
        line(c, [(x - 90 * s * math.cos(a), y - 6 * s + 22 * s * math.sin(a) * 0.3),
                 (x + 70 * s * math.cos(a + 0.6), y + 16 * s)], 4 * s, P["propline"])
    ell(c, x, y - 16 * s, 80 * s, 14 * s, rgb("#0B1324"))


def tree(c, x, gy, h=620):
    line(c, [(x, gy), (x - 8, gy - h)], 46, P["prop"])
    for (yy, dx, dy) in ((0.62, -170, -110), (0.75, 150, -90), (0.9, -120, -60)):
        line(c, [(x - 6, gy - h * yy), (x + dx, gy - h * yy + dy)], 18, P["prop"])
    for (xx, yy, r) in ((-150, 1.05, 150), (90, 1.08, 170), (-20, 1.22, 150), (170, 0.92, 110), (-200, 0.85, 100)):
        circle(c, x + xx, gy - h * yy, r, rgb("#1C2B47"))


def window(c, x, y, w=300, h=360, dawn=0.0):
    rr(c, x - w / 2 - 14, y - h / 2 - 14, w + 28, h + 28, 10, P["propline"])
    sky = tuple(P["sky0"][i] * (1 - dawn) + rgb("#5A6FA8")[i] * dawn for i in range(3)) + (1,)
    rr(c, x - w / 2, y - h / 2, w, h, 6, sky)
    if dawn < 0.5:
        D._moon(c, x + w * 0.22, y - h * 0.25, 26)
    line(c, [(x, y - h / 2), (x, y + h / 2)], 8, P["propline"])
    line(c, [(x - w / 2, y), (x + w / 2, y)], 8, P["propline"])
    rr(c, x - w / 2 - 30, y + h / 2 + 10, w + 60, 20, 6, P["prop2"])   # rebord


def heart(c, x, y, s, col):
    c.move_to(x, y + 30 * s)
    c.curve_to(x - 60 * s, y - 10 * s, x - 30 * s, y - 50 * s, x, y - 22 * s)
    c.curve_to(x + 30 * s, y - 50 * s, x + 60 * s, y - 10 * s, x, y + 30 * s)
    c.set_source_rgba(*col)
    c.fill()


# ---------------------------------------------------------------- texte coranique / hadith (Amiri)
AMIRI = "/home/claude/proto/ar/fonts/Amiri-Bold.ttf"
_AMC = {}


def amiri(c, s, x, y, size, col, maxw=960):
    """Texte arabe vocalisé en Amiri, centré en (x, y), réduit pour tenir dans maxw."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    key = (s, int(size), maxw)
    if key not in _AMC:
        sz = int(size)
        f = ImageFont.truetype(AMIRI, sz)
        while f.getlength(s, direction="rtl") > maxw and sz > 20:
            sz -= 2
            f = ImageFont.truetype(AMIRI, sz)
        l, t_, r, b = f.getbbox(s, direction="rtl")
        w, h = int(r - l + 16), int(sz * 2.4)
        im = Image.new("L", (w, h), 0)
        ImageDraw.Draw(im).text((8 - l, h // 2), s, font=f, fill=255, anchor="lm", direction="rtl")
        a = np.asarray(im)
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
        buf = np.zeros((h, stride), np.uint8)
        buf[:, :w] = a
        data = bytearray(buf.tobytes())
        _AMC[key] = (cairo.ImageSurface.create_for_data(data, cairo.FORMAT_A8, w, h), w, h, data)
    surf, w, h, _ = _AMC[key]
    c.set_source_rgba(*col)
    c.mask_surface(surf, x - w / 2, y - h / 2)

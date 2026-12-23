#!/usr/bin/env python3
"""Rami, Rima et Ramzo : 3 pistes de lineup (corps entier, pose neutre, fond blanc), dessinées en code.

A « Galets » : tout en rondeurs, 2.5D douce.
B « Géométrique » : Rami = rectangle arrondi, Rima = ovale, Ramzo = carré arrondi (piste du dossier).
C « Autocollant » : mascottes 2D à gros contour, grosses têtes.
"""
import io
import math
import os

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
FONT_AR = "/home/claude/proto/ar/fonts/Lalezar-Regular.ttf"
FONT_LAT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_LAT2 = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


TURQ, CORAL, YELLOW, VIOLET, NAVY = hx("20B8B0"), hx("FF6485"), hx("FFD447"), hx("8555CE"), hx("203354")
ORANGE, SKIN, HAIR, WHITE = hx("FF8243"), hx("E9B48C"), hx("2E2240"), (1, 1, 1)


def mix(c, d, k):
    return tuple(a + (b - a) * k for a, b in zip(c, d))


def light(c, k):
    return mix(c, (1, 1, 1), k)


def dark(c, k):
    return mix(c, (0, 0, 0), k)


class Pen:
    """Petites formes cairo avec le rendu de la piste (2.5D douce, plat, ou autocollant)."""

    def __init__(self, ctx, style):
        self.c, self.style = ctx, style

    def _fill(self, color, box, outline=True):
        c = self.c
        x0, y0, x1, y1 = box
        if self.style == "C" and not outline:
            c.set_source_rgb(*color)
            c.fill()
            return
        if self.style == "C":
            c.set_source_rgb(*color)
            c.fill_preserve()
            c.set_source_rgb(*NAVY)
            c.set_line_width(7)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()
            return
        if self.style == "A":
            c.set_source_rgb(*color)
            c.fill()
            return
        w, h = x1 - x0, y1 - y0
        g = cairo.RadialGradient(x0 + w * 0.32, y0 + h * 0.28, 1, x0 + w * 0.5, y0 + h * 0.55, max(w, h) * 0.8)
        g.add_color_stop_rgb(0, *light(color, 0.22))
        g.add_color_stop_rgb(0.55, *color)
        g.add_color_stop_rgb(1, *dark(color, 0.14))
        c.set_source(g)
        c.fill()

    def ellipse(self, cx, cy, rx, ry, color, outline=True):
        c = self.c
        c.save()
        c.translate(cx, cy)
        c.scale(rx, ry)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        self._fill(color, (cx - rx, cy - ry, cx + rx, cy + ry), outline)

    def rrect(self, x, y, w, h, r, color):
        c = self.c
        r = min(r, w / 2, h / 2)
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        c.close_path()
        self._fill(color, (x, y, x + w, y + h))

    def capsule(self, x0, y0, x1, y1, wdt, color):
        """Bras ou jambe : un trait epais aux bouts ronds."""
        c = self.c
        if self.style == "C":
            c.set_source_rgb(*NAVY)
            c.set_line_width(wdt + 14)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            c.stroke()
        c.set_source_rgb(*color)
        c.set_line_width(wdt)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y0)
        c.line_to(x1, y1)
        c.stroke()

    def shadow(self, cx, cy, rx):
        c = self.c
        g = cairo.RadialGradient(cx, cy, 1, cx, cy, rx)
        g.add_color_stop_rgba(0, 0.13, 0.2, 0.33, 0.22)
        g.add_color_stop_rgba(1, 0.13, 0.2, 0.33, 0)
        c.save()
        c.translate(cx, cy)
        c.scale(1, 0.22)
        c.translate(-cx, -cy)
        c.arc(cx, cy, rx, 0, 2 * math.pi)
        c.set_source(g)
        c.fill()
        c.restore()

    def face(self, cx, cy, s, girl=False, mouth="smile"):
        c = self.c
        for sx in (-1, 1):
            ex = cx + sx * s * 0.30
            c.save()
            c.translate(ex, cy)
            c.scale(s * 0.075, s * 0.105)
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore()
            c.set_source_rgb(*NAVY)
            c.fill()
            c.arc(ex - s * 0.022, cy - s * 0.035, s * 0.025, 0, 2 * math.pi)
            c.set_source_rgb(1, 1, 1)
            c.fill()
            if girl:   # un petit cil au coin exterieur
                c.set_source_rgb(*NAVY)
                c.set_line_width(max(2, s * 0.024))
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(ex + sx * s * 0.065, cy - s * 0.055)
                c.line_to(ex + sx * s * 0.12, cy - s * 0.085)
                c.stroke()
        c.set_source_rgba(1, 0.45, 0.5, 0.35)
        for sx in (-1, 1):
            c.save()
            c.translate(cx + sx * s * 0.52, cy + s * 0.16)
            c.scale(s * 0.11, s * 0.065)
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore()
            c.fill()
        c.set_source_rgb(*NAVY)
        if mouth == "open":
            c.move_to(cx - s * 0.17, cy + s * 0.15)
            c.arc_negative(cx, cy + s * 0.15, s * 0.17, math.pi, 0)
            c.close_path()
            c.fill()
            return
        c.set_line_width(max(2.5, s * 0.03))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(cx, cy + s * 0.12, s * 0.16, math.radians(25), math.radians(155))
        c.stroke()


# ---------------------------------------------------------------- les personnages
def kid(p, x, floor, H, style, girl):
    """Un enfant de hauteur H, pieds sur floor, centre x."""
    big_head = style == "C"
    head_r = H * (0.235 if big_head else 0.19)
    leg_h = H * (0.17 if big_head else 0.2)
    body_h = H * (0.27 if big_head else 0.33)
    body_w = H * (0.33 if big_head else 0.32)
    shirt = CORAL if girl else TURQ
    shoes = VIOLET if girl else ORANGE
    p.shadow(x, floor, H * 0.26)
    # jambes et chaussures
    yl0, yl1 = floor - leg_h - H * 0.02, floor - H * 0.035
    for sx in (-1, 1):
        p.capsule(x + sx * body_w * 0.2, yl0, x + sx * body_w * 0.2, yl1, H * 0.085, NAVY)
        p.ellipse(x + sx * body_w * 0.24, floor - H * 0.025, H * 0.065, H * 0.032, shoes)
    by1 = floor - leg_h
    by0 = by1 - body_h
    # bras
    for sx in (-1, 1):
        p.capsule(x + sx * body_w * 0.47, by0 + body_h * 0.18, x + sx * body_w * 0.6, by0 + body_h * 0.78, H * 0.07, shirt)
        p.ellipse(x + sx * body_w * 0.61, by0 + body_h * 0.86, H * 0.034, H * 0.034, SKIN)
    # corps
    if style == "B" and not girl:
        p.rrect(x - body_w / 2, by0, body_w, body_h, H * 0.05, shirt)
    elif style == "B" and girl:
        p.rrect(x - body_w / 2, by0, body_w, body_h, H * 0.12, shirt)
    else:
        p.rrect(x - body_w / 2, by0, body_w, body_h, body_w * 0.42, shirt)
    # bretelles du sac (Rami) / petite poche (Rima)
    c = p.c
    if not girl:
        c.set_source_rgb(*ORANGE)
        c.set_line_width(H * 0.022)
        for sx in (-1, 1):
            c.move_to(x + sx * body_w * 0.22, by0 + 4)
            c.line_to(x + sx * body_w * 0.26, by0 + body_h * 0.62)
            c.stroke()
    else:
        c.set_source_rgba(1, 1, 1, 0.55)
        c.arc(x, by0 + body_h * 0.5, H * 0.03, 0, 2 * math.pi)
        c.fill()
    # tete et cheveux
    hy = by0 - head_r * 0.86
    r = head_r
    geo = style == "B"

    def head_path_fill():
        if geo and not girl:
            p.rrect(x - r * 1.04, hy - r * 0.96, r * 2.08, r * 1.92, r * 0.5, SKIN)
        elif geo and girl:
            p.ellipse(x, hy, r * 0.9, r * 1.08, SKIN)
        else:
            p.ellipse(x, hy, r, r, SKIN)

    def cap(fringe_y):
        """Le dessus des cheveux : la forme de la tete, un peu plus grande, coupee a la frange."""
        c.save()
        c.rectangle(x - 3 * r, hy - 3 * r, 6 * r, 3 * r + fringe_y * r)
        c.clip()
        if geo and not girl:
            p.rrect(x - r * 1.1, hy - r * 1.06, r * 2.2, r * 2.0, r * 0.55, HAIR)
        elif geo and girl:
            p.ellipse(x, hy - r * 0.04, r * 0.97, r * 1.14, HAIR)
        else:
            p.ellipse(x, hy - r * 0.05, r * 1.07, r * 1.07, HAIR)
        c.restore()

    if girl:
        # queue de cheval haute, sur le cote : la silhouette qui la distingue a 32 px
        c.save()
        c.translate(x - r * 0.98, hy - r * 0.62)
        c.rotate(math.radians(-28))
        p.ellipse(0, 0, r * 0.34, r * 0.5, HAIR)
        c.restore()
        p.ellipse(x - r * 0.8, hy - r * 0.72, r * 0.16, r * 0.16, VIOLET)   # chouchou
        # meches sur les cotes, jusqu'a la machoire (le menton reste degage)
        side = r * (0.86 if geo else 0.95)
        for sx in (-1, 1):
            p.rrect(x + sx * side - r * 0.2, hy - r * 0.35, r * 0.4, r * 0.95, r * 0.2, HAIR)
    head_path_fill()
    if not girl:
        cap(-0.32)
        # trois meches simples sur le front
        for k, dx in enumerate((-0.46, 0.0, 0.46)):
            c.save()
            c.translate(x + dx * r, hy - r * 0.36)
            c.rotate(math.radians(-14 + 14 * k))
            p.ellipse(0, 0, r * 0.25, r * 0.2, HAIR, outline=False)
            c.restore()
    else:
        cap(-0.28)
        # frange balayee sur un cote
        c.save()
        c.translate(x + r * 0.28, hy - r * 0.32)
        c.rotate(math.radians(12))
        p.ellipse(0, 0, r * 0.52, r * 0.2, HAIR, outline=False)
        c.restore()
        # bandeau violet
        c.set_source_rgb(*VIOLET)
        c.set_line_width(r * 0.15)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        top = hy - r * (1.0 if geo else 0.95)
        c.save()
        c.translate(x, hy - r * 0.02)
        c.scale(1, (1.1 if geo else 1.0))
        c.arc(0, 0, r * (0.93 if geo else 1.0), math.radians(200), math.radians(340))
        c.restore()
        c.stroke()
    p.face(x, hy + head_r * 0.12, head_r, girl=girl)


def ramzo(p, x, cy, S, style, floor):
    """Ramzo, taille S (~35 % des enfants), flotte au-dessus du sol."""
    p.shadow(x, floor, S * 0.42)
    if style == "A":
        p.rrect(x - S * 0.5, cy - S * 0.47, S, S * 0.94, S * 0.42, YELLOW)
    else:
        p.rrect(x - S * 0.5, cy - S * 0.5, S, S, S * 0.26, YELLOW)
    for sx in (-1, 1):   # petits bras
        p.capsule(x + sx * S * 0.5, cy + S * 0.08, x + sx * S * 0.66, cy - S * 0.06, S * 0.12, YELLOW)
    # etincelle signature au-dessus
    c = p.c
    sx0, sy0 = x + S * 0.18, cy - S * 0.72
    c.set_source_rgb(*ORANGE)
    for k in range(4):
        a = k * math.pi / 2
        c.move_to(sx0, sy0)
        c.line_to(sx0 + math.cos(a + 0.35) * S * 0.05, sy0 + math.sin(a + 0.35) * S * 0.05)
        c.line_to(sx0 + math.cos(a) * S * 0.14, sy0 + math.sin(a) * S * 0.14)
        c.line_to(sx0 + math.cos(a - 0.35) * S * 0.05, sy0 + math.sin(a - 0.35) * S * 0.05)
        c.close_path()
    c.fill()
    p.face(x, cy - S * 0.04, S * 0.5, mouth="open")


# ---------------------------------------------------------------- la planche
def text(draw, xy, s, size, color, font, anchor="mm"):
    f = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    rtl = any("؀" <= ch <= "ۿ" for ch in s)
    kw = {"direction": "rtl", "language": "ar"} if rtl else {}
    draw.text(xy, s, font=f, fill=color, anchor=anchor, **kw)


def board(style, title, subtitle, W=1600, Hh=1000):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, Hh)
    c = cairo.Context(surf)
    c.set_source_rgb(1, 1, 1)
    c.paint()
    p = Pen(c, style)
    floor, KH = 760, 470
    # repères de hauteur
    c.set_source_rgba(*NAVY, 0.18)
    c.set_line_width(2)
    c.set_dash([10, 10])
    for y in (floor - KH,):
        c.move_to(90, y)
        c.line_to(W - 90, y)
        c.stroke()
    c.set_dash([])
    c.move_to(90, floor)
    c.line_to(W - 90, floor)
    c.set_source_rgba(*NAVY, 0.25)
    c.stroke()
    xs = {"rami": 1180, "ramzo": 800, "rima": 420}   # de droite a gauche : lecture arabe
    kid(p, xs["rami"], floor, KH, style, girl=False)
    kid(p, xs["rima"], floor, KH, style, girl=True)
    S = KH * 0.35
    ramzo(p, xs["ramzo"], floor - KH * 0.42, S, style, floor)
    buf = io.BytesIO()
    surf.write_to_png(buf)
    im = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    d = ImageDraw.Draw(im)
    text(d, (W / 2, 62), title, 46, (32, 51, 84), FONT_LAT, "mm")
    text(d, (W / 2, 112), subtitle, 26, (90, 100, 120), FONT_LAT2, "mm")
    text(d, (100, floor - KH - 16), "100 %", 20, (150, 160, 175), FONT_LAT2, "ls")
    text(d, (xs["ramzo"], floor - KH * 0.42 + KH * 0.35 / 2 + 70), "≈ 35 % de leur taille", 20, (150, 160, 175), FONT_LAT2, "mm")
    for key, ar, lat, col in (("rami", "رامي", "Rami", (32, 184, 176)), ("ramzo", "رمزو", "Ramzo", (230, 170, 0)),
                              ("rima", "ريما", "Rima", (255, 100, 133))):
        text(d, (xs[key], floor + 58), ar, 56, col, FONT_AR, "mm")
        text(d, (xs[key], floor + 112), lat, 28, (32, 51, 84), FONT_LAT, "mm")
    # test 32 x 32 : chaque personnage reduit a 32 px puis agrandi pour le voir
    d.rounded_rectangle((W - 380, 150, W - 70, 280), 18, fill=(240, 243, 247))
    text(d, (W - 225, 178), "Test 32 × 32 px", 22, (90, 100, 120), FONT_LAT2, "mm")
    crops = {"rami": (xs["rami"] - 170, floor - KH - 40, xs["rami"] + 170, floor + 10),
             "ramzo": (xs["ramzo"] - 140, floor - KH * 0.42 - 150, xs["ramzo"] + 140, floor - KH * 0.42 + 130),
             "rima": (xs["rima"] - 170, floor - KH - 40, xs["rima"] + 170, floor + 10)}
    for k, key in enumerate(("rima", "ramzo", "rami")):
        cr = im.crop(crops[key])
        side = max(cr.size)
        sq = Image.new("RGB", (side, side), (255, 255, 255))
        sq.paste(cr, ((side - cr.width) // 2, (side - cr.height) // 2))
        tiny = sq.resize((32, 32), Image.LANCZOS).resize((72, 72), Image.NEAREST)
        im.paste(tiny, (W - 357 + k * 96, 198))
    return im


def main():
    a = board("A", "Piste A : Flat 2D", "Couleurs unies, aucun volume, le plus simple à animer")
    b = board("B", "Piste B : Soft 2.5D", "Volumes doux et mats. Rami = rectangle arrondi, Rima = ovale, Ramzo = carré arrondi")
    cc = board("C", "Piste C : Autocollant", "Mascottes 2D à gros contour, têtes plus grandes")
    for name, im in (("piste_A.png", a), ("piste_B.png", b), ("piste_C.png", cc)):
        im.save(os.path.join(OUT, name))
    sheet = Image.new("RGB", (1600, 3000 + 40), (236, 240, 245))
    for k, im in enumerate((a, b, cc)):
        sheet.paste(im, (0, k * 1020))
    sheet.save(os.path.join(OUT, "Rami Rima Ramzo - 3 pistes lineup.png"))
    print("ok")


if __name__ == "__main__":
    main()

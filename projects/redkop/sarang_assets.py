#!/usr/bin/env python3
"""Page Facebook Sarang (VEXO 3D) : photo de profil VEXO qui grimace et couverture countryballs.
Identite differente de Red Kop : fond violet / turquoise, pas de rouge, countryballs en relief."""
import math, os, random
import cairocffi as cairo
from PIL import Image
import rk, vexo
from rk import texte, WHITE, GOLD, INK, TITLE, BODY, hx

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
rk.polices()
VIOLET, TURQ, NUIT = hx("#7B3CFF"), hx("#00D1C1"), hx("#14102B")


def countryball(c, code, x, y, r, regard=0.0, sourire=True):
    """Balle 3D aux couleurs du drapeau : drapeau plaque dans le disque, ombre, reflet, yeux."""
    c.save()
    # ombre au sol
    g = cairo.RadialGradient(x, y + r * 0.95, 0, x, y + r * 0.95, r * 0.9)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.translate(x, y + r * 0.95); c.scale(1, 0.25); c.translate(-x, -(y + r * 0.95))
    c.set_source(g); c.arc(x, y + r * 0.95, r * 0.9, 0, 2 * math.pi); c.fill(); c.restore()
    # drapeau dans le disque
    c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    fl = rk.flag_surface(code, int(r * 2.7), int(r * 2.0))
    c.set_source_surface(fl, x - r * 1.35, y - r); c.paint()
    # relief : assombrit les bords, eclaire le haut gauche
    sh = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r * 1.05)
    sh.add_color_stop_rgba(0, 1, 1, 1, 0.35); sh.add_color_stop_rgba(0.45, 1, 1, 1, 0)
    sh.add_color_stop_rgba(0.85, 0, 0, 0, 0.18); sh.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    c.set_source(sh); c.paint()
    c.restore()
    c.set_line_width(max(3, r * 0.05)); c.set_source_rgb(*INK); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    # yeux
    for sx in (-1, 1):
        ex, ey = x + sx * r * 0.32 + regard * r * 0.1, y - r * 0.1
        c.set_source_rgb(1, 1, 1); c.arc(ex, ey, r * 0.2, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(max(2, r * 0.03)); c.arc(ex, ey, r * 0.2, 0, 2 * math.pi); c.stroke()
        c.arc(ex + regard * r * 0.07, ey + r * 0.02, r * 0.09, 0, 2 * math.pi); c.fill()
    if sourire:
        c.set_line_width(max(3, r * 0.05)); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(x, y + r * 0.22, r * 0.25, 0.4, math.pi - 0.4); c.stroke()


def profil():
    n = 1080
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, n, n)
    g.add_color_stop_rgb(0, *VIOLET); g.add_color_stop_rgb(1, *TURQ)
    c.set_source(g); c.paint()
    c.save(); c.translate(n / 2, n / 2); c.arc(0, 0, n * 0.43, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*NUIT); c.paint()
    vexo.vexo(c, 0, 470, 1.55, "salut", t=0.3, accent=VIOLET, humeur="grimace")
    c.restore()
    p = os.path.join(OUT, "_p.png"); s.write_to_png(p)
    out = os.path.join(OUT, "sarang_profil_vexo.jpg")
    Image.open(p).convert("RGB").save(out, quality=93); os.remove(p)
    return out


def couverture():
    w, h = 1640, 924
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    # ciel
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *NUIT); g.add_color_stop_rgb(0.55, *VIOLET); g.add_color_stop_rgb(1, *rk.lerp(TURQ, NUIT, 0.3))
    c.set_source(g); c.paint()
    random.seed(7)
    for _ in range(90):  # etoiles
        c.set_source_rgba(1, 1, 1, random.uniform(0.2, 0.8))
        c.arc(random.uniform(0, w), random.uniform(0, h * 0.45), random.uniform(1, 3), 0, 2 * math.pi); c.fill()
    # piste en perspective
    hz, vx = 470, w / 2
    c.move_to(vx - 60, hz); c.line_to(vx + 60, hz); c.line_to(w + 300, h); c.line_to(-300, h); c.close_path()
    pg = cairo.LinearGradient(0, hz, 0, h)
    pg.add_color_stop_rgb(0, *rk.lerp(TURQ, NUIT, 0.5)); pg.add_color_stop_rgb(1, *rk.lerp(TURQ, WHITE, 0.1))
    c.set_source(pg); c.fill()
    for k in range(-3, 4):  # couloirs
        c.move_to(vx + k * 20, hz); c.line_to(vx + k * 330, h)
        c.set_source_rgba(1, 1, 1, 0.5 if k else 0.8); c.set_line_width(4); c.stroke()
    for k in range(1, 9):  # traits de vitesse
        y = hz + (h - hz) * (k / 9) ** 1.6
        c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(2 + k)
        c.move_to(0, y); c.line_to(w, y); c.stroke()
    # countryballs qui foncent (petits au loin, gros devant)
    balles = [("JP", 700, 520, 34), ("BR", 940, 525, 36), ("KE", 600, 580, 50), ("CA", 1060, 590, 52),
              ("NG", 470, 680, 78), ("IN", 1190, 690, 80), ("MX", 300, 815, 105), ("FR", 1360, 820, 108)]
    for code, x, y, r in balles:
        c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5)
        for d in (1, 2, 3):
            c.move_to(x - r - 14 * d, y - r * 0.4 + d * 10); c.line_to(x - r - 14 * d - r * 0.8, y - r * 0.4 + d * 10); c.stroke()
        countryball(c, code, x, y, r, regard=0.6)
    # VEXO au centre qui grimace et salue
    vexo.vexo(c, vx, 700, 0.62, "salut", t=0.3, accent=VIOLET, humeur="grimace")
    # titre
    texte(c, "FLAG GAMES", vx, 150, 150, WHITE, TITLE, stroke=16)
    rk.pastille(c, "COUNTRYBALLS  ·  RACES  ·  QUIZZES", vx, 270, 40, TURQ, INK, padx=30)
    texte(c, "A NEW GAME EVERY DAY WITH VEXO", vx, 345, 36, WHITE, BODY, stroke=6)
    p = os.path.join(OUT, "_c.png"); s.write_to_png(p)
    out = os.path.join(OUT, "sarang_couverture.jpg")
    Image.open(p).convert("RGB").save(out, quality=92); os.remove(p)
    return out


if __name__ == "__main__":
    print(profil()); print(couverture())

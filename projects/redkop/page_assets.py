#!/usr/bin/env python3
"""Photo de profil (VEXO) et couverture Facebook de la page, sans nom de page (nom a venir)."""
import math, os
import cairocffi as cairo
from PIL import Image
import rk, vexo
from rk import texte, WHITE, GOLD, INK, TITLE, BODY, LVL_COL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
rk.polices()


def profil():
    n = 1080
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    c.set_source_rgb(*rk.RED); c.paint()
    c.save(); c.translate(n / 2, n / 2); c.arc(0, 0, n * 0.43, 0, 2 * math.pi); c.clip()
    c.set_source_rgb(*rk.hx("#1B2030")); c.paint()
    vexo.vexo(c, 0, 470, 1.55, "malin", t=2.0, accent=rk.RED)
    c.restore()
    p = os.path.join(OUT, "_p.png"); s.write_to_png(p)
    Image.open(p).convert("RGB").save(os.path.join(OUT, "page_profil_vexo.jpg"), quality=93); os.remove(p)


def couverture():
    w, h = 1640, 924  # zone sure au centre (mobile coupe les cotes)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, w, h)
    g.add_color_stop_rgb(0, *rk.lerp(LVL_COL["EASY"], (0, 0, 0), 0.35))
    g.add_color_stop_rgb(0.35, *rk.lerp(LVL_COL["MEDIUM"], (0, 0, 0), 0.35))
    g.add_color_stop_rgb(0.7, *rk.lerp(LVL_COL["HARD"], (0, 0, 0), 0.35))
    g.add_color_stop_rgb(1, *rk.lerp(LVL_COL["IMPOSSIBLE"], (0, 0, 0), 0.35))
    c.set_source(g); c.paint()
    c.save(); c.translate(w / 2, h / 2)
    for k in range(0, 24, 2):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        c.move_to(0, 0); c.arc(0, 0, 1400, a0, a1); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.06); c.fill(); c.restore()
    # drapeaux de l'audience en eventail
    codes = [("BR", "EASY"), ("ZA", "EASY"), ("JP", "MEDIUM"), ("CA", "MEDIUM"), ("FR", "EASY"), ("IN", "MEDIUM"), ("MA", "HARD"), ("MX", "HARD")]  # chaine generale : drapeaux du monde entier
    fw, fh = 190, 142
    for k, (code, lvl) in enumerate(codes):
        x = 700 + (k % 4) * 215
        y = 455 + (k // 4) * 170
        c.save(); c.translate(x, y); c.rotate((-1) ** k * 0.05); c.translate(-x, -y)
        rk.carte(c, rk.flag_surface(code, fw, fh), x, y, fw, fh, ring=LVL_COL[lvl], border=7, r=14)
        c.restore()
    texte(c, "GUESS THE FLAG", 1010, 225, 110, WHITE, TITLE, stroke=14)
    rk.pastille(c, "EASY  >  MEDIUM  >  HARD  >  IMPOSSIBLE", 1010, 330, 36, GOLD, INK, padx=30)
    vexo.vexo(c, 300, 560, 0.82, "montre", t=1.2, accent=rk.RED, bouche=0.6)
    texte(c, "FLAGS OF THE WORLD  ·  A NEW CHALLENGE EVERY DAY", 1010, 740, 36, WHITE, BODY, stroke=5)
    p = os.path.join(OUT, "_c.png"); s.write_to_png(p)
    Image.open(p).convert("RGB").save(os.path.join(OUT, "page_couverture.jpg"), quality=92); os.remove(p)


profil(); couverture(); print("ok")

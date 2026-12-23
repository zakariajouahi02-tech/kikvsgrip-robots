#!/usr/bin/env python3
"""Banniere YouTube 2560x1440 de la chaine VEXO (jeux de drapeaux, plusieurs jeux).
Zone sure (visible partout, cell compris) : 1546x423 au centre. Le texte et VEXO restent dedans,
les drapeaux de deco debordent sur les cotes (ordi, tele)."""
import math, os
import cairocffi as cairo
from PIL import Image
import rk, vexo
from rk import texte, WHITE, GOLD, INK, TITLE, BODY, LVL_COL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
W, H = 2560, 1440
SX0, SY0, SW, SH = (W - 1546) // 2, (H - 423) // 2, 1546, 423  # zone sure
rk.polices()


def banniere(guide=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, 0)
    for k, lvl in enumerate(("EASY", "MEDIUM", "HARD", "IMPOSSIBLE")):
        g.add_color_stop_rgb(k / 3, *rk.lerp(LVL_COL[lvl], (0, 0, 0), 0.38))
    c.set_source(g); c.paint()
    # rayons
    c.save(); c.translate(W / 2, H / 2)
    for k in range(0, 36, 2):
        a0, a1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 1) / 36
        c.move_to(0, 0); c.arc(0, 0, 2000, a0, a1); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.06); c.fill(); c.restore()
    # vignette
    v = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1500)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    c.set_source(v); c.paint()

    # drapeaux de deco hors zone sure (monde entier)
    fw, fh = 170, 128
    deco = [
        # bande de l'ordi, a gauche et a droite de la zone sure
        ("BR", 150, 610, "EASY"), ("JP", 360, 560, "MEDIUM"), ("ZA", 250, 790, "EASY"), ("CA", 395, 860, "MEDIUM"),
        ("FR", 2165, 580, "EASY"), ("IN", 2380, 640, "MEDIUM"), ("MA", 2220, 810, "HARD"), ("MX", 2440, 880, "HARD"),
        # haut et bas (tele seulement)
        ("NG", 620, 300, "EASY"), ("KE", 1000, 240, "MEDIUM"), ("DE", 1400, 280, "EASY"), ("AR", 1800, 230, "MEDIUM"),
        ("GH", 2150, 330, "MEDIUM"), ("EG", 330, 330, "EASY"), ("KR", 2440, 300, "HARD"),
        ("CI", 650, 1140, "MEDIUM"), ("IT", 1050, 1200, "EASY"), ("SN", 1450, 1150, "HARD"), ("AU", 1850, 1210, "HARD"),
        ("RW", 2200, 1120, "HARD"), ("PT", 300, 1150, "MEDIUM"), ("BW", 2450, 1180, "IMPOSSIBLE"),
    ]
    for k, (code, x, y, lvl) in enumerate(deco):
        c.save(); c.translate(x, y); c.rotate((-1) ** k * 0.07); c.translate(-x, -y)
        rk.carte(c, rk.flag_surface(code, fw, fh), x, y, fw, fh, ring=LVL_COL[lvl], border=6, r=12)
        c.restore()

    # zone sure : VEXO a gauche, texte a droite
    vexo.vexo(c, SX0 + 175, SY0 + 238, 0.42, "montre", t=1.2, accent=rk.RED, bouche=0.6)
    cx = SX0 + 950
    texte(c, "FLAG GAMES", cx, SY0 + 92, 140, WHITE, TITLE, stroke=16)
    # les jeux de la chaine, aux couleurs des niveaux
    rangees = [[("GUESS THE FLAG", "EASY"), ("ODD ONE OUT", "MEDIUM"), ("ELIMINATION", "HARD")],
               [("LAST ONE STANDING", "IMPOSSIBLE"), ("+ MORE GAMES", None)]]
    for i, rang in enumerate(rangees):
        taille, pad, gap = 34, 28, 22
        c.select_font_face(BODY); c.set_font_size(taille)
        larg = [c.text_extents(t)[2] + 2 * pad for t, _ in rang]
        x = cx - (sum(larg) + gap * (len(rang) - 1)) / 2
        for (t, lvl), w in zip(rang, larg):
            bg = LVL_COL[lvl] if lvl else GOLD
            rk.pastille(c, t, x + w / 2, SY0 + 212 + i * 74, taille, bg, WHITE if lvl else INK, padx=pad)
            x += w + gap
    texte(c, "NEW GAMES EVERY DAY  ·  CAN YOU BEAT LEVEL 4?", cx, SY0 + 372, 36, WHITE, BODY, stroke=6)

    if guide:  # controle : zone sure et bande de l'ordi
        c.set_line_width(4); c.set_source_rgba(0, 1, 1, 0.9)
        c.rectangle(SX0, SY0, SW, SH); c.stroke()
        c.set_source_rgba(1, 1, 0, 0.9); c.rectangle(0, SY0, W, SH); c.stroke()
    nom = "banniere_youtube_guide.jpg" if guide else "banniere_youtube.jpg"
    p = os.path.join(OUT, "_b.png"); s.write_to_png(p)
    Image.open(p).convert("RGB").save(os.path.join(OUT, nom), quality=92); os.remove(p)
    return os.path.join(OUT, nom)


if __name__ == "__main__":
    print(banniere(guide=True)); print(banniere())

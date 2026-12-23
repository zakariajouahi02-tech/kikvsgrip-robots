#!/usr/bin/env python3
"""Couvertures « comic » avec VEXO (inspiration : miniatures de Kik vs Grip, mais identite Red Kop :
rayons rouges/or au lieu du bleu de Kik, VEXO au lieu de Kik et Grip, drapeaux exacts flag-icons)."""
import math, os
import cairocffi as cairo
from PIL import Image
import rk, vexo
from rk import texte, WHITE, GOLD, INK, TITLE, LVL_COL, hx

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
W, H = 1080, 1920
JAUNE = hx("#FFE14D")
rk.polices()


def fond_comic(c, col1, col2):
    g = cairo.RadialGradient(W / 2, 900, 50, W / 2, 900, 1300)
    g.add_color_stop_rgb(0, *col1); g.add_color_stop_rgb(1, *col2)
    c.set_source(g); c.paint()
    c.save(); c.translate(W / 2, 900)
    for k in range(0, 28, 2):
        a0, a1 = 2 * math.pi * k / 28, 2 * math.pi * (k + 1) / 28
        c.move_to(0, 0); c.arc(0, 0, 1800, a0, a1); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.13); c.fill(); c.restore()
    c.set_source_rgba(0, 0, 0, 0.10)  # trame de points (comic)
    for y in range(0, H, 22):
        for x in range((y // 22) % 2 * 11, W, 22):
            c.arc(x, y, 3.2, 0, 2 * math.pi); c.fill()


def titre(c, l1, l2, y=230, s1=130, s2=150):
    for (txt, yy, sz, col) in ((l1, y, s1, WHITE), (l2, y + s1 * 0.95 + 20, s2, JAUNE)):
        c.save(); c.translate(W / 2, yy); c.rotate(-0.035)
        texte(c, txt, 8, 10, sz, (0, 0, 0), TITLE, stroke=34, stroke_col=(0, 0, 0), maxw=W - 60)
        texte(c, txt, 0, 0, sz, col, TITLE, stroke=26, stroke_col=(0, 0, 0), maxw=W - 60)
        c.restore()


def eclairs(c, x, y, r, n=5, a0=-2.6, a1=-0.5):
    c.set_source_rgb(*JAUNE); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        a = a0 + (a1 - a0) * k / (n - 1)
        c.move_to(x + r * math.cos(a), y + r * math.sin(a))
        c.line_to(x + (r + 60) * math.cos(a), y + (r + 60) * math.sin(a)); c.stroke()


def loupe(c, x, y, r, surf=None, zoom_box=None):
    c.save()
    c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x + r * 0.72, y + r * 0.72); c.line_to(x + r * 1.45, y + r * 1.45); c.stroke()
    c.arc(x, y, r, 0, 2 * math.pi); c.clip()
    if surf is not None:
        c.save(); c.translate(x - r, y - r); c.scale(2 * r / surf.get_width(), 2 * r / surf.get_height())
        c.set_source_surface(surf, 0, 0); c.paint(); c.restore()
    c.set_source_rgba(1, 1, 1, 0.18); c.arc(x - r * 0.35, y - r * 0.35, r * 0.45, 0, 2 * math.pi); c.fill()
    c.restore()
    c.set_source_rgb(0.85, 0.87, 0.9); c.set_line_width(20); c.arc(x, y, r, 0, 2 * math.pi); c.stroke()
    c.set_source_rgb(0, 0, 0); c.set_line_width(6); c.arc(x, y, r + 12, 0, 2 * math.pi); c.stroke()


def tampon(c, txt, x, y, ang=-0.18, sz=110):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.select_font_face(TITLE); c.set_font_size(sz)
    w = c.text_extents(txt)[2]
    c.set_source_rgb(*WHITE); rk.rrect(c, -w / 2 - 40, -sz * 0.75, w + 80, sz * 1.5, 26); c.fill()
    c.set_source_rgb(*rk.RED); c.set_line_width(14); rk.rrect(c, -w / 2 - 28, -sz * 0.64, w + 56, sz * 1.28, 20); c.stroke()
    texte(c, txt, 0, 4, sz, rk.RED, TITLE)
    c.restore()


def carte_drapeau(c, code, x, y, w, ang=0.0, ring=WHITE):
    h = w * 3 / 4
    c.save(); c.translate(x, y); c.rotate(ang); c.translate(-x, -y)
    c.set_source_rgb(0, 0, 0); rk.rrect(c, x - w / 2 - 16, y - h / 2 - 16, w + 32, h + 32, 34); c.fill()
    rk.carte(c, rk.flag_surface(code, int(w), int(h)), x, y, w, h, ring=ring, border=10, r=24)
    c.restore()


def sauver(s, nom):
    p = os.path.join(OUT, "_x.png"); s.write_to_png(p)
    Image.open(p).convert("RGB").save(os.path.join(OUT, nom), quality=92); os.remove(p)


def c1():  # Guess the Flag, 4 niveaux
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#FF5A3C"), hx("#7A0A1E"))
    titre(c, "CAN YOU PASS", "ALL 4 LEVELS?")
    carte_drapeau(c, "ZA", 560, 860, 720, -0.06, LVL_COL["EASY"])
    tampon(c, "LEVEL 4?", 300, 1190, -0.2, 96)
    vexo.vexo(c, 820, 1520, 1.05, "malin", t=2.0, accent=rk.RED)
    eclairs(c, 820, 1235, 230)
    sauver(s, "couv_01_gf_voix.jpg")


def c2():  # Odd flag sosies
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#FFB02E"), hx("#8A3B00"))
    titre(c, "WHICH ONE ISN'T", "CAMEROON?", s1=112, s2=150)
    for k, (x, y) in enumerate([(300, 760), (720, 760), (300, 1090), (720, 1090)]):
        carte_drapeau(c, "CM", x, y, 360, (-1) ** k * 0.05)
    loupe(c, 760, 1110, 150, rk.flag_surface("CM", 400, 300))
    vexo.vexo(c, 250, 1600, 0.95, "pense", t=1.0, accent=LVL_COL["MEDIUM"])
    eclairs(c, 250, 1345, 210, a0=-2.4, a1=-0.8)
    sauver(s, "couv_02_of_voix.jpg")


def c3():  # Guess the Flag Maroc, 3 secondes
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#2BD576"), hx("#064A2A"))
    titre(c, "GUESS THE FLAG", "IN 3 SECONDS!", s1=118, s2=140)
    carte_drapeau(c, "MA", 540, 870, 760, 0.05, WHITE)
    c.save(); c.translate(870, 640)
    c.set_source_rgb(0, 0, 0); c.arc(0, 0, 118, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*rk.RED); c.arc(0, 0, 104, 0, 2 * math.pi); c.fill()
    texte(c, "3", 0, 6, 150, WHITE, TITLE, stroke=12); c.restore()
    vexo.vexo(c, 300, 1560, 1.0, "choc", t=1.0, accent=LVL_COL["EASY"])
    eclairs(c, 300, 1275, 220)
    sauver(s, "couv_03_gf_maroc.jpg")


def c4():  # Odd flag Algerie, un faux
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#A25CFF"), hx("#2A0B5C"))
    titre(c, "ONE FLAG", "IS FAKE!", s1=140, s2=170)
    for k, (x, y) in enumerate([(300, 800), (720, 800), (300, 1130), (720, 1130)]):
        carte_drapeau(c, "DZ", x, y, 360, (-1) ** (k + 1) * 0.05)
    tampon(c, "FIND IT!", 540, 965, -0.12, 92)
    vexo.vexo(c, 250, 1620, 0.95, "montre", t=1.2, accent=LVL_COL["IMPOSSIBLE"], bouche=0.5)
    eclairs(c, 250, 1360, 210)
    sauver(s, "couv_04_of_algerie.jpg")


def c5():  # Guess the Flag rapide (6 drapeaux x 2 s), on montre le dernier (Eswatini) sans le nom
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#FF5A3C"), hx("#7A0A1E"))
    titre(c, "6 FLAGS.", "2 SECONDS EACH!", s1=150, s2=118)
    carte_drapeau(c, "SZ", 560, 880, 720, -0.05, LVL_COL["IMPOSSIBLE"])
    tampon(c, "IMPOSSIBLE?", 300, 1260, -0.18, 74)
    vexo.vexo(c, 820, 1540, 1.0, "choc", t=1.0, accent=rk.RED)
    eclairs(c, 820, 1260, 220)
    sauver(s, "couv_05_gf_rapide.jpg")


def c6():  # Odd flag rapide, sosies du monde (Italie / Irlande)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    fond_comic(c, hx("#2BD576"), hx("#064A2A"))
    titre(c, "ONE OF THESE", "ISN'T ITALY!", s1=120, s2=150)
    for k, (x, y, code) in enumerate([(300, 780, "IT"), (720, 780, "IE"), (300, 1110, "IT"), (720, 1110, "IT")]):
        carte_drapeau(c, code, x, y, 360, (-1) ** k * 0.05)
    tampon(c, "3 SECONDS!", 540, 950, -0.12, 88)
    vexo.vexo(c, 250, 1620, 0.95, "pense", t=1.0, accent=LVL_COL["EASY"])
    eclairs(c, 250, 1360, 210, a0=-2.4, a1=-0.8)
    sauver(s, "couv_06_of_rapide.jpg")


if __name__ == "__main__":
    import sys
    if "rapide" in sys.argv:
        c5(); c6(); print("ok"); sys.exit()
    for f in (c1, c2, c3, c4):
        f()
    ims = [Image.open(os.path.join(OUT, n)).resize((405, 720)) for n in
           ("couv_01_gf_voix.jpg", "couv_02_of_voix.jpg", "couv_03_gf_maroc.jpg", "couv_04_of_algerie.jpg")]
    sh = Image.new("RGB", (415 * 4 + 10, 730), (20, 20, 28))
    for k, im in enumerate(ims):
        sh.paste(im, (10 + k * 415, 5))
    sh.save(os.path.join(OUT, "couvertures_vexo_4.jpg"), quality=88)
    print("ok")

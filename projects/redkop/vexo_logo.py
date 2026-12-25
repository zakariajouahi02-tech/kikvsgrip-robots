#!/usr/bin/env python3
"""Logo VEXO style « mascotte de chaine quiz » : VEXO qui grimace, gros contour sombre, reflets brillants,
ciel turquoise avec nuages, et mot-symbole VEXO en lettres 3D gonflees. Inspire du style Quiz Monster,
sans rien reprendre de leur personnage : c'est notre robot."""
import math, os
import cairocffi as cairo
from PIL import Image, ImageFilter, ImageChops
import rk, vexo
from rk import hx

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
rk.polices()
CONTOUR = (20, 24, 48)
VIOLET = hx("#7B3CFF")


def ciel(c, w, h, cy_soleil=0.42):
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, *hx("#5FD0DB")); g.add_color_stop_rgb(1, *hx("#BDF3F6"))
    c.set_source(g); c.paint()
    s = cairo.RadialGradient(w * 0.5, h * cy_soleil, 0, w * 0.5, h * cy_soleil, w * 0.42)
    s.add_color_stop_rgba(0, 1, 1, 1, 0.75); s.add_color_stop_rgba(0.6, 1, 1, 1, 0.25); s.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(s); c.paint()


def nuage(c, x, y, k):
    c.set_source_rgb(1, 1, 1)
    for dx, dy, r in ((0, 0, 1.0), (-1.1, 0.25, 0.75), (1.1, 0.25, 0.8), (-0.5, -0.45, 0.7), (0.55, -0.4, 0.75)):
        c.arc(x + dx * k, y + dy * k, r * k, 0, 2 * math.pi); c.fill()
    c.rectangle(x - 1.6 * k, y + 0.2 * k, 3.3 * k, 0.8 * k); c.fill()


def vexo_cartoon(n, s, x, y, pose="salut", t=0.3):
    """VEXO sur fond transparent avec un gros contour sombre (style mascotte) et des reflets."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(surf)
    vexo.vexo(c, x, y, s, pose, t=t, accent=VIOLET, humeur="grimace")
    p = os.path.join(OUT, "_v.png"); surf.write_to_png(p)
    im = Image.open(p).convert("RGBA"); os.remove(p)
    a = im.split()[3].point(lambda v: 255 if v > 20 else 0)
    ep = max(9, int(n * 0.022)) | 1
    halo = a.filter(ImageFilter.MaxFilter(ep)).filter(ImageFilter.MaxFilter(ep))
    contour = Image.new("RGBA", im.size, CONTOUR + (0,)); contour.putalpha(halo)
    ombre = contour.copy(); ombre.putalpha(halo.point(lambda v: v * 0.35))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(ombre, (int(n * 0.012), int(n * 0.018)))
    out.alpha_composite(contour); out.alpha_composite(im)
    return out


def profil():
    n = 1080
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    ciel(c, n, n)
    nuage(c, 170, 300, 55); nuage(c, 900, 230, 45); nuage(c, 150, 820, 70); nuage(c, 940, 860, 80)
    p = os.path.join(OUT, "_b.png"); s.write_to_png(p)
    fond = Image.open(p).convert("RGBA"); os.remove(p)
    fond.alpha_composite(vexo_cartoon(n, 0.98, n / 2, 590))
    out = os.path.join(OUT, "vexo_logo_profil.jpg")
    fond.convert("RGB").save(out, quality=94)
    return out


def mot(txt, taille, haut, bas, w, h):
    """Lettres gonflees 3D : relief sombre en dessous, contour epais, degrade, reflet blanc."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.select_font_face(rk.TITLE); c.set_font_size(taille)
    xb, yb, tw, th, _, _ = c.text_extents(txt)
    x0, y0 = (w - tw) / 2 - xb, (h - th) / 2 - yb
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for d in range(int(taille * 0.12), 0, -2):  # extrusion
        c.move_to(x0, y0 + d); c.text_path(txt)
        c.set_source_rgb(*rk.lerp(bas, (0, 0, 0), 0.55)); c.set_line_width(taille * 0.16); c.stroke_preserve(); c.fill()
    c.move_to(x0, y0); c.text_path(txt)
    c.set_source_rgb(*[v / 255 for v in CONTOUR]); c.set_line_width(taille * 0.16); c.stroke()
    c.move_to(x0, y0); c.text_path(txt)
    g = cairo.LinearGradient(0, y0 - th, 0, y0)
    g.add_color_stop_rgb(0, *haut); g.add_color_stop_rgb(1, *bas)
    c.set_source(g); c.fill()
    c.save(); c.move_to(x0, y0); c.text_path(txt); c.clip()  # reflet
    c.set_source_rgba(1, 1, 1, 0.45); c.rectangle(0, y0 - th, w, th * 0.33); c.fill(); c.restore()
    p = os.path.join(OUT, "_m.png"); s.write_to_png(p)
    im = Image.open(p).convert("RGBA"); os.remove(p)
    return im


def logo_complet():
    """Logo horizontal pour couvertures et bannieres : VEXO + mot-symbole VEXO / FLAG GAMES (fond transparent)."""
    w, h = 1800, 760
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(vexo_cartoon(760, 0.82, 380, 420), (0, 0))
    out.alpha_composite(mot("VEXO", 300, hx("#7CF0FF"), hx("#1E7BFF"), 1100, 400), (660, 20))
    out.alpha_composite(mot("FLAG GAMES", 150, hx("#B8FF5C"), hx("#2FBF3A"), 1100, 300), (660, 380))
    path = os.path.join(OUT, "vexo_logo_complet.png"); out.save(path)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); ciel(c, w, h, 0.5)
    nuage(c, 120, 120, 40); nuage(c, 1680, 640, 55); nuage(c, 1650, 110, 35)
    p = os.path.join(OUT, "_f.png"); s.write_to_png(p)
    fond = Image.open(p).convert("RGBA"); os.remove(p); fond.alpha_composite(out)
    apercu = os.path.join(OUT, "vexo_logo_complet_ciel.jpg"); fond.convert("RGB").save(apercu, quality=92)
    return path, apercu


if __name__ == "__main__":
    print(profil()); print(logo_complet())

"""Dessins pour les videos Canada : feuille d'erable, cedre, drapeaux, rondelle, trophee."""
import math

from PIL import Image, ImageDraw

RED_CA = (213, 43, 30)
WHITE = (255, 255, 255)

# Feuille d'erable du drapeau canadien (trace officiel simplifie, arcs remplaces par des droites),
# dans un drapeau de 9600 x 4800 ; centre du drapeau a x = 4800.
_LEAF_STEPS = [(-45, -863), (111, -98), (859, 151), (-116, -320), (20, -73), (941, -762), (-212, -99), (-34, -79),
               (186, -572), (-542, 115), (-73, -38), (-105, -247), (-423, 454), (-111, -57), (204, -1052),
               (-327, 189), (-91, -27), (-332, -652), (-332, 652), (-91, 27), (-327, -189), (204, 1052),
               (-111, 57), (-423, -454), (-105, 247), (-73, 38), (-542, -115), (186, 572), (-34, 79), (-212, 99),
               (941, 762), (20, 73), (-116, 320), (859, -151), (111, 98), (-45, 863)]


def leaf_points():
    x, y = 4890, 4430
    pts = [(x, y)]
    for dx, dy in _LEAF_STEPS:
        x, y = x + dx, y + dy
        pts.append((x, y))
    return pts


def draw_leaf(d, cx, cy, h, col=RED_CA):
    """Feuille centree sur (cx, cy), de hauteur h (la feuille fait 4030 unites de haut, de y=400 a 4430)."""
    s = h / 4030
    ymid = (400 + 4430) / 2
    d.polygon([(cx + (px - 4800) * s, cy + (py - ymid) * s) for px, py in leaf_points()], fill=col)


def draw_cedar(d, cx, cy, h, green=(0, 166, 81), trunk=(120, 80, 40)):
    """Cedre stylise (etages plats) centre sur (cx, cy), de hauteur h."""
    tiers = [(0.95, 0.30), (0.80, 0.12), (0.62, -0.06), (0.42, -0.24), (0.22, -0.40)]
    w = h * 1.25
    d.rectangle((cx - h * 0.05, cy + h * 0.25, cx + h * 0.05, cy + h * 0.5), fill=trunk)
    for k, (fw, fy) in enumerate(tiers):
        tw = w * fw / 2
        y = cy + fy * h
        d.polygon([(cx - tw, y + h * 0.07), (cx, y - h * 0.16), (cx + tw, y + h * 0.07)], fill=green)
    d.polygon([(cx - w * 0.06, cy - h * 0.40), (cx, cy - h * 0.5), (cx + w * 0.06, cy - h * 0.40)], fill=green)


def morph_flag(w, h, white_frac, angle, leaf, cedar, red=RED_CA, ss=2):
    """Drapeau a 3 bandes rouge-blanc-rouge : angle 0 = bandes verticales, 90 = horizontales.
    white_frac = part de la bande blanche (0.5 Canada et Liban, 1/3 Perou et Autriche) ;
    leaf / cedar = taille de la feuille ou du cedre (0 a 1)."""
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), red)
    d = ImageDraw.Draw(im)
    a = math.radians(angle)
    s = math.sin(a) ** 2
    thick = white_frac * (W2 * (1 - s) + H2 * s)
    L = 3 * max(W2, H2)
    dx, dy = math.sin(a), math.cos(a)  # sens de la bande
    nx, ny = math.cos(a), -math.sin(a)  # epaisseur
    cx, cy = W2 / 2, H2 / 2
    d.polygon([(cx + dx * L / 2 + nx * thick / 2, cy + dy * L / 2 + ny * thick / 2),
               (cx + dx * L / 2 - nx * thick / 2, cy + dy * L / 2 - ny * thick / 2),
               (cx - dx * L / 2 - nx * thick / 2, cy - dy * L / 2 - ny * thick / 2),
               (cx - dx * L / 2 + nx * thick / 2, cy - dy * L / 2 + ny * thick / 2)], fill=WHITE)
    if leaf > 0.01:
        draw_leaf(d, cx, cy + H2 * 0.02, H2 * 0.80 * leaf, red)
    if cedar > 0.01:
        draw_cedar(d, cx, cy, H2 * 0.42 * cedar)
    return im.resize((w, h), Image.LANCZOS)


def canada(w, h):
    return morph_flag(w, h, 0.5, 0, 1, 0)


def peru(w, h):
    return morph_flag(w, h, 1 / 3, 0, 0, 0, red=(217, 16, 35))


def austria(w, h):
    return morph_flag(w, h, 1 / 3, 90, 0, 0, red=(200, 16, 46))


def lebanon(w, h):
    return morph_flag(w, h, 0.5, 90, 0, 1, red=(237, 28, 36))


def qatar(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), (138, 21, 56))
    d = ImageDraw.Draw(im)
    xw = W2 * 0.30
    n = 9
    pts = [(0, 0), (xw, 0)]
    for k in range(n):
        y0 = H2 * k / n
        pts += [(xw + W2 * 0.08, y0 + H2 / n / 2), (xw, y0 + H2 / n)]
    pts += [(0, H2)]
    d.polygon(pts, fill=WHITE)
    return im.resize((w, h), Image.LANCZOS)


def morocco(w, h, ss=2):
    W2, H2 = w * ss, h * ss
    im = Image.new("RGB", (W2, H2), (193, 39, 45))
    d = ImageDraw.Draw(im)
    r = H2 * 0.30
    cx, cy = W2 / 2, H2 / 2 + r * 0.08
    p = [(cx + r * math.cos(math.radians(-90 + 144 * k)), cy + r * math.sin(math.radians(-90 + 144 * k)))
         for k in range(6)]
    d.line(p, fill=(0, 98, 51), width=max(2, int(H2 * 0.05)), joint="curve")
    return im.resize((w, h), Image.LANCZOS)


def puck(w=150):
    h = int(w * 0.55)
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W2, H2 = w * 2, h * 2
    d.rectangle((6, H2 * 0.30, W2 - 6, H2 * 0.70), fill=(20, 20, 24, 255))
    d.ellipse((6, H2 * 0.40, W2 - 6, H2 - 6), fill=(20, 20, 24, 255), outline=(255, 255, 255, 255), width=6)
    d.ellipse((6, 6, W2 - 6, H2 * 0.60), fill=(48, 48, 56, 255), outline=(255, 255, 255, 255), width=6)
    return im.resize((w, h), Image.LANCZOS)


def trophy(col=(246, 196, 48), w=70, h=74):
    im = Image.new("RGBA", (2 * w, 2 * h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o, c = (60, 40, 10, 255), col + (255,)
    d.arc((4, 22, 56, 90), 90, 270, fill=o, width=16)
    d.arc((84, 22, 136, 90), 270, 90, fill=o, width=16)
    d.arc((8, 26, 52, 86), 90, 270, fill=c, width=8)
    d.arc((88, 26, 132, 86), 270, 90, fill=c, width=8)
    d.chord((24, -40, 116, 96), 0, 180, fill=c, outline=o, width=6)
    d.rectangle((24, 10, 116, 28), fill=c)
    d.line((24, 10, 116, 10), fill=o, width=6)
    d.rectangle((60, 94, 80, 118), fill=c, outline=o, width=5)
    d.rounded_rectangle((36, 116, 104, 144), 8, fill=c, outline=o, width=6)
    return im.resize((w, h), Image.LANCZOS)


if __name__ == "__main__":
    sheet = Image.new("RGB", (1300, 700), (120, 180, 240))
    for k, (fn, size) in enumerate([(canada, (420, 210)), (peru, (300, 200)), (austria, (300, 200)),
                                    (lebanon, (300, 200)), (qatar, (300, 120)), (morocco, (300, 200))]):
        im = fn(*size)
        sheet.paste(im, (20 + (k % 3) * 430, 20 + (k // 3) * 300))
    p = puck(200)
    sheet.paste(p, (1000, 600 - p.height), p)
    t = trophy()
    sheet.paste(t, (1200, 600 - t.height), t)
    for k, ang in enumerate((0, 30, 60, 90)):
        im = morph_flag(200, 100, 0.5 - k * 0.04, ang, max(0, 1 - k), 0)
        sheet.paste(im, (20 + k * 220, 560))
    sheet.save("/tmp/ca_art.jpg", quality=88)
    print("ok")

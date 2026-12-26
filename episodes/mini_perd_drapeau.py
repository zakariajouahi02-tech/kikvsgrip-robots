"""Miniature 9:16 style « WHICH COUNTRIES LOSE THEIR FLAG? » (references de Zak : CROSS, ANIMAL), 100 % code.
Drapeau qui se defait en pixels -> fleche -> drapeau vide « ? », globe, Kik (choque) et Grip (qui pointe).
Usage : python3 mini_perd_drapeau.py <code_pays> "<MOT...>" sortie.jpg [r,g,b] [article]
Jamais un pays de pays_exclus sur la miniature.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mini_disparait as M  # noqa: E402

W, H = 1080, 1920
YEL, WHITE, BLACK, RED = (255, 222, 0), (255, 255, 255), (12, 12, 20), (226, 30, 40)
EXCLUS = {"IR", "IQ", "SY", "AF", "RU", "BY", "UA", "KP", "CN", "TW", "CU", "VE", "IL", "PS", "RS", "XK", "TR", "PK"}


def pilule(img, cx, cy, lignes, w, h):
    """Pastille jaune a contour noir, lignes = [(texte, taille, couleur)]."""
    p = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((14, 18, w + 14, h + 18), radius=h // 2 if len(lignes) == 1 else 70, fill=(0, 0, 0, 120))
    d.rounded_rectangle((0, 0, w, h), radius=h // 2 if len(lignes) == 1 else 70, fill=BLACK)
    d.rounded_rectangle((12, 12, w - 12, h - 12), radius=(h // 2 if len(lignes) == 1 else 70) - 12, fill=YEL)
    img.paste(p, (int(cx - w / 2), int(cy - h / 2)), p)
    tot = sum(s for _, s, _ in lignes) * 1.02
    y = cy - tot / 2
    d = ImageDraw.Draw(img)
    for t, s, c in lignes:
        d.text((cx, y + s / 2 + 4), t, font=M.ImageFont.truetype(M.FONT, s), fill=c, anchor="mm",
               stroke_width=3 if c == BLACK else 6, stroke_fill=YEL if c == BLACK else BLACK)
        y += s * 1.02


def drapeau_pixels(code, w, h):
    """Le drapeau, legerement ondule, qui se defait en carres vers la droite."""
    fl = M.FD.flag_img(code, w).convert("RGBA").resize((w, h))
    out = Image.new("RGBA", (w + 260, h + 80), (0, 0, 0, 0))
    # ondulation verticale douce
    for x in range(w):
        dy = int(14 * math.sin(x / w * math.pi * 1.6))
        out.paste(fl.crop((x, 0, x + 1, h)), (x, 40 + dy))
    # contour blanc + noir
    a = out.split()[3]
    bord = Image.new("RGBA", out.size, (0, 0, 0, 0))
    bord.paste(BLACK, (0, 0), a.filter(ImageFilter.MaxFilter(19)))
    blanc = Image.new("RGBA", out.size, (0, 0, 0, 0))
    blanc.paste(WHITE, (0, 0), a.filter(ImageFilter.MaxFilter(11)))
    base = Image.alpha_composite(bord, blanc)
    base = Image.alpha_composite(base, out)
    # la partie droite se defait : on efface en degrade et on lache des carres de couleur
    rnd = random.Random(4)
    d = ImageDraw.Draw(base)
    x0 = int(w * 0.62)
    px = base.load()
    for x in range(x0, w + 30):
        f = (x - x0) / (w + 30 - x0)
        for y in range(0, base.height):
            if px[x, y][3] and rnd.random() < f * 1.15:
                px[x, y] = (0, 0, 0, 0)
    src = fl.load()
    for _ in range(90):
        x = rnd.uniform(x0, w + 230)
        y = rnd.uniform(30, h + 50)
        s = rnd.choice((14, 18, 22, 28))
        c = src[min(w - 1, int(rnd.uniform(x0, w - 1))), min(h - 1, max(0, int(y - 40)))]
        if rnd.random() < 0.35:
            c = (255, 255, 255, 255)
        d.rectangle((x, y, x + s, y + s), fill=c[:3] + (int(255 * (1 - (x - x0) / 330 * 0.6)),))
    return base


def drapeau_vide(w, h):
    im = Image.new("RGBA", (w + 40, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts_h = [(20 + x, 40 + 14 * math.sin(x / w * math.pi * 1.6)) for x in range(0, w + 1, 6)]
    pts_b = [(20 + x, 40 + h + 14 * math.sin(x / w * math.pi * 1.6)) for x in range(w, -1, -6)]
    d.polygon(pts_h + pts_b, fill=(20, 70, 200, 230))
    poly = pts_h + pts_b + [pts_h[0]]
    for (xa, ya), (xb, yb) in zip(poly, poly[1:]):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(L / 9))
        for k in range(n):
            if k % 2 == 0:
                t0, t1 = k / n, min(1, (k + 1) / n)
                d.line((xa + (xb - xa) * t0, ya + (yb - ya) * t0, xa + (xb - xa) * t1, ya + (yb - ya) * t1), fill=WHITE, width=7)
    M.texte(im, (20 + w / 2, 40 + h / 2), "?", 200, WHITE, ep=10)
    return im


def fleche(img, x0, y0, x1, y1):
    d = ImageDraw.Draw(img)
    cx, cy = (x0 + x1) / 2, max(y0, y1) + 90
    pts = []
    for i in range(41):
        t = i / 40
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    ang = math.atan2(pts[-1][1] - pts[-5][1], pts[-1][0] - pts[-5][0])
    for col, g in ((BLACK, 10), (YEL, 0)):
        for (xa, ya), (xb, yb) in zip(pts[:-6], pts[1:-5]):
            d.line((xa, ya, xb, yb), fill=col, width=30 + 2 * g)
        hx, hy = x1 - 50 * math.cos(ang), y1 - 50 * math.sin(ang)
        d.polygon([(x1 + g * math.cos(ang), y1 + g * math.sin(ang)),
                   (hx + (48 + g) * math.cos(ang + 1.57), hy + (48 + g) * math.sin(ang + 1.57)),
                   (hx + (48 + g) * math.cos(ang - 1.57), hy + (48 + g) * math.sin(ang - 1.57))], fill=col)


def eclairs(d, cx, cy, r, a0, a1, n=3, col=YEL):
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * k / max(1, n - 1))
        x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
        x1, y1 = cx + (r + 70) * math.cos(a), cy + (r + 70) * math.sin(a)
        d.line((x0, y0, x1, y1), fill=BLACK, width=30)
        d.line((x0, y0, x1, y1), fill=col, width=18)


def main(code, mot, out, coul=YEL, article="HAS"):
    assert code.upper() not in EXCLUS, "pays exclu"
    img = M.fond().convert("RGBA")
    # titre
    titre = os.environ.get("TITRE") or f"IF YOUR FLAG {article}"
    M.texte(img, (W / 2, 140), titre, 104 if len(titre) < 18 else 88, WHITE, ep=14)
    # coup de pinceau rouge derriere le mot
    br = Image.new("RGBA", (1000, 220), (0, 0, 0, 0))
    bd = ImageDraw.Draw(br)
    rnd = random.Random(2)
    for k in range(26):
        y = 40 + k * 5.5
        bd.line((20 + rnd.uniform(0, 40), y, 980 - rnd.uniform(0, 40), y + rnd.uniform(-6, 6)), fill=(220, 20, 30, 235), width=12)
    br = br.rotate(-2, resample=Image.BICUBIC, expand=True)
    img.paste(br, (int(W / 2 - br.width / 2), 190), br)
    M.texte(img, (W / 2, 300), mot, 170 if len(mot) < 9 else (140 if len(mot) < 13 else 112), coul, ep=18)
    pilule(img, W / 2, 470, [("IT DISAPPEARS!", 110, BLACK)], 960, 170)
    # globe en bas
    g = M.globe(470, 15, 25)
    img.paste(g, (int(W / 2 - g.width / 2), 1180), g)
    # drapeau qui se defait -> fleche -> drapeau vide
    fl = drapeau_pixels(code, 470, 330)
    img.paste(fl, (40, 640), fl)
    vide = drapeau_vide(330, 250)
    img.paste(vide, (680, 660), vide)
    fleche(img, 470, 900, 690, 830)
    d = ImageDraw.Draw(img)
    eclairs(d, 290, 830, 300, 200, 250)
    eclairs(d, 850, 800, 230, 290, 340)
    # Kik a gauche, Grip a droite (il pointe vers le centre)
    kk = Image.open(os.path.join(HERE, "assets_zombie", "kik_sneakers.png")).convert("RGBA")
    gg = Image.open(os.path.join(HERE, "assets_zombie", "grip_sneakers_full.png")).convert("RGBA")
    # l'image source de Kik est coupee a droite (ballon tronque sur 20 px) : on referme le cercle en miroir du bord gauche
    plein = Image.new("RGBA", (kk.width + 22, kk.height), (0, 0, 0, 0))
    plein.alpha_composite(kk, (0, 0))
    plein.alpha_composite(kk.crop((0, 60, 21, 290)).transpose(Image.FLIP_LEFT_RIGHT), (326, 60))
    kk = plein
    kk = kk.resize((340, round(340 * kk.height / kk.width)), Image.LANCZOS)
    if os.environ.get("NOEL"):                    # temps des Fetes (jusqu'au 26 dec.) : Kik porte une tuque
        from noel import coiffe
        kk = coiffe(kk, 169, 52, 270)
    gg = gg.resize((360, round(360 * gg.height / gg.width)), Image.LANCZOS)
    img.paste(kk, (40, 1600 - kk.height), kk)
    img.paste(gg, (W - gg.width - 40, 1600 - gg.height), gg)
    eclairs(d, 190, 1290, 120, 215, 265, 3, RED)
    # pastille du bas
    pilule(img, W / 2, 1760, [("WHICH COUNTRIES", 104, BLACK), (os.environ.get("BAS") or "LOSE THEIR FLAG?", 116, RED)], 1000, 290)
    img = img.convert("RGB")
    img.save(out, quality=92)
    return out


if __name__ == "__main__":
    c = tuple(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else YEL
    main(sys.argv[1], sys.argv[2], sys.argv[3], c, *(sys.argv[5:6]))

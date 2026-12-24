"""Miniature 9:16 style « Grece » (globe, drapeau penche, tampon OUT!, Kik et Grip), 100 % code.
Usage : python3 mini_disparait.py <code_pays> "<MOT...>" sortie.jpg [couleur_r,g,b]
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code/ff"))
import flag_disparait as FD  # noqa: E402
import last_one_standing as L  # noqa: E402

K = L.K
W, H = 1080, 1920
FONT = os.path.join(os.path.dirname(HERE), "fonts", "LuckiestGuy-Regular.ttf")
if not os.path.exists(FONT):
    FONT = "/home/claude/work/fonts/package/files/luckiest-guy-latin-400-normal.woff"
YEL, WHITE, BLACK, RED = (255, 222, 0), (255, 255, 255), (12, 12, 20), (226, 30, 40)


def fond():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H * 0.52
    r = np.hypot(x - cx, y - cy) / np.hypot(W, H)
    base = np.stack([20 + 60 * (1 - r), 70 + 120 * (1 - r), 235 + 20 * (1 - r)], -1)
    ang = np.arctan2(y - cy, x - cx)
    rays = (np.sin(ang * 14) > 0.55).astype(np.float32) * (0.25 + 0.5 * (1 - r))
    base = base + rays[..., None] * np.array([90, 140, 40])
    # trame comic (points)
    pas = 22
    gx, gy = (x % pas) - pas / 2, (y % pas) - pas / 2
    dots = (np.hypot(gx, gy) < 3.2 + 3 * r).astype(np.float32) * 0.18
    base = base * (1 - dots[..., None]) + np.array([10, 40, 160]) * dots[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def texte(img, xy, txt, size, col, ep=14, anchor="mm", rot=0):
    f = ImageFont.truetype(FONT, size)
    tmp = Image.new("RGBA", (W, size * 2 + ep * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    c = (W // 2, tmp.height // 2)
    d.text((c[0] + 8, c[1] + 10), txt, font=f, fill=BLACK, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
    d.text(c, txt, font=f, fill=col, anchor="mm", stroke_width=ep, stroke_fill=BLACK)
    bb = tmp.getbbox()
    tmp = tmp.crop(bb)
    if rot:
        tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    x, y = xy
    img.paste(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)), tmp)
    return tmp.size


def titre_deux_couleurs(img, y, parts, size, ep=14):
    """parts = [(texte, couleur), ...] sur une ligne, centre."""
    f = ImageFont.truetype(FONT, size)
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    largeurs = [d0.textlength(t, font=f) for t, _ in parts]
    total = sum(largeurs)
    x = W / 2 - total / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (t, c), w in zip(parts, largeurs):
        d.text((x + 8, y + 10), t, font=f, fill=BLACK, anchor="lm", stroke_width=ep, stroke_fill=BLACK)
        d.text((x, y), t, font=f, fill=c, anchor="lm", stroke_width=ep, stroke_fill=BLACK)
        x += w
    img.paste(lay, (0, 0), lay)
    return total


def globe(rayon, lon0, lat0):
    pays = FD.charge_carte()
    s = rayon * 2 + 40
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse((c - rayon - 12, c - rayon - 12, c + rayon + 12, c + rayon + 12), fill=BLACK)
    d.ellipse((c - rayon, c - rayon, c + rayon, c + rayon), fill=(30, 110, 230))
    l0, p0 = math.radians(lon0), math.radians(lat0)

    def pr(lon, lat):
        l, p = math.radians(lon), math.radians(lat)
        cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
        x = math.cos(p) * math.sin(l - l0)
        y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)
        return (c + rayon * x, c - rayon * y), cosc

    for rings in pays.values():
        for ring in rings:
            pts = [pr(lon, lat) for lon, lat in ring]
            if sum(1 for _, v in pts if v > 0) < len(pts) * 0.9:
                continue
            xy = [p for p, _ in pts]
            if len(xy) > 2:
                d.polygon(xy, fill=(70, 205, 70), outline=(30, 120, 40))
    # reflet
    hl = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse((c - rayon * 0.75, c - rayon * 0.85, c - rayon * 0.05, c - rayon * 0.2), fill=(255, 255, 255, 60))
    im = Image.alpha_composite(im, hl.filter(ImageFilter.GaussianBlur(25)))
    return im


def carte_drapeau(code, w):
    fl = FD.flag_img(code, w).convert("RGBA")
    h = fl.height
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=255)
    fl.putalpha(m)
    b = 16
    out = Image.new("RGBA", (w + 4 * b, h + 4 * b), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((b, b + 10, w + 3 * b, h + 3 * b + 10), radius=50, fill=(0, 0, 0, 120))  # ombre
    d.rounded_rectangle((0, 0, w + 3 * b, h + 3 * b), radius=50, fill=WHITE)
    d.rounded_rectangle((b * 0.6, b * 0.6, w + 2.4 * b, h + 2.4 * b), radius=44, fill=BLACK)
    out.paste(fl, (int(1.5 * b), int(1.5 * b)), fl)
    return out


def tampon(txt, size):
    f = ImageFont.truetype(FONT, size)
    tw = int(ImageDraw.Draw(Image.new("RGB", (9, 9))).textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 110, size + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), radius=26, fill=WHITE, outline=RED, width=18)
    d.rounded_rectangle((26, 26, im.width - 26, im.height - 26), radius=16, outline=RED, width=5)
    d.text((im.width / 2, im.height / 2 + 8), txt, font=f, fill=RED, anchor="mm")
    return im.rotate(-12, resample=Image.BICUBIC, expand=True)


def eclats(d, cx, cy, r, n, ang0, ang1, col=YEL):
    for i in range(n):
        a = math.radians(ang0 + (ang1 - ang0) * i / max(1, n - 1))
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r + 70) * math.cos(a), cy + (r + 70) * math.sin(a)
        d.line((x1, y1, x2, y2), fill=BLACK, width=26)
        d.line((x1, y1, x2, y2), fill=col, width=14)


def main(code, mot, out, bandeau="IT DISAPPEARS!", coul=YEL):
    img = fond().convert("RGBA")
    # titre
    titre_deux_couleurs(img, 150, [("IF YOUR FLAG HAS", WHITE)], 112)
    titre_deux_couleurs(img, 290, [(mot, coul)], 150)
    # bandeau jaune incline
    band = Image.new("RGBA", (900, 170), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle((10, 10, 890, 160), radius=26, fill=BLACK)
    bd.rounded_rectangle((22, 20, 878, 148), radius=20, fill=YEL)
    f = ImageFont.truetype(FONT, 96)
    bd.text((450, 92), bandeau, font=ImageFont.truetype(FONT, 96 if len(bandeau) > 10 else 120), fill=RED, anchor="mm", stroke_width=6, stroke_fill=BLACK)
    band = band.rotate(3, resample=Image.BICUBIC, expand=True)
    img.paste(band, (int(W / 2 - band.width / 2), 395), band)
    # globe derriere le drapeau
    g = globe(400, 105, 8)
    img.paste(g, (int(W / 2 - g.width / 2), 600), g)
    # drapeau exact + tampon
    carte = carte_drapeau(code, 700).rotate(-6, resample=Image.BICUBIC, expand=True)
    img.paste(carte, (int(W / 2 - carte.width / 2), 820), carte)
    st = tampon("OUT!", 190)
    img.paste(st, (int(W / 2 - st.width / 2 + 30), 960), st)
    d = ImageDraw.Draw(img)
    eclats(d, W / 2, 1060, 470, 3, 200, 230)
    eclats(d, W / 2, 1060, 470, 3, 310, 340)
    # personnages
    bb = K.kik_sprite("shocked", (0, 0)).getbbox()
    kik = K.kik_sprite("shocked", (0.0, 0.0)).crop(bb)
    kik = kik.resize((420, round(470 * kik.height / kik.width)), Image.LANCZOS)
    img.paste(kik, (30, H - kik.height - 40), kik)
    grip = K.grip_sprite("smug")
    grip = grip.crop(grip.getbbox())
    grip = grip.resize((round(560 * grip.width / grip.height), 560), Image.LANCZOS)
    img.paste(grip, (W - grip.width - 20, H - grip.height - 30), grip)
    eclats(d, 265, H - kik.height + 70, 250, 3, 200, 250)
    img = img.convert("RGB")
    img.save(out, quality=92)
    img.resize((113, 200), Image.LANCZOS).save(out.replace(".jpg", "_200px.png"))
    return out


if __name__ == "__main__":
    c = tuple(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else YEL
    main(sys.argv[1], sys.argv[2], sys.argv[3], coul=c)

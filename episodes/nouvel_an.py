"""Kik vs Grip : « What If Flags Had a New Year Version? » (Short vertical, ~50 s).

Format repris du Short de Noel de Mr Globee : le drapeau plat en haut se transforme, sa boule-drapeau en bas
parle (sous-titres mot par mot). Fond : ciel de nuit avec feux d'artifice (aucune image Minecraft).
Faits verifies (2 sources) : Kiribati (Line Islands, UTC+14) entre le premier dans la nouvelle annee;
Samoa et Samoa americaines, voisines, ont 24 h d'ecart; aux Philippines on porte des pois pour la chance
et les enfants sautent a minuit pour grandir.

  python3 nouvel_an.py test t1 t2 ...   -> /tmp/w/na/n_<t>.jpg
  python3 nouvel_an.py go               -> /tmp/w/na/nouvel_an.mp4
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import flag_disparait as FD  # noqa: E402
import son_drapeau as S  # noqa: E402
import nouvel_an_fx as NF  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
OUT = "/tmp/w/na"
VOIX = os.path.join(HERE, "voix_na")
FW, FH = 840, 630                       # drapeau principal (4:3)
FX, FY = (W - FW) // 2, 250
GOLD, WHITE, YEL, BLACK = (255, 200, 40), (255, 255, 255), (255, 215, 0), (20, 20, 30)
rnd0 = random.Random(7)


# ------------------------------------------------------------------ versions « Nouvel An » des drapeaux
def etincelles(d, cx, cy, r, n, col, rnd, ep=5):
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.08, 0.08)
        r0, r1 = r * 0.25, r * rnd.uniform(0.8, 1.05)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=col, width=ep)
        d.ellipse((cx + r1 * math.cos(a) - ep, cy + r1 * math.sin(a) - ep, cx + r1 * math.cos(a) + ep, cy + r1 * math.sin(a) + ep), fill=col)


def lueur(img, mask_draw, rayon=18, col=GOLD, force=1.6):
    """Ajoute un halo dore autour de ce que mask_draw dessine en blanc."""
    m = Image.new("L", img.size, 0)
    mask_draw(ImageDraw.Draw(m))
    g = m.filter(ImageFilter.GaussianBlur(rayon))
    couche = Image.new("RGBA", img.size, (*col, 0))
    couche.putalpha(g.point(lambda v: min(255, int(v * force))))
    img.alpha_composite(couche)


def ny_JP(w, h):
    im = FD.flag_img("JP", w).convert("RGBA")
    d = ImageDraw.Draw(im)
    cx, cy, r = w / 2, h / 2, h * 0.3
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 16, 46), outline=GOLD, width=10)
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        l = 0.18 if k % 3 == 0 else 0.09
        d.line((cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a), cx + r * (0.92 - l) * math.cos(a), cy + r * (0.92 - l) * math.sin(a)),
               fill=WHITE, width=8 if k % 3 == 0 else 5)
    d.text((cx, cy - r * 0.55), "12", font=V.font(int(r * 0.32)), fill=WHITE, anchor="mm")
    d.line((cx, cy, cx, cy - r * 0.72), fill=GOLD, width=12)
    d.line((cx, cy, cx + 6, cy - r * 0.5), fill=WHITE, width=9)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=GOLD)
    rnd = random.Random(1)
    for (x, y, c) in ((w * 0.13, h * 0.22, (255, 80, 120)), (w * 0.87, h * 0.25, (80, 200, 255)), (w * 0.12, h * 0.8, GOLD), (w * 0.88, h * 0.78, (120, 255, 140))):
        etincelles(d, x, y, h * 0.13, 14, c, rnd, 4)
    return im


def ny_KI(w, h):
    im = FD.flag_img("KI", w).convert("RGBA")
    d = ImageDraw.Draw(im)
    # « 2027 » a la place du soleil levant
    lueur(im, lambda m: m.ellipse((w * 0.3, h * 0.2, w * 0.7, h * 0.62), fill=255), 40)
    d = ImageDraw.Draw(im)
    S.texte(im, (w / 2, h * 0.43), "2027", int(h * 0.2), YEL, 10)
    rnd = random.Random(2)
    for (x, y, c) in ((w * 0.14, h * 0.18, WHITE), (w * 0.86, h * 0.16, (255, 120, 200)), (w * 0.5, h * 0.1, (120, 220, 255))):
        etincelles(ImageDraw.Draw(im), x, y, h * 0.11, 14, c, rnd, 4)
    return im


def ny_nordique(code, w, h):
    im = FD.flag_img(code, w).convert("RGBA")
    # la croix nordique : verticale a ~37 % de la largeur (format 4:3 de flag-icons, approximatif) -> on detecte
    a = np.asarray(im.convert("RGB")).astype(int)
    fond_ = a[3, 3]
    xs = [x for x in range(w) if np.abs(a[int(h * 0.08), x] - fond_).sum() > 80]
    ys = [y for y in range(h) if np.abs(a[y, int(w * 0.96)] - fond_).sum() > 80]
    x0, x1 = (min(xs), max(xs)) if xs else (int(w * 0.3), int(w * 0.42))
    y0, y1 = (min(ys), max(ys)) if ys else (int(h * 0.42), int(h * 0.58))
    def croix(m):
        m.rectangle((x0, 0, x1, h), fill=255)
        m.rectangle((0, y0, w, y1), fill=255)
    lueur(im, croix, 12, GOLD, 0.9)
    d = ImageDraw.Draw(im)
    rnd = random.Random(sum(map(ord, code)))
    for _ in range(70):                              # etincelles le long de la croix
        if rnd.random() < 0.5:
            x, y = rnd.uniform(x0, x1), rnd.uniform(0, h)
        else:
            x, y = rnd.uniform(0, w), rnd.uniform(y0, y1)
        s = rnd.uniform(3, 8)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 240, 180))
    for (x, y) in ((x0 / 2, y0 / 2), ((x1 + w) / 2, y0 / 2), (x0 / 2, (y1 + h) / 2), ((x1 + w) / 2, (y1 + h) / 2)):
        etincelles(d, x, y, min(x0, h - y1, y0) * 0.45 + 10, 12, rnd.choice([WHITE, GOLD, (255, 140, 200), (140, 220, 255)]), rnd, 4)
    return im


def ny_BR(w, h):
    im = FD.flag_img("BR", w).convert("RGBA")
    cx, cy, r = w / 2, h / 2, h * 0.255
    lueur(im, lambda m: m.ellipse((cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25), fill=255), 30, (200, 230, 255))
    d = ImageDraw.Draw(im)
    boule = Image.new("RGBA", (int(2 * r), int(2 * r)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(boule)
    n = 10
    rnd = random.Random(3)
    for i in range(n):
        for j in range(n):
            g = rnd.randint(130, 245)
            bd.rectangle((i * 2 * r / n, j * 2 * r / n, (i + 1) * 2 * r / n - 2, (j + 1) * 2 * r / n - 2),
                         fill=(g, g, min(255, g + 25), 255))
    m = Image.new("L", boule.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    boule.putalpha(m)
    im.alpha_composite(boule, (int(cx - r), int(cy - r)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(40, 50, 90), width=5)
    for (x, y) in ((cx - r * 0.4, cy - r * 0.45), (cx + r * 0.3, cy - r * 0.2), (cx - r * 0.1, cy + r * 0.4)):
        etincelles(d, x, y, r * 0.22, 8, WHITE, rnd, 3)
    bande = V.pilule_sp("FELIZ 2027", int(h * 0.075), (20, 120, 60), WHITE)
    im.alpha_composite(bande, (int(cx - bande.width / 2), int(cy - bande.height / 2)))
    return im


def ny_CA(w, h):
    import cv2
    im = FD.flag_img("CA", w).convert("RGBA")
    a = np.asarray(im.convert("RGB")).astype(int)
    rouge = ((a[..., 0] > 180) & (a[..., 1] < 80)).astype(np.uint8) * 255
    rouge[:, : int(w * 0.27)] = 0
    rouge[:, int(w * 0.73):] = 0
    cnts, _ = cv2.findContours(rouge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)[:, 0, :]
    lueur(im, lambda m: m.polygon([tuple(p) for p in c[::4]], fill=255), 22, GOLD, 1.3)
    d = ImageDraw.Draw(im)
    d.polygon([tuple(p) for p in c[::2]], fill=(214, 24, 40))
    cx, cy = c[:, 0].mean(), c[:, 1].mean()
    rnd = random.Random(4)
    for p in c[:: max(1, len(c) // 90)]:
        x, y = p
        dx, dy = x - cx, y - cy
        n = math.hypot(dx, dy) + 1e-6
        l = rnd.uniform(25, 60)
        col = rnd.choice([GOLD, (255, 240, 180), (255, 120, 80)])
        d.line((x, y, x + dx / n * l, y + dy / n * l), fill=col, width=3)
        d.ellipse((x + dx / n * l - 4, y + dy / n * l - 4, x + dx / n * l + 4, y + dy / n * l + 4), fill=col)
    for p in c[:: max(1, len(c) // 60)]:
        d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=(255, 245, 200))
    return im


def ny_US(w, h):
    base = FD.flag_img("US", w).convert("RGBA")
    a = np.asarray(base).copy()
    out = np.zeros_like(a)
    for x in range(w):                             # bandes -> serpentins ondules
        dy = int(10 * math.sin(x / w * 2 * math.pi * 2))
        out[:, x] = np.roll(a[:, x], dy, axis=0)
    im = Image.fromarray(out)
    cw, ch = int(w * 0.4), int(h * 7 / 13)
    canton = base.crop((0, 0, cw, ch))
    im.paste(canton, (0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    lueur(im, lambda m: m.rectangle((0, 0, cw, ch), fill=255), 18, (180, 200, 255), 0.7)
    im.paste(canton, (0, 0))
    d = ImageDraw.Draw(im)
    for (x, y, c) in ((cw * 0.25, ch * 0.3, (255, 90, 90)), (cw * 0.7, ch * 0.25, GOLD), (cw * 0.45, ch * 0.7, (120, 220, 255)),
                      (cw * 0.85, ch * 0.75, WHITE)):
        etincelles(d, x, y, ch * 0.16, 14, c, rnd, 3)
    return im


def ny_PH(w, h):
    im = FD.flag_img("PH", w).convert("RGBA")
    d = ImageDraw.Draw(im)
    rnd = random.Random(6)
    for _ in range(46):                            # pois blancs (pour la chance)
        x, y = rnd.uniform(w * 0.42, w), rnd.uniform(0, h)
        s = rnd.uniform(10, 18)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, 230))
    cx, cy = w * 0.22, h * 0.5
    lueur(im, lambda m: m.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=255), 40)
    d = ImageDraw.Draw(im)
    etincelles(d, cx, cy, h * 0.24, 22, GOLD, rnd, 6)
    etincelles(d, cx, cy, h * 0.14, 14, WHITE, rnd, 4)
    for (x, y) in ((w * 0.06, h * 0.12), (w * 0.06, h * 0.88), (w * 0.42, h * 0.5)):
        etincelles(d, x, y, h * 0.06, 8, (255, 240, 150), rnd, 3)
    return im


def ny_simple(code, w, h, texte_):
    im = FD.flag_img(code, w).convert("RGBA")
    S.texte(im, (w / 2, h / 2), texte_, int(h * 0.22), YEL, 10)
    return im


# ------------------------------------------------------------------ decor : ciel de nuit + feux d'artifice
def ciel():
    a = np.zeros((H, W, 3), np.float32)
    y = np.linspace(0, 1, H)[:, None]
    for k, (c0, c1) in enumerate(((8, 40), (10, 30), (35, 90))):
        a[..., k] = c0 + (c1 - c0) * y
    im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    r = random.Random(11)
    for _ in range(220):
        x, yy, s = r.uniform(0, W), r.uniform(0, H * 0.9), r.choice([1, 1, 2, 2, 3])
        d.ellipse((x - s, yy - s, x + s, yy + s), fill=(255, 255, 255, r.randint(90, 230)))
    # silhouette de ville en bas
    x = 0
    while x < W:
        bw, bh = r.randint(50, 120), r.randint(90, 260)
        d.rectangle((x, H - bh, x + bw, H), fill=(14, 16, 34))
        for wy in range(H - bh + 18, H - 10, 30):
            for wx in range(x + 10, x + bw - 10, 22):
                if r.random() < 0.35:
                    d.rectangle((wx, wy, wx + 8, wy + 12), fill=(255, 210, 120, 180))
        x += bw + r.randint(0, 8)
    return im


CIEL = ciel()
FEUX = [(r * 2.1 + rnd0.uniform(0, 1.2), rnd0.uniform(120, W - 120), rnd0.uniform(180, 1100), rnd0.choice(
    [(255, 90, 120), (120, 200, 255), GOLD, (150, 255, 160), (220, 140, 255)]), rnd0.uniform(110, 180)) for r in range(30)]


def feux(img, t, extra=()):
    d = ImageDraw.Draw(img)
    for (t0, x, y, c, R) in list(FEUX) + list(extra):
        u = t - t0
        if 0 <= u < 1.6:
            rr = R * (1 - math.exp(-u * 4))
            al = int(255 * max(0, 1 - u / 1.6))
            n = 20
            for k in range(n):
                a = 2 * math.pi * k / n
                px, py = x + rr * math.cos(a), y + rr * math.sin(a) + 40 * u * u
                s = 4 if u < 0.8 else 3
                d.ellipse((px - s, py - s, px + s, py + s), fill=(*c, al))
                d.line((x + rr * 0.7 * math.cos(a), y + rr * 0.7 * math.sin(a) + 40 * u * u, px, py), fill=(*c, al // 2), width=2)


# ------------------------------------------------------------------ scenes
# (debut, fin, type, donnees). Les repliques : (instant relatif, texte, qui) -> sous-titres mot par mot
SCENES = []


def scene(d, typ, **k):
    t0 = SCENES[-1][1] if SCENES else 0.0
    SCENES.append((t0, t0 + d, typ, k))


scene(3.4, "hook")
scene(4.6, "drapeau", code="JP", ny=ny_JP, lignes=[(0.3, "MY RED CIRCLE..."), (1.7, "IS NOW A CLOCK!"), (3.2, "DING! DING!")])
scene(4.6, "drapeau", code="KI", ny=ny_KI, lignes=[(0.3, "I'M KIRIBATI..."), (1.6, "I SEE 2027 FIRST!")],
      info="FIRST COUNTRY IN THE NEW YEAR!")
scene(4.6, "groupe", codes=["NO", "SE", "DK", "FI", "IS"], lignes=[(0.3, "OUR CROSSES..."), (1.8, "ARE FIREWORKS!")])
scene(4.4, "drapeau", code="BR", ny=ny_BR, lignes=[(0.3, "MY GLOBE IS A..."), (1.6, "DISCO BALL!")])
scene(4.2, "drapeau", code="CA", ny=ny_CA, lignes=[(0.3, "MY MAPLE LEAF..."), (1.7, "IS A FIREWORK!")])
scene(4.4, "drapeau", code="US", ny=ny_US, lignes=[(0.3, "MY 50 STARS..."), (1.6, "LIGHT UP THE SKY!")])
scene(6.0, "drapeau", code="PH", ny=ny_PH, lignes=[(0.3, "POLKA DOTS FOR LUCK!"), (2.6, "JUMP AT MIDNIGHT..."), (4.0, "TO GROW TALLER!")],
      saut=True)
scene(5.4, "decompte")
scene(7.2, "samoa")
scene(2.6, "fin")
T_TOT = SCENES[-1][1]


NY_CACHE = {}
NY_F = {"JP": ny_JP, "KI": ny_KI, "BR": ny_BR, "CA": ny_CA, "US": ny_US, "PH": ny_PH}


def ny_img(code, f, w):
    k = (code, w)
    if k not in NY_CACHE:
        h = w * 3 // 4
        norm = FD.flag_img(code, w).convert("RGBA")
        nyv = f(w, h) if f is not None else ny_nordique(code, w, h)
        NY_CACHE[k] = (norm, nyv)
    return NY_CACHE[k]


def cadre(im, ep=10):
    out = Image.new("RGBA", (im.width + 2 * ep, im.height + 2 * ep), (255, 255, 255, 255))
    out.alpha_composite(im, (ep, ep))
    return V.ombre_portee(out, 10, 14, 12, 140)


def transforme(code, f, w, u):
    """0-1.1 s : drapeau normal; ensuite la fete animee propre a chaque drapeau (nouvel_an_fx)."""
    return NF.fx(code, w, u - 1.1)


def sous_titre(img, lignes, u, y=1020):
    """Sous-titres facon Mr Globee : les mots arrivent un par un, en gros."""
    act = [l for l in lignes if l[0] <= u]
    if not act:
        return
    t0, txt = act[-1][0], act[-1][1]
    mots = txt.split()
    n = min(len(mots), 1 + int((u - t0) / 0.18))
    ligne = " ".join(mots[:n])
    taille = 92 if len(txt) <= 16 else 74
    S.texte(img, (W / 2, y), ligne, taille, YEL if txt.endswith("!") else WHITE, 11)


def boule(img, code, x, y, r, u, parle=False, saut=0.0, ny=False, expr="happy"):
    b = boule_img(code, ny, r, expr, parle and int(u * 8) % 2 == 0)
    sh = Image.new("RGBA", (int(r * 2.2), int(r * 0.5)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(0, 0, 0, 90))
    img.alpha_composite(sh, (int(x - sh.width / 2), int(y + r * 0.9)))
    V.colle_sc(img, b, x, y - saut - (10 * abs(math.sin(u * 7)) if parle else 4 * math.sin(u * 2.5)),
               V.pop(u * 3) * (1 + (0.04 * math.sin(u * 14) if parle else 0)))


import functools  # noqa: E402

NOMS = {"JP": "JAPAN", "KI": "KIRIBATI", "BR": "BRAZIL", "CA": "CANADA", "US": "USA", "PH": "PHILIPPINES",
        "NO": "NORWAY", "SE": "SWEDEN", "DK": "DENMARK", "FI": "FINLAND", "IS": "ICELAND", "WS": "SAMOA", "AS": "AMERICAN SAMOA"}
PIC = {"JP": 0.95, "KI": 0.9, "BR": 0.35, "CA": 0.85, "US": 0.75, "PH": 0.5}   # moment fort de chaque fete (s apres le debut)
CENTRE = {"PH": 0.3, "KI": 0.5, "US": 0.35, "WS": 0.3, "AS": 0.55}      # ou centrer la boule dans le drapeau


@functools.lru_cache(maxsize=128)
def boule_img(code, ny, r, expr="happy", bouche=False):
    fete = code in NY_F or code in ("NO", "SE", "DK", "FI", "IS")
    src = NF.fx(code, FW, 4.0) if (ny and fete) else FD.flag_img(code, FW).convert("RGBA")
    h = src.height
    cx = int(src.width * CENTRE.get(code, 0.5))
    x0 = max(0, min(src.width - h, cx - h // 2))
    sq = src.crop((x0, 0, x0 + h, h)).resize((2 * r, 2 * r), Image.LANCZOS)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    ball = Image.new("RGBA", (2 * r + 16, 2 * r + 16), (0, 0, 0, 0))
    ball.paste(sq, (8, 8), m)
    d = ImageDraw.Draw(ball)
    # ombrage 3D
    sh = Image.new("RGBA", ball.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse((8 + r * 0.25, 8 + r * 0.9, 8 + 2 * r * 1.05, 8 + 2 * r * 1.05), fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(r * 0.25))
    mm = Image.new("L", ball.size, 0)
    ImageDraw.Draw(mm).ellipse((8, 8, 8 + 2 * r - 1, 8 + 2 * r - 1), fill=255)
    ball = Image.composite(Image.alpha_composite(ball, sh), ball, mm)
    d = ImageDraw.Draw(ball)
    d.ellipse((8, 8, 8 + 2 * r - 1, 8 + 2 * r - 1), outline=BLACK, width=max(4, r // 25))
    # yeux (style countryball : grands yeux blancs)
    ey = 8 + r * 0.82
    for ex in (8 + r * 0.62, 8 + r * 1.38):
        rw, rh = r * 0.24, r * (0.28 if expr != "sad" else 0.2)
        d.ellipse((ex - rw, ey - rh, ex + rw, ey + rh), fill=WHITE, outline=BLACK, width=max(3, r // 30))
        px = ex + (r * 0.05 if expr != "sad" else 0)
        pr = r * 0.1
        d.ellipse((px - pr, ey - pr + (r * 0.06 if expr == "sad" else 0), px + pr, ey + pr + (r * 0.06 if expr == "sad" else 0)), fill=BLACK)
        if expr == "sad":
            d.line((ex - rw, ey - rh - r * 0.12 + (r * 0.12 if ex < 8 + r else 0), ex + rw, ey - rh - r * 0.12 + (0 if ex < 8 + r else r * 0.12)), fill=BLACK, width=max(4, r // 20))
    my = 8 + r * 1.38
    if bouche:
        d.ellipse((8 + r * 0.82, my - r * 0.14, 8 + r * 1.18, my + r * 0.16), fill=(90, 15, 25), outline=BLACK, width=max(3, r // 30))
    elif expr == "sad":
        d.arc((8 + r * 0.75, my, 8 + r * 1.25, my + r * 0.3), 200, 340, fill=BLACK, width=max(4, r // 22))
    elif expr == "shocked":
        d.ellipse((8 + r * 0.9, my - r * 0.1, 8 + r * 1.1, my + r * 0.12), fill=(90, 15, 25), outline=BLACK, width=3)
    else:
        d.arc((8 + r * 0.72, my - r * 0.25, 8 + r * 1.28, my + r * 0.12), 20, 160, fill=BLACK, width=max(4, r // 22))
    return ball


GRIP = S.Rendu().grip_sp(380)
GRIP_BIG = S.Rendu().grip_sp(480)
KIK = {e: V.kik(e, 340) for e in ("cheer", "happy", "shocked")}


def megaphone(img, x, y, s=1.0):
    d = ImageDraw.Draw(img)
    d.polygon([(x, y - 30 * s), (x + 120 * s, y - 75 * s), (x + 120 * s, y + 75 * s), (x, y + 30 * s)], fill=(240, 60, 60), outline=BLACK)
    d.ellipse((x + 100 * s, y - 75 * s, x + 140 * s, y + 75 * s), fill=(255, 220, 220), outline=BLACK, width=4)
    d.rectangle((x - 40 * s, y - 22 * s, x, y + 22 * s), fill=(250, 250, 250), outline=BLACK, width=4)


def image(t):
    img = CIEL.copy()
    sc = next(s for s in SCENES if s[0] <= t < s[1]) if t < T_TOT else SCENES[-1]
    t0, t1, typ, k = sc
    u = t - t0
    extra = []
    if typ == "hook":
        feux(img, t)
        codes = ["JP", "KI", "NO", "BR", "CA", "US", "PH", "SE", "DK", "FI", "IS", "WS"]
        for i, c in enumerate(codes):
            fi = FD.flag_img(c, 210).convert("RGBA")
            x, y = 165 + (i % 4) * 250, 330 + (i // 4) * 200
            V.colle_sc(img, cadre(fi, 5), x, y, V.pop(u * 4 - i * 0.05))
        S.texte(img, (W / 2, 1010), "WHAT IF FLAGS HAD A", 70, WHITE, 9)
        S.texte(img, (W / 2, 1110), "NEW YEAR VERSION?", 96, YEL, 11)
        V.colle_sc(img, GRIP_BIG, 330, 1500 - 14 * abs(math.sin(u * 9)), V.pop(u * 3))
        if u > 0.2:
            V.colle_sc(img, V.pilule_sp("COUNTRIES!", 80, WHITE, (200, 40, 60)), 760, 1330, V.pop((u - 0.2) * 4) * (1 + 0.04 * math.sin(u * 10)))
    elif typ == "drapeau":
        code = k["code"]
        fl = transforme(code, None, FW, u)
        feux(img, t)
        up = u - 1.1 - PIC.get(code, 0.9)                       # le moment fort de la fete
        bump = 1 + 0.07 * math.exp(-max(0.0, up) * 6) if up >= 0 else 1
        V.colle_sc(img, cadre(fl), W / 2, FY + FH / 2, V.pop(u * 4) * bump)
        img = NF.fete_ecran(img, up, W / 2, FY + FH / 2, FW, FH, seed=len(code) + ord(code[0]))
        V.colle_sc(img, V.pilule_sp(NOMS[code], 64, WHITE, (30, 40, 90)), W / 2, FY - 30, V.pop(u * 4 - 0.2))
        sous_titre(img, k["lignes"], u, 1030)
        if k.get("info") and u > 2.6:
            V.colle_sc(img, V.pilule_sp(k["info"], 44, WHITE, (200, 40, 60)), W / 2, 1135, V.pop((u - 2.6) * 4))
        saut = 0
        if k.get("saut") and u > 4.0:
            saut = 110 * abs(math.sin((u - 4.0) * 3.2))
        boule(img, code, W / 2, 1440, 190, u, parle=any(a <= u < a + 1.2 for a, _ in k["lignes"]), saut=saut, ny=u >= 1.1 + PIC.get(code, 0.9),
              expr="shocked" if 1.1 <= u < 1.1 + PIC.get(code, 0.9) else "happy")
    elif typ == "groupe":
        feux(img, t)
        codes = k["codes"]
        for i, c in enumerate(codes):
            fl = transforme(c, None, 320, u - i * 0.12)
            x = 190 + (i % 3) * 350 if i < 3 else 365 + (i - 3) * 350
            y = 330 if i < 3 else 650
            V.colle_sc(img, cadre(fl, 6), x, y, V.pop(u * 4 - i * 0.08))
            V.colle_sc(img, V.pilule_sp(NOMS[c], 34, WHITE, (30, 40, 90)), x, y + 140, V.pop(u * 4 - i * 0.08 - 0.2))
        img = NF.fete_ecran(img, u - 2.2, W / 2, 490, 1000, 620, seed=3)
        sous_titre(img, k["lignes"], u, 1030)
        for i, c in enumerate(codes):
            boule(img, c, 140 + i * 200, 1400 + (50 if i % 2 else 0), 95, u + i * 0.3,
                  parle=any(a <= u < a + 1.2 for a, _ in k["lignes"]), ny=u - i * 0.12 >= 2.0)
    elif typ == "decompte":
        n = 3 - int(u / 1.0)
        if u >= 3.0:
            extra = [(t0 + 3.0 + 0.12 * j, rnd0.uniform(100, W - 100), rnd0.uniform(150, 1000),
                      rnd0.choice([(255, 90, 120), (120, 200, 255), GOLD, (150, 255, 160)]), 170) for j in range(10)]
        feux(img, t, extra)
        if u < 3.0:
            V.colle_sc(img, V.txt_sprite(str(n), 420, YEL, 24), W / 2, 560, V.pop((u % 1.0) * 4) * (1.2 - 0.2 * (u % 1.0)))
        else:
            S.texte(img, (W / 2, 420), "HAPPY", 150, WHITE, 14)
            S.texte(img, (W / 2, 590), "NEW YEAR", 150, YEL, 14)
            V.colle_sc(img, V.txt_sprite("2027", 240, (255, 120, 160), 18), W / 2, 790, V.pop((u - 3.0) * 3))
        V.colle_sc(img, KIK["cheer" if u >= 3.0 else "happy"], W / 2, 1300 - (30 * abs(math.sin(u * 6)) if u >= 3.0 else 0))
        for i, c in enumerate(["JP", "KI", "BR", "CA", "US", "PH"]):
            boule(img, c, 110 + i * 172, 1640, 75, u + i * 0.2, saut=(40 * abs(math.sin((u - 3) * 6 + i)) if u >= 3.0 else 0), ny=True)
    elif typ == "samoa":
        feux(img, t)
        ws = FD.flag_img("WS", 420).convert("RGBA")
        am = FD.flag_img("AS", 420).convert("RGBA")
        V.colle_sc(img, cadre(ws, 6), 285, 400, V.pop(u * 4))
        V.colle_sc(img, cadre(am, 6), 795, 400, V.pop(u * 4 - 0.2))
        S.texte(img, (285, 650), "SAMOA", 60, WHITE, 8)
        S.texte(img, (795, 650), "AMERICAN SAMOA", 50, WHITE, 7)
        V.colle_sc(img, V.pilule_sp("2027", 70, WHITE, (40, 160, 80)), 285, 760, V.pop(u * 4 - 0.4))
        V.colle_sc(img, V.pilule_sp("2026...", 70, WHITE, (90, 90, 110)), 795, 760, V.pop((u - 2.4) * 4))
        lignes = [(0.3, "I'M ALREADY IN 2027!"), (2.4, "WAIT... I'M STILL IN 2026!"), (5.0, "24 HOURS APART!")]
        sous_titre(img, lignes, u, 1010)
        boule(img, "WS", 285, 1400, 170, u, parle=0.3 <= u < 1.8)
        triste = u > 2.4
        boule(img, "AS", 795, 1400, 170, u, parle=2.4 <= u < 4.2, expr="sad" if triste else "happy")
        if u > 5.0:
            V.colle_sc(img, V.pilule_sp("THE SAME NIGHT, ONE DAY APART", 38, WHITE, (200, 40, 60)), W / 2, 1150, V.pop((u - 5.0) * 4))
    else:  # fin
        feux(img, t)
        S.texte(img, (W / 2, 640), "WHICH FLAG", 110, WHITE, 12)
        S.texte(img, (W / 2, 770), "IS YOUR FAVORITE?", 96, YEL, 11)
        V.colle_sc(img, V.pilule_sp("COMMENT BELOW!", 70, WHITE, (200, 40, 60)), W / 2, 930, V.pop(u * 4))
        V.colle_sc(img, GRIP, 300, 1420 - 10 * abs(math.sin(u * 6)), 1)
        V.colle_sc(img, KIK["cheer"], 780, 1430 - 14 * abs(math.sin(u * 6 + 1)), 1)
    return img.convert("RGB")


# ------------------------------------------------------------------ son
def son():
    n = int((T_TOT + 0.5) * SR)
    a = np.zeros(n, np.float32)

    def add(t, w, v=1.0):
        i = int(t * SR)
        if i < n:
            a[i:i + len(w)] += (np.asarray(w, np.float32)[: n - i] * v)

    rnd = np.random.default_rng(5)
    bt = 60 / 120
    tk = np.arange(int(0.3 * SR)) / SR
    kick = np.sin(2 * np.pi * 55 * (1 + 2 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 9) * 0.25
    hat = np.diff(rnd.standard_normal(int(0.04 * SR)), prepend=0) * np.exp(-np.arange(int(0.04 * SR)) / SR * 90) * 0.04
    cloches = [523, 659, 784, 1047]
    k = 0
    while k * bt < T_TOT - 1:
        add(k * bt, kick)
        add(k * bt + bt / 2, hat)
        if k % 4 == 0:
            add(k * bt, S.ton(cloches[(k // 4) % 4], 0.5, 0.08, 5))
        k += 1
    pop = S.SFX["pop"]
    def boum(t, v=0.25):
        tt = np.arange(int(0.9 * SR)) / SR
        b = (np.diff(rnd.standard_normal(len(tt)), prepend=0) * np.exp(-tt * 5) * v * 0.3
             + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 7) * v)
        add(t, b)
    for (t0, x, y, c, R) in FEUX:
        boum(t0, 0.12)
    for t0, t1, typ, kk in SCENES:
        add(t0, pop, 0.8)
        if typ in ("drapeau", "groupe"):
            sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(600, 2400, int(0.7 * SR))) / SR) * np.linspace(0, 0.12, int(0.7 * SR))
            add(t0 + 1.1, sweep)
            pic = t0 + (2.2 if typ == "groupe" else 1.1 + PIC.get(kk.get("code"), 0.9))
            add(pic, S.SFX["bravo"])
            boum(pic, 0.35)
            for j in range(6):
                boum(pic + 0.1 + 0.16 * j, 0.22)
            if kk.get("code") == "JP":
                add(pic, S.ton(1319, 0.8, 0.3, 3))
        if typ == "decompte":
            for j in range(3):
                add(t0 + j, S.ton(880, 0.25, 0.3, 8))
            add(t0 + 3.0, S.SFX["fanfare10"])
            add(t0 + 3.1, S.SFX["ovation"])
            for j in range(10):
                boum(t0 + 3.0 + 0.12 * j, 0.3)
        if typ == "samoa":
            add(t0 + 2.4, np.concatenate([S.ton(392, 0.2, 0.25, 6), S.ton(311, 0.5, 0.25, 4)]))
        if kk.get("code") == "JP":
            for j in range(2):
                add(t0 + 3.2 + j * 0.45, S.ton(1319, 0.6, 0.25, 4))
    fin = int((T_TOT - 0.8) * SR)
    a[fin:] *= np.linspace(1, 0, n - fin)
    return np.clip(a / max(1, np.abs(a).max() / 0.9), -1, 1)


def rendu(out=f"{OUT}/nouvel_an.mp4"):
    os.makedirs(OUT, exist_ok=True)
    son().astype(np.float32).tofile(f"{OUT}/na.f32")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{OUT}/na.f32", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "20", "-pix_fmt", "yuv420p", "-af", S.FORT, "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                          "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(T_TOT * FPS)):
        p.stdin.write(np.asarray(image(i / FPS)).tobytes())
    p.stdin.close()
    p.wait()
    print("ok", out, round(T_TOT, 1))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        for t in map(float, sys.argv[2:]):
            image(t).save(f"{OUT}/n_{t:05.1f}.jpg", quality=88)
    else:
        rendu()

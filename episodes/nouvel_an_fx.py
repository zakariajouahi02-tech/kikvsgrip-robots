"""Celebrations animees du Short « New Year Version » : chaque drapeau fete a sa facon.

fx(code, w, u) renvoie le drapeau (RGBA, w x 3w/4) a l'instant u (secondes depuis le debut de la fete).
u < 0 : drapeau normal. Les effets restent dans le drapeau et laissent les symboles lisibles.
"""
import functools
import math
import random

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import flag_disparait as FD
import flag_v2 as V

GOLD, WHITE, BLACK = (255, 205, 60), (255, 255, 255), (20, 20, 30)
COULEURS = [(255, 90, 120), (120, 210, 255), (255, 205, 60), (160, 255, 170), (230, 150, 255), (255, 255, 255)]


@functools.lru_cache(maxsize=64)
def base(code, w):
    return FD.flag_img(code, w).convert("RGBA")


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def glow_add(dst, layer, rayon=10, force=1.4):
    """Ajoute layer (RGBA) avec un halo lumineux (additif) sur dst (RGBA)."""
    a = np.asarray(layer).astype(np.float32)
    rgb = a[..., :3] * (a[..., 3:4] / 255.0)
    k = int(rayon) * 2 + 1
    halo = cv2.GaussianBlur(rgb, (k, k), 0) * force
    d = np.asarray(dst).astype(np.float32)
    d[..., :3] = np.clip(d[..., :3] + halo + rgb, 0, 255)
    return Image.fromarray(d.astype(np.uint8))


def gerbe(d, cx, cy, u, col, rnd, n=26, R=110, ep=4, gravite=60, trace=True):
    """Feu d'artifice : particules qui partent, ralentissent, tombent et s'eteignent (u en s, 0 a 1.4)."""
    if u < 0 or u > 1.5:
        return
    al = int(255 * max(0.0, 1 - u / 1.5))
    r = R * (1 - math.exp(-u * 4.5))
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.05, 0.05)
        rr = r * rnd.uniform(0.85, 1.05)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) + gravite * u * u
        if trace:
            x0, y0 = cx + rr * 0.72 * math.cos(a), cy + rr * 0.72 * math.sin(a) + gravite * u * u * 0.8
            d.line((x0, y0, x, y), fill=(*col, al // 2), width=max(1, ep - 1))
        d.ellipse((x - ep, y - ep, x + ep, y + ep), fill=(*col, al))


def couche(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


# ------------------------------------------------------------------ Japon : le cercle devient une horloge qui sonne minuit
def fx_JP(w, u):
    im = base("JP", w).copy()
    h = im.height
    if u < 0:
        return im
    cx, cy, R = w / 2, h / 2, h * 3 / 10
    d = ImageDraw.Draw(im)
    p = ease(u / 0.5)
    for k in range(12):
        if k / 12 > p:
            continue
        a = 2 * math.pi * k / 12 - math.pi / 2
        l = 0.2 if k % 3 == 0 else 0.1
        d.line((cx + R * 0.9 * math.cos(a), cy + R * 0.9 * math.sin(a), cx + R * (0.9 - l) * math.cos(a), cy + R * (0.9 - l) * math.sin(a)),
               fill=WHITE, width=9 if k % 3 == 0 else 5)
    # aiguilles : la grande file vers midi
    ang = -math.pi / 2 - max(0.0, 1 - ease(u / 0.9)) * 2 * math.pi * 1.5
    d.line((cx, cy, cx + R * 0.72 * math.cos(ang), cy + R * 0.72 * math.sin(ang)), fill=WHITE, width=12)
    d.line((cx, cy, cx, cy - R * 0.5), fill=WHITE, width=16)
    d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=WHITE)
    L = couche(w, h)
    dl = ImageDraw.Draw(L)
    if u >= 0.95:                                  # DING : onde de choc + gerbes autour du cercle
        v = u - 0.95
        rr = R * (1 + v * 2.2)
        dl.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 230, 150, int(255 * max(0, 1 - v * 1.6))), width=8)
        rnd = random.Random(1)
        for j, (a, c) in enumerate(((-2.4, COULEURS[0]), (-0.7, COULEURS[1]), (0.7, COULEURS[2]), (2.4, COULEURS[3]))):
            gerbe(dl, cx + R * 1.75 * math.cos(a), cy + R * 1.2 * math.sin(a), v - j * 0.12, c, rnd, R=h * 0.22, ep=6, n=32)
        for j, (x, y) in enumerate(((w * 0.13, h * 0.2), (w * 0.87, h * 0.8))):
            gerbe(dl, x, y, v - 0.7 - j * 0.2, COULEURS[(j + 4) % 6], rnd, R=h * 0.2, ep=5, n=30)
    return glow_add(im, L, 8, 1.2)


# ------------------------------------------------------------------ Kiribati : 2027 se leve avec le soleil
def fx_KI(w, u):
    im = base("KI", w).copy()
    h = im.height
    if u < 0:
        return im
    p = ease(u / 0.9)
    y = h * (0.66 - 0.2 * p)
    L = couche(w, h)
    t = V.txt_sprite("2027", int(h * 0.2), (255, 235, 80), 16)
    L.alpha_composite(t, (int(w / 2 - t.width / 2), int(y - t.height / 2)))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((0, 0, w, int(h * 0.62)), fill=255)        # sort de derriere la mer
    L.putalpha(Image.fromarray(np.minimum(np.asarray(L.getchannel("A")), np.asarray(m))))
    im = glow_add(im, L.filter(ImageFilter.GaussianBlur(6)), 14, 0.5)
    im.alpha_composite(L)                                                    # le texte net par-dessus le halo
    G = couche(w, h)
    dg = ImageDraw.Draw(G)
    rnd = random.Random(2)
    for j, (x, yy) in enumerate(((w * 0.15, h * 0.2), (w * 0.85, h * 0.18), (w * 0.5, h * 0.12), (w * 0.3, h * 0.3))):
        gerbe(dg, x, yy, u - 0.9 - j * 0.25, COULEURS[j], rnd, R=h * 0.2, ep=6, n=30)
    return glow_add(im, G, 7, 1.2)


# ------------------------------------------------------------------ Nordiques : une meche allume la croix, puis bouquet dans les coins
@functools.lru_cache(maxsize=16)
def croix(code, w):
    im = base(code, w)
    h = im.height
    a = np.asarray(im.convert("RGB")).astype(int)
    f = a[3, 3]
    xs = [x for x in range(w) if np.abs(a[int(h * 0.08), x] - f).sum() > 80]
    ys = [y for y in range(h) if np.abs(a[y, int(w * 0.96)] - f).sum() > 80]
    return (min(xs), max(xs), min(ys), max(ys)) if xs and ys else (int(w * 0.3), int(w * 0.42), int(h * 0.42), int(h * 0.58))


def fx_nordique(code, w, u):
    im = base(code, w).copy()
    h = im.height
    if u < 0:
        return im
    x0, x1, y0, y1 = croix(code, w)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    p = ease(u / 0.9)
    L = couche(w, h)
    d = ImageDraw.Draw(L)
    e = max(6, (x1 - x0) // 5)
    # trainee doree : horizontale de gauche a droite, verticale du haut vers le bas
    d.line((0, ym, w * p, ym), fill=(255, 215, 90, 255), width=e)
    d.line((xm, 0, xm, h * p), fill=(255, 215, 90, 255), width=e)
    for (x, y) in ((w * p, ym), (xm, h * p)):
        if p < 1:
            d.ellipse((x - e * 2, y - e * 2, x + e * 2, y + e * 2), fill=(255, 255, 230, 255))
    im = glow_add(im, L, 12, 1.0)
    G = couche(w, h)
    dg = ImageDraw.Draw(G)
    rnd = random.Random(sum(map(ord, code)))
    coins = ((x0 / 2, y0 / 2), ((x1 + w) / 2, y0 / 2), (x0 / 2, (y1 + h) / 2), ((x1 + w) / 2, (y1 + h) / 2))
    for j, (x, y) in enumerate(coins):
        gerbe(dg, x, y, u - 0.9 - j * 0.15, COULEURS[j % 6], rnd, R=min(h, w) * 0.24, ep=max(3, w // 120), n=30)
    return glow_add(im, G, 6, 1.2)


# ------------------------------------------------------------------ Bresil : le globe devient une boule disco qui tourne
@functools.lru_cache(maxsize=4)
def masque_globe(w):
    h = w * 3 // 4
    return w / 2, h / 2, h * 0.2625


def fx_BR(w, u):
    im = base("BR", w).copy()
    h = im.height
    if u < 0:
        return im
    cx, cy, R = masque_globe(w)
    p = ease(u / 0.6)
    # rayons de lumiere qui tournent
    L = couche(w, h)
    d = ImageDraw.Draw(L)
    for k in range(6):
        a = u * 1.2 + k * math.pi / 3
        d.polygon([(cx, cy), (cx + 900 * math.cos(a - 0.06), cy + 900 * math.sin(a - 0.06)), (cx + 900 * math.cos(a + 0.06), cy + 900 * math.sin(a + 0.06))],
                  fill=(255, 255, 255, int(70 * p)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(4)))
    # carreaux miroirs : la lumiere glisse (impression de rotation)
    B = couche(w, h)
    bd = ImageDraw.Draw(B)
    n = 12
    for i in range(n):
        for j in range(n):
            x = cx - R + (i + 0.5) * 2 * R / n
            y = cy - R + (j + 0.5) * 2 * R / n
            if math.hypot(x - cx, y - cy) > R:
                continue
            g = int(150 + 90 * (0.5 + 0.5 * math.sin(i * 0.9 - u * 6 + j * 0.3)))
            bd.rectangle((x - R / n + 1.5, y - R / n + 1.5, x + R / n - 1.5, y + R / n - 1.5), fill=(g, g, min(255, g + 30), int(255 * p)))
    im.alpha_composite(B)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=(30, 40, 90, int(255 * p)), width=5)
    S = couche(w, h)
    ds = ImageDraw.Draw(S)
    rnd = random.Random(int(u * 6))
    for _ in range(4):                               # scintillements
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, R * 0.9)
        x, y, s = cx + rr * math.cos(a), cy + rr * math.sin(a), rnd.uniform(6, 12)
        ds.line((x - s, y, x + s, y), fill=WHITE, width=3)
        ds.line((x, y - s, x, y + s), fill=WHITE, width=3)
    return glow_add(im, S, 6, 1.5)


# ------------------------------------------------------------------ Canada : une meche fait le tour de la feuille, puis la feuille eclate en feu d'artifice en forme de feuille
@functools.lru_cache(maxsize=4)
def contour_feuille(w):
    im = base("CA", w)
    a = np.asarray(im.convert("RGB")).astype(int)
    h = im.height
    m = ((a[..., 0] > 180) & (a[..., 1] < 80)).astype(np.uint8) * 255
    m[:, : int(w * 0.27)] = 0
    m[:, int(w * 0.73):] = 0
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(float)
    return c, c[:, 0].mean(), c[:, 1].mean()


def fx_CA(w, u):
    im = base("CA", w).copy()
    h = im.height
    if u < 0:
        return im
    c, cx, cy = contour_feuille(w)
    n = len(c)
    L = couche(w, h)
    d = ImageDraw.Draw(L)
    p = ease(u / 0.8)
    k = int(n * p)
    if k > 2:
        pts = [tuple(q) for q in c[:k:3]]
        d.line(pts, fill=(255, 220, 110, 255), width=6)
        if p < 1:
            x, y = c[k - 1]
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 255, 230, 255))
    if u >= 0.85:                                     # le bouquet en forme de feuille s'ouvre
        v = u - 0.85
        sc = 1 + 0.9 * (1 - math.exp(-v * 4))
        al = int(255 * max(0, 1 - v / 1.6))
        rnd = random.Random(3)
        for q in c[:: max(1, n // 120)]:
            x = cx + (q[0] - cx) * sc
            y = cy + (q[1] - cy) * sc + 40 * v * v
            col = rnd.choice([(255, 80, 80), (255, 205, 60), (255, 255, 255)])
            d.line((cx + (q[0] - cx) * (sc - 0.25), cy + (q[1] - cy) * (sc - 0.25) + 30 * v * v, x, y), fill=(*col, al // 2), width=3)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(*col, al))
    return glow_add(im, L, 9, 1.2)


# ------------------------------------------------------------------ USA : les bandes ondulent, 4 fusees partent du canton
def fx_US(w, u):
    b = base("US", w)
    h = b.height
    if u < 0:
        return b.copy()
    p = ease(u / 0.5)
    a = np.asarray(b)
    out = np.empty_like(a)
    for x in range(w):
        out[:, x] = np.roll(a[:, x], int(p * 9 * math.sin(x / w * 4 * math.pi - u * 5)), axis=0)
    cw, ch = int(w * 0.4), int(h * 7 / 13)
    out[:ch, :cw] = a[:ch, :cw]
    im = Image.fromarray(out)
    L = couche(w, h)
    d = ImageDraw.Draw(L)
    rnd = random.Random(5)
    for j in range(4):
        t0 = 0.3 + j * 0.3
        x0, y0 = cw * (0.2 + 0.2 * j), ch * 0.8
        xe, ye = w * (0.45 + 0.15 * j), h * (0.18 + 0.08 * (j % 2))
        v = u - t0
        if 0 <= v < 0.45:                             # la fusee monte
            q = ease(v / 0.45)
            x, y = x0 + (xe - x0) * q, y0 + (ye - y0) * q
            d.line((x0 + (xe - x0) * max(0, q - 0.25), y0 + (ye - y0) * max(0, q - 0.25), x, y), fill=(255, 230, 160, 220), width=4)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
        gerbe(d, xe, ye, v - 0.45, COULEURS[j], rnd, R=h * 0.22, ep=6, n=32)
    # les etoiles scintillent
    for i in range(9):
        for jj in range(6 if i % 2 == 0 else 5):
            if (i * 7 + jj * 3 + int(u * 8)) % 9 == 0:
                x = cw * (jj + (0.5 if i % 2 == 0 else 1.0)) / 6
                y = ch * (i + 0.55) / 9.4
                d.line((x - 9, y, x + 9, y), fill=WHITE, width=3)
                d.line((x, y - 9, x, y + 9), fill=WHITE, width=3)
    return glow_add(im, L, 7, 1.3)


# ------------------------------------------------------------------ Philippines : le soleil tourne et lance des rayons, les pois de la chance tombent
def fx_PH(w, u):
    im = base("PH", w).copy()
    h = im.height
    if u < 0:
        return im
    cx, cy = w * 0.2165, h * 0.5
    L = couche(w, h)
    d = ImageDraw.Draw(L)
    p = ease(u / 0.6)
    for k in range(16):
        a = 2 * math.pi * k / 16 + u * 1.5
        r0, r1 = h * 0.09, h * (0.09 + 0.2 * p * (1.0 + 0.15 * math.sin(u * 8 + k)))
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=(255, 215, 80, 255), width=6)
        d.ellipse((cx + r1 * math.cos(a) - 5, cy + r1 * math.sin(a) - 5, cx + r1 * math.cos(a) + 5, cy + r1 * math.sin(a) + 5), fill=(255, 245, 190, 255))
    im = glow_add(im, L, 10, 1.1)
    d = ImageDraw.Draw(im)
    rnd = random.Random(6)
    for i in range(40):                               # les pois arrivent un par un (pour la chance)
        t0 = 0.5 + i * 0.035
        x, y = rnd.uniform(w * 0.45, w * 0.98), rnd.uniform(h * 0.04, h * 0.96)
        s = rnd.uniform(11, 17) * V.pop((u - t0) * 4)
        if s > 0:
            d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, 235))
    return im


FX = {"JP": fx_JP, "KI": fx_KI, "BR": fx_BR, "CA": fx_CA, "US": fx_US, "PH": fx_PH}


def fx(code, w, u):
    if code in FX:
        return FX[code](w, u)
    return fx_nordique(code, w, u)


# ------------------------------------------------------------------ la fete a l'ecran : flash, onde de choc, gros feux d'artifice et confettis autour du drapeau
def _glow_ecran(img, L, force=1.3):
    a = np.asarray(L)
    al = a[..., 3:4].astype(np.uint16)
    rgb = (a[..., :3].astype(np.uint16) * al // 255).astype(np.uint8)
    h, w = rgb.shape[:2]
    pt = cv2.resize(rgb, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    pt = cv2.GaussianBlur(pt, (0, 0), 6)
    halo = cv2.resize(pt, (w, h), interpolation=cv2.INTER_LINEAR)
    base_ = np.asarray(img.convert("RGB"))
    out = cv2.add(base_, cv2.addWeighted(halo, force, rgb, 1.0, 0))
    return Image.fromarray(out).convert("RGBA")


def fete_ecran(img, u, cx, cy, fw, fh, seed=0, W=1080, H=1920):
    """u : secondes depuis le debut de la fete. Renvoie la nouvelle image (RGBA)."""
    if u < 0 or u > 3.2:
        return img
    rnd = random.Random(seed)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    # onde de choc doree
    if u < 0.7:
        rr = 60 + u * 1300
        d.ellipse((cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8), outline=(255, 220, 120, int(230 * (1 - u / 0.7))), width=14)
    # 6 gros feux d'artifice autour du drapeau
    pos = [(cx - fw * 0.42, cy - fh * 0.38), (cx + fw * 0.42, cy - fh * 0.4), (cx - fw * 0.5, cy + fh * 0.2),
           (cx + fw * 0.5, cy + fh * 0.15), (cx - fw * 0.05, cy - fh * 0.3), (cx + fw * 0.15, cy + fh * 0.35)]
    for j, (x, y) in enumerate(pos):
        col = COULEURS[(j + seed) % len(COULEURS)]
        gerbe(d, x + rnd.uniform(-30, 30), y + rnd.uniform(-20, 20), u - 0.1 - j * 0.16, col, rnd, n=34, R=rnd.uniform(190, 250), ep=7, gravite=90)
    # confettis qui tombent sur tout l'ecran
    for k in range(70):
        x0 = rnd.uniform(0, W)
        v = rnd.uniform(500, 900)
        y = -40 + (u - rnd.uniform(0, 0.5)) * v
        if y < -40 or y > H * 0.62:
            continue
        x = x0 + 40 * math.sin(u * rnd.uniform(3, 6) + k)
        a = u * rnd.uniform(4, 9) + k
        s, e = rnd.uniform(10, 16), rnd.uniform(4, 7)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x + px * ca - py * sa * abs(math.cos(a * 1.7)), y + px * sa + py * ca * abs(math.cos(a * 1.7))) for px, py in ((-s, -e), (s, -e), (s, e), (-s, e))]
        col = COULEURS[k % len(COULEURS)]
        d.polygon(pts, fill=(*col, int(255 * max(0, min(1, (3.2 - u) / 0.6)))))
    out = _glow_ecran(img, L, 1.1)
    # flash blanc sur le drapeau
    if u < 0.3:
        f = Image.new("RGBA", (int(fw), int(fh)), (255, 255, 240, int(210 * (1 - u / 0.3))))
        out.alpha_composite(f, (int(cx - fw / 2), int(cy - fh / 2)))
    return out

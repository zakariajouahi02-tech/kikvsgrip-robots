"""Miniatures a tester (Test & Compare) pour « Is Roblox Banned in YOUR Country? » (Kik vs Grip).

Aucun logo Roblox, aucun drapeau de pays exclu. Seuls les pays dont le statut est verifie sont colores.
  python3 mini_roblox.py   -> /tmp/w/rb/roblox_A.jpg, _B.jpg, _C.jpg
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import son_drapeau as S  # noqa: E402

W, H = 1280, 720
OUT = "/tmp/w/rb"
GEO = os.path.join(HERE, "..", "projects", "vexocarte", "cartes", "ne_50m_admin_0_countries.geojson")
BANNI = {"EGY", "QAT", "OMN"}                                        # verifies, hors pays exclus
RESTREINT = {"VNM", "IDN", "SAU", "ARE", "DZA", "KWT", "JOR"}
ROUGE, ORANGE, NEUTRE = (235, 50, 60), (255, 160, 30), (70, 90, 140)
R = S.Rendu()


def carte(w, h, lon0=-170, lon1=190, lat0=-58, lat1=80):
    img = np.zeros((h, w, 4), np.uint8)
    g = json.load(open(GEO))
    def xy(lon, lat):
        if lon < lon0:
            lon += 360
        return ((lon - lon0) / (lon1 - lon0) * w, (lat1 - lat) / (lat1 - lat0) * h)
    for f in g["features"]:
        iso = f["properties"]["ADM0_A3"]
        if iso == "ATA":
            continue
        col = ROUGE if iso in BANNI else ORANGE if iso in RESTREINT else NEUTRE
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            pts = np.array([xy(*p) for p in poly[0]], np.float32)
            cv2.fillPoly(img, [np.round(pts * 8).astype(np.int32)], (*col, 255), cv2.LINE_AA, 3)
            cv2.polylines(img, [np.round(pts * 8).astype(np.int32)], True, (20, 28, 60, 255), 1, cv2.LINE_AA, 3)
    return Image.fromarray(img), xy


def cadenas(s):
    sp = Image.new("RGBA", (s, int(s * 1.25)), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    e = max(3, s // 12)
    d.arc((s * 0.22, 0, s * 0.78, s * 0.62), 180, 360, fill=(30, 30, 40), width=int(s * 0.16))
    d.arc((s * 0.22 + e, e, s * 0.78 - e, s * 0.62 - e), 180, 360, fill=(200, 200, 210), width=int(s * 0.16) - 2 * e)
    d.rounded_rectangle((0, s * 0.42, s, s * 1.22), radius=s // 7, fill=(235, 50, 60), outline=(30, 30, 40), width=e)
    d.ellipse((s * 0.42, s * 0.66, s * 0.58, s * 0.82), fill=(30, 30, 40))
    d.rectangle((s * 0.47, s * 0.78, s * 0.53, s * 0.98), fill=(30, 30, 40))
    return sp


def fond(c1=(16, 22, 52), c2=(40, 60, 140)):
    a = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - W / 2, yy - H / 2) / np.hypot(W / 2, H / 2)
    for k in range(3):
        a[..., k] = c2[k] * (1 - r) + c1[k] * r
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")


def ombre(sp, r=10, o=(8, 10)):
    s = Image.new("RGBA", (sp.width + 60, sp.height + 60), (0, 0, 0, 0))
    m = Image.new("RGBA", sp.size, (0, 0, 0, 160))
    s.paste(m, (30 + o[0], 30 + o[1]), sp)
    s = s.filter(ImageFilter.GaussianBlur(r))
    s.alpha_composite(sp, (30, 30))
    return s


def kik(expr, w):
    return ombre(V.kik(expr, w))


def grip(w):
    return ombre(R.grip_sp(w))


def A():
    """Carte du monde : rouge = banni, orange = restreint."""
    img = fond()
    m, xy = carte(1280, 560)
    img.alpha_composite(m, (0, 150))
    for iso, lon, lat in (("EGY", 30, 26), ("QAT", 51.2, 25.3), ("OMN", 57, 21)):
        x, y = xy(lon, lat)
        c = cadenas(46 if iso != "QAT" else 34)
        img.alpha_composite(c, (int(x - c.width / 2), int(150 + y - c.height / 2) - (34 if iso == "QAT" else 0)))
    S.texte(img, (W / 2, 70), "IS ROBLOX BANNED", 92, S.WHITE, 10)
    S.texte(img, (W / 2, 170), "IN YOUR COUNTRY?", 92, S.YEL, 10)
    V.colle_sc(img, kik("shocked", 280), 165, 530)
    V.colle_sc(img, grip(280), 1120, 560)
    V.colle_sc(img, V.pilule_sp("195 COUNTRIES", 54, S.WHITE, (40, 50, 100)), W / 2, 655, 1)
    return img


def B():
    """5 drapeaux mysteres sous cadenas : la curiosite."""
    img = fond((40, 10, 20), (150, 30, 40))
    S.texte(img, (W / 2, 78), "5 COUNTRIES", 104, S.WHITE, 11)
    S.texte(img, (W / 2, 190), "BANNED ROBLOX!", 104, S.YEL, 11)
    for k in range(5):
        x = 190 + k * 225
        y = 395 + (14 if k % 2 else -8)
        c = Image.new("RGBA", (190, 140), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((0, 0, 189, 139), radius=16, fill=(30, 34, 60), outline=S.WHITE, width=6)
        d.text((95, 74), "?", font=V.font(96), fill=(255, 215, 0), anchor="mm")
        c = ombre(c.rotate([-6, 4, -3, 6, -5][k], resample=Image.BICUBIC, expand=True))
        V.colle_sc(img, c, x, y)
        V.colle_sc(img, cadenas(58), x + 62, y + 52)
    S.texte(img, (W / 2, 560), "IS YOURS ONE?", 76, S.WHITE, 9)
    V.colle_sc(img, kik("dizzy", 230), 150, 585)
    V.colle_sc(img, grip(220), 1150, 590)
    return img


def C():
    """OUI / NON : on joue ou c'est bloque ?"""
    img = Image.new("RGBA", (W, H))
    g = fond((20, 90, 50), (60, 200, 110))
    r = fond((90, 15, 25), (220, 50, 60))
    img.alpha_composite(g.crop((0, 0, W // 2, H)), (0, 0))
    img.alpha_composite(r.crop((W // 2, 0, W, H)), (W // 2, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(W / 2 - 30, 0), (W / 2 + 30, 0), (W / 2 - 10, H), (W / 2 - 70, H)], fill=S.WHITE)
    S.texte(img, (W / 2, 70), "CAN YOU PLAY ROBLOX?", 82, S.WHITE, 10)
    S.texte(img, (320, 190), "YES!", 130, S.WHITE, 12)
    S.texte(img, (960, 190), "BANNED!", 120, S.YEL, 12)
    V.colle_sc(img, kik("cheer", 330), 300, 470)
    V.colle_sc(img, kik("shocked", 300), 940, 480)
    c = cadenas(150)
    V.colle_sc(img, ombre(c), 1150, 420)
    V.colle_sc(img, V.pilule_sp("CHECK YOUR COUNTRY", 52, S.WHITE, (30, 34, 60)), W / 2, 660, 1)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, f in (("A", A), ("B", B), ("C", C)):
        f().convert("RGB").save(f"{OUT}/roblox_{n}.jpg", quality=92)
        print(n)

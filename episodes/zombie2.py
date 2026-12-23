#!/usr/bin/env python3
"""Kik vs Grip : « 8 COUNTRIES VS ZOMBIE », partie 2 (Short 9:16, sans voix, comme la partie 1).

Refait sur le modele de l'episode 1 (youtube.com/shorts/mBgsVaI4v7o, fichier kikvsgrip_ep01_seed4281) :
stade abandonne au coucher du soleil devant la ville, gardien zombie geant, 8 drapeaux qui courent,
une elimination par piege (ballon, explosion, filet, pilier, main du zombie), « PICK YOUR FLAG! »,
tableau « N COUNTRIES LEFT », saut final vers EXIT, « 1 SURVIVOR! », teaser de la partie 3.
Kik et Grip : les dessins de la serie (assets_zombie/, decoupes de la couverture de Zak).
Aucun pays de pays_exclus.

  python3 zombie2.py stills <t> ... | go
"""
import math
import os
import subprocess
import sys
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import flag_disparait as FD  # noqa: E402

W, H, FPS, SR = V.W, V.H, 30, 44100
OUT = "/tmp/w/zomb"
ASSETS = os.path.join(HERE, "assets_zombie")
BLACK, WHITE, YEL, RED = V.BLACK, V.WHITE, V.YEL, V.RED
PAYS = [("CA", "CANADA"), ("JP", "JAPAN"), ("NG", "NIGERIA"), ("DE", "GERMANY"),
        ("FR", "FRANCE"), ("EG", "EGYPT"), ("KR", "S. KOREA"), ("AR", "ARGENTINA")]
NOMS = dict(PAYS)
GAGNANT = "CA"
SORTIES = [(6.0, "EG", "ballon"), (10.6, "KR", "boum"), (15.4, "DE", "filet"), (20.2, "AR", "pilier"),
           (21.4, "JP", "main"), (25.2, "NG", "boum"), (31.2, "FR", "chute")]
T_JUMP, T_WIN = 28.6, 31.6
T_CTA = 16.6
TOTAL = 36.0


def sortie(c):
    for t, cc, p in SORTIES:
        if cc == c:
            return t, p
    return None, None


def decor():
    rng = np.random.default_rng(42)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 900):
        k = y / 900
        d.line((0, y, W, y), fill=(int(90 + 160 * k), int(40 + 90 * k), int(110 - 40 * k)))
    d.ellipse((420, 560, 700, 840), fill=(255, 200, 90))
    for i in range(26):
        x = i * 46 + int(rng.integers(-10, 10))
        hb = int(rng.integers(140, 380))
        d.rectangle((x, 900 - hb, x + 44, 900), fill=(58, 34, 70))
        for wy in range(900 - hb + 16, 890, 34):
            for wx in (x + 8, x + 26):
                if rng.random() < 0.35:
                    d.rectangle((wx, wy, wx + 10, wy + 14), fill=(255, 210, 120))
    for x0 in (60, 900):
        for j in range(4):
            r = 30 + j * 16
            d.ellipse((x0 - r, 560 - j * 70 - r, x0 + r, 560 - j * 70 + r), fill=(80, 60, 90, 255))
    d.rectangle((0, 760, W, 1060), fill=(52, 30, 72))
    for row in range(6):
        y = 780 + row * 46
        for x in range(-10, W, 40):
            c = [(200, 50, 70), (50, 80, 180), (230, 190, 40)][(x // 40 + row) % 3]
            if rng.random() < 0.22:
                c = (40, 28, 56)
            d.rounded_rectangle((x, y, x + 34, y + 34), radius=7, fill=c)
    for x in (110, 970):
        d.rectangle((x - 9, 300, x + 9, 780), fill=(40, 40, 50))
        d.rounded_rectangle((x - 80, 240, x + 80, 320), radius=12, fill=(60, 60, 70))
        for i in range(4):
            d.ellipse((x - 68 + i * 36, 254, x - 40 + i * 36, 282), fill=(255, 250, 200) if i != 1 else (70, 70, 70))
    d.rectangle((0, 1040, W, 1110), fill=(25, 25, 35))
    for x, t, fg, bg in ((40, "KIK VS GRIP", WHITE, (200, 40, 60)), (390, "DANGER", BLACK, (250, 200, 0)),
                         (700, "EXIT", WHITE, (40, 170, 90))):
        d.rounded_rectangle((x, 1048, x + 300, 1102), radius=10, fill=bg)
        d.text((x + 150, 1076), t, font=V.font(40), fill=fg, anchor="mm")
    return im


def pelouse(off):
    im = Image.new("RGBA", (W, H - 1110), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    bw = 150
    for i in range(-1, W // bw + 3):
        x = i * bw - (off % (2 * bw))
        d.rectangle((x, 0, x + bw, im.height), fill=(74, 158, 64) if i % 2 == 0 else (64, 142, 56))
    rng = np.random.default_rng(9)
    for _ in range(90):
        x = (rng.uniform(0, W + 200) - off) % (W + 200) - 100
        y = rng.uniform(20, im.height - 10)
        d.line((x, y, x - 6, y - 14), fill=(40, 100, 40), width=3)
        d.line((x, y, x + 6, y - 14), fill=(40, 100, 40), width=3)
    d.line((0, 30, W, 30), fill=(235, 240, 235), width=9)
    d.line((0, im.height - 120, W, im.height - 120), fill=(235, 240, 235), width=9)
    for k in range(3):
        x = (k * 430 + 300 - off * 1.0) % (W + 400) - 200
        y = 120 + k * 210
        d.polygon(((x, y), (x - 26, y + 60), (x + 26, y + 60)), fill=(250, 120, 30), outline=BLACK)
        d.rectangle((x - 20, y + 32, x + 20, y + 42), fill=WHITE)
    return im


def zombie(bouche=0.5, bras=0.0):
    im = Image.new("RGBA", (700, 980), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    VERT, VERT2, VIOL, VIOL2 = (112, 156, 92), (92, 132, 76), (110, 50, 150), (80, 34, 112)
    d.rounded_rectangle((160, 470, 540, 860), radius=70, fill=BLACK)
    d.rounded_rectangle((174, 484, 526, 846), radius=60, fill=VIOL)
    d.polygon(((174, 600), (526, 560), (526, 600), (174, 640)), fill=VIOL2)
    d.line((250, 500, 450, 560), fill=(240, 190, 40), width=26)
    d.text((350, 720), "1", font=V.font(150), fill=(235, 230, 245), anchor="mm", stroke_width=8, stroke_fill=BLACK)
    for x in (260, 440):
        d.rounded_rectangle((x - 46, 840, x + 46, 960), radius=22, fill=BLACK)
        d.rounded_rectangle((x - 36, 846, x + 36, 950), radius=18, fill=VERT2)
        d.ellipse((x - 70, 920, x + 60, 975), fill=BLACK)
        d.ellipse((x - 62, 926, x + 52, 968), fill=(60, 50, 60))
    for cote in (-1, 1):
        x0 = 350 + cote * 170
        x1 = 350 + cote * (250 + 80 * bras)
        y1 = 660 - 260 * bras
        d.line((x0, 540, x1, y1), fill=BLACK, width=78)
        d.line((x0, 540, x1, y1), fill=VERT, width=56)
        d.ellipse((x1 - 78, y1 - 78, x1 + 78, y1 + 78), fill=BLACK)
        d.ellipse((x1 - 66, y1 - 66, x1 + 66, y1 + 66), fill=(245, 140, 40))
        for f in range(4):
            fx = x1 - 50 + f * 33
            d.rounded_rectangle((fx - 14, y1 - 108, fx + 14, y1 - 44), radius=14, fill=BLACK)
            d.rounded_rectangle((fx - 8, y1 - 102, fx + 8, y1 - 50), radius=9, fill=(245, 140, 40))
    for hx, hy in ((250, 60), (330, 20), (420, 40)):
        d.polygon(((hx - 26, hy + 90), (hx, hy), (hx + 26, hy + 90)), fill=BLACK)
        d.polygon(((hx - 16, hy + 86), (hx, hy + 18), (hx + 16, hy + 86)), fill=VIOL2)
    d.ellipse((140, 70, 560, 520), fill=BLACK)
    d.ellipse((154, 84, 546, 506), fill=VERT)
    d.chord((154, 84, 546, 506), 210, 330, fill=(126, 170, 104))
    d.line((300, 92, 330, 170, 300, 220, 320, 270), fill=(60, 80, 50), width=8)
    for i in range(4):
        d.line((185 + i * 14, 300, 185 + i * 14, 340), fill=(60, 80, 50), width=6)
    d.line((178, 320, 240, 320), fill=(60, 80, 50), width=6)
    for x in (270, 430):
        d.ellipse((x - 78, 200, x + 78, 356), fill=BLACK)
        d.ellipse((x - 68, 210, x + 68, 346), fill=(90, 50, 110))
        d.ellipse((x - 54, 224, x + 54, 332), fill=(255, 180, 40))
        d.ellipse((x - 20, 258, x + 20, 300), fill=BLACK)
        d.ellipse((x - 8, 264, x + 4, 276), fill=WHITE)
    d.polygon(((170, 176), (330, 230), (318, 258), (168, 210)), fill=BLACK)
    d.polygon(((530, 176), (370, 230), (382, 258), (532, 210)), fill=BLACK)
    d.ellipse((322, 340, 378, 384), fill=BLACK)
    d.ellipse((328, 346, 372, 378), fill=(110, 170, 100))
    d.ellipse((337, 356, 347, 368), fill=BLACK)
    d.ellipse((353, 356, 363, 368), fill=BLACK)
    hb = 80 + 90 * bouche
    d.rounded_rectangle((210, 392, 490, 392 + hb), radius=40, fill=BLACK)
    d.rounded_rectangle((222, 402, 478, 380 + hb), radius=34, fill=(70, 20, 50))
    d.ellipse((290, 340 + hb, 420, 386 + hb), fill=(240, 120, 150))
    for i in range(6):
        x = 232 + i * 42
        d.polygon(((x, 402), (x + 30, 402), (x + 15, 450)), fill=(250, 240, 200))
    for i in range(4):
        x = 262 + i * 46
        d.polygon(((x, 380 + hb), (x + 26, 380 + hb), (x + 13, 344 + hb)), fill=(250, 240, 200))
    d.line((452, 400 + hb * 0.6, 456, 430 + hb), fill=(150, 240, 110), width=10)
    d.ellipse((444, 420 + hb, 468, 446 + hb), fill=(150, 240, 110))
    return V.ombre_portee(im, 14, 18, 12, 150)


_cour = {}


def coureur(code, phase, cri=False, ko=False):
    k = (code, int(phase * 8) % 8, cri, ko)
    if k in _cour:
        return _cour[k]
    fw, fh = 176, 128
    im = Image.new("RGBA", (fw + 90, fh + 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = math.sin(phase * 2 * math.pi)
    ox = 45
    for s, x in ((1, ox + 60), (-1, ox + 120)):
        dx = 28 * a * s
        d.line((x, fh + 22, x + dx, fh + 86), fill=BLACK, width=16)
        d.ellipse((x + dx - 24, fh + 74, x + dx + 26, fh + 102), fill=BLACK)
        d.ellipse((x + dx - 18, fh + 78, x + dx + 20, fh + 97), fill=WHITE)
    for s, x in ((-1, ox + 6), (1, ox + fw + 34)):
        d.line((x, 70, x + 34 * s, 70 - 30 * a * s), fill=BLACK, width=14)
        d.ellipse((x + 34 * s - 13, 70 - 30 * a * s - 13, x + 34 * s + 13, 70 - 30 * a * s + 13), fill=WHITE, outline=BLACK, width=4)
    fl = FD.flag_img(code, fw).convert("RGBA").resize((fw, fh))
    m = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), radius=18, fill=255)
    d.rounded_rectangle((ox + 6, 6, ox + fw + 34, fh + 34), radius=26, fill=BLACK)
    d.rounded_rectangle((ox + 12, 12, ox + fw + 28, fh + 28), radius=22, fill=WHITE)
    im.paste(fl, (ox + 20, 20), m)
    for x in (ox + 78, ox + 138):
        if ko:
            d.line((x - 16, 40, x + 16, 72), fill=BLACK, width=8)
            d.line((x - 16, 72, x + 16, 40), fill=BLACK, width=8)
            continue
        d.ellipse((x - 26, 28, x + 26, 86), fill=BLACK)
        d.ellipse((x - 21, 33, x + 21, 81), fill=WHITE)
        px = x - 8 if cri else x - 4
        d.ellipse((px - 10, 46, px + 10, 68), fill=BLACK)
    if cri or ko:
        d.ellipse((ox + 92, 92, ox + 124, 130), fill=BLACK)
        d.ellipse((ox + 98, 106, ox + 118, 126), fill=(240, 110, 130))
    else:
        d.arc((ox + 88, 86, ox + 128, 112), 20, 160, fill=BLACK, width=7)
    out = V.ombre_portee(im, 8, 10, 6, 110)
    _cour[k] = out
    return out


def etiquette_perso(txt, col):
    im = Image.new("RGBA", (220, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(((20, 10), (200, 10), (200, 70), (120, 70), (100, 100), (90, 70), (20, 70)), fill=BLACK)
    d.polygon(((28, 18), (192, 18), (192, 62), (116, 62), (100, 86), (94, 62), (28, 62)), fill=col)
    d.text((110, 40), txt, font=V.font(44), fill=WHITE if col != YEL else BLACK, anchor="mm")
    return im


def tableau(t, flash=None, fin=False):
    im = Image.new("RGBA", (900, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 899, 329), radius=36, fill=(20, 20, 30, 235), outline=WHITE, width=5)
    restants = 8 - sum(t >= x[0] for x in SORTIES)
    titre = "1 SURVIVOR!" if fin else (f"{restants} COUNTRIES LEFT" if restants > 1 else "1 COUNTRY LEFT")
    d.text((450, 52), titre, font=V.font(64), fill=YEL, anchor="mm", stroke_width=5, stroke_fill=BLACK)
    for i, (c, nom) in enumerate(PAYS):
        x, y = 120 + (i % 4) * 220, 128 + (i // 4) * 96
        fl = FD.flag_img(c, 92).convert("RGBA").resize((92, 62))
        ts, _ = sortie(c)
        sorti = ts is not None and t >= ts
        if sorti:
            fl = Image.blend(fl, Image.new("RGBA", fl.size, (30, 30, 40, 255)), 0.55)
        im.alpha_composite(fl, (x - 46, y - 40))
        d.text((x, y + 38), nom, font=V.font(24), fill=(120, 120, 130) if sorti else WHITE, anchor="mm")
        if sorti:
            for a, b in (((x - 50, y - 44), (x + 50, y + 26)), ((x - 50, y + 26), (x + 50, y - 44))):
                d.line((a, b), fill=BLACK, width=14)
                d.line((a, b), fill=RED, width=8)
        if flash == c or (fin and c == GAGNANT):
            d.rounded_rectangle((x - 56, y - 48, x + 56, y + 52), radius=10, outline=YEL, width=7)
    return im


def eclat_etoile(r, col=(255, 220, 40)):
    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(24):
        a = i * math.pi / 12
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((r + 10 + rr * math.cos(a), r + 10 + rr * math.sin(a)))
    d.polygon(pts, fill=BLACK)
    d.polygon([(r + 10 + (x - r - 10) * 0.9, r + 10 + (y - r - 10) * 0.9) for x, y in pts], fill=col)
    d.polygon([(r + 10 + (x - r - 10) * 0.5, r + 10 + (y - r - 10) * 0.5) for x, y in pts], fill=(255, 255, 230))
    return im


class Film:
    def __init__(self, cta="SUBSCRIBE"):
        self.cta = cta
        self.fond = decor()
        self.zomb = {(b, a): zombie(b / 4, a / 4) for b in range(5) for a in range(5)}
        kk = Image.open(f"{ASSETS}/kik_sneakers.png").convert("RGBA")
        gg = Image.open(f"{ASSETS}/grip_sneakers.png").convert("RGBA")
        self.kik = V.ombre_portee(kk.resize((230, round(230 * kk.height / kk.width)), Image.LANCZOS), 8, 10, 6, 120)
        self.grip = V.ombre_portee(gg.resize((300, round(300 * gg.height / gg.width)), Image.LANCZOS), 8, 10, 6, 120)
        self.tag_kik = etiquette_perso("KIK!", YEL)
        self.tag_grip = etiquette_perso("GRIP!", (30, 170, 140))
        self.boum = eclat_etoile(170)
        rng = np.random.default_rng(3)
        cols = [(600, 1250), (800, 1250), (980, 1250), (560, 1430), (760, 1430), (960, 1430), (660, 1600), (880, 1600)]
        self.place = {c: (cols[i][0] + rng.uniform(-20, 20), cols[i][1] + rng.uniform(-15, 15), rng.uniform(0, 1))
                      for i, (c, _) in enumerate(PAYS)}
        self.debris = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(60, 140), rng.uniform(0, 6.28)) for _ in range(26)]
        self.confettis = [(rng.uniform(80, 1000), rng.uniform(-600, 0), rng.uniform(250, 520), rng.uniform(0, 6.28),
                           [(255, 70, 70), (255, 220, 0), (70, 200, 255), (90, 220, 120), (255, 255, 255)][i % 5]) for i in range(80)]
        km = V.L.K.kik_sprite("happy", (0.3, -0.5))
        km = km.crop(km.getbbox())
        self.kik_mini = km.resize((54, round(54 * km.height / km.width)), Image.LANCZOS).convert("RGBA")

    def pos(self, c, t):
        bx, by, ph = self.place[c]
        x = bx + 30 * math.sin(t * 1.7 + ph * 6)
        y = by + 16 * math.sin(t * 2.3 + ph * 5) - abs(math.sin((t * 3.2 + ph) * math.pi)) * 24
        ts, piege = sortie(c)
        etat, rot = "court", 0
        if ts is not None and t >= ts:
            u = t - ts
            etat = "sorti"
            if piege in ("ballon", "boum"):
                x, y, rot = x + 500 * u, y - 900 * u + 1400 * u * u, u * 720
            elif piege == "pilier":
                y = y + 10
            elif piege == "main":
                x, y = x - 700 * u, y - 200 * u
            elif piege == "chute":
                x, y, rot = 560 + 120 * u, 1240 + 1600 * u * u, u * 300
            if u > 1.2:
                etat = "parti"
        if t >= T_JUMP and c in (GAGNANT, "FR") and etat == "court":
            u = t - T_JUMP
            k = min(1.0, u / 1.6)
            if c == GAGNANT:
                sx, sy = 380, 1300
                x, y = sx + (840 - sx) * k, sy - 380 * math.sin(k * math.pi) + (1040 - sy) * k
                if u > 1.6:
                    x, y = 840 + 6 * math.sin(t * 8), 1040
            else:
                sx, sy = 380, 1460
                x, y = sx + (560 - sx) * k, sy - 240 * math.sin(k * math.pi) + (1240 - sy) * k
        return x, y, rot, etat

    def scene(self, t):
        im = self.fond.copy()
        fin = t >= T_WIN
        im.alpha_composite(pelouse(t * (520 if t < T_JUMP else 120)), (0, 1110))
        d = ImageDraw.Draw(im)
        if t >= T_JUMP - 0.6:
            d.rectangle((470, 1180, 700, H), fill=(30, 20, 30))
            d.rectangle((470, 1180, 700, 1200), fill=(10, 8, 12))
            d.rounded_rectangle((700, 1110, 1020, 1160), radius=10, fill=(90, 90, 100), outline=BLACK, width=6)
            for j in range(4):
                d.rectangle((720 + j * 75, 1160, 760 + j * 75, H), fill=(140, 140, 150), outline=BLACK, width=5)
            d.rounded_rectangle((780, 860, 1040, 950), radius=14, fill=(40, 170, 90), outline=BLACK, width=6)
            d.text((910, 905), "EXIT", font=V.font(64), fill=WHITE, anchor="mm")
        prise = None
        for ts, c, p in SORTIES:
            if ts - 1.0 <= t < ts + 0.6:
                prise = (ts, c, p)
        zx, zy = 210, 1200
        za, zb = int(2 + 2 * math.sin(t * 3)) % 5, int(2 + 2 * math.sin(t * 5)) % 5
        if prise:
            u = (t - (prise[0] - 1.0)) / 1.6
            zx += 120 * math.sin(min(1.0, u) * math.pi)
            za, zb = (4 if prise[2] in ("main", "ballon") else 2), 4
        if t < 1.5:
            zx, zy, za, zb = 300 + 60 * t, 1150, 3, 4
        if t >= T_JUMP:
            zx -= min(1.0, (t - T_JUMP) / 0.8) * 130
        V.colle_sc(im, self.zomb[(zb, za)], zx, zy + 16 * math.sin(t * 6))
        if prise:
            ts, c, p = prise
            x, y, _, _ = self.pos(c, min(t, ts - 0.01))
            if p == "ballon" and t < ts:
                u = (t - (ts - 0.8)) / 0.8
                if u > 0:
                    bx = zx + 200 + (x - zx - 200) * u
                    by = zy - 200 + (y - zy + 200) * u - 200 * math.sin(u * math.pi)
                    d.ellipse((bx - 48, by - 48, bx + 48, by + 48), fill=BLACK)
                    d.ellipse((bx - 40, by - 40, bx + 40, by + 40), fill=(170, 240, 60))
            if p == "boum" and ts - 0.1 <= t < ts + 0.5:
                V.colle_sc(im, self.boum, x, y, 0.6 + 1.2 * (t - ts + 0.1))
            if p == "filet":
                u = min(1.0, max(0.0, (t - (ts - 0.5)) / 0.5))
                gy = y - 420 + 380 * u
                d.rectangle((x - 140, gy - 160, x + 140, gy + 10), outline=WHITE, width=12)
                for j in range(8):
                    d.line((x - 140 + j * 40, gy - 160, x - 140 + j * 40, gy + 10), fill=(230, 230, 230), width=3)
                for j in range(5):
                    d.line((x - 140, gy - 160 + j * 40, x + 140, gy - 160 + j * 40), fill=(230, 230, 230), width=3)
            if p == "pilier" and t >= ts - 0.6:
                u = min(1.0, (t - (ts - 0.6)) / 0.6)
                pil = Image.new("RGBA", (90, 520), (0, 0, 0, 0))
                ImageDraw.Draw(pil).rounded_rectangle((0, 0, 89, 519), radius=10, fill=(150, 150, 160), outline=BLACK, width=8)
                pil = pil.rotate(-80 + 80 * u, resample=Image.BICUBIC, expand=True)
                V.colle_sc(im, pil, x + 120 - 120 * u, y - 260 + 160 * u)
        V.colle_sc(im, self.grip, 930, 1700 - abs(math.sin(t * 6)) * 30)
        V.colle_sc(im, self.tag_grip, 930, 1440 - abs(math.sin(t * 6)) * 30)
        kx = 300 if not fin else 600
        V.colle_sc(im, self.kik, kx, 1720 - abs(math.sin(t * 8 + 1)) * 40)
        V.colle_sc(im, self.tag_kik, kx, 1470 - abs(math.sin(t * 8 + 1)) * 40)
        for c, _ in PAYS:
            x, y, rot, etat = self.pos(c, t)
            if etat == "parti":
                continue
            ts, p = sortie(c)
            if etat == "sorti" and p == "filet":
                V.colle_sc(im, coureur(c, 0, ko=True), x, y)
                continue
            if etat == "sorti" and p == "pilier":
                V.colle_sc(im, coureur(c, 0, ko=True).resize((240, 160)), x, y + 50)
                continue
            sp = coureur(c, t * 3.2 + self.place[c][2], cri=bool(prise) or t >= T_JUMP - 1, ko=(etat == "sorti"))
            sc = 1.25 if (c == GAGNANT and fin) else 1.0
            V.colle_sc(im, sp, x, y, sc, rot=int(rot) % 360 if rot else 0)
        return im, prise

    def image(self, t):
        im, prise = self.scene(t)
        fin = t >= T_WIN
        zoom, cx, cy = 1.0, W / 2, H / 2
        if t < 1.5:
            zoom, cx, cy = 1.35 - 0.2 * t / 1.5, 360, 1150
        elif prise:
            ts, c, p = prise
            x, y, _, _ = self.pos(c, min(t, ts - 0.01))
            k = max(0.0, min(1.0, (1 - abs((t - ts) / 1.0)) * 1.6))
            zoom, cx, cy = 1 + 0.28 * k, W / 2 + (x - W / 2) * 0.6 * k, H / 2 + (y - H / 2) * 0.6 * k
        elif t >= T_JUMP:
            k = min(1.0, (t - T_JUMP) / 0.6)
            zoom, cx, cy = 1 + 0.15 * k, W / 2 + 100 * k, H / 2 + 120 * k
        sx = sy = 0.0
        for ts, c, p in SORTIES:
            if 0 <= t - ts < 0.35:
                a = (0.35 - (t - ts)) / 0.35 * 22
                sx, sy = a * math.sin(t * 90), a * math.cos(t * 77)
        arr = np.asarray(im.convert("RGB"))
        if zoom > 1.001 or sx or sy:
            M = np.float32([[zoom, 0, W / 2 - cx * zoom + sx], [0, zoom, H / 2 - cy * zoom + sy]])
            arr = cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out = Image.fromarray(arr).convert("RGBA")
        d = ImageDraw.Draw(out)
        for x0, y0, v, ph in self.debris:
            y = (y0 + v * t) % H
            x = x0 + 20 * math.sin(ph + t)
            d.polygon(((x - 12, y), (x, y - 12), (x + 12, y), (x, y + 12)), fill=(70, 40, 90))
        flash = prise[1] if prise and t >= prise[0] else None
        V.colle_sc(out, tableau(t, flash, fin), W / 2, 200)
        if t < 1.6:
            V.colle_sc(out, V.txt_sprite("CAN YOUR COUNTRY", 84, WHITE, 12), W / 2, 450, V.pop(t * 5))
            V.colle_sc(out, V.txt_sprite("ESCAPE? PART 2!", 110, YEL, 14), W / 2, 570, V.pop(t * 5 - 0.4))
        elif t < 4.2:
            V.colle_sc(out, V.txt_sprite("PICK YOUR FLAG!", 112, YEL, 14), W / 2, 470, V.pop((t - 1.6) * 5), rot=int(4 * math.sin(t * 6)))
        if prise and t >= prise[0]:
            ts, c, p = prise
            V.colle_sc(out, V.txt_sprite(f"{NOMS[c]} OUT!", 104, (255, 80, 90), 14), W / 2, 470, V.pop((t - ts) * 5))
            restants = 8 - sum(t >= x[0] for x in SORTIES)
            V.colle_sc(out, V.txt_sprite(f"{restants} LEFT", 60, WHITE, 10), W / 2, 560, V.pop((t - ts) * 5 - 0.3))
        if T_JUMP - 0.4 <= t < T_JUMP + 1.4 and not (prise and t >= prise[0]):
            V.colle_sc(out, V.txt_sprite("JUMP!!", 150, YEL, 16), W / 2, 500, V.pop((t - T_JUMP + 0.4) * 5), rot=int(5 * math.sin(t * 8)))
        if T_CTA <= t < T_CTA + 2.3:
            u = t - T_CTA
            V.colle_sc(out, V.pilule_sp(self.cta, 110), W / 2, 700, V.pop(u * 4) * (1 - 0.05 * (0.5 + 0.5 * math.sin(u * 14))))
            V.colle_sc(out, V.txt_sprite("TO SEE WHO ESCAPES", 54, WHITE, 10), W / 2, 805, V.pop(u * 4 - 0.3))
        if fin:
            u = t - T_WIN
            V.colle_sc(out, V.txt_sprite("CANADA ESCAPES!", 96, YEL, 14), W / 2, 440, V.pop(u * 4))
            if u > 1.4:
                V.colle_sc(out, V.pilule_sp("PART 3...", 62, WHITE, RED), W / 2, 540, V.pop((u - 1.4) * 4))
                V.colle_sc(out, V.txt_sprite("COMMENT YOUR COUNTRY!", 60, WHITE, 12), W / 2, 630, V.pop((u - 1.7) * 4))
            for x, y0, v, ph, col in self.confettis:
                y = y0 + v * u
                if 0 < y < H:
                    xx = x + 30 * math.sin(ph + t * 4)
                    d.rectangle((xx - 9, y - 5, xx + 9, y + 5), fill=col)
        u = min(1.0, t / T_WIN)
        d.rounded_rectangle((40, 1868, W - 40, 1896), radius=14, fill=(0, 0, 0, 160))
        d.rounded_rectangle((46, 1873, 46 + (W - 92) * u, 1891), radius=9, fill=YEL)
        V.colle_sc(out, self.kik_mini, 46 + (W - 92) * u, 1882)
        return out.convert("RGB")


def son(total):
    buf = np.zeros(int((total + 1) * SR), dtype=np.float32)
    rng = np.random.default_rng(4)

    def add(t, sig):
        a = int(t * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(sig)] += sig[:len(buf) - a]

    def ton(f, dd, amp, dec):
        tt = np.arange(int(dd * SR)) / SR
        return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-dec * tt)).astype(np.float32)

    def bruit(dd, amp, lisse=40, dec=4):
        n = int(dd * SR)
        b = np.convolve(rng.standard_normal(n).astype(np.float32), np.ones(lisse) / lisse, mode="same")
        return (amp * 6 * b * np.exp(-dec * np.arange(n) / SR)).astype(np.float32)

    def grogne(dd=0.9, amp=0.35):
        tt = np.arange(int(dd * SR)) / SR
        b = np.convolve(rng.standard_normal(len(tt)).astype(np.float32), np.ones(60) / 60, mode="same")
        mod = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)
        return (amp * 6 * b * mod * np.sin(np.pi * tt / dd) + 0.15 * np.sin(2 * np.pi * 70 * tt) * np.sin(np.pi * tt / dd)).astype(np.float32)

    add(0.1, grogne(1.3, 0.5))
    for ts, c, p in SORTIES:
        add(ts - 1.0, grogne(0.7, 0.3))
        if p == "boum":
            add(ts - 0.1, bruit(0.8, 0.5, 20, 3) + ton(60, 0.8, 0.5, 4))
        elif p == "ballon":
            add(ts - 0.8, ton(300, 0.15, 0.25, 20))
            add(ts, ton(140, 0.2, 0.5, 15))
        elif p == "filet":
            add(ts - 0.5, bruit(0.4, 0.25, 8, 6))
        elif p == "pilier":
            add(ts, bruit(0.6, 0.5, 30, 4) + ton(80, 0.6, 0.4, 6))
        elif p == "main":
            add(ts, ton(220, 0.25, 0.35, 12))
        elif p == "chute":
            tt = np.arange(int(0.8 * SR)) / SR
            add(ts, (0.3 * np.sin(2 * np.pi * (900 * tt - 500 * tt * tt)) * np.exp(-2 * tt)).astype(np.float32))
        n3 = int(0.3 * SR)
        sq = np.sign(np.sin(2 * np.pi * 110 * np.arange(n3) / SR)) * 0.18 * np.exp(-3 * np.arange(n3) / SR)
        add(ts + 0.05, sq.astype(np.float32))
    for k in range(int(T_JUMP * 6)):
        add(k / 6 + 0.05, ton(180 + 30 * (k % 2), 0.05, 0.1, 60))
    tt = np.arange(int(0.5 * SR)) / SR
    add(T_JUMP, (0.3 * np.sin(2 * np.pi * (300 * tt + 900 * tt * tt))).astype(np.float32))
    add(T_CTA, ton(1568, 0.5, 0.25, 7) + ton(2093, 0.5, 0.12, 7))
    for j, f in enumerate((523, 659, 784, 1047, 1319)):
        add(T_WIN + j * 0.1, ton(f, 0.5, 0.3, 6))
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "archives-code/ff"))
    import flags_in_flag as F
    mus = (0.12 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    return np.clip(buf, -0.97, 0.97)


def rend(out, cta):
    f = Film(cta)
    buf = son(TOTAL)[:int(TOTAL * SR)]
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(int(TOTAL * FPS)):
        pr.stdin.write(np.asarray(f.image(fi / FPS)).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)
    print("ok", out, TOTAL)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "stills":
        f = Film()
        for t in [float(x) for x in sys.argv[2:]]:
            f.image(t).save(f"{OUT}/z_{t:05.1f}.jpg", quality=85)
    elif sys.argv[1] == "go":
        rend(f"{OUT}/zombie_part2_youtube.mp4", "SUBSCRIBE")
        rend(f"{OUT}/zombie_part2_tiktok_facebook.mp4", "FOLLOW")

"""Short vertical « Is Roblox Banned in YOUR Country? » (Kik vs Grip), renvoie vers la longue.

Faits : research/roblox.json (verifie le 26 dec. 2026, 2 sources ou plus). Aucun pays exclu nomme ni colore.
  python3 roblox_short.py [test t...]  -> /tmp/w/rb/roblox_short.mp4
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flag_v2 as V  # noqa: E402
import son_drapeau as S  # noqa: E402
import mini_roblox as MR  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
OUT = "/tmp/w/rb"
LON0, LON1, LAT0, LAT1 = -20.0, 132.0, -12.0, 44.0
MW = 1080
MH = int(MW * (LAT1 - LAT0) / (LON1 - LON0) * 1.25)          # un peu etiree en hauteur pour le vertical
MY = 700
BANNIS = [("EGY", "EGYPT", 30, 26.5, 3.2), ("QAT", "QATAR", 51.2, 25.4, 4.4), ("OMN", "OMAN", 57, 21, 5.6)]
RESTR = [("IDN", "INDONESIA", 118, -2, 10.0, "UNDER 16: BLOCKED"), ("SAU", "SAUDI ARABIA", 45, 24, 12.2, "NO CHAT"),
         ("VNM", "VIETNAM", 106, 15, 13.4, "LOCAL VERSION ONLY"), ("ARE", "UAE", 54, 24, 14.4, ""),
         ("DZA", "ALGERIA", 3, 28, 14.9, ""), ("KWT", "KUWAIT", 47.7, 29.3, 15.4, ""), ("JOR", "JORDAN", 36.5, 31, 15.9, "")]
T_TOT = 27.0

g = json.load(open(MR.GEO))
POLY = {}
for f in g["features"]:
    iso = f["properties"]["ADM0_A3"]
    geom = f["geometry"]
    ps = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    POLY.setdefault(iso, []).extend(p[0] for p in ps)


def xy(lon, lat):
    return ((lon - LON0) / (LON1 - LON0) * MW, (LAT1 - lat) / (LAT1 - LAT0) * MH)


PTS = {iso: [np.round(np.array([xy(*p) for p in pl], np.float32) * 8).astype(np.int32) for pl in pls] for iso, pls in POLY.items()}


def carte(couleurs):
    a = np.zeros((MH, MW, 4), np.uint8)
    a[..., :3] = (14, 22, 50)
    a[..., 3] = 255
    for iso, pls in PTS.items():
        col = couleurs.get(iso, MR.NEUTRE)
        cv2.fillPoly(a, pls, (*col, 255), cv2.LINE_AA, 3)
        cv2.polylines(a, pls, True, (20, 28, 60, 255), 1, cv2.LINE_AA, 3)
    return Image.fromarray(a)


FOND = MR.fond()
FOND = FOND.resize((int(H * W / H * 1.0), H)) if False else Image.new("RGBA", (W, H), (16, 22, 52, 255))
_d = ImageDraw.Draw(FOND)
for k in range(24):
    a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 0.5) / 24
    _d.polygon([(W / 2, H / 2), (W / 2 + 2200 * math.cos(a0), H / 2 + 2200 * math.sin(a0)),
                (W / 2 + 2200 * math.cos(a1), H / 2 + 2200 * math.sin(a1))], fill=(22, 30, 66, 255))
CAD = MR.cadenas(52)
KIK = {e: MR.kik(e, 250) for e in ("shocked", "dizzy", "cheer", "happy")}
GRIP = MR.grip(250)
GRIP_BIG = MR.grip(420)
_cache = {}


def carte_t(t):
    cols = {}
    for iso, _, _, _, t0 in BANNIS:
        if t >= t0:
            cols[iso] = MR.ROUGE
    for iso, _, _, _, t0, _ in RESTR:
        if t >= t0:
            cols[iso] = MR.ORANGE
    k = tuple(sorted(cols))
    if k not in _cache:
        _cache[k] = carte(cols)
    return _cache[k]


def image(t):
    img = FOND.copy()
    if t < T_TOT - 4.5:
        S.texte(img, (W / 2, 190), "IS ROBLOX BANNED", 96, S.WHITE, 10)
        S.texte(img, (W / 2, 310), "IN YOUR COUNTRY?", 96, S.YEL, 10)
        img.alpha_composite(carte_t(t), (0, MY))
        d = ImageDraw.Draw(img)
        d.rectangle((0, MY - 6, W, MY), fill=(8, 12, 30))
        d.rectangle((0, MY + MH, W, MY + MH + 6), fill=(8, 12, 30))
        # titres de section
        if 2.6 <= t < 9.6:
            V.colle_sc(img, V.pilule_sp("BANNED!", 76, S.WHITE, MR.ROUGE), W / 2, 520, V.pop((t - 2.6) * 4))
        elif 9.6 <= t < 17.5:
            V.colle_sc(img, V.pilule_sp("RESTRICTED", 70, S.WHITE, MR.ORANGE), W / 2, 520, V.pop((t - 9.6) * 4))
        elif t >= 17.5:
            V.colle_sc(img, V.pilule_sp("AND YOUR COUNTRY?", 66, S.WHITE, (40, 50, 110)), W / 2, 520, V.pop((t - 17.5) * 4))
        for iso, nom, lon, lat, t0 in BANNIS:
            if t >= t0:
                x, y = xy(lon, lat)
                V.colle_sc(img, CAD, x, MY + y - 20, V.pop((t - t0) * 4))
        # etiquette du dernier pays montre
        lab = None
        for iso, nom, lon, lat, t0 in BANNIS:
            if t0 <= t < t0 + 1.2 or (iso == "OMN" and t0 <= t < 9.6):
                lab = (nom, "", lon, lat, t0, MR.ROUGE)
        for iso, nom, lon, lat, t0, info in RESTR:
            if t0 <= t < t0 + (2.0 if info else 0.5):
                lab = (nom, info, lon, lat, t0, MR.ORANGE)
        if lab:
            nom, info, lon, lat, t0, col = lab
            V.colle_sc(img, V.pilule_sp(nom, 64, S.WHITE, col), W / 2, MY + MH + 90, V.pop((t - t0) * 5))
            if info:
                S.texte(img, (W / 2, MY + MH + 190), info, 54, S.YEL, 7)
        if 2.6 <= t < 9.6:
            S.texte(img, (W / 2, MY + MH + 300), "BANNED IN EGYPT, QATAR, OMAN... AND MORE", 38, S.WHITE, 5) if t > 6.4 else None
        if t >= 17.5:
            S.texte(img, (W / 2, MY + MH + 120), "195 COUNTRIES CHECKED", 60, S.WHITE, 7)
            V.colle_sc(img, V.pilule_sp("COMMENT YOUR COUNTRY!", 58, S.WHITE, S.RED), W / 2, MY + MH + 240, V.pop((t - 18.3) * 4))
        ex = "shocked" if t < 9.6 else ("dizzy" if t < 17.5 else "happy")
        V.colle_sc(img, KIK[ex], 190, 1640 - 12 * abs(math.sin(t * 3)))
        V.colle_sc(img, GRIP, 860, 1630 - 8 * math.sin(t * 2.5))
    else:
        u = t - (T_TOT - 4.5)
        S.texte(img, (W / 2, 330), "WANT ALL", 110, S.WHITE, 11)
        S.texte(img, (W / 2, 470), "195 COUNTRIES?", 110, S.YEL, 11)
        V.colle_sc(img, GRIP_BIG, W / 2, 940 - 16 * abs(math.sin(u * 8)), V.pop(u * 4))
        V.colle_sc(img, KIK["cheer"], 230, 1080 - 10 * abs(math.sin(u * 5)), V.pop(u * 4 - 0.3))
        V.colle_sc(img, V.pilule_sp("FULL VIDEO ON THE LINK BELOW!", 54, S.WHITE, S.RED), W / 2, 1380,
                   V.pop(u * 4 - 0.5) * (1 + 0.04 * math.sin(t * 9)))
        d = ImageDraw.Draw(img)
        for i in range(3):
            y = 1470 + i * 40 + 8 * math.sin(u * 6)
            d.polygon([(W / 2 - 52, y), (W / 2 + 52, y), (W / 2, y + 34)], fill=S.YEL, outline=S.BLACK)
    return img.convert("RGB")


def son():
    n = int((T_TOT + 0.5) * SR)
    a = np.zeros(n, np.float32)
    tt = np.arange(n) / SR

    def add(t, w, v=1.0):
        i = int(t * SR)
        a[i:i + len(w)] += (w[:n - i] * v).astype(np.float32)

    # petit beat : grosse caisse + charleston, 112 bpm
    bt = 60 / 112
    tk = np.arange(int(0.3 * SR)) / SR
    kick = np.sin(2 * np.pi * 55 * (1 + 2 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 9) * 0.35
    rnd = np.random.default_rng(3)
    hat = np.diff(rnd.standard_normal(int(0.05 * SR)), prepend=0) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80) * 0.05
    k = 0
    while k * bt < T_TOT - 0.8:
        add(k * bt, kick)
        add(k * bt + bt / 2, hat)
        k += 1
    for _, _, _, _, t0 in BANNIS:
        add(t0, S.SFX["pop"], 1.2)
        add(t0 + 0.05, np.concatenate([S.ton(196, 0.12, 0.35, 8), S.ton(147, 0.35, 0.35, 5)]))
    for _, _, _, _, t0, info in RESTR:
        add(t0, S.ton(660 if info else 520, 0.25, 0.2, 10))
    add(17.5, S.SFX["bravo"])
    add(T_TOT - 4.5, S.SFX["fanfare"])
    add(T_TOT - 4.3, S.SFX["applaudit"])
    fin = int((T_TOT - 0.6) * SR)
    a[fin:] *= np.linspace(1, 0, n - fin)
    return np.clip(a / max(1, np.abs(a).max() / 0.9), -1, 1)


def rendu(out=f"{OUT}/roblox_short.mp4"):
    os.makedirs(OUT, exist_ok=True)
    son().astype(np.float32).tofile(f"{OUT}/rb.f32")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{OUT}/rb.f32", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "20", "-pix_fmt", "yuv420p", "-af", S.FORT, "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                          "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(T_TOT * FPS)):
        p.stdin.write(np.asarray(image(i / FPS)).tobytes())
    p.stdin.close()
    p.wait()
    print("ok", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        for t in map(float, sys.argv[2:]):
            image(t).save(f"{OUT}/rs_{t:05.1f}.jpg", quality=88)
    else:
        rendu()

#!/usr/bin/env python3
"""Serie « IF YOUR FLAG HAS … IT DISAPPEARS » : 7 regles (star, red, green, cross, animal, moon, two colors).
Meme moteur pour les Shorts verticaux (1080x1920) et la longue 16:9 (1920x1080) qui les relie :
« 7 Rules. Only 7 Flags Survive. » Voix de Grip (Harry, vidIQ) : voix_star/ (episode 1) et voix_serie/.

Donnees : flag_serie_data.json (193 pays de l'ONU). Regles et sources (20 dec. 2026) :
  star    description officielle (CIA World Factbook) qui dit « star » + Ethiopie et Croatie (verifiees a part)
  red     le mot « red » dans la description Factbook OU du rouge dans le dessin du drapeau (flag-icons)
  green   idem avec « green »
  cross   « cross » dans la description (pas « Southern Cross ») ou le drapeau du Royaume-Uni dans un coin, + Malte
  animal  animal nomme dans la description, + Espagne, Croatie, Andorre, Equateur, Bolivie (armoiries), Bhoutan (dragon)
  moon    « crescent » ou « moon » dans la description ou sa signification, + Croatie (croissant de la couronne)
  two     drapeaux dessines avec exactement deux couleurs (flag-icons), noms cites verifies dans le Factbook
Les pays de pays_exclus tombent sur la carte mais ne sont jamais nommes ni montres.

  python3 flag_serie.py stills <cle>|long     images de controle
  python3 flag_serie.py short <cle>            Short YouTube + version TikTok (sans le passage Subscribe)
  python3 flag_serie.py long                   la longue 16:9
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "archives-code/ff"))
import flag_disparait as FD
import last_one_standing as L
import carton_subscribe_shim as CSH

FPS, SR, TEMPO = 30, 44100, 1.12
DECOMPTE = 3.0      # « 3, 2, 1 » apres la question, pour pousser a commenter
OUTC, WHITE, RED, YEL, GREEN = L.OUT, L.WHITE, L.RED, L.YEL, (60, 200, 90)
DATA = json.load(open(os.path.join(HERE, "flag_serie_data.json")))
TMP = "/tmp/w/ser"
VS, VX = os.path.join(HERE, "voix_star"), os.path.join(HERE, "voix_serie")
SAFE, ZOOM = "LOOKS SAFE...", "ZOOM IN!"

# chaque episode : (type, fichier voix, parametres)
EPIS = {
    "star": dict(mot="A STAR", segs=[
        ("regle", VS + "/l1.mp3", {}), ("gros", VS + "/l2.mp3", dict(code="US", cap="50 STARS")),
        ("quatre", VS + "/l3.mp3", dict(codes=["AU", "VN", "GH", "CL"])),
        ("echelle", VS + "/l4.mp3", dict(t=("MORE THAN", "1/3", "OF THE WORLD"))),
        ("piege", VS + "/l5.mp3", dict(code="HR", zoom=(582, 266, 5.0), caps=(SAFE, ZOOM))),
        ("piege", VS + "/l6.mp3", dict(code="SI", zoom=(394, 240, 4.2), caps=("3 LITTLE STARS", "3 LITTLE STARS"), z0=0.18, a=0.72)),
        ("survit", VS + "/l7.mp3", dict(code="CA", cap="0 STARS")), ("abonne", VS + "/l8.mp3", {}),
        ("question", VS + "/l9.mp3", dict(n="27", l1="27 STARS ON ONE FLAG", l2="WHICH COUNTRY?"))]),
    "red": dict(mot="RED", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="GB", cap="RED EVERYWHERE")),
        ("quatre", 3, dict(codes=["US", "CA", "ID", "DE"])), ("echelle", 4, dict(t=("MORE THAN", "3/4", "OF THE WORLD"))),
        ("piege", 5, dict(code="DJ", zoom=(300, 570, 3.2), caps=(SAFE, ZOOM))),
        ("survit", 6, dict(code="IN", cap="0 RED")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="?", l1="NO RED, NO WHITE, NO BLUE", l2="WHICH FLAG?"))]),
    "green": dict(mot="GREEN", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="BR", cap="GREEN ALL OVER")),
        ("quatre", 3, dict(codes=["IN", "IT", "MX", "IE"])), ("echelle", 4, dict(t=("ABOUT", "HALF", "OF THE WORLD"))),
        ("piege", 5, dict(code="HT", zoom=(800, 590, 4.5), caps=(SAFE, ZOOM))),
        ("survit", 6, dict(code="PH", cap="0 GREEN")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="?", l1="GREEN WITH A RED CIRCLE", l2="WHICH COUNTRY?"))]),
    "cross": dict(mot="A CROSS", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="GB", cap="3 CROSSES IN 1")),
        ("quatre", 3, dict(codes=["CH", "SE", "NO", "GR"])), ("echelle", 4, dict(t=("ALL OF", "NORTHERN", "EUROPE"))),
        ("piege", 5, dict(code="MT", zoom=(400, 390, 2.4), caps=(SAFE, "LOOK AT THE CORNER!"))),
        ("survit", 6, dict(code="DE", cap="0 CROSSES")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="5", l1="5 CROSSES ON ONE FLAG", l2="WHICH COUNTRY?"))]),
    "animal": dict(mot="AN ANIMAL", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="MX", cap="EAGLE + SNAKE")),
        ("quatre", 3, dict(codes=["LK", "EG", "AL", "UG"])), ("echelle", 4, dict(t=("LIONS, EAGLES", "PARROT", "ALL GONE"))),
        ("piege", 5, dict(code="FJ", zoom=(1253, 740, 2.2), caps=(SAFE, ZOOM), anneau=False)),
        ("survit", 6, dict(code="ID", cap="0 ANIMALS")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="?", l1="A BIRD OF PARADISE", l2="WHICH COUNTRY?"))]),
    "moon": dict(mot="A MOON", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="MY", cap="A BIG MOON")),
        ("quatre", 3, dict(codes=["SG", "DZ", "TN", "MV"])), ("echelle", 4, dict(t=("NORTH AFRICA TO", "ASIA", "ALL GONE"))),
        ("piege", 5, dict(code="PW", zoom=(680, 600, 1.5), caps=(SAFE, "NOT THE SUN: THE MOON!"), anneau=False)),
        ("survit", 6, dict(code="JP", cap="THAT'S THE SUN")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="?", l1="A MOON + A SUN, NOT A RECTANGLE", l2="WHICH FLAG?"))]),
    "two": dict(mot="ONLY 2 COLORS", segs=[
        ("regle", 1, {}), ("gros", 2, dict(code="JP", cap="RED + WHITE")),
        ("quatre", 3, dict(codes=["CA", "CH", "GR", "NG"])), ("echelle", 4, dict(t=("MORE THAN", "30", "FLAGS GONE"))),
        ("duo", 5, dict(codes=["ID", "PL"], cap="SAME COLORS, FLIPPED")),
        ("survit", 6, dict(code="ZA", cap="6 COLORS")), ("abonne", VS + "/l8.mp3", {}),
        ("question", 7, dict(n="?", l1="ALMOST THE SAME FLAG AS INDONESIA", l2="WHICH COUNTRY?"))]),
}
ORDRE = ["star", "red", "green", "cross", "animal", "moon", "two"]
# ---- saison 2 (20 dec. 2026) : voix dans voix_serie/<cle>-N.mp3
def _ep(mot, gros, quatre, echelle, piege, survit, question):
    return dict(mot=mot, segs=[("regle", 1, {}), ("gros", 2, gros), ("quatre", 3, dict(codes=quatre)), ("echelle", 4, dict(t=echelle)),
                               piege, ("survit", 6, survit), ("abonne", VS + "/l8.mp3", {}), ("question", 7, question)])


EPIS.update({
    "blue": _ep("BLUE", dict(code="US", cap="A BLUE CORNER"), ["GB", "FR", "AU", "PH"], ("MORE THAN", "HALF", "OF THE WORLD"),
                ("piege", 5, dict(code="PT", zoom=(640, 598, 4.5), caps=(SAFE, ZOOM))), dict(code="CA", cap="0 BLUE"),
                dict(n="?", l1="BLUE WITH A YELLOW CIRCLE", l2="WHICH FLAG?")),
    "yellow": _ep("YELLOW", dict(code="DE", cap="A GOLD STRIPE"), ["BR", "ES", "SE", "CO"], ("MORE THAN", "HALF", "OF THE WORLD"),
                  ("piege", 5, dict(code="GQ", zoom=(800, 448, 4.0), caps=(SAFE, ZOOM))), dict(code="GB", cap="0 YELLOW"),
                  dict(n="?", l1="RED WITH 1 YELLOW STAR IN THE MIDDLE", l2="WHICH FLAG?")),
    "black": _ep("BLACK", dict(code="JM", cap="2 BLACK TRIANGLES"), ["DE", "BE", "EG", "KE"], ("ALMOST", "1/3", "OF THE WORLD"),
                 ("piege", 5, dict(code="KH", zoom=(800, 560, 3.0), caps=(SAFE, ZOOM), anneau=False)), dict(code="FR", cap="0 BLACK"),
                 dict(n="?", l1="1 BLACK STAR IN THE MIDDLE", l2="WHICH FLAG?")),
    "sun": _ep("A SUN", dict(code="JP", cap="THE RISING SUN"), ["AR", "UY", "PH", "KZ"], ("EVERY", "SUN", "GONE"),
               ("piege", 5, dict(code="KI", zoom=(816, 350, 2.0), caps=(SAFE, "LOOK CLOSER!"), anneau=False)), dict(code="US", cap="50 STARS, NO SUN"),
               dict(n="40", l1="A SUN WITH 40 RAYS", l2="WHICH FLAG?")),
    "bird": _ep("A BIRD", dict(code="EG", cap="A GOLDEN EAGLE"), ["AL", "UG", "PG", "DM"], ("EAGLES, CRANES", "PARROTS", "ALL GONE"),
                ("piege", 5, dict(code="ZM", zoom=(1280, 240, 2.6), caps=(SAFE, "LOOK AT THE CORNER!"))), dict(code="CA", cap="A LEAF, NOT A BIRD"),
                dict(n="?", l1="A GREEN AND RED QUETZAL", l2="WHICH FLAG?")),
    "weapon": _ep("A WEAPON", dict(code="MZ", cap="A REAL RIFLE"), ["SA", "KE", "OM", "LK"], ("SWORDS, SPEARS", "DAGGERS", "ALL GONE"),
                  ("piege", 5, dict(code="GT", zoom=(800, 608, 4.0), caps=(SAFE, ZOOM))), dict(code="CH", cap="JUST A CROSS"),
                  dict(n="?", l1="A TRIDENT ON THE FLAG", l2="WHICH COUNTRY?")),
    "plant": _ep("A PLANT", dict(code="CA", cap="A MAPLE LEAF"), ["ER", "BZ", "GD", "HT"], ("LEAVES, TREES", "BRANCHES", "ALL GONE"),
                 ("piege", 5, dict(code="CY", zoom=(736, 880, 2.4), caps=(SAFE, "LOOK BELOW THE ISLAND!"), anneau=False)), dict(code="BR", cap="GREEN, BUT NO PLANT"),
                 dict(n="?", l1="A GREEN CEDAR TREE", l2="WHICH COUNTRY?")),
    "triangle": _ep("A TRIANGLE", dict(code="CZ", cap="A BLUE TRIANGLE"), ["PH", "JO", "BS", "ZA"], ("MORE THAN", "30", "FLAGS GONE"),
                    ("piege", 5, dict(code="JM", zoom=(800, 600, 1.0), caps=("4 TRIANGLES IN 1 FLAG", "4 TRIANGLES IN 1 FLAG"), anneau=False)),
                    dict(code="JP", cap="A CIRCLE, NOT A TRIANGLE"), dict(n="2", l1="2 TRIANGLES, NOT A RECTANGLE", l2="WHICH FLAG?")),
    "circle": _ep("A CIRCLE", dict(code="JP", cap="1 BIG RED CIRCLE"), ["BD", "LA", "NE", "PW"], ("EVERY", "CIRCLE", "GONE"),
                  ("piege", 5, dict(code="IN", zoom=(800, 598, 3.0), caps=(SAFE, ZOOM), anneau=False)), dict(code="FR", cap="0 CIRCLES"),
                  dict(n="10", l1="A CIRCLE MADE OF 10 STARS", l2="WHICH FLAG?")),
    "three": _ep("3 STRIPES", dict(code="FR", cap="3 STRIPES"), ["DE", "IT", "NL", "IE"], ("ALMOST", "1/3", "OF THE WORLD"),
                 ("duo", 5, dict(codes=["RO", "TD"], cap="ALMOST THE SAME FLAG")), dict(code="GB", cap="CROSSES, NOT STRIPES"),
                 dict(n="?", l1="RED, WHITE, BLUE: THE NETHERLANDS AND...", l2="WHICH FLAG?")),
})
SAISON2 = ["blue", "yellow", "black", "sun", "bird", "weapon", "plant", "triangle", "circle", "three"]

SURVIVANTS = sorted(c for c in DATA["pays"] if not any(c in DATA[k] for k in ORDRE))

VERT = dict(W=1080, H=1920, carte=(20, 1075, 1040, 500), F=(408, 672, 720, 540), cap_y=352, grip=(782, 588), gsize=(292, 485),
            sol=1610, kik=(210, 1745, 230), k=0.9, long=False)
HORI = dict(W=1920, H=1080, carte=(40, 250, 1180, 567), F=(1482, 500, 500, 375), cap_y=250, grip=(1672, 560), gsize=(240, 398),
            sol=930, kik=(640, 1012, 140), k=0.64, long=True)


def voix(cle, v):
    return v if isinstance(v, str) else os.path.join(VX, f"{cle}-{v}.mp3")


def icone(cle, r=230):
    """Le dessin de la regle (carre transparent d'environ 2,3 r)."""
    if cle == "star":
        return FD.etoile(r)
    n = int(r * 2.3)
    im = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, R = n, r * 1.9
    if cle in ("red", "green"):
        col = (226, 34, 40) if cle == "red" else (40, 170, 70)
        d.ellipse((c - R, c - R, c + R, c + R), fill=OUTC)
        d.ellipse((c - R + 26, c - R + 26, c + R - 26, c + R - 26), fill=col)
        d.ellipse((c - R * 0.55, c - R * 0.6, c - R * 0.15, c - R * 0.2), fill=tuple(min(255, v + 70) for v in col))
    elif cle == "cross":
        a, b = R * 0.36, R
        for g, col in ((26, OUTC), (0, (226, 34, 40))):
            d.rectangle((c - a - g, c - b - g, c + a + g, c + b + g), fill=col)
            d.rectangle((c - b - g, c - a - g, c + b + g, c + a + g), fill=col)
    elif cle == "animal":
        pads = [(0, 0.28, 0.52), (-0.62, -0.25, 0.24), (-0.22, -0.62, 0.25), (0.22, -0.62, 0.25), (0.62, -0.25, 0.24)]
        for g, col in ((24, OUTC), (0, (150, 90, 40))):
            for x, y, rr in pads:
                d.ellipse((c + (x - rr) * R - g, c + (y - rr) * R - g, c + (x + rr) * R + g, c + (y + rr) * R + g), fill=col)
    elif cle == "moon":
        m = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(m)
        for g, col in ((26, OUTC), (0, YEL)):
            m.paste(0, (0, 0, m.width, m.height))
            md.ellipse((c - R - g, c - R - g, c + R + g, c + R + g), fill=255)
            md.ellipse((c - R * 0.35 + g, c - R * 1.05 + g, c + R * 1.45 - g, c + R * 0.75 - g), fill=0)
            im.paste(Image.new("RGBA", im.size, col + (255,)), (0, 0), m)
    elif cle in ("blue", "yellow", "black"):
        col = {"blue": (30, 90, 220), "yellow": (255, 214, 0), "black": (25, 25, 30)}[cle]
        d.ellipse((c - R, c - R, c + R, c + R), fill=OUTC if cle != "black" else WHITE)
        d.ellipse((c - R + 26, c - R + 26, c + R - 26, c + R - 26), fill=col)
        d.ellipse((c - R * 0.55, c - R * 0.6, c - R * 0.15, c - R * 0.2), fill=tuple(min(255, v + 70) for v in col))
    elif cle == "sun":
        for i in range(12):
            a = i * math.pi / 6
            d.line((c, c, c + R * math.cos(a), c + R * math.sin(a)), fill=OUTC, width=60)
            d.line((c, c, c + R * 0.95 * math.cos(a), c + R * 0.95 * math.sin(a)), fill=(255, 170, 0), width=34)
        d.ellipse((c - R * 0.62, c - R * 0.62, c + R * 0.62, c + R * 0.62), fill=OUTC)
        d.ellipse((c - R * 0.62 + 24, c - R * 0.62 + 24, c + R * 0.62 - 24, c + R * 0.62 - 24), fill=YEL)
    elif cle == "bird":
        for g, col in ((30, OUTC), (0, WHITE)):
            d.pieslice((c - R - g, c - R * 0.9 - g, c + g, c + R * 0.5 + g), 180, 360, fill=col)
            d.pieslice((c - g, c - R * 0.9 - g, c + R + g, c + R * 0.5 + g), 180, 360, fill=col)
            d.ellipse((c - R * 0.22 - g, c - R * 0.35 - g, c + R * 0.22 + g, c + R * 0.55 + g), fill=col)
    elif cle == "weapon":
        for g, col in ((26, OUTC), (0, (200, 205, 215))):
            d.polygon([(c - R * 0.16 - g, c + R * 0.35), (c - R * 0.16 - g, c - R * 0.7), (c, c - R - g), (c + R * 0.16 + g, c - R * 0.7), (c + R * 0.16 + g, c + R * 0.35)], fill=col)
        for g, col in ((26, OUTC), (0, (150, 90, 40))):
            d.rectangle((c - R * 0.55 - g, c + R * 0.35 - g, c + R * 0.55 + g, c + R * 0.55 + g), fill=col)
            d.rectangle((c - R * 0.12 - g, c + R * 0.55, c + R * 0.12 + g, c + R + g), fill=col)
    elif cle == "plant":
        for g, col in ((26, OUTC), (0, (40, 170, 70))):
            d.ellipse((c - R * 0.6 - g, c - R - g, c + R * 0.6 + g, c + R * 0.45 + g), fill=col)
            d.rectangle((c - R * 0.08 - g, c + R * 0.3, c + R * 0.08 + g, c + R + g), fill=col if g else (120, 80, 40))
        d.line((c, c - R * 0.8, c, c + R * 0.3), fill=(20, 110, 45), width=22)
    elif cle == "triangle":
        for g, col in ((34, OUTC), (0, (30, 90, 220))):
            d.polygon([(c, c - R - g), (c + R + g, c + R * 0.8 + g * 0.6), (c - R - g, c + R * 0.8 + g * 0.6)], fill=col)
    elif cle == "circle":
        d.ellipse((c - R, c - R, c + R, c + R), fill=OUTC)
        d.ellipse((c - R + 26, c - R + 26, c + R - 26, c + R - 26), fill=(226, 34, 40))
    elif cle == "three":
        d.rounded_rectangle((c - R - 14, c - R * 0.75 - 14, c + R + 14, c + R * 0.75 + 14), radius=30, fill=OUTC)
        for i, col in enumerate(((30, 90, 220), WHITE, (226, 34, 40))):
            d.rectangle((c - R + i * R * 2 / 3, c - R * 0.75, c - R + (i + 1) * R * 2 / 3, c + R * 0.75), fill=col)
    else:  # two
        d.ellipse((c - R, c - R, c + R, c + R), fill=OUTC)
        d.pieslice((c - R + 26, c - R + 26, c + R - 26, c + R - 26), 90, 270, fill=(226, 34, 40))
        d.pieslice((c - R + 26, c - R + 26, c + R - 26, c + R - 26), 270, 90, fill=WHITE)
    return im.resize((n, n), Image.LANCZOS)


def carte(pays, out, flash, w, h, seuls=None):
    s = 2
    lon0, lat1, lat0 = FD.LON0, FD.LAT1, FD.LAT0
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=36 * s, fill=(24, 58, 128))
    for code, rings in pays.items():
        if code == "AQ":
            continue
        if seuls is not None:
            col = (112, 200, 92) if code in seuls else (52, 58, 82)
            if code in flash:
                col = (255, 222, 23)
        else:
            col = (255, 222, 23) if code in flash else ((52, 58, 82) if code in out else (112, 200, 92))
        for ring in rings:
            lons = [p[0] for p in ring]
            if max(lons) - min(lons) > 180:
                ring = [(lo + 360 if lo < 0 else lo, la) for lo, la in ring]
            pts = [(((lo + 360 if lo < lon0 else lo) - lon0) / 360 * w * s, (lat1 - la) / (lat1 - lat0) * h * s) for lo, la in ring]
            if len(pts) >= 3:
                d.polygon(pts, fill=col, outline=(20, 40, 90))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=36 * s, fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=36 * s, outline=OUTC, width=6 * s)
    return im.resize((w, h), Image.LANCZOS)


def texte_large(d, xy, t, size, col, ep, maxw):
    while size > 30 and d.textlength(t, font=L.font(size)) > maxw:
        size -= 4
    L.texte(d, xy, t, size, col, ep)


def grip_parle(expr, bouche, size):
    """Grip avec la bouche fermee (0), entrouverte (1) ou grande ouverte (2)."""
    K = L.K
    im = K.grip_sprite(expr)
    if bouche:
        d = ImageDraw.Draw(im)
        d.rectangle((300, 588, 412, 670), fill=K.LIME)
        if bouche == 1:
            d.ellipse((318, 612, 382, 652), fill=(110, 20, 30, 255), outline=K.OUT, width=8)
        else:
            d.ellipse((306, 592, 394, 672), fill=(110, 20, 30, 255), outline=K.OUT, width=8)
            d.ellipse((328, 640, 372, 666), fill=(240, 110, 125, 255))
    return im.crop((56, 81, 533, 873)).resize(size, Image.LANCZOS)


_ctx = {}


def ctx(Y):
    """Images preparees une fois par format."""
    key = Y["W"]
    if key in _ctx:
        return _ctx[key]
    W, H = Y["W"], Y["H"]
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(70 + 90 * k), int(160 + 60 * k), 255))
    nu = ((140, 380, 0.9), (940, 330, 0.8), (880, 990, 0.7)) if not Y["long"] else ((1290, 190, 0.8), (1850, 250, 0.7), (1300, 850, 0.7))
    for cx, cy, s in nu:
        for dx, dy, rr in ((0, 0, 60), (55, 12, 46), (-52, 14, 42), (10, -30, 44)):
            d.ellipse((cx + (dx - rr) * s, cy + (dy - rr) * s, cx + (dx + rr) * s, cy + (dy + rr) * s), fill=WHITE)
    d.rectangle((0, Y["sol"] + 30, W, H), fill=(120, 72, 48))
    d.rectangle((0, Y["sol"], W, Y["sol"] + 45), fill=(92, 182, 72))
    bb = L.K.kik_sprite("happy", (0, 0)).getbbox()
    kw = Y["kik"][2]
    kiks = {}
    for e in ("happy", "shocked", "cheer", "determined"):
        sp = L.K.kik_sprite(e, (0.4, -0.6))
        sp = sp.crop(bb)
        kiks[e] = sp.resize((kw, round(kw * sp.height / sp.width)), Image.LANCZOS)
    c = dict(bg=bg, pays=FD.charge_carte(), cartes={},
             grip={(e, m): grip_parle(e, m, Y["gsize"]) for e in ("grumpy", "smug", "panicked") for m in (0, 1, 2)},
             kik=kiks,
             out=FD.tampon("OUT!"), safe=FD.tampon("SURVIVES!", GREEN, 120), bouton=CSH.frames("/tmp/w/los_btn"), big={}, badge={})
    _ctx[key] = c
    return c


def big(c, code):
    if code not in c["big"]:
        c["big"][code] = FD.flag_img(code, 1600)
    return c["big"][code]


def plan_episode(cle, sans=(), fin=None):
    """Temps de chaque segment et ordre de sortie des pays. fin="abonne" : l'appel a s'abonner passe a la toute fin
    (demande de Zak, 20 dec.) ; fin="suivre" : carton muet « FOLLOW » a la fin (TikTok, Facebook)."""
    ep = EPIS[cle]
    segs = [s for s in ep["segs"] if s[0] not in sans]
    if fin == "abonne":
        segs = [s for s in segs if s[0] != "abonne"] + [s for s in segs if s[0] == "abonne"]
    elif fin == "suivre":
        segs = [s for s in segs if s[0] != "abonne"] + [("suivre", None, {})]
    vdur = [FD.dur(voix(cle, s[1])) / TEMPO if s[1] else 0.0 for s in segs]
    durs = [(v if v else 2.6) + (DECOMPTE if s[0] == "question" else 0.0) for v, s in zip(vdur, segs)]
    t0, t = [], 0.25
    for dd in durs:
        t0.append(t)
        t += dd + 0.14
    nommes = []
    for ty, _, p in segs:
        nommes += [p["code"]] if "code" in p and ty != "survit" else p.get("codes", [])
    ens = set(DATA[cle])
    for ty, _, p in segs:
        if ty == "survit":
            assert p["code"] not in ens, (cle, p["code"])
    for n in nommes:
        assert n in ens, (cle, n)
    cent = {}
    for code, rings in FD.charge_carte().items():
        xs = [FD.proj(lo, la)[0] for r in rings for lo, la in r]
        cent[code] = sum(xs) / len(xs)
    autres = sorted([x for x in ens if x not in nommes], key=lambda x: cent.get(x, 9999))
    total = t + 0.9
    # volume de la voix image par image (pour la bouche de Grip) et moments forts (pour les reactions de Kik)
    vbuf = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for (ty, v, p), s0 in zip(segs, t0):
        if v:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voix(cle, v), "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1",
                                  "-ar", str(SR), "-"], capture_output=True).stdout
            a = np.frombuffer(raw, dtype=np.float32)
            vbuf[int(s0 * SR):int(s0 * SR) + len(a)] += a
    n = int(total * FPS) + 2
    hop = SR // FPS
    env = np.array([float(np.sqrt(np.mean(vbuf[i * hop:(i + 1) * hop] ** 2))) for i in range(n)])
    return segs, durs, t0, total, autres, env, vdur


def moments(plan):
    """(temps, sorte) : 'out' quand un drapeau sort, 'ok' quand un drapeau survit."""
    ev = []
    for (ty, _, p), d0, s0 in zip(plan[0], plan[1], plan[2]):
        if ty == "gros":
            ev.append((s0 + d0 * 0.62, "out"))
        elif ty == "quatre":
            ev += [(s0 + d0 * (0.10 + 0.2 * j) + 0.25, "out") for j in range(len(p["codes"]))]
        elif ty == "piege":
            ev.append((s0 + d0 * p.get("a", 0.86), "out"))
        elif ty == "duo":
            ev.append((s0 + d0 * 0.8, "out"))
        elif ty == "survit":
            ev.append((s0 + d0 * 0.6, "ok"))
        elif ty in ("abonne", "suivre"):
            ev.append((s0 + 0.2, "ok"))
    return ev


def etat(segs, durs, t0, autres, t):
    outs = []
    for (ty, _, p), d0, s0 in zip(segs, durs, t0):
        if ty == "gros" and t >= s0 + d0 * 0.62:
            outs.append(p["code"])
        elif ty == "quatre":
            outs += [x for j, x in enumerate(p["codes"]) if t >= s0 + d0 * (0.10 + 0.2 * j) + 0.25]
        elif ty == "echelle":
            outs += autres[:max(0, min(len(autres), int((t - s0) / (d0 * 0.85) * len(autres))))]
        elif ty == "piege" and t >= s0 + d0 * p.get("a", 0.86):
            outs.append(p["code"])
        elif ty == "duo" and t >= s0 + d0 * 0.8:
            outs += p["codes"]
    return outs


def image(Y, cle, plan, t, regle_no=None):
    c = ctx(Y)
    segs, durs, t0, total, autres, env, vdur = plan
    W, H, k = Y["W"], Y["H"], Y["k"]
    FX, FY, FW, FH = Y["F"]
    s = max(i for i in range(len(segs)) if t >= t0[i] - 0.25)
    ty, _, p = segs[s]
    u = (t - t0[s]) / durs[s]
    outs = etat(segs, durs, t0, autres, t)
    im = c["bg"].copy()
    d = ImageDraw.Draw(im)
    mot = EPIS[cle]["mot"]
    # bandeau
    if Y["long"]:
        d.rounded_rectangle((30, 30, W - 30, 138), radius=40, fill=OUTC)
        d.rounded_rectangle((38, 38, W - 38, 130), radius=34, fill=RED)
        L.texte(d, (W / 2 + 90, 84), f"IF YOUR FLAG HAS {mot}... IT DISAPPEARS!", 62, YEL, 7)
        d.rounded_rectangle((50, 48, 300, 120), radius=30, fill=OUTC)
        d.text((175, 84), f"RULE {regle_no}/7", font=L.font(44), fill=WHITE, anchor="mm")
    else:
        d.rounded_rectangle((30, 60, W - 30, 178), radius=40, fill=OUTC)
        d.rounded_rectangle((38, 68, W - 38, 170), radius=34, fill=RED)
        texte_large(d, (W / 2, 118), f"IF YOUR FLAG HAS {mot}...", 70, YEL, 7, W - 110)
        L.texte(d, (W / 2, 232), "IT DISAPPEARS!", 76, WHITE, 9)
    # carte
    mx, my, mw, mh = Y["carte"]
    flash = ()
    if ty in ("gros", "quatre", "piege", "duo") and outs:
        flash = tuple(outs[-1:]) if ty != "duo" else tuple(p["codes"]) if u > 0.8 else ()
    elif ty == "survit" and u > 0.45 and int(t * 6) % 2 == 0:
        flash = (p["code"],)
    key = (cle, len(outs), flash)
    if key not in c["cartes"]:
        if len(c["cartes"]) > 160:
            c["cartes"].clear()
        c["cartes"][key] = carte(c["pays"], set(outs), flash, mw, mh)
    im.paste(c["cartes"][key], (mx, my), c["cartes"][key])
    d.rounded_rectangle((mx + 20, my - 44, mx + 330, my + 36), radius=36, fill=OUTC)
    d.text((mx + 175, my - 4), f"OUT: {len(outs)}", font=L.font(58), fill=YEL, anchor="mm")
    expr = "grumpy"
    capy = Y["cap_y"]

    def drapeau(code, zoom=None, zu=1.0, dy=0, box=None):
        src = big(c, code)
        if zoom:
            cx, cy, f = zoom
            kk = FD.ease(zu)
            w = 1600 / (1 + (f - 1) * kk)
            h = w * 3 / 4
            x0 = max(0, min(1600 - w, (800 + (cx - 800) * kk) - w / 2))
            y0 = max(0, min(1200 - h, (600 + (cy - 600) * kk) - h / 2))
            src = src.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))
        bx, by, bw, bh = box or (FX, FY, FW, FH)
        fl = src.resize((bw, bh), Image.BICUBIC)
        d.rounded_rectangle((bx - bw / 2 - 12, by - bh / 2 - 12 + dy, bx + bw / 2 + 12, by + bh / 2 + 12 + dy), radius=26, fill=OUTC)
        im.paste(fl, (round(bx - bw / 2), round(by - bh / 2 + dy)))

    if ty == "regle":
        ic = c.setdefault("ic_" + cle, icone(cle, round(230 * k)))
        FD.colle(im, ic, FX, FY - 20 * k, FD.pop(u * 2.2) * (1 + 0.04 * math.sin(t * 9)))
        if u > 0.55:
            FD.colle(im, c["out"], FX, FY + 30 * k, k * FD.pop((u - 0.55) * 4))
    elif ty == "gros":
        drop = max(0.0, u - 0.8) / 0.2
        if drop < 1:
            drapeau(p["code"], dy=round(drop * drop * 1400))
        texte_large(d, (FX, capy), p["cap"], round(80 * k) + 6, YEL, 9, FW + 100)
        if u > 0.62:
            FD.colle(im, c["out"], FX, FY, k * FD.pop((u - 0.62) * 5))
            expr = "smug"
    elif ty == "quatre":
        bw, bh = round(380 * k), round(285 * k)
        for j, x in enumerate(p["codes"]):
            a = (u - (0.10 + 0.2 * j)) * durs[s]
            if a < 0:
                continue
            if (x, bw) not in c["badge"]:
                c["badge"][(x, bw)] = L.badge(x.lower(), bw, bh)
            cx, cy = FX - 215 * k + (j % 2) * 430 * k, FY - 160 * k + (j // 2) * 330 * k
            FD.colle(im, c["badge"][(x, bw)], cx, cy, FD.pop(a * 4))
            if a > 0.25:
                FD.colle(im, c["out"], cx, cy, 0.55 * k * FD.pop((a - 0.25) * 5))
        expr = "smug" if u > 0.8 else expr
    elif ty == "echelle":
        a, b, e = p["t"]
        texte_large(d, (FX, FY - 170 * k), a, round(100 * k), WHITE, 10, FW + 160)
        texte_large(d, (FX, FY), b, round(250 * k), YEL, 16, FW + 160)
        texte_large(d, (FX, FY + 180 * k), e, round(100 * k), WHITE, 10, FW + 160)
    elif ty == "piege":
        z0 = p.get("z0", 0.30)
        a = p.get("a", 0.86)
        drapeau(p["code"], p["zoom"], (u - z0) / 0.30)
        cap = p["caps"][0] if u < z0 - 0.02 else p["caps"][1]
        texte_large(d, (FX, capy), cap, round(80 * k) + 6, GREEN if cap == SAFE else YEL, 9, FW + 140)
        if p.get("anneau", True) and u > z0 + 0.28:
            r = (150 + 14 * math.sin(t * 10)) * k
            d.ellipse((FX - r, FY - r, FX + r, FY + r), outline=YEL, width=14)
            d.ellipse((FX - r - 8, FY - r - 8, FX + r + 8, FY + r + 8), outline=OUTC, width=6)
        if u > a:
            FD.colle(im, c["out"], FX, FY + 180 * k, k * FD.pop((u - a) * 8))
            expr = "smug"
    elif ty == "duo":
        bw, bh = round(FW * 0.5), round(FH * 0.5)
        ys = [round(FY + bh * 0.17 - bh * 0.55), round(FY + bh * 0.17 + bh * 0.55)]
        for j, x in enumerate(p["codes"]):
            if u > 0.12 * j:
                drapeau(x, box=(FX, ys[j], bw, bh))
        texte_large(d, (FX, capy), p["cap"], round(74 * k) + 6, YEL, 9, FW + 160)
        if u > 0.8:
            for j in range(2):
                FD.colle(im, c["out"], FX, ys[j], 0.6 * k * FD.pop((u - 0.8) * 8))
            expr = "smug"
    elif ty == "survit":
        drapeau(p["code"])
        texte_large(d, (FX, capy), p["cap"], round(90 * k) + 6, GREEN, 9, FW + 140)
        if u > 0.6:
            FD.colle(im, c["safe"], FX, FY + 40 * k, k * FD.pop((u - 0.6) * 5))
            expr = "panicked"
    elif ty == "suivre":
        L.texte(d, (FX, FY - 210 * k), "STILL ON", round(120 * k), WHITE, 11)
        L.texte(d, (FX, FY - 60 * k), "THE MAP?", round(120 * k), YEL, 11)
        z = FD.pop(u * 3)
        d.rounded_rectangle((FX - 400 * z, FY + 70, FX + 400 * z, FY + 250), radius=60, fill=OUTC)
        d.rounded_rectangle((FX - 388 * z, FY + 82, FX + 388 * z, FY + 238), radius=50, fill=RED)
        d.text((FX, FY + 128), "FOLLOW", font=L.font(64), fill=WHITE, anchor="mm")
        d.text((FX, FY + 196), "FOR THE NEXT RULE", font=L.font(50), fill=YEL, anchor="mm")
    elif ty == "abonne":
        L.texte(d, (FX, FY - 210 * k), "STILL ON", round(120 * k), WHITE, 11)
        L.texte(d, (FX, FY - 60 * k), "THE MAP?", round(120 * k), YEL, 11)
        bi = min(len(c["bouton"]) - 1, int((t - t0[s]) * FPS))
        im.paste(c["bouton"][bi], (FX - 540, round(FY + 20 * k)), c["bouton"][bi])
    else:  # question
        x0, y0, x1, y1 = FX - FW / 2 - 20, FY - FH / 2 - 10, FX + FW / 2 + 20, FY + FH / 2 + 40
        d.rounded_rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), radius=60, fill=OUTC)
        d.rounded_rectangle((x0, y0, x1, y1), radius=52, fill=WHITE)
        ic = c.setdefault("ic_" + cle, icone(cle, round(230 * k)))
        FD.colle(im, ic, FX, y0 + 170 * k, 0.6 * (1 + 0.05 * math.sin(t * 8)))
        d.text((FX, y0 + 176 * k), p["n"], font=L.font(round(150 * k)), fill=OUTC if cle in ("star", "moon", "two", "yellow", "sun", "bird", "three") else WHITE, anchor="mm")
        sz = round(66 * k)
        while sz > 26 and d.textlength(p["l1"], font=L.font(sz)) > (x1 - x0) - 50:
            sz -= 3
        d.text((FX, y0 + 430 * k), p["l1"], font=L.font(sz), fill=RED, anchor="mm")
        d.text((FX, y0 + 540 * k), p["l2"], font=L.font(round(88 * k)), fill=OUTC, anchor="mm")
        tq = t - t0[s] - vdur[s]
        if tq > -0.6:
            d.rounded_rectangle((FX - 290 * k, y1 + 22, FX + 290 * k, y1 + 22 + 62 * k), radius=30, fill=RED)
            d.text((FX, y1 + 22 + 31 * k), "COMMENT NOW!", font=L.font(round(46 * k)), fill=WHITE, anchor="mm")
        if 0 <= tq < DECOMPTE:
            nb = 3 - int(tq)
            z = 1.25 - 0.25 * min(1.0, (tq % 1) * 4)
            r = 150 * k * z
            cyy = y0 + 176 * k
            d.ellipse((FX - r - 10, cyy - r - 10, FX + r + 10, cyy + r + 10), fill=OUTC)
            d.ellipse((FX - r, cyy - r, FX + r, cyy + r), fill=RED if nb == 1 else YEL)
            d.text((FX, cyy - 6), str(nb), font=L.font(round(210 * k * z)), fill=WHITE if nb == 1 else OUTC, anchor="mm")
    # Kik regarde et reagit : sursaut quand un drapeau sort, saut de joie quand un drapeau survit
    kx, ky, _ = Y["kik"]
    ke, saut = "happy", 0.0
    for te, sorte in ctx_moments(plan):
        if 0 <= t - te < 0.7:
            a = (t - te) / 0.7
            ke, saut = ("shocked", math.sin(a * math.pi) * 60) if sorte == "out" else ("cheer", abs(math.sin(a * math.pi * 2)) * 90)
    FD.colle(im, c["kik"][ke], kx, ky - saut - 4 * math.sin(t * 2.2))
    # Grip parle : la bouche suit le volume de sa voix, et il sautille en parlant
    v = env[min(len(env) - 1, int(t * FPS))]
    m = 2 if v > 0.09 else (1 if v > 0.025 else 0)
    g = c["grip"][(expr, m)]
    im.paste(g, (Y["grip"][0], Y["grip"][1] - (10 if m == 2 else (4 if m else 0))), g)
    return im


_mom = {}


def ctx_moments(plan):
    if id(plan) not in _mom:
        _mom[id(plan)] = moments(plan)
    return _mom[id(plan)]


# ---------------------------------------------------------------- son
def ton(f, dd, amp, decay):
    tt = np.arange(int(dd * SR)) / SR
    return (amp * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt)).astype(np.float32)


def ajoute(buf, sig, t):
    a = int(t * SR)
    if a < len(buf):
        buf[a:a + len(sig)] += sig[:len(buf) - a]


def son_episode(buf, cle, plan, base=0.0):
    segs, durs, t0, total, autres = plan[:5]
    for (ty, v, p), d0, s0 in zip(segs, durs, t0):
        if not v:
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voix(cle, v), "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True).stdout
        ajoute(buf, np.frombuffer(raw, dtype=np.float32) * 0.95, base + s0)
        coups = []
        if ty == "gros":
            coups = [s0 + d0 * 0.62]
        elif ty == "quatre":
            coups = [s0 + d0 * (0.10 + 0.2 * j) + 0.25 for j in range(len(p["codes"]))]
        elif ty == "piege":
            coups = [s0 + d0 * p.get("a", 0.86)]
        elif ty == "duo":
            coups = [s0 + d0 * 0.8]
        for tc in coups:
            sig = ton(95, 0.22, 0.4, 16)
            sig[:int(0.18 * SR)] += ton(150, 0.18, 0.55, 22)
            ajoute(buf, sig, base + tc)
        if ty == "question":
            for j in range(3):
                ajoute(buf, ton(1175 if j == 2 else 880, 0.25, 0.35, 12), base + s0 + plan[6][plan[0].index((ty, v, p))] + j)
        if ty == "survit":
            for j, f in enumerate((659, 784, 1047)):
                ajoute(buf, ton(f, 0.4, 0.3, 6), base + s0 + d0 * 0.6 + j * 0.1)


def encode(frames, n, buf, W, H, out):
    import flags_in_flag as F
    total = n / FPS
    mus = (0.10 * F.parkour_music(total + 1)).astype(np.float32)[:len(buf)]
    buf[:len(mus)] += mus
    buf = np.clip(buf, -0.97, 0.97)
    wavf = out + ".wav"
    with wave.open(wavf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wavf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for fi in range(n):
        pr.stdin.write(frames(fi).tobytes())
    pr.stdin.close()
    pr.wait()
    os.remove(wavf)


def short(cle):
    res = []
    for fin, nom in (("abonne", cle), ("suivre", cle + "-tiktok")):
        plan = plan_episode(cle, fin=fin)
        buf = np.zeros(int(plan[3] * SR), dtype=np.float32)
        son_episode(buf, cle, plan)
        encode(lambda fi: image(VERT, cle, plan, fi / FPS), int(plan[3] * FPS), buf, 1080, 1920, f"{TMP}/{nom}.mp4")
        res.append((nom, round(plan[3], 1)))
    i = [s[0] for s in plan[0]].index("gros")
    image(VERT, cle, plan, plan[2][i] + plan[1][i] * 0.74).save(f"{TMP}/{cle}.jpg", quality=93)
    return res


# ---------------------------------------------------------------- la longue
INTRO, FIN = 4.5, 24.0


def carton(Y, t, fin, plan_t=None):
    """Carton d'ouverture (fin=False) ou final (fin=True) de la longue."""
    c = ctx(Y)
    W, H = Y["W"], Y["H"]
    im = c["bg"].copy()
    d = ImageDraw.Draw(im)
    mx, my, mw, mh = Y["carte"]
    d.rounded_rectangle((30, 30, W - 30, 138), radius=40, fill=OUTC)
    d.rounded_rectangle((38, 38, W - 38, 130), radius=34, fill=RED)
    if not fin:
        L.texte(d, (W / 2, 84), "7 RULES. IF YOUR FLAG BREAKS ONE, IT DISAPPEARS!", 60, YEL, 7)
        key = ("intro",)
        if key not in c["cartes"]:
            c["cartes"][key] = carte(c["pays"], set(), (), mw, mh)
        im.paste(c["cartes"][key], (mx, my), c["cartes"][key])
        FX, FY = Y["F"][0], Y["F"][1]
        L.texte(d, (FX, FY - 150), "WHO IS STILL", 76, WHITE, 9)
        L.texte(d, (FX, FY - 50), "ON THE MAP", 76, WHITE, 9)
        L.texte(d, (FX, FY + 70), "AT THE END?", 90, YEL, 10)
        for j, cle in enumerate(ORDRE):
            if t > 0.5 + j * 0.4:
                ic = c.setdefault("ics_" + cle, icone(cle, 34))
                FD.colle(im, ic, FX - 255 + j * 85, FY + 210, FD.pop((t - 0.5 - j * 0.4) * 4))
    else:
        L.texte(d, (W / 2, 84), "ONLY 7 FLAGS SURVIVED ALL 7 RULES", 66, YEL, 7)
        n = min(7, int(max(0, t - 1.0) / 1.1) + (1 if t > 1.0 else 0))
        vis = SURVIVANTS[:n]
        flash = tuple(vis[-1:]) if n and int(t * 6) % 2 == 0 and t < 9.5 else ()
        key = ("fin", n, flash)
        if key not in c["cartes"]:
            c["cartes"][key] = carte(c["pays"], set(), flash, mw, mh, seuls=set(vis))
        im.paste(c["cartes"][key], (mx, my), c["cartes"][key])
        d.rounded_rectangle((mx + 20, my - 44, mx + 420, my + 36), radius=36, fill=OUTC)
        d.text((mx + 220, my - 4), f"SURVIVORS: {n}", font=L.font(52), fill=GREEN, anchor="mm")
        FX = Y["F"][0]
        if t < 10.5:
            for j, code in enumerate(vis):
                if (code, 150) not in c["badge"]:
                    c["badge"][(code, 150)] = L.badge(code.lower(), 150, 112)
                col, row = j % 2, j // 2
                x = FX - 300 + col * 310 if j < 6 else FX - 145
                y = 235 + row * 150
                im.paste(c["badge"][(code, 150)], (round(x - 83), y), c["badge"][(code, 150)])
                d.text((x + 95, y + 64), DATA["noms"][code].upper(), font=L.font(26 if len(DATA["noms"][code]) > 9 else 32), fill=OUTC, anchor="lm")
        elif t < 16.5:
            FX -= 110
            L.texte(d, (FX, 330), "IS YOURS", 96, WHITE, 10)
            L.texte(d, (FX, 450), "ONE OF THEM?", 82, YEL, 10)
            L.texte(d, (FX, 600), "COMMENT", 70, WHITE, 9)
            L.texte(d, (FX, 690), "YOUR COUNTRY!", 70, WHITE, 9)
            bi = min(len(c["bouton"]) - 1, int((t - 10.5) * FPS))
            im.paste(c["bouton"][bi], (FX - 540, 720), c["bouton"][bi])
        else:   # place libre pour l'ecran de fin YouTube
            L.texte(d, (FX, 250), "WATCH NEXT", 80, YEL, 9)
    kx0, amp, ky = Y["kik"]
    FD.colle(im, c["kik"]["cheer" if fin and t < 9.5 else "happy"], kx0, amp - (abs(math.sin(t * 4)) * 50 if fin and t < 9.5 else 4 * math.sin(t * 2.2)))
    if not (fin and t >= 16.5):
        g = c["grip"][("grumpy", (1 + int(t * 9) % 2) if fin and 10.6 < t < 13.1 else 0)]
        im.paste(g, (Y["grip"][0] + (5 if fin else 0), Y["grip"][1] + (60 if fin else 0)), g)
    return im


def longue_plan():
    blocs, t = [], INTRO
    for i, cle in enumerate(ORDRE):
        plan = plan_episode(cle, sans=("abonne",))
        blocs.append((cle, plan, t, i + 1))
        t += plan[3]
    return blocs, t, t + FIN


def longue_image(blocs, tfin, t):
    if t < INTRO:
        return carton(HORI, t, False)
    if t >= tfin:
        return carton(HORI, t - tfin, True)
    cle, plan, b, no = [x for x in blocs if x[2] <= t][-1]
    return image(HORI, cle, plan, min(t - b, plan[3] - 0.01), no)


def longue(out=f"{TMP}/long.mp4"):
    blocs, tfin, total = longue_plan()
    buf = np.zeros(int(total * SR), dtype=np.float32)
    for cle, plan, b, _ in blocs:
        son_episode(buf, cle, plan, b)
    for j in range(7):
        ajoute(buf, ton(523 + 60 * j, 0.35, 0.3, 7), tfin + 1.0 + j * 1.1)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VS + "/l8.mp3", "-af", f"atempo={TEMPO}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    ajoute(buf, np.frombuffer(raw, dtype=np.float32) * 0.95, tfin + 10.6)
    encode(lambda fi: longue_image(blocs, tfin, fi / FPS), int(total * FPS), buf, 1920, 1080, out)
    return out, round(total, 1), [(c, round(b, 1)) for c, _, b, _ in blocs], round(tfin, 1)


def miniature(out):
    """Miniature 1280x720 de la longue (ne montre pas qui survit)."""
    c = ctx(HORI)
    im = c["bg"].copy()
    d = ImageDraw.Draw(im)
    m = carte(c["pays"], set(), (), 1500, 721, seuls=set())
    im.paste(m, (210, 300), m)
    d.rectangle((0, 0, 1920, 1080), outline=OUTC, width=0)
    L.texte(d, (960, 130), "IF YOUR FLAG HAS THIS...", 120, WHITE, 14)
    for j, cle in enumerate(ORDRE):
        FD.colle(im, icone(cle, 62), 960 - 3 * 190 + j * 190, 330)
    L.texte(d, (960, 640), "IT DISAPPEARS!", 190, YEL, 20)
    d.rounded_rectangle((330, 830, 1590, 1010), radius=60, fill=OUTC)
    d.rounded_rectangle((342, 842, 1578, 998), radius=50, fill=RED)
    L.texte(d, (960, 920), "ONLY 7 FLAGS SURVIVE", 110, WHITE, 10)
    g = c["grip"]["smug"].resize((300, 498), Image.LANCZOS)
    im.paste(g, (1610, 560), g)
    im.resize((1280, 720), Image.LANCZOS).convert("RGB").save(out, quality=93)


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "stills":
        cle = sys.argv[2]
        if cle == "long":
            blocs, tfin, total = longue_plan()
            ts = [2.5] + [b + plan[2][i] + plan[1][i] * 0.7 for (_, plan, b, _), i in zip(blocs, (1, 4, 4, 2, 4, 4, 4))] + [tfin + 9, tfin + 12.5, tfin + 18]
            for j, tt in enumerate(ts):
                longue_image(blocs, tfin, tt).save(f"{TMP}/L{j}.png")
            print(round(total, 1), len(ts))
        else:
            plan = plan_episode(cle)
            for j, (s0, d0) in enumerate(zip(plan[2], plan[1])):
                image(VERT, cle, plan, s0 + d0 * 0.9).save(f"{TMP}/{cle}{j}.png")
            print(cle, round(plan[3], 1), len(plan[0]), "out:", len(DATA[cle]))
    elif cmd == "short":
        print(short(sys.argv[2]))
    elif cmd == "long":
        print(longue())
    elif cmd == "mini":
        miniature(f"{TMP}/long.jpg")

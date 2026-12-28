#!/usr/bin/env python3
"""Photos quiz VEXO Ballia Flags (Facebook, 1080x1350, 0 credit) : python3 photos.py intrus|zoom|moitie|tout -> out/photos/<nom>.jpg"""
import io, os, sys
import cairosvg, cv2, numpy as np
import miniature as M
from miniature import *
M.H = H = 1350
OUT = os.path.join(ICI, "out", "photos"); os.makedirs(OUT, exist_ok=True)
FL = os.path.join(RACINE, "vexo3d/node_modules/flag-icons/flags/4x3/")
BLEU = np.float32([74, 15, 27])


def plat(code, w):
    return cv2.imdecode(np.frombuffer(cairosvg.svg2png(url=FL + code + ".svg", output_width=w, output_height=w * 3 // 4), np.uint8), cv2.IMREAD_COLOR)


def carton(im, x, y, w, h, r, img=None, bord=14):
    """panneau arrondi avec contour blanc, contour nuit et ombre."""
    def masque(e, dy=0):
        m = np.zeros((H, W), np.uint8); a, b, c, d = int(x - e), int(y - e + dy), int(x + w + e), int(y + h + e + dy); q = r + e
        cv2.rectangle(m, (a + q, b), (c - q, d), 255, -1); cv2.rectangle(m, (a, b + q), (c, d - q), 255, -1)
        for cx, cy in ((a + q, b + q), (c - q, b + q), (a + q, d - q), (c - q, d - q)): cv2.circle(m, (cx, cy), q, 255, -1, cv2.LINE_AA)
        return m[..., None].astype(np.float32) / 255
    for e, dy, c in ((bord + 10, 18, BLEU), (bord + 10, 0, BLEU), (bord, 0, np.float32([255] * 3))): m = masque(e, dy); im[:] = im * (1 - m) + c * m
    if img is not None: m = masque(0); f = np.zeros_like(im); f[int(y):int(y) + h, int(x):int(x) + w] = img; im[:] = im * (1 - m) + f * m


def pastille(t, s, x, y, px, fond, col=NUIT):
    c = t.c; c.set_font_size(px); w = max(c.text_extents(s)[4] + px * 0.9, px * 1.6); h = px * 1.6; r = h / 2
    for e, k in ((10, NUIT), (0, fond)):
        c.new_path(); c.arc(x + w / 2 - r, y, r + e, -math.pi / 2, math.pi / 2); c.arc(x - w / 2 + r, y, r + e, math.pi / 2, 3 * math.pi / 2); c.close_path(); c.set_source_rgb(*k); c.fill()
    e = c.text_extents(s); c.move_to(x - e[4] / 2, y + px * 0.36); c.text_path(s); c.set_source_rgb(*col); c.fill()


def intrus():
    """8 pays d'Afrique et la Bolivie : tous rouge, jaune, vert."""
    G = ["gh", "ml", "cm", "et", "bj", "sn", "bo", "gn", "tg"]; hu = ["joie", "peur", "fonce", "joie", "peur", "joie", "fonce", "peur", "fonce"]
    d = {c: ("balle", dict(code=c, humeur=h, regard=[(1 - i % 3) * .7, (i // 3 - 1) * .5], ry=(1 - i % 3) * .08)) for i, (c, h) in enumerate(zip(G, hu))}
    o = objets(d); im = fond(540, 790, "#6A28F5", "#8E52FF", "#D7C2FF")
    for i, c in enumerate(G): colle(im, o[c], 205 + 335 * (i % 3), 468 + 322 * (i // 3), 276, 0, 10, (8, 14))
    t = Texte(im); t.mot("ODD ONE OUT!", 540, 118, 940, JAUNE, -0.02, 1.15); pastille(t, "8 SHARE A SECRET. 1 DOESN'T.", 540, 240, 44, BLANC)
    for i in range(9): pastille(t, str(i + 1), 100 + 335 * (i % 3), 368 + 322 * (i // 3), 46, TURQ)
    return t.a[..., :3]


def zoom():
    """etoile a 7 branches : Australie (la Nouvelle-Zelande et les Samoa ont 5 branches)."""
    o = objets(dict(vexo=("vex", dict(humeur="cherche", d=[-1.3, 1.6, 0.6], g=[1.4, 3.3, 0.6], tete=[0.0, 0.3, 0.1], ry=0.35)), au=("balle", dict(code="au", humeur="peur", regard=[.2, .9], ry=.1)), nz=("balle", dict(code="nz", humeur="fonce", regard=[0, .9], ry=0)), ws=("balle", dict(code="ws", humeur="joie", regard=[-.2, .9], ry=-.1))))
    im = fond(620, 600, "#FF9A0A", "#FFB733", "#FFF6C4"); F = plat("au", 6400); cx, cy = 4530, 3950  # etoile du bas de la Croix du Sud
    g = cv2.cvtColor(F[2400:4700, 3600:6300], cv2.COLOR_BGR2GRAY); n, _, st, ce = cv2.connectedComponentsWithStats((g > 200).astype(np.uint8)); k = max(range(1, n), key=lambda j: (st[j, 3] > 200) * ce[j][1]); cx, cy = int(ce[k][0]) + 3600, int(ce[k][1]) + 2400; dia = st[k, 2]
    q = int(dia * 1.02); cx -= int(dia * .30); cy += int(dia * .20); s = 640; L = cv2.resize(F[cy - q // 2:cy + q // 2, cx - q // 2:cx + q // 2], (s, s), interpolation=cv2.INTER_CUBIC)
    X, Y, R = 640, 600, 300; cv2.line(im, (X + 215, Y + 215), (X + 385, Y + 385), (74, 15, 27), 118, cv2.LINE_AA); cv2.line(im, (X + 215, Y + 215), (X + 380, Y + 380), (255, 61, 123), 84, cv2.LINE_AA)
    for e, c in ((52, (74, 15, 27)), (40, (255, 255, 255)), (14, (74, 15, 27))): cv2.circle(im, (X, Y), R + e, c, -1, cv2.LINE_AA)
    m = np.zeros((H, W), np.float32); cv2.circle(m, (X, Y), R, 1.0, -1, cv2.LINE_AA); f = np.zeros_like(im); f[Y - s // 2:Y + s // 2, X - s // 2:X + s // 2] = L; im[:] = im * (1 - m[..., None]) + f * m[..., None]
    r = np.zeros((H, W), np.float32); cv2.ellipse(r, (X, Y), (R - 40, R - 40), 0, 195, 250, .55, 26, cv2.LINE_AA); im[:] = im * (1 - r[..., None]) + 255 * r[..., None]
    colle(im, o["vexo"], 170, 640, 300, 4, 11)
    for c, x in (("au", 200), ("nz", 540), ("ws", 880)): colle(im, o[c], x, 1115, 236, 0, 10, (8, 14))
    t = Texte(im); t.mot("WHAT FLAG IS THIS?", 540, 125, 980, BLANC, -0.02, 1.25)
    for s_, x in (("A  AUSTRALIA", 200), ("B  NEW ZEALAND", 540), ("C  SAMOA", 880)): pastille(t, s_, x, 1282, 30, JAUNE)
    return t.a[..., :3]


def moitie():
    """moitie gauche de l'Argentine, moitie droite du Bresil."""
    o = objets(dict(vexo=("vex", dict(humeur="wow", d=[-1.3, 3.5, 0.6], g=[1.3, 3.5, 0.6], tete=[-0.05, 0, 0], ry=0))))
    im = fond(540, 640, "#0EA5B7", "#1FCFD6", "#E8FFF4"); w, h = 940, 705; a, b = plat("ar", w), plat("br", w); z = [(490, 0), (440, 150), (505, 210), (430, 400), (510, 470), (450, h)]
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(z + [(w, h), (w, 0)])], 255, cv2.LINE_AA); k = m[..., None].astype(np.float32) / 255; f = (a * (1 - k) + b * k).astype(np.uint8)
    for c, e in (((74, 15, 27), 40), ((255, 255, 255), 24)): cv2.polylines(f, [np.int32(z)], False, c, e, cv2.LINE_AA)
    carton(im, 70, 330, w, h, 34, f); colle(im, o["vexo"], 540, 1165, 330, 0, 12)
    t = Texte(im); t.mot("2 FLAGS IN 1!", 540, 130, 940, JAUNE, -0.02, 1.2); pastille(t, "NAME BOTH!", 540, 258, 50, BLANC); pastille(t, "LEFT?", 190, 1200, 54, TURQ); pastille(t, "RIGHT?", 890, 1200, 54, TURQ); return t.a[..., :3]


if __name__ == "__main__":
    for n in (["intrus", "zoom", "moitie"] if sys.argv[1] == "tout" else sys.argv[1:]): f = os.path.join(OUT, f"vexo-photo-{n}.jpg"); cv2.imwrite(f, globals()[n](), [1, 94]); print(f)

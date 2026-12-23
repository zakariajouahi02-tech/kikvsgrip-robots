#!/usr/bin/env python3
"""Cherche les drapeaux caches dans les drapeaux d'Afrique, dans deux jeux d'images independants.
Regle du format : couper, tourner, enlever un signe. Jamais repeindre.
Usage : python3 verif.py A|B   (A = flag-icons 4x3, B = country-flag-icons 3x2)
Sortie : JSON {source: [[cible, operation, bandes], ...]}"""
import colorsys
import io
import json
import os
import sys

import cairosvg
import numpy as np
from PIL import Image

SETS = {"A": ("a/package/flags/4x3", 320, 240, str.lower), "B": ("b/package/3x2", 300, 200, str.upper)}
AFRICA = "DZ AO BJ BW BF BI CM CV CF TD KM CG CD CI DJ EG GQ ER SZ ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG TN UG ZM ZW".split()
WORLD = None  # rempli depuis le dossier
NAMES = "white black red orange yellow green lightblue blue".split()


def classify(rgb):
    r, g, b = [x / 255 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h *= 360
    if v < 0.22:
        return 1
    if s < 0.18:
        return 0 if v > 0.6 else 1
    if h < 14 or h >= 335:
        return 2
    if h < 38:
        return 3
    if h < 68:
        return 4
    if h < 170:
        return 5
    if h < 262:
        return 6 if (v > 0.75 and s < 0.75 and h < 215) else 7
    return 2 if h > 300 else 7


def grid(path, w, h):
    png = cairosvg.svg2png(url=path, output_width=w, output_height=h)
    im = np.array(Image.open(io.BytesIO(png)).convert("RGB"))
    flat = im.reshape(-1, 3)
    uniq, inv = np.unique(flat, axis=0, return_inverse=True)
    cls = np.array([classify(u) for u in uniq])
    return cls[inv].reshape(h, w)


def runs(g, thr):
    """Bandes horizontales de g : liste (classe ou -1, epaisseur). Une ligne compte si sa couleur dominante >= thr."""
    out = []
    for row in g:
        c = np.bincount(row, minlength=8)
        k = int(c.argmax())
        k = k if c[k] / len(row) >= thr else -1
        if out and out[-1][0] == k:
            out[-1][1] += 1
        else:
            out.append([k, 1])
    # avale les lisieres de 1 a 2 lignes (anticrenelage)
    res = []
    for k, n in out:
        if n <= 2 and res:
            res[-1][1] += n
        elif res and res[-1][0] == k:
            res[-1][1] += n
        else:
            res.append([k, n])
    return res


def whole_sig(g):
    """Signature d'un drapeau entier fait de bandes : (orientation, couleurs, parts, part d'embleme)."""
    best = None
    for ori, gg in (("H", g), ("V", g.T)):
        r = runs(gg, 0.55)
        if any(k < 0 for k, _ in r) or not (2 <= len(r) <= 4):
            continue
        tot = sum(n for _, n in r)
        # part des pixels qui ne sont pas de la couleur de leur bande
        y = 0
        bad = 0
        for k, n in r:
            bad += (gg[y:y + n] != k).sum()
            y += n
        emb = bad / gg.size
        sig = (ori, tuple(k for k, _ in r), tuple(n / tot for _, n in r), emb)
        if best is None or emb < best[3]:
            best = sig
    return best


WINDOWS = [(0, 1), (0, .3), (.7, 1), (.5, 1), (0, .5), (.62, .98), (.02, .2), (.35, .65)]


def candidates(g):
    """Morceaux en bandes qu'on peut couper dans g. Rend (orientation, couleurs, epaisseurs, signe enleve, fenetre)."""
    out = []
    for ori, gg in (("H", g), ("V", g.T)):
        W = gg.shape[1]
        for (a, b) in WINDOWS:
            sub = gg[:, int(a * W):int(b * W)]
            for thr, sign in ((0.97, False), (0.55, True)):
                if sign and (a, b) != (0, 1):
                    continue
                r = runs(sub, thr)
                for i in range(len(r)):
                    for j in range(i + 2, min(i + 4, len(r)) + 1):
                        seg = r[i:j]
                        if any(k < 0 for k, _ in seg) or any(n < 0.06 * gg.shape[0] for _, n in seg):
                            continue
                        out.append((ori, tuple(k for k, _ in seg), tuple(n for _, n in seg), sign, (a, b), i == 0 and j == len(r)))
    return out


def fits(th, parts):
    """Peut-on tailler les bandes du dehors pour obtenir les proportions de la cible ? Celles du milieu sont fixes."""
    n = len(th)
    if n == 2:
        return True
    mid = list(range(1, n - 1))
    scale = [th[i] / parts[i] for i in mid]
    if max(scale) / min(scale) > 1.18:
        return False
    s = sum(scale) / len(scale)
    return th[0] >= parts[0] * s * 0.9 and th[-1] >= parts[-1] * s * 0.9


def main(which):
    folder, w, h, case = SETS[which]
    codes = sorted({f.split(".")[0].upper() for f in os.listdir(folder) if f.endswith(".svg") and len(f.split(".")[0]) == 2})
    G = {}
    for c in codes:
        try:
            G[c] = grid(os.path.join(folder, case(c) + ".svg"), w, h)
        except Exception as e:  # noqa
            print("skip", c, e, file=sys.stderr)
    targets = {}
    for c, g in G.items():
        s = whole_sig(g)
        if s:
            targets[c] = s
    res = {}
    for src in AFRICA:
        if src not in G:
            continue
        found = {}
        for ori, cols, th, sign, win, whole in candidates(G[src]):
            for rot in (0, 90, 180, 270):
                o, cc, tt = ori, cols, th
                if rot == 180:
                    cc, tt = cc[::-1], tt[::-1]
                elif rot == 90:   # sens horaire : le haut va a droite ; H -> V avec ordre inverse, V -> H meme ordre
                    o = "V" if ori == "H" else "H"
                    if ori == "H":
                        cc, tt = cc[::-1], tt[::-1]
                elif rot == 270:  # sens antihoraire : le haut va a gauche
                    o = "V" if ori == "H" else "H"
                    if ori == "V":
                        cc, tt = cc[::-1], tt[::-1]
                for tgt, (to, tc, tp, emb) in targets.items():
                    if tgt == src or to != o or tc != cc or not fits(tt, tp):
                        continue
                    op = ("entier" if whole and (sign or win == (0, 1)) else "coupe") + (" + signe enleve" if sign else "") + (f" + tourne {rot}" if rot else "")
                    key = tgt
                    score = (sign, not whole, rot != 0)
                    if key not in found or score < found[key][0]:
                        found[key] = (score, op, [NAMES[k] for k in cc], o, round(emb, 3))
        res[src] = sorted([[t, v[1], v[3], v[2], v[4]] for t, v in found.items()])
    json.dump(res, sys.stdout, indent=0)


if __name__ == "__main__":
    main(sys.argv[1])

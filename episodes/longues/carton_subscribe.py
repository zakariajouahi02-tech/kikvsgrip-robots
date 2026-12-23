#!/usr/bin/env python3
"""Carton de fin « SUBSCRIBE » pour les Shorts YouTube de Kik vs Grip. Aucun credit, aucune voix.

Deux suites d'images transparentes, a poser sur les 3 dernieres secondes d'un Short 1080x1920 :
  - la bulle de Grip, le gant, qui presente le quiz (il le dit au public) : « SUBSCRIBE FOR PART 3! » + une accroche ;
  - le bouton rouge SUBSCRIBE, une main qui clique, le bouton passe a SUBSCRIBED, puis la cloche sonne.
Pas de logo YouTube (marque deposee) : seulement le bouton rouge, la cloche et la main.

  from carton_subscribe import carton, DUREE, BULLE_XY, BOUTON_XY
  bulle, bouton = carton(dossier, "SUBSCRIBE FOR PART 3!", "HARD ROUNDS ARE NEXT")
  -> motifs ffmpeg (…/bulle_%03d.png, …/bouton_%03d.png), 30 images par seconde.

  python3 carton_subscribe.py apercu   -> planche de 6 images sur fond gris (verification rapide)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ANTON = os.path.join(ROOT, "recettes/fonts/Anton-Regular.ttf")
POPPINS = os.path.join(ROOT, "recettes/fonts/Poppins-SemiBold.ttf")
FPS = 30
DUREE = 3.0                      # secondes de carton a la fin du Short
# Zone sure des Shorts : rien d'important sous y=1540 (titre, nom de chaine) ni a droite de x=930 (boutons).
BULLE_XY = (36, 1092)            # la bulle de Grip (le presentateur), la ou la video met deja ses bulles
BULLE_WH = (548, 178)
BOUTON_XY = (0, 1400)            # entre Grip et Kik ; la main monte du bas de l'image
BOUTON_WH = (1080, 520)
ROUGE, GRIS, NOIR, BLANC, JAUNE = (226, 30, 45), (236, 236, 236), (17, 17, 17), (255, 255, 255), (255, 222, 23)
S = 2                            # dessin en double taille puis reduction (bords lisses), une seule fois par element


def _font(path, size):
    return ImageFont.truetype(path, size)


def _fit(d, text, path, size, maxw):
    while size > 20:
        f = _font(path, size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    return _font(path, size)


def _small(im):
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def bulle_sprite(l1, l2):
    w, h = BULLE_WH[0] * S, BULLE_WH[1] * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body = (5 * S, 5 * S, w - 5 * S, h - 34 * S)
    tail = [(w * QUEUE[0], h - 40 * S), (w * QUEUE[1], h - 40 * S), (w * QUEUE[2], h - 5 * S)]
    d.polygon([(x + (-9 if i == 0 else 9 if i == 1 else 0) * S, y + (0 if i < 2 else 9 * S)) for i, (x, y) in enumerate(tail)], fill=NOIR)
    d.rounded_rectangle(body, radius=30 * S, fill=BLANC, outline=NOIR, width=6 * S)
    d.polygon(tail, fill=BLANC)
    maxw = w - 40 * S
    f1 = _fit(d, l1, ANTON, 66 * S, maxw)
    f2 = _fit(d, l2, ANTON, 42 * S, maxw)
    d.text((w / 2, 50 * S), l1, font=f1, fill=NOIR, anchor="mm")
    d.text((w / 2, 108 * S), l2, font=f2, fill=ROUGE, anchor="mm")
    return _small(im)


PW, PH = 580, 150                # taille du bouton
K = PH / 114                     # la cloche et la main suivent la hauteur du bouton
ENTREE = 0.4                     # taille du bouton a son arrivee (1.0 = il apparait d'un coup, pour recouvrir un texte)
QUEUE = (0.30, 0.43, 0.33)       # queue de la bulle : debut, fin, pointe (fractions de la largeur)


def pilule(text, fill, ink, check=False):
    w, h = PW * S, PH * S
    im = Image.new("RGBA", (w + 24 * S, h + 28 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = 12 * S
    d.rounded_rectangle((o, o + 9 * S, o + w, o + h + 9 * S), radius=38 * S, fill=(0, 0, 0, 120))
    d.rounded_rectangle((o, o, o + w, o + h), radius=38 * S, fill=fill, outline=NOIR, width=7 * S)
    room = w - 110 * S * K                                # la cloche occupe le bout droit du bouton
    f = _fit(d, text, POPPINS, round(0.62 * PH) * S, room - (62 if check else 26) * S * K)
    tw = d.textlength(text, font=f)
    cx = o + (room + (48 * S * K if check else 0)) / 2 + 8 * S * K
    d.text((cx, o + h / 2 + 2 * S), text, font=f, fill=ink, anchor="mm")
    if check:
        q = S * K
        x0, y0 = cx - tw / 2 - 50 * q, o + h / 2
        d.line([(x0, y0), (x0 + 13 * q, y0 + 15 * q), (x0 + 38 * q, y0 - 17 * q)], fill=ink, width=round(9 * q), joint="curve")
    return _small(im)


def cloche(active):
    n = round(96 * K) * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n / 2
    k = 0.82 * S * K
    if active:
        d.ellipse((3 * S, 3 * S, n - 3 * S, n - 3 * S), fill=JAUNE, outline=NOIR, width=5 * S)
    ink = NOIR if active else BLANC
    d.ellipse((c - 8 * k, c - 44 * k, c + 8 * k, c - 28 * k), fill=ink)
    d.pieslice((c - 28 * k, c - 36 * k, c + 28 * k, c + 20 * k), 180, 360, fill=ink)
    d.polygon([(c - 28 * k, c - 9 * k), (c + 28 * k, c - 9 * k), (c + 38 * k, c + 20 * k), (c - 38 * k, c + 20 * k)], fill=ink)
    d.rounded_rectangle((c - 42 * k, c + 16 * k, c + 42 * k, c + 26 * k), radius=5 * k, fill=ink)
    d.ellipse((c - 10 * k, c + 27 * k, c + 10 * k, c + 44 * k), fill=ink)
    return _small(im)


def main_sprite():
    """Main qui pointe (gant blanc, contour noir), l'index vers le haut ; le bout de l'index est le point chaud."""
    w, h = 150 * S, 190 * S
    forms = [("rr", (52, 8, 84, 120), 16),        # index
             ("rr", (82, 62, 108, 130), 13), ("rr", (104, 70, 128, 132), 12), ("rr", (124, 80, 144, 134), 10),
             ("rr", (48, 92, 144, 176), 26),      # paume
             ("poly", [(18, 96), (34, 84), (62, 122), (62, 160), (40, 148)], 0)]  # pouce
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for grow, col in ((7, NOIR), (0, BLANC)):
        for kind, geo, r in forms:
            if kind == "rr":
                x0, y0, x1, y1 = geo
                d.rounded_rectangle(((x0 - grow) * S, (y0 - grow) * S, (x1 + grow) * S, (y1 + grow) * S),
                                    radius=(r + grow) * S, fill=col)
            else:
                pts = [(x * S, y * S) for x, y in geo]
                d.polygon(pts, fill=col)
                if grow:
                    d.line(pts + [pts[0]], fill=col, width=2 * grow * S, joint="curve")
    for x in (83, 105, 125):
        d.line([(x * S, 96 * S), (x * S, 128 * S)], fill=(190, 190, 190), width=3 * S)
    return _small(im).rotate(18, resample=Image.BICUBIC, expand=True)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _paste(base, sprite, cx, cy, scale=1.0, angle=0.0):
    sp = sprite
    if abs(scale - 1) > 1e-3:
        sp = sp.resize((max(1, round(sp.width * scale)), max(1, round(sp.height * scale))), Image.BICUBIC)
    if abs(angle) > 1e-3:
        sp = sp.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(sp, (round(cx - sp.width / 2), round(cy - sp.height / 2)))


def bouton_frames(outdir):
    red, grey = pilule("SUBSCRIBE", ROUGE, BLANC), pilule("SUBSCRIBED", GRIS, (60, 60, 60), check=True)
    bell0, bell1, hand = cloche(False), cloche(True), main_sprite()
    W, H = BOUTON_WH
    bx, by = 540, 150                                 # centre du bouton dans la bande (y=1550 dans l'image)
    t_in, t_click = 0.30, 1.10
    n = round(DUREE * FPS)
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        k_in = _ease(t / t_in)
        clicked = t >= t_click + 0.08
        press = max(0.0, 1 - abs(t - t_click - 0.04) / 0.10)
        pulse = 1 + 0.04 * abs(math.sin(t * 5)) if not clicked else 1.0
        pop = 1 + 0.12 * max(0.0, 1 - (t - t_click - 0.08) / 0.22) if clicked else 1.0
        sc = (ENTREE + (1 - ENTREE) * k_in) * pulse * pop * (1 - 0.07 * press)
        _paste(im, grey if clicked else red, bx, by + 4, sc)
        wig = 20 * math.sin((t - t_click) * 32) * max(0.0, 1 - (t - t_click - 0.08) / 1.1) if clicked else 0.0
        _paste(im, bell1 if clicked else bell0, bx + (PW / 2 - 58 * K) * sc, by, sc, wig)
        if clicked and t < t_click + 0.45:            # onde du clic
            k = (t - t_click - 0.08) / 0.37
            d = ImageDraw.Draw(im)
            r = 70 + 250 * k
            d.ellipse((bx + 40 - r, by - r * 0.45, bx + 40 + r, by + r * 0.45), outline=(255, 255, 255, round(230 * (1 - k))), width=8)
        # la main : monte du bas, clique le bouton, puis recule un peu pour laisser lire SUBSCRIBED
        p0, p1, p2 = (820, 600), (bx + 95, by + 150), (bx + 200, by + 225)
        if t < t_click + 0.2:
            k = _ease((t - 0.35) / (t_click - 0.45))
            hx, hy = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
        else:
            k = _ease((t - t_click - 0.2) / 0.5)
            hx, hy = p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k
        _paste(im, hand, hx, hy, 1.5 * (1 - 0.12 * press))
        im.save(os.path.join(outdir, f"bouton_{i:03d}.png"), compress_level=1)
    return os.path.join(outdir, "bouton_%03d.png")


def bulle_frames(outdir, l1, l2, tag="bulle"):
    sp = bulle_sprite(l1, l2)
    W, H = BULLE_WH
    for i in range(9):                               # apparition, puis ffmpeg garde la derniere image
        k = i / 8
        sc = 0.55 + 0.55 * _ease(k * 1.25) - 0.10 * max(0.0, (k - 0.7) / 0.3)
        im = Image.new("RGBA", (W + 60, H + 40), (0, 0, 0, 0))
        _paste(im, sp, W * QUEUE[2] + 30 - (W * QUEUE[2] - W / 2) * sc, (H + 20) - (H / 2) * sc, sc)
        im.save(os.path.join(outdir, f"{tag}_{i:03d}.png"), compress_level=1)
    return os.path.join(outdir, f"{tag}_%03d.png")


def carton(outdir, l1, l2, tag="bulle"):
    os.makedirs(outdir, exist_ok=True)
    bouton = os.path.join(outdir, "bouton_%03d.png")
    if not os.path.exists(bouton % (round(DUREE * FPS) - 1)):
        bouton_frames(outdir)
    return bulle_frames(outdir, l1, l2, tag), bouton


def filtre(entree, sortie, d, i_bulle, i_bouton, duree=DUREE, duree_bulle=None, bulle_xy=None, bouton_xy=None):
    """Bout de filter_complex : pose la bulle (entree n. i_bulle) et le bouton (n. i_bouton) sur [entree].
    duree = secondes de bouton avant la fin ; duree_bulle = pareil pour la bulle (par defaut la meme)."""
    e = f"{d - duree:.2f}"
    eb = f"{d - (duree_bulle or duree):.2f}"
    bx, by = bulle_xy or BULLE_XY
    ox, oy = bouton_xy or BOUTON_XY
    return (f"[{entree}][{i_bouton}:v]overlay={ox}:{oy}:eof_action=repeat:enable='gte(t,{e})'[cs1];"
            f"[cs1][{i_bulle}:v]overlay={bx - 30}:{by - 20}:eof_action=repeat:enable='gte(t,{eb})'[{sortie}]")


if __name__ == "__main__":
    out = "/tmp/carton_apercu"
    b, btn = carton(out, "SUBSCRIBE FOR PART 3!", "HARD ROUNDS ARE NEXT")
    sheet = Image.new("RGB", (1080 * 3 // 2, 560 * 2), (94, 168, 255))
    for j, i in enumerate((6, 24, 36, 48, 66, 89)):
        cell = Image.new("RGBA", (1080, 1120), (94, 168, 255, 255))
        cell.alpha_composite(Image.open(b % min(i, 8)), (BULLE_XY[0] - 30, 96))
        cell.alpha_composite(Image.open(btn % i), (0, 320))
        sheet.paste(cell.convert("RGB").resize((540, 560)), ((j % 3) * 540, (j // 3) * 560))
    sheet.save("/tmp/carton_apercu/planche.jpg", quality=88)
    print("/tmp/carton_apercu/planche.jpg")

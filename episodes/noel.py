#!/usr/bin/env python3
"""Tuque de Noel dessinee en code, pour Kik pendant les Fetes (jusqu'au 26 dec., demande de Zak le 24 dec. 2026).

  from noel import tuque, coiffe
  tuque(w)                      -> sprite RGBA de la tuque, large de w px
  coiffe(sp, cx, haut, larg)    -> le sprite sp avec la tuque posee : centre cx, bas de la bordure blanche a y = haut,
                                   largeur larg ; la toile est agrandie vers le haut (et autant vers le bas si garde_centre).
Actif dans flag_v3.py et mini_perd_drapeau.py seulement si la variable d'environnement NOEL=1.
"""
from PIL import Image, ImageDraw

RED, DARK, WHITE, BLACK = (226, 30, 40), (170, 16, 30), (255, 255, 255), (12, 12, 20)


def tuque(w=300):
    S = 4
    im = Image.new("RGBA", (420 * S, 360 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda pts: [(x * S, y * S) for x, y in pts]  # noqa: E731
    corps = [(62, 262), (84, 178), (128, 108), (196, 62), (268, 52), (330, 78), (372, 132), (388, 196), (352, 206),
             (334, 160), (304, 138), (316, 262)]
    d.polygon(P(corps), fill=BLACK)
    d.line(P(corps + corps[:2]), fill=BLACK, width=22 * S, joint="curve")
    d.polygon(P(corps), fill=RED)
    d.polygon(P([(62, 262), (84, 178), (128, 108), (150, 96), (118, 170), (104, 262)]), fill=DARK)          # ombre a gauche
    d.line(P([(230, 84), (290, 92), (330, 122)]), fill=(255, 110, 110), width=9 * S, joint="curve")         # reflet
    cx, cy, r = 372, 222, 36                                                                                # pompon
    d.ellipse(((cx - r - 9) * S, (cy - r - 9) * S, (cx + r + 9) * S, (cy + r + 9) * S), fill=BLACK)
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=WHITE)
    d.rounded_rectangle((22 * S, 240 * S, 352 * S, 332 * S), 46 * S, fill=BLACK)                            # bordure de fourrure
    d.rounded_rectangle((31 * S, 249 * S, 343 * S, 323 * S), 38 * S, fill=WHITE)
    d.arc((50 * S, 262 * S, 320 * S, 330 * S), 20, 160, fill=(215, 225, 240), width=7 * S)
    im = im.crop(im.getbbox())
    return im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)


def coiffe(sp, cx, haut, larg, rot=-10, garde_centre=False):
    t = tuque(larg).rotate(rot, resample=Image.BICUBIC, expand=True)
    bord = round(t.height * 0.86)                 # hauteur de la tuque au-dessus du bas de sa bordure
    plus = max(0, bord - haut)
    bas = plus if garde_centre else 0
    dx = max(0, t.width // 2 - cx)
    out = Image.new("RGBA", (max(sp.width + dx, dx + cx + t.width // 2 + 2), sp.height + plus + bas), (0, 0, 0, 0))
    out.alpha_composite(sp, (dx, plus))
    out.alpha_composite(t, (dx + cx - t.width // 2, plus + haut - bord))
    return out

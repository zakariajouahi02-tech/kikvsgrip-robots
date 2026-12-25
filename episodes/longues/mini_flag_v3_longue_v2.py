#!/usr/bin/env python3
"""Miniature 16:9 (1280x720) de la longue « Kik parie contre Grip » (11 regles, 1 seul drapeau survit).
Gabarit : bandeau rouge en haut comme Ballandia (titre blanc + jaune), un seul gros visuel (l'Allemagne du Short viral BLACK
qui se defait), Kik et Grip a droite, une seule pilule. La couverture pose la question, jamais la reponse (pas de Maroc).
Usage : python3 mini_flag_v3_longue_v2.py sortie.jpg"""
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import mini_perd_drapeau as P  # noqa: E402

M = P.M
W, H = 1920, 1080
ROUGE = (226, 38, 44)


def main(out, code="DE"):
    f = M.fond().convert("RGB").resize((W, round(1920 * W / 1080)), Image.LANCZOS)
    y = (f.height - H) // 2
    img = f.crop((0, y, W, y + H)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 236), fill=P.BLACK)
    d.rectangle((0, 0, W, 222), fill=ROUGE)
    M.texte(img, (400, 118), "11 RULES", 150, (255, 255, 255), ep=18)
    M.texte(img, (1325, 118), "ONLY 1 SURVIVES", 130, P.YEL, ep=18)
    fl = P.drapeau_pixels(code, 640, 440)
    img.paste(fl, (50, 330), fl)
    vide = P.drapeau_vide(380, 280)
    img.paste(vide, (770, 470), vide)
    P.fleche(img, 600, 720, 790, 660)
    kk = Image.open(os.path.join(os.path.dirname(ICI), "assets_zombie", "kik_sneakers.png")).convert("RGBA")
    gg = Image.open(os.path.join(os.path.dirname(ICI), "assets_zombie", "grip_sneakers_full.png")).convert("RGBA")
    kk = kk.resize((370, round(370 * kk.height / kk.width)), Image.LANCZOS)
    gg = gg.resize((400, round(400 * gg.height / gg.width)), Image.LANCZOS)
    img.paste(kk, (1120, 290), kk)
    img.paste(gg, (1490, 260), gg)
    P.pilule(img, 480, 930, [("KIK BETS AGAINST GRIP", 70, P.BLACK)], 900, 124)
    P.pilule(img, 1500, 900, [("WHICH FLAG", 100, P.BLACK), ("SURVIVES?", 124, P.RED)], 780, 290)
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=93)


if __name__ == "__main__":
    main(*sys.argv[1:3])

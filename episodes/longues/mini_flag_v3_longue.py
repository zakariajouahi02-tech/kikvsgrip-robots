#!/usr/bin/env python3
"""Miniature 16:9 (1280x720) de la longue « 10 Rules » (serie format Grece), meme style que les couvertures des Shorts.
Usage : python3 mini_flag_v3_longue.py sortie.jpg"""
import os
import sys

from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import mini_perd_drapeau as P  # noqa: E402

M = P.M
W, H = 1920, 1080          # dessinee en 1920x1080 puis reduite


def main(out, code="GR", pilule="YOUR FLAG DISAPPEARS!"):
    f = M.fond().convert("RGB").resize((W, round(1920 * W / 1080)), Image.LANCZOS)
    y = (f.height - H) // 2
    img = f.crop((0, y, W, y + H)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # gauche : le titre
    M.texte(img, (520, 150), "10 RULES", 250, P.YEL, ep=22)
    P.pilule(img, 520, 370, [(pilule, 76, P.BLACK)], 980, 130)
    # milieu : drapeau qui se defait -> drapeau vide
    fl = P.drapeau_pixels(code, 600, 420)
    img.paste(fl, (50, 500), fl)
    vide = P.drapeau_vide(380, 280)
    img.paste(vide, (800, 560), vide)
    P.fleche(img, 600, 830, 810, 770)
    # droite : Kik et Grip
    kk = Image.open(os.path.join(os.path.dirname(ICI), "assets_zombie", "kik_sneakers.png")).convert("RGBA")
    gg = Image.open(os.path.join(os.path.dirname(ICI), "assets_zombie", "grip_sneakers_full.png")).convert("RGBA")
    kk = kk.resize((400, round(400 * kk.height / kk.width)), Image.LANCZOS)
    gg = gg.resize((430, round(430 * gg.height / gg.width)), Image.LANCZOS)
    img.paste(kk, (1090, 150), kk)
    img.paste(gg, (1470, 110), gg)
    P.pilule(img, 1500, 880, [("WHICH FLAGS", 100, P.BLACK), ("SURVIVE?", 124, P.RED)], 780, 290)
    img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out, quality=93)


if __name__ == "__main__":
    main(*sys.argv[1:4])   # sortie [code pays] [texte de la pilule] : variantes pour le test A/B

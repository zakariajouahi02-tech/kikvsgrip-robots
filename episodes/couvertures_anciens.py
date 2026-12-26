#!/usr/bin/env python3
"""Couvertures des anciens Shorts programmes sans couverture (Odd One Out, Hidden Flags).

La partie centrale est decoupee dans la video elle-meme (image a 2,5 s), pour que la couverture
montre exactement ce que la video montre. Usage : couvertures_anciens.py [dossier_de_sortie]
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_a = sys.argv
import flag_cube as B  # noqa: E402  (charge le decor et les personnages)
sys.argv = _a
V = B.V
W, H = 1080, 1920
PUB = os.path.join(HERE, "..", "recettes", "a-publier")

# nom -> (famille, etiquette)
ODD = {"youtube/odd2-short-04": "MEDIUM 1/3", "youtube/odd2-short-07": "HARD 1/4", "youtube/odd2-short-08": "HARD 2/4",
       "youtube/odd2-short-09": "HARD 3/4", "youtube/odd2-short-10": "HARD 4/4", "youtube/odd2-short-11": "IMPOSSIBLE ROUND",
       "tiktok/odd-one-out-tiktok-08": "HARD 3/5"}
HID = ["tiktok/25-more-states-tiktok-06", "tiktok/25-more-states-tiktok-07", "tiktok/25-more-states-tiktok-08",
       "tiktok/25-more-states-tiktok-09", "tiktok/25-states-tiktok-04", "tiktok/25-states-tiktok-06", "tiktok/25-states-tiktok-07",
       "tiktok/25-states-tiktok-08", "tiktok/25-states-tiktok-09", "tiktok/25-states-tiktok-11", "youtube/25-states-short-05",
       "tiktok/europe-tiktok-01", "tiktok/europe-tiktok-02", "tiktok/europe-tiktok-03", "tiktok/europe-tiktok-05",
       "tiktok/europe-tiktok-06", "tiktok/europe-tiktok-07", "tiktok/europe-tiktok-08", "tiktok/europe-tiktok-09",
       "tiktok/europe-tiktok-10", "tiktok/europe-tiktok-11", "youtube/europe-short-04"]


def image_video(nom, t=2.5):
    tmp = "/tmp/w/couv/_f.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(PUB, nom + ".mp4"), "-frames:v", "1", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def carte(im, extrait, cy, larg=980):
    """Colle l'extrait de la video dans une carte blanche arrondie, avec une ombre."""
    h = int(extrait.height * (larg - 36) / extrait.width)
    ex = extrait.resize((larg - 36, h), Image.LANCZOS)
    c = Image.new("RGBA", (larg, h + 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, larg - 1, h + 35), radius=44, fill=(255, 255, 255, 255))
    m = Image.new("L", ex.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, ex.width - 1, ex.height - 1), radius=30, fill=255)
    c.paste(ex, (18, 18), m)
    V.colle(im, V.ombre_portee(c, 14, 20, 14, 150), W / 2, cy)
    return h + 36


def couverture(nom, sortie):
    odd = nom in ODD
    f = image_video(nom)
    fw, fh = f.size
    if odd and nom.startswith("youtube/"):
        box = (int(0.022 * fw), int(0.012 * fh), int(0.978 * fw), int(0.562 * fh))
    elif odd:
        box = (int(0.03 * fw), int(0.012 * fh), int(0.97 * fw), int(0.478 * fh))
    else:
        box = (int(0.06 * fw), int(0.02 * fh), int(0.94 * fw), int((0.455 if nom.endswith("europe-tiktok-01") else 0.395) * fh))
    im = V.fond()
    V.texte(im, (W / 2, 150), "FIND THE", 112, B.WHITE, 18)
    V.texte(im, (W / 2, 300), "ODD ONE OUT" if odd else "HIDDEN FLAGS", 124, B.YEL, 20)
    extrait = f.crop(box)
    hc = int(extrait.height * (980 - 36) / extrait.width) + 36
    haut = 410
    carte(im, extrait, haut + hc / 2)
    y_pil = haut + hc + 85
    V.pilule(im, W / 2, y_pil, ODD[nom] if odd else "CAN YOU FIND THEM ALL?", 70 if odd else 58, B.WHITE, B.RED)
    taille = 400 if y_pil < 1300 else 320
    yp = max(1700, y_pil + 60 + taille * 0.55) if y_pil >= 1300 else 1660
    V.colle(im, V.grip("smug", 2, taille), 250, min(yp, 1740))
    V.colle(im, V.kik("cheer", int(taille * 0.65)), 810, min(yp + 30, 1770))
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    im.convert("RGB").save(sortie, quality=92)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/w/couv"
    for nom in list(ODD) + HID:
        couverture(nom, os.path.join(out, nom + ".jpg"))
    print("ok", len(ODD) + len(HID), "couvertures dans", out)

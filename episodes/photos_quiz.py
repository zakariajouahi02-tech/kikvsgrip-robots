#!/usr/bin/env python3
"""Photos-quiz « Find the odd one out » pour la page Facebook Kik vs Grip (1080 x 1350).

Une image par manche de odd2_script.ROUNDS, sans les manches qui montrent un pays de la liste exclue.
Ecrit les jpg et liste.json (nom, texte de la publication) dans recettes/a-publier/photos-quiz/.
Les drapeaux viennent de flag-icons (dossier donne par FLAGS_4X3).
"""
import io
import json
import os
import re
import sys

import cairosvg
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "longues"))
_a = sys.argv
import flag_cube as B  # noqa: E402
sys.argv = _a
import odd2_script as O  # noqa: E402

V = B.V
W, H = 1080, 1350
FLAGS = os.environ.get("FLAGS_4X3", "/tmp/flagpkg/node_modules/flag-icons/flags/4x3")
PAYS = os.environ.get("PAYS_JSON", "/tmp/flagpkg/node_modules/world-countries/countries.json")
OUT = os.path.join(HERE, "..", "recettes", "a-publier", "photos-quiz")
EXCLUS = set("ir iq sy af ru by ua kp cn tw cu ve il ps rs xk tr pk".split())
NOMS = {c["cca2"].lower(): c["name"]["common"] for c in json.load(open(PAYS, encoding="utf-8"))}
NOMS.update(gb="UK", us="USA", cz="Czechia", ae="UAE", kr="South Korea", cd="DR Congo")


def drapeau(code, larg):
    png = cairosvg.svg2png(url=os.path.join(FLAGS, code + ".svg"), output_width=larg, output_height=int(larg * 3 / 4))
    return Image.open(io.BytesIO(png)).convert("RGBA")


def carte(im, code, lettre, cx, cy, larg=430):
    f = drapeau(code, larg - 28)
    c = Image.new("RGBA", (larg, f.height + 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, larg - 1, f.height + 27), radius=30, fill=(255, 255, 255, 255))
    m = Image.new("L", f.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, f.width - 1, f.height - 1), radius=20, fill=255)
    c.paste(f, (14, 14), m)
    V.colle(im, V.ombre_portee(c, 10, 14, 12, 140), cx, cy)
    V.pilule(im, cx - larg / 2 + 52, cy - f.height / 2 + 6, lettre, 62, B.WHITE, B.BLUE)
    V.texte(im, (cx, cy + f.height / 2 + 62), NOMS[code].upper(), 46, B.WHITE, 12)


def image(i, manche):
    question, codes = manche[0], manche[1]
    im = V.fond().crop((0, 0, W, H))
    V.texte(im, (W / 2, 95), "FIND THE ODD ONE OUT", 84, B.YEL, 16)
    V.pilule(im, W / 2, 232, question, 78 if len(question) <= 16 else 58, B.WHITE, B.RED)
    for k, code in enumerate(codes):
        carte(im, code, "ABCD"[k], 290 + 500 * (k % 2), 505 + 440 * (k // 2))
    V.pilule(im, W / 2, 1272, "COMMENT A, B, C OR D", 58, B.WHITE, B.BLUE)
    nom = f"odd-{i:02d}"
    im.convert("RGB").save(os.path.join(OUT, nom + ".jpg"), quality=92)
    phrase = re.sub(r"^(Round [a-z\- ]+\.|Final round\.|Last one\.)\s*", "", manche[3][0][1], flags=re.I).strip()
    texte = (f"{phrase}\nComment A, B, C or D \U0001F447\n\n"
             "Follow Kik vs Grip for a new flag quiz every day \U0001F30D\n#flagquiz #flags #geography #kikvsgrip")
    return {"nom": nom, "question": question, "texte": texte}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    liste, n = [], 0
    for manche in O.ROUNDS:
        codes = manche[1]
        if any(c in EXCLUS or not os.path.exists(os.path.join(FLAGS, c + ".svg")) or c not in NOMS for c in codes):
            continue
        n += 1
        liste.append(image(n, manche))
        if n == int(os.environ.get("NB", "24")):
            break
    json.dump(liste, open(os.path.join(OUT, "liste.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(liste), "images")

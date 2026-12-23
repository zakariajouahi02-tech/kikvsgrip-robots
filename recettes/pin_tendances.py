#!/usr/bin/env python3
"""Anna Recipes : epingles « tendance » de Noel et du Jour de l'An, sur Pinterest seulement.

Le calendrier est dans recettes/pin_tendances.json (date, heure de Toronto, recette).
A chaque passage, le robot fait les epingles des 36 prochaines heures qui ne sont pas encore faites :
recette ecrite par l'IA, photo verticale (Pollinations), image d'epingle 1000x1500 avec un gros titre,
puis programmation dans Zernio (Pinterest seulement, rien sur Facebook).
Variables : ZERNIO_API_KEY, POLLINATIONS_TOKEN, DRY_RUN (true = images seulement)."""
import argparse
import copy
import datetime
import json
import os
import sys

import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "maison"))
import photos as P  # noqa: E402
import pinterest as PIN  # noqa: E402
from pin_texte import pin_texte  # noqa: E402

CAL = os.path.join(HERE, "pin_tendances.json")
STATE = os.path.join(HERE, "..", "state", "pin_tendances.json")
FONTS = os.path.join(HERE, "fonts")
W, H = 1000, 1500
BROWN, CREAM, RED = (74, 40, 22), (255, 248, 236), (178, 34, 40)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def cover(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def wrap(d, text, f, maxw):
    mots, lignes, cur = text.split(), [], ""
    for m in mots:
        t = (cur + " " + m).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lignes.append(cur)
            cur = m
    lignes.append(cur)
    return [x for x in lignes if x]


def compose(src, dst, titre, sous):
    img = cover(Image.open(src).convert("RGB"), W, H).convert("RGBA")
    d = ImageDraw.Draw(img)
    # bande du titre en haut, fond creme
    tf = font("Anton-Regular.ttf", 96)
    while True:
        lignes = wrap(d, titre.upper(), tf, W - 120)
        if len(lignes) <= 3 or tf.size <= 60:
            break
        tf = font("Anton-Regular.ttf", tf.size - 6)
    lh = int(tf.size * 1.08)
    sf = font("Poppins-SemiBold.ttf", 38)
    bh = 60 + lh * len(lignes) + 84
    band = Image.new("RGBA", (W, bh), CREAM + (245,))
    img.alpha_composite(band, (0, 0))
    y = 36
    for ln in lignes:
        d.text((W / 2 - d.textlength(ln, font=tf) / 2, y), ln, font=tf, fill=BROWN)
        y += lh
    d.text((W / 2 - d.textlength(sous, font=sf) / 2, y + 18), sous, font=sf, fill=RED)
    # signature en bas
    mf = font("Poppins-SemiBold.ttf", 34)
    t = "annarecipes"
    tw = d.textlength(t, font=mf)
    d.rounded_rectangle((W / 2 - tw / 2 - 28, H - 92, W / 2 + tw / 2 + 28, H - 34), 29, fill=CREAM + (235,))
    d.text((W / 2 - tw / 2, H - 87), t, font=mf, fill=BROWN)
    img.convert("RGB").save(dst, quality=92)


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except (OSError, ValueError):
        return {"faites": {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/pin_tendances")
    ap.add_argument("--heures", type=int, default=36, help="faire les epingles des N prochaines heures")
    ap.add_argument("--max", type=int, default=40)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dry = os.environ.get("DRY_RUN", "true").lower() == "true"
    token = os.environ.get("POLLINATIONS_TOKEN")
    cfg = json.load(open(P.CONFIG, encoding="utf-8"))
    cal = json.load(open(CAL, encoding="utf-8"))
    st = load_state()
    now = datetime.datetime.now(datetime.timezone.utc)
    a_faire = []
    for e in cal["epingles"]:
        key = f"{e['date']} {e['heure']:02d}"
        if key in st["faites"]:
            continue
        slot = datetime.datetime.strptime(key, "%Y-%m-%d %H").replace(tzinfo=P.TZ).astimezone(datetime.timezone.utc)
        if now + datetime.timedelta(minutes=20) < slot <= now + datetime.timedelta(hours=a.heures):
            a_faire.append((key, slot, e))
    a_faire = a_faire[:a.max]
    P.log(f"{len(a_faire)} epingle(s) a faire")
    if not a_faire:
        return
    headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"} if not dry else None
    # Pinterest seulement, a l'heure du calendrier (pas de filtre d'heures)
    pcfg = copy.deepcopy(cfg)
    pcfg["pinterest"].pop("heures_local", None)
    pcfg["pinterest"]["tableau"] = cal.get("tableau") or pcfg["pinterest"].get("tableau")
    theme = P.active_theme(cfg)
    for key, slot, e in a_faire:
        P.log(f"== {key} : {e['recette']}")
        rec = P.llm_recipe(e["recette"], token, theme)
        if not rec:
            P.log("  recette IA ratee, on passe")
            continue
        brut = os.path.join(a.out, f"{key.replace(' ', '_')}-photo.jpg")
        prompt = (f"Vertical Pinterest food photo of {e['recette']}: {e.get('look', '')}. Bright natural light, "
                  "cozy festive kitchen table, close-up, the food fills the frame, appetizing, realistic, sharp focus. "
                  "No text, no letters, no watermark, no logo, no people")
        if not P.fetch_photo(prompt, brut, token, cfg.get("photo_model", "flux"), size=(1000, 1500)):
            P.log("  photo ratee, on passe")
            continue
        dst = os.path.join(a.out, f"{key.replace(' ', '_')}.jpg")
        titre = e["recette"]
        sous = "Easy Christmas Recipe" if e["date"] <= "2026-12-25" else (
            "Easy Leftover Recipe" if e["date"] <= "2026-12-27" else "Easy New Year's Recipe")
        compose(brut, dst, titre, sous)
        texte = pin_texte(P.caption(rec, cfg, theme))
        if dry:
            P.log(f"  DRY_RUN : {dst}")
            continue
        size = os.path.getsize(dst)
        p = requests.post(f"{P.API}/media/presign", headers=headers, timeout=60,
                          json={"filename": f"annarecipes-tendance-{key.replace(' ', '-')}.jpg",
                                "contentType": "image/jpeg", "size": size})
        p.raise_for_status()
        p = p.json()
        with open(dst, "rb") as fh:
            requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
        pid = PIN.epingler(headers, pcfg, p["publicUrl"], "image", f"{titre} Recipe | {sous}", texte,
                           slot.strftime("%Y-%m-%dT%H:%M:%SZ"), f"anna-tendance-{key.replace(' ', '-')}")
        if pid:
            st["faites"][key] = {"recette": titre, "zernio_post_id": pid}
            os.makedirs(os.path.dirname(STATE), exist_ok=True)
            json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()

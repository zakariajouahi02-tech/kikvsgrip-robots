#!/usr/bin/env python3
"""
Change le titre et la miniature de videos Kik vs Grip deja envoyees sur YouTube par le robot (Zernio,
POST /v1/posts/{postId}/update-metadata). Marche sur une video deja en ligne ou encore programmee.

Pour chaque nom de LISTE (separes par ;) : prend "youtube_title" et "miniature" (chemin d'un JPG
1280x720) dans recettes/a-publier/<nom>.json, et le post Zernio dans state/youtube_programmes.json.
Variables : LISTE, DRY_RUN, ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID.
"""
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
from youtube_programmer import sans_emoji, telegram  # noqa: E402

API = "https://zernio.com/api/v1"


def upload_image(headers, path):
    size = os.path.getsize(path)
    r = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": os.path.basename(path), "contentType": "image/jpeg", "size": size})
    r.raise_for_status()
    p = r.json()
    with open(path, "rb") as fh:
        u = requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300)
    u.raise_for_status()
    return p["publicUrl"]


def main():
    noms = [x.strip() for x in os.environ.get("LISTE", "").split(";") if x.strip()]
    dry = os.environ.get("DRY_RUN", "true").lower() == "true"
    key = os.environ.get("ZERNIO_API_KEY")
    if not noms or not key:
        sys.exit("Il faut LISTE et ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}"}
    with open(os.path.join(ROOT, "state", "youtube_programmes.json"), encoding="utf-8") as fh:
        prog = json.load(fh)
    faits, erreurs = [], []
    for nom in noms:
        with open(os.path.join(ROOT, "recettes", "a-publier", nom + ".json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        posts = [v["post_id"] for k, v in prog.items() if k.split("|")[0] == nom and v.get("post_id")]
        if not posts:
            erreurs.append(f"{nom} : pas de post Zernio connu")
            continue
        body = {"platform": "youtube", "title": sans_emoji(meta["youtube_title"])[:100]}
        mini = meta.get("miniature")
        print(nom, "->", posts[-1], body, mini)
        if dry:
            continue
        if mini:
            body["thumbnailUrl"] = upload_image(headers, os.path.join(ROOT, mini))
        r = requests.post(f"{API}/posts/{posts[-1]}/update-metadata", headers=headers, json=body, timeout=120)
        print("  ->", r.status_code, r.text[:600])
        if r.ok:
            faits.append(f"• {body['title']}" + (" (+ miniature)" if mini else ""))
        elif "pending" in r.text or "scheduled" in r.text:
            print(f"{nom} : pas encore publiee, a refaire apres la mise en ligne (pas une erreur)")
        else:
            erreurs.append(f"{nom} : {r.status_code} {r.text[:200]}")
    if faits:
        telegram("🖼️ YouTube : titre et miniature mis a jour\n" + "\n".join(faits))
    if erreurs:
        print("ERREURS", erreurs)
        telegram("⚠️ YouTube : mise a jour pas faite\n" + "\n".join(erreurs))
        sys.exit(1)


if __name__ == "__main__":
    main()

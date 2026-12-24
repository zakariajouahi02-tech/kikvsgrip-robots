#!/usr/bin/env python3
"""
Annule des publications precises deja programmees dans Zernio (pas encore publiees).

Usage : POST_IDS="id1,id2" python robot/annuler_posts.py

Securite : un id n'est supprime que s'il est dans la file des publications programmees de Zernio.
Une publication deja partie (ou introuvable dans la file) n'est jamais touchee.
Les entrees correspondantes de state/videos_history.json passent a "annulee".
"""
import json
import os
import sys

import requests
import time
from reliability import atomic_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "state", "videos_history.json")
API = "https://zernio.com/api/v1"


def main():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    ids = [x.strip() for x in os.environ.get("POST_IDS", "").split(",") if x.strip()]
    if not ids:
        sys.exit("Aucun id a annuler (POST_IDS vide).")
    headers = {"Authorization": f"Bearer {key}"}

    faits, erreurs = [], []
    for pid in dict.fromkeys(ids):
        g = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
        if g.status_code == 404:
            faits.append(pid)  # already absent; idempotent
            continue
        if not g.ok:
            erreurs.append(pid)
            continue
        j = g.json()
        post = j.get("post", j)
        if post.get("status") != "scheduled" or any(
            p.get("status") == "published" or p.get("platformPostUrl") for p in post.get("platforms", [])
        ):
            print(f"::warning::{pid}: pas strictement programme, rien supprime.")
            erreurs.append(pid)
            continue
        d = requests.delete(f"{API}/posts/{pid}", headers=headers, timeout=60)
        print(f"Suppression {pid}: HTTP {d.status_code}")
        if d.status_code not in (200, 202, 204, 404):
            erreurs.append(pid)
            continue
        # A 200/202/204 is not proof: only GET 404 confirms actual disappearance.
        for attempt in range(4):
            check = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=30)
            if check.status_code == 404:
                faits.append(pid)
                break
            if attempt < 3:
                time.sleep(4)
        else:
            erreurs.append(pid)
    for filename in ("videos_history.json", "recettes_history.json", "history.json",
                     "youtube_programmes.json", "tiktok_programmes.json"):
        path = os.path.join(ROOT, "state", filename)
        if not os.path.exists(path) or not faits:
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        changed = False
        if filename.endswith("_programmes.json"):
            for e in data.values():
                if e.get("post_id") in faits:
                    e["statut"] = "annulee"
                    changed = True
        else:
            for e in data.get("published", []):
                if e.get("zernio_post_id") in faits:
                    e["status"] = "annulee"
                    changed = True
                if e.get("story_post_id") in faits:
                    e["story_status"] = "annulee"
                    changed = True
        if changed:
            atomic_json(path, data)
    print(f"{len(faits)} annulation(s) verifiee(s) par GET 404.")
    if erreurs:
        sys.exit(f"Annulation non confirmee / non autorisee pour {len(erreurs)} post(s). Ne pas reprogrammer.")


if __name__ == "__main__":
    main()

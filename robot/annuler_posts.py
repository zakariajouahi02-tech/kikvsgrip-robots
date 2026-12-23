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

    r = requests.get(f"{API}/posts", headers=headers, timeout=60, params={"status": "scheduled", "limit": 100})
    if not r.ok:
        sys.exit(f"Liste Zernio illisible ({r.status_code}) : rien n'est supprime.")
    file_ = {(p.get("_id") or p.get("id")): p for p in r.json().get("posts", [])}

    faits = []
    for pid in ids:
        post = file_.get(pid)
        if not post:
            # la file listee est limitee a 100 : on verifie la publication elle-meme
            g = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
            if g.ok:
                j = g.json()
                post = j.get("post", j)
        if not post or post.get("status") != "scheduled":
            print(f"::warning::{pid} n'est pas dans les publications programmees : on n'y touche pas.")
            continue
        d = requests.delete(f"{API}/posts/{pid}", headers=headers, timeout=60)
        print(f"Suppression {pid} (prevu {post.get('scheduledFor')}) : {d.status_code}")
        if d.status_code in (200, 202, 204, 404):
            faits.append(pid)
        else:
            print(f"::warning::Zernio refuse la suppression de {pid} : {d.text[:300]}")

    if os.path.exists(HISTORY) and faits:
        with open(HISTORY, encoding="utf-8") as fh:
            hist = json.load(fh)
        for e in hist.get("published", []):
            if e.get("zernio_post_id") in faits or e.get("story_post_id") in faits:
                e["status"] = "annulee"
        with open(HISTORY, "w", encoding="utf-8") as fh:
            json.dump(hist, fh, indent=2, ensure_ascii=False)
    print(f"{len(faits)} publication(s) annulee(s) sur {len(ids)}.")
    if len(faits) != len(ids):
        sys.exit(1)


if __name__ == "__main__":
    main()

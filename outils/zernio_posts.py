#!/usr/bin/env python3
"""Affiche l'etat de publications Zernio precises (lecture seule). Usage : POST_IDS="id1,id2" python outils/zernio_posts.py"""
import os

import requests

API = "https://zernio.com/api/v1"
h = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}
for pid in [x.strip() for x in os.environ.get("POST_IDS", "").split(",") if x.strip()]:
    r = requests.get(f"{API}/posts/{pid}", headers=h, timeout=60)
    if not r.ok:
        print(f"{pid} : introuvable ({r.status_code})")
        continue
    p = r.json().get("post", r.json())
    plats = []
    for x in p.get("platforms", []) or []:
        plats.append(f"{x.get('platform')}={x.get('status')} {x.get('platformPostUrl') or ''} {str(x.get('errorMessage') or '')[:120]}".strip())
    print(f"{pid} : {p.get('status')} | prevu {p.get('scheduledFor')} | {' ; '.join(plats)}")
    for m in p.get("mediaItems", []) or []:
        print(f"  media {m.get('type')} : {m.get('url')}")

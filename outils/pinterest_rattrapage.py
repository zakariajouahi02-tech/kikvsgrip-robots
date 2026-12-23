#!/usr/bin/env python3
"""Rattrapage Pinterest d'Anna Recipes : pour chaque photo et chaque Reel deja programmes sur Facebook
(dans state/photos.json) et pas encore publies, programme la meme chose sur Pinterest, a la meme heure.
Sans doublon : la cle d'idempotence est la meme qu'au robot (annarecipes-backfill-<id Facebook>).
DRY_RUN=true : montre ce qui serait fait, ne programme rien."""
import datetime
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "maison"))
import pinterest as PIN  # noqa: E402

API = "https://zernio.com/api/v1"
headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}
dry = os.environ.get("DRY_RUN", "false").lower() == "true"

with open(os.path.join(ROOT, "recettes", "config.json"), encoding="utf-8") as fh:
    cfg = json.load(fh)
with open(os.path.join(ROOT, "state", "photos.json"), encoding="utf-8") as fh:
    sched = json.load(fh).get("scheduled", {})

now = datetime.datetime.now(datetime.timezone.utc)
faits = rates = 0
for slot, entry in sorted(sched.items()):
    for champ, kind in (("zernio_post_id", "image"), ("reel_post_id", "video")):
        pid = entry.get(champ)
        if not pid:
            continue
        r = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
        if r.status_code != 200:
            print(f"{slot} {kind} : publication Facebook introuvable ({r.status_code})")
            continue
        post = r.json().get("post", r.json())
        when = post.get("scheduledFor") or ""
        try:
            t = datetime.datetime.fromisoformat(when.replace("Z", "+00:00"))
        except ValueError:
            continue
        if t <= now + datetime.timedelta(minutes=10) or (post.get("status") or "") not in ("scheduled", "pending", ""):
            continue
        media = (post.get("mediaItems") or [{}])[0].get("url")
        title = post.get("title") or entry.get("title") or entry.get("idea") or ""
        text = post.get("content") or title
        if not media:
            print(f"{slot} {kind} : pas d'image ou de video dans la publication Facebook")
            rates += 1
            continue
        heure = entry.get("reel") if kind == "video" else entry.get("local")
        if dry:
            print(f"[test] {heure} {kind} : {title}")
            faits += 1
            continue
        got = PIN.epingler(headers, cfg, media, kind, title, text, t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                           f"annarecipes-backfill-{pid}")
        print(f"{heure} {kind} : {title} -> {'ok' if got else 'PAS programme'}")
        faits += 1 if got else 0
        rates += 0 if got else 1

print(f"\nEpingles programmees : {faits}  ratees : {rates}{'  (test, rien de programme)' if dry else ''}")

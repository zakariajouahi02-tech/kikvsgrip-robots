#!/usr/bin/env python3
"""
Annule les episodes Kik vs Grip deja programmes dans Zernio (pas encore publies), pour que le
robot les refasse au prochain passage (par exemple apres un changement de pays).

Supprime dans Zernio le Reel programme et sa Story, puis enleve l'episode de state/history.json.
Ne touche jamais a ce qui est deja publie, ni a ce qui part dans moins de 10 minutes.

Usage : python robot/refaire.py
"""
import datetime
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "state", "history.json")
API = "https://zernio.com/api/v1"
PROJECT = os.environ.get("PROJECT_NAME") or "kikvsgrip"
UTC = datetime.timezone.utc


def parse(t):
    return datetime.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)


def main():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}"}
    with open(HISTORY, encoding="utf-8") as fh:
        hist = json.load(fh)

    limit = datetime.datetime.now(UTC) + datetime.timedelta(minutes=10)
    keep, slots, n = [], set(), 0
    for e in hist["published"]:
        when = e.get("scheduled_for")
        if e.get("status") != "scheduled" or not when or parse(when) <= limit:
            keep.append(e)
            continue
        ok = True
        for pid in (e.get("zernio_post_id"), e.get("story_post_id")):
            if pid:
                r = requests.delete(f"{API}/posts/{pid}", headers=headers, timeout=60)
                print(f"Suppression {pid} : {r.status_code}")
                ok = ok and r.status_code in (200, 202, 204, 404)
        if ok:
            slots.add(when)
            n += 1
            print(f"Annule : {e.get('title')} (prevu {when})")
        else:
            keep.append(e)

    # Anciennes Stories sans numero note : on les retrouve dans la file Zernio
    if slots:
        r = requests.get(f"{API}/posts", headers=headers, timeout=60, params={"status": "scheduled", "limit": 100})
        if r.ok:
            for post in r.json().get("posts", []):
                sf = (post.get("scheduledFor") or "")[:19] + "Z"
                media = " ".join(m.get("url", "") for m in post.get("mediaItems", []))
                if sf in slots and f"{PROJECT}-" in media and post.get("status") == "scheduled":
                    pid = post.get("_id") or post.get("id")
                    d = requests.delete(f"{API}/posts/{pid}", headers=headers, timeout=60)
                    print(f"Suppression (Story) {pid} : {d.status_code}")
        else:
            print(f"::warning::Liste Zernio illisible ({r.status_code}) : verifie les Stories programmees a la main.")

    hist["published"] = keep
    with open(HISTORY, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, indent=2, ensure_ascii=False)
    print(f"{n} episode(s) programme(s) annule(s), le robot va les refaire.")


if __name__ == "__main__":
    main()

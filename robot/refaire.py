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
import time

import requests
from reliability import atomic_json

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
    keep, n, errors = [], 0, 0
    for e in hist["published"]:
        when = e.get("scheduled_for")
        if e.get("status") != "scheduled" or not when or parse(when) <= limit:
            keep.append(e)
            continue
        ids = [e.get("zernio_post_id"), e.get("story_post_id")]
        # Old history without IDs cannot safely locate a Story by filename.
        if not all(ids):
            keep.append(e)
            errors += 1
            continue
        pending = []
        for pid in ids:
            r = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=40)
            if r.status_code == 404:
                continue
            post = r.json().get("post", {}) if r.ok else {}
            if post.get("status") != "scheduled" or any(
                p.get("status") == "published" or p.get("platformPostUrl") for p in post.get("platforms", [])
            ):
                break
            pending.append(pid)
        else:
            ok = True
            for pid in pending:
                d = requests.delete(f"{API}/posts/{pid}", headers=headers, timeout=40)
                if d.status_code not in (200, 202, 204, 404):
                    ok = False
                    break
                for attempt in range(4):
                    if requests.get(f"{API}/posts/{pid}", headers=headers, timeout=30).status_code == 404:
                        break
                    if attempt < 3:
                        time.sleep(4)
                else:
                    ok = False
                    break
            if ok:
                n += 1
                continue
        keep.append(e)
        errors += 1
    hist["published"] = keep
    atomic_json(HISTORY, hist)
    print(f"{n} episode(s) annule(s) avec Reel et Story confirmes absents.")
    if errors:
        sys.exit(f"{errors} episode(s) non confirms: reprogrammation bloquee.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Lecture seule : liste les publications Facebook d'Anna Recipes dans Zernio depuis DEPUIS (UTC),
regroupees par creneau, pour reperer les doubles (plusieurs photos au meme creneau).
Ne supprime rien. Ecrit aussi la liste dans build/doublons.json.
Variables : ZERNIO_API_KEY, DEPUIS (ex. 2026-12-18T20:00)"""
import collections
import json
import os

import requests

API = "https://zernio.com/api/v1"
h = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}
depuis = os.environ.get("DEPUIS", "2026-12-18T20:00")


def lire(status):
    out, page = [], 1
    while page <= 30:
        r = requests.get(f"{API}/posts", headers=h, timeout=60, params={"status": status, "limit": 100, "page": page})
        if not r.ok:
            print(f"{status} page {page} : {r.status_code} {r.text[:200]}")
            break
        j = r.json()
        posts = j.get("posts", [])
        if page == 1:
            print(f"{status} : cles reponse {list(j.keys())} pagination {j.get('pagination')}")
        out += posts
        pag = j.get("pagination") or {}
        if len(posts) < 100 or (pag.get("pages") and page >= pag["pages"]):
            break
        page += 1
    return out


def anna_fb(p):
    plats = [x for x in (p.get("platforms") or []) if x.get("platform") == "facebook"]
    return plats and "Anna Recipes" in (p.get("content") or "")


res = {}
for status in ("scheduled", "published"):
    posts = [p for p in lire(status) if anna_fb(p) and (p.get("scheduledFor") or "") >= depuis]
    par = collections.defaultdict(list)
    for p in posts:
        par[p.get("scheduledFor", "")[:16]].append(p)
    print(f"\n== {status} : {len(posts)} publications Anna Facebook depuis {depuis}")
    doubles = []
    for slot in sorted(par):
        lst = sorted(par[slot], key=lambda p: p.get("createdAt") or "")
        video = sum(1 for p in lst if any((m.get("type") == "video") for m in (p.get("mediaItems") or [])))
        print(f"{slot}Z : {len(lst)} ({video} reel) | " + " ; ".join((p.get("title") or "")[:30] for p in lst))
        k = lst[0]
        print(f"GARDE {status} {slot} {k.get('_id') or k.get('id')} {json.dumps(k.get('title') or '', ensure_ascii=False)}")
        if len(lst) > 1:
            doubles += [{"id": p.get("_id") or p.get("id"), "slot": slot, "title": p.get("title"),
                         "createdAt": p.get("createdAt")} for p in lst[1:]]
    print(f"-> en trop (on garde la plus ancienne de chaque creneau) : {len(doubles)}")
    res[status] = doubles
os.makedirs("build", exist_ok=True)
json.dump(res, open("build/doublons.json", "w"), indent=1, ensure_ascii=False)
print("\nIDS_SCHEDULED_EN_TROP=" + ",".join(d["id"] for d in res.get("scheduled", [])))
print("IDS_PUBLISHED_EN_TROP=" + ",".join(d["id"] for d in res.get("published", [])))

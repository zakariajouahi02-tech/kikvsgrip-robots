#!/usr/bin/env python3
"""Remet au propre le texte des epingles Pinterest d'Anna Recipes deja envoyees a Zernio.

- Epingles programmees : le texte est remplace (PUT /posts/{id}), l'image, l'heure et le tableau restent.
- Epingles deja publiees : on essaie POST /posts/{id}/edit. Pinterest peut refuser (fonction en beta) :
  dans ce cas on le dit, sans rien casser.
Une epingle deja au bon texte n'est pas touchee.
DRY_RUN=true : montre l'avant / apres, ne change rien."""
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "maison"))
sys.path.append(os.path.join(ROOT, "recettes"))
import pinterest as PIN  # noqa: E402
from pin_texte import pin_texte  # noqa: E402

API = "https://zernio.com/api/v1"
headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}
dry = os.environ.get("DRY_RUN", "false").lower() == "true"
publiees = os.environ.get("PUBLIEES", "true").lower() == "true"
limite = int(os.environ.get("LIMITE", "0") or 0)  # 0 = toutes

with open(os.path.join(ROOT, "recettes", "config.json"), encoding="utf-8") as fh:
    cfg = json.load(fh)
acc = PIN.compte(headers, cfg)
if not acc:
    sys.exit("Compte Pinterest d'Anna introuvable dans Zernio.")
print(f"Compte Pinterest : {acc.get('username') or acc.get('displayName')}")


def lister(status):
    posts, offset = [], 0
    while True:
        r = requests.get(f"{API}/posts", headers=headers, timeout=60,
                         params={"status": status, "platform": "pinterest", "accountId": acc["_id"],
                                 "limit": 100, "offset": offset})
        if not r.ok:
            print(f"::warning::Liste {status} illisible ({r.status_code}) : {r.text[:200]}")
            return posts
        lot = r.json().get("posts", [])
        posts += lot
        if len(lot) < 100:
            return posts
        offset += 100


faits = rates = deja = 0
montre = 0
for status in (["scheduled", "published"] if publiees else ["scheduled"]):
    posts = lister(status)
    print(f"\n== {status} : {len(posts)} epingle(s)")
    for p in posts:
        pid = p.get("_id") or p.get("id")
        vieux = p.get("content") or ""
        neuf = pin_texte(vieux)
        if not neuf or neuf == vieux or len(vieux) <= 500 and "\n" not in vieux:
            deja += 1
            continue
        if limite and faits + rates >= limite:
            break
        if dry:
            if montre < 3:
                print(f"\n--- {p.get('scheduledFor')} ---\nAVANT ({len(vieux)}) : {vieux[:160]!r}...\nAPRES ({len(neuf)}) : {neuf}")
                montre += 1
            faits += 1
            continue
        if status == "scheduled":
            r = requests.put(f"{API}/posts/{pid}", headers=headers, json={"content": neuf}, timeout=60)
        else:
            r = requests.post(f"{API}/posts/{pid}/edit", headers=headers, timeout=60,
                              json={"platform": "pinterest", "content": neuf, "accountId": acc["_id"]})
        ok = r.status_code in (200, 201, 202, 204)
        if ok and status == "scheduled":
            g = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
            q = g.json().get("post", g.json()) if g.ok else {}
            ok = (q.get("content") or "") == neuf and q.get("status") == "scheduled" and any(
                (pl.get("platform") == "pinterest") for pl in q.get("platforms", []))
        print(f"{status} {p.get('scheduledFor')} : {'ok' if ok else f'PAS change ({r.status_code} {r.text[:160]})'}")
        faits += 1 if ok else 0
        rates += 0 if ok else 1

print(f"\nTextes refaits : {faits}  pas changes : {rates}  deja bons : {deja}"
      f"{'  (test, rien de change)' if dry else ''}")

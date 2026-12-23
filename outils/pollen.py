#!/usr/bin/env python3
"""Affiche le solde Pollinations (pollen gratuit et paye) et ce qui l'a consomme, par modele. Ne montre jamais la cle."""
import collections
import json
import os

import requests

h = {"Authorization": f"Bearer {os.environ['POLLINATIONS_TOKEN']}"}
for ep in ("account/balance", "account/profile"):
    r = requests.get(f"https://gen.pollinations.ai/{ep}", headers=h, timeout=60)
    body = r.text[:800]
    print(f"== {ep} : {r.status_code}\n{body}\n")
r = requests.get("https://gen.pollinations.ai/account/usage", headers=h, timeout=60)
print(f"== account/usage : {r.status_code}")
try:
    data = r.json()
    rows = data.get("usage") if isinstance(data, dict) else data
    rows = rows or []
    print("exemple de ligne :", json.dumps(rows[0])[:600] if rows else "(vide)")
    by = collections.defaultdict(float)
    n = collections.Counter()
    for row in rows:
        m = row.get("model") or row.get("model_name") or "?"
        day = str(row.get("timestamp") or row.get("created_at") or row.get("date") or "")[:10]
        cost = 0.0
        for k in ("cost_usd", "cost", "pollen", "price", "total_cost", "amount"):
            if isinstance(row.get(k), (int, float)):
                cost = float(row[k])
                break
        src = row.get("source") or row.get("balance_type") or row.get("meter_source") or row.get("tier") or ""
        by[(day, m, src)] += cost
        n[(day, m, src)] += 1
    for k in sorted(by, reverse=True)[:60]:
        print(f"{k[0]}  {k[1]:55s} {str(k[2]):12s} x{n[k]:4d}  {by[k]:.4f}")
except Exception as e:
    print(r.text[:1500], e)

# Prix des modeles d'image qui acceptent une image de reference (la liste des modeles ne coute rien).
r = requests.get("https://gen.pollinations.ai/image/models", headers=h, timeout=60)
print(f"\n== image/models : {r.status_code}")
try:
    for m in r.json():
        if not isinstance(m, dict):
            continue
        name = str(m.get("name"))
        if not any(k in name.lower() for k in ("mai-image", "kontext", "gpt", "flux.2", "klein", "nano", "seedream")):
            continue
        prix = {k: v for k, v in m.items() if any(w in k.lower() for w in ("price", "pric", "cost", "pollen", "tier", "paid"))}
        print(f"{name:55s} {json.dumps(prix)[:400]}")
except Exception as e:
    print(r.text[:1500], e)

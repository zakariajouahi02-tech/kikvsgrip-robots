#!/usr/bin/env python3
"""Verifie Pinterest dans Zernio : quels comptes sont branches, et quel compte et quels tableaux
les robots Anna Recipes et Cozy Home & Garden vont prendre. Ne publie rien. Ne montre jamais la cle."""
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "maison"))
import pinterest as PIN  # noqa: E402

API = "https://zernio.com/api/v1"
headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}

r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
r.raise_for_status()
pins = [a for a in r.json().get("accounts", []) if a.get("platform") == "pinterest"]
print(f"Comptes Pinterest branches dans Zernio : {len(pins)}")
for a in pins:
    print(f"  - {a.get('displayName')} (@{a.get('username')})")

for nom, chemin in (("Anna Recipes", "recettes/config.json"), ("Cozy Home & Garden", "maison/config.json")):
    with open(os.path.join(ROOT, chemin), encoding="utf-8") as fh:
        cfg = json.load(fh)
    PIN._cache.clear()
    print(f"\n== Robot {nom}")
    acc = PIN.compte(headers, cfg)
    if not acc:
        print("  -> pas de compte Pinterest trouve : Facebook seulement pour l'instant")
        continue
    print(f"  compte : {acc.get('displayName')} (@{acc.get('username')})")
    for kind, label in (("image", "photos"), ("video", "Reels")):
        board = PIN.tableau(headers, acc, cfg, kind)
        print(f"  {label} -> tableau id {board}")

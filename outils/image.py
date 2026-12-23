#!/usr/bin/env python3
"""
Fait une ou plusieurs images avec Pollinations (compte gratuit) et les garde dans apercu/images/.
Sert pour les photos de profil, les couvertures, etc. Rien n'est publie.

Variables : PROMPT, MODELES (separes par des virgules), NOMBRE (par modele), NOM, TAILLE (ex. 1024x1024)
"""
import os
import random
import sys
import time
from urllib.parse import quote

import requests

out_dir = os.path.join("apercu", "images")
os.makedirs(out_dir, exist_ok=True)
prompt = os.environ["PROMPT"].strip()
models = [m.strip() for m in os.environ.get("MODELES", "flux").split(",") if m.strip()]
n = int(os.environ.get("NOMBRE", "2"))
name = os.environ.get("NOM", "image").strip() or "image"
w, h = (int(x) for x in os.environ.get("TAILLE", "1024x1024").lower().split("x"))
token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
headers = {"User-Agent": "kikvsgrip-outils/1.0"}
if token:
    headers["Authorization"] = f"Bearer {token}"

made = 0
for m in models:
    for i in range(1, n + 1):
        q = (f"width={w}&height={h}&seed={random.randint(1, 10 ** 6)}&model={quote(m, safe='')}"
             "&nologo=true&private=true&enhance=false")
        url = f"https://gen.pollinations.ai/image/{quote(prompt, safe='')}?{q}"
        try:
            r = requests.get(url, headers=headers, timeout=180)
        except Exception as e:
            print(f"{m} #{i} : {e}")
            continue
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 15000:
            path = os.path.join(out_dir, f"{name}-{m.split('/')[-1]}-{i}.jpg")
            with open(path, "wb") as fh:
                fh.write(r.content)
            made += 1
            print(f"{m} #{i} : ok -> {path}")
        else:
            print(f"{m} #{i} : {r.status_code} {r.text[:200]}")
        time.sleep(5)
if not made:
    sys.exit("Aucune image.")

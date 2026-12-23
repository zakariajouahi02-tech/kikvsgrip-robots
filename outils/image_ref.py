#!/usr/bin/env python3
"""
Refait une image du depot avec l'IA (Pollinations, compte gratuit) en partant d'elle : meme dessin, autre rendu.
Sert pour essayer un style (ex. nos personnages en 3D). Les images vont dans apercu/images/. Rien n'est publie.

Variables : FICHIER (image du depot), PROMPT, MODELES (separes par des virgules, vide = tous les gratuits
qui acceptent une image), NOMBRE (par modele), NOM, TAILLE (ex. 1536x1024),
POLLINATIONS_TOKEN, ZERNIO_API_KEY (sert juste a mettre l'image de depart en ligne le temps du rendu).
"""
import os
import random
import sys
import time
from urllib.parse import quote

import requests

API = "https://zernio.com/api/v1"
out_dir = os.path.join("apercu", "images")
os.makedirs(out_dir, exist_ok=True)
src = os.environ["FICHIER"].strip()
prompt = os.environ["PROMPT"].strip()
n = int(os.environ.get("NOMBRE", "2") or 2)
name = os.environ.get("NOM", "ref").strip() or "ref"
w, h = (int(x) for x in (os.environ.get("TAILLE") or "1536x1024").lower().split("x"))
token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
headers = {"User-Agent": "kikvsgrip-outils/1.0"}
if token:
    headers["Authorization"] = f"Bearer {token}"


def host(path):
    key = os.environ.get("ZERNIO_API_KEY") or sys.exit("Il manque ZERNIO_API_KEY pour mettre l'image en ligne.")
    h_ = {"Authorization": f"Bearer {key}"}
    ctype = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    p = requests.post(f"{API}/media/presign", headers=h_, timeout=60,
                      json={"filename": f"ref-{int(time.time())}-{os.path.basename(path)}", "contentType": ctype,
                            "size": os.path.getsize(path)})
    p.raise_for_status()
    p = p.json()
    with open(path, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": ctype}, timeout=300).raise_for_status()
    return p["publicUrl"]


def edit_models():
    want = []
    try:
        r = requests.get("https://gen.pollinations.ai/image/models", headers=headers, timeout=60)
        for m in r.json() if r.ok else []:
            if not isinstance(m, dict):
                continue
            inputs = m.get("input_modalities") or m.get("inputModalities") or []
            paid = m.get("paid_only") or m.get("paidOnly") or m.get("tier") in ("paid", "seed")
            print(f"modele {m.get('name')} : entrees {inputs}{' (payant)' if paid else ''}")
            if "image" in inputs and not paid:
                want.append(m.get("name"))
    except Exception as e:
        print(f"liste des modeles indisponible : {e}")
    return want or ["klein", "gptimage", "kontext"]


# Un seul modele par defaut : le test du 12 dec. avec tous les modeles a vide le solde paye Pollinations.
models = [m.strip() for m in os.environ.get("MODELES", "").split(",") if m.strip()] or ["microsoft/mai-image-2.7"]
url_src = host(src)
print(f"image de depart en ligne : ok ({src})")
made = 0
for m in models:
    for i in range(1, n + 1):
        q = (f"width={w}&height={h}&seed={random.randint(1, 10 ** 6)}&model={quote(m, safe='')}"
             f"&nologo=true&private=true&enhance=false&image={quote(url_src, safe='')}")
        url = f"https://gen.pollinations.ai/image/{quote(prompt, safe='')}?{q}"
        try:
            r = requests.get(url, headers=headers, timeout=300)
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

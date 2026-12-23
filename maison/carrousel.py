#!/usr/bin/env python3
"""
Cozy Home & Garden : une publication carrousel (plusieurs photos), en deux etapes.

  python maison/carrousel.py faire  <nom>   fait les photos de maison/carrousels/<nom>.json et les range
                                             dans maison/carrousels/<nom>/ (a regarder avant de publier)
  python maison/carrousel.py publier <nom>  envoie ces photos a Zernio et programme la publication
                                             (QUAND="AAAA-MM-JJ HH:MM", heure de Montreal ; vide = tout de suite)

Variables : ZERNIO_API_KEY, POLLINATIONS_TOKEN
"""
import datetime
import json
import os
import sys

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import photos_maison as M  # noqa: E402


def load(nom):
    with open(os.path.join(HERE, "carrousels", f"{nom}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def faire(nom):
    spec = load(nom)
    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    out = os.path.join(HERE, "carrousels", nom)
    os.makedirs(out, exist_ok=True)
    for i, s in enumerate(spec["slides"], start=1):
        raw = os.path.join(out, f"brut-{i}.jpg")
        post = {"title": s["title"], "photo": s["photo"], "hook": s.get("hook")}
        prompt = M.photo_prompt(post, theme={"name": "christmas"})
        M.log(f"Photo {i} : {s['title']}")
        if not M.fetch_photo(prompt, raw, token):
            sys.exit(f"Photo {i} ratee : rien n'est sauve.")
        M.compose(raw, os.path.join(out, f"{i}.jpg"), post, watermark=not token)
        os.remove(raw)
    M.log(f"{len(spec['slides'])} photos dans maison/carrousels/{nom}/")


def publier(nom):
    spec = load(nom)
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}"}
    with open(M.CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    account = M.facebook_account(headers, cfg)
    imgs = [os.path.join(HERE, "carrousels", nom, f"{i}.jpg") for i in range(1, len(spec["slides"]) + 1)]
    missing = [p for p in imgs if not os.path.exists(p)]
    if missing:
        sys.exit(f"Photos manquantes ({len(missing)}) : lance d'abord l'etape faire.")
    urls = []
    for k, img in enumerate(imgs, start=1):
        p = requests.post(f"{M.API}/media/presign", headers=headers, timeout=60,
                          json={"filename": f"cozy-{nom}-{k}.jpg", "contentType": "image/jpeg",
                                "size": os.path.getsize(img)})
        p.raise_for_status()
        p = p.json()
        with open(img, "rb") as fh:
            requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
        urls.append(p["publicUrl"])
    text = spec["caption"]
    body = {"content": text, "title": spec["title"], "mediaItems": [{"type": "image", "url": u} for u in urls],
            "platforms": [{"platform": "facebook", "accountId": account["_id"], "customContent": text[:5000],
                           "platformSpecificData": {"isAiGenerated": True}}]}
    quand = (os.environ.get("QUAND") or "").strip()
    if quand:
        local = datetime.datetime.strptime(quand, "%Y-%m-%d %H:%M").replace(tzinfo=M.TZ)
        slot = local.astimezone(datetime.timezone.utc)
        body.update({"scheduledFor": slot.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"})
        M.log(f"Programme pour {quand} (heure de Montreal)")
    else:
        body["publishNow"] = True
    h = dict(headers)
    h["Idempotency-Key"] = f"cozy-carrousel-{nom}-{quand or 'now'}"
    r = requests.post(f"{M.API}/posts", headers=h, json=body, timeout=300)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        body["platforms"][0].pop("platformSpecificData", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{M.API}/posts", headers=h, json=body, timeout=300)
    M.log(f"Reponse Zernio : {r.status_code} {r.text[:300]}")
    if r.status_code not in (200, 201, 207):
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("faire", "publier"):
        sys.exit(__doc__)
    (faire if sys.argv[1] == "faire" else publier)(sys.argv[2])

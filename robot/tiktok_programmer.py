#!/usr/bin/env python3
"""
Programme des videos pretes (recettes/a-publier/<nom>.mp4 + .json) sur le TikTok @kik.vs.grip, via Zernio,
a l'heure de Toronto voulue. Meme principe que robot/youtube_programmer.py.

Texte : "tiktok_caption" du json (sinon "caption"). Etiquette IA TikTok selon "ai_label".
Variables : LISTE "nom@AAAA-MM-JJ HH:MM" separes par des ; / DRY_RUN / ZERNIO_API_KEY
Trace : state/tiktok_programmes.json (meme nom et meme heure = jamais programme deux fois).
"""
import datetime
import json
import os
import sys
import uuid
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import publish as P  # noqa: E402

API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
UTC = datetime.timezone.utc
STATE = os.path.join(ROOT, "state", "tiktok_programmes.json")


def couverture(base, meta):
    """Chaque video a une couverture : champ miniature du json, sinon <nom>.jpg a cote. Sans couverture, on ne programme pas."""
    for c in (meta.get("miniature") and os.path.join(ROOT, meta["miniature"]), base + ".jpg"):
        if c and os.path.exists(c):
            return c
    return None


def payload(meta, account_id, video_url, when, cover_url=None):
    cap = (meta.get("tiktok_caption") or meta["caption"])[:2000]
    return {
        "content": cap,
        "mediaItems": [{"type": "video", "url": video_url}],
        "platforms": [{"platform": "tiktok", "accountId": account_id, "customContent": cap,
                       # Zernio colle l'image en premiere image de la video et s'en sert comme couverture TikTok
                       **({"platformSpecificData": {"videoCoverImageUrl": cover_url}} if cover_url else {})}],
        "tiktokSettings": {
            "privacy_level": "PUBLIC_TO_EVERYONE", "allow_comment": True, "allow_duet": True, "allow_stitch": True,
            "content_preview_confirmed": True, "express_consent_given": True,
            "video_made_with_ai": bool(meta.get("ai_label", True)),
        },
        "scheduledFor": when.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timezone": "UTC",
    }


def main():
    items = [x.strip() for x in os.environ.get("LISTE", "").split(";") if x.strip()]
    if not items:
        sys.exit("LISTE est vide.")
    dry = os.environ.get("DRY_RUN", "true").lower() == "true"
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}"}
    acc = P.pick_accounts(headers, ["tiktok"], {"zernio_usernames": {"tiktok": "kik.vs.grip"}}).get("tiktok")
    if not acc:
        sys.exit("Compte TikTok kik.vs.grip introuvable ou a reconnecter dans Zernio.")
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    errors, n = [], 0
    now = datetime.datetime.now(UTC)
    for it in items:
        nom, _, quand = it.partition("@")
        nom, quand = nom.strip(), quand.strip()
        base = os.path.join(ROOT, "recettes", "a-publier", nom)
        with open(base + ".json", encoding="utf-8") as fh:
            meta = json.load(fh)
        when = datetime.datetime.strptime(quand, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
        if when <= now + datetime.timedelta(minutes=10):
            errors.append(f"{nom} : {quand} est trop proche ou passe.")
            continue
        cle = f"{nom}|{quand}"
        cov = couverture(base, meta)
        if not cov:
            errors.append(f"{nom} : pas de couverture (champ miniature ou {nom}.jpg). Rien n'est programme.")
            continue
        if cle in state and not str(state[cle].get("statut", "")).startswith("annul"):
            print(f"{nom} : deja programme pour {quand} ({state[cle].get('post_id')}).")
            continue
        if dry:
            print(f"--- DRY_RUN {nom} @ {quand} ({os.path.getsize(base + '.mp4') // 1024} Ko) couverture = {cov}")
            print(json.dumps(payload(meta, acc["_id"], "<adresse-video>", when, "<adresse-couverture>"), ensure_ascii=False)[:800])
            continue
        url = P.upload_video(headers, base + ".mp4", os.path.basename(nom) + ".mp4")
        h = dict(headers)
        import hashlib  # la cle change si la couverture change : un post annule puis refait n'est pas rejoue tel quel
        empreinte = hashlib.sha1(open(cov, "rb").read()).hexdigest()[:12]
        h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"tiktok-programmer:{cle}:{empreinte}"))
        from youtube_metadata import upload_image
        cover_url = upload_image(headers, cov)
        r = requests.post(f"{API}/posts", headers=h, json=payload(meta, acc["_id"], url, when, cover_url), timeout=900)
        print(nom, "->", r.status_code, r.text[:400])
        if r.status_code not in (200, 201, 207):
            errors.append(f"{nom} : Zernio refuse ({r.status_code}) {r.text[:300]}")
            continue
        post = r.json().get("post", {})
        state[cle] = {"post_id": post.get("_id") or post.get("id"), "statut": post.get("status"),
                      "programme_le": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
        n += 1
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=1, ensure_ascii=False)
    print(f"{n} video(s) programmee(s) sur TikTok.")
    for e in errors:
        print("ERREUR", e)
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()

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
from reliability import atomic_json, prepare_batch, confirmed_deleted, accepted_post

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
    planned = prepare_batch(ROOT, items, now, TZ,
                            lambda nom, quand, meta: f"{nom}|{quand}",
                            lambda meta, when: payload(meta, acc["_id"], "<video>", when),
                            state, "TikTok")
    for nom, quand, base, meta, when, cle, cov, old in planned:
        if old and (not old.get("post_id") or not confirmed_deleted(requests, API, headers, old["post_id"])):
            sys.exit(f"{nom}: ancienne publication non supprimee ou verification impossible. Rien envoye.")
    for nom, quand, base, meta, when, cle, cov, old in planned:
        if dry:
            print(f"DRY_RUN {nom} @ {quand}: media et compte verifies")
            continue
        try:
            url = P.upload_video(headers, base + ".mp4", os.path.basename(nom) + ".mp4")
            h = dict(headers)
            import hashlib
            with open(cov, "rb") as f:
                empreinte = hashlib.sha1(f.read()).hexdigest()[:12]
            suffix = f":cancelled:{old['post_id']}" if old else ""
            h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"tiktok-programmer:{cle}:{empreinte}{suffix}"))
            from youtube_metadata import upload_image
            cover_url = upload_image(headers, cov)
            r = requests.post(f"{API}/posts", headers=h, json=payload(meta, acc["_id"], url, when, cover_url), timeout=900)
            print(nom, "->", r.status_code)
            post, pid = accepted_post(r)
            state[cle] = {"post_id": pid, "statut": post.get("status"),
                          "programme_le": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "account_id": acc["_id"]}
            atomic_json(STATE, state)
            n += 1
        except (Exception, SystemExit) as exc:
            errors.append(f"{nom}: {type(exc).__name__}; verifier Zernio avant de relancer.")
            break
    print(f"{n} video(s) programmee(s) sur TikTok.")
    for e in errors:
        print("ERREUR", e)
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()

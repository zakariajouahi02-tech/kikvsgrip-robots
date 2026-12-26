#!/usr/bin/env python3
"""
Programme des videos pretes (recettes/a-publier/<nom>.mp4 + .json) sur la chaine YouTube Kik vs Grip,
via Zernio, a l'heure de Montreal voulue. YouTube les met en ligne tout seul a cette heure-la.

Chaque video part avec :
  - le titre "youtube_title" (sinon "title"), la description "description", les "tags" ;
  - Not made for kids (madeForKids false : sinon YouTube coupe les commentaires et les vues retombent) ;
  - l'etiquette contenu synthetique (voix faites par IA), categorie Film & Animation ;
  - le premier commentaire "epingle", ecrit par la chaine. YouTube ne laisse aucun robot epingler :
    Zak l'epingle a la main apres la mise en ligne.

Variables :
  LISTE     "nom@AAAA-MM-JJ HH:MM" separes par des ; (ex. "kik-flags-8-argentina@2026-12-13 13:00")
  CHAINE    nom du compte YouTube dans Zernio (kikvsgrip par defaut, vexoflagquiz pour VEXO Flag Quiz)
  DRY_RUN   true = verifie le compte et affiche ce qui partirait, sans rien envoyer
  ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

Garde la trace dans state/youtube_programmes.json (meme nom et meme heure = jamais programme deux fois).
"""
import datetime
import json
import os
import re
import sys
import time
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
STATE = os.path.join(ROOT, "state", "youtube_programmes.json")


# Zak ne veut aucun emoji dans ses titres YouTube : sans_emoji() les enleve avant l'envoi.
_EMO = "\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\uFE00-\uFE0F\u200D\u20E3\U000E0000-\U000E007F"


def sans_emoji(titre):
    """Titre sans emojis. Un emoji entre deux mots devient un « | »."""
    t = re.sub(r"(?<=\w)\s*(?:[%s]+\s*)+(?=\w)" % _EMO, " | ", titre)
    t = re.sub("[%s]+" % _EMO, "", t)
    return " ".join(t.split())


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def telegram(text):
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not tok or not chat:
        return
    for k in range(4):
        try:
            r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=60,
                              data={"chat_id": chat, "text": text, "disable_web_page_preview": "true"})
            if r.ok:
                return
        except requests.RequestException as e:
            print("Telegram : erreur reseau", type(e).__name__)
        time.sleep(3 * (k + 1))


def payload(meta, account_id, video_url, when):
    desc = meta.get("description") or meta.get("caption") or ""
    psd = {
        "title": sans_emoji(meta.get("youtube_title") or meta["title"])[:100],
        "visibility": "public",
        "categoryId": "1",
        "madeForKids": False,
        # Kik vs Grip (25 dec. 2026, choix de Zak) : animation clairement irreelle, on ne coche plus
        # l'etiquette IA sur YouTube, sauf si la fiche dit "youtube_ai_label": true.
        # Les autres chaines (ex. vexoflagquiz) gardent l'ancien comportement ("ai_label", coche par defaut).
        "containsSyntheticMedia": bool(meta.get(
            "youtube_ai_label",
            False if (os.environ.get("CHAINE") or "kikvsgrip").strip().lstrip("@") == "kikvsgrip"
            else meta.get("ai_label", True))),
    }
    if meta.get("epingle"):
        psd["firstComment"] = meta["epingle"]
    return {
        "content": desc,
        "mediaItems": [{"type": "video", "url": video_url}],
        "platforms": [{"platform": "youtube", "accountId": account_id, "customContent": desc[:5000],
                       "platformSpecificData": psd}],
        "tags": meta.get("tags", []),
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
    chaine = (os.environ.get("CHAINE") or "kikvsgrip").strip().lstrip("@")  # ex. vexoflagquiz
    acc = P.pick_accounts(headers, ["youtube"], {"zernio_usernames": {"youtube": chaine}}).get("youtube")
    if not acc:
        sys.exit(f"Compte YouTube {chaine} introuvable ou a reconnecter dans Zernio.")
    state = load(STATE, {})
    done, errors = [], []
    now = datetime.datetime.now(UTC)
    def cle_of(nom, quand, meta):
        return f"{nom}|{quand}" + (f"|v{meta['version']}" if meta.get("version") else "")
    planned = prepare_batch(ROOT, items, now, TZ, cle_of,
                            lambda meta, when: payload(meta, acc["_id"], "<video>", when),
                            state, "YouTube")
    # Verify all previous versions before uploading anything.
    for nom, quand, base, meta, when, cle, mini, old in planned:
        for k, v in state.items():
            if k.split("|")[:2] == [nom, quand]:
                if not v.get("post_id") or not confirmed_deleted(requests, API, headers, v["post_id"]):
                    sys.exit(f"{nom}: une ancienne version existe encore ou ne peut pas etre verifiee. Rien envoye.")
    for nom, quand, base, meta, when, cle, mini, old in planned:
        body = payload(meta, acc["_id"], "<adresse-video>", when)
        if dry:
            print(f"DRY_RUN {nom} @ {quand}: media et compte verifies")
            continue
        try:
            url = P.upload_video(headers, base + ".mp4", os.path.basename(nom) + ".mp4")
            body = payload(meta, acc["_id"], url, when)
            from youtube_metadata import upload_image
            body["mediaItems"][0]["thumbnail"] = upload_image(headers, mini)
            h = dict(headers)
            # Preserve the pre-existing key for retry compatibility; a confirmed
            # cancellation of the exact same version needs a new stable key.
            suffix = f":cancelled:{old['post_id']}" if old else ""
            h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"youtube-programmer:{cle}{suffix}"))
            r = requests.post(f"{API}/posts", headers=h, json=body, timeout=900)
            print(nom, "->", r.status_code)
            post, pid = accepted_post(r)
            state[cle] = {"post_id": pid, "titre": body["platforms"][0]["platformSpecificData"]["title"],
                          "programme_le": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "statut": post.get("status"),
                          "account_id": acc["_id"]}
            atomic_json(STATE, state)
            done.append(f"• {when.strftime('%H h %M').replace(' 00', '')} : {state[cle]['titre']}")
        except (Exception, SystemExit) as exc:
            errors.append(f"{nom}: {type(exc).__name__}; verifier Zernio avant de relancer.")
            break  # no additional side effects after an ambiguous failure
    if done:
        telegram("📅 YouTube programme par le robot (heure de Montreal) :\n" + "\n".join(done) +
                 "\n\nYouTube les met en ligne tout seul. Le robot ecrit aussi le premier commentaire ; "
                 "toi, epingle-le apres la mise en ligne (YouTube ne laisse aucun robot epingler).")
    for e in errors:
        print("ERREUR", e)
    if errors:
        telegram("⚠️ YouTube : pas programme\n" + "\n".join(errors))
        sys.exit(1)


if __name__ == "__main__":
    main()

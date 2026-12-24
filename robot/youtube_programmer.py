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
            print("Telegram :", e)
        time.sleep(3 * (k + 1))


def payload(meta, account_id, video_url, when):
    desc = meta.get("description") or meta.get("caption") or ""
    psd = {
        "title": sans_emoji(meta.get("youtube_title") or meta["title"])[:100],
        "visibility": "public",
        "categoryId": "1",
        "madeForKids": False,
        "containsSyntheticMedia": bool(meta.get("ai_label", True)),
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
    for it in items:
        nom, _, quand = it.partition("@")
        nom, quand = nom.strip(), quand.strip()
        base = os.path.join(ROOT, "recettes", "a-publier", nom)
        with open(base + ".json", encoding="utf-8") as fh:
            meta = json.load(fh)
        when = datetime.datetime.strptime(quand, "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
        if when <= now + datetime.timedelta(minutes=10):
            errors.append(f"{nom} : {quand} est trop proche ou passe (il faut au moins 10 minutes d'avance).")
            continue
        cle = f"{nom}|{quand}" + (f"|v{meta['version']}" if meta.get("version") else "")
        if cle in state:
            print(f"{nom} : deja programme pour {quand} ({state[cle].get('post_id')}).")
            continue
        mini = next((c for c in (meta.get("miniature") and os.path.join(ROOT, meta["miniature"]), base + ".jpg")
                     if c and os.path.exists(c)), None)
        if not mini:  # regle : chaque video a une miniature
            errors.append(f"{nom} : pas de miniature (champ miniature ou {nom}.jpg). Rien n'est programme.")
            continue
        body = payload(meta, acc["_id"], "<adresse-video>", when)
        if dry:
            print(f"miniature = {mini}")
            print(f"--- DRY_RUN {nom} ({os.path.getsize(base + '.mp4') // 1024} Ko)")
            print(json.dumps(body, indent=1, ensure_ascii=False)[:3000])
            continue
        url = P.upload_video(headers, base + ".mp4", nom + ".mp4")
        body = payload(meta, acc["_id"], url, when)
        from youtube_metadata import upload_image
        body["mediaItems"][0]["thumbnail"] = upload_image(headers, mini)
        h = dict(headers)
        h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"youtube-programmer:{cle}"))
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=900)
        print(nom, "->", r.status_code, r.text[:1500])
        if r.status_code not in (200, 201, 207):
            errors.append(f"{nom} : Zernio refuse ({r.status_code}) {r.text[:300]}")
            continue
        post = r.json().get("post", {})
        pid = post.get("_id") or post.get("id")
        state[cle] = {"post_id": pid, "titre": body["platforms"][0]["platformSpecificData"]["title"],
                      "programme_le": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "statut": post.get("status")}
        done.append(f"• {when.strftime('%H h %M').replace(' 00', '')} : {state[cle]['titre']}")
    if not dry:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=1, ensure_ascii=False)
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

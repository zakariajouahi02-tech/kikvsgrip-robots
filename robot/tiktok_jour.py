#!/usr/bin/env python3
"""
TikTok du jour : chaque matin vers 10 h 07 (heure de Montreal), 1 episode de tirs au but Kik vs Grip
(Etats americains par defaut, reglage "tiktok_tournee" dans config.json) arrive sur Telegram avec sa
description a copier-coller : c'est le rappel, Zak le publie tout de suite a la main (le compte TikTok
marche mieux comme ca). Le soir, la video d'infos (serie Flags in Flag) a son propre rappel (robot/rappels.py).

Les episodes TikTok ont leur propre historique (state/tiktok.json) pour ne jamais se repeter.

Usage dans le workflow :
  python robot/tiktok_jour.py --verifier [--forcer]      -> imprime n=1 (a faire) ou n=0
  python robot/tiktok_jour.py --envoyer build/tt1 --numero 1
"""
import argparse
import datetime
import json
import os
import sys
import time
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import notify  # noqa: E402

STATE = os.path.join(ROOT, "state", "tiktok.json")
TZ = ZoneInfo("America/Toronto")
PAR_JOUR = 1
HEURE_ENVOI = (10, 0)  # pas avant 10 h, heure de Montreal
HEURES = ["10 h"]
TAGS = "#kikvsgrip #soccer #football #animation #fyp"


def load():
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    return {"published": []}


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def tg(method, token, **kw):
    """Appel Telegram avec 4 essais (la connexion coupe parfois)."""
    last = None
    for attempt in range(4):
        try:
            if "files" in kw:
                for f in kw["files"].values():
                    f[1].seek(0)
            r = requests.post(f"https://api.telegram.org/bot{token}/{method}", timeout=300, **kw)
            if r.ok:
                return r
            last = f"{r.status_code} {r.text[:200]}"
        except requests.RequestException as e:
            last = str(e)[:200]
        print(f"Telegram {method}, essai {attempt + 1} : {last}")
        time.sleep(10 * (attempt + 1))
    sys.exit(f"Telegram {method} impossible : {last}")


def today():
    return datetime.datetime.now(TZ).strftime("%Y-%m-%d")


def sent_today(st):
    n = 0
    for e in st.get("published", []):
        try:
            t = datetime.datetime.strptime(e["date"], "%Y-%m-%d %H:%M").replace(tzinfo=datetime.timezone.utc)
        except (KeyError, ValueError):
            continue
        n += t.astimezone(TZ).strftime("%Y-%m-%d") == today()
    return n


def verifier(force):
    st = load()
    now = datetime.datetime.now(TZ)
    if force:
        print(f"n={PAR_JOUR}")
    elif (now.hour, now.minute) < HEURE_ENVOI or st.get("dernier_jour") == today():
        print("n=0")
    else:
        print(f"n={max(0, PAR_JOUR - sent_today(st))}")


def envoyer(build, numero):
    with open(os.path.join(build, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    video = os.path.join(build, "episode.mp4")
    tags = TAGS
    if meta.get("tournee") == "usa":
        tags += " #usa"
    if meta.get("hashtag_lieu") and meta["hashtag_lieu"] not in tags.split():
        tags += " " + meta["hashtag_lieu"]
    desc = f"{meta['title']} {meta.get('cta', '')} {tags}".replace("  ", " ").strip()
    numero = min(PAR_JOUR, sent_today(load()) + 1)  # reprend ou il s'etait arrete
    heure = HEURES[(numero - 1) % len(HEURES)]

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = notify.find_chat_id(token) if token else None
    if not chat:
        sys.exit("Telegram pas configure.")
    with open(video, "rb") as fh:
        tg("sendVideo", token,
           data={"chat_id": chat, "supports_streaming": "true",
                 "caption": "\U0001F3AC TikTok du matin (tirs au but) : publie-le maintenant. "
                            "La description arrive juste en dessous."},
           files={"video": (f"TikTok {numero} - Kik vs Grip.mp4", fh, "video/mp4")})
    print("Video envoyee")
    tg("sendMessage", token, json={"chat_id": chat, "text": desc})
    print("Description envoyee")

    st = load()
    st.setdefault("published", []).append({
        "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "signature": meta["signature"], "title": meta["title"], "description": desc})
    if numero >= PAR_JOUR:
        st["dernier_jour"] = today()
    save(st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--forcer", action="store_true")
    ap.add_argument("--envoyer")
    ap.add_argument("--numero", type=int, default=1)
    a = ap.parse_args()
    if a.verifier:
        verifier(a.forcer)
    elif a.envoyer:
        envoyer(a.envoyer, a.numero)


if __name__ == "__main__":
    main()

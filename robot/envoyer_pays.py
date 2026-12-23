#!/usr/bin/env python3
"""Envoie sur Telegram un episode Kik deja fabrique (video + description TikTok + titre YouTube).
Utilise par le workflow « Kik vs Grip - pays a la demande sur Telegram ».
Usage : python robot/envoyer_pays.py build/p1 --numero 1 --total 5
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import notify  # noqa: E402
from tiktok_jour import TAGS, tg  # noqa: E402
from youtube_jour import youtube_title  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--numero", type=int, default=1)
    ap.add_argument("--total", type=int, default=1)
    a = ap.parse_args()
    with open(os.path.join(a.build, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    tags = TAGS
    if meta.get("tournee") == "usa":
        tags += " #usa"
    if meta.get("hashtag_lieu") and meta["hashtag_lieu"] not in tags.split():
        tags += " " + meta["hashtag_lieu"]
    desc = f"{meta['title']} {meta.get('cta', '')} {tags}".replace("  ", " ").strip()
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = notify.find_chat_id(token) if token else None
    if not chat:
        sys.exit("Telegram pas configure.")
    name = meta.get("places", "")
    with open(os.path.join(a.build, "episode.mp4"), "rb") as fh:
        tg("sendVideo", token,
           data={"chat_id": chat, "supports_streaming": "true",
                 "caption": f"\U0001F30D Pays demande {a.numero}/{a.total} : {name}. "
                            f"Description TikTok puis titre YouTube juste en dessous."},
           files={"video": (f"Kik - {name}.mp4", fh, "video/mp4")})
    tg("sendMessage", token, json={"chat_id": chat, "text": desc})
    tg("sendMessage", token, json={"chat_id": chat, "text": youtube_title(meta["title"])})
    print(f"Envoye : {name}")


if __name__ == "__main__":
    main()

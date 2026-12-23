#!/usr/bin/env python3
"""Envoie sur Telegram une video prete de recettes/a-publier/<nom> pour publication a la main
(YouTube et TikTok) : la video avec le rappel, puis la description TikTok, le titre YouTube,
la description YouTube et les tags, chacun dans son message pour copier-coller facilement.
Usage : python robot/envoyer_video.py <nom>
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import notify  # noqa: E402
from tiktok_jour import tg  # noqa: E402


def main():
    nom = sys.argv[1]
    base = os.path.join(ROOT, "recettes", "a-publier", nom)
    with open(base + ".json", encoding="utf-8") as fh:
        meta = json.load(fh)
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = notify.find_chat_id(token) if token else None
    if not chat:
        sys.exit("Telegram pas configure.")
    with open(base + ".mp4", "rb") as fh:
        tg("sendVideo", token, data={"chat_id": chat, "supports_streaming": "true",
                                     "caption": meta.get("rappel", meta["title"])[:1024]},
           files={"video": (f"{nom}.mp4", fh, "video/mp4")})
    if meta.get("canal") == "facebook":
        msgs = ["Facebook (titre du Reel) :\n" + meta["title"],
                "Facebook (description) :\n" + meta["caption"]]
        for m in msgs:
            tg("sendMessage", token, json={"chat_id": chat, "text": m})
        print("Envoye sur Telegram :", nom)
        return
    msgs = [
        "TikTok (description) :\n" + meta["caption"],
        "YouTube (titre) :\n" + meta.get("youtube_title", meta["title"]),
        "YouTube (description) :\n" + meta["description"],
        "YouTube (tags) :\n" + ", ".join(meta.get("tags", [])),
    ]
    for m in msgs:
        tg("sendMessage", token, json={"chat_id": chat, "text": m})
    print("Envoye sur Telegram :", nom)


if __name__ == "__main__":
    main()

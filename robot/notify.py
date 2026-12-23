#!/usr/bin/env python3
"""
Envoie un message Telegram apres chaque passage du robot Kik vs Grip.

Variables d'environnement :
  TELEGRAM_BOT_TOKEN  jeton du bot donne par @BotFather (secret GitHub)
  TELEGRAM_CHAT_ID    optionnel. Sinon, le robot trouve la conversation tout seul
                      (il faut avoir envoye /start au bot) et la garde dans state/telegram.json
  JOB_STATUS          success, failure ou cancelled (fourni par GitHub Actions)
  DRY_RUN             true si c'etait un test sans publication
  PROJECT_DISPLAY     nom affiche (defaut : Kik vs Grip)
  ITEM_LABEL          ce qui est publie (defaut : nouvel épisode)

Ce script ne fait jamais echouer le robot : au pire, il affiche un avertissement.

Usage : python robot/notify.py build
"""
import json
import os
import sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAT_FILE = os.path.join(ROOT, "state", "telegram.json")
NAMES = {"tiktok": "TikTok", "youtube": "YouTube", "facebook": "Facebook"}


def warn(msg):
    print(f"::warning::{msg}")


def find_chat_id(token):
    if os.environ.get("TELEGRAM_CHAT_ID"):
        return os.environ["TELEGRAM_CHAT_ID"].strip()
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, encoding="utf-8") as fh:
            saved = json.load(fh).get("chat_id")
        if saved:
            return str(saved)
    # Cherche la derniere personne qui a ecrit au bot en prive
    r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=30)
    if not r.ok:
        warn(f"Telegram refuse le jeton ({r.status_code}). Verifie le secret TELEGRAM_BOT_TOKEN.")
        return None
    chat_id = None
    for upd in r.json().get("result", []):
        msg = upd.get("message") or upd.get("edited_message") or {}
        chat = msg.get("chat", {})
        if chat.get("type") == "private":
            chat_id = chat.get("id")
    if chat_id is None:
        warn("Aucune conversation trouvee. Ouvre ton bot dans Telegram et envoie-lui /start.")
        return None
    os.makedirs(os.path.dirname(CHAT_FILE), exist_ok=True)
    with open(CHAT_FILE, "w", encoding="utf-8") as fh:
        json.dump({"chat_id": chat_id}, fh, indent=2)
    print(f"Conversation Telegram trouvee et gardee dans state/telegram.json")
    return str(chat_id)


def build_message(build):
    name = os.environ.get("PROJECT_DISPLAY") or "Kik vs Grip"
    item = os.environ.get("ITEM_LABEL") or "nouvel épisode"
    status = os.environ.get("JOB_STATUS", "success")
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"
    run_url = "{}/{}/actions/runs/{}".format(
        os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
        os.environ.get("GITHUB_REPOSITORY", ""),
        os.environ.get("GITHUB_RUN_ID", ""))

    result = {}
    path = os.path.join(build, "result.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            result = json.load(fh)
    meta = {}
    mpath = os.path.join(build, "meta.json")
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as fh:
            meta = json.load(fh)
    extra = []
    if meta.get("keyword"):
        extra.append(f"🔑 Mot-clé : {meta['keyword']}")
    if "remaining" in meta:
        extra.append(f"📋 Mots-clés encore en attente : {meta['remaining']}")
        if meta["remaining"] < 5:
            extra.append("⚠️ Il en reste peu : ajoute des mots-clés dans le fichier Excel.")

    if status != "success" or result.get("error"):
        lines = [f"❌ {name} : le robot a planté"]
        if result.get("error"):
            lines.append(f"Raison : {result['error']}")
        lines.append(f"Détails : {run_url}")
        return "\n".join(lines + extra)

    if dry:
        accounts = ", ".join(result.get("accounts", [])) or "aucun"
        lines = [f"🧪 Test du robot {name} : tout marche, rien n'a été publié.", f"Comptes trouvés : {accounts}"]
        if result.get("story_planned"):
            lines.append("📖 Chaque Reel partira aussi en Story Facebook.")
        return "\n".join(lines + extra)

    if result.get("scheduled_for"):
        lines = [f"🗓️ {name} : {item} programmé pour le {result['scheduled_for']}"]
        if result.get("title"):
            lines.append(f"« {result['title']} »")
        if result.get("story"):
            lines.append(f"📖 Story Facebook : {result['story']}")
        for f in result.get("failed", []):
            lines.append(f"⚠️ {f}")
        return "\n".join(lines + extra)

    lines = [f"✅ {name} : {item} en ligne"]
    if result.get("title"):
        lines.append(f"« {result['title']} »")
    for p in ("tiktok", "youtube", "facebook"):
        if result.get("urls", {}).get(p):
            lines.append(f"{NAMES[p]} : {result['urls'][p]}")
    if result.get("story"):
        lines.append(f"📖 Story Facebook : {result['story']}")
    for f in result.get("failed", []):
        lines.append(f"⚠️ {f}")
    if result.get("still_publishing"):
        lines.append("⏳ Une plateforme publie encore, vérifie dans Zernio.")
    return "\n".join(lines + extra)


def send_test_video(token, chat_id, build):
    """En test (rien de publie), envoie aussi la video pour la regarder sur le telephone."""
    if os.environ.get("DRY_RUN", "false").lower() != "true" or os.environ.get("JOB_STATUS", "success") != "success":
        return
    video = os.path.join(build, "episode.mp4")
    if not os.path.exists(video) or os.path.getsize(video) > 49 * 1024 * 1024:
        return
    with open(video, "rb") as fh:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendVideo", timeout=300,
                          data={"chat_id": chat_id, "supports_streaming": "true",
                                "caption": "🎬 Vidéo test, pas publiée."},
                          files={"video": ("video-test.mp4", fh, "video/mp4")})
    if r.ok:
        print("Video test envoyee sur Telegram.")
    else:
        warn(f"Telegram n'a pas pris la video : {r.status_code} {r.text[:300]}")


def main():
    build = sys.argv[1] if len(sys.argv) > 1 else "build"
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Pas de secret TELEGRAM_BOT_TOKEN : pas de notification.")
        return
    try:
        chat_id = find_chat_id(token)
        if not chat_id:
            return
        text = build_message(build)
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=30,
                          json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True})
        if r.ok:
            print("Notification Telegram envoyee.")
        else:
            warn(f"Telegram n'a pas pris le message : {r.status_code} {r.text[:300]}")
        send_test_video(token, chat_id, build)
    except Exception as e:  # la notification ne doit jamais casser le robot
        warn(f"Notification Telegram impossible : {e}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Rappels Telegram des videos a publier a la main (YouTube et TikTok).

Chaque fichier recettes/a-publier/<nom>.json peut contenir :
  "rappels": [{"a": "AAAA-MM-JJ HH:MM", "plateforme": "YouTube"}, {"a": "...", "plateforme": "TikTok"}]
(heure de Montreal). A l'heure dite, la video arrive sur Telegram avec « C'est l'heure » et les textes
de la plateforme : titre, description et tags pour YouTube, description pour TikTok.
Un rappel manque depuis plus de 90 minutes est saute. Chaque rappel part une seule fois (state/rappels.json).
"""
import datetime
import glob
import json
import os
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import notify  # noqa: E402
from tiktok_jour import tg  # noqa: E402

TZ = ZoneInfo("America/Toronto")
STATE = os.path.join(ROOT, "state", "rappels.json")
RATTRAPAGE = datetime.timedelta(hours=8)  # GitHub saute souvent des passages : on rattrape jusqu'a 8 h


def main():
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"envoyes": []}
    now = datetime.datetime.now(TZ)
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = notify.find_chat_id(token) if token else None
    fait = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "recettes", "a-publier", "*.json"))):
        nom = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as fh:
            meta = json.load(fh)
        for r in meta.get("rappels", []):
            key = f"{nom}|{r['a']}|{r['plateforme']}" + (f"|{r['fichier']}" if r.get("fichier") else "")
            when = datetime.datetime.strptime(r["a"], "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
            if key in st["envoyes"] or now < when or now - when > RATTRAPAGE:
                continue
            if not chat:
                sys.exit("Telegram pas configure.")
            pf = r["plateforme"]
            video = os.path.join(ROOT, "recettes", "a-publier", r.get("fichier") or nom + ".mp4")
            titre = r.get("titre") or meta["title"]
            cap = f"⏰ C'est l'heure : publie « {titre} » sur {pf}. Les textes arrivent juste en dessous."
            if pf.lower() == "youtube":
                cap += " Audience : Not made for kids."
            if meta.get("ai_label"):
                cap += " Voix faites par IA : active l'etiquette IA."
            with open(video, "rb") as fh:
                tg("sendVideo", token, data={"chat_id": chat, "supports_streaming": "true", "caption": cap[:1024]},
                   files={"video": (os.path.basename(video), fh, "video/mp4")})
            cov = r.get("couverture")
            if cov and os.path.exists(os.path.join(ROOT, "recettes", "a-publier", cov)):
                with open(os.path.join(ROOT, "recettes", "a-publier", cov), "rb") as fh:
                    tg("sendPhoto", token, data={"chat_id": chat, "caption": "🖼️ Couverture : au moment de publier, touche "
                       "« Modifier la couverture », puis « Telecharger » et choisis cette image."},
                       files={"photo": (os.path.basename(cov), fh, "image/jpeg")})
            if pf.lower() == "youtube":
                msgs = [meta.get("youtube_title", meta["title"]), meta["description"], ", ".join(meta.get("tags", []))]
            else:
                msgs = [r.get("texte") or meta["caption"]]
            if meta.get("epingle"):
                msgs.append("📌 Commentaire a epingler, puis reponds a chaque commentaire dans la premiere heure :\n"
                            + meta["epingle"])
            for m in msgs:
                tg("sendMessage", token, json={"chat_id": chat, "text": m})
            st["envoyes"].append(key)
            fait += 1
            print("Rappel envoye :", key)
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)
    print(f"{fait} rappel(s) envoye(s) (heure de Montreal : {now:%Y-%m-%d %H:%M})")


if __name__ == "__main__":
    main()

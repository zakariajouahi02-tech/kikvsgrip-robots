#!/usr/bin/env python3
"""
YouTube du jour : 2 Shorts Kik vs Grip par jour, chacun a l'heure du soir du fuseau de son Etat
(19 h 07 pour l'Est et le Centre, 22 h 07 pour l'Ouest, heure de Montreal). A chaque creneau, la video
arrive sur Telegram avec son titre et sa description a copier-coller : c'est aussi le rappel de publier.
Zak publie a la main dans l'app YouTube.

Reglages dans robot/config.json :
  youtube_creneaux            heures locales des videos, ex. ["19:07", "22:07"]
  youtube_tournees            usa (Etat americain) ou monde (pays) pour chaque creneau, dans le meme ordre
  youtube_zones               est ou ouest pour chaque creneau : l'Etat est choisi dans ce fuseau
  youtube_tirs                nombre de tirs de la video de chaque creneau (ex. 11 = 33 s, 5 = 17 s)
  youtube_rattrapage_heures   combien d'heures apres le creneau on envoie encore (GitHub est souvent en retard)

Les episodes YouTube ont leur propre historique (state/youtube.json) pour ne pas se repeter.

Usage dans le workflow :
  python robot/youtube_jour.py --verifier [--forcer]
      -> imprime n=0, ou n=1 avec numero=, total=, tournee=, creneau=
  python robot/youtube_jour.py --envoyer build/yt --numero 2 --total 4 --creneau "2026-12-09 12:07"
"""
import argparse
import datetime
import json
import os
import sys
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import notify  # noqa: E402
from tiktok_jour import tg  # noqa: E402  (appel Telegram avec 4 essais)

STATE = os.path.join(ROOT, "state", "youtube.json")
CONFIG = os.path.join(ROOT, "robot", "config.json")
TZ = ZoneInfo("America/Toronto")
UTC = datetime.timezone.utc


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=2, ensure_ascii=False)


def reglages():
    cfg = load(CONFIG, {})
    times = cfg.get("youtube_creneaux", ["08:07", "12:07", "16:07", "20:07"])
    tours = cfg.get("youtube_tournees", ["usa", "monde", "usa", "monde"]) or ["monde"]
    catch = float(cfg.get("youtube_rattrapage_heures", 3))
    return times, tours, catch, cfg.get("youtube_zones", []), cfg.get("youtube_tirs", [])


def slots(now, times):
    """Creneaux d'hier et d'aujourd'hui (heure locale), du plus ancien au plus recent."""
    out = []
    for d in (-1, 0):
        day = (now + datetime.timedelta(days=d)).date()
        for i, t in enumerate(times):
            h, m = (int(x) for x in t.split(":"))
            out.append((datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=TZ), i))
    return sorted(out)


def verifier(force):
    st = load(STATE, {"published": [], "envoyes": []})
    times, tours, catch, zones, tirs = reglages()
    now = datetime.datetime.now(TZ)
    sent = set(st.get("envoyes", []))
    past = [(t, i) for (t, i) in slots(now, times) if t <= now]
    due = [(t, i) for (t, i) in past if now - t <= datetime.timedelta(hours=catch)
           and t.strftime("%Y-%m-%d %H:%M") not in sent]
    if due:
        t, i = due[-1]  # seulement le plus recent : un creneau rate depuis longtemps est saute
    elif force and past:
        t, i = past[-1]
    else:
        print("n=0")
        print(f"Rien a faire (heure de Montreal : {now:%H:%M})", file=sys.stderr)
        return
    print("n=1")
    print(f"numero={i + 1}")
    print(f"total={len(times)}")
    print(f"tournee={tours[i % len(tours)]}")
    print(f"zone={zones[i] if i < len(zones) else ''}")
    print(f"tirs={tirs[i] if i < len(tirs) else ''}")
    print(f"creneau={t:%Y-%m-%d %H:%M}")


def youtube_title(title):
    title = title.strip()
    if "#shorts" not in title.lower() and len(title) + 8 <= 100:
        title += " #shorts"
    return title[:100]


def envoyer(build, numero, total, creneau):
    with open(os.path.join(build, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    video = os.path.join(build, "episode.mp4")
    title = youtube_title(meta["title"])
    desc = meta.get("description") or meta["title"]
    tags = ", ".join(dict.fromkeys(t.strip() for t in meta.get("tags", []) if t.strip()))[:480]
    heure = creneau[-5:].replace(":", " h ")

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = notify.find_chat_id(token) if token else None
    if not chat:
        sys.exit("Telegram pas configure.")
    with open(video, "rb") as fh:
        tg("sendVideo", token,
           data={"chat_id": chat, "supports_streaming": "true",
                 "caption": f"▶️ Rappel YouTube {numero}/{total} ({heure}) : publie ce Short maintenant "
                            f"dans l'app YouTube. Le titre, la description et les tags arrivent juste en dessous. "
                            f"Dans Attributes, AI use : No (Kik est dessine en code, pas fait par IA). "
                            f"Audience : laisse Not made for kids (reglage de ta chaine)."},
           files={"video": (f"YouTube {numero} - Kik vs Grip.mp4", fh, "video/mp4")})
    print("Video envoyee")
    tg("sendMessage", token, json={"chat_id": chat, "text": title})
    tg("sendMessage", token, json={"chat_id": chat, "text": desc})
    if tags:
        tg("sendMessage", token, json={"chat_id": chat, "text": tags})
    print("Titre, description et tags envoyes")

    st = load(STATE, {"published": [], "envoyes": []})
    st.setdefault("published", []).append({
        "date": datetime.datetime.now(UTC).strftime("%Y-%m-%d %H:%M"),
        "creneau": creneau, "signature": meta["signature"], "title": meta["title"],
        "tournee": meta.get("tournee", "monde")})
    st["envoyes"] = (st.get("envoyes", []) + [creneau])[-200:]
    save(st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--forcer", action="store_true")
    ap.add_argument("--envoyer")
    ap.add_argument("--numero", type=int, default=1)
    ap.add_argument("--total", type=int, default=4)
    ap.add_argument("--creneau", default="")
    a = ap.parse_args()
    if a.verifier:
        verifier(a.forcer)
    elif a.envoyer:
        creneau = a.creneau or datetime.datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
        envoyer(a.envoyer, a.numero, a.total, creneau)


if __name__ == "__main__":
    main()

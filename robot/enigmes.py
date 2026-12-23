#!/usr/bin/env python3
"""Kik vs Grip : une photo-enigme par episode de drapeaux sur la page Facebook (via Zernio).

Les images sont dans recettes/a-publier/enigmes/<nom>.jpg, l'ordre et le nom du lieu dans liste.json.
Chaque image pas encore programmee prend le prochain jour libre a HEURE (heure de Montreal), une par jour.
Tout est programme d'avance dans Zernio : si GitHub saute un passage, rien ne manque.
DRY_RUN=true : montre ce qui serait fait, ne programme rien. Ne montre jamais les cles."""
import datetime
import json
import os
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(ROOT, "recettes", "a-publier", "enigmes")
STATE = os.path.join(ROOT, "state", "enigmes.json")
API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
HEURE = 11
PAGE = ("kikvsgrip", "kik vs grip")

dry = os.environ.get("DRY_RUN", "false").lower() == "true"
headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}


def texte(lieu):
    return (f"\U0001F50D How many flags are hiding in the flag of {lieu}?\n"
            "Look closely, then drop your answer in the comments \U0001F447\n"
            "Kik and Grip found them all in the video. Can you beat them?\n\n"
            "Follow Kik vs Grip for a new flag hunt every day \U0001F30D\n"
            "#flagquiz #geography #flags #kikvsgrip")


def page_facebook():
    r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
    r.raise_for_status()
    for a in r.json().get("accounts", []):
        noms = ((a.get("username") or "").lower(), (a.get("displayName") or "").lower())
        if a.get("platform") == "facebook" and any(p in noms for p in PAGE):
            if str(a.get("_id")) != "6b144cc25fed0ee10bdd3acc":  # page Kik verifiee, sinon on arrete
                raise SystemExit("Page Facebook Kik vs Grip : identifiant Zernio inattendu. Rien n'est publie.")
            return a
    raise SystemExit("Page Facebook Kik vs Grip introuvable dans Zernio")


def programmer(acc, chemin, nom, lieu, quand):
    size = os.path.getsize(chemin)
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": f"kik-enigme-{nom}.jpg", "contentType": "image/jpeg", "size": size})
    p.raise_for_status()
    p = p.json()
    with open(chemin, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
    t = texte(lieu)
    body = {"content": t, "title": f"Flag hunt: {lieu}",
            "mediaItems": [{"type": "image", "url": p["publicUrl"]}],
            "platforms": [{"platform": "facebook", "accountId": acc["_id"], "customContent": t,
                           "platformSpecificData": {"isAiGenerated": True}}],
            "scheduledFor": quand.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "timezone": "UTC"}
    h = dict(headers)
    h["Idempotency-Key"] = f"kik-enigme-{nom}"
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        body["platforms"][0].pop("platformSpecificData", None)
        h["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code} {r.text[:300]}")
    post = r.json().get("post", {})
    return post.get("_id") or post.get("id")


def telegram(msg):
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if tok and chat and not dry:
        requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", timeout=30,
                      json={"chat_id": chat, "text": msg})


def main():
    with open(os.path.join(DOSSIER, "liste.json"), encoding="utf-8") as fh:
        liste = json.load(fh)
    st = {"programmes": {}}
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            st = json.load(fh)
    prog = st.setdefault("programmes", {})

    maintenant = datetime.datetime.now(TZ)
    jours = [datetime.date.fromisoformat(v["jour"]) for v in prog.values()]
    jour = max(jours) + datetime.timedelta(days=1) if jours else maintenant.date()
    if jour <= maintenant.date():
        jour = maintenant.date()
        if maintenant.hour >= HEURE - 1:
            jour += datetime.timedelta(days=1)

    acc = None
    faits = []
    for it in liste:
        nom, lieu = it["nom"], it["lieu"]
        chemin = os.path.join(DOSSIER, f"{nom}.jpg")
        if nom in prog or not os.path.exists(chemin):
            continue
        quand = datetime.datetime(jour.year, jour.month, jour.day, HEURE, 0, tzinfo=TZ)
        if dry:
            print(f"[test] {quand:%Y-%m-%d %H:%M} : enigme {lieu}")
        else:
            acc = acc or page_facebook()
            pid = programmer(acc, chemin, nom, lieu, quand)
            prog[nom] = {"jour": jour.isoformat(), "lieu": lieu, "zernio_post_id": pid}
            print(f"{quand:%Y-%m-%d %H:%M} : enigme {lieu} programmee")
        faits.append(f"• {quand:%d/%m} à {HEURE} h : {lieu}")
        jour += datetime.timedelta(days=1)

    if not dry:
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(st, fh, indent=2, ensure_ascii=False)
    if faits:
        telegram("🔍 Kik vs Grip : photos-énigmes programmées sur Facebook\n" + "\n".join(faits))
    print(f"\n{len(faits)} enigme(s) {'a programmer (test)' if dry else 'programmee(s)'}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Kik vs Grip : photos-quiz sur la page Facebook (via Zernio), a des heures donnees.

Images et textes : recettes/a-publier/photos-quiz/<nom>.jpg et liste.json.
CRENEAUX : liste "AAAA-MM-JJ HH:MM" (heure de Toronto) separee par des points-virgules, une image par creneau,
dans l'ordre de liste.json, en sautant les images deja programmees (state/photos_quiz.json).
DRY_RUN=true : montre ce qui serait fait, ne programme rien. Ne montre jamais les cles."""
import datetime
import json
import os
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(ROOT, "recettes", "a-publier", "photos-quiz")
STATE = os.path.join(ROOT, "state", "photos_quiz.json")
API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
PAGE = ("kikvsgrip", "kik vs grip")

dry = os.environ.get("DRY_RUN", "true").lower() == "true"
headers = {"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"}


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


def programmer(acc, chemin, nom, texte, quand):
    size = os.path.getsize(chemin)
    p = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": f"kik-photoquiz-{nom}.jpg", "contentType": "image/jpeg", "size": size})
    p.raise_for_status()
    p = p.json()
    with open(chemin, "rb") as fh:
        requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
    body = {"content": texte, "title": "Flag quiz: find the odd one out",
            "mediaItems": [{"type": "image", "url": p["publicUrl"]}],
            "platforms": [{"platform": "facebook", "accountId": acc["_id"], "customContent": texte}],
            "scheduledFor": quand.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "timezone": "UTC"}
    h = dict(headers)
    h["Idempotency-Key"] = f"kik-photoquiz-{nom}-{quand:%Y%m%d%H%M}"
    r = requests.post(f"{API}/posts", headers=h, json=body, timeout=300)
    if r.status_code not in (200, 201, 207):
        raise RuntimeError(f"Zernio {r.status_code} {r.text[:300]}")
    post = r.json().get("post", {})
    return post.get("_id") or post.get("id")


def main():
    with open(os.path.join(DOSSIER, "liste.json"), encoding="utf-8") as fh:
        liste = json.load(fh)
    st = {"programmes": {}}
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as fh:
            st = json.load(fh)
    prog = st.setdefault("programmes", {})
    creneaux = [datetime.datetime.strptime(c.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
                for c in os.environ.get("CRENEAUX", "").split(";") if c.strip()]
    maintenant = datetime.datetime.now(TZ)
    if any(c <= maintenant + datetime.timedelta(minutes=10) for c in creneaux):
        raise SystemExit("Un creneau est dans le passe ou dans moins de 10 minutes. Rien n'est programme.")
    if len(set(creneaux)) != len(creneaux):
        raise SystemExit("Deux creneaux identiques. Rien n'est programme.")
    restantes = [it for it in liste if it["nom"] not in prog and os.path.exists(os.path.join(DOSSIER, it["nom"] + ".jpg"))]
    acc, faits = None, 0
    for it, quand in zip(restantes, creneaux):
        if dry:
            print(f"[test] {quand:%Y-%m-%d %H:%M} : {it['nom']} ({it['question']})")
            continue
        acc = acc or page_facebook()
        pid = programmer(acc, os.path.join(DOSSIER, it["nom"] + ".jpg"), it["nom"], it["texte"], quand)
        prog[it["nom"]] = {"quand": quand.strftime("%Y-%m-%d %H:%M"), "post_id": pid, "statut": "scheduled"}
        with open(STATE, "w", encoding="utf-8") as fh:
            json.dump(st, fh, ensure_ascii=False, indent=1)
        faits += 1
        print(f"{quand:%Y-%m-%d %H:%M} : {it['nom']} -> {pid}")
    print(f"{'DRY_RUN, rien envoye' if dry else str(faits) + ' photo(s) programmee(s)'} ; {len(restantes)} image(s) pas encore programmee(s) au depart, {len(creneaux)} creneau(x).")


if __name__ == "__main__":
    main()

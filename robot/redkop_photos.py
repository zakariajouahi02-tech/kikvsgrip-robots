#!/usr/bin/env python3
"""Red Kop Daily : programme les photos « CAN YOU FIND 3 COUNTRIES? » (recettes/a-publier/redkop-lettres/).
LISTE = "lettres-01@2026-12-26 10:00;lettres-02@..." (heure de Toronto). DRY_RUN=true : rien n'est envoye.
Les reponses (liste.json) ne sont jamais dans le texte du post."""
import datetime, json, os, sys
from zoneinfo import ZoneInfo
import requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(ROOT, "recettes", "a-publier", "redkop-lettres")
API = "https://zernio.com/api/v1"; TZ = ZoneInfo("America/Toronto")
dry = os.environ.get("DRY_RUN", "true").lower() == "true"
H = {"Authorization": "Bearer " + os.environ["ZERNIO_API_KEY"]}
TEXTE = ("\U0001F50D Can you find the 3 hidden countries?\n"
         "Letters can be shared between countries. Most people only find 2 \U0001F440\n"
         "Drop all 3 in the comments \U0001F447\n\n#geography #quiz #countries #brainteaser")


def compte():
    for a in requests.get(API + "/accounts", headers=H, timeout=60).json().get("accounts", []):
        noms = (str(a.get("username")).lower(), str(a.get("displayName")).lower())
        if a.get("platform") == "facebook" and ("liverpool.redkopdaily" in noms or "red kop daily" in noms):
            return a
    sys.exit("Page Red Kop Daily introuvable dans Zernio")


def main():
    items = []
    now = datetime.datetime.now(TZ)
    for part in filter(None, (x.strip() for x in os.environ.get("LISTE", "").split(";"))):
        nom, quand = part.split("@")
        t = datetime.datetime.strptime(quand.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
        f = os.path.join(DOSSIER, nom.strip() + ".jpg")
        if not os.path.exists(f):
            sys.exit(f"{nom}: image absente. Rien n'est envoye.")
        if t < now + datetime.timedelta(minutes=10):
            sys.exit(f"{nom}: creneau passe ou trop proche. Rien n'est envoye.")
        items.append((nom.strip(), f, t))
    acc = compte()
    for nom, f, t in items:
        if dry:
            print(f"[test] {nom} -> Red Kop Daily {t:%a %d %b %H:%M}")
            continue
        p = requests.post(API + "/media/presign", headers=H, timeout=60,
                          json={"filename": f"redkop-{nom}.jpg", "contentType": "image/jpeg", "size": os.path.getsize(f)})
        p.raise_for_status(); p = p.json()
        with open(f, "rb") as fh:
            requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": "image/jpeg"}, timeout=300).raise_for_status()
        body = {"content": TEXTE, "title": "Can you find 3 countries?",
                "mediaItems": [{"type": "image", "url": p["publicUrl"]}],
                "platforms": [{"platform": "facebook", "accountId": acc["_id"], "customContent": TEXTE}],
                "scheduledFor": t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}
        h = dict(H); import hashlib; h["Idempotency-Key"] = f"redkop-{nom}-{t:%Y%m%d%H%M}-" + hashlib.md5(open(f, "rb").read()).hexdigest()[:8]
        r = requests.post(API + "/posts", headers=h, json=body, timeout=300)
        if r.status_code not in (200, 201, 207):
            sys.exit(f"{nom}: Zernio {r.status_code} {r.text[:300]}")
        post = r.json().get("post", {})
        print(f"PROGRAMME {nom} {t:%a %d %b %H:%M} post {post.get('_id') or post.get('id')}")


main()

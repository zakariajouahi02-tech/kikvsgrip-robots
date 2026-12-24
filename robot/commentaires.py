#!/usr/bin/env python3
"""
Lit les commentaires des episodes Kik vs Grip sur Facebook (via Zernio) pour faire tourner la boucle
« commente ton pays » :
  - chaque pays nomme dans un commentaire va dans state/demandes.json ; le prochain episode commence
    par le pays le plus demande, avec « YOU ASKED FOR ... ! » a l'ecran ;
  - si "repondre" est active : la page repond au commentaire ;
  - si "premier_commentaire" est active : la page pose une question sous chaque nouvel episode publie.

Reglages dans robot/config.json, bloc "commentaires" : {"lire": true, "repondre": false,
"premier_commentaire": false, "jours": 7}. Ne fait jamais echouer le robot.

Usage : python robot/commentaires.py
"""
import datetime
import json
import os
import re
import sys
import unicodedata
import uuid

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "robot"))
import kikgrip as kg  # noqa: E402
import publish as P  # noqa: E402

HISTORY = os.path.join(ROOT, "state", "history.json")
DEMANDES = os.path.join(ROOT, "state", "demandes.json")
SEEN = os.path.join(ROOT, "state", "commentaires.json")
API = "https://zernio.com/api/v1"
UTC = datetime.timezone.utc

FIRST_COMMENT = ("Which country should Kik visit next? \U0001F30D Comment it below: "
                 "the most asked one gets its own episode! \U0001F447")
REPLY = "Great pick! Kik is packing his bags for {name} ✈️⚽ Stay tuned!"
FIRST_COMMENT_USA = ("Which state should Kik visit next? \U0001F1FA\U0001F1F8 Comment it below: "
                     "the most asked one gets its own episode! \U0001F447")


def first_comment(entry):
    """Episode de la tournee des Etats americains : on demande un Etat, sinon un pays."""
    th = str(entry.get("signature", "")).split(":")[0].strip('"')
    return FIRST_COMMENT_USA if kg.THEMES.get(th, {}).get("etat_usa") else FIRST_COMMENT

# Autres facons d'ecrire un pays (anglais, francais, arabe)
ALIASES = {
    "usa": ["usa", "america", "united states", "etats unis", "etats-unis", "amerique"],
    "england": ["england", "uk", "united kingdom", "britain", "angleterre"],
    "uae": ["uae", "emirates", "dubai", "emirats", "الامارات", "الإمارات"],
    "south_korea": ["korea", "south korea", "coree", "coree du sud"],
    "ivory_coast": ["ivory coast", "cote d ivoire", "cote divoire"],
    "morocco": ["morocco", "maroc", "المغرب"],
    "algeria": ["algeria", "algerie", "الجزائر"],
    "tunisia": ["tunisia", "tunisie", "تونس"],
    "egypt": ["egypt", "egypte", "مصر"],
    "germany": ["germany", "allemagne", "deutschland"],
    "spain": ["spain", "espagne", "espana"],
    "italy": ["italy", "italie", "italia"],
    "brazil": ["brazil", "bresil", "brasil"],
    "mexico": ["mexico", "mexique"],
    "switzerland": ["switzerland", "suisse"],
    "belgium": ["belgium", "belgique"],
    "netherlands": ["netherlands", "holland", "pays bas"],
    "cameroon": ["cameroon", "cameroun"],
    "senegal": ["senegal"],
    "norway": ["norway", "norvege"],
    "sweden": ["sweden", "suede"],
    "denmark": ["denmark", "danemark"],
    "japan": ["japan", "japon"],
    "canada": ["canada", "quebec"],
    "australia": ["australia", "australie"],
}


def norm(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return " " + re.sub(r"[^\w؀-ۿ]+", " ", text).strip() + " "


def country_names():
    names = {}
    for key, t in kg.THEMES.items():
        if key == "moon":
            continue
        for n in [key.replace("_", " "), t.get("name", ""), t.get("label", "")] + ALIASES.get(key, []):
            n = norm(n).strip()
            if len(n) >= 2:
                names[n] = key
    return sorted(names.items(), key=lambda kv: -len(kv[0]))  # noms longs d'abord


def find_country(text, names):
    t = norm(text)
    for n, key in names:
        if f" {n} " in t:
            return key
    return None


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def comment_list(data):
    for k in ("comments", "data", "items"):
        if isinstance(data.get(k), list):
            return data[k]
    return []


def walk(comments):
    for c in comments:
        yield c
        yield from walk(c.get("replies") or [])


def main():
    if os.environ.get("DRY_RUN", "false").lower() == "true":
        print("DRY_RUN: aucune ecriture ni reponse.")
        return
    cfg = load(P.CONFIG, {})
    opts = {"lire": True, "repondre": False, "premier_commentaire": False, "jours": 7}
    opts.update(cfg.get("commentaires", {}))
    key = os.environ.get("ZERNIO_API_KEY")
    if not opts["lire"] or not key:
        print("Lecture des commentaires desactivee ou cle absente.")
        return
    headers = {"Authorization": f"Bearer {key}"}
    acc = P.pick_accounts(headers, ["facebook"], cfg).get("facebook")
    if not acc:
        print("Pas de compte Facebook dans Zernio.")
        return
    page_id = acc["_id"]
    names = country_names()
    hist = load(HISTORY, {"published": []})
    seen = load(SEEN, {"vus": [], "premiers": []})
    dem = load(DEMANDES, {"en_attente": [], "faits": []})
    demand_ids = {(x.get("platform"), str(x.get("comment_id"))) for x in dem["en_attente"] + dem["faits"] if isinstance(x, dict)}
    since = datetime.datetime.now(UTC) - datetime.timedelta(days=int(opts["jours"]))
    shown_shape = False
    new_req = replies = firsts = 0

    for e in hist["published"]:
        pid = e.get("zernio_post_id")
        when = e.get("scheduled_for") or (e.get("date", "").replace(" ", "T") + ":00Z")
        try:
            t = datetime.datetime.strptime(when[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        except ValueError:
            continue
        if not pid or t < since or t > datetime.datetime.now(UTC):
            continue  # trop vieux, ou pas encore publie

        if opts["premier_commentaire"] and pid not in seen["premiers"]:
            h = dict(headers)
            h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"kikvsgrip:first:{pid}"))
            r = requests.post(f"{API}/inbox/comments/{pid}", headers=h, timeout=60,
                              json={"accountId": page_id, "message": first_comment(e)})
            print(f"Premier commentaire : HTTP {r.status_code}")
            if r.ok:
                seen["premiers"].append(pid)
                firsts += 1

        r = requests.get(f"{API}/inbox/comments/{pid}", headers=headers, timeout=60, params={"accountId": page_id})
        if not r.ok:
            print(f"Commentaires illisibles : HTTP {r.status_code}")
            continue
        comments = list(walk(comment_list(r.json())))
        if comments and not shown_shape:
            print("Champs commentaire :", sorted(comments[0].keys()))  # jamais de nom ni de texte : depot public
            shown_shape = True
        for c in comments:
            cid = c.get("commentId") or c.get("id")
            frm = c.get("from") or {}
            text = c.get("message") or c.get("text") or c.get("content") or ""
            if not cid or cid in seen["vus"]:
                continue
            seen["vus"].append(cid)
            if str(frm.get("id")) in (str(acc.get("platformUserId")), str(cfg.get("facebook_page_id"))) \
                    or text.strip() in (FIRST_COMMENT, FIRST_COMMENT_USA) or text.startswith("Great pick! Kik"):
                continue  # c'est la page elle-meme
            country = find_country(text, names)
            if not country or country in set(cfg.get("pays_exclus", [])):
                continue  # pas de pays, ou un pays qu'on ne fera jamais (raisons politiques)
            if ("facebook", str(cid)) not in demand_ids:
                dem["en_attente"].append({"pays": country, "platform": "facebook", "comment_id": cid,
                                          "post_id": pid, "date": datetime.datetime.now(UTC).strftime("%Y-%m-%d %H:%M")})
                demand_ids.add(("facebook", str(cid)))
                new_req += 1
            print(f"Demande : {country}")
            if opts["repondre"] and c.get("canReply", True):
                h = dict(headers)
                h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"kikvsgrip:reply:{cid}"))
                name = kg.THEMES[country].get("label") or kg.THEMES[country]["name"].title()
                rr = requests.post(f"{API}/inbox/comments/{pid}", headers=h, timeout=60,
                                   json={"accountId": page_id, "commentId": cid, "message": REPLY.format(name=name)})
                print(f"  reponse : {rr.status_code}")
                replies += rr.ok

    seen["vus"] = seen["vus"][-3000:]
    save(SEEN, seen)
    save(DEMANDES, dem)
    print(f"Nouvelles demandes : {new_req}, reponses : {replies}, premiers commentaires : {firsts}. "
          f"En attente : {len(dem['en_attente'])}")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # ne casse jamais la publication
        print(f"::warning::Commentaires : {ex}")

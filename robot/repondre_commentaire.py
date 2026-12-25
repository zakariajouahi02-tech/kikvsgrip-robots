#!/usr/bin/env python3
"""
Lit une publication Facebook (via Zernio) et ses commentaires, puis, si MESSAGE est rempli,
repond a UN commentaire precis au nom de la page.

Variables :
  PAGE       nom de la page dans Zernio (ex. "Anna Recipes")
  POST_ID    id Zernio de la publication
  CHERCHE    un bout du texte du commentaire auquel repondre (ex. "make it into a bar")
  MESSAGE    texte de la reponse. Vide = lecture seulement, rien n'est publie.
  RACINE     1 avec CHERCHE vide : MESSAGE devient un commentaire de la page sous la publication
             (a epingler ensuite a la main : Zernio ne sait pas epingler sur Facebook).

Securite : repond seulement si exactement un commentaire contient CHERCHE et que la page n'y a
pas deja repondu (FORCER=1 : repondre quand meme, pour une nouvelle question dans le meme fil).
"""
import json
import os
import sys
import uuid

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "robot"))
import publish as P  # noqa: E402

API = "https://zernio.com/api/v1"


def comment_list(data):
    for k in ("comments", "data", "items"):
        if isinstance(data.get(k), list):
            return data[k]
    return []


def walk(comments, parent=None):
    for c in comments:
        yield c, parent
        yield from walk(c.get("replies") or [], c)


def text_of(c):
    return c.get("message") or c.get("text") or c.get("content") or ""


def main():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    page = os.environ.get("PAGE") or "Anna Recipes"
    pid = os.environ["POST_ID"].strip()
    cherche = (os.environ.get("CHERCHE") or "").strip().lower()
    message = (os.environ.get("MESSAGE") or "").strip()
    headers = {"Authorization": f"Bearer {key}"}

    plat = (os.environ.get("PLATEFORME") or "facebook").strip().lower()   # facebook (defaut), youtube ou tiktok
    acc = P.pick_accounts(headers, [plat], {"zernio_usernames": {plat: page}}).get(plat)
    if not acc:
        sys.exit(f"Page {page} introuvable dans Zernio.")
    print(f"Page : {acc.get('displayName') or acc.get('username')}")

    r = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
    if r.ok:
        post = r.json().get("post", r.json())
        print("Publication :", post.get("status"), post.get("publishedAt") or post.get("scheduledFor"))
        print("----- TEXTE DE LA PUBLICATION -----")
        print(post.get("content", "")[:3000])
        print("-----------------------------------")
    else:
        print(f"Publication illisible : {r.status_code} {r.text[:300]}")

    r = requests.get(f"{API}/inbox/comments/{pid}", headers=headers, timeout=60, params={"accountId": acc["_id"]})
    if not r.ok:
        sys.exit(f"Commentaires illisibles : {r.status_code} {r.text[:300]}")
    tous = list(walk(comment_list(r.json())))
    page_ids = {str(acc.get("platformUserId")), str(acc.get("_id"))}
    for c, parent in tous:
        # Pas de nom d'auteur dans les journaux (depot public). Texte court pour retrouver le bon commentaire.
        print(f"- {'  (reponse) ' if parent else ''}{text_of(c)[:80]}  [id {c.get('commentId') or c.get('id')}]")

    if not cherche:
        if message and os.environ.get("RACINE") == "1":  # commentaire de la page sur la publication elle-meme
            deja = [c for c, par in tous if par is None and str((c.get("from") or {}).get("id")) in page_ids
                    and text_of(c).strip() == message]
            if deja:
                print("Ce commentaire de la page existe deja. Rien n'est publie.")
                return
            h = dict(headers)
            h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"racine:{pid}:{message}"))
            rr = requests.post(f"{API}/inbox/comments/{pid}", headers=h, timeout=60,
                               json={"accountId": acc["_id"], "message": message})
            print(f"Commentaire de la page : {rr.status_code} {rr.text[:300]}")
            if not rr.ok:
                sys.exit(1)
        return
    cibles = [(c, p) for c, p in tous if p is None and cherche in text_of(c).lower()]
    if len(cibles) != 1:
        sys.exit(f"{len(cibles)} commentaire(s) contiennent « {cherche} » : il en faut exactement 1. Rien n'est publie.")
    c, _ = cibles[0]
    cid = c.get("commentId") or c.get("id")
    deja = [x for x in (c.get("replies") or []) if str((x.get("from") or {}).get("id")) in page_ids]
    if deja and os.environ.get("FORCER") != "1":
        print("La page a deja repondu a ce commentaire. Rien n'est publie.")
        return
    if not message:
        print(f"Commentaire trouve ({cid}). MESSAGE vide : lecture seulement.")
        return
    h = dict(headers)
    h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"reply:{pid}:{cid}:{message}"))
    rr = requests.post(f"{API}/inbox/comments/{pid}", headers=h, timeout=60,
                       json={"accountId": acc["_id"], "commentId": cid, "message": message})
    print(f"Reponse : {rr.status_code} {rr.text[:300]}")
    if not rr.ok:
        sys.exit(1)


if __name__ == "__main__":
    main()

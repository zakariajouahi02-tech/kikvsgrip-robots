#!/usr/bin/env python3
"""
Repond tout seul aux commentaires de la chaine YouTube Kik vs Grip (via Zernio, API v2), dans la voix de
Kik et Grip, et envoie sur Telegram ceux qui ont besoin de Zak.

Ce que le robot fait, pour les videos des derniers JOURS jours (toutes, meme celles publiees a la main) :
  - « Poland » (la blague de la communaute)            -> reponse drole sur la Pologne
  - un pays ou un Etat nomme                            -> « Noted! <nom> is on Kik's list 📝 » (et la demande
                                                           va dans state/demandes.json pour un prochain episode)
  - Messi                                               -> reponse sur Messi
  - un compliment court (nice, love, 🔥, 😂...)         -> merci de Kik et Grip
  - tout le reste (question, critique, long texte, lien) -> PAS de reponse : envoye a Zak sur Telegram.
Jamais deux reponses au meme commentaire, jamais de reponse a la chaine elle-meme, au plus MAX_REPONSES
par passage. Epingler : impossible pour un robot sur YouTube (Zak le fait a la main).

Variables : ZERNIO_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, DRY_RUN (true = rien n'est publie),
JOURS (defaut 7), MAX_REPONSES (defaut 15, quota commun), MAX_PAR_PLATEFORME (defaut 25),
PAUSE_MIN / PAUSE_MAX (secondes au hasard entre deux reponses, defaut 30 a 90).
"""
import datetime
import hashlib
import json
import os
import random
import re
import sys
import time
import uuid

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "robot"))
import kikgrip as kg  # noqa: E402
import publish as P  # noqa: E402
from commentaires import country_names, find_country, norm  # noqa: E402
from youtube_programmer import telegram  # noqa: E402
from reliability import atomic_json

API = "https://zernio.com/api/v1"
PLATEFORME = os.environ.get("PLATEFORME") or "youtube"
COMPTES = {"youtube": "kikvsgrip", "tiktok": "kik.vs.grip", "facebook": "Kik.vs.grip"}

DEMANDES = os.path.join(ROOT, "state", "demandes.json")
UTC = datetime.timezone.utc

POLAND = ["Kik checked twice... no Poland in this one 😂🇵🇱", "Poland is everywhere, even when it's not 😂🇵🇱",
          "Grip says: still not Poland 😂🇵🇱", "Kik is starting to see Poland in every flag too 😂🇵🇱"]
NOTED = ["Noted! {x} is on Kik's list 📝", "{x}? Kik is writing it down 📝⚽", "Good one! {x} goes on the list 👀",
         "Grip added {x} to the list 🧤📝", "{x}, nice pick! Kik saved it 📝", "Ooh, {x}! That one could be tricky 👀",
         "{x} is going on the board 📋⚽", "Kik loves that idea: {x} 🌍", "{x}? Grip is curious too 🧤👀",
         "{x}? Challenge accepted 💪⚽"]
# Un pays nomme sans rien demander : la personne donne son pays ou sa reponse. On relance, sans jamais
# affirmer un resultat (le robot ne sait pas qui survit) ni donner la bonne reponse.
SURVIE = ["Team {x}! Did your flag survive? 👀", "{x} in the house! 🙌 Did it make it to the end?",
          "{x}! Which rule would knock it out? 😏", "Kik is cheering for {x} ⚽ What rule should we try next?",
          "Respect for {x} 💪 Safe or gone?", "Grip is watching {x} very closely 🧤👀",
          "{x} is here! Who else is on Team {x}? 🙋", "Big love to {x} ❤️ Who else is from there?",
          "{x}! How many rules can it survive? 🤔", "Okay {x}, let's see how far you go 🔥"]
DEVINE = ["{x}? Answer locked in 🔒 Who agrees?", "{x}! How sure are you, 1 to 10? 😏", "Kik said {x} too... is that a good sign? 😂⚽",
          "{x}, interesting pick 👀 Who has a different answer?", "Grip saw your answer: {x} 🧤 He's not saying a word 🤐",
          "{x}? Bold! How fast did you get it? ⏱️", "We have a vote for {x} 🗳️ Anyone else?", "{x}! What gave it away? 🔍",
          "Team {x}, noted 📝 Final answer?", "{x}... Kik is sweating 😅 Final answer?"]
SCORE = ["Nice score! 🎯 Which one was the hardest?", "Not bad at all 😏 Kik got less than that ⚽😂", "Score saved! 📝 Can your friends beat it?",
         "Grip respects that score 🧤👏 Which flag got you?", "Solid! 💪 Ready for a harder one?"]
SUITE = ["More is coming! 🔥 Which rule do you want?", "Kik is already on it ⚽ Any country you want to see?", "Next one is harder 😏 Are you ready?"]
MESSI = ["Messi's flag, Kik's favorite 🐐🇦🇷", "Kik says Messi is the GOAT 🐐⚽", "Grip still can't stop Messi 🧤🐐"]
FOUND = ["You found it! 🔍✅", "Sharp eyes! 👀✅", "Yes! That one was hiding in there 🔍",
         "Kik approves this find 🔍⚽", "Nailed it! 🎯", "Grip is impressed... a little 😏🧤",
         "Yes! Not many people spot that one 👀", "Detective mode: ON 🔍✅", "Boom, found! 💥🔍"]
THANKS = ["Thanks for watching! ⚽", "Glad you liked it! 🙌", "Kik and Grip say thanks! ⚽🧤",
          "Thank you! More flags coming soon 🔍", "Appreciate you! 🙏⚽", "Kik is blushing right now ⚽😊",
          "Grip pretends he doesn't care, but he does 🧤😄", "That made our day! 🌍", "You're the best! ⚽🧤"]
# Appel a s'abonner : environ une reponse sur trois, jamais deux fois la meme phrase de suite sous une video.
CTA = {
    "youtube": ["Subscribe for more! 🔔", "Subscribe so you don't miss the next rule 👀",
                "New challenge every day, subscribe! ⚽🧤", "Subscribe for Part 2! 🔥"],
    "facebook": ["Follow for more flag challenges! 🌍", "Follow so you don't miss the next rule 👀",
                 "New challenge every day, follow Kik & Grip ⚽🧤", "Follow for Part 2! 🔥",
                 "Follow, tomorrow's rule is even harder 😏"],
    # TikTok : on fait passer l'audience vers YouTube (lien non cliquable : on dit quoi chercher)
    "tiktok": ["Full version on YouTube: search Kik vs Grip 🔍", "Follow for more flag challenges! 🌍",
               "All the rules in one video on YouTube, search Kik vs Grip 🔍", "Follow so you don't miss the next rule 👀",
               "The full tournament is on YouTube: Kik vs Grip ⚽🧤", "Follow for Part 2! 🔥"],
}
CTA_DEMANDE = {"youtube": "Subscribe so you don't miss it 👀", "tiktok": "Follow so you don't miss it 👀",
               "facebook": "Follow so you don't miss it 👀"}
POSITIF = re.compile(r"\b(nice|love|loved|cool|great|amazing|awesome|best|funny|lol|lmao|good|wow|cute|fun|epic|"
                     r"genius|smart|beautiful|perfect|goat|fire|insane)\b|[😂🤣🔥❤😍👏💯👍🥰😆]", re.I)
NEGATIF = re.compile(r"\b(wrong|fake|bad|boring|hate|stupid|dumb|ai slop|slop|worst|cringe|dislike|incorrect|"
                     r"mistake|error|not true|actually|official|that'?s not|that not|isn'?t|not the|not a)\b", re.I)


DEMANDE = re.compile(r"\b(where('?s| is| are)|what about|how about|you forgot|forgot|missing|do|add|make|try|include|please|pls|plz|next|want|part)\b", re.I)
NOTE = re.compile(r"\b\d{1,2}\s*(/|out of|of)\s*\d{1,2}\b|\b(i got|got|my score)\s+(all|\d{1,2})\b|\ball correct\b", re.I)
PLUS = re.compile(r"\b(part\s*\d+|next (one|part|video|episode)|more (please|pls|videos?)|another one|do more)\b", re.I)
MERCI_AUTRES = re.compile(r"\b(gracias|genial|buen[oa]?s?|me gusta|me encanta|obrigad[oa]|legal|merci|bravo|super|danke|toll|salamat|"
                          r"ganda|galing|thanks?|thank you|thx|ty|haha+|hehe+|jaja+|kkk+|omg|so true|interesting|respect)\b", re.I)
INSULTE = re.compile(r"\b(fuck\w*|shit\w*|bitch\w*|idiot\w*|trash|garbage|sucks?|kill\w*|nazi\w*|war|racist\w*|clown|loser|ugly|"
                     r"mierda|puta|puto|merde|pute|genocide|terroris\w*|occup\w*|free \w+)\b", re.I)


def genre_video(titre):
    """survie (If your flag has, Last One Standing), devine (Scratch, Cube, Quiz, Real or Fake) ou cache."""
    t = (titre or "").lower()
    if re.search(r"hidden in|hidden flags|hiding", t):
        return "cache"
    if re.search(r"scratch|cube|guess|quiz|real or fake|odd one|banned or allowed", t) and "disappear" not in t:
        return "devine"
    return "survie"


def load(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def save(path, data):
    atomic_json(path, data)


def pick(options, cid, decalage=0):
    """Toujours la meme formule pour le meme commentaire, mais elles tournent d'un commentaire a l'autre."""
    return options[(int(hashlib.md5(cid.encode()).hexdigest(), 16) + decalage) % len(options)]


def hache(cid, sel):
    return int(hashlib.md5(f"{sel}:{cid}".encode()).hexdigest(), 16)


def episodes():
    """(debut du titre YouTube, mots caches) de chaque video prete : pour savoir si un pays nomme sous une
    video est une bonne reponse (un drapeau cache dedans) ou une demande pour un prochain episode."""
    out = []
    d = os.path.join(ROOT, "recettes", "a-publier")
    for f in sorted(os.listdir(d)):
        if f.endswith(".json"):
            try:
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    m = json.load(fh)
            except (OSError, ValueError):
                continue
            tags = {str(x).lower() for x in m.get("tags", []) + m.get("caches", [])}
            for t, n in ((m.get("youtube_title") or m.get("title") or "", 28), (m.get("caption") or "", 60)):
                t = t.replace("#shorts", "").strip().lower()
                if t:
                    out.append((t[:n], tags))
    return out


def hidden_for(post_text, eps, names):
    """(cles des drapeaux caches, cle du sujet) de la video : le sujet est le pays/Etat du titre."""
    low = (post_text or "").lower()
    for needle, tags in sorted(eps, key=lambda e: -len(e[0])):
        if needle and needle in low:
            keys = {k for k in (find_country(x, names) for x in tags) if k}
            mm = re.search(r"hidden in (?:the flag of )?([^.!?\n]{2,40}?)(?:'s)? flag", low[:120])
            subj = find_country(mm.group(1), names) if mm else None
            if "messi" in low[:80]:
                subj = "argentina"
            return keys - {subj}, subj
    return set(), None


def flag_names(text):
    """Pays ecrits en emoji drapeau (🇵🇰 -> Pakistan)."""
    try:
        import pycountry
    except ImportError:
        return []
    out = []
    for a, b in re.findall(r"([\U0001F1E6-\U0001F1FF])([\U0001F1E6-\U0001F1FF])", text or ""):
        code = chr(ord(a) - 0x1F1E6 + 65) + chr(ord(b) - 0x1F1E6 + 65)
        c = pycountry.countries.get(alpha_2=code)
        if c:
            n = getattr(c, "common_name", None) or c.name.split(",")[0]
            if n not in out:
                out.append(n)
    return out


# Pays jamais faits ni promis (raisons politiques) : liste "pays_exclus" de robot/config.json
with open(os.path.join(ROOT, "robot", "config.json"), encoding="utf-8") as _fh:
    CONFIG = json.load(_fh)
    EXCLUS = set(CONFIG.get("pays_exclus", []))
# Reponses dictees par Zak : {"bout du commentaire": "reponse"} (variable MANUEL, en JSON)
MANUEL = json.loads(os.environ.get("MANUEL") or "{}")
EXTRA = {"turkiye": "turkey", "turkey": "turkey", "srpska": "serbia", "usa": "usa"}


def all_countries(text, names):
    t = norm(text)
    for a, k in EXTRA.items():
        if f" {a} " in t and k in kg.THEMES:
            t += f" {kg.THEMES[k].get('name', k).lower()} "
    keys = [key for n, key in names if f" {n} " in t]
    for n in flag_names(text):
        k = find_country(n, names) or n.lower().replace(" ", "_")
        if k not in keys:
            keys.append(k)
    return keys


def reponse(text, cid, names, hidden=frozenset(), subj=None, d=0, genre="cache"):
    """(reponse, theme) ou (None, raison) si Zak doit regarder lui-meme."""
    t = text.strip()
    low = t.lower()
    if not t:
        return None, "vide"
    if not re.search(r"[^\W\d_]", t) and not NOTE.search(t) and not flag_names(t):
        # emojis seuls : un vrai createur ne repond pas a tout, on remercie environ une fois sur trois
        return (pick(THANKS, cid, d), "merci") if hache(cid, "emoji") % 3 == 0 else (None, "vide")
    if "http" in low or "www." in low or "@" in t:
        return None, "lien ou mention"
    if len(t) > 160:
        return None, "long texte"
    if NEGATIF.search(t) or INSULTE.search(t):
        return None, "critique"
    nommes = all_countries(t, names)
    if any(k in hidden for k in nommes):
        return pick(FOUND, cid, d), "trouve"
    # « no Poland in this one » n'est vrai que sous les videos de drapeaux caches
    if genre == "cache" and re.search(r"\b(poland|polska|pologne)\b", low):
        return pick(POLAND, cid, d), "poland"
    if re.search(r"\bmessi\b", low):
        return pick(MESSI, cid, d), "messi"
    autres = [k for k in nommes if k != subj and k not in EXCLUS]
    if not autres and any(k in EXCLUS for k in nommes):
        # pays qu'on ne fera pas : on remercie sans rien promettre
        return pick(THANKS, cid, d), "merci"
    if autres:
        k = autres[0]
        th = kg.THEMES.get(k, {})
        nom = th.get("label") or th.get("name") or k.replace("_", " ").title()
        if nom.isupper() and len(nom) > 3:
            nom = nom.title()
        if NOTE.search(t):
            return pick(SCORE, cid, d), "merci"
        if genre == "cache" or DEMANDE.search(t):
            return pick(NOTED, cid, d).format(x=nom), k
        if "?" in t and (len(t) > 40 or re.search(r"\b(did|does|is|was|why|how|who|when)\b", low)) and genre != "devine":
            return None, "question"
        return pick(DEVINE if genre == "devine" else SURVIE, cid, d).format(x=nom), k
    if NOTE.search(t):
        return pick(SCORE, cid, d), "merci"
    if nommes and POSITIF.search(t + " 🔥") and len(t) <= 80:
        return pick(THANKS, cid, d), "merci"
    if PLUS.search(t) and len(t) <= 60:
        return pick(SUITE, cid, d), "merci"
    if "?" in t:
        return None, "question"
    if (POSITIF.search(t) or MERCI_AUTRES.search(t)) and len(t) <= 80:
        return pick(THANKS, cid, d), "merci"
    return None, "pas clair"


def first_list(data):
    if isinstance(data, list):
        return data
    for k in ("data", "posts", "items", "comments", "results"):
        if isinstance(data.get(k), list):
            return data[k]
    return []


REFUS = object()


def get(headers, path, **params):
    r = requests.get(f"{API}{path}", headers=headers, params=params, timeout=60)
    if not r.ok:
        print(f"GET inbox -> HTTP {r.status_code}")
        # une video privee, supprimee ou sans commentaires : on la saute, ce n'est pas une panne
        return REFUS if r.status_code in (403, 404) and path.count("/") > 2 else None
    return r.json()


def traiter(PLATEFORME, dem, budget):
    STATE = os.path.join(ROOT, "state", "yt_commentaires.json" if PLATEFORME == "youtube" else f"{PLATEFORME}_commentaires.json")
    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    dry = os.environ.get("DRY_RUN", "true").lower() == "true" or os.environ.get("TOUT") == "true"
    jours = int(os.environ.get("JOURS") or 7)
    headers = {"Authorization": f"Bearer {key}"}
    acc = P.pick_accounts(headers, [PLATEFORME], {"zernio_usernames": COMPTES}).get(PLATEFORME)
    if not acc:
        sys.exit(f"Compte {PLATEFORME} introuvable dans Zernio.")
    # Ne jamais utiliser le compte de secours de publish.pick_accounts pour repondre.
    if PLATEFORME == "facebook":
        if str(acc.get("_id")) != "6b144cc25fed0ee10bdd3acc" or P.norm(acc.get("username")) != P.norm(COMPTES["facebook"]):
            sys.exit("Page Facebook non verifiee : aucune reponse envoyee.")
    elif P.norm(COMPTES[PLATEFORME]) not in (P.norm(acc.get("username")), P.norm(acc.get("displayName"))):
        sys.exit("Compte non verifie : aucune reponse envoyee.")
    aid = acc["_id"]
    mine = {str(i) for i in (acc.get("platformUserId"), aid) if i}
    if PLATEFORME == "facebook":
        mine.add(str(CONFIG["facebook_page_id"]))
    names = country_names()
    eps = episodes()
    state = load(STATE, {"repondus": [], "signales": []})
    since = datetime.datetime.now(UTC) - datetime.timedelta(days=jours)

    data = get(headers, "/inbox/comments", accountId=aid, platform=PLATEFORME, limit=50)
    if data is None:
        sys.exit("Zernio ne donne pas la liste des videos commentees.")
    posts = first_list(data)
    print(f"{len(posts)} video(s) avec des commentaires")
    if posts:
        print("Champs video :", sorted(posts[0].keys()))  # jamais de contenu : depot public
    envoyees, pour_zak, shown = [], [], False
    demandes_vues = []
    demande_ids = {(x.get("platform"), str(x.get("comment_id"))) for x in dem["en_attente"] + dem["faits"] if isinstance(x, dict)}
    incomplets = 0
    failures = 0
    utilisees, envoyes_ici = {}, 0
    cap = int(os.environ.get(f"MAX_{PLATEFORME.upper()}") or os.environ.get("MAX_PAR_PLATEFORME") or 25)
    refusees = lues = 0
    def owner(c):
        frm = c.get("from") or {}
        return frm.get("isOwner") is True or str(frm.get("id")) in mine
    def has_owner(replies):
        return any(owner(r) or has_owner(r.get("replies") or []) for r in replies)
    def text_of(c):
        return c.get("message") or c.get("text") or c.get("content") or ""
    for p in posts:
        if p.get("platform") not in (None, PLATEFORME) or (p.get("accountId") not in (None, aid)):
            continue
        pid = p.get("postId") or p.get("id") or p.get("_id") or p.get("platformPostId")
        created = (p.get("createdTime") or p.get("createdAt") or p.get("publishedAt") or "")[:19]
        try:
            if datetime.datetime.strptime(created, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC) < since:
                continue
        except ValueError:
            pass
        titre = (p.get("content") or "").split("\n")[0][:60]
        genre = genre_video((p.get("title") or "") + " " + titre)
        hidden, subj = hidden_for((p.get("content") or "") + " " + (p.get("title") or ""), eps, names)
        cm = get(headers, f"/inbox/comments/{pid}", accountId=aid)
        if cm is REFUS:
            refusees += 1
            print(f"VIDEO SAUTEE (commentaires inaccessibles) : {titre[:50]!r}")
            continue
        if cm is None:
            failures += 1
            continue
        lues += 1
        if not cm:
            continue
        print(f"VIDEO {titre[:50]!r} : {len(first_list(cm))} commentaire(s)")
        def date_de(c):
            return str(c.get("createdTime") or c.get("createdAt") or c.get("timestamp") or "")
        for c in sorted(first_list(cm), key=date_de, reverse=True):  # les plus recents d'abord
            if not shown:
                print("Champs commentaire :", sorted(c.keys()))  # jamais de nom ni de texte : depot public
                shown = True
            cid = str(c.get("commentId") or c.get("id") or "")
            frm = c.get("from") or {}
            tout = os.environ.get("TOUT") == "true"
            if tout and cid and not owner(c):
                tx = text_of(c)
                print(f"TOUT | {titre[:30]} | commentaire ...{str(cid)[-6:]} | "
                      f"{reponse(tx, cid, names, hidden, subj, 0, genre)[1]}")  # detail seulement sur Telegram
                continue
            forcer = any(b.lower() in text_of(c).lower() for b in MANUEL)
            if not cid or owner(c) or (not tout and (
                    cid in state["repondus"] or (cid in state["signales"] and not forcer)
                    or c.get("canReply") is False)):
                continue
            replies = c.get("replies") or []
            if isinstance(replies, list) and has_owner(replies):
                state["repondus"].append(cid)  # la chaine a deja repondu (a la main)
                continue
            # Un fil incomplet ou un auteur non identifiable ne permet pas de garantir l’absence de doublon.
            if not frm.get("id") or not isinstance(replies, list) or ("replyCount" not in c and "replies" not in c) or c.get("replyCount", len(replies)) is None or int(c.get("replyCount", len(replies))) > len(replies) or any(not (r.get("from") or {}).get("id") and not (r.get("from") or {}).get("isOwner") for r in replies):
                incomplets += 1
                continue
            text = text_of(c)
            rep, why = reponse(text, cid, names, hidden, subj, 0, genre)
            deja = utilisees.setdefault(pid, set())
            for d in range(1, 12):  # jamais la meme reponse deux fois sous la meme video
                if rep is None or rep not in deja:
                    break
                rep, why = reponse(text, cid, names, hidden, subj, d, genre)
            for bout, rep_m in MANUEL.items():
                if bout.lower() in text.lower():
                    rep, why = rep_m, "manuel"
            if why not in ("trouve", "poland", "messi", "merci", "manuel", "vide", "lien ou mention", "long texte",
                           "critique", "question", "pas clair"):
                demandes_vues.append(why)
            qui = frm.get("name") or frm.get("username") or "?"
            if rep is None:
                if why not in ("vide",):
                    pour_zak.append(f"• {qui} ({titre}) : {text[:150]}  [{why}]")
                    print(f"POUR ZAK : commentaire ...{str(cid)[-6:]} [{why}]")  # nom et texte : Telegram seulement
                state["signales"].append(cid)
                continue
            if why not in ("trouve", "poland", "messi", "merci", "manuel") and (PLATEFORME, str(cid)) not in demande_ids:
                demande_ids.add((PLATEFORME, str(cid)))
                dem["en_attente"].append({"pays": why, "platform": PLATEFORME, "comment_id": cid,
                                          "date": datetime.datetime.now(UTC).strftime("%Y-%m-%d %H:%M")})
            if not budget['reste'] or envoyes_ici >= cap:
                continue
            if rep and why != "manuel" and hache(cid, "cta") % 3 == 0:
                fin = CTA_DEMANDE[PLATEFORME] if why not in ("trouve", "poland", "messi", "merci") else pick(CTA[PLATEFORME], cid)
                rep = f"{rep} {fin}"
            deja.add(rep)
            print("Commentaire eligible: reponse preparee")
            # Reserver avant le POST : une coupure peut masquer une livraison.
            budget["reste"] -= 1
            if dry:
                envoyees.append(f"• {qui} : {text[:80]} → {rep}")
                envoyes_ici += 1
                yield
                continue
            h = dict(headers)
            h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"yt-reply:{cid}" if PLATEFORME != "facebook" else f"kikvsgrip:reply:{cid}"))
            r = requests.post(f"{API}/inbox/comments/{pid}", headers=h, timeout=60,
                              json={"accountId": aid, "commentId": cid, "message": rep})
            print("Reponse HTTP", r.status_code)
            if r.ok:
                envoyes_ici += 1
                state["repondus"].append(cid)
                save(STATE, state)  # conserver chaque succes meme si un appel suivant echoue
                envoyees.append(f"• {qui} : {text[:80]} → {rep}")
                # pause au hasard : jamais un rythme regulier de robot
                time.sleep(random.uniform(float(os.environ.get("PAUSE_MIN") or 30), float(os.environ.get("PAUSE_MAX") or 90)))
                yield
            elif r.status_code == 429:
                budget["reste"] += 1
                print("Trop d'appels pour l'instant, on reprend au prochain passage.")
                break
            else:
                failures += 1
                # Do not keep sending to a disconnected or failing account.
                break
        else:
            continue
        break  # 429 : arreter cette plateforme, ne pas multiplier les appels
    state["repondus"] = state["repondus"][-5000:]
    state["signales"] = state["signales"][-5000:]
    if not dry:
        save(STATE, state)
        save(DEMANDES, dem)
    print(f"Reponses : {len(envoyees)}, pour Zak : {len(pour_zak)}, fils incomplets ignores : {incomplets}")
    print("DEMANDES :", json.dumps(demandes_vues, ensure_ascii=False))
    msg = []
    if envoyees:
        msg.append((f"💬 {PLATEFORME} : reponses " + ("PROPOSEES (test, rien publie)" if dry else "envoyees")
                     + f" ({len(envoyees)})\n") + "\n".join(envoyees[:20]))
    for i in range(0, len(pour_zak), 20):  # tout envoyer, par paquets de 20
        msg.append(f"👀 {PLATEFORME} : a regarder toi-meme ({i + 1} a {min(i + 20, len(pour_zak))} sur {len(pour_zak)})\n"
                   + "\n".join(pour_zak[i:i + 20]))
    if msg and not dry and os.environ.get("TELEGRAM_ENVOI", "true") == "true":
        for m in msg:
            telegram(m)
    if refusees and not lues:
        failures += refusees  # tout est refuse : la, c'est une vraie panne de compte
    if failures:
        raise RuntimeError(f"{failures} erreur(s) API sur {PLATEFORME}")


def main():
    platforms = list(dict.fromkeys((os.getenv("PLATEFORME") or os.getenv("PLATEFORMES") or PLATEFORME).split()))
    if not platforms or not set(platforms).issubset(COMPTES):
        sys.exit("Plateformes invalides")
    limit = min(150, max(0, int(os.environ.get("MAX_REPONSES") or 15)))
    budget = {"reste": limit}
    dem = load(DEMANDES, {"en_attente": [], "faits": []})
    # Un tour = une reponse par plateforme encore active. Les files vides
    # sortent du tour, les autres utilisent librement le solde commun.
    active = {p: traiter(p, dem, budget) for p in platforms}
    errors = []
    while active:
        for p, stream in list(active.items()):
            try:
                next(stream)
            except StopIteration:
                del active[p]
            except (Exception, SystemExit) as exc:
                print(f"::error::Echec {p}: {type(exc).__name__}")
                errors.append(p)
                del active[p]
    print(f"Quota global utilise : {limit - budget['reste']}/{limit}")
    if errors:
        sys.exit("Echec : " + ", ".join(errors))


if __name__ == "__main__":
    main()

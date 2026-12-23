"""Cozy Home & Garden : envoie aussi sur Pinterest (via Zernio) chaque photo et chaque Reel programmes sur Facebook.

Reglage dans maison/config.json :
  "pinterest": {"actif": true, "compte": "cozyhomeandgardenideas",
                "tableau": "Cozy Home Decor Ideas", "tableau_reels": "Before and After Room Makeovers"}
  - compte        : nom du compte Pinterest dans Zernio ; vide = le seul compte Pinterest branche.
  - tableau       : tableau (board) des photos ; s'il n'existe pas, on prend le premier tableau du compte.
  - tableau_reels : tableau des Reels avant / apres ; s'il n'existe pas, on prend celui des photos.
Si Pinterest n'est pas branche dans Zernio, rien ne casse : Facebook continue seul.
"""
import datetime
from zoneinfo import ZoneInfo

import requests

API = "https://zernio.com/api/v1"
TZ = ZoneInfo("America/Toronto")
_cache = {}


def _log(msg):
    print(msg, flush=True)


def _creneau(cfg, kind, when_iso):
    """Filtre optionnel du reglage « pinterest » (opt-in, rien ne change si absent).
      - heures_local       : heures de Toronto des epingles photo, ex. [7, 9, 11, 13, 15, 17, 19, 21]
      - heures_reels_local : heures de Toronto des epingles Reel, ex. [10, 14, 18, 20] ; chaque Reel
                             va a l'heure la plus proche de son heure Facebook (meme jour)
      - reels              : false = pas de Reels sur Pinterest
    Renvoie l'heure ISO (UTC) de l'epingle, ou None pour sauter ce creneau."""
    pc = (cfg or {}).get("pinterest") or {}
    if kind == "video" and pc.get("reels") is False:
        return None
    try:
        t = datetime.datetime.strptime(when_iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return when_iso
    loc = t.astimezone(TZ)
    if kind == "video":
        heures = pc.get("heures_reels_local")
        if not heures:
            return when_iso
        # l'heure Pinterest la plus proche (egalite : la plus tard)
        h = min(heures, key=lambda x: (abs(x - (loc.hour + loc.minute / 60)), -x))
        cible = loc.replace(hour=h, minute=0, second=0, microsecond=0).astimezone(datetime.timezone.utc)
        if cible < datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=10):
            return when_iso  # trop tard pour l'heure prevue : meme heure que Facebook
        return cible.strftime("%Y-%m-%dT%H:%M:%SZ")
    heures = pc.get("heures_local")
    if heures and loc.hour not in heures:
        return None
    return when_iso


def compte(headers, cfg):
    """Le compte Pinterest dans Zernio, ou None (pas branche, ou desactive)."""
    pc = cfg.get("pinterest") or {}
    if not pc.get("actif", True):
        return None
    if "acc" in _cache:
        return _cache["acc"]
    try:
        r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
        r.raise_for_status()
        accs = [a for a in r.json().get("accounts", []) if a.get("platform") == "pinterest"]
    except requests.RequestException as e:
        _log(f"::warning::Pinterest : liste des comptes illisible ({e})")
        accs = []
    want = (pc.get("compte") or "").strip().lower()
    if want:
        accs = [a for a in accs if want in ((a.get("username") or "").lower(), (a.get("displayName") or "").lower())]
    acc = accs[0] if accs else None
    if acc is None:
        _log("Pinterest pas encore branche dans Zernio : Facebook seulement.")
    _cache["acc"] = acc
    return acc


def tableau(headers, acc, cfg, kind="image"):
    """L'id du tableau ou epingler (photos ou Reels), ou None."""
    ck = "board_" + kind
    if ck in _cache:
        return _cache[ck]
    board = None
    try:
        r = requests.get(f"{API}/accounts/{acc['_id']}/pinterest-boards", headers=headers, timeout=60)
        r.raise_for_status()
        boards = r.json().get("boards", [])
        pc = cfg.get("pinterest") or {}
        wants = [pc.get("tableau_reels")] if kind == "video" else []
        wants.append(pc.get("tableau"))
        pick = []
        for want in [(w or "").strip().lower() for w in wants if w]:
            pick = [b for b in boards if (b.get("name") or "").strip().lower() == want]
            if pick:
                break
        pick = pick or boards
        board = pick[0]["id"] if pick else None
        if board:
            _log(f"Pinterest : tableau « {pick[0].get('name')} »")
        else:
            _log("::warning::Pinterest : aucun tableau sur le compte. Cree un tableau dans Pinterest.")
    except requests.RequestException as e:
        _log(f"::warning::Pinterest : tableaux illisibles ({e})")
    _cache[ck] = board
    return board


def epingler(headers, cfg, media_url, kind, title, text, when_iso, key, cover_time=None):
    """Programme une epingle (image ou video) a la meme heure que Facebook. Renvoie l'id Zernio ou None.
    Ne leve jamais d'erreur : un echec Pinterest ne doit pas faire rater Facebook."""
    when_iso = _creneau(cfg, kind, when_iso)
    if not when_iso:
        _log(f"  Pinterest : creneau saute ({kind}, hors des heures Pinterest)")
        return None
    acc = compte(headers, cfg)
    if not acc:
        return None
    board = tableau(headers, acc, cfg, kind)
    if not board:
        return None
    psd = {"boardId": board, "title": (title or "")[:100], "isAiGenerated": True}
    if kind == "video" and cover_time is not None:
        psd["coverImageKeyFrameTime"] = round(float(cover_time), 1)
    body = {"content": (text or title or "")[:800],
            "mediaItems": [{"type": kind, "url": media_url}],
            "platforms": [{"platform": "pinterest", "accountId": acc["_id"], "platformSpecificData": psd}],
            "scheduledFor": when_iso, "timezone": "UTC"}
    h = dict(headers)
    h["Idempotency-Key"] = key + "-pinterest"
    try:
        r = requests.post(f"{API}/posts", headers=h, json=body, timeout=600)
    except requests.RequestException as e:
        _log(f"::warning::Pinterest pas programme : {e}")
        return None
    if r.status_code not in (200, 201, 207):
        _log(f"::warning::Pinterest pas programme : {r.status_code} {r.text[:300]}")
        return None
    p = r.json().get("post", {})
    _log(f"  Pinterest programme ({kind})")
    return p.get("_id") or p.get("id")

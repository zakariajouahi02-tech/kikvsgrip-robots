#!/usr/bin/env python3
"""
Publie build/episode.mp4 sur TikTok, YouTube Shorts et Facebook (Reel) via Zernio,
met aussi la video en Story sur la page Facebook (reglage "facebook_story", oui par defaut),
puis note l'episode dans state/history.json.

Variables d'environnement :
  ZERNIO_API_KEY   cle API Zernio (secret GitHub)
  DRY_RUN=true     verifie la cle et les comptes, affiche l'envoi prevu, sans publier
  PUBLISH_CONFIG   fichier de reglages (defaut : robot/config.json)
  PUBLISH_HISTORY  historique des publications (defaut : state/history.json)
  PROJECT_NAME     nom court du projet (defaut : kikvsgrip), sert au nom du fichier et a l'anti-doublon
  SLOT             heure UTC du creneau (AAAA-MM-JJTHH:MM:SSZ, donnee par robot/creneaux.py).
                   Dans le futur : la publication est programmee dans Zernio a cette heure.
                   Passee ou absente : publication tout de suite.

Usage : python robot/publish.py build
"""
import datetime
import json
import os
import subprocess
import sys
import time
import uuid
from zoneinfo import ZoneInfo

import requests
from reliability import atomic_json, confirmed_deleted

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, os.environ.get("PUBLISH_HISTORY") or os.path.join("state", "history.json"))
CONFIG = os.path.join(ROOT, os.environ.get("PUBLISH_CONFIG") or os.path.join("robot", "config.json"))
DEMANDES = os.path.join(ROOT, "state", "demandes.json")
PROJECT = os.environ.get("PROJECT_NAME") or "kikvsgrip"
API = "https://zernio.com/api/v1"

# Comptes Kik vs Grip dans Zernio. robot/config.json peut les remplacer avec "zernio_usernames".
DEFAULT_USERNAMES = {"tiktok": "kik.vs.grip", "youtube": "kikvsgrip", "facebook": "kikvsgrip"}
# Identifiants Zernio verifies : si le nom correspond mais pas l'identifiant, on arrete (jamais de mauvaise page).
# Un reglage "zernio_account_ids" {plateforme: id} dans la config peut en ajouter.
KNOWN_IDS = {("facebook", "kik.vs.grip"): "6b144cc25fed0ee10bdd3acc"}
SUPPORTED = ("tiktok", "youtube", "facebook")
WAITING = ("pending", "processing", "uploading", "publishing", "scheduled")
NAMES = {"tiktok": "TikTok", "youtube": "YouTube", "facebook": "Facebook"}
POLL_SECONDS = 20
POLL_MAX_MINUTES = 12
STORY_MAX_SECONDS = 59  # Facebook refuse les Stories video de plus de 60 s
REEL_MAX_SECONDS = 90  # l'API des Reels de Facebook refuse plus de 90 s : au-dela, video classique
LOCAL_TZ = ZoneInfo("America/Toronto")
STORY_ID = {}  # numero Zernio de la Story, garde dans l'historique (pour pouvoir l'annuler)


def slot_time():
    """Heure ou publier : None = tout de suite."""
    raw = (os.environ.get("SLOT") or "").strip()
    if not raw:
        return None, None
    when = datetime.datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    if when <= datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=3):
        return raw, None
    return raw, when


def when_fields(when):
    if when is None:
        return {"publishNow": True}
    return {"scheduledFor": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "timezone": "UTC"}


def warn(msg):
    # Affiche un avertissement jaune dans le resume GitHub Actions
    print(f"::warning::{msg}")


def norm(name):
    return (name or "").strip().lstrip("@").lower()


def pick_accounts(headers, platforms, cfg):
    r = requests.get(f"{API}/accounts", headers=headers, timeout=60)
    if r.status_code == 401:
        sys.exit("Zernio refuse la cle (401). Verifie le secret ZERNIO_API_KEY.")
    if not r.ok:
        sys.exit(f"Impossible de lire les comptes Zernio : {r.status_code} {r.text[:500]}")
    accounts = r.json().get("accounts", [])
    wanted = dict(DEFAULT_USERNAMES)
    wanted.update(cfg.get("zernio_usernames", {}))

    chosen = {}
    for p in platforms:
        cands = [a for a in accounts if a.get("platform") == p and a.get("isActive", True)]
        match = [a for a in cands if norm(wanted.get(p)) in (norm(a.get("username")), norm(a.get("displayName")))]
        if not cands:
            warn(f"{p} : aucun compte connecte dans Zernio, je saute cette plateforme.")
            continue
        if len(match) != 1:
            # Plus de compte de secours : sans le bon compte exact, on arrete au lieu de publier ailleurs.
            sys.exit(f"{p} : {'aucun' if not match else 'plusieurs'} compte(s) Zernio @{wanted.get(p)}. "
                     f"Rien n'est publie. Verifie zernio_usernames dans la config.")
        acc = match[0]
        ids = {k: v for k, v in KNOWN_IDS.items()}
        for plat, i in (cfg.get("zernio_account_ids") or {}).items():
            ids[(plat, norm(wanted.get(plat)))] = i
        attendu = ids.get((p, norm(wanted.get(p))))
        if attendu and str(acc.get("_id")) != str(attendu):
            sys.exit(f"{p} : le compte @{acc.get('username')} n'a pas l'identifiant Zernio attendu. Rien n'est publie.")
        if acc.get("needsReconnection"):
            warn(f"{p} : Zernio demande de reconnecter @{acc.get('username')}. Je le saute.")
            continue
        chosen[p] = acc
        print(f"{p} : compte @{acc.get('username')} ({acc.get('_id')})")
    return chosen


def build_payload(meta, cfg, accounts, video_url):
    entries = []
    if "tiktok" in accounts:
        entries.append({
            "platform": "tiktok",
            "accountId": accounts["tiktok"]["_id"],
            "customContent": meta["caption"][:2000],
        })
    if "youtube" in accounts:
        entries.append({
            "platform": "youtube",
            "accountId": accounts["youtube"]["_id"],
            "customContent": meta["description"][:5000],
            "platformSpecificData": {
                "title": meta["title"][:100],
                "visibility": "public",
                "categoryId": str(cfg.get("youtube_category_id", "1")),
                "madeForKids": bool(cfg["youtube_made_for_kids"]),
            },
        })
    if "facebook" in accounts:
        entries.append({
            "platform": "facebook",
            "accountId": accounts["facebook"]["_id"],
            "customContent": meta["caption"][:5000],
            "platformSpecificData": {
                "contentType": "reel",
                "title": meta["title"][:255],
            },
        })
        if meta.get("facebook_format") == "video":  # video longue : publication video classique
            entries[-1]["platformSpecificData"].pop("contentType", None)
        if cfg.get("facebook_ai_label"):
            # Etiquette IA de Facebook : obligatoire pour une video realiste faite avec l'IA
            entries[-1]["platformSpecificData"]["isAiGenerated"] = True
    payload = {
        "content": meta["caption"],
        "title": meta["title"],
        "mediaItems": [{"type": "video", "url": video_url}],
        "platforms": entries,
        "tags": meta.get("tags", []),
        "publishNow": True,
    }
    if "tiktok" in accounts:
        payload["tiktokSettings"] = {
            "privacy_level": cfg.get("tiktok_privacy", "PUBLIC_TO_EVERYONE"),
            "allow_comment": True,
            "allow_duet": True,
            "allow_stitch": True,
            "content_preview_confirmed": True,
            "express_consent_given": True,
            "video_made_with_ai": False,
        }
    return payload


def upload_video(headers, video, name, content_type="video/mp4"):
    size = os.path.getsize(video)
    r = requests.post(f"{API}/media/presign", headers=headers, timeout=60,
                      json={"filename": name, "contentType": content_type, "size": size})
    if not r.ok:
        sys.exit(f"Zernio refuse de preparer l'envoi du fichier : {r.status_code} {r.text[:500]}")
    p = r.json()
    with open(video, "rb") as fh:
        # Pas de cle API ici : l'envoi va directement au stockage
        u = requests.put(p["uploadUrl"], data=fh, headers={"Content-Type": content_type}, timeout=900)
    if not u.ok:
        sys.exit(f"L'envoi du fichier a echoue : {u.status_code} {u.text[:500]}")
    print(f"Fichier envoye : {name} ({size // 1024} Ko)")
    return p["publicUrl"]


def upload_cover(headers, build, run):
    """Couverture du Reel (build/cover.jpg), si elle existe. Une couverture ratee ne bloque jamais la video."""
    cover = os.path.join(build, "cover.jpg")
    if not os.path.exists(cover):
        return None
    try:
        return upload_video(headers, cover, f"{PROJECT}-{run}-cover.jpg", "image/jpeg")
    except (Exception, SystemExit) as e:
        warn(f"Couverture non envoyee ({e}) : Facebook prendra une image de la video.")
        return None


def mark_request_done(meta, post_id):
    """Le pays demande en commentaire a son episode : on le range dans « faits »."""
    dem = meta.get("demande")
    if not dem or not os.path.exists(DEMANDES):
        return
    with open(DEMANDES, encoding="utf-8") as fh:
        d = json.load(fh)
    keep = []
    for x in d.get("en_attente", []):
        if x.get("pays") == dem["pays"]:
            x["episode_post_id"] = post_id
            d.setdefault("faits", []).append(x)
        else:
            keep.append(x)
    d["en_attente"] = keep
    with open(DEMANDES, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
    print(f"Demande servie : {dem['pays']} ({', '.join(dem.get('par', []))})")


def save_result(build, data):
    # Lu par robot/notify.py pour la notification Telegram
    os.makedirs(build, exist_ok=True)
    with open(os.path.join(build, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)


def post_is_waiting(post):
    if post.get("status") in WAITING:
        return True
    return any(pl.get("status") in WAITING for pl in post.get("platforms", []))


def video_seconds(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=60)
        return float(out.stdout.strip())
    except Exception:
        return None


def publish_story(headers, account, video, video_url, meta, run, sig, when=None):
    """Met aussi la video en Story sur la page Facebook (une Story disparait apres 24 h)."""
    url = video_url
    secs = video_seconds(video)
    if secs and secs > STORY_MAX_SECONDS:
        short = os.path.join(os.path.dirname(video), "story.mp4")
        cut = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-t", str(STORY_MAX_SECONDS),
                              "-c", "copy", short])
        if cut.returncode:
            return "ratée : impossible de couper la vidéo à 60 s"
        url = upload_video(headers, short, f"{PROJECT}-{run}-story.mp4")
    payload = {
        "content": meta["title"],
        "mediaItems": [{"type": "video", "url": url}],
        "platforms": [{"platform": "facebook", "accountId": account["_id"],
                       "platformSpecificData": {"contentType": "story"}}],
    }
    payload.update(when_fields(when))
    h = dict(headers)
    h["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{PROJECT}:{run}:story:{sig}"))
    r = requests.post(f"{API}/posts", headers=h, json=payload, timeout=600)
    print("Story, reponse Zernio :", r.status_code)
    if r.status_code == 409:
        return "déjà publiée"
    if r.status_code not in (200, 201, 207):
        return f"ratée ({r.status_code})"
    post = r.json().get("post", {})
    post_id = post.get("_id") or post.get("id")
    STORY_ID["id"] = post_id
    if not post_id or post.get("status") in ("failed", "partial", "cancelled"):
        return "ratée : statut ou identifiant non confirmé"
    if when is not None:
        return "programmée à la même heure"
    deadline = time.time() + 180
    while post_id and post_is_waiting(post) and time.time() < deadline:
        time.sleep(15)
        s = requests.get(f"{API}/posts/{post_id}", headers=headers, timeout=60)
        if s.ok:
            post = s.json().get("post", post)
    for pl in post.get("platforms", []):
        if pl.get("status") == "failed":
            return "ratée : " + str(pl.get("errorMessage") or "sans détail")
    return "publiée" if post.get("status") == "published" else "en cours"


def main():
    build = sys.argv[1] if len(sys.argv) > 1 else "build"
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
    with open(os.path.join(build, "meta.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    video = os.path.join(build, "episode.mp4")
    dry = os.environ.get("DRY_RUN", "false").lower() == "true"

    platforms = [p for p in cfg["platforms"] if p in SUPPORTED]
    for p in cfg["platforms"]:
        if p not in SUPPORTED:
            print(f"{p} : pas encore branche dans Zernio, je le saute pour l'instant.")
    if "youtube" in platforms and cfg.get("youtube_made_for_kids") is None:
        sys.exit("Choisis d'abord youtube_made_for_kids (true ou false) dans robot/config.json.")

    key = os.environ.get("ZERNIO_API_KEY")
    if not key:
        if dry:
            print("DRY_RUN sans ZERNIO_API_KEY : je ne peux pas verifier les comptes.")
            wanted = dict(DEFAULT_USERNAMES)
            wanted.update(cfg.get("zernio_usernames", {}))
            fake = {p: {"_id": f"<id-{p}>", "username": wanted.get(p, p)} for p in platforms}
            print(json.dumps(build_payload(meta, cfg, fake, "<adresse-video>"), indent=2, ensure_ascii=False))
            return
        sys.exit("Il manque le secret ZERNIO_API_KEY.")
    headers = {"Authorization": f"Bearer {key}"}

    accounts = pick_accounts(headers, platforms, cfg)
    if not accounts:
        sys.exit("Aucun compte utilisable dans Zernio. Rien n'est publie.")

    story_on = "facebook" in accounts and cfg.get("facebook_story", True)
    if dry:
        save_result(build, {"dry_run": True, "story_planned": story_on,
                            "accounts": [f"{NAMES.get(p, p)} @{a.get('username')}" for p, a in accounts.items()]})
        print("DRY_RUN : la cle marche et les comptes sont trouves. Rien n'est publie. Voici l'envoi prevu :")
        print(json.dumps(build_payload(meta, cfg, accounts, "<adresse-video>"), indent=2, ensure_ascii=False))
        print(f"video = {video} ({os.path.getsize(video) // 1024} Ko)" if os.path.exists(video) else "video = (absente)")
        cover = os.path.join(build, "cover.jpg")
        print(f"couverture = {cover} ({os.path.getsize(cover) // 1024} Ko)" if os.path.exists(cover) else "couverture = (aucune)")
        return

    run = os.environ.get("GITHUB_RUN_ID") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M")
    slot, when = slot_time()
    if slot:
        run = f"{run}-{slot[:13].replace('-', '').replace('T', '')}"
    # Prepared Kik/Red Kop videos: same account + signature + slot is one
    # publication, independent of the GitHub run number.
    stable = PROJECT == "videoprete" and norm(cfg.get("zernio_usernames", {}).get("facebook")) in {
        "kik.vs.grip", "kikvsgrip", "red kop daily", "liverpool.redkopdaily"
    }
    sig = json.dumps(meta["signature"], sort_keys=True, ensure_ascii=False)
    prior = []
    if stable:
        from reliability import verify_media
        verify_media(video, os.path.join(build, "cover.jpg"))
        existing = {"published": []}
        if os.path.exists(HISTORY):
            with open(HISTORY, encoding="utf-8") as f:
                existing = json.load(f)
        aid = accounts["facebook"]["_id"]
        def same(e):
            return e.get("signature") == meta["signature"] and (e.get("slot") or None) == slot and (
                not e.get("account_id") or e.get("account_id") == aid)
        candidates = [e for e in existing.get("published", []) if same(e)]
        prior = []
        for e in candidates:
            pid = e.get("zernio_post_id")
            if e.get("status") == "annulee":
                if not pid or not confirmed_deleted(requests, API, headers, pid) or (
                    e.get("story_post_id") and not confirmed_deleted(requests, API, headers, e["story_post_id"])
                ):
                    sys.exit("Annulation precedente non confirmee. Aucune republication.")
                prior.append(e)
                continue
            if not pid:
                sys.exit("Trace existante sans identifiant. Verifier Zernio, aucune republication.")
            r = requests.get(f"{API}/posts/{pid}", headers=headers, timeout=60)
            post = r.json().get("post", {}) if r.ok else {}
            # Older shared Facebook history did not record an account. Never
            # confuse Red Kop with Kik when the same episode is cross-posted.
            actual_accounts = set()
            for pl in post.get("platforms", []):
                account = pl.get("accountId")
                if isinstance(account, dict):
                    account = account.get("_id") or account.get("id")
                if account:
                    actual_accounts.add(str(account))
            if not e.get("account_id") and actual_accounts and str(aid) not in actual_accounts:
                continue
            if not e.get("account_id") and not actual_accounts:
                sys.exit("Compte du post historique non identifie. Aucun renvoi.")
            if post.get("status") in ("scheduled", "published", "pending", "processing", "publishing"):
                if story_on:
                    sid = e.get("story_post_id")
                    st = requests.get(f"{API}/posts/{sid}", headers=headers, timeout=60) if sid else None
                    story_post = st.json().get("post", {}) if st is not None and st.ok else {}
                    if story_post.get("status") not in ("scheduled", "published", "pending", "processing", "publishing"):
                        sys.exit("Reel deja transmis, Story non confirmee: verifier Zernio. Aucun renvoi.")
                save_result(build, {"title": meta["title"], "status": post["status"], "urls": e.get("urls", {}),
                                    "story": "deja enregistree", "duplicate_skipped": True})
                print("Publication existante confirmee dans Zernio; aucun renvoi.")
                return
            sys.exit("Trace existante non confirmee par Zernio. Aucune republication.")
        # A prior verified cancellation gets a distinct but stable replay key.
        run = str(uuid.uuid5(uuid.NAMESPACE_URL, json.dumps(
            [aid, meta["signature"], slot, sorted(e.get("zernio_post_id") for e in prior)], sort_keys=True)))
    secs = video_seconds(video)
    if secs and secs > REEL_MAX_SECONDS and not meta.get("facebook_format"):
        meta["facebook_format"] = "video"
        print(f"Video de {secs:.0f} s : plus longue qu'un Reel, publiee en video classique sur Facebook.")
    video_url = upload_video(headers, video, f"{PROJECT}-{run}.mp4")
    payload = build_payload(meta, cfg, accounts, video_url)
    cover_url = upload_cover(headers, build, run)
    if stable and not cover_url:
        sys.exit("Couverture non envoyee, aucune publication.")
    if cover_url:
        # Couverture personnalisee : Zernio la passe aux Reels et aux videos Facebook
        payload["mediaItems"][0]["thumbnail"] = cover_url
        print("Couverture ajoutee au Reel")
    payload.pop("publishNow", None)
    payload.update(when_fields(when))
    local = when.astimezone(LOCAL_TZ).strftime("%d/%m à %Hh%M") if when else None
    print(f"Programme pour le {local} (heure de Montreal)" if when else "Publication tout de suite")
    # Meme cle si GitHub relance l'etape : Zernio ne publie pas deux fois
    post_headers = dict(headers)
    post_headers["Idempotency-Key"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{PROJECT}:{run}:{sig}"))

    r = requests.post(f"{API}/posts", headers=post_headers, json=payload, timeout=900)
    print("Reponse Zernio :", r.status_code)
    if r.status_code in (400, 422) and "isAiGenerated" in r.text:
        warn("Zernio refuse l'etiquette IA automatique : publication sans elle, ajoute-la a la main dans Facebook.")
        for e in payload["platforms"]:
            e.get("platformSpecificData", {}).pop("isAiGenerated", None)
        post_headers["Idempotency-Key"] += "-sans-ia"
        r = requests.post(f"{API}/posts", headers=post_headers, json=payload, timeout=900)
        print("Reponse Zernio :", r.status_code)
    if r.status_code == 409:
        sys.exit("Zernio refuse un doublon (409). Rien de nouveau n'est publie.")
    if r.status_code not in (200, 201, 207):
        sys.exit("La publication a echoue.")
    post = r.json().get("post", {})
    post_id = post.get("_id") or post.get("id")

    if not post_id:
        sys.exit("Zernio n'a pas confirme l'identifiant du post. Verifier avant toute relance.")
    if stable:
        existing["published"].append({
            "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "signature": meta["signature"], "title": meta["title"], "zernio_post_id": post_id,
            "status": post.get("status"), "urls": {}, "slot": slot,
            "scheduled_for": when.strftime("%Y-%m-%dT%H:%M:%SZ") if when else None,
            "story_post_id": None, "account_id": aid})
        atomic_json(HISTORY, existing)
        # An acknowledged but ambiguous status is not a success.
        if post.get("status") not in ("scheduled", "pending", "processing", "uploading",
                                     "publishing", "published"):
            sys.exit("Zernio: statut partiel ou non confirme; trace conservee.")
    deadline = time.time() + (0 if when else POLL_MAX_MINUTES * 60)  # programme : rien a attendre
    while post_id and post_is_waiting(post) and time.time() < deadline:
        time.sleep(POLL_SECONDS)
        s = requests.get(f"{API}/posts/{post_id}", headers=headers, timeout=60)
        if s.ok:
            post = s.json().get("post", post)
            print("Statut :", post.get("status"), [(pl.get("platform"), pl.get("status")) for pl in post.get("platforms", [])])

    status = post.get("status")
    urls, failed = {}, []
    for pl in post.get("platforms", []):
        if pl.get("platformPostUrl"):
            urls[pl.get("platform")] = pl["platformPostUrl"]
        if pl.get("status") == "failed":
            failed.append(f"{pl.get('platform')} : {pl.get('errorMessage', 'erreur sans detail')}")

    if status == "failed":
        for f in failed:
            print("Echec", f)
        sys.exit("La publication a echoue sur toutes les plateformes.")
    if failed:
        warn("Publie en partie seulement. " + " | ".join(failed))
    if post_is_waiting(post) and not when:
        warn("Zernio publie encore (TikTok peut prendre du temps). Verifie dans le tableau de bord Zernio.")
    for p, u in urls.items():
        print(f"{p} : {u}")

    story = None
    if story_on:
        try:
            story = publish_story(headers, accounts["facebook"], video, video_url, meta, run, sig, when)
        except (Exception, SystemExit) as e:  # la Story ne doit jamais casser la publication du Reel
            story = f"ratée : {e}"
        print(f"Story Facebook : {story}")
        if story.startswith("ratée"):
            warn(f"Story Facebook {story}")
    save_result(build, {"title": meta["title"], "status": status, "urls": urls, "story": story,
                        "failed": failed, "still_publishing": post_is_waiting(post) and not when,
                        "scheduled_for": local})

    hist = {"published": []}
    if os.path.exists(HISTORY):
        with open(HISTORY, encoding="utf-8") as fh:
            hist = json.load(fh)
    entry = {"date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                              "signature": meta["signature"], "title": meta["title"],
                              "zernio_post_id": post_id, "status": status, "urls": urls,
                              "slot": slot, "scheduled_for": when.strftime("%Y-%m-%dT%H:%M:%SZ") if when else None,
                              "story_post_id": STORY_ID.get("id")}
    if stable:
        entry["account_id"] = aid
    previous = next((e for e in hist["published"] if e.get("zernio_post_id") == post_id), None)
    if previous is not None:
        previous.update(entry)
    else:
        hist["published"].append(entry)
    atomic_json(HISTORY, hist)
    print("Episode note dans l'historique.")
    mark_request_done(meta, post_id)
    if stable and (failed or (story and story.startswith("ratée"))):
        sys.exit("Publication partielle: trace sauvegardee, verifier Zernio. Ne pas relancer.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            out = sys.argv[1] if len(sys.argv) > 1 else "build"
            save_result(out, {"error": str(e.code)})
        raise

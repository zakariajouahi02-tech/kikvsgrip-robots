"""Shared local QC and state helpers. No network calls on import."""
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import tempfile


def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
        tmp = f.name
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")
    try:
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def verify_media(video, cover):
    """Probe real video and decode the cover; never substitute a missing asset."""
    from PIL import Image
    video, cover = Path(video), Path(cover)
    if not video.is_file() or not video.stat().st_size:
        raise ValueError("video MP4 absente ou vide")
    if not cover.is_file() or not cover.stat().st_size:
        raise ValueError("couverture absente ou vide")
    try:
        with Image.open(cover) as image:
            if image.format != "JPEG" or min(image.size) < 100:
                raise ValueError("couverture JPEG invalide")
            image.load()
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)],
            check=True, capture_output=True, text=True, timeout=35,
        )
        info = json.loads(probe.stdout)
        if not any(s.get("codec_type") == "video" and s.get("width", 0) > 0
                   and s.get("height", 0) > 0 for s in info.get("streams", [])):
            raise ValueError("aucune piste video")
        if float(info.get("format", {}).get("duration", 0)) <= 0:
            raise ValueError("duree video invalide")
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise ValueError("media invalide: " + type(exc).__name__) from exc


def prepare_batch(root, items, now, tz, key_of, payload_check, state, platform):
    """Validate every NEW item before the first upload. Known posts may be skipped."""
    root = Path(root).resolve()
    directory = root / "recettes" / "a-publier"
    planned, errors, seen = [], [], set()
    for item in items:
        nom, sep, quand = item.partition("@")
        nom, quand = nom.strip(), quand.strip()
        try:
            if not sep or not nom or not quand:
                raise ValueError("format nom@AAAA-MM-JJ HH:MM requis")
            base = (directory / nom).resolve()
            if not base.is_relative_to(directory):
                raise ValueError("chemin hors catalogue")
            meta = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8"))
            if meta.get("approuve") is False:
                # Regle de Zak (25 dec. 2026) : seule une version qu'il a vue et approuvee se programme.
                raise ValueError("version non approuvee par Zak (approuve: false dans la fiche)")
            when = dt.datetime.strptime(quand, "%Y-%m-%d %H:%M").replace(tzinfo=tz)
            cle = key_of(nom, quand, meta)
            if cle in seen:
                raise ValueError("entree repetee dans LISTE")
            seen.add(cle)
            old = state.get(cle)
            if old and not str(old.get("statut", "")).startswith("annul"):
                if not old.get("post_id"):
                    raise ValueError("trace sans identifiant: verifier Zernio")
                print(f"{nom}: deja enregistre, aucun renvoi")
                continue
            if when <= now + dt.timedelta(minutes=10):
                raise ValueError("creneau passe ou moins de 10 minutes")
            options = [root / meta["miniature"]] if meta.get("miniature") else []
            options.append(Path(str(base) + ".jpg"))
            mini = next((p.resolve() for p in options if p.is_file()), None)
            if not mini or not mini.is_relative_to(root):
                raise ValueError("pas de couverture valide")
            video = Path(str(base) + ".mp4")
            verify_media(video, mini)
            body = payload_check(meta, when)
            if not isinstance(body, dict) or not body.get("platforms"):
                raise ValueError("metadonnees de publication invalides")
            pl = body["platforms"][0]
            if pl.get("platform") == "youtube" and not pl.get("platformSpecificData", {}).get("title", "").strip():
                raise ValueError("titre YouTube vide")
            if pl.get("platform") == "tiktok" and not str(body.get("content") or "").strip():
                raise ValueError("legende TikTok vide")
            planned.append((nom, quand, str(base), meta, when, cle, str(mini), old))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{nom}: {exc}")
    if errors:
        raise SystemExit(f"{platform}: lot refuse avant tout envoi:\n" + "\n".join(errors))
    return planned


def confirmed_deleted(requests, api, headers, pid):
    """Only 404 is proof that a former Zernio post no longer exists."""
    r = requests.get(f"{api}/posts/{pid}", headers=headers, timeout=60)
    return r.status_code == 404


def accepted_post(response):
    """Do not turn a partial/failed/ambiguous response into a success trace."""
    if response.status_code not in (200, 201, 207):
        raise ValueError(f"Zernio HTTP {response.status_code}")
    post = response.json().get("post", {})
    pid = post.get("_id") or post.get("id")
    if not pid or post.get("status") not in {
        "scheduled", "published", "pending", "processing", "uploading", "publishing"
    } or any(p.get("status") == "failed" for p in post.get("platforms", [])):
        raise ValueError("Zernio: statut non confirme ou echec partiel; verifier avant nouvelle tentative")
    return post, pid

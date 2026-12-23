#!/usr/bin/env python3
"""
Voix ElevenLabs pour les videos (page arabe des drapeaux caches, et le reste).

Deux modes (variable MODE) :
  changer   : chaque fichier audio de voix/entrees/ (ta voix enregistree) est redit par la voix choisie, avec
              la meme prononciation et le meme rythme (Voice Changer, speech-to-speech). Sortie : voix/sorties/.
  dialogue  : le fichier JSON DIALOGUE (liste de {"voix": id, "texte": "..."}) devient un seul MP3 avec eleven_v3.

Variables : ELEVENLABS_API_KEY (secret GitHub), MODE, VOIX (id de la voix pour « changer »), FICHIERS (optionnel :
noms separes par des virgules), DIALOGUE (chemin du JSON pour « dialogue »).
"""
import glob
import json
import os
import sys
import time

import requests

API = "https://api.elevenlabs.io/v1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUT = os.path.join(ROOT, "voix", "entrees"), os.path.join(ROOT, "voix", "sorties")


def headers():
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        sys.exit("Il manque le secret ELEVENLABS_API_KEY dans GitHub (Settings > Secrets and variables > Actions).")
    return {"xi-api-key": key}


def ensure_voice(h, voice_id):
    """Une voix de la bibliotheque doit etre ajoutee au compte avant de s'en servir par l'API."""
    r = requests.get(f"{API}/voices/{voice_id}", headers=h, timeout=60)
    if r.ok:
        print(f"Voix prete : {r.json().get('name')}")
        return
    print(f"Voix {voice_id} pas encore dans le compte ({r.status_code}), on la cherche dans la bibliotheque")
    s = requests.get(f"{API}/shared-voices", headers=h, timeout=60, params={"search": voice_id, "page_size": 30})
    found = None
    if s.ok:
        for v in s.json().get("voices", []):
            if v.get("voice_id") == voice_id:
                found = v
                break
    if not found:
        sys.exit(f"Voix {voice_id} introuvable dans la bibliotheque ElevenLabs.")
    a = requests.post(f"{API}/voices/add/{found['public_owner_id']}/{voice_id}", headers=h, timeout=60,
                      json={"new_name": found.get("name", "voix")[:40]})
    print(f"Ajout de la voix : {a.status_code} {a.text[:200]}")
    if not a.ok:
        sys.exit(1)


def changer(h):
    voice = os.environ.get("VOIX", "").strip() or sys.exit("Il manque VOIX.")
    ensure_voice(h, voice)
    os.makedirs(OUT, exist_ok=True)
    names = [n.strip() for n in os.environ.get("FICHIERS", "").split(",") if n.strip()]
    files = [os.path.join(IN, n) for n in names] if names else sorted(glob.glob(os.path.join(IN, "*.*")))
    if not files:
        sys.exit("Aucun fichier dans voix/entrees.")
    for f in files:
        with open(f, "rb") as fh:
            r = requests.post(f"{API}/speech-to-speech/{voice}", headers=h, timeout=300,
                              params={"output_format": "mp3_44100_128"},
                              data={"model_id": "eleven_multilingual_sts_v2", "remove_background_noise": "true",
                                    "voice_settings": json.dumps({"stability": 0.4, "similarity_boost": 0.85, "style": 0.3})},
                              files={"audio": (os.path.basename(f), fh, "audio/wav")})
        if not r.ok:
            sys.exit(f"{os.path.basename(f)} : {r.status_code} {r.text[:300]}")
        out = os.path.join(OUT, os.path.splitext(os.path.basename(f))[0] + ".mp3")
        with open(out, "wb") as fh:
            fh.write(r.content)
        print(f"ok : {out} ({len(r.content) // 1024} Ko)")
        time.sleep(1)


def dialogue(h):
    path = os.path.join(ROOT, os.environ.get("DIALOGUE", "").strip())
    with open(path, encoding="utf-8") as fh:
        lines = json.load(fh)
    for v in {x["voix"] for x in lines}:
        ensure_voice(h, v)
    r = requests.post(f"{API}/text-to-dialogue", headers=h, timeout=600, params={"output_format": "mp3_44100_128"},
                      json={"model_id": "eleven_v3", "inputs": [{"text": x["texte"], "voice_id": x["voix"]} for x in lines]})
    if not r.ok:
        sys.exit(f"Dialogue : {r.status_code} {r.text[:300]}")
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, os.path.splitext(os.path.basename(path))[0] + ".mp3")
    with open(out, "wb") as fh:
        fh.write(r.content)
    print(f"ok : {out} ({len(r.content) // 1024} Ko)")


def main():
    h = headers()
    me = requests.get(f"{API}/user/subscription", headers=h, timeout=60)
    if me.ok:
        j = me.json()
        print(f"Plan ElevenLabs : {j.get('tier')}, caracteres utilises {j.get('character_count')} / {j.get('character_limit')}")
    mode = os.environ.get("MODE", "changer")
    changer(h) if mode == "changer" else dialogue(h)


if __name__ == "__main__":
    main()

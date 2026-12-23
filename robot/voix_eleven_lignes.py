#!/usr/bin/env python3
"""
Un mp3 par replique avec ElevenLabs v3 (le modele qui prononce bien عَلَم), pour les prototypes de Rami & Rima.

Le JSON du dialogue a une section "eleven" : {"rima": "Jessica", ...} (nom d'une voix de base du compte)
et "repliques" : [[id, perso, texte], ...]. Les [tags] d'emotion (ex. [excited]) restent dans le texte.
Il fait aussi un mot test « عَلَم » par voix, pour verifier la prononciation.

Variables : ELEVENLABS_API_KEY (secret GitHub), FICHIER (JSON du dialogue), NOM (dossier de sortie).
Sortie : voix/sorties/<NOM>/<id>_<perso>.mp3, test_<perso>.mp3 et liste.json. Rien n'est publie.
"""
import json
import os
import sys
import time

import requests

API = "https://api.elevenlabs.io/v1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

key = os.environ.get("ELEVENLABS_API_KEY", "").strip() or sys.exit("Il manque le secret ELEVENLABS_API_KEY.")
h = {"xi-api-key": key}
path = os.path.join(ROOT, os.environ["FICHIER"].strip())
cfg = json.load(open(path, encoding="utf-8"))
nom = os.environ.get("NOM", "").strip() or os.path.splitext(os.path.basename(path))[0]
out = os.path.join(ROOT, "voix", "sorties", nom)
os.makedirs(out, exist_ok=True)

sub = requests.get(f"{API}/user/subscription", headers=h, timeout=60)
if sub.ok:
    j = sub.json()
    print(f"Plan : {j.get('tier')}, caracteres {j.get('character_count')} / {j.get('character_limit')}")

r = requests.get(f"{API}/voices", headers=h, timeout=60)
r.ok or sys.exit(f"Liste des voix : {r.status_code} {r.text[:200]}")
voices = r.json().get("voices", [])
print("Voix du compte :")
for v in voices:
    lab = v.get("labels") or {}
    print(f"  {v['name']:28s} {v.get('category', ''):10s} {lab.get('gender', '')} {lab.get('age', '')} "
          f"{lab.get('accent', '')} {lab.get('descriptive', '') or lab.get('description', '')}")


def find(name):
    for v in voices:
        if v["name"].lower().split()[0] == name.lower().split()[0]:
            return v["voice_id"]
    sys.exit(f"Voix {name} introuvable dans le compte.")


ids = {p: find(n) for p, n in cfg["eleven"].items()}
reglages = cfg.get("eleven_reglages", {"stability": 0.5, "similarity_boost": 0.8})


def say(text, voice, dest):
    for essai in range(3):
        q = requests.post(f"{API}/text-to-speech/{voice}", headers=h, timeout=180,
                          params={"output_format": "mp3_44100_128"},
                          json={"text": text, "model_id": "eleven_v3", "language_code": "ar",
                                "voice_settings": reglages})
        if q.ok and len(q.content) > 1500:
            open(dest, "wb").write(q.content)
            return True
        print(f"  essai {essai + 1} : {q.status_code} {q.text[:200]}")
        time.sleep(4)
    return False


liste = []
for perso, voice in ids.items():
    d = os.path.join(out, f"test_{perso}.mp3")
    if say("عَلَم", voice, d):
        liste.append({"id": "test", "perso": perso, "texte": "عَلَم", "fichier": d})
for rid, perso, text in cfg["repliques"]:
    d = os.path.join(out, f"{rid}_{perso}.mp3")
    ok = say(text, ids[perso], d)
    print(f"{rid} {perso} : {'ok' if ok else 'ECHEC'}")
    if not ok:
        sys.exit(1)
    liste.append({"id": rid, "perso": perso, "texte": text, "fichier": d})
    time.sleep(1)
json.dump(liste, open(os.path.join(out, "liste.json"), "w"), ensure_ascii=False, indent=1)
print(len(liste), "fichiers")

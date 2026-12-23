#!/usr/bin/env python3
"""
Test de prononciation d'un mot arabe (ex. عَلَم) avec plusieurs moteurs et plusieurs ecritures, plus des mots temoins
(un bon modele et un mauvais), pour verifier a l'oreille ou par analyse avant de payer une video.
Moteurs : voix Microsoft (edge-tts, gratuit) et ElevenLabs (voix de base, credits gratuits du compte).
Sortie : voix/sorties/test_prononciation/<moteur>__<voix>__<n>.mp3 + liste.json. Rien n'est publie.
"""
import asyncio
import json
import os

import edge_tts
import requests

OUT = os.path.join("voix", "sorties", "test_prononciation")
os.makedirs(OUT, exist_ok=True)
MOTS = [
    ("c1", "عَلَم"), ("c2", "عَلَمْ"), ("c3", "عَلَمٌ"), ("c4", "عَلَمَ"), ("c5", "عَـلَـمْ"),
    ("p1", "فِي عَلَمِ مِصْرَ"), ("p2", "فِي رَايَةِ مِصْرَ"),
    ("bon1", "قَلَمْ"), ("bon2", "عَالَمْ"), ("faux", "عِلْمْ"),
]
EDGE = ["ar-SA-ZariyahNeural", "ar-SA-HamedNeural", "ar-EG-SalmaNeural", "ar-JO-TaimNeural"]
liste = []


async def edge():
    for v in EDGE:
        for k, txt in MOTS:
            p = os.path.join(OUT, f"edge__{v}__{k}.mp3")
            try:
                await edge_tts.Communicate(txt, v).save(p)
                liste.append({"moteur": "edge", "voix": v, "id": k, "texte": txt, "fichier": p})
            except Exception as e:
                print("edge", v, k, e)


def eleven():
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        print("pas de cle ElevenLabs")
        return
    h = {"xi-api-key": key}
    r = requests.get("https://api.elevenlabs.io/v1/voices", headers=h, timeout=60)
    voix = [v for v in r.json().get("voices", []) if v.get("category") == "premade"][:2] if r.ok else []
    print("voix de base :", [v["name"] for v in voix], r.status_code)
    for v in voix:
        for model in ("eleven_v3", "eleven_multilingual_v2"):
            for k, txt in MOTS:
                p = os.path.join(OUT, f"eleven-{model}__{v['name'].split()[0]}__{k}.mp3")
                q = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{v['voice_id']}", headers=h, timeout=120,
                                  params={"output_format": "mp3_44100_128"},
                                  json={"text": txt, "model_id": model, "language_code": "ar"})
                if q.ok and len(q.content) > 1500:
                    open(p, "wb").write(q.content)
                    liste.append({"moteur": "eleven-" + model, "voix": v["name"], "id": k, "texte": txt, "fichier": p})
                else:
                    print("eleven", model, v["name"], k, q.status_code, q.text[:160])


asyncio.run(edge())
eleven()
json.dump(liste, open(os.path.join(OUT, "liste.json"), "w"), ensure_ascii=False, indent=1)
print(len(liste), "fichiers")

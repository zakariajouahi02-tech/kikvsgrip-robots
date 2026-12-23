#!/usr/bin/env python3
"""
Fait les voix d'un dialogue avec les voix neuronales Microsoft (edge-tts, gratuit, sans cle).
Lit un fichier JSON du depot : {"voix": {perso: {voice, rate, pitch, secours: [...]}}, "repliques": [[id, perso, texte], ...]}
Ecrit un mp3 par replique dans voix/sorties/<nom>/<id>_<perso>.mp3. Sert aux prototypes ; rien n'est publie.
Variables : FICHIER (le JSON), NOM (dossier de sortie)
"""
import asyncio
import json
import os
import sys

import edge_tts

src = os.environ["FICHIER"]
nom = os.environ.get("NOM") or os.path.splitext(os.path.basename(src))[0]
out = os.path.join("voix", "sorties", nom)
os.makedirs(out, exist_ok=True)
cfg = json.load(open(src, encoding="utf-8"))


async def say(text, v, path):
    # la voix principale a plusieurs essais (le service coupe parfois) avant de passer au secours
    for name in [v["voice"]] + v.get("secours", []):
        for essai in range(5 if name == v["voice"] else 2):
            try:
                c = edge_tts.Communicate(text, name, rate=v.get("rate", "+0%"), pitch=v.get("pitch", "+0Hz"))
                await c.save(path)
                if os.path.getsize(path) > 2000:
                    return name
            except Exception as e:
                print(f"  {name} essai {essai + 1} : {str(e)[:90]}")
            await asyncio.sleep(2 + 3 * essai)
    return None


async def main():
    ok = 0
    for rid, who, text in cfg["repliques"]:
        path = os.path.join(out, f"{rid}_{who}.mp3")
        used = await say(text, cfg["voix"][who], path)
        await asyncio.sleep(1.2)
        print(f"{rid} {who} : {'ok (' + used + ')' if used else 'RATE'}")
        ok += bool(used)
    if not ok:
        sys.exit("Aucune voix.")


asyncio.run(main())

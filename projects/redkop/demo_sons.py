#!/usr/bin/env python3
"""Planche sonore Red Kop : joue chaque evenement du profil « redkop », son nom et sa source a l'ecran (pour ecoute par Zak)."""
import json, os, sys
import rk
from formats import SONS
from rk import W, RED, WHITE, GOLD, MUTED, TITLE, BODY, BODY2

prof = json.load(open(os.path.join(os.path.dirname(SONS.__file__), "profils", "redkop.json")))
evs = list(prof["evenements"].keys())
PAS, INTRO = 2.4, 6.0
total = INTRO + len(evs) * PAS + 1.0
m = SONS.Mixeur(total, "redkop")
x = SONS.musique(INTRO - 0.5, 128, 1.0)
m.mus[:len(x)] += 0.6 * x
for i, e in enumerate(evs):
    reps = 3 if e in ("tic", "pas_course", "apparition") else 1
    for r in range(reps):
        m.evenement(INTRO + i * PAS + 0.3 + r * 0.45, e)
cat = SONS.Banque().cat

def draw(ctx, t):
    rk.fond(ctx)
    rk.logo(ctx)
    rk.texte(ctx, "SOUND BOARD", W / 2, 360, 90, WHITE, TITLE, stroke=10)
    if t < INTRO:
        rk.texte(ctx, "1. MUSIQUE DE FOND", W / 2, 760, 64, GOLD, TITLE)
        rk.texte(ctx, "synthese maison · 128 BPM · la mineur", W / 2, 860, 38, WHITE, BODY)
        return
    i = min(len(evs) - 1, int((t - INTRO) // PAS))
    e = evs[i]
    rk.texte(ctx, f"{i + 2}. {e.upper().replace('_', ' ')}", W / 2, 700, 68, GOLD, TITLE, maxw=W - 100)
    y = 820
    for c in prof["evenements"][e]["couches"]:
        for k in c["sons"][:3]:
            src = "synthese maison" if k.startswith("synth:") else cat[k]["source"] + " · CC0"
            rk.texte(ctx, k.replace("synth:", ""), W / 2, y, 36, WHITE, BODY)
            rk.texte(ctx, src, W / 2, y + 44, 26, MUTED, BODY2)
            y += 100

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "planche_sons_redkop.mp4")
print(rk.rendu(draw, total, m, out))

#!/usr/bin/env python3
"""Verifie par l'analyse du son si un moteur dit عَلَم (a-lam, 2 voyelles ouvertes) ou عِلْم (ilm, 1 voyelle fermee).

Pour chaque voix, on compare le mot teste a des temoins dits par la meme voix :
  bon = قَلَمْ et عَالَمْ (meme forme a-a), faux = عِلْمْ.
Mesures : premiere formante F1 moyenne des parties voisees (a ouvert = F1 haut, i ferme = F1 bas) et nombre de syllabes.
Usage : python prononce.py dossier_des_essais
"""
import glob
import json
import os
import subprocess
import sys

import numpy as np

SR = 16000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    env = np.convolve(np.abs(x), np.ones(160) / 160, "same")
    on = np.where(env > 0.08 * env.max())[0]
    return x[on[0]:on[-1]] if len(on) else x


def lpc(frame, order):
    r = np.correlate(frame, frame, "full")[len(frame) - 1:len(frame) + order]
    a = np.zeros(order + 1)
    a[0] = 1.0
    e = r[0]
    for i in range(1, order + 1):
        if e <= 0:
            break
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i + 1] = a[1:i + 1] + k * np.concatenate([a[i - 1:0:-1], [1.0]])
        e *= (1 - k * k)
    return a


def features(x):
    n, hop = int(0.025 * SR), int(0.01 * SR)
    rms, f1s, f2s = [], [], []
    xe = np.append(x[0], x[1:] - 0.63 * x[:-1])
    for s in range(0, len(x) - n, hop):
        fr = x[s:s + n]
        r = np.sqrt(np.mean(fr ** 2))
        rms.append(r)
        zc = np.mean(np.abs(np.diff(np.sign(fr)))) / 2
        f1 = f2 = np.nan
        if zc < 0.12:
            a = lpc(xe[s:s + n] * np.hamming(n), 14)
            roots = [z for z in np.roots(a) if np.imag(z) > 0]
            fr_bw = sorted((np.angle(z) * SR / (2 * np.pi), -SR / np.pi * np.log(abs(z))) for z in roots)
            fm = [f for f, b in fr_bw if 200 < f < 3500 and b < 400]
            if len(fm) >= 2:
                f1, f2 = fm[0], fm[1]
        f1s.append(f1)
        f2s.append(f2)
    rms = np.array(rms)
    f1s, f2s = np.array(f1s), np.array(f2s)
    strong = (rms > 0.35 * rms.max()) & ~np.isnan(f1s)
    w = rms[strong]
    f1m = float(np.sum(f1s[strong] * w) / np.sum(w)) if w.size else float("nan")
    # syllabes : bosses d'energie separees par un creux d'au moins 25 %
    sm = np.convolve(rms, np.ones(5) / 5, "same")
    peaks, last_min, up = 0, sm[0], False
    thr = 0.45 * sm.max()
    for k in range(1, len(sm) - 1):
        if sm[k] > sm[k - 1] and sm[k] >= sm[k + 1] and sm[k] > thr and (sm[k] - last_min) > 0.25 * sm.max():
            peaks += 1
            last_min = sm[k]
        last_min = min(last_min, sm[k])
    return {"f1": round(f1m), "syllabes": int(peaks), "duree": round(len(x) / SR, 2)}


def main():
    d = sys.argv[1]
    liste = json.load(open(os.path.join(d, "liste.json")))
    by = {}
    for it in liste:
        path = os.path.join(d, os.path.basename(it["fichier"]))
        if not os.path.exists(path):
            continue
        it.update(features(load(path)))
        by.setdefault((it["moteur"], it["voix"]), {})[it["id"]] = it
    res = []
    for (mot, voix), items in sorted(by.items()):
        if not all(k in items for k in ("bon1", "bon2", "faux")):
            continue
        bon = (items["bon1"]["f1"] + items["bon2"]["f1"]) / 2
        faux = items["faux"]["f1"]
        print(f"\n== {mot} / {voix} : temoins bon F1={bon:.0f} (qalam {items['bon1']['f1']}, aalam {items['bon2']['f1']}), "
              f"faux (ilm) F1={faux}, syllabes ilm={items['faux']['syllabes']}")
        for k in ("c1", "c2", "c3", "c4", "c5"):
            if k not in items:
                continue
            it = items[k]
            score = (it["f1"] - faux) / (bon - faux) if abs(bon - faux) > 40 else float("nan")
            verdict = "BON (a-lam)" if score > 0.6 else ("FAUX (ilm)" if score < 0.4 else "douteux")
            print(f"  {k} {it['texte']:8s} F1={it['f1']:5d} syll={it['syllabes']} duree={it['duree']}  score={score:.2f}  {verdict}")
            res.append({"moteur": mot, "voix": voix, "id": k, "texte": it["texte"], "score": round(score, 2), "verdict": verdict})
    json.dump(res, open(os.path.join(d, "verdicts.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

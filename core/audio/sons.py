#!/usr/bin/env python3
"""Banque de sons commune de la Content Factory (Red Kop, Kik vs Grip, Countryballs).

Deux sources seulement, toutes deux sans risque de reclamation :
  1. cc0/kenney/ : packs Kenney (CC0, domaine public, usage commercial permis). Provenance dans cc0/kenney/PROVENANCE.json.
  2. sons synthetises ici (riser, roulement, battement, whoosh, musique de fond) : code maison, propriete de Zak.
Aucun son copie d'une autre chaine. Ballandia (@PlayBallandia) fabrique ses sons par code (page credits de
playballandia.com) : on reproduit l'energie et le rythme avec nos propres sons, pas leurs fichiers.

Utilisation dans un moteur de rendu :
    from core.audio import sons
    m = sons.Mixeur(duree, profil="redkop")        # profil = correspondance evenement -> son (profils/<nom>.json)
    m.musique()                                     # musique de fond (synthese), baissee sous les effets
    m.evenement(1.0, "tic")                         # le moteur ajoute un evenement a chaque action visible
    m.evenement(3.0, "bonne_reponse")
    m.ecrire("piste.wav")                           # normalise, pret pour FFmpeg

  python3 sons.py catalogue      reconstruit catalogue.json (descripteurs mesures : duree, niveau, contour)
  python3 sons.py demo <profil>  video de demonstration : chaque evenement du profil, son nom a l'ecran
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SR = 48000
CATALOGUE = os.path.join(ICI, "catalogue.json")

# ----------------------------------------------------------------- categories (par nom de fichier Kenney)
REGLES = [
    ("tic", ["interface/tick_", "interface/click_0", "ui/click"]),
    ("bonne_reponse", ["interface/confirmation_", "digital/power_up_", "digital/pep_sound_", "digital/zap_three_tone_up", "digital/three_tone_"]),
    ("mauvaise_reponse", ["interface/error_", "digital/low_down", "digital/zap_three_tone_down", "digital/phaser_down_", "digital/low_three_tone"]),
    ("elimination", ["impact/impact_punch_heavy", "impact/impact_glass_heavy", "impact/impact_plate_heavy", "impact/impact_soft_heavy", "impact/impact_wood_heavy"]),
    ("apparition", ["interface/drop_", "interface/pluck_", "interface/bong_", "ui/rollover"]),
    ("transition", ["interface/maximize_", "interface/minimize_", "interface/scroll_", "digital/phase_jump_"]),
    ("question", ["interface/question_"]),
    ("glitch", ["interface/glitch_"]),
    ("selection", ["interface/select_", "interface/toggle_", "interface/switch_", "ui/switch"]),
    ("pas_course", ["impact/footstep_"]),
    ("cloche", ["impact/impact_bell_heavy", "impact/impact_metal_light"]),
    ("jingle_victoire", ["jingles/jingles_hit_", "jingles/jingles_steel_", "jingles/jingles_sax_", "jingles/jingles_pizzi_"]),
    ("jingle_retro", ["jingles/jingles_nes_"]),
    ("laser", ["digital/laser_", "digital/zap_"]),
]


def decode(path, sr=SR, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def descripteurs(x, sr=SR):
    if len(x) == 0:
        return {}
    peak = float(np.abs(x).max()) + 1e-9
    rms = float(np.sqrt(np.mean(x ** 2))) + 1e-9
    env = np.abs(x)
    attaque = int(np.argmax(env > peak * 0.5)) / sr
    n = max(1, len(x) // 6)

    def centroide(seg):
        if len(seg) < 256:
            return 0.0
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        f = np.fft.rfftfreq(len(seg), 1 / sr)
        return float((sp * f).sum() / (sp.sum() + 1e-9))

    debut, fin = centroide(x[:2 * n]), centroide(x[-2 * n:])
    contour = "monte" if fin > debut * 1.15 else ("descend" if fin < debut * 0.87 else "plat")
    return {"duree": round(len(x) / sr, 3), "pic_db": round(20 * np.log10(peak), 1), "rms_db": round(20 * np.log10(rms), 1),
            "attaque": round(attaque, 3), "centroide_hz": int(centroide(x)), "contour": contour}


def construire_catalogue():
    out = {}
    racine = os.path.join(ICI, "cc0", "kenney")
    prov = json.load(open(os.path.join(racine, "PROVENANCE.json")))
    for pack in sorted(os.listdir(racine)):
        d = os.path.join(racine, pack)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".ogg"):
                continue
            cle = f"{pack}/{f[:-4]}"
            cat = next((c for c, pref in REGLES if any(cle.startswith(p) for p in pref)), "autre")
            x = decode(os.path.join(d, f))
            out[cle] = {"fichier": f"cc0/kenney/{pack}/{f}", "categorie": cat, "licence": "CC0 1.0",
                        "source": prov[pack]["pack"], **descripteurs(x)}
    json.dump(out, open(CATALOGUE, "w"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(out), "sons", dict(Counter(v["categorie"] for v in out.values())))


# ----------------------------------------------------------------- synthese maison
def _env(n, a=0.004, d=8.0, sr=SR):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-d * t)


def _bruit(n, seed=1, lisse=1):
    x = np.random.default_rng(seed).standard_normal(n).astype(np.float32)
    if lisse > 1:
        x = np.convolve(x, np.ones(lisse, np.float32) / lisse, "same")
    return x


def synth(nom, duree=None, seed=1):
    """Sons faits en code (aucune licence a gerer)."""
    if nom == "whoosh":
        d = duree or 0.45
        n = int(d * SR)
        x = _bruit(n, seed, 18)
        ph = np.linspace(0, 1, n)
        # balayage : on melange deux bruits filtres differemment selon la position
        x2 = _bruit(n, seed + 1, 4)
        y = (1 - ph) * x + ph * x2
        return (0.9 * y * np.sin(np.pi * ph) ** 2).astype(np.float32)
    if nom == "riser":
        d = duree or 2.0
        t = np.arange(int(d * SR)) / SR
        f = 220 * (2 ** (2.2 * t / d))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        b = _bruit(len(t), seed, 6) * 0.35
        env = (t / d) ** 1.6
        return (0.35 * (s + b) * env).astype(np.float32)
    if nom == "roulement":  # roulement de caisse claire, crescendo
        d = duree or 1.6
        n = int(d * SR)
        y = np.zeros(n, np.float32)
        k = 0
        tt = 0.0
        while tt < d:
            i = int(tt * SR)
            hit = _bruit(int(0.06 * SR), seed + k, 2) * _env(int(0.06 * SR), 0.001, 45)
            g = 0.25 + 0.75 * (tt / d)
            y[i:i + len(hit)] += g * hit[:n - i]
            k += 1
            tt += max(0.028, 0.07 - 0.045 * tt / d)
        return 0.5 * y
    if nom == "battement":  # coeur, deux coups graves
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        y = np.zeros(n, np.float32)
        for t0, g in ((0.0, 1.0), (0.18, 0.7)):
            i = int(t0 * SR)
            m = int(0.16 * SR)
            tt = np.arange(m) / SR
            y[i:i + m] += g * np.sin(2 * np.pi * (60 - 20 * tt) * tt) * np.exp(-22 * tt)
        return 0.9 * y
    if nom == "tic_bois":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        return (0.6 * np.sin(2 * np.pi * 1800 * t) * np.exp(-90 * t) + 0.25 * _bruit(n, seed, 3) * np.exp(-160 * t)).astype(np.float32)
    raise KeyError(nom)


def musique(duree, bpm=128, energie=1.0, seed=7):
    """Boucle de jeu televise, tonalite la mineur : kick, claps, charleston, basse, arpege. Code maison."""
    beat = 60 / bpm
    n = int((duree + 1) * SR)
    y = np.zeros(n, np.float32)
    prog_ = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (130.8, 164.8, 196.0), (196.0, 246.9, 293.7)]

    def add(t, s, g=1.0):
        i = int(t * SR)
        if i < n:
            m = min(len(s), n - i)
            y[i:i + m] += g * s[:m]

    def ton(f, d, a, dec, tri=True):
        tt = np.arange(int(d * SR)) / SR
        ph = 2 * np.pi * f * tt
        s = 2 / np.pi * np.arcsin(np.sin(ph)) if tri else np.sin(ph)
        return (a * s * np.minimum(1, tt * 300) * np.exp(-dec * tt)).astype(np.float32)

    nb = int(duree / beat) + 1
    for b in range(nb):
        t = b * beat
        tt = np.arange(int(0.25 * SR)) / SR
        add(t, (0.55 * np.sin(2 * np.pi * (120 * tt - 150 * tt * tt)) * np.exp(-14 * tt)).astype(np.float32))
        hat = _bruit(int(0.05 * SR), seed + b, 1)
        hat = hat - np.convolve(hat, np.ones(8) / 8, "same")
        add(t + beat / 2, 0.16 * energie * hat * _env(len(hat), 0.0005, 70))
        if b % 2 == 1:
            clap = _bruit(int(0.12 * SR), seed + 1000 + b, 2) * _env(int(0.12 * SR), 0.001, 30)
            add(t, 0.22 * energie * clap)
        ch = prog_[(b // 8) % 4]
        add(t, ton(ch[0] / 2, beat * 0.95, 0.26, 4))
        add(t + beat / 2, ton(ch[0] / 2, beat * 0.45, 0.16, 7))
        for k in range(2):
            add(t + k * beat / 2, ton(ch[(b * 2 + k) % 3] * 2, beat * 0.42, 0.075 * energie, 9))
    fade = int(1.0 * SR)
    end = int(duree * SR)
    if end > fade:
        y[end - fade:end] *= np.linspace(1, 0, fade)
        y[end:] = 0
    return y[:end]


def robot(x, force=0.45, sr=SR):
    """Voix d'annonceur robotisee (code maison) : modulation en anneau, peigne metallique, grain.
    force 0 = voix naturelle, 0.3 = leger, 0.5 = net, 0.8 = tres robot."""
    if force <= 0:
        return x
    t = np.arange(len(x)) / sr
    ring = x * np.sin(2 * np.pi * 52 * t)
    y = (1 - 0.55 * force) * x + 0.55 * force * ring
    z = y.copy()
    for d_ms, g in ((4.0, 0.45), (8.5, 0.25)):
        d = int(d_ms / 1000 * sr)
        z[d:] += g * force * y[:-d]
    if force > 0.6:
        q = 2 ** (10 - int(4 * (force - 0.6) / 0.4))
        z = np.round(z * q) / q
    return (z / (np.abs(z).max() + 1e-9) * 0.95).astype(np.float32)


# ----------------------------------------------------------------- banque + mixeur
class Banque:
    def __init__(self):
        self.cat = json.load(open(CATALOGUE))
        self._cache = {}

    def charge(self, cle):
        if cle not in self._cache:
            if cle.startswith("synth:"):
                self._cache[cle] = synth(cle[6:])
            else:
                x = decode(os.path.join(ICI, self.cat[cle]["fichier"]))
                self._cache[cle] = x / (np.abs(x).max() + 1e-9)
        return self._cache[cle]


def pitch(x, demi_tons):
    if not demi_tons:
        return x
    r = 2 ** (demi_tons / 12)
    idx = np.arange(0, len(x) - 1, r)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)


class Mixeur:
    """Place les sons sur une piste a partir des evenements du moteur de rendu.
    profil : profils/<nom>.json -> {evenement: {"sons": [cle, ...], "gain": 0.8, "pitch": 0, "rotation": true}}
    Les variantes tournent d'un evenement a l'autre pour eviter un son repetitif."""

    def __init__(self, duree, profil="redkop", banque=None):
        self.duree = duree
        self.fx = np.zeros(int((duree + 2) * SR), np.float32)
        self.mus = np.zeros_like(self.fx)
        self.banque = banque or Banque()
        self.profil = json.load(open(os.path.join(ICI, "profils", profil + ".json")))
        self.compte = {}
        self.journal = []
        self.vox = np.zeros_like(self.fx)
        self._vcache = {}
        self._fin_voix = -1.0  # une seule voix a la fois : une phrase attend que la precedente soit finie

    def _place(self, buf, t, s, g):
        i = int(t * SR)
        if i >= len(buf) or t < 0:
            return
        m = min(len(s), len(buf) - i)
        buf[i:i + m] += g * s[:m]

    def evenement(self, t, nom, gain=1.0):
        p = self.profil["evenements"][nom]
        k = self.compte.get(nom, 0)
        self.compte[nom] = k + 1
        for j, couche in enumerate(p["couches"]):
            sons = couche["sons"]
            cle = sons[k % len(sons)] if couche.get("rotation", True) else sons[0]
            s = pitch(self.banque.charge(cle), couche.get("pitch", 0))
            self._place(self.fx, t + couche.get("decalage", 0.0), s, gain * couche.get("gain", 1.0))
            self.journal.append((round(t, 3), nom, cle))

    def parole(self, t, path, robot_force=None, tempo=None, gain=1.0):
        """Ligne de voix (fichier de la banque de voix de la marque), acceleree et robotisee selon le profil."""
        v = self.profil.get("voix", {})
        rf = v.get("robot", 0.45) if robot_force is None else robot_force
        tp = v.get("tempo", 1.08) if tempo is None else tempo
        k = (path, rf, tp)
        if k not in self._vcache:
            x = decode(path, af=f"atempo={tp}" if tp != 1 else None)
            x = x / (np.abs(x).max() + 1e-9)
            self._vcache[k] = robot(x, rf)
        t = max(t, self._fin_voix + 0.08)
        self._place(self.vox, t, self._vcache[k], gain * v.get("gain", 1.0))
        self._fin_voix = t + len(self._vcache[k]) / SR
        self.journal.append((round(t, 3), "voix", os.path.basename(path)))
        return len(self._vcache[k]) / SR

    def musique(self, bpm=None, energie=None, gain=None):
        m = self.profil.get("musique", {})
        x = musique(self.duree, bpm or m.get("bpm", 128), energie or m.get("energie", 1.0))
        self.mus[:len(x)] += x * (gain or m.get("gain", 0.5))

    def ecrire(self, path):
        # ducking : la musique baisse de ~6 dB quand un effet joue
        k = int(0.08 * SR)
        env = np.convolve(np.abs(self.fx), np.ones(k, np.float32) / k, "same")
        duck = 1.0 - 0.5 * np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
        envv = np.convolve(np.abs(self.vox), np.ones(k, np.float32) / k, "same")
        dv = np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
        # sous la voix : musique -9 dB, effets -4 dB, pour qu'on comprenne chaque mot
        y = self.fx * (1 - 0.35 * dv) + self.mus * duck * (1 - 0.65 * dv) + self.vox
        y = y[:int(self.duree * SR)]
        y = y / max(1.0, float(np.abs(y).max()) / 0.89)
        st = np.stack([y, y], 1)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((st * 32767).astype(np.int16).tobytes())
        return path

    ecrit = ecrire  # meme nom que l'ancien rk.Son


if __name__ == "__main__":
    if sys.argv[1:2] == ["catalogue"]:
        construire_catalogue()

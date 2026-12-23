"""Ambiance douce + whoosh aux changements de scene, mixes sous la voix."""
import json, sys
import numpy as np, soundfile as sf
SR = 24000
mode = sys.argv[1]
voix, sr = sf.read(f"voix_{mode}.wav", dtype="float32")
times = json.load(open(f"temps_{mode}.json"))
n = len(voix) + int(0.7 * SR)
t = np.arange(n) / SR
rs = np.random.RandomState(1)
# nappe d'accords (sinus + octave, attaque lente)
prog = ([57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]) if mode in ("psy", "ar", "rat") else ([50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55])
dur = 4.0 if mode in ("psy", "ar", "rat") else 5.0
pad = np.zeros(n, np.float32)
for i in range(int(n / SR / dur) + 1):
    a, b = int(i * dur * SR), min(n, int((i + 1) * dur * SR + 1.5 * SR))
    if a >= n:
        break
    seg = np.arange(b - a) / SR
    env = np.minimum(1, seg / 1.2) * np.minimum(1, np.maximum(0, (dur + 1.5 - seg) / 1.5))
    for m in prog[i % 4]:
        f = 440 * 2 ** ((m - 69) / 12)
        pad[a:b] += (np.sin(2 * np.pi * f * seg) + 0.25 * np.sin(2 * np.pi * 2 * f * seg)) * env
# petit battement en douceur
pulse = np.zeros(n, np.float32)
bpm = 92 if mode in ("psy", "ar", "rat") else 72
for k in range(int(t[-1] * bpm / 60)):
    a = int(k * 60 / bpm * SR)
    L = int(0.18 * SR)
    if a + L > n:
        break
    s = np.arange(L) / SR
    pulse[a:a + L] += np.sin(2 * np.pi * (60 - 30 * s) * s) * np.exp(-s * 22)
amb = 0.010 * pad / np.abs(pad).max() * 6 + 0.05 * pulse
# whoosh a chaque scene
wh = np.zeros(n, np.float32)
L = int(0.42 * SR)
s = np.arange(L) / SR
env = np.sin(np.pi * s / s[-1]) ** 2
for (t0, _) in times[1:]:
    a = int((t0 - 0.12) * SR)
    noise = rs.randn(L).astype(np.float32)
    # filtre passe-bas qui s'ouvre (moyenne glissante de longueur variable)
    out = np.convolve(noise, np.ones(6) / 6, mode="same") * env
    wh[a:a + L] += 0.05 * out
for s0 in json.load(open(f"punch_{mode}.json")):
    if True:
        a = int(s0 * SR)
        L2 = int(0.35 * SR)
        s2 = np.arange(L2) / SR
        th = np.sin(2 * np.pi * (70 - 35 * s2) * s2) * np.exp(-s2 * 9)
        wh[a:a + L2] += 0.22 * th[: max(0, min(L2, n - a))]
duck = np.ones(n, np.float32)
v = np.zeros(n, np.float32)
v[:len(voix)] = voix
muet = np.abs(voix).max() < 1e-4
if muet:  # pas de voix : musique plus forte + petit « pop » a chaque phrase
    for (c0, _, _) in json.load(open(f"caps_{mode}.json")):
        a = int(c0 * SR)
        L3 = int(0.09 * SR)
        s3 = np.arange(L3) / SR
        pop = np.sin(2 * np.pi * (900 - 2500 * s3) * s3) * np.exp(-s3 * 45)
        wh[a:a + L3] += 0.10 * pop[: max(0, min(L3, n - a))]
mix = v + amb * (1.5 if muet else 0.55) + wh
mix /= max(1.0, np.abs(mix).max() / 0.97)
sf.write(f"son_{mode}.wav", mix, SR)
print(mode, round(n / SR, 1))

"""Petite musique lo-fi au piano, 7 s, en boucle : Fmaj7 - Em7 - Dm7 - Cmaj7."""
import numpy as np, soundfile as sf
SR, DUR = 44100, 7.0
n = int(SR * DUR)
t = np.arange(n) / SR
rs = np.random.RandomState(4)
mix = np.zeros(n)


def f(m):
    return 440 * 2 ** ((m - 69) / 12)


def piano(m, start, length, vel=0.5):
    a = int(start * SR)
    L = min(int(length * SR), n - a)
    if L <= 0:
        return
    tt = np.arange(L) / SR
    fr = f(m)
    tone = np.zeros(L)
    for k, amp in ((1, 1.0), (2, 0.42), (3, 0.2), (4, 0.09), (5, 0.04)):
        tone += amp * np.sin(2 * np.pi * fr * k * tt * (1 + 0.0004 * k)) * np.exp(-tt * (1.6 + 0.9 * k))
    env = np.minimum(1, tt / 0.006) * (0.75 * np.exp(-tt * 2.2) + 0.25)
    env *= np.minimum(1, (L / SR - tt) / 0.08)
    mix[a:a + L] += vel * tone * env


CH = [(53, [57, 60, 64, 65]), (52, [55, 59, 62, 64]), (50, [53, 57, 60, 62]), (48, [52, 55, 59, 60])]
CD = DUR / 4
for i, (bass, notes) in enumerate(CH):
    s0 = i * CD
    piano(bass - 12, s0, CD, 0.55)
    piano(bass, s0, CD, 0.35)
    arp = [notes[0], notes[2], notes[3] + 12, notes[1] + 12]
    for j in range(4):
        piano(arp[j % 4], s0 + j * CD / 4, CD / 2, 0.22)
mel = [(72, 0.0), (71, 1.75), (69, 3.5), (67, 4.8), (67, 5.25)]
for m, st in mel:
    piano(m, st + 0.05, 1.4, 0.18)
# rythme doux
beat = 60 / 75
for b in range(int(DUR / beat) + 1):
    st = b * beat
    a = int(st * SR)
    if b % 2 == 0:
        L = int(0.3 * SR)
        tt = np.arange(L) / SR
        k = np.sin(2 * np.pi * (55 - 25 * tt) * tt) * np.exp(-tt * 14)
        mix[a:a + L] += 0.45 * k[: max(0, min(L, n - a))]
    else:
        L = int(0.18 * SR)
        nz = rs.randn(L) * np.exp(-np.arange(L) / SR * 25)
        nz = np.convolve(nz, np.ones(4) / 4, mode="same")
        mix[a:a + L] += 0.09 * nz[: max(0, min(L, n - a))]
    for h in (0, 0.5):
        ah = int((st + h * beat) * SR)
        L = int(0.05 * SR)
        hh = rs.randn(L) * np.exp(-np.arange(L) / SR * 90)
        hh = hh - np.convolve(hh, np.ones(3) / 3, mode="same")
        mix[ah:ah + L] += 0.05 * hh[: max(0, min(L, n - ah))]
# chaleur : passe-bas, reverb, craquements de vinyle
y = np.zeros(n)
alpha = 0.32
for i in range(1, n):
    y[i] = y[i - 1] + alpha * (mix[i] - y[i - 1])
ir_t = np.arange(int(0.9 * SR)) / SR
ir = rs.randn(len(ir_t)) * np.exp(-ir_t * 5.5)
ir /= np.abs(ir).sum() / 6
wet = np.convolve(y, ir)[:n]
out = 0.85 * y + 0.18 * wet
clicks = np.zeros(n)
for p in rs.randint(0, n, 40):
    clicks[p] = rs.uniform(-0.15, 0.15)
out += clicks + rs.randn(n) * 0.004
out[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
out[-int(0.25 * SR):] *= np.linspace(1, 0.3, int(0.25 * SR))
out = out / np.abs(out).max() * 0.85
sf.write("musique7.wav", np.stack([out, out], 1), SR)
print("ok", round(len(out) / SR, 2))

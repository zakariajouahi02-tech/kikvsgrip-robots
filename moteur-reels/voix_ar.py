"""Voix Brian (vidIQ, une ligne par segment) -> temps, sous-titres, chocs, comme voix_gen.py. Usage : python3 voix_brian.py <mode>"""
import importlib, json, subprocess, sys
import numpy as np, soundfile as sf
mode = sys.argv[1]
M = importlib.import_module("scripts_" + mode)
SRC = getattr(M, mode.upper()); FR = [s.lstrip("+-") + " || " for segs, _, _ in SRC for s in segs if s not in ("/", "//")]
import os
SR, TEMPO = 24000, float(os.environ.get("TEMPO", "1.1"))
def load(i):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"bri_{mode}/{i:02d}.mp3", "-af", f"atempo={TEMPO}",
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(out, np.float32).copy()
    nz = np.where(np.abs(a) > 0.01)[0]
    return a[max(0, nz[0] - 400): nz[-1] + 1200] if len(nz) else a
parts, times, caps, punch, t = [np.zeros(int(SR * 0.1), np.float32)], [], [], [], 0.1
fr, k = iter(FR), 0
for segs, _, _ in SRC:
    t_line = t
    for sg in segs:
        if sg in ("/", "//"):
            p = 0.12 if sg == "/" else 0.35
            parts.append(np.zeros(int(SR * p), np.float32)); t += p; continue
        a = load(k); k += 1
        if sg[0] == "-":
            punch.append(round(t, 3))
        caps.append([round(t, 3), round(t + len(a) / SR, 3), next(fr)])
        parts.append(a); t += len(a) / SR
        parts.append(np.zeros(int(SR * 0.05), np.float32)); t += 0.05
    times.append([round(t_line, 3), round(t, 3)])
    parts.append(np.zeros(int(SR * 0.18), np.float32)); t += 0.18
audio = np.concatenate(parts); audio /= max(1.0, np.abs(audio).max() / 0.97)
sf.write(f"voix_{mode}.wav", audio, SR)
json.dump(times, open(f"temps_{mode}.json", "w")); json.dump(caps, open(f"caps_{mode}.json", "w"), ensure_ascii=False)
json.dump(punch, open(f"punch_{mode}.json", "w"))
print(mode, round(len(audio) / SR, 1), "s")
st = 0
for i, ((a, b), (_, _, sid)) in enumerate(zip(times, SRC)):
    s0 = a - 0.05 if i else 0
    print(sid, round(b - s0, 2), [round(c[0] - s0, 2) for c in caps if a - 0.01 <= c[0] <= b + 0.01])

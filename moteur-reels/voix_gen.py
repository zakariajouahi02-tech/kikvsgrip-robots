"""Voix de « Same salary » (Kokoro, George rapide) + temps, sous-titres en francais, chocs."""
import json

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

import importlib, sys
mode = sys.argv[1]
M = importlib.import_module("scripts_" + mode)
SRC, FR = getattr(M, mode.upper()), M.FR

D = "/home/claude/proto/voixproto/"
k = Kokoro(D + "kokoro-v1.0.onnx", D + "voices-v1.0.bin")
SR, VOICE = 24000, "bm_george"
SPEED = {"+": 1.2, "-": 1.02, "": 1.12}
parts, times, caps, punch, t = [np.zeros(int(SR * 0.1), np.float32)], [], [], [], 0.1
fr = iter(FR)
for segs, _, _ in SRC:
    t_line = t
    for sg in segs:
        if sg in ("/", "//"):
            p = 0.14 if sg == "/" else 0.4
            parts.append(np.zeros(int(SR * p), np.float32))
            t += p
            continue
        m = sg[0] if sg[0] in "+-" else ""
        txt = sg.lstrip("+-")
        a, _ = k.create(txt, voice=VOICE, speed=SPEED[m], lang="en-us")
        a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - 500): nz[-1] + 1500]
        if m == "-":
            a *= 1.15
            punch.append(round(t, 3))
        caps.append([round(t, 3), round(t + len(a) / SR, 3), next(fr)])
        parts.append(a)
        t += len(a) / SR
    times.append([round(t_line, 3), round(t, 3)])
    parts.append(np.zeros(int(SR * 0.22), np.float32))
    t += 0.22
assert next(fr, None) is None, "FR et segments ne correspondent pas"
audio = np.concatenate(parts)
audio /= max(1.0, np.abs(audio).max() / 0.97)
sf.write(f"voix_{mode}.wav", audio, SR)
json.dump(times, open(f"temps_{mode}.json", "w"))
json.dump(caps, open(f"caps_{mode}.json", "w"), ensure_ascii=False)
json.dump(punch, open(f"punch_{mode}.json", "w"))
print(mode, round(len(audio) / SR, 1), "s")
for (a, b), (_, _, sid) in zip(times, SRC):
    print(sid, a, b, round(b - a, 2))

import json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scripts_rat import RAT
D = "/home/claude/proto/voixproto/"
k = Kokoro(D + "kokoro-v1.0.onnx", D + "voices-v1.0.bin")
SR, VOICE = 24000, (sys.argv[1] if len(sys.argv) > 1 else "am_michael")
SPEED = {"+": 1.12, "-": 0.86, "": 1.0}
parts, times, caps, punch, t = [np.zeros(int(SR * 0.12), np.float32)], [], [], [], 0.12
for segs, _, _ in RAT:
    t_line = t
    for sg in segs:
        if sg in ("/", "//"):
            p = 0.2 if sg == "/" else 0.55
            parts.append(np.zeros(int(SR * p), np.float32))
            t += p
            continue
        m = sg[0] if sg[0] in "+-" else ""
        txt = sg.lstrip("+-")
        a, _ = k.create(txt, voice=VOICE, speed=SPEED[m], lang="en-us")
        a = a.astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a = a[max(0, nz[0] - 600): nz[-1] + 1800]
        if m == "-":
            a *= 1.18
            punch.append(round(t, 3))
        caps.append([round(t, 3), round(t + len(a) / SR, 3), txt])
        parts.append(a)
        t += len(a) / SR
    times.append([round(t_line, 3), round(t, 3)])
    parts.append(np.zeros(int(SR * 0.3), np.float32))
    t += 0.3
audio = np.concatenate(parts)
audio /= max(1.0, np.abs(audio).max() / 0.97)
sf.write("voix_rat.wav", audio, SR)
json.dump(times, open("temps_rat.json", "w"))
json.dump(caps, open("caps_rat.json", "w"))
json.dump(punch, open("punch_rat.json", "w"))
print("rat", round(len(audio) / SR, 1), "s")

import json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from scripts import PSY, HIST
D = "/home/claude/proto/voixproto/"
k = Kokoro(D + "kokoro-v1.0.onnx", D + "voices-v1.0.bin")
VOICE, SPEED, GAP = sys.argv[1] if len(sys.argv) > 1 else "am_michael", 1.0, 0.28
for name, lines in (("psy", PSY), ("hist", HIST)):
    parts, times, t = [np.zeros(int(24000 * 0.15), dtype=np.float32)], [], 0.15
    for txt, _, _ in lines:
        a, sr = k.create(txt, voice=VOICE, speed=SPEED, lang="en-us")
        a = a.astype(np.float32)
        times.append([round(t, 3), round(t + len(a) / sr, 3)])
        t += len(a) / sr + GAP
        parts += [a, np.zeros(int(sr * GAP), dtype=np.float32)]
    audio = np.concatenate(parts)
    sf.write(f"voix_{name}.wav", audio, 24000)
    json.dump(times, open(f"temps_{name}.json", "w"))
    print(name, round(len(audio) / 24000, 1), "s")

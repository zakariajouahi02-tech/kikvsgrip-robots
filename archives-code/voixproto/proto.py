import re, sys
import numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/proto/tx")
from argentina_script import LINES
from kokoro_onnx import Kokoro
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
print(sorted(k.get_voices()))
COMBOS = {"kokoro_A": {"Kik": ("af_heart", 1.08), "Grip": ("am_fenrir", 0.95)},
          "kokoro_B": {"Kik": ("af_bella", 1.08), "Grip": ("bm_george", 0.95)}}
for name, voix in COMBOS.items():
    parts = []
    for who, text in LINES[:6]:
        clean = re.sub(r"\[[^\]]*\]\s*", "", text).strip()
        v, sp = voix[who]
        a, sr = k.create(clean, voice=v, speed=sp, lang="en-us")
        parts += [a, np.zeros(int(sr * 0.25), dtype=a.dtype)]
    sf.write(name + ".wav", np.concatenate(parts), sr)
    print(name, round(sum(len(p) for p in parts) / sr, 1), "s")

"""Sans voix : temps de lecture par phrase -> temps, sous-titres (anglais || francais), chocs, voix muette."""
import importlib, json, sys
import numpy as np, soundfile as sf
mode = sys.argv[1]
M = importlib.import_module("scripts_" + mode)
SRC, FR = getattr(M, mode.upper()), getattr(M, "FR", None) or [""] * 999
SR = 24000
fr = iter(FR)
times, caps, punch, t = [], [], [], 0.25
for segs, _, _ in SRC:
    t0 = t
    for sg in segs:
        if sg in ("/", "//"):
            t += 0.25 if sg == "/" else 0.5
            continue
        txt = sg.lstrip("+-")
        d = min(3.6, max(1.3, 0.6 + 0.30 * len(txt.split())))
        if sg[0] == "-":
            punch.append(round(t, 3))
            d += 0.2
        caps.append([round(t, 3), round(t + d, 3), f"{txt} || {next(fr)}"])
        t += d
    times.append([round(t0, 3), round(t, 3)])
    t += 0.2
sf.write(f"voix_{mode}.wav", np.zeros(int(t * SR), np.float32), SR)
json.dump(times, open(f"temps_{mode}.json", "w")); json.dump(caps, open(f"caps_{mode}.json", "w"), ensure_ascii=False)
json.dump(punch, open(f"punch_{mode}.json", "w"))
print(mode, round(t, 1), "s")
for i, ((a, b), (_, _, sid)) in enumerate(zip(times, SRC)):
    s0 = a - 0.05 if i else 0
    print(sid, round(b - s0, 2), [round(c[0] - s0, 2) for c in caps if a - 0.01 <= c[0] <= b + 0.01])

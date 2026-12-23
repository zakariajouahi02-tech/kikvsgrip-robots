"""Planche d'images fixes : 2 images par scene (debut + fin). Usage : python3 planche_auto.py <mode>"""
import json, os, subprocess, sys, glob
import cv2, numpy as np
mode = sys.argv[1]
times = json.load(open(f"temps_{mode}.json"))
ts = []
for i, (a, b) in enumerate(times):
    s0 = 0 if i == 0 else a - 0.05
    ts += [round(s0 + 0.45, 2), round(b - 0.15, 2)]
for f in glob.glob(f"still_{mode}_p1_*.jpg"):
    os.remove(f)
env = dict(os.environ, THEME="p1", STILLS=",".join(map(str, ts)))
subprocess.run(["python3", "anim.py", mode], env=env, check=True)
fs = sorted(glob.glob(f"still_{mode}_p1_*.jpg"), key=lambda f: float(f.split("_")[-1][:-4]))
ims = [cv2.resize(cv2.imread(f), (216, 384)) for f in fs]
while len(ims) % 10:
    ims.append(np.zeros_like(ims[0]))
rows = [np.hstack(ims[i:i + 10]) for i in range(0, len(ims), 10)]
cv2.imwrite(f"planche_{mode}.jpg", np.vstack(rows))
print(len(fs), "images")

"""Rend toutes les vues 3D des persos (sans visage) : tetes par angle, corps par pose et angle, Ramzo, la loupe."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image

OUT = "/home/claude/proto/brand/spr"
os.makedirs(OUT, exist_ok=True)
SC = 600.0                     # pixels par unite (les enfants font ~0.9 unite)
C8 = math.cos(math.radians(8))
HY = 0.693


def pam(path):
    raw = open(path, "rb").read()
    i = raw.index(b"ENDHDR\n") + 7
    hdr = raw[:i].decode().split()
    w, h = int(hdr[hdr.index("WIDTH") + 1]), int(hdr[hdr.index("HEIGHT") + 1])
    return Image.fromarray(np.frombuffer(raw[i:], np.uint8).reshape(h, w, 4), "RGBA")


def render(name, char, part, pose, yaw, W, H, ox, oy, sc=SC):
    tmp = f"/tmp/{name}.pam"
    subprocess.run(["./spr3d", char, part, pose, str(yaw), str(W), str(H), str(sc), str(ox), str(oy), tmp], check=True)
    pam(tmp).save(os.path.join(OUT, name + ".png"))
    os.remove(tmp)


jobs = []
HEAD_YAWS = list(range(-40, 41, 10))
BODY_YAWS = [-20, -10, 0, 10, 20]
# tete : centre de la tete au pixel (240, 240)
for ch in ("rami", "rima"):
    for y in HEAD_YAWS:
        jobs.append((f"{ch}_head_{y}", ch, "head", "idle", y, 480, 460, 240, 240 + HY * C8 * SC))
    poses = ["idle", "cheer", "point_r" if ch == "rima" else "point_l", "think_r" if ch == "rima" else "think_l"]
    for p in poses:
        for y in BODY_YAWS:
            jobs.append((f"{ch}_body_{p}_{y}", ch, "body", p, y, 520, 520, 260, 505))
for p in ("idle", "cheer"):
    for y in HEAD_YAWS:
        jobs.append((f"ramzo_{p}_{y}", "ramzo", "all", p, y, 420, 420, 210, 215 + 0.42 * C8 * SC))
jobs.append(("loupe", "loupe", "all", "idle", 0, 560, 660, 230, 340))
only = sys.argv[1:]
for j in jobs:
    if only and not any(j[0].startswith(o) for o in only):
        continue
    render(*j)
meta = {"sc": SC, "head_yaws": HEAD_YAWS, "body_yaws": BODY_YAWS, "head_center": [240, 240], "body_feet": [260, 505],
        "ramzo_center": [210, 215], "loupe_center": [230, 340], "loupe_R": 0.30 * SC}
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
print(len(jobs), "vues")

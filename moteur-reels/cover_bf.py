"""Couvertures des deux reels Red Kop (question, jamais la reponse). Usage : python3 cover_bf.py voisin|bureau"""
import importlib
import json
import os
import sys

mode = sys.argv[1]
theme = "jour" if mode in ("voisin", "portes") else ("clair" if mode in ("fardeau", "feux") else "nuit")
os.environ["THEME"] = theme
import cairocffi as cairo  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import anim as A  # noqa: E402

A.THEME = theme
W, H = A.W, A.H
SR = importlib.import_module("scenes_" + mode)
caps = json.load(open(f"caps_{mode}.json"))
times = json.load(open(f"temps_{mode}.json"))
SR.SEG = [c0 for (c0, _, _) in caps if c0 <= times[0][1] + 0.01]
lt = {"voisin": 1.5, "bureau": 0.45, "batterie": 2.8, "portes": 1.5, "fardeau": 1.5, "feux": 1.5}[mode]
base = SR.fond_scene("hook").copy() if hasattr(SR, "fond_scene") else A.fond()
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(surf)
c.translate(0, 60)
SR.scene(c, "hook", lt, lt)
surf.flush()
arr = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
a = arr[:, :, 3]
sm = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5)
gl = cv2.resize(sm, (W, H))
if theme in ("jour", "clair"):
    sh = np.zeros_like(gl)
    sh[18:, 12:] = gl[:-18, :-12]
    base = cv2.subtract(base, cv2.multiply(cv2.merge([sh, sh, sh]), (0.32, 0.36, 0.42, 0), scale=1.0))
else:
    base = cv2.add(base, cv2.multiply(cv2.merge([gl, gl, gl]), (1.0, 0.85, 0.40, 0), scale=1.1))
base = cv2.add(cv2.multiply(base, cv2.merge([255 - a] * 3), scale=1 / 255.0), arr[:, :, :3])
im = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB)).convert("RGBA")
t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(t)
if mode == "voisin":
    lines = [("HE LAUGHED", 150, 220, (255, 255, 255)), ("ALL SUMMER.", 150, 380, (255, 255, 255)),
             ("WHO LAUGHED LAST?", 112, 540, (255, 201, 58))]
elif mode == "bureau":
    lines = [("HE STOLE HIS", 150, 220, (255, 255, 255)), ("IDEAS FOR A YEAR.", 118, 380, (255, 255, 255)),
             ("THEN ONE QUESTION...", 108, 530, (255, 201, 58))]
elif mode == "batterie":
    lines = [("EVERYBODY LOVES", 130, 220, (255, 255, 255)), ("HIM AT WORK.", 130, 370, (255, 255, 255)),
             ("WHAT DID HIS SON DRAW?", 100, 520, (255, 201, 58))]
elif mode == "fardeau":
    lines = [("SHE HAD NO IDEA", 140, 220, (255, 255, 255)), ("WHAT HE WAS", 140, 370, (255, 255, 255)),
             ("CARRYING...", 130, 520, (255, 201, 58))]
elif mode == "feux":
    lines = [("FIREWORKS", 150, 220, (255, 255, 255)), ("OR CAMPFIRE?", 140, 370, (255, 255, 255)),
             ("ONLY ONE SURVIVED 10 YEARS", 84, 520, (255, 201, 58))]
else:
    lines = [("TWO FRIENDS.", 150, 220, (255, 255, 255)), ("TWO DOORS.", 150, 380, (255, 255, 255)),
             ("WHICH ONE WOULD YOU PICK?", 92, 530, (255, 201, 58))]
for txt, size, y, col in lines:
    f = ImageFont.truetype(A.ANTON, size)
    while d.textlength(txt, font=f) > 1000:
        size -= 6
        f = ImageFont.truetype(A.ANTON, size)
    d.text((W / 2, y), txt, font=f, fill=col + (255,), anchor="mm", stroke_width=12, stroke_fill=(17, 18, 28, 255))
if theme == "nuit":
    g = t.split()[3].filter(ImageFilter.GaussianBlur(16))
    glow = Image.new("RGBA", (W, H), (255, 201, 58, 0))
    glow.putalpha(g.point(lambda v: min(255, int(v * 0.7))))
    im = Image.alpha_composite(im, glow)
im = Image.alpha_composite(im, t).convert("RGB")
name = {"voisin": "Who Laughed Last (style jour)", "bureau": "The Quiet Guy (style nuit)",
        "batterie": "Who Gets Your 100 (style nuit)", "portes": "Two Doors (style jour)",
        "fardeau": "He Carried It Alone (couple)", "feux": "Fireworks or Campfire (couple)"}[mode]
out = f"/home/claude/Red Kop - couverture {name}.jpg"
im.save(out, quality=92)
print(out)

#!/usr/bin/env python3
"""
Anna Recipes : fabrique un Reel de recette en photos IA realistes, 100 % gratuit.

1. Ecrit une description de photo pour chaque plan : plat fini, ingredients, chaque etape, plat servi.
2. Demande les photos a Pollinations (gratuit, sans cle), une a la fois avec une pause.
3. Anime chaque photo (zoom lent, fondu), ajoute un texte sobre et une musique douce generee ici
   (aucun droit d'auteur).

Usage :
  python recettes/anna_ai.py --json build/recipe.json -o build/episode.mp4 --work build/tmp
  python recettes/anna_ai.py --json build/recipe.json -o test.mp4 --images dossier   (photos deja faites)
  python recettes/anna_ai.py --json build/recipe.json --prompts-only                 (voir les descriptions)

Variables d'environnement (optionnelles) :
  POLLINATIONS_TOKEN  cle d'un compte gratuit enter.pollinations.ai : plus rapide et sans filigrane
  POLLI_GAP           secondes entre deux photos (defaut 17)
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import wave
from urllib.parse import quote

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H, FPS = 1080, 1920, 30
GEN_W, GEN_H = 576, 1024
CANVAS = 1.16           # marge autour du cadre pour le zoom lent
CW, CH = round(W * CANVAS), round(H * CANVAS)
XFADE = 9               # images de fondu entre deux plans
SAFE_R = 930            # a droite, Facebook met ses boutons : le texte s'arrete ici
BOTTOM = 1480           # en bas, Facebook met la legende : le texte s'arrete ici

SERIF, SEMI, MED = "DMSerifDisplay-Regular.ttf", "Poppins-SemiBold.ttf", "Poppins-Medium.ttf"
CREAM, INK, WHITE = (251, 246, 238), (33, 27, 23), (255, 255, 255)
ACCENT = {"christmas": (176, 38, 44), "winter": (146, 86, 58), "any": (192, 96, 56)}

STYLE = ("professional food photography, photorealistic, natural soft window light, shallow depth of field, "
         "appetizing, rich textures, high detail, warm tones, vertical composition, "
         "no text, no letters, no watermark, no logo")
MOOD = {"christmas": "cozy Christmas kitchen, subtle festive decor, warm fairy lights softly blurred in the background",
        "winter": "cozy winter kitchen, soft warm light",
        "any": "bright cozy home kitchen"}
ACTION = {
    "mix": "hands mixing the ingredients in a large ceramic bowl with a whisk",
    "microwave": "a glass bowl of smooth melted ingredients being stirred with a spatula",
    "pour": "pouring the mixture from a bowl into a pan",
    "bake": "a baking pan in a warm glowing oven, golden and bubbling",
    "chill": "the dish setting on a tray, cool and glossy, freshly chilled",
    "fry": "cooking in a cast iron skillet on the stove, sizzling",
    "boil": "a pot on the stove with gentle steam rising",
    "blend": "ingredients being crushed in a food processor",
    "layer": "layering the ingredients in a glass dish",
    "shape": "hands shaping the mixture into small portions on parchment paper",
    "spread": "spreading the mixture evenly with an offset spatula on a parchment-lined tray",
    "top": "hands sprinkling the toppings over the dish",
    "arrange": "arranging the pieces neatly on a serving board",
    "serve": "plating the dish, ready to serve",
}
PROPER = {"oreo": "Oreo", "oreos": "Oreos", "nutella": "Nutella", "parmesan": "Parmesan", "rice": "rice"}


# ---------------------------------------------------------------- textes

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def sentence(s):
    words = [PROPER.get(w, w) for w in re.sub(r"\s+", " ", (s or "").strip().lower()).split(" ")]
    s = " ".join(words)
    return s[:1].upper() + s[1:]


def title(s):
    small = {"and", "or", "with", "in", "of", "a", "the", "for", "to", "on"}
    out = []
    for i, w in enumerate((s or "").lower().split()):
        if w in PROPER:
            out.append(PROPER[w])
        elif "-" in w:
            out.append("-".join(p.capitalize() for p in w.split("-")))
        elif i and w in small:
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def wrap(text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if not cur or fnt.getlength(t) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(text, name, sizes, maxw, maxlines):
    for s in sizes:
        f = font(name, s)
        lines = wrap(text, f, maxw)
        if len(lines) <= maxlines and all(f.getlength(x) <= maxw for x in lines):
            return f, s, lines
    f = font(name, sizes[-1])
    return f, sizes[-1], wrap(text, f, maxw)


def tracked_len(text, fnt, track):
    return sum(fnt.getlength(c) for c in text) + track * max(0, len(text) - 1)


def tracked(d, x, y, text, fnt, fill, track):
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill, anchor="ls")
        x += fnt.getlength(c) + track


def shadow_text(layer, items, fnt, fill, alpha=150, blur=9):
    """items : liste de (x, ligne_de_base, texte)."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    for x, y, t in items:
        d.text((x + 2, y + 4), t, font=fnt, fill=(0, 0, 0, alpha), anchor="ls")
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    d = ImageDraw.Draw(layer)
    for x, y, t in items:
        d.text((x, y), t, font=fnt, fill=fill, anchor="ls")


def scrim(y0, y1, a_max, top=False):
    t = np.clip((np.arange(H) - y0) / float(y1 - y0), 0, 1)
    if top:
        t = 1 - t
    a = (t ** 1.5 * a_max * 255).astype(np.uint8)
    g = np.zeros((H, W, 4), np.uint8)
    g[..., 3] = a[:, None]
    return Image.fromarray(g, "RGBA")


def card(layer, box, radius=34, alpha=242):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 12, box[2], box[3] + 12), radius, fill=(0, 0, 0, 80))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius, fill=CREAM + (alpha,))


def pill(layer, x, y_bottom, text, acc):
    f = font(SEMI, 30)
    tw = tracked_len(text, f, 3)
    box = (x, y_bottom - 60, x + tw + 52, y_bottom)
    ImageDraw.Draw(layer).rounded_rectangle(box, 30, fill=acc + (255,))
    tracked(ImageDraw.Draw(layer), x + 26, y_bottom - 19, text, f, WHITE, 3)


def brand(layer):
    f = font(MED, 28)
    text = "ANNA RECIPES"
    x = (W - tracked_len(text, f, 7)) / 2
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tracked(ImageDraw.Draw(sh), x + 1, 214, text, f, (0, 0, 0, 160), 7)
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    tracked(ImageDraw.Draw(layer), x, 212, text, f, (255, 255, 255, 235), 7)


def label(ing):
    s = sentence(ing["label"])
    return s.replace(" tsp", " tsp").replace(" oz ", " oz ")


# ---------------------------------------------------------------- calques de texte

def ov_hero(rec, acc):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    L.alpha_composite(scrim(760, 1560, 0.80))
    L.alpha_composite(scrim(0, 330, 0.40, top=True))
    brand(L)
    name = title(rec["name"])
    f, size, lines = fit(name, SERIF, [128, 116, 104], SAFE_R - 70, 2)
    if len(lines) > 2:
        f, size, lines = fit(name, SERIF, [124, 112, 100, 90], SAFE_R - 70, 3)
    lh = int(size * 1.02)
    base = [BOTTOM - (len(lines) - 1 - i) * lh for i in range(len(lines))]
    shadow_text(L, [(70, y, t) for y, t in zip(base, lines)], f, WHITE)
    tag = " · ".join(x for x in (rec.get("hook", "").upper(), rec.get("time", "").upper()) if x)
    if tag:
        pill(L, 72, base[0] - int(size * 0.92) - 26, tag, acc)
    return L


def ov_ingredients(rec, acc):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    items = [label(i) for i in rec["ingredients"]]
    x0, x1, pad = 50, SAFE_R + 20, 56
    fh = font(SERIF, 72)
    size = 44 if len(items) <= 5 else 40 if len(items) <= 7 else 34
    fi = font(MED, size)
    rows = []
    for it in items:
        rows.append(wrap(it, fi, x1 - x0 - pad * 2 - 30))
    lh = int(size * 1.5)
    height = pad + 72 + 34 + sum(len(r) for r in rows) * lh + 10 * (len(rows) - 1) + pad - 14
    top = BOTTOM - height
    card(L, (x0, top, x1, BOTTOM))
    d = ImageDraw.Draw(L)
    d.text((x0 + pad, top + pad + 60), "You'll need", font=fh, fill=INK, anchor="ls")
    y = top + pad + 72 + 34 + lh - 12
    for r in rows:
        d.ellipse((x0 + pad, y - size * 0.42 - 7, x0 + pad + 14, y - size * 0.42 + 7), fill=acc)
        for k, line in enumerate(r):
            d.text((x0 + pad + 30, y + k * lh), line, font=fi, fill=INK, anchor="ls")
        y += len(r) * lh + 10
    return L


def ov_step(rec, i, step, total, acc):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, x1, pad = 50, SAFE_R + 20, 56
    f, size, lines = fit(sentence(step["text"]), SERIF, [80, 72, 64, 58], x1 - x0 - pad * 2, 3)
    lh = int(size * 1.08)
    fl = font(SEMI, 28)
    height = pad + 30 + 26 + len(lines) * lh + pad - 18
    top = BOTTOM - height
    card(L, (x0, top, x1, BOTTOM))
    d = ImageDraw.Draw(L)
    tracked(d, x0 + pad, top + pad + 26, f"STEP {i} OF {total}", fl, acc, 4)
    y = top + pad + 30 + 26 + lh - 8
    for line in lines:
        d.text((x0 + pad, y), line, font=f, fill=INK, anchor="ls")
        y += lh
    return L


def ov_final(rec, acc):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    L.alpha_composite(scrim(700, 1500, 0.82))
    d = ImageDraw.Draw(L)
    # petit signet
    bx, by = 72, 1060
    d.polygon([(bx, by), (bx + 52, by), (bx + 52, by + 74), (bx + 26, by + 54), (bx, by + 74)], fill=acc)
    f = font(SERIF, 108)
    shadow_text(L, [(70, 1268, "Save this recipe")], f, WHITE)
    f2 = font(MED, 40)
    shadow_text(L, [(72, 1336, "Full recipe in the caption")], f2, (255, 255, 255, 235), alpha=120, blur=6)
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((72, 1376, 232, 1382), 3, fill=acc)
    f3 = font(MED, 36)
    lines = wrap("Follow Anna Recipes for more easy recipes", f3, SAFE_R - 72)
    shadow_text(L, [(72, 1440 + k * 50, t) for k, t in enumerate(lines)], f3, (255, 255, 255, 235), alpha=120, blur=6)
    return L


# ---------------------------------------------------------------- photos IA

def plan(rec):
    name = rec["name"].lower()
    mood = MOOD.get(rec.get("season", "any"), MOOD["any"])
    ings = ", ".join(i["label"].lower() for i in rec["ingredients"])
    shots = [{"kind": "hero", "dur": 3.0, "motion": "in",
              "prompt": f"{name}, the finished dish beautifully presented, close-up hero shot, {mood}, {STYLE}"},
             {"kind": "ingredients", "dur": min(5.0, 3.2 + 0.25 * len(rec["ingredients"])), "motion": "down",
              "prompt": f"overhead flat lay of the raw ingredients for {name}: {ings}, each in small bowls, "
                        f"neatly arranged on a light marble countertop, {STYLE}"}]
    motions = ["out", "up", "in", "left", "down", "right"]
    for k, s in enumerate(rec["steps"]):
        what = ACTION.get(s.get("action"), "a home cook preparing the dish")
        desc = (s.get("desc") or sentence(s["text"])).rstrip(".")
        shots.append({"kind": "step", "dur": 2.8, "motion": motions[k % len(motions)], "step": k,
                      "prompt": f"cooking step for {name}: {what}. {desc}. Close-up, a home cook's hands, "
                                f"{mood}, {STYLE}"})
    shots.append({"kind": "final", "dur": 3.4, "motion": "in",
                  "prompt": f"{name} served and ready to eat, shot at a 45 degree angle, inviting table setting "
                            f"with plates and linen napkins, {mood}, {STYLE}"})
    return shots


def seed_for(rec, k):
    return int(hashlib.md5(rec["id"].encode()).hexdigest()[:6], 16) % 900000 + 1000 + k * 7


def fetch(prompt, seed, path, token):
    url = (f"https://image.pollinations.ai/prompt/{quote(prompt, safe='')}"
           f"?width={GEN_W}&height={GEN_H}&seed={seed}&model=flux&nologo=true&private=true&enhance=false")
    headers = {"User-Agent": "anna-recipes-robot/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(6):
        try:
            r = requests.get(url, headers=headers, timeout=240)
            ok = r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) > 15000
            if ok:
                with open(path, "wb") as fh:
                    fh.write(r.content)
                Image.open(path).verify()
                return True
            print(f"  essai {attempt + 1} : reponse {r.status_code} {r.headers.get('content-type')} {len(r.content)} octets")
            wait = 35 * (attempt + 1) if r.status_code == 429 else 15 * (attempt + 1)
        except Exception as e:
            print(f"  essai {attempt + 1} : {e}")
            wait = 15 * (attempt + 1)
        time.sleep(wait)
    return False


def get_images(rec, shots, work, token, gap):
    paths = []
    for k, s in enumerate(shots):
        p = os.path.join(work, f"photo_{k:02d}_{s['kind']}.jpg")
        if os.path.exists(p) and os.path.getsize(p) > 15000:
            paths.append(p)
            continue
        if k:
            time.sleep(gap)
        t0 = time.time()
        print(f"Photo {k + 1}/{len(shots)} ({s['kind']})...")
        paths.append(p if fetch(s["prompt"], seed_for(rec, k), p, token) else None)
        print(f"  {'ok' if paths[-1] else 'ECHEC'} en {time.time() - t0:.0f} s")
    if not paths[0]:
        sys.exit("Pollinations n'a pas donne la photo du plat : rien n'est publie, le robot reessaiera.")
    if sum(1 for p in paths if p) < (len(paths) + 1) // 2:
        sys.exit("Pollinations a donne trop peu de photos : rien n'est publie, le robot reessaiera.")
    for k in range(len(paths)):
        if not paths[k]:   # photo manquante : on reprend la precedente (cadrage different)
            paths[k] = paths[k - 1] if k else paths[0]
    return paths


def prep(path, watermark):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if watermark:  # filigrane du niveau gratuit en bas : on le coupe
        h = int(h * 0.93)
    nw, nh = (int(h * 9 / 16), h) if w * 16 > h * 9 else (w, int(w * 16 / 9))
    x0 = (w - nw) // 2
    im = im.crop((x0, 0, x0 + nw, nh)).resize((CW, CH), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    im = ImageEnhance.Contrast(im).enhance(1.04)
    return ImageEnhance.Color(im).enhance(1.05)


# ---------------------------------------------------------------- animation

def motion_at(kind, t):
    zi = 1.0 + 0.12 * t
    if kind == "in":
        return zi, 0.5, 0.5
    if kind == "out":
        return 1.12 - 0.12 * t, 0.5, 0.5
    if kind == "up":
        return 1.08, 0.5, 0.62 - 0.24 * t
    if kind == "down":
        return 1.08, 0.5, 0.38 + 0.24 * t
    if kind == "left":
        return 1.10, 0.62 - 0.24 * t, 0.5
    return 1.10, 0.38 + 0.24 * t, 0.5


def faded(ov_np, e, dy):
    a = ov_np.copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * e).astype(np.uint8)
    im = Image.fromarray(a, "RGBA")
    if not dy:
        return im
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (0, dy))
    return out


def render_scene(canvas, overlay, motion, nframes, prev, path):
    tmp = path[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
           "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ov_np = np.array(overlay)
    last = thumb = None
    delay, ramp = 4, int(0.5 * FPS)
    for k in range(nframes):
        t = k / max(1, nframes - 1)
        z, cx, cy = motion_at(motion, t)
        cw, ch = CW / z, CH / z
        x0 = min(max(cx * CW - cw / 2, 0), CW - cw)
        y0 = min(max(cy * CH - ch / 2, 0), CH - ch)
        fr = canvas.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
        e = min(1.0, max(0.0, (k - delay) / ramp))
        if e > 0:
            e = 1 - (1 - e) ** 3
            fr.alpha_composite(overlay if e >= 1 else faded(ov_np, e, int((1 - e) * 40)))
        fr = fr.convert("RGB")
        if prev is not None and k < XFADE:
            fr = Image.blend(prev, fr, (k + 1) / (XFADE + 1))
        p.stdin.write(fr.tobytes())
        if k == int(nframes * 0.7):
            thumb = fr.resize((270, 480), Image.LANCZOS)
        last = fr
    p.stdin.close()
    if p.wait():
        sys.exit(f"FFmpeg a echoue sur {path}")
    os.replace(tmp, path)
    return last, thumb


# ---------------------------------------------------------------- musique douce (generee, libre de droits)

PROGS = [
    [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]],
    [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [45, 48, 52, 55]],
    [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]],
    [[52, 55, 59, 62], [57, 60, 64, 67], [50, 53, 57, 60], [55, 59, 62, 65]],
]


def music(path, dur, seed):
    sr = 44100
    rng = np.random.default_rng(seed)
    n = int(sr * (dur + 1.0))
    L, R = np.zeros(n), np.zeros(n)
    bpm = 74 + seed % 12
    beat = 60.0 / bpm
    bar = 4 * beat
    prog = PROGS[seed % len(PROGS)]

    def hz(m):
        return 440.0 * 2 ** ((m - 69) / 12)

    def add(buf, start, sig):
        i = int(start * sr)
        if 0 <= i < n:
            j = min(n, i + len(sig))
            buf[i:j] += sig[:j - i]

    def ep(f, length, vel):
        tt = np.arange(int(length * sr)) / sr
        env = np.minimum(tt / 0.008, 1) * np.exp(-tt / 1.5)
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt / 0.4)
             + 0.08 * np.sin(6 * np.pi * f * tt) * np.exp(-tt / 0.2))
        return vel * env * s * (1 + 0.12 * np.sin(2 * np.pi * 4.2 * tt))

    def smooth(x, k):
        w = np.hanning(k)
        return np.convolve(x, w / w.sum(), mode="same")

    kt = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(2 * np.pi * np.cumsum(45 + 75 * np.exp(-kt / 0.04)) / sr) * np.exp(-kt / 0.17) * 0.42
    nt = np.arange(int(0.2 * sr)) / sr
    noise = rng.standard_normal(len(nt))
    snare = (smooth(noise, 5) - smooth(noise, 25)) * np.exp(-nt / 0.08) * 0.22 \
        + np.sin(2 * np.pi * 190 * nt) * np.exp(-nt / 0.04) * 0.06
    ht = np.arange(int(0.08 * sr)) / sr
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht / 0.02) * 0.022
    penta = [72, 74, 76, 79, 81, 84]

    for b in range(int(dur / bar) + 2):
        ch, st = prog[b % 4], b * bar
        for k, m in enumerate(ch):
            s = ep(hz(m), bar + 1.0, 0.10)
            add(L, st + k * 0.012, s)
            add(R, st + k * 0.012 + 0.009, s * 0.95)
        for k, m in enumerate(ch[1:]):
            s = ep(hz(m), 2 * beat, 0.045)
            add(L, st + 2 * beat + k * 0.01, s)
            add(R, st + 2 * beat + k * 0.01 + 0.007, s)
        f = hz(ch[0] - 12)
        for at, ln in ((0, 1.5 * beat), (2.5 * beat, 1.3 * beat)):
            tt = np.arange(int(ln * sr)) / sr
            s = np.tanh(1.6 * np.sin(2 * np.pi * f * tt)) * np.minimum(tt / 0.006, 1) * np.exp(-tt / 0.5) * 0.17
            add(L, st + at, s)
            add(R, st + at, s)
        for bt in (0, 2):
            add(L, st + bt * beat, kick)
            add(R, st + bt * beat, kick)
        for bt in (1, 3):
            add(L, st + bt * beat + 0.01, snare)
            add(R, st + bt * beat + 0.01, snare * 0.9)
        for j in range(8):
            at = st + j * beat / 2 + (0.08 * beat if j % 2 else 0)
            add(L if j % 2 else R, at, hat)
            add(R if j % 2 else L, at, hat * 0.5)
        for j in range(8):
            if rng.random() < 0.2:
                tt = np.arange(int(1.2 * sr)) / sr
                fq = hz(int(rng.choice(penta)))
                s = (np.sin(2 * np.pi * fq * tt) + 0.25 * np.sin(2 * np.pi * fq * 2.76 * tt) * np.exp(-tt / 0.15)) \
                    * np.exp(-tt / 0.6) * 0.045
                add(L, st + j * beat / 2, s)
                add(R, st + j * beat / 2 + 0.012, s)

    crackle = (rng.random(n) < 0.0003) * rng.uniform(0.01, 0.05, n)
    hiss = smooth(rng.standard_normal(n), 9) * 0.004
    mix = np.stack([smooth(L, 7) + crackle + hiss, smooth(R, 7) + crackle * 0.8 + hiss], axis=1)
    mix = np.tanh(1.3 * mix) / np.tanh(1.3)
    mix = mix[: int(sr * dur)]
    fade_in, fade_out = int(0.4 * sr), int(1.4 * sr)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    mix *= 0.62 / max(1e-6, np.abs(mix).max())
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- tout ensemble

def main():
    sys.stdout.reconfigure(line_buffering=True)  # logs visibles en direct dans GitHub
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True, help="recette (build/recipe.json)")
    ap.add_argument("-o", "--out", default="build/episode.mp4")
    ap.add_argument("--work", default="build/tmp")
    ap.add_argument("--images", help="dossier de photos deja faites (test)")
    ap.add_argument("--prompts-only", action="store_true")
    a = ap.parse_args()

    with open(a.json, encoding="utf-8") as fh:
        rec = json.load(fh)
    shots = plan(rec)
    if a.prompts_only:
        for s in shots:
            print(f"[{s['kind']}] {s['prompt']}\n")
        return
    os.makedirs(a.work, exist_ok=True)
    with open(os.path.join(a.work, "prompts.json"), "w", encoding="utf-8") as fh:
        json.dump(shots, fh, indent=2, ensure_ascii=False)

    token = os.environ.get("POLLINATIONS_TOKEN", "").strip()
    if a.images:
        files = sorted(os.path.join(a.images, f) for f in os.listdir(a.images)
                       if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
        paths = [files[k % len(files)] for k in range(len(shots))]
        watermark = False
    else:
        paths = get_images(rec, shots, a.work, token, float(os.environ.get("POLLI_GAP") or 17))
        watermark = not token

    acc = ACCENT.get(rec.get("season", "any"), ACCENT["any"])
    steps = rec["steps"]
    parts, thumbs, prev, total = [], [], None, 0.0
    for k, (s, p) in enumerate(zip(shots, paths)):
        if s["kind"] == "hero":
            ov = ov_hero(rec, acc)
        elif s["kind"] == "ingredients":
            ov = ov_ingredients(rec, acc)
        elif s["kind"] == "step":
            ov = ov_step(rec, s["step"] + 1, steps[s["step"]], len(steps), acc)
        else:
            ov = ov_final(rec, acc)
        part = os.path.join(a.work, f"plan_{k:02d}.mp4")
        nfr = round(s["dur"] * FPS)
        prev, th = render_scene(prep(p, watermark), ov, s["motion"], nfr, prev, part)
        parts.append(part)
        thumbs.append(th)
        total += nfr / FPS
        print(f"Plan {k + 1}/{len(shots)} pret ({s['kind']}, {s['dur']} s)")

    lst = os.path.join(a.work, "plans.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(x)}'\n" for x in parts)
    silent = os.path.join(a.work, "muet.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", silent], check=True)
    wav = os.path.join(a.work, "musique.wav")
    music(wav, total, int(hashlib.md5(rec["id"].encode()).hexdigest()[:4], 16))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = a.out[:-4] + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp],
                   check=True)
    os.replace(tmp, a.out)

    sheet = Image.new("RGB", (270 * 4, 480 * ((len(thumbs) + 3) // 4)), (20, 20, 20))
    for k, th in enumerate(thumbs):
        sheet.paste(th, ((k % 4) * 270, (k // 4) * 480))
    sheet.save(os.path.join(os.path.dirname(os.path.abspath(a.out)), "preview.jpg"), quality=85)
    print(f"Video prete : {a.out} ({total:.1f} s, {os.path.getsize(a.out) // 1024} Ko)")


if __name__ == "__main__":
    main()

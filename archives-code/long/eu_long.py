#!/usr/bin/env python3
"""Kik et Grip : Find the Hidden Flags in 25 US State Flags (Part 1), environ 8 min.

Etapes :  python3 states_long.py audio          -> assemble les 2 voix vidIQ + les silences du decompte
          STILLS=12.5,40 python3 states_long.py still   -> images de controle
          python3 states_long.py chunk 0 2       -> rend la moitie 0 sur 2 (chunk_0.mp4)
          python3 states_long.py final            -> colle les morceaux, ajoute sons et musique
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, "/home/claude/proto/en")
sys.path.insert(0, "/home/claude/proto/tx")
sys.path.insert(0, HERE)
import scene as S  # noqa: E402
import faces as FC  # noqa: E402
import eu_script as SS  # noqa: E402

kg, F = S.kg, S.F
import land as LD  # noqa: E402
W, H, FPS, SR = LD.W, LD.H, 30, S.SR
CX = LD.CX
PFX = ("land_" if LD.LAND else "") + "eu_"
COUNT = 5.7          # decompte apres l'annonce de chaque etat
SEG_GAP = 1.3        # petit souffle avant chaque etat
POST_FOUND = 0.6    # temps de voir la trouvaille
HI = os.path.join(HERE, "hi")
ICONS = os.path.join(HERE, "ext/package/flags/4x3")


# ---------------------------------------------------------------- voix : 2 fichiers vidIQ -> 1 piste avec les silences
def build_audio():
    meta = json.load(open(os.path.join(HERE, "voice_parts_eu.json")))
    lines = SS.all_lines()
    seg_first, found_turns = set(), set()
    idx = len(SS.INTRO)
    for key, _, _, L in SS.STATES:
        seg_first.add(idx)
        for (i, _s, _d, act, _x) in RECIPES[key]["ops"]:
            if act in ("found", "nope"):
                found_turns.add(idx + i)
        idx += len(L)
    out, timing, k = [], [], 0
    pos = 0.0
    for part in meta:
        v = F.load_voice(os.path.join(HERE, part["file"]))
        turns = part["turns"]
        for j, tr in enumerate(turns):
            a = int(tr["startSeconds"] * SR)
            b = int((turns[j + 1]["startSeconds"] if j + 1 < len(turns) else len(v) / SR) * SR)
            if k in seg_first:
                out.append(np.zeros(int(SEG_GAP * SR)))
                pos += SEG_GAP
            seg = v[a:b]
            timing.append((round(pos, 3), round(tr["durationSeconds"], 3)))
            out.append(seg)
            pos += len(seg) / SR
            if k in seg_first:
                out.append(np.zeros(int(COUNT * SR)))
                pos += COUNT
            elif k in found_turns:
                out.append(np.zeros(int(POST_FOUND * SR)))
                pos += POST_FOUND
            k += 1
    assert k == len(lines), (k, len(lines))
    out.append(np.zeros(int(0.6 * SR)))
    full = np.concatenate(out)
    pcm = (np.clip(full, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(HERE, "voice_eu.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    json.dump(timing, open(os.path.join(HERE, "timing_eu.json"), "w"))
    print("audio", round(len(full) / SR, 1), "s")


# ---------------------------------------------------------------- images de drapeaux
CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def load(name, width=900):
    def mk():
        im = Image.open(os.path.join(HI, name + ".png")).convert("RGBA")
        return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return cached(("load", name, width), mk)


def icon(code, w=170, h=113):
    def mk():
        import cairosvg
        p = os.path.join(HERE, f"ic_{code}.png")
        if not os.path.exists(p):
            cairosvg.svg2png(url=os.path.join(ICONS, f"{code}.svg"), write_to=p, output_width=w * 2, output_height=h * 2)
        return Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
    return cached(("icon", code, w, h), mk)


def hb(cols, fracs, w, h):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    y = 0
    for c, f in zip(cols, fracs):
        d.rectangle((0, round(y * h), w, round((y + f) * h)), fill=c + (255,))
        y += f
    return im


def vb(cols, fracs, w, h):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    x = 0
    for c, f in zip(cols, fracs):
        d.rectangle((round(x * w), 0, round((x + f) * w), h), fill=c + (255,))
        x += f
    return im


def base_img(key, size, p=0.0):
    w, h = size
    if key == "california":
        return hb([(255, 255, 255), (183, 18, 52)], [0.8325, 0.1675], w, h)
    if key == "missouri":
        return hb([(171, 6, 53), (255, 255, 255), (0, 75, 141)], [1 / 3] * 3, w, h)
    if key == "colorado":
        return hb([(0, 40, 104), (255, 255, 255), (0, 40, 104)], [1 / 3] * 3, w, h)
    if key == "iowa":
        b = 0.2542 + (1 / 3 - 0.2542) * p
        return vb([(10, 31, 98), (255, 255, 255), (216, 0, 37)], [b, 1 - 2 * b, b], w, h)
    if key == "tennessee":
        return vb([(204, 0, 0), (255, 255, 255), (0, 45, 101)], [0.925, 0.0125, 0.0625], w, h)
    if key == "croatia":
        return hb([(255, 0, 0), (255, 255, 255), (23, 23, 150)], [1 / 3] * 3, w, h)
    if key == "malta":
        return vb([(255, 255, 255), (207, 20, 43)], [0.5, 0.5], w, h)
    if key == "liechtenstein":
        return hb([(0, 43, 127), (206, 17, 38)], [0.5, 0.5], w, h)
    if key == "wyoming":
        a = [0.071, 0.036, 0.786, 0.036, 0.071]
        b = [1 / 6, 1 / 6, 1 / 3, 1 / 6, 1 / 6]
        fr = [x + (y - x) * p for x, y in zip(a, b)]
        R, Wh, N = (191, 10, 48), (255, 255, 255), (0, 40, 104)
        return hb([R, Wh, N, Wh, R], fr, w, h)
    if key == "florida":
        return load("Alabama").resize((w, h), Image.LANCZOS)
    raise KeyError(key)


def patrick(w, h):
    import flags_england as FE
    return FE.patrick(w, h).convert("RGB")


def mini(code, w=170, h=113):
    if code == "patrick":
        return cached(("pat", w, h), lambda: patrick(w, h))
    if code == "alabama":
        return cached(("alab", w, h), lambda: load("Alabama").convert("RGB").resize((w, h), Image.LANCZOS))
    if code == "pr":
        return icon("pr", w, h)
    if code == "olympics":
        import ohio_art as OA
        return cached(("myst", w, h), lambda: OA.mystery(w, h))
    return icon(code, w, h)


# ---------------------------------------------------------------- recettes : ce qui arrive au drapeau, replique par replique
# op : (replique du segment, mot de la replique ou None, delai, action, donnees)
GA_CANTON = 0.44
RECIPES = {
    "france": dict(img="EU_France", ops=[
        (1, "Turn it to the left", 0.2, "rot", -90), (2, "the Netherlands", 0, "found", ("nl", "NETHERLANDS")),
        (4, None, 0.0, "rot", 0), (4, "cut off the blue", 0.1, "crop", (1 / 3, 0, 1, 1)),
        (4, "turn it the other way", 0.1, "rot", 90), (5, "Poland", 0, "found", ("pl", "POLAND"))]),
    "italy": dict(img="EU_Italy", ops=[
        (1, "Turn it to the left", 0.2, "rot", -90), (2, "Hungary", 0, "found", ("hu", "HUNGARY")),
        (4, None, 0.0, "rot", 0), (4, "cut off the green", 0.1, "crop", (1 / 3, 0, 1, 1)),
        (4, "turn it right", 0.1, "rot", 90), (5, "Poland", 0, "found", ("pl", "POLAND"))]),
    "hungary": dict(img="EU_Hungary", ops=[
        (1, "turn this one to the right", 0.2, "rot", 90), (2, "Italy", 0, "found", ("it", "ITALY")),
        (4, None, 0.0, "rot", 0), (4, "Cut off the green", 0.1, "crop", (0.29, 0, 0.71, 0.667)),
        (5, "Monaco", 0, "found", ("mc", "MONACO"))]),
    "netherlands": dict(img="EU_Netherlands", ops=[
        (1, "Cut off the blue", 0.2, "crop", (0.22, 0, 0.78, 0.667)), (2, "Monaco", 0, "found", ("mc", "MONACO")),
        (4, "keep a thin slice", 0.1, "crop", (0.278, 0, 0.722, 1)), (4, "turn it to the right", 0.1, "rot", 90),
        (5, "France", 0, "found", ("fr", "FRANCE"))]),
    "austria": dict(img="EU_Austria", ops=[
        (1, "Cut off the top", 0.1, "crop", (0.144, 0.333, 0.856, 1)), (1, "Poland", 0, "found", ("pl", "POLAND")),
        (3, "cut off the bottom", 0.1, "crop", (0.167, 0, 0.833, 0.667)), (4, "Indonesia", 0, "found", ("id", "INDONESIA"))]),
    "lookalikes": dict(grid=True, ops=[
        (2, "Same colors", 0.2, "sticker", "WRONG ORDER!"), (4, "Nothing hidden", 0.2, "sticker", "NOTHING HIDDEN!")]),
    "poland": dict(img="EU_Poland", ops=[
        (1, "Flip it upside down", 0.2, "rot", 180), (2, "Indonesia", 0, "found", ("id", "INDONESIA"))]),
    "czechia": dict(img="EU_Czechia", ops=[
        (1, "Cut off the triangle", 0.2, "crop", (0.5, 0.266, 1, 0.734)), (2, "Poland", 0, "found", ("pl", "POLAND")),
        (4, None, 0.3, "sticker", "POLAND + TRIANGLE!")]),
    "ireland": dict(img="EU_Ireland", ops=[
        (1, "Spin it", 0.1, "crop", (0.125, 0, 0.875, 1)), (1, "all the way around", 0.1, "rot", 180),
        (2, "Ivory Coast", 0, "found", ("ci", "IVORY COAST"))]),
    "romania": dict(img="EU_Romania", ops=[
        (1, "Chad", 0, "found", ("td", "CHAD")), (2, "darker", 0.2, "sticker", "ALMOST TWINS!")]),
    "latvia": dict(img="EU_Latvia", ops=[
        (1, "Austria", 0, "found", ("at", "AUSTRIA?")), (2, None, 0.5, "nope", "AUSTRIA?")]),
    "luxembourg": dict(img="EU_Luxembourg", ops=[
        (1, "the Netherlands", 0, "found", ("nl", "NETHERLANDS?")), (2, None, 0.5, "nope", "NETHERLANDS?"),
        (3, "Cut off the blue", 0.1, "crop", (0.25, 0, 0.75, 0.667)), (4, "Monaco", 0, "found", ("mc", "MONACO"))]),
    "crosses": dict(grid=True, ops=[(2, "Nothing hidden", 0.2, "sticker", "NOTHING HIDDEN!")]),
    "croatia": dict(img="EU_Croatia", base="croatia", ops=[
        (1, "Remove the checkerboard", 0.2, "mix", 1.0), (2, None, 0.0, "crop", (0.125, 0, 0.875, 1)),
        (2, "the Netherlands", 0, "found", ("nl", "NETHERLANDS")),
        (4, "Keep the middle", 0.1, "crop", (1 / 3, 0, 2 / 3, 1)), (4, "turn it right", 0.1, "rot", 90),
        (5, "France", 0, "found", ("fr", "FRANCE"))]),
    "malta": dict(img="EU_Malta", base="malta", ops=[
        (1, "Remove the cross", 0.1, "mix", 1.0), (1, "turn it right", 0.0, "crop", (0.2917, 0, 0.7083, 1)),
        (1, "turn it right", 0.2, "rot", 90), (2, "Poland", 0, "found", ("pl", "POLAND"))]),
    "monaco": dict(img="EU_Monaco", ops=[
        (1, "Flip it", 0.2, "rot", 180), (2, "Poland", 0, "found", ("pl", "POLAND"))]),
    "denmark": dict(img="EU_Denmark", ops=[
        (1, "Cut a piece on the right", 0.1, "crop", (0.4324, 0.2857, 1.0, 0.7143)), (2, "Austria", 0, "found", ("at", "AUSTRIA")),
        (4, "a small piece at the top", 0.1, "crop", (0.2162, 0.0714, 0.5405, 0.3571)), (5, "Peru", 0, "found", ("pe", "PERU"))]),
    "iceland": dict(img="EU_Iceland", ops=[
        (1, "Cut a piece on the right", 0.1, "crop", (0.52, 0.3333, 0.92, 0.6667)), (2, "Costa Rica", 0, "found", ("cr", "COSTA RICA")),
        (4, "a tiny piece", 0.1, "crop", (0.36, 0.1111, 0.48, 0.2222)), (4, "spin it", 0.1, "rot", 180),
        (5, "France", 0, "found", ("fr", "FRANCE")),
        (5, "if I turn it", 0.0, "crop", (0.36, 0, 0.48, 0.25)), (5, "if I turn it", 0.0, "rot", 90),
        (5, "the Netherlands", 0, "found", ("nl", "NETHERLANDS"))]),
    "norway": dict(img="EU_Norway", ops=[
        (1, "Cut a slice on the right", 0.1, "crop", (0.5455, 0.3125, 0.9545, 0.6875)),
        (3, "Thailand", 0, "found", ("th", "THAILAND")), (3, None, 0.3, "confetti", None)]),
    "liechtenstein": dict(img="EU_Liechtenstein", base="liechtenstein", bonus=True, ops=[
        (1, "Remove the crown", 0.2, "mix", 1.0), (2, "Haiti", 0, "found", ("ht", "HAITI")),
        (3, "True story", 0.2, "sticker", "TRUE STORY: 1936!")]),
}

# ---------------------------------------------------------------- minutage
LINES = SS.all_lines()
TIMING = [tuple(x) for x in json.load(open(os.path.join(HERE, "timing_eu.json")))] \
    if os.path.exists(os.path.join(HERE, "timing_eu.json")) else None


def make_talk():
    react = {}
    return S.Talk(os.path.join(HERE, "voice_eu.wav"), LINES, TIMING, react=react)


TALK = make_talk() if TIMING else None
SEGS = []  # (debut, fin, cle, titre, numero, premiere replique globale)
if TALK:
    idx = len(SS.INTRO)
    for n, (key, files, title, L) in enumerate(SS.STATES):
        t0 = TALK.turns[idx]["ts"] - SEG_GAP * 0.5
        last = idx + len(L)
        t1 = TALK.turns[last]["ts"] - SEG_GAP * 0.5 if last < len(LINES) else TALK.total
        SEGS.append(dict(t0=t0, t1=t1, key=key, title=title, n=n, first=idx, files=files))
        idx = last
    COUNT_AT = [s and (TALK.turns[s["first"]]["ts"] + TALK.turns[s["first"]]["du"]) for s in SEGS]


def T(gi, sub=None):
    return TALK.T(gi, sub)


def seg_events(seg):
    """Liste triee (temps, action, donnees) du segment."""
    ev = []
    for (i, sub, dl, act, data) in RECIPES[seg["key"]]["ops"]:
        gi = seg["first"] + i
        try:
            t = (T(gi, sub) if sub else T(gi)) + dl
        except KeyError:
            t = T(gi) + dl
        ev.append((t, act, data))
    return sorted(ev, key=lambda e: e[0])


EVENTS = {s["key"]: seg_events(s) for s in SEGS} if TALK else {}
SCORE_T = sorted(t for s in SEGS for (t, a, d) in EVENTS[s["key"]]
                 if a == "found" and not d[1].endswith("?") and not RECIPES[s["key"]].get("bonus")) if TALK else []


# ---------------------------------------------------------------- rangee des drapeaux trouves (toujours visible)
FINDS = sorted((t, d[0], d[1]) for s in SEGS for (t, a, d) in EVENTS[s["key"]]
               if a == "found" and not d[1].endswith("?")) if TALK else []


def _qcard(cw, ch):
    base = Image.new("RGB", (cw, ch), (34, 46, 96))
    c = F.card(base, pad=4, r=9)
    q = S.txt("?", int(ch * 0.85), kg.YELLOW, 7)
    c.alpha_composite(q, ((c.width - q.width) // 2, (c.height - q.height) // 2 + 2))
    return c


def shelf(img, t):
    got, pulse = [], {}
    for (te, code, label) in FINDS:
        if te > t:
            break
        if code in [g[0] for g in got]:
            pulse[code] = te
        else:
            got.append((code, te))
    gap = 16
    nmax = len({c for (_, c, _) in FINDS}) + 1
    cw = min(124 if LD.LAND else 150, int((W - 120 - gap * (nmax - 1)) / nmax))
    ch = int(cw * 2 / 3)
    y = H - 78 if LD.LAND else H - 262
    k_new = kg.ease_out(min(1.0, (t - got[-1][1]) / 0.3)) if got else 1.0
    nf = (len(got) - 1 + k_new if got else 0) + 1
    total = nf * cw + (nf - 1) * gap
    left = CX - total / 2
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((left - 20, y - ch / 2 - 14, left + total + 20, y + ch / 2 + 14), 22,
                        fill=(22, 30, 64), outline=(255, 214, 40), width=5)
    for i, (code, te) in enumerate(got):
        s = kg.ease_out_back(min(1.0, (t - te) / 0.35))
        if code in pulse and 0 <= t - pulse[code] < 0.6:
            s *= 1 + 0.25 * math.sin(math.pi * (t - pulse[code]) / 0.6)
        x = left + i * (cw + gap) + cw / 2
        mf = cached(("shelfcard", code, cw), lambda: F.card(mini(code, cw, ch), pad=4, r=9))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
    qc = cached(("shelfq", cw), lambda: _qcard(cw, ch))
    xq = left + total - cw / 2
    kg.place(img, qc, (qc.width / 2, qc.height / 2), (xq, y), 1.0 + 0.06 * math.sin(t * 4))


def seg_at(t):
    cur = None
    for s in SEGS:
        if t >= s["t0"]:
            cur = s
    return cur


# ---------------------------------------------------------------- etat du drapeau
DUR = {"crop": 0.6, "rot": 0.8, "mix": 0.8, "param": 0.9, "zoom2": 0.6, "ohio": 2.6}


def flag_state(seg, t):
    st = dict(crop=(0, 0, 1, 1), rot=0.0, mix=0.0, param=0.0, zoom2=1.0, ohio=0.0)
    for (te, act, data) in EVENTS[seg["key"]]:
        if act not in DUR or t < te:
            continue
        k = kg.ease_in_out(min(1.0, (t - te) / DUR[act]))
        if act == "crop":
            st["crop"] = tuple(a + (b - a) * k for a, b in zip(st["crop"], data))
        elif act == "rot":
            st["rot"] = st["rot"] + (data - st["rot"]) * k
        elif act == "zoom2":
            st["zoom2"] = 1 + (data - 1) * k
        else:
            st[act] = st[act] + (data - st[act]) * k
    return st


BOXW, BOXH, CY = (820, 500, 400) if LD.LAND else (820, 540, 470)


def panel(seg, t):
    rec = RECIPES[seg["key"]]
    st = flag_state(seg, t)
    if st["ohio"] > 0.001:
        import ohio_art as OA
        p = st["ohio"]
        rm, ct, mv = min(1, p / 0.4), min(1, max(0, (p - 0.4) / 0.3)), min(1, max(0, (p - 0.7) / 0.3))
        key = ("ohioart", round(rm, 2), round(ct, 2), round(mv, 2))
        return cached(key, lambda: OA.ohio(780, 480, rm, ct, mv, 1.0)), False
    q = lambda v: round(v, 3)  # noqa: E731
    key = ("panel", seg["key"], tuple(q(c) for c in st["crop"]), q(st["rot"]), q(st["mix"]), q(st["param"]),
           q(st["zoom2"]))
    if key in CACHE:
        return CACHE[key], True
    full = load(rec["img"])
    im = full
    if st["mix"] > 0.001:
        b = base_img(seg["key"], full.size, st["param"])
        im = Image.blend(full, b, min(1.0, st["mix"])) if st["mix"] < 0.999 else b
    x0, y0, x1, y1 = st["crop"]
    if (x0, y0, x1, y1) != (0, 0, 1, 1):
        im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    if abs(st["rot"]) > 0.01:
        im = im.rotate(-st["rot"], resample=Image.BICUBIC, expand=True)
    if st["zoom2"] < 0.999:
        z = st["zoom2"]
        cw, ch = im.width * z, im.height * z
        im = im.crop((round((im.width - cw) / 2), round((im.height - ch) / 2), round((im.width + cw) / 2),
                      round((im.height + ch) / 2)))
    k = min(BOXW / im.width, BOXH / im.height)
    im = im.resize((max(2, round(im.width * k)), max(2, round(im.height * k))), Image.LANCZOS)
    rect = abs(st["rot"] % 90) < 0.5 or st["zoom2"] < 0.999
    out = F.card(im.convert("RGB"), pad=8, r=14) if rect and rec["img"] != "Ohio" else im
    CACHE[key] = out
    return out, True


def grid_panel(seg):
    def mk():
        files = seg["files"]
        n = len(files)
        cols = 5 if n > 6 else 3
        cw, ch = (150, 100) if n > 6 else (250, 167)
        gap = 18
        rows = -(-n // cols)
        out = Image.new("RGBA", (BOXW + 40, BOXH + 40), (0, 0, 0, 0))
        x_off = (BOXW + 40 - (cols * cw + (cols - 1) * gap)) // 2
        y_off = (BOXH + 40 - rows * (ch + 60)) // 2
        for i, nm in enumerate(files):
            im = load(nm, 600)
            k = min(cw / im.width, ch / im.height)
            im = F.card(im.convert("RGB").resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), pad=5, r=10)
            x = x_off + (i % cols) * (cw + gap) + (cw - im.width) // 2
            y = y_off + (i // cols) * (ch + 60) + (ch - im.height) // 2
            out.alpha_composite(im, (x, y))
            lb = S.txt(nm.replace("EU_", "").replace("_", " ").upper(), 22 if n > 6 else 28, kg.WHITE, 6)
            if lb.width > cw + gap:
                lb = lb.resize((cw + gap, round(lb.height * (cw + gap) / lb.width)), Image.LANCZOS)
            out.alpha_composite(lb, (x_off + (i % cols) * (cw + gap) + (cw - lb.width) // 2, y + im.height + 2))
        return out
    return cached(("grid", seg["key"]), mk)


# ---------------------------------------------------------------- dessin d'une image
def found_row(img, t, seg):
    items = [(te, d) for (te, a, d) in EVENTS[seg["key"]] if a == "found" and t >= te]
    nopes = {d: te for (te, a, d) in EVENTS[seg["key"]] if a == "nope" and t >= te}
    if not items:
        return
    mw, mh, gap = 170, 113, 22
    n = len(items)
    y = CY + BOXH / 2 + 95
    d = ImageDraw.Draw(img)
    for i, (te, (code, label)) in enumerate(items):
        x = CX - (n * mw + (n - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        s = kg.ease_out_back(min(1.0, (t - te) / 0.3))
        mf = cached(("minicard", code, mw), lambda: F.card(mini(code, mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = S.txt(label, 30 if len(label) < 12 else 24, kg.WHITE, 7)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 86), max(0.01, s))
        if label in nopes:
            k = min(1.0, (t - nopes[label]) / 0.2)
            L = 62 * k
            d.line((x - L, y - L * 0.7, x + L, y + L * 0.7), fill=(235, 40, 40), width=14)
            d.line((x - L, y + L * 0.7, x + L, y - L * 0.7), fill=(235, 40, 40), width=14)


def countdown(img, t, t0):
    k = t - t0
    if not 0 <= k < COUNT:
        return
    num = 3 - int(k / ((COUNT - 0.4) / 3)) if k < COUNT - 0.4 else 0
    ban = cached(("ban",), lambda: kg.big_chip("PAUSE & FIND IT!", 50, kg.YELLOW))
    a = min(1.0, k / 0.2, (COUNT - k) / 0.2)
    kg.place(img, ban, (ban.width / 2, ban.height / 2), (CX, CY + BOXH / 2 + 80), 1.15, None, 0, a)
    if num > 0:
        ph = (k % ((COUNT - 0.4) / 3)) / ((COUNT - 0.4) / 3)
        sp = S.txt(str(num), 230, kg.YELLOW, 18)
        sc = 1.25 - 0.25 * kg.ease_out(min(1.0, ph / 0.25))
        disc = cached(("disc",), lambda: _disc(170))
        kg.place(img, disc, (disc.width / 2, disc.height / 2), (CX, CY), 1.0, None, 0, 0.85 * a)
        kg.place(img, sp, (sp.width / 2, sp.height / 2), (CX, CY + 8), sc, None, 0, a)


def _disc(r):
    im = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=(12, 14, 30, 210), outline=(255, 214, 40, 255), width=10)
    return im


def sticker(img, text, x, y, t0, t, col=(235, 40, 40, 255), size=60, rot=-4):
    a = kg.ease_out_back(min(1.0, (t - t0) / 0.25))
    st = cached(("st", text, size), lambda: kg.text_sprite(text, size, col, stroke=10, stroke_fill=kg.WHITE, shadow=False))
    kg.place(img, st, (st.width / 2, st.height / 2), (x, y), 1.05 * max(0.01, a), None, rot)


def hl_overlay(img, seg, t, left, top, w, h):
    import flags_england as FE
    hls = [(te, d) for (te, a, d) in EVENTS[seg["key"]] if a == "hl" and te <= t < te + 2.6]
    if not hls:
        return
    te, part = hls[-1]
    polys = FE.uk_parts(w, h)[part]
    m = cached(("hlm", part, w, h), lambda: FE.part_mask(w, h, polys))
    k = min(1.0, (t - te) / 0.2)
    lvl = int(255 * k * (0.55 + 0.12 * math.sin((t - te) * 9)))
    inv = m.point(lambda v: int((255 - v) * lvl / 255))
    img.paste(Image.new("RGB", (w, h), (8, 10, 24)), (int(left), int(top)), inv)


def confetti(img, t0, t):
    if not 0 <= t - t0 < 2.0:
        return
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    cols = [(255, 210, 63), (235, 40, 40), (255, 255, 255), (60, 140, 255), (86, 200, 90)]
    for k in range(80):
        x0 = rng.uniform(60, W - 60)
        y = 120 + (t - t0) * rng.uniform(500, 900) - rng.uniform(0, 300)
        x = x0 + 40 * math.sin((t - t0) * 6 + k)
        if 0 < y < H - 300:
            sx = 14 * abs(math.cos((t - t0) * 8 + k)) + 3
            d.rectangle((x - sx, y - 9, x + sx, y + 9), fill=cols[k % 5])


def draw(img, t, shake):
    seg = seg_at(t)
    if seg is None:  # intro : les 25 drapeaux defilent en mosaique
        intro(img, t)
        return
    key = seg["key"]
    rec = RECIPES[key]
    num = sum(len(x["files"]) for x in SEGS[:seg["n"]]) + 1
    nf = len(seg["files"])
    lab = seg["title"] if rec.get("bonus") else (
        f"#{num}-{num + nf - 1}  {seg['title']}" if rec.get("grid") else f"#{num}  {seg['title']}")
    chip = cached(("chip", lab), lambda: kg.tag_chip(lab))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (CX + shake, 60 if LD.LAND else 92), 1.35)
    # compteur de drapeaux trouves
    nfound = sum(1 for x in SCORE_T if x <= t)
    sc = cached(("score", nfound), lambda: kg.big_chip(f"FOUND: {nfound}", 34, kg.YELLOW))
    kg.place(img, sc, (sc.width / 2, sc.height / 2), (W - 230, 60) if LD.LAND else (930, 170), 1.0)
    # entree du segment
    a = kg.ease_out_back(min(1.0, (t - seg["t0"]) / 0.35))
    if rec.get("grid"):
        g = grid_panel(seg)
        kg.place(img, g, (g.width / 2, g.height / 2), (CX + shake, CY + 10), max(0.01, a))
    else:
        p, _ = panel(seg, t)
        kg.place(img, p, (p.width / 2, p.height / 2), (CX + shake, CY), max(0.01, a))
        left, top = CX - p.width / 2 + 8 + shake, CY - p.height / 2 + 8
        if key == "hawaii":
            hl_overlay(img, seg, t, left, top, p.width - 16, p.height - 16)
        d = ImageDraw.Draw(img)
        for (te, act, data) in EVENTS[key]:
            if act == "box" and te <= t < te + 0.9:
                x0, y0, x1, y1 = data
                bw, bh = p.width - 16, p.height - 16
                d.rounded_rectangle((left + x0 * bw, top + y0 * bh, left + x1 * bw, top + y1 * bh), 10,
                                    outline=(60, 230, 80), width=12)
    i_cd = SEGS.index(seg)
    countdown(img, t, COUNT_AT[i_cd])
    found_row(img, t, seg)
    for (te, act, data) in EVENTS[key]:
        if act == "sticker" and t >= te:
            sticker(img, data, CX, CY + BOXH / 2 + (190 if LD.LAND else 220), te, t, size=56)
        if act == "score" and t >= te:
            sticker(img, "7 FOUND  |  3 MISSES", CX, CY + BOXH / 2 + (270 if LD.LAND else 300), te, t, col=(255, 214, 40, 255), size=58, rot=3)
        if act == "confetti":
            confetti(img, te, t)
    if key == "usa" and t >= EVENTS[key][-1][0]:
        pass


def intro(img, t):
    names = [s["files"][0] for s in SEGS[:9]]
    chip = cached(("chipi",), lambda: kg.tag_chip("25 EUROPEAN FLAGS: FIND THE HIDDEN FLAGS"))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (CX, 60 if LD.LAND else 92), 1.2)
    for i, n in enumerate(names):
        im = cached(("intro", n), lambda: F.card(load(n, 600).convert("RGB").resize((240, 160), Image.LANCZOS), pad=5, r=10))
        x = CX - 340 + (i % 3) * 340
        y = (200 if LD.LAND else 300) + (i // 3) * (200 if LD.LAND else 220) + 10 * math.sin(t * 3 + i)
        s = kg.ease_out_back(min(1.0, max(0.0, (t - i * 0.12) / 0.3)))
        kg.place(img, im, (im.width / 2, im.height / 2), (x, y), max(0.01, s), None, 4 * math.sin(i))


# ---------------------------------------------------------------- rendu par morceaux
def look_up(t):
    s = seg_at(t)
    return s is not None


def render_range(out_mp4, f0, f1):
    """Comme S.render, mais seulement les images f0 a f1 (pour rendre en parallele)."""
    import scene
    LD.setup(F)
    sk = LD.sky_land() if LD.LAND else F.sky()
    strip = F.ground_strip()
    talk = TALK
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", out_mp4 + ".tmp.mp4"], stdin=subprocess.PIPE)
    blinks = {"Kik": scene.blink_times(11, talk.total), "Grip": scene.blink_times(23, talk.total)}
    ground_y = H - 320
    rage_t = [te for s in SEGS for (te, a, d) in EVENTS[s["key"]] if a == "rage"]
    for f in range(f0, f1):
        t = f / FPS
        img = sk.copy()
        shake = 0
        raging = any(r <= t < r + 1.6 for r in rage_t)
        for r in rage_t:
            if r <= t < r + 1.6:
                shake = 14 * math.sin(t * 70) * math.exp(-(t - r) * 1.5)
        LD.ground(img, strip, t)
        draw(img, t, shake)
        st, speaker = talk.states(t)
        d = ImageDraw.Draw(img)
        for cx in (LD.GRIP_X, LD.KIK_X):
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 70), fill=(126, 84, 48), outline=(70, 46, 26), width=4)
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 22), fill=(86, 186, 60), outline=(40, 110, 30), width=4)
        lv = talk.level(t)
        g_talk = speaker == "Grip"
        glook = (0.6, -0.8) if (not g_talk and look_up(t)) else (1.0, 0.0)
        gs = FC.grip_face(st["Grip"], lv if g_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Grip"]), glook)
        gb = (14 * abs(math.sin(t * 11)) if g_talk else 6 * abs(math.sin(t * 4))) + (40 * abs(math.sin(t * 18)) if raging else 0)
        kg.place(img, gs, FC.grip_pivot(), (LD.GRIP_X + shake, ground_y - (kg.GRIP_FEET - kg.GRIP_C[1]) * FC.GRIP_SCALE - gb),
                 1.0, 1.0, (8 * math.sin(t * 20) if raging else 3 * math.sin(t * 3)))
        k_talk = speaker == "Kik"
        klook = (-0.6, -0.8) if (k_talk and look_up(t)) or not k_talk and look_up(t) else (-1.0, 0.0)
        ks = FC.kik_face(st["Kik"], lv if k_talk else 0, any(0 <= t - b < 0.13 for b in blinks["Kik"]), klook)
        kb = 20 * abs(math.sin(t * 10)) if k_talk else 8 * abs(math.sin(t * 5))
        kg.place(img, ks, FC.kik_pivot(), (LD.KIK_X + shake, ground_y - kg.KIK_R * FC.KIK_SCALE - kb), 1.0, 1.0, 4 * math.sin(t * 6))
        shelf(img, t)
        if t < talk.turns[1]["ts"]:
            hk = cached(("hook",), lambda: kg.hook_sprite("25 EUROPEAN FLAGS", "HIDE OTHER FLAGS!"))
            sc = min(0.8, 900 / hk.width)
            kg.place(img, hk, (hk.width / 2, hk.height / 2), (CX, 880 if LD.LAND else 1030), sc, sc)
        cur = [tr for tr in talk.turns if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.25]
        if cur:
            tr = cur[-1]
            ch, c0 = F.chunk_at(tr["text"], tr["ts"], tr["du"], t)
            F.draw_bubble(img, tr["who"], ch, t - c0, bool(raging) and tr["who"] == "Grip", shake)
        if os.environ.get("STILLS"):
            img.convert("RGB").save(f"still_{t:06.2f}.jpg", quality=85)
            continue
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    if not os.environ.get("STILLS"):
        os.replace(out_mp4 + ".tmp.mp4", out_mp4)


def sounds():
    s = []
    for i, seg in enumerate(SEGS):
        s.append((seg["t0"] + SEG_GAP * 0.5, "whoosh", 0.45))
        c0 = COUNT_AT[i]
        step = (COUNT - 0.4) / 3
        for k in range(3):
            s.append((c0 + k * step, F.blip(), 0.45))
        s.append((c0 + 3 * step, F.powerup(), 0.35))
        for (te, act, data) in EVENTS[seg["key"]]:
            if act == "found":
                s += [(te, F.coin(), 0.55), (te + 0.02, "pop", 0.25)]
            elif act == "nope":
                s.append((te, F.buzzer(), 0.45))
            elif act in ("crop", "rot", "mix", "param", "zoom2"):
                s.append((te, "whoosh", 0.3))
            elif act in ("sticker", "score", "hl", "box"):
                s.append((te, F.blip(), 0.4))
            elif act == "confetti":
                s.append((te, F.powerup(), 0.5))
            elif act == "rage":
                s += [(te, F.buzzer(), 0.6), (te, "scratch", 0.4)]
    return s


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "audio":
        build_audio()
    elif cmd == "still":
        stills = [float(x) for x in os.environ["STILLS"].split(",")]
        for x in stills:
            f = int(round(x * FPS))
            render_range("still.mp4", f, f + 1)
    elif cmd == "chunk":
        i, n = int(sys.argv[2]), int(sys.argv[3])
        nf = int(round(TALK.total * FPS))
        a, b = nf * i // n, nf * (i + 1) // n
        render_range(os.path.join(HERE, f"{PFX}chunk_{i}.mp4"), a, b)
        print("OK chunk", i, a, b)
    elif cmd == "final":
        n = int(sys.argv[2])
        lst = os.path.join(HERE, PFX + "chunks.txt")
        open(lst, "w").write("".join(f"file '{PFX}chunk_{i}.mp4'\n" for i in range(n)))
        vid = os.path.join(HERE, PFX + "eu_video.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
        nf = int(round(TALK.total * FPS))
        out = os.path.join(HERE, PFX + "eu_long.mp4")
        S.mix(out, vid, TALK, nf, sounds())
        print("OK", out, round(TALK.total, 1))

#!/usr/bin/env python3
"""Kik & Grip : Flags in Flag, partie 2 : England (2 min 30, cale sur les voix vidIQ).

Usage : python flags_england.py sortie.mp4 dialogue_en.mp3 [--rerender]
STILLS=0,12.5,... rend seulement des images de controle (still_XX.XX.jpg).
"""
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
sys.path.insert(0, "/home/claude/proto/ff")
sys.path.insert(0, "/home/claude/proto/en")
import kikgrip as kg  # noqa: E402
import flags_in_flag as F  # noqa: E402
import faces as FC  # noqa: E402
import england_script as ES  # noqa: E402

W, H, FPS = 1080, 1920, 30
SR = kg.SR
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- minutage renvoye par vidIQ
P1_DUR = 48.7706
P1_T = [(0, 3.6), (3.6, 4.96), (8.56, 2.08), (10.64, 4.32), (14.96, 2.32), (17.28, 5.6), (22.88, 1.2),
        (24.08, 2.64), (26.72, 1.92), (28.64, 1.04), (29.68, 1.12), (30.8, 1.52), (32.32, 4.48), (36.8, 0.96),
        (37.76, 1.2), (38.96, 4.32), (43.28, 1.84), (45.12, 1.76), (46.88, 1.92)]
P2_T = [(0, 3.68), (3.68, 2.64), (6.32, 6.28), (12.6, 2.76), (15.36, 2.48), (17.84, 3.84), (21.68, 0.88),
        (22.56, 2.16), (24.72, 1.44), (26.16, 4.56), (30.72, 3.92), (34.64, 2.8), (37.44, 3.44), (40.88, 3.68),
        (44.56, 4.24), (48.8, 3.12), (51.92, 1.36), (53.28, 2.48), (55.76, 2.96), (58.72, 4.72), (63.44, 4.64),
        (68.08, 4.0), (72.08, 2.0), (74.08, 5.04), (79.12, 3.12), (82.24, 4.24), (86.48, 4.0), (90.48, 3.307),
        (93.787, 2.773), (96.56, 2.64), (99.2, 1.92)]
P2 = P1_DUR + 0.25
TOTAL = P2 + 101.0678 + 0.55
LOOP_F = 14

TAG = re.compile(r"\[([^\]]+)\]\s*")


def parse(raw):
    """Texte sans les [tags], et la liste (position, tag) dans le texte propre."""
    tags, clean, pos = [], "", 0
    for m in TAG.finditer(raw):
        clean += raw[pos:m.start()]
        tags.append((len(clean), m.group(1).strip().lower()))
        pos = m.end()
    clean += raw[pos:]
    return " ".join(clean.split()), tags


def split_phrases(clean):
    return [p for p in re.split(r"(?<=[.!?])\s+", clean) if p]


# ---------------------------------------------------------------- voix : enveloppe et debut des phrases
def envelope(v, hop=0.01):
    n = int(hop * SR)
    m = len(v) // n
    e = np.sqrt((v[: m * n].reshape(m, n) ** 2).mean(axis=1))
    return e


def voiced_runs(env, t0, t1, thr, hop=0.01):
    a, b = int(t0 / hop), int(t1 / hop)
    seg = env[a:b] > thr
    runs, i = [], 0
    while i < len(seg):
        if seg[i]:
            j = i
            while j < len(seg) and seg[j]:
                j += 1
            runs.append([(a + i) * hop, (a + j) * hop])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 0.10:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    out = [r for r in merged if r[1] - r[0] >= 0.06]
    while len(out) > 1 and out[-1][0] > b * hop - 0.3 and out[-1][1] - out[-1][0] < 0.25:
        out.pop()  # bout de la replique suivante ou souffle
    return out


def build_turns(env, thr):
    turns = []
    for part, (base, timing, lines) in enumerate(((0.0, P1_T, ES.PART1), (P2, P2_T, ES.PART2)), start=1):
        for i, ((ts, du), (who, raw)) in enumerate(zip(timing, lines)):
            clean, tags = parse(raw)
            ph = split_phrases(clean)
            t0, t1 = base + ts, base + ts + du
            runs = voiced_runs(env, t0, t1, thr)
            while len(runs) > len(ph):  # on fusionne les plus petits silences
                gaps = [runs[k + 1][0] - runs[k][1] for k in range(len(runs) - 1)]
                k = int(np.argmin(gaps))
                runs[k][1] = runs[k + 1][1]
                del runs[k + 1]
            if len(runs) == len(ph):
                starts = [r[0] for r in runs]
            else:
                v0 = runs[0][0] if runs else t0
                v1 = runs[-1][1] if runs else t1
                tot = sum(len(p) for p in ph)
                starts, acc = [], 0
                for p in ph:
                    starts.append(v0 + (v1 - v0) * acc / tot)
                    acc += len(p)
            # emotions : chaque tag commence au debut de sa phrase
            emo = []
            for pos, tg in tags:
                acc, k = 0, 0
                for k, p in enumerate(ph):
                    if pos <= acc + len(p):
                        break
                    acc += len(p) + 1
                emo.append((t0 if pos == 0 else starts[k], tg))
            turns.append(dict(part=part, i=i, who=who, ts=t0, du=du, text=clean, phrases=ph, starts=starts,
                              emo=emo))
    return turns


VOICE = F.load_voice(os.path.join(HERE, "dialogue_en.mp3"))
ENV = envelope(VOICE)
THR = 0.08 * np.percentile(ENV[ENV > 0.01], 95)
TURNS = build_turns(ENV, THR)
P95 = np.percentile(ENV[ENV > THR], 95)


def T(part, i, sub=None):
    tr = [x for x in TURNS if x["part"] == part and x["i"] == i][0]
    if sub is None:
        return tr["ts"]
    for p, s in zip(tr["phrases"], tr["starts"]):
        if sub.lower() in p.lower():
            return s
    raise KeyError(sub)


# ---------------------------------------------------------------- drapeaux (dessines a 2x puis reduits)
RED, BLUE_UK, WHITE3 = (200, 16, 46), (1, 33, 105), (255, 255, 255)


def ss(fn):
    def wrap(w, h, *a, **k):
        im = fn(2 * w, 2 * h, *a, **k)
        return im.resize((w, h), Image.LANCZOS)
    return wrap


def _arms(w, h):
    c = np.array((w / 2, h / 2))
    for kx, ky in ((0, 0), (w, 0), (0, h), (w, h)):
        k = np.array((kx, ky), float)
        u = (k - c) / np.linalg.norm(k - c)
        n = np.array((-u[1], u[0]))
        yield c, k + u * w, u, n


def saltire_polys(w, h, half, red_off=None):
    polys = []
    for c, k, u, n in _arms(w, h):
        if red_off is None:
            pts = [c + n * half, k + n * half, k - n * half, c - n * half]
        else:
            a, b = red_off
            pts = [c - n * a, k - n * a, k - n * b, c - n * b]
        polys.append([tuple(p) for p in pts])
    return polys


def uk_parts(w, h):
    u = h / 30
    cx, cy = w / 2, h / 2
    return {
        "saltire_w": saltire_polys(w, h, 3 * u),
        "saltire_r": saltire_polys(w, h, 0, (0, 2 * u)),
        "cross_w": [[(cx - 5 * u, 0), (cx + 5 * u, 0), (cx + 5 * u, h), (cx - 5 * u, h)],
                    [(0, cy - 5 * u), (w, cy - 5 * u), (w, cy + 5 * u), (0, cy + 5 * u)]],
        "cross": [[(cx - 3 * u, 0), (cx + 3 * u, 0), (cx + 3 * u, h), (cx - 3 * u, h)],
                  [(0, cy - 3 * u), (w, cy - 3 * u), (w, cy + 3 * u), (0, cy + 3 * u)]],
    }


@ss
def union_jack(w, h):
    im = Image.new("RGB", (w, h), BLUE_UK)
    d = ImageDraw.Draw(im)
    p = uk_parts(w, h)
    for poly in p["saltire_w"]:
        d.polygon(poly, fill=WHITE3)
    for poly in p["saltire_r"]:
        d.polygon(poly, fill=RED)
    for poly in p["cross_w"]:
        d.polygon(poly, fill=WHITE3)
    for poly in p["cross"]:
        d.polygon(poly, fill=RED)
    return im


def part_mask(w, h, polys):
    m = Image.new("L", (2 * w, 2 * h), 0)
    d = ImageDraw.Draw(m)
    for poly in polys:
        d.polygon([(2 * x, 2 * y) for x, y in poly], fill=255)
    return m.resize((w, h), Image.LANCZOS)


@ss
def hawaii(w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    cols = [WHITE3, (206, 17, 38), (0, 32, 91)]
    for k in range(8):
        d.rectangle((0, k * h / 8, w, (k + 1) * h / 8), fill=cols[k % 3])
    cw, ch = int(w * 7 / 16), int(h / 2)
    im.paste(union_jack(cw // 2, ch // 2).resize((cw, ch), Image.LANCZOS), (0, 0))
    return im


@ss
def scotland(w, h):
    im = Image.new("RGB", (w, h), (0, 94, 184))
    d = ImageDraw.Draw(im)
    for poly in saltire_polys(w, h, h / 10):
        d.polygon(poly, fill=WHITE3)
    return im


@ss
def patrick(w, h):
    im = Image.new("RGB", (w, h), WHITE3)
    d = ImageDraw.Draw(im)
    for poly in saltire_polys(w, h, h / 12):
        d.polygon(poly, fill=RED)
    return im


@ss
def england(w, h):
    im = Image.new("RGB", (w, h), WHITE3)
    d = ImageDraw.Draw(im)
    a = h / 10
    d.rectangle((w / 2 - a, 0, w / 2 + a, h), fill=RED)
    d.rectangle((0, h / 2 - a, w, h / 2 + a), fill=RED)
    return im


def georgia_parts(w, h):
    a = h * 0.1
    big = [[(w / 2 - a, 0), (w / 2 + a, 0), (w / 2 + a, h), (w / 2 - a, h)],
           [(0, h / 2 - a), (w, h / 2 - a), (w, h / 2 + a), (0, h / 2 + a)]]
    small = []
    qw, qh = (w / 2 - a), (h / 2 - a)
    s = min(qw, qh) * 0.30
    for qx, qy in ((qw / 2, qh / 2), (w - qw / 2, qh / 2), (qw / 2, h - qh / 2), (w - qw / 2, h - qh / 2)):
        n, f = s * 0.22, s * 0.48  # bras qui s'evasent (croix pattee)
        for ang in range(4):
            r = math.radians(90 * ang)
            pts = [(0, -n * 0.6), (s, -f), (s, f), (0, n * 0.6)]
            small.append([(qx + x * math.cos(r) - y * math.sin(r), qy + x * math.sin(r) + y * math.cos(r))
                          for x, y in pts])
        small.append([(qx - n, qy - n), (qx + n, qy - n), (qx + n, qy + n), (qx - n, qy + n)])
    return {"big": big, "small": small}


@ss
def georgia(w, h):
    im = Image.new("RGB", (w, h), WHITE3)
    d = ImageDraw.Draw(im)
    p = georgia_parts(w, h)
    for poly in p["big"] + p["small"]:
        d.polygon(poly, fill=(255, 0, 0))
    return im


def wales_q(w, h):
    im = Image.new("RGB", (w, h), WHITE3)
    d = ImageDraw.Draw(im)
    d.rectangle((0, h / 2, w, h), fill=(0, 177, 64))
    q = kg.text_sprite("?", int(h * 0.8), (210, 20, 30, 255), stroke=int(h * 0.05), stroke_fill=kg.WHITE,
                       shadow=False)
    im.paste(q, (int(w / 2 - q.width / 2), int(h / 2 - q.height / 2 + h * 0.04)), q)
    return im


@ss
def argentina(w, h):
    im = Image.new("RGB", (w, h), (116, 172, 223))
    d = ImageDraw.Draw(im)
    d.rectangle((0, h / 3, w, 2 * h / 3), fill=WHITE3)
    r = h * 0.11
    d.ellipse((w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r), fill=(246, 180, 14))
    return im


def france(w, h):
    return F.vbands([(0, 35, 149), WHITE3, (237, 41, 57)], w, h)


def west_germany(w, h):
    return F.hbands([(0, 0, 0), (221, 0, 0), (255, 206, 0)], w, h)


FLAGS = {"hawaii": hawaii, "uk": union_jack, "scotland": scotland, "patrick": patrick, "england": england,
         "georgia": georgia, "wales": wales_q, "argentina": argentina, "france": france,
         "wgermany": west_germany}
BIG = {"hawaii": (840, 420), "uk": (840, 420), "georgia": (720, 480)}
TITLE = {"hawaii": "FIND THE FLAGS IN HAWAII", "uk": "FIND THE FLAGS IN THE UK FLAG",
         "georgia": "FIND THE FLAGS IN GEORGIA"}

CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def txt(s, size, col=kg.WHITE, stroke=10):
    return cached(("t", s, size, col, stroke), lambda: kg.text_sprite(s, size, col, stroke=stroke))


def trophy(col=(246, 196, 48), w=70, h=74):
    im = Image.new("RGBA", (2 * w, 2 * h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o, c = (60, 40, 10, 255), col + (255,)
    d.arc((4, 22, 56, 90), 90, 270, fill=o, width=16)
    d.arc((84, 22, 136, 90), 270, 90, fill=o, width=16)
    d.arc((8, 26, 52, 86), 90, 270, fill=c, width=8)
    d.arc((88, 26, 132, 86), 270, 90, fill=c, width=8)
    d.chord((24, -40, 116, 96), 0, 180, fill=c, outline=o, width=6)
    d.rectangle((24, 10, 116, 28), fill=c)
    d.line((24, 10, 116, 10), fill=o, width=6)
    d.rectangle((60, 94, 80, 118), fill=c, outline=o, width=5)
    d.rounded_rectangle((36, 116, 104, 144), 8, fill=c, outline=o, width=6)
    return im.resize((w, h), Image.LANCZOS)


def mini_icon(key, w=96, h=64):
    return F.card(FLAGS[key](w, h), pad=4, r=8)


# ---------------------------------------------------------------- partie 1 : manches et evenements
ROUNDS = [(0.0, "hawaii"), (T(1, 5, "three flags"), "uk"), (T(1, 12, "Georgia."), "georgia")]
CANTON = (0, 0, 7 / 16, 0.5)
EVENTS = [
    (T(1, 1, "In the corner") + 0.1, "box", ("hawaii", CANTON)),
    (T(1, 1, "UK flag") + 0.2, "found", ("uk", "THE UK")),
    (T(1, 3, "only US state"), "sticker", ("THE ONLY US STATE", "WITH A FOREIGN FLAG!")),
    (T(1, 5, "white X") + 0.1, "hl", "saltire_w"),
    (T(1, 5, "Scotland") + 0.1, "found", ("scotland", "SCOTLAND")),
    (T(1, 7, "red X") + 0.1, "hl", "saltire_r"),
    (T(1, 7, "Ireland") + 0.4, "found", ("patrick", "IRELAND")),
    (T(1, 8) + 0.3, "hl", "cross"),
    (T(1, 9) + 0.1, "found", ("england", "ENGLAND")),
    (T(1, 9) + 0.1, "confetti", None),
    (T(1, 10) + 0.1, "found", ("wales", "WALES?")),
    (T(1, 11) + 0.6, "nope", "WALES?"),
    (T(1, 15, "Big red cross") + 0.2, "hl", "big"),
    (T(1, 15, "England!") + 0.1, "found", ("england", "ENGLAND")),
    (T(1, 15, "four tiny") + 0.2, "hl", "small"),
    (T(1, 15, "four tiny") + 0.9, "found", ("england", "x4 TINY?")),
    (T(1, 16) + 0.9, "nope", "x4 TINY?"),
    (T(1, 17) + 0.1, "five", None),
    (T(1, 18) + 0.2, "rage", None),
]
RAGE = T(1, 18) + 0.2


def state_at(t):
    r = max(i for i, (t0, _) in enumerate(ROUNDS) if t >= t0)
    t0, flag = ROUNDS[r]
    t1 = ROUNDS[r + 1][0] if r + 1 < len(ROUNDS) else P2
    return flag, t0, [e for e in EVENTS if t0 <= e[0] < t1]


def confetti(img, t0, t):
    if not 0 <= t - t0 < 1.8:
        return
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    cols = [(255, 210, 63), (235, 40, 40), (255, 255, 255), (60, 140, 255), (86, 200, 90)]
    for k in range(70):
        x0 = rng.uniform(60, 1020)
        vy = rng.uniform(500, 900)
        y = 120 + (t - t0) * vy - rng.uniform(0, 300)
        x = x0 + 40 * math.sin((t - t0) * 6 + k)
        if 0 < y < 1150:
            a = (t - t0) * 8 + k
            sx, sy = 14 * abs(math.cos(a)) + 3, 9
            d.rectangle((x - sx, y - sy, x + sx, y + sy), fill=cols[k % 5])


def part1(img, t, shake):
    flag, t0, ev = state_at(t)
    chip = cached(("chip", flag), lambda: kg.tag_chip(TITLE[flag]))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    bw, bh = BIG[flag]
    fl = cached(("big", flag), lambda: F.card(FLAGS[flag](bw, bh)))
    pop = kg.ease_out_back(min(1.0, (t - t0) / 0.35)) if (t - t0 < 0.35 and t0 > 0) else 1.0
    cy = 180 + bh / 2 + 10
    kg.place(img, fl, (fl.width / 2, fl.height / 2), (540 + shake, cy), max(0.01, pop))
    left, top = 540 - bw / 2 + shake, cy - bh / 2
    # surbrillance verte d'une partie du drapeau
    hls = [e for e in ev if e[1] == "hl" and e[0] <= t < e[0] + 2.4]
    if hls and pop >= 0.999:
        part = hls[-1][2]
        polys = uk_parts(bw, bh)[part] if flag == "uk" else georgia_parts(bw, bh)[part]
        m = cached(("hlm", flag, part), lambda: part_mask(bw, bh, polys))
        k = min(1.0, (t - hls[-1][0]) / 0.2)
        a = k * (0.55 + 0.12 * math.sin((t - hls[-1][0]) * 9))
        lvl = int(255 * a)
        inv = cached(("hli", flag, part, lvl), lambda: m.point(lambda v: int((255 - v) * lvl / 255)))
        img.paste(Image.new("RGB", (bw, bh), (8, 10, 24)), (int(left), int(top)), inv)
    d = ImageDraw.Draw(img)
    boxes = [e for e in ev if e[1] == "box" and t >= e[0]]
    if boxes:
        (x0, y0, x1, y1) = boxes[-1][2][1]
        a = min(1.0, (t - boxes[-1][0]) / 0.15)
        pad = 8 * (1 - a)
        d.rounded_rectangle((left + x0 * bw - pad, top + y0 * bh - pad, left + x1 * bw + pad, top + y1 * bh + pad),
                            10, outline=(60, 230, 80), width=12)
    found = [e for e in ev if e[1] == "found" and t >= e[0]]
    nopes = {e[2]: e[0] for e in ev if e[1] == "nope" and t >= e[0]}
    n = len(found)
    mw, mh = 190, 127
    gap = 20
    for i, e in enumerate(found):
        key, label = e[2]
        nrow = min(4, n)
        x = 540 - (nrow * mw + (nrow - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        y = cy + bh / 2 + 110
        s = kg.ease_out_back(min(1.0, (t - e[0]) / 0.3))
        mf = cached(("mini", key), lambda: F.card(FLAGS[key](mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = txt(label, 38, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s))
        if label in nopes:
            k = min(1.0, (t - nopes[label]) / 0.2)
            L = 70 * k
            d = ImageDraw.Draw(img)
            d.line((x - L, y - L * 0.7, x + L, y + L * 0.7), fill=(235, 40, 40), width=16)
            d.line((x - L, y + L * 0.7, x + L, y - L * 0.7), fill=(235, 40, 40), width=16)
    for e in ev:
        if e[1] == "sticker" and t >= e[0]:
            a = kg.ease_out_back(min(1.0, (t - e[0]) / 0.3))
            l1 = txt(e[2][0], 58, kg.YELLOW, 11)
            l2 = txt(e[2][1], 58, kg.YELLOW, 11)
            kg.place(img, l1, (l1.width / 2, l1.height / 2), (540, 935), max(0.01, a), None, 3)
            kg.place(img, l2, (l2.width / 2, l2.height / 2), (540, 1005), max(0.01, a), None, 3)
        if e[1] == "five" and t >= e[0]:
            a = kg.ease_out_back(min(1.0, (t - e[0]) / 0.3))
            st = cached(("five",), lambda: kg.text_sprite("5 ENGLANDS!", 104, (235, 40, 40, 255), stroke=14,
                                                        stroke_fill=kg.WHITE))
            kg.place(img, st, (st.width / 2, st.height / 2), (540, 960), max(0.01, a), None, -6)
        if e[1] == "confetti":
            confetti(img, e[0], t)


# ---------------------------------------------------------------- partie 2 : l'histoire
NAVY = F.NAVY
GOLD, SILVER, BRONZE, SKY = F.GOLD, F.SILVER, F.BRONZE, (120, 200, 255)
PICK = T(2, 1, "England.") + 0.15

PAGES = [  # (debut, nom, lignes : (temps, cle, fabrique))
    (PICK, "story", [
        (T(2, 2, "Football Association"), "c1863",
         lambda: F.fact_card("1863", "THE FA IS BORN IN LONDON", SKY)),
        (T(2, 3) + 0.2, "oldest", lambda: F.fact_card("#1", "OLDEST FA IN THE WORLD", GOLD)),
        (T(2, 5, "1872"), "c1872", lambda: F.fact_card("1872", "1ST INTERNATIONAL: 0-0", SKY,
                                                     mini_icon("scotland"))),
    ]),
    (T(2, 9), "story2", [
        (T(2, 9) + 0.3, "facup", lambda: F.fact_card("1872", "1ST FA CUP FINAL", SKY, trophy(SILVER))),
        (T(2, 10, "1888") + 0.1, "c1888", lambda: F.fact_card("1888", "1ST LEAGUE IN THE WORLD", SKY)),
        (T(2, 11) + 0.4, "preston", lambda: F.fact_card("0", "DEFEATS FOR PRESTON", GOLD)),
    ]),
    (T(2, 13), "wc66", [
        (T(2, 13) + 0.3, "host", lambda: F.fact_card("1966", "ENGLAND HOSTS THE WORLD CUP", SKY)),
        (T(2, 14) + 0.2, "win", lambda: F.fact_card("4-2", "WORLD CHAMPIONS!", GOLD, trophy())),
        (T(2, 15) + 0.3, "hat", lambda: F.fact_card("x3", "1ST HAT-TRICK IN A FINAL", GOLD)),
    ]),
    (T(2, 17), "wc26", [
        (T(2, 17) + 0.2, "sixty", lambda: F.fact_card("60", "YEARS WAITING...", SKY)),
        (T(2, 19, "Semi-final") + 0.2, "semi", lambda: F.fact_card("1-2", "SEMI-FINAL VS", SKY,
                                                                   mini_icon("argentina"))),
        (T(2, 20, "Miami") + 0.6, "third", lambda: F.fact_card("6-4", "3RD PLACE VS", BRONZE,
                                                              mini_icon("france"))),
    ]),
    (T(2, 22), "clubs", []),
    (T(2, 29), "next", []),
]
STICKERS = [  # (temps, page, texte, ligne)
    (T(2, 12) + 0.1, "story2", "THE INVINCIBLES!", 2),
    (T(2, 21) + 0.2, "wc26", "BEST SINCE 1966!", 2),
]
CLUBS = [  # (temps, nom, titres de championnat, coupes d'Europe)
    (T(2, 23) + 0.2, "LIVERPOOL", "20", "6"),
    (T(2, 25) + 0.2, "MAN UNITED", "20", "3"),
    (T(2, 26) + 0.3, "ARSENAL", "14", "-"),
    (T(2, 27) + 0.2, "CHELSEA", "6", "2"),
    (T(2, 27, "Nottingham") if False else T(2, 27) + 1.3, "NOTT'M FOREST", "1", "2"),
]
C13 = T(2, 24) + 0.2
C6 = T(2, 28) + 0.2
NEXT = T(2, 29)
NOTEN = T(2, 30) + 0.2


def club_row(name, league, euro, first):
    w, h = 940, 92
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=NAVY, outline=(246, 196, 48, 255) if first else
                        (10, 12, 26, 255), width=6 if first else 5)
    nm = kg.text_sprite(name, 46, kg.WHITE, stroke=0, shadow=False)
    lay.paste(nm, (30, int(h / 2 - nm.height / 2 + 4)), nm)
    for cx, val, col in ((650, league, GOLD), (845, euro, SKY)):
        d.ellipse((cx - 40, h / 2 - 38, cx + 40, h / 2 + 38), fill=col + (255,), outline=(10, 12, 26, 255),
                  width=4)
        v = kg.text_sprite(val, 46, (26, 26, 26, 255), stroke=0, shadow=False)
        lay.paste(v, (int(cx - v.width / 2), int(h / 2 - v.height / 2 + 4)), v)
    return lay


def page_at(t):
    cur = None
    for p in PAGES:
        if t >= p[0]:
            cur = p
    return cur


def sticker(img, text, x, y, t0, t, col=(235, 40, 40, 255), size=50, rot=6):
    a = kg.ease_out_back(min(1.0, (t - t0) / 0.25))
    st = cached(("st", text, size), lambda: kg.text_sprite(text, size, col, stroke=9, stroke_fill=kg.WHITE,
                                                          shadow=False))
    kg.place(img, st, (st.width / 2, st.height / 2), (x, y), 1.1 * max(0.01, a), None, rot)


def part2(img, t, shake):
    if t < PICK:
        chip = cached(("chip2", "q"), lambda: kg.tag_chip("WHICH COUNTRY TODAY?"))
        kg.place(img, chip, (chip.width / 2, chip.height / 2), (540, 92), 1.55)
        keys = [("scotland", "SCOTLAND"), ("england", "ENGLAND"), ("patrick", "IRELAND"), ("georgia", "GEORGIA")]
        tt = t - P2
        for i, (k, lab) in enumerate(keys):
            x = 150 + i * 260
            y = 430 + 20 * math.sin(t * 4 + i)
            f2 = cached(("mid", k), lambda: F.card(FLAGS[k](220, 147), pad=8, r=14))
            s = kg.ease_out_back(min(1.0, tt / 0.3))
            kg.place(img, f2, (f2.width / 2, f2.height / 2), (x, y), max(0.01, s))
            lb = txt(lab, 38, kg.WHITE, 8)
            kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 125), max(0.01, s))
        q = txt("?", 220, kg.YELLOW, 16)
        kg.place(img, q, (q.width / 2, q.height / 2), (540, 760), 1 + 0.06 * math.sin(t * 6))
        return
    start, name, rows = page_at(t)
    title = "ENGLAND: BIGGEST CLUBS" if name == "clubs" else "ENGLAND: FOOTBALL STORY"
    chip = cached(("chip2", title), lambda: kg.tag_chip(title))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    bw, bh = 840, 420
    big = cached(("bigen",), lambda: F.card(england(bw, bh)))
    s = kg.ease_out_back(min(1.0, (t - PICK) / 0.4))
    sc = 1.0
    if name in ("clubs", "next") or t >= PAGES[4][0]:
        k = min(1.0, (t - PAGES[4][0]) / 0.4)
        sc = 1.0 - 0.60 * kg.ease_in_out(k)
    cy = 190 + bh * sc / 2
    kg.place(img, big, (big.width / 2, big.height / 2), (540 + shake, cy), max(0.01, s * sc))
    if t >= NOTEN:
        k = min(1.0, (t - NOTEN) / 0.2)
        L = 300 * sc * k
        d = ImageDraw.Draw(img)
        d.line((540 - L, cy - L * 0.55, 540 + L, cy + L * 0.55), fill=(235, 40, 40), width=30)
        d.line((540 - L, cy + L * 0.55, 540 + L, cy - L * 0.55), fill=(235, 40, 40), width=30)
    if name == "clubs":
        y0 = cy + bh * sc / 2 + 60
        hl = txt("LEAGUE", 30, kg.YELLOW, 7)
        he = txt("EUROPEAN CUPS", 30, kg.YELLOW, 7)
        kg.place(img, hl, (hl.width / 2, hl.height / 2), (540 - 470 + 650, y0 - 6))
        kg.place(img, he, (he.width / 2, he.height / 2), (540 - 470 + 845, y0 - 6))
        for j, (tc, nm, lg, eu) in enumerate(CLUBS):
            if t < tc:
                continue
            row = cached(("club", nm), lambda: club_row(nm, lg, eu, j == 0))
            a = kg.ease_out_back(min(1.0, (t - tc) / 0.3))
            kg.place(img, row, (row.width / 2, row.height / 2), (540 + shake, y0 + 60 + j * 100), max(0.01, a))
        if t >= C13:
            sticker(img, "13 EUROPEAN TROPHIES!", 300, y0 + 2, C13, t, size=40, rot=-4)
        if t >= C6:
            sticker(img, "6 ENGLISH CLUBS WON IT!", 540, y0 + 60 + 4 * 100 + 100, C6, t, size=54,
                    rot=-3)
        return
    if name == "next":
        y0 = cy + bh * sc / 2 + 60
        a = kg.ease_out_back(min(1.0, (t - NEXT) / 0.3))
        q1 = txt("WHICH COUNTRY", 96, kg.WHITE, 13)
        q2 = txt("NEXT?", 120, kg.YELLOW, 14)
        kg.place(img, q1, (q1.width / 2, q1.height / 2), (540, y0 + 40), max(0.01, a))
        kg.place(img, q2, (q2.width / 2, q2.height / 2), (540, y0 + 150), max(0.01, a))
        ch = cached(("chip2", "cm"), lambda: kg.big_chip("COMMENT BELOW", 52, kg.YELLOW))
        kg.place(img, ch, (ch.width / 2, ch.height / 2), (540, y0 + 275), 1.3 * max(0.01, a))
        return
    y0 = cy + bh / 2 + 80
    for j, (tc, key, mk) in enumerate(rows):
        if t < tc:
            continue
        c = cached(("card", key), mk)
        a = kg.ease_out_back(min(1.0, (t - tc) / 0.3))
        kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, y0 + j * 122), max(0.01, a))
    for (ts, pg, text, line) in STICKERS:
        if pg == name and t >= ts:
            sticker(img, text, 690, y0 + line * 122 + 80, ts, t, size=54, rot=-3)


# ---------------------------------------------------------------- personnages : emotions, bouche, yeux
DEF_LISTEN = {"Kik": "happy", "Grip": "grumpy"}
REACT = {  # (partie, replique) -> expression de celui qui ecoute
    (1, 1): "surprised", (1, 3): "annoyed", (1, 5): "annoyed", (1, 6): "mischief", (1, 9): "surprised",
    (1, 11): "sad", (1, 15): "annoyed", (1, 17): "annoyed", (1, 18): "laugh",
    (2, 2): "proud", (2, 7): "sad", (2, 8): "annoyed", (2, 13): "excited", (2, 14): "proud",
    (2, 17): "sad", (2, 19): "sad", (2, 20): "smug", (2, 23): "amazed", (2, 30): "annoyed",
}


def expr_for(who, tag):
    if who == "Kik":
        return FC.KIK_TAGS.get(tag, "excited") if tag else "happy"
    return FC.GRIP_TAGS.get(tag, "smug") if tag else "smug"


def blink_times(seed, total):
    rng = np.random.default_rng(seed)
    out, t = [], rng.uniform(0.8, 2.0)
    while t < total:
        out.append(t)
        t += rng.uniform(2.2, 4.6)
    return out


BLINK = {"Kik": blink_times(11, TOTAL), "Grip": blink_times(23, TOTAL)}


def blinking(who, t):
    return any(0 <= t - b < 0.13 for b in BLINK[who])


def mouth_level(t):
    i = int(t / 0.01)
    if i >= len(ENV):
        return 0
    v = ENV[max(0, i - 1): i + 3].mean()
    r = v / P95
    return 0 if r < 0.12 else (1 if r < 0.35 else (2 if r < 0.65 else 3))


def char_states(t):
    cur = [tr for tr in TURNS if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.2]
    last = [tr for tr in TURNS if tr["ts"] <= t]
    st = {"Kik": DEF_LISTEN["Kik"], "Grip": DEF_LISTEN["Grip"]}
    speaker = None
    ref = cur[-1] if cur else (last[-1] if last else None)
    if ref:
        who = ref["who"]
        other = "Grip" if who == "Kik" else "Kik"
        tag = None
        for (te, tg) in ref["emo"]:
            if t >= te:
                tag = tg
        st[who] = expr_for(who, tag)
        st[other] = REACT.get((ref["part"], ref["i"]), DEF_LISTEN[other])
        if cur:
            speaker = who
    return st, speaker


# ---------------------------------------------------------------- rendu
def render(out_mp4):
    sk = F.sky()
    strip = F.ground_strip()
    tmp = out_mp4 + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    nf = int(round(TOTAL * FPS))
    stills = [float(x) for x in os.environ.get("STILLS", "").split(",") if x]
    frames = [int(round(x * FPS)) for x in stills] if stills else range(nf)
    first = [None]
    if stills and 0 not in frames:
        frames = [0] + list(frames)
    ground_y = H - 520 + 200
    for f in frames:
        t = f / FPS
        img = sk.copy()
        shake = 0
        if RAGE <= t < RAGE + 1.6:
            shake = 14 * math.sin(t * 70) * math.exp(-(t - RAGE) * 1.5)
        off = int(t * 260) % (strip.width - W)
        sl = strip.crop((off, 0, off + W, 520))
        img.paste(sl, (0, H - 520), sl)
        if t >= P2:
            part2(img, t, shake)
        else:
            part1(img, t, shake)
        st, speaker = char_states(t)
        d = ImageDraw.Draw(img)
        for cx in (230, 840):
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 70), fill=(126, 84, 48), outline=(70, 46, 26),
                        width=4)
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 22), fill=(86, 186, 60), outline=(40, 110, 30),
                        width=4)
        rage = RAGE <= t < P2
        lv = mouth_level(t)
        part = 1 if t < P2 else 2
        # Grip
        g_talk = speaker == "Grip"
        glook = (1.0, 0.0) if (g_talk or part == 2) else (0.6, -0.8)
        gs = FC.grip_face(st["Grip"], lv if g_talk else 0, blinking("Grip", t), glook)
        gb = (14 * abs(math.sin(t * 11)) if g_talk else 6 * abs(math.sin(t * 4))) + \
             (40 * abs(math.sin(t * 18)) if rage else 0)
        gp = FC.grip_pivot()
        kg.place(img, gs, gp, (230 + shake, ground_y - (kg.GRIP_FEET - kg.GRIP_C[1]) * FC.GRIP_SCALE - gb), 1.0,
                 1.0, (8 * math.sin(t * 20) if rage else 3 * math.sin(t * 3)))
        # Kik
        k_talk = speaker == "Kik"
        klook = (-0.6, -0.8) if (k_talk and part == 1) else (-1.0, 0.0)
        ks = FC.kik_face(st["Kik"], lv if k_talk else 0, blinking("Kik", t), klook)
        kb = 20 * abs(math.sin(t * 10)) if k_talk else 8 * abs(math.sin(t * 5))
        if st["Kik"] == "laugh" and not k_talk:
            kb += 10 * abs(math.sin(t * 16))
        kp = FC.kik_pivot()
        kg.place(img, ks, kp, (840 + shake, ground_y - kg.KIK_R * FC.KIK_SCALE - kb), 1.0, 1.0,
                 4 * math.sin(t * 6))
        # accroche des la premiere image
        hook_end = T(1, 1)
        if t < hook_end:
            hk = cached(("hook",), lambda: kg.hook_sprite("HOW MANY FLAGS", "CAN YOU FIND?"))
            if f < 6:
                hs = 1 + 0.14 * (1 - kg.ease_out(f / 6))
            elif t > hook_end - 0.2:
                hs = max(0.01, (hook_end - t) / 0.2)
            else:
                hs = 1 + 0.03 * math.sin((f - 6) * 0.6)
            kg.place(img, hk, (hk.width / 2, hk.height / 2), (540, 905), 0.8 * hs, 0.8 * hs)
        # bulle : 2 ou 3 mots a la fois
        cur = [tr for tr in TURNS if tr["ts"] <= t < tr["ts"] + tr["du"] + 0.25]
        if cur:
            tr = cur[-1]
            ch, c0 = F.chunk_at(tr["text"], tr["ts"], tr["du"], t)
            F.draw_bubble(img, tr["who"], ch, t - c0, rage and tr["who"] == "Grip", shake)
        if f == 0:
            first[0] = img.convert("RGB")
        if first[0] is not None and f >= nf - LOOP_F:
            k = kg.ease_in_out((f - (nf - LOOP_F) + 1) / (LOOP_F + 1))
            bx = -330 + (W + 660) * k
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon([(-10, -10), (bx + 260, -10), (bx - 260, H + 10), (-10, H + 10)], fill=255)
            out_im = img.convert("RGB")
            out_im.paste(first[0], (0, 0), mask)
            ImageDraw.Draw(out_im).polygon([(bx + 250, -10), (bx + 300, -10), (bx - 220, H + 10),
                                            (bx - 270, H + 10)], fill=(255, 255, 255))
            img = out_im
        if stills:
            img.convert("RGB").save(f"still_{t:06.2f}.jpg", quality=85)
            continue
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return tmp, nf


# ---------------------------------------------------------------- son
def audio(path, nf, voice):
    import wave
    syn = kg.Synth()
    S = syn.sfx()
    n = int(nf / FPS * SR) + SR
    mix = np.zeros(n)

    def put(sec, sig, gain):
        if isinstance(sig, str):
            sig = S[sig]
        i = int(sec * SR)
        j = min(n, i + len(sig))
        if j > i:
            mix[i:j] += gain * sig[: j - i]

    for (t, kind, _) in EVENTS:
        if kind == "found":
            put(t, F.coin(), 0.55)
            put(t + 0.02, "pop", 0.25)
        elif kind in ("box", "hl"):
            put(t, F.blip(), 0.4)
        elif kind == "nope":
            put(t, F.buzzer(), 0.5)
        elif kind == "rage":
            put(t, F.buzzer(), 0.6)
            put(t, "scratch", 0.4)
        elif kind in ("confetti", "five"):
            put(t, F.powerup(), 0.45)
        elif kind == "sticker":
            put(t, "pop", 0.4)
    for (t0, _) in ROUNDS[1:]:
        put(t0 - 0.35, F.powerup(), 0.45)
        put(t0, "whoosh", 0.45)
    put(P2, "whoosh", 0.5)
    put(PICK, F.powerup(), 0.5)
    for (st, name, rows) in PAGES[1:]:
        put(st, "whoosh", 0.45)
    for (st, name, rows) in PAGES:
        for (tc, key, _) in rows:
            put(tc, F.coin(), 0.45)
    for (ts, *_r) in STICKERS:
        put(ts, F.blip(), 0.5)
        put(ts + 0.08, F.coin(), 0.45)
    for (tc, *_r) in CLUBS:
        put(tc, F.coin(), 0.45)
    for ts in (C13, C6):
        put(ts, F.blip(), 0.5)
        put(ts + 0.08, F.powerup(), 0.4)
    put(NOTEN, F.buzzer(), 0.45)
    put(NOTEN + 0.05, "boing", 0.5)
    m = F.parkour_music(nf / FPS)
    fade = np.minimum(1, np.arange(len(m)) / (0.3 * SR)) * np.minimum(1, (len(m) - np.arange(len(m))) / (0.6 * SR))
    mix[: len(m)] += 0.15 * m * fade
    v = voice[:n]
    mix[: len(v)] += 0.95 * v
    mix = syn.norm(np.tanh(mix * 1.05), 0.92)[: int(nf / FPS * SR)]
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "england.mp4"
    if os.environ.get("STILLS"):
        render(out)
        sys.exit(0)
    vid = out + ".video.mp4"
    if not os.path.exists(vid) or "--rerender" in sys.argv:
        vid, nf = render(out)
    nf = int(round(TOTAL * FPS))
    wav = out + ".wav"
    audio(wav, nf, VOICE)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", out], check=True)
    os.remove(wav)
    print("OK", out, round(TOTAL, 2))

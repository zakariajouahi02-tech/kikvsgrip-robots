#!/usr/bin/env python3
"""Prototype « Kik & Grip : find the flags hidden in the flag » (calé sur le dialogue vidIQ, 39 s).

Usage : python flags_in_flag.py sortie.mp4 [dialogue.mp3]
Sans dialogue.mp3, la video sort avec la musique et les bruitages seulement.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/kikvsgrip")
import kikgrip as kg  # noqa: E402

W, H, FPS = 1080, 1920, 30
SR = kg.SR

# ---------------------------------------------------------------- dialogue (minutage renvoye par vidIQ)
TURNS = [
    ("Grip", 0.00, 3.32, "Kik. Find the flags hidden in the flag of Texas."),
    ("Kik", 3.32, 4.36, "Easy! White on top, red on the bottom... Poland!"),
    ("Grip", 7.68, 1.12, "Lucky guess."),
    ("Kik", 8.80, 4.00, "Flip it upside down... Indonesia! And Monaco!"),
    ("Grip", 12.80, 1.12, "That's cheating."),
    ("Kik", 13.92, 3.52, "And the blue part with the star... Somalia!"),
    ("Grip", 17.44, 5.04, "Somalia is LIGHT blue, genius. Next. Mexico."),
    ("Kik", 22.48, 2.96, "Take away the eagle... it's Italy!"),
    ("Grip", 25.44, 4.40, "Fine. Last one. The USA. You'll never..."),
    ("Kik", 29.84, 2.32, "Red, white, red! Austria!"),
    ("Grip", 32.16, 1.04, "Wait, what?"),
    ("Kik", 33.20, 3.92, "And Poland. And Indonesia. And Monaco."),
    ("Grip", 37.12, 1.92, "STOP SAYING POLAND!"),
]
P2 = 39.25  # debut de la 2e partie (histoire du soccer en Pologne)
TURNS2 = [
    ("Kik", 0.00, 3.04, "Okay, okay. Which country do we talk about today?"),
    ("Grip", 3.04, 2.68, "Poland. Obviously."),
    ("Kik", 5.72, 4.84, "Yes! Poland's football federation was born in 1919!"),
    ("Grip", 10.56, 4.32, "Their first match was in 1921. They lost 1-0 to Hungary."),
    ("Kik", 14.88, 6.00, "But they finished third at the World Cup, twice! 1974 and 1982!"),
    ("Grip", 20.88, 0.96, "Biggest club?"),
    ("Kik", 21.84, 3.92, "Legia Warsaw! 15 league titles, the record!"),
    ("Grip", 25.76, 3.68, "Then Górnik Zabrze and Ruch Chorzów. 14 each."),
    ("Kik", 29.44, 2.80, "And Górnik won 5 titles in a row!"),
    ("Grip", 32.24, 2.48, "Which country next? Tell us in the comments."),
    ("Kik", 34.72, 1.76, "Not Poland!"),
]
TURNS += [(w, P2 + a, b, c) for (w, a, b, c) in TURNS2]
TOTAL = P2 + 36.44 + 0.55
HOOK_END = 3.32  # Kik repond « Easy! »
LOOP_F = 14  # images de la transition de fin vers le debut
# cartes de la 2e partie : (temps absolu, cle)
CARDS = {
    "pick": P2 + 3.6, "c1919": P2 + 8.6, "c1921": P2 + 12.4, "wc": P2 + 17.6, "clubs": P2 + 20.9,
    "legia": P2 + 22.6, "gornik": P2 + 27.2, "ruch": P2 + 28.4, "streak": P2 + 31.0, "next": P2 + 32.3,
    "notpl": P2 + 34.9,
}

# manches : (debut, drapeau)
ROUNDS = [(0.0, "texas"), (21.7, "mexico"), (27.0, "usa")]
# evenements : (temps, type, donnees)
EVENTS = [
    (6.9, "box", ("texas", (1 / 3, 0, 1, 1))), (7.0, "found", ("poland", "POLAND")),
    (9.4, "flip", None),
    (11.2, "found", ("indonesia", "INDONESIA")), (12.3, "found", ("monaco", "MONACO")),
    (14.6, "box", ("texas", (0, 0, 1 / 3, 1))), (16.9, "found", ("somalia", "SOMALIA")),
    (18.6, "nope", "SOMALIA"),
    (23.2, "eagle_off", None), (24.9, "box", ("mexico", (0, 0, 1, 1))), (25.0, "found", ("italy", "ITALY")),
    (30.6, "box", ("usa", (0.4, 0, 1, 3 / 13))), (31.6, "found", ("austria", "AUSTRIA")),
    (33.9, "box", ("usa", (0.4, 1 / 13, 1, 3 / 13))), (34.0, "found", ("poland", "POLAND")),
    (35.1, "box", ("usa", (0.4, 0, 1, 2 / 13))), (35.2, "found", ("indonesia", "INDONESIA")),
    (36.4, "found", ("monaco", "MONACO")),
    (37.3, "rage", None),
]

# ---------------------------------------------------------------- drapeaux
def star(d, cx, cy, r, fill):
    d.polygon(kg.star_pts(cx, cy, r, rot=0, inner=0.38), fill=fill)


def hbands(cols, w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        d.rectangle((0, round(i * h / len(cols)), w, round((i + 1) * h / len(cols))), fill=c)
    return im


def vbands(cols, w, h):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cols):
        d.rectangle((round(i * w / len(cols)), 0, round((i + 1) * w / len(cols)), h), fill=c)
    return im


def texas(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, h // 2, w, h), fill=(191, 10, 48))
    d.rectangle((0, 0, w // 3, h), fill=(0, 40, 104))
    star(d, w // 6, h // 2, h * 0.2, (255, 255, 255))
    return im


def mexico(w, h, eagle=1.0):
    im = vbands([(0, 104, 71), (255, 255, 255), (206, 17, 38)], w, h)
    if eagle > 0.01:
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cx, cy, r = w / 2, h / 2, h * 0.2
        a = int(255 * eagle)
        brown, green = (112, 66, 28, a), (40, 120, 60, a)
        d.arc((cx - r, cy - r * 0.8, cx + r, cy + r * 1.1), 25, 155, fill=green, width=max(3, int(h * 0.025)))
        d.rounded_rectangle((cx - r * 0.12, cy + r * 0.15, cx + r * 0.12, cy + r * 0.7), 6, fill=green)  # cactus
        d.polygon([(cx - r * 0.85, cy - r * 0.55), (cx - r * 0.15, cy - r * 0.05), (cx - r * 0.2, cy + r * 0.25)], fill=brown)
        d.polygon([(cx + r * 0.85, cy - r * 0.55), (cx + r * 0.15, cy - r * 0.05), (cx + r * 0.2, cy + r * 0.25)], fill=brown)
        d.ellipse((cx - r * 0.28, cy - r * 0.35, cx + r * 0.28, cy + r * 0.3), fill=brown)
        d.ellipse((cx - r * 0.12, cy - r * 0.62, cx + r * 0.16, cy - r * 0.3), fill=brown)
        im.paste(lay, (0, 0), lay)
    return im


def usa(w, h):
    red, white, blue = (178, 34, 52), (255, 255, 255), (60, 59, 110)
    im = hbands([red if i % 2 == 0 else white for i in range(13)], w, h)
    d = ImageDraw.Draw(im)
    cw, ch = w * 0.4, h * 7 / 13
    d.rectangle((0, 0, cw, ch), fill=blue)
    for r in range(9):
        n = 6 if r % 2 == 0 else 5
        for c in range(n):
            x = cw * (c * 2 + (1 if r % 2 == 0 else 2)) / 12
            y = ch * (r + 1) / 10
            star(d, x, y, ch * 0.035, white)
    return im


def somalia(w, h):
    im = Image.new("RGB", (w, h), (65, 137, 221))
    star(ImageDraw.Draw(im), w / 2, h / 2, h * 0.27, (255, 255, 255))
    return im


FLAGS = {
    "texas": texas, "mexico": mexico, "usa": usa, "somalia": somalia,
    "poland": lambda w, h: hbands([(255, 255, 255), (220, 20, 60)], w, h),
    "indonesia": lambda w, h: hbands([(206, 17, 38), (255, 255, 255)], w, h),
    "monaco": lambda w, h: hbands([(206, 17, 38), (255, 255, 255)], w, h),
    "italy": lambda w, h: vbands([(0, 146, 70), (255, 255, 255), (206, 43, 55)], w, h),
    "austria": lambda w, h: hbands([(200, 16, 46), (255, 255, 255), (200, 16, 46)], w, h),
    "hungary": lambda w, h: hbands([(206, 41, 57), (255, 255, 255), (71, 112, 80)], w, h),
}
BIG = {"texas": (840, 560), "mexico": (840, 480), "usa": (840, 442)}
TITLE = {"texas": "TEXAS", "mexico": "MEXICO", "usa": "THE USA"}


def card(im, pad=10, r=22):
    w, h = im.size
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w + 2 * pad - 1, h + 2 * pad - 1), r + pad, fill=(18, 22, 38, 255))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    out.paste(im, (pad, pad), m)
    return out


# ---------------------------------------------------------------- decor « jeu de plateformes » (le notre)
def sky():
    top, bot = np.array((92, 170, 255)), np.array((190, 228, 255))
    y = np.linspace(0, 1, H)[:, None]
    g = (top * (1 - y) + bot * y).astype(np.uint8)
    im = Image.fromarray(np.repeat(g[:, None, :], W, axis=1).reshape(H, W, 3))
    d = ImageDraw.Draw(im)
    for (x, y, s) in ((120, 1120, 1.0), (760, 1060, 1.3), (430, 1200, 0.8)):
        for dx, dy, r in ((0, 0, 60), (55, -20, 70), (115, 0, 55)):
            d.ellipse((x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s),
                      fill=(255, 255, 255))
    return im


def ground_strip(width=2400):
    """Bande de plateformes qui defile : blocs herbe et terre, trous, pieces."""
    im = Image.new("RGBA", (width, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    x = 0
    B = 80
    while x < width:
        n = int(rng.integers(4, 9))
        lift = int(rng.choice([0, 0, 1, 2]))
        for i in range(n):
            bx = x + i * B
            top = 200 - lift * B
            for row in range(0, (520 - top) // B + 1):
                y0 = top + row * B
                if row == 0:
                    d.rectangle((bx, y0, bx + B - 2, y0 + B - 2), fill=(126, 84, 48))
                    d.rectangle((bx, y0, bx + B - 2, y0 + 22), fill=(86, 186, 60))
                    for k in range(4):
                        d.rectangle((bx + k * 20, y0 + 22, bx + k * 20 + 8, y0 + 30), fill=(86, 186, 60))
                else:
                    d.rectangle((bx, y0, bx + B - 2, y0 + B - 2), fill=(110, 72, 40))
                    d.rectangle((bx + 12, y0 + 14, bx + 26, y0 + 28), fill=(92, 60, 34))
            if rng.random() < 0.35:
                cx, cy = bx + B // 2, top - 70
                d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(255, 205, 40), outline=(160, 110, 0), width=4)
        x += n * B + int(rng.choice([0, B, B]))
    return im


# ---------------------------------------------------------------- caches
CACHE = {}


def cached(key, fn):
    if key not in CACHE:
        CACHE[key] = fn()
    return CACHE[key]


def kik(expr):
    return cached(("kik", expr), lambda: kg.kik_sprite(expr, (0.0, 0.0), None))


def grip(expr, look=(0.3, 0.0)):
    return cached(("grip", expr, look), lambda: kg.grip_sprite(expr, look, None))


def txt(s, size, col, stroke=12):
    return cached(("t", s, size, col, stroke), lambda: kg.text_sprite(s, size, col, stroke=stroke))


def wrap(text, n=22):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines



# ---------------------------------------------------------------- bulles de dialogue
def chunks(text, max_words=3, max_chars=15):
    out, cur = [], []
    for w in text.upper().split():
        if cur and (len(cur) >= max_words or len(" ".join(cur + [w])) > max_chars):
            out.append(cur)
            cur = []
        cur.append(w)
        if w.endswith(("...", "!", ".", "?")):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [" ".join(c) for c in out]


def chunk_at(text, ts, du, t):
    """Morceau en cours selon le temps : chaque mot dure selon sa longueur."""
    cs = chunks(text)
    weights = [sum(len(w) + 2 for w in c.split()) for c in cs]
    tot = sum(weights)
    acc = ts
    for c, wgt in zip(cs, weights):
        end = acc + du * wgt / tot
        if t < end:
            return c, acc
        acc = end
    return cs[-1], acc - du * weights[-1] / tot


HEADS = {"Grip": (300, 1265), "Kik": (820, 1300)}  # pointe de la queue
BUBBLE = {"Grip": (500, 1200), "Kik": (700, 1235)}  # centre x et bas de la bulle


def draw_bubble(img, who, text, age, angry, shake):
    hx, hy = HEADS[who]
    col = (210, 20, 30, 255) if angry else (26, 26, 26, 255)
    sp = cached(("b", text, angry), lambda: kg.text_sprite(text, 74 if len(text) <= 12 else 64, col, stroke=0,
                                                         shadow=False))
    bw, bh = sp.width + 40, sp.height + 10
    bx, by1 = BUBBLE[who]
    cx = min(max(bx, bw / 2 + 24), W - bw / 2 - 24) + shake
    by0 = by1 - bh
    s = 0.86 + 0.14 * kg.ease_out_back(min(1.0, age / 0.14))
    lay = Image.new("RGBA", (int(bw + 40), int(bh + 90)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fill = (255, 236, 236, 255) if angry else (255, 255, 255, 255)
    ox, oy = 20, 10
    d.rounded_rectangle((ox, oy, ox + bw, oy + bh), 34, fill=fill, outline=(26, 26, 26, 255), width=7)
    tx = hx - (cx - bw / 2) + ox  # pointe de la queue vers la tete
    tx = min(max(tx, ox + 30), ox + bw - 30)
    base = min(max(tx + (-40 if who == "Grip" else 40), ox + 40), ox + bw - 40)
    tri = [(base - 26, oy + bh - 4), (base + 26, oy + bh - 4), (tx, oy + bh + min(80, max(30, hy - by1)))]
    d.polygon(tri, fill=fill)
    d.line([tri[0], tri[2], tri[1]], fill=(26, 26, 26, 255), width=7)
    lay.paste(sp, (int(ox + (bw - sp.width) / 2), int(oy + (bh - sp.height) / 2 + 4)), sp)
    kg.place(img, lay, (lay.width / 2, lay.height), (cx, by1 + 62), s, s)


# ---------------------------------------------------------------- 2e partie : l'histoire du soccer polonais
NAVY = (22, 28, 64, 245)
GOLD, SILVER, BRONZE = (246, 196, 48), (196, 204, 214), (205, 127, 50)


def fact_card(left, label, accent, icon=None, w=940, h=104):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=NAVY, outline=(10, 12, 26, 255), width=5)
    d.rounded_rectangle((0, 0, 210, h - 1), 26, fill=accent + (255,))
    d.rectangle((180, 0, 210, h - 1), fill=accent + (255,))
    a = kg.text_sprite(left, 58, (26, 26, 26, 255), stroke=0, shadow=False)
    lay.paste(a, (int(105 - a.width / 2), int(h / 2 - a.height / 2 + 4)), a)
    b = kg.text_sprite(label, 44, kg.WHITE, stroke=0, shadow=False)
    x0 = 232
    lay.paste(b, (x0, int(h / 2 - b.height / 2 + 4)), b)
    if icon is not None:
        lay.paste(icon, (w - icon.width - 22, int(h / 2 - icon.height / 2)), icon)
    return lay


def medal(col, r=34):
    im = Image.new("RGBA", (2 * r + 8, 2 * r + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(r - 8, 0), (r + 16, 0), (r + 4, 26), (r - 20, 26)], fill=(200, 30, 40, 255))
    d.polygon([(r + 8, 0), (r + 32, 0), (r + 20, 26), (r - 4, 26)], fill=(255, 255, 255, 255))
    d.ellipse((4, 22, 2 * r + 4, 2 * r + 22), fill=col + (255,), outline=(90, 60, 20, 255), width=4)
    t = kg.text_sprite("3", 40, (90, 50, 10, 255), stroke=0, shadow=False)
    im.paste(t, (int(r + 4 - t.width / 2), int(r + 22 - t.height / 2 + 3)), t)
    return im


def mini_flag_icon(key, w=96, h=64):
    return card(FLAGS[key](w, h), pad=4, r=8)


def part2(img, t, shake):
    """Partie 2 : choix du pays, puis 3 faits et le podium des clubs."""
    d = ImageDraw.Draw(img)
    tt = t - P2
    pick = CARDS["pick"]
    if t < pick:
        chip = cached(("chip2", "q"), lambda: kg.tag_chip("WHICH COUNTRY TODAY?"))
        kg.place(img, chip, (chip.width / 2, chip.height / 2), (540, 92), 1.55)
        keys = [("austria", "AUSTRIA"), ("poland", "POLAND"), ("indonesia", "INDONESIA"), ("monaco", "MONACO")]
        for i, (k, lab) in enumerate(keys):
            x = 150 + i * 260
            y = 430 + 20 * math.sin(t * 4 + i)
            f2 = cached(("mid", k), lambda: card(FLAGS[k](220, 147), pad=8, r=14))
            s = kg.ease_out_back(min(1.0, tt / 0.3))
            kg.place(img, f2, (f2.width / 2, f2.height / 2), (x, y), max(0.01, s))
            lb = txt(lab, 40, kg.WHITE, 8)
            kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 125), max(0.01, s))
        q = txt("?", 220, kg.YELLOW, 16)
        kg.place(img, q, (q.width / 2, q.height / 2), (540, 760), 1 + 0.06 * math.sin(t * 6))
        return
    chip = cached(("chip2", "pl"), lambda: kg.tag_chip("POLAND: FOOTBALL STORY"))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.55)
    bw, bh = 840, 420
    big = cached(("bigpl",), lambda: card(FLAGS["poland"](bw, bh)))
    s = kg.ease_out_back(min(1.0, (t - pick) / 0.4))
    cy = 180 + bh / 2 + 10
    kg.place(img, big, (big.width / 2, big.height / 2), (540 + shake, cy), max(0.01, s))
    if t >= CARDS["notpl"]:  # « Not Poland! » : grosse croix rouge
        k = min(1.0, (t - CARDS["notpl"]) / 0.2)
        L = 300 * k
        d = ImageDraw.Draw(img)
        d.line((540 - L, cy - L * 0.55, 540 + L, cy + L * 0.55), fill=(235, 40, 40), width=34)
        d.line((540 - L, cy + L * 0.55, 540 + L, cy - L * 0.55), fill=(235, 40, 40), width=34)
    y0 = cy + bh / 2 + 80
    rows = []
    if t < CARDS["clubs"]:
        rows = [("c1919", lambda: fact_card("1919", "FOOTBALL FEDERATION IS BORN", (120, 200, 255))),
                ("c1921", lambda: fact_card("1921", "1ST MATCH: LOST 1-0 TO", (120, 200, 255),
                                            mini_flag_icon("hungary"))),
                ("wc", lambda: fact_card("3RD", "AT THE WORLD CUP: 1974, 1982", BRONZE,
                                         medal(BRONZE)))]
    elif t < CARDS["next"]:
        rows = [("legia", lambda: fact_card("15", "LEGIA WARSAW: THE RECORD", GOLD)),
                ("gornik", lambda: fact_card("14", "GÓRNIK ZABRZE", SILVER)),
                ("ruch", lambda: fact_card("14", "RUCH CHORZÓW", SILVER))]
        hdr = txt("LEAGUE TITLES", 50, kg.YELLOW, 9)
        kg.place(img, hdr, (hdr.width / 2, hdr.height / 2), (540, y0 - 58))
        y0 += 30
    for j, (key, mk) in enumerate(rows):
        if t < CARDS[key]:
            continue
        c = cached(("card", key), mk)
        a = kg.ease_out_back(min(1.0, (t - CARDS[key]) / 0.3))
        kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, y0 + j * 122), max(0.01, a))
        if key == "gornik" and t >= CARDS["streak"]:
            st = cached(("streak",), lambda: kg.text_sprite("5 IN A ROW!", 46, (235, 40, 40, 255), stroke=8,
                                                          stroke_fill=(255, 255, 255, 255), shadow=False))
            sa = kg.ease_out_back(min(1.0, (t - CARDS["streak"]) / 0.25))
            kg.place(img, st, (st.width / 2, st.height / 2), (860, y0 + j * 122 - 34), 1.25 * max(0.01, sa), None, 8)
    if t >= CARDS["next"]:
        a = kg.ease_out_back(min(1.0, (t - CARDS["next"]) / 0.3))
        q1 = txt("WHICH COUNTRY", 96, kg.WHITE, 13)
        q2 = txt("NEXT?", 120, kg.YELLOW, 14)
        kg.place(img, q1, (q1.width / 2, q1.height / 2), (540, y0 + 30), max(0.01, a))
        kg.place(img, q2, (q2.width / 2, q2.height / 2), (540, y0 + 140), max(0.01, a))
        chip = cached(("chip2", "cm"), lambda: kg.big_chip("COMMENT BELOW", 52, kg.YELLOW))
        kg.place(img, chip, (chip.width / 2, chip.height / 2), (540, y0 + 262), 1.3 * max(0.01, a))

# ---------------------------------------------------------------- rendu
def state_at(t):
    r = max(i for i, (t0, _) in enumerate(ROUNDS) if t >= t0)
    t0, flag = ROUNDS[r]
    t1 = ROUNDS[r + 1][0] if r + 1 < len(ROUNDS) else TOTAL + 1
    ev = [e for e in EVENTS if t0 <= e[0] < t1]
    return r, flag, t0, ev


def render(out_mp4):
    sk = sky()
    strip = ground_strip()
    tmp = out_mp4 + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    nf = int(round(TOTAL * FPS))
    speed = 260  # px par seconde
    stills = [float(x) for x in os.environ.get("STILLS", "").split(",") if x]
    frames = [int(round(x * FPS)) for x in stills] if stills else range(nf)
    first = [None]
    if stills and 0 not in frames:
        frames = [0] + list(frames)
    for f in frames:
        t = f / FPS
        img = sk.copy()
        r, flag, t0, ev = state_at(min(t, P2 - 0.01))
        shake = 0
        if 37.3 <= t < P2:
            shake = 14 * math.sin(t * 70) * math.exp(-(t - 37.3) * 1.5)
        # bande de jeu qui defile
        off = int(t * speed) % (strip.width - W)
        img.paste(strip.crop((off, 0, off + W, 520)), (0, H - 520), strip.crop((off, 0, off + W, 520)))
        found = []
        if t >= P2:
            part2(img, t, shake)
            found = [(v, 'found', None) for k, v in CARDS.items() if k not in ('next', 'notpl')]
        else:
            # titre
            chip = cached(("chip", flag), lambda: kg.tag_chip(f"FIND THE FLAGS IN {TITLE[flag]}"))
            kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.55)
            # grand drapeau
            bw, bh = BIG[flag]
            eagle = 1.0
            for e in ev:
                if e[1] == "eagle_off" and t >= e[0]:
                    eagle = max(0.0, 1 - (t - e[0]) / 0.5)
            if flag == "mexico":
                fl = card(mexico(bw, bh, eagle))
            else:
                fl = cached(("big", flag), lambda: card(FLAGS[flag](bw, bh)))
            flip = 1.0
            for e in ev:
                if e[1] == "flip" and e[0] <= t < e[0] + 1.6:
                    flip = math.cos(math.pi * min(1.0, (t - e[0]) / 0.8)) if t < e[0] + 0.8 else -1.0
                elif e[1] == "flip" and e[0] + 1.6 <= t < e[0] + 2.2:
                    flip = -math.cos(math.pi * (t - e[0] - 1.6) / 0.6)
            pop = kg.ease_out_back(min(1.0, (t - t0) / 0.35)) if (t - t0 < 0.35 and t0 > 0) else 1.0  # 1re manche : drapeau deja la
            cy = 180 + bh / 2 + 10
            sx, sy = max(0.01, pop), max(0.01, abs(flip) * pop)
            im = fl if flip >= 0 else fl.transpose(Image.FLIP_TOP_BOTTOM)
            kg.place(img, im, (im.width / 2, im.height / 2), (540 + shake, cy), sx, sy)
            d = ImageDraw.Draw(img)
            # cadres verts (le plus recent reste)
            boxes = [e for e in ev if e[1] == "box" and t >= e[0]]
            if boxes and abs(flip) > 0.99:
                (x0, y0, x1, y1) = boxes[-1][2][1]
                left, top = 540 - bw / 2, cy - bh / 2
                a = min(1.0, (t - boxes[-1][0]) / 0.15)
                pad = 8 * (1 - a)
                d.rounded_rectangle((left + x0 * bw - pad, top + y0 * bh - pad, left + x1 * bw + pad, top + y1 * bh + pad),
                                    10, outline=(60, 230, 80), width=12)
            # drapeaux trouves
            found = [e for e in ev if e[1] == "found" and t >= e[0]]
            nopes = {e[2] for e in ev if e[1] == "nope" and t >= e[0]}
            n = len(found)
            mw, mh = 190, 127
            gap = 20
            cols = min(n, 4) if n else 1
            for i, e in enumerate(found):
                key, label = e[2]
                row, col = divmod(i, 4)
                nrow = min(4, n - row * 4)
                x = 540 - (nrow * mw + (nrow - 1) * gap) / 2 + col * (mw + gap) + mw / 2
                y = cy + bh / 2 + 110 + row * 210
                s = kg.ease_out_back(min(1.0, (t - e[0]) / 0.3))
                mf = cached(("mini", key), lambda: card(FLAGS[key](mw, mh), pad=6, r=12))
                kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
                lb = txt(label, 40, kg.WHITE, 8)
                kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s))
                if label in nopes:
                    d = ImageDraw.Draw(img)
                    k = min(1.0, (t - [q[0] for q in ev if q[1] == "nope"][0]) / 0.2)
                    L = 70 * k
                    d.line((x - L, y - L * 0.7, x + L, y + L * 0.7), fill=(235, 40, 40), width=16)
                    d.line((x - L, y + L * 0.7, x + L, y - L * 0.7), fill=(235, 40, 40), width=16)
        # qui parle (la bulle est dessinee apres les personnages)
        cur = [tr for tr in TURNS if tr[1] <= t < tr[1] + tr[2] + 0.25]
        speaker = cur[-1][0] if cur else None
        # personnages sur leurs plateformes (fixes, le decor defile derriere)
        ground_y = H - 520 + 200
        d = ImageDraw.Draw(img)
        for cx in (230, 840):
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 70), fill=(126, 84, 48), outline=(70, 46, 26), width=4)
            d.rectangle((cx - 150, ground_y, cx + 150, ground_y + 22), fill=(86, 186, 60), outline=(40, 110, 30), width=4)
        rage = 37.3 <= t < P2
        g_talk = speaker == "Grip"
        k_talk = speaker == "Kik"
        gexpr = "panicked" if rage else ("squint" if g_talk else "grumpy")
        if 17.44 <= t < 19.5:
            gexpr = "smug"
        gb = (14 * abs(math.sin(t * 11)) if g_talk else 6 * abs(math.sin(t * 4))) + (40 * abs(math.sin(t * 18)) if rage else 0)
        gs = grip(gexpr, (0.6, 0.0))
        kg.place(img, gs, kg.GRIP_C, (230 + shake, ground_y - (kg.GRIP_FEET - kg.GRIP_C[1]) * 0.62 - gb), 0.62, 0.62,
                 (8 * math.sin(t * 20) if rage else 3 * math.sin(t * 3)))
        kexpr = "cheer" if (k_talk and any(abs(t - e[0]) < 0.6 for e in found)) else ("happy" if k_talk else "determined")
        kb = 20 * abs(math.sin(t * 10)) if k_talk else 8 * abs(math.sin(t * 5))
        ks = kik(kexpr)
        kr = 0.55
        kg.place(img, ks, kg.KIK_C, (840 + shake, ground_y - kg.KIK_R * kr - kb), kr, kr, 4 * math.sin(t * 6))
        # bulle au-dessus de celui qui parle : 2 ou 3 mots a la fois, comme un sous-titre
        # accroche des la premiere image, jusqu'au « Easy! » de Kik
        if t < HOOK_END:
            hk = cached(("hook",), lambda: kg.hook_sprite("HOW MANY FLAGS", "CAN YOU FIND?"))
            if f < 6:
                hs = 1 + 0.14 * (1 - kg.ease_out(f / 6))
            elif t > HOOK_END - 0.2:
                hs = max(0.01, (HOOK_END - t) / 0.2)
            else:
                hs = 1 + 0.03 * math.sin((f - 6) * 0.6)
            kg.place(img, hk, (hk.width / 2, hk.height / 2), (540, 905), 0.8 * hs, 0.8 * hs)
        if cur:
            who, ts, du, text = cur[-1]
            ch, c0 = chunk_at(text, ts, du, t)
            draw_bubble(img, who, ch, t - c0, rage and who == "Grip", shake)
        # fin en boucle : la derniere demi-seconde glisse vers la premiere image
        if f == 0:
            first[0] = img.convert("RGB")
        if first[0] is not None and f >= nf - LOOP_F:
            k = kg.ease_in_out((f - (nf - LOOP_F) + 1) / (LOOP_F + 1))
            bx = -330 + (W + 660) * k
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon([(-10, -10), (bx + 260, -10), (bx - 260, H + 10), (-10, H + 10)], fill=255)
            out_im = img.convert("RGB")
            out_im.paste(first[0], (0, 0), mask)
            ImageDraw.Draw(out_im).polygon([(bx + 250, -10), (bx + 300, -10), (bx - 220, H + 10), (bx - 270, H + 10)],
                                           fill=(255, 255, 255))
            img = out_im
        if stills:
            img.convert("RGB").resize((360, 640)).save(f"still_{t:05.2f}.jpg", quality=85)
            continue
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return tmp, nf


# ---------------------------------------------------------------- son : bruitages de jeu et musique de parcours
def tone(freq, dur, shape="square", decay=6.0, vol=1.0):
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, t.shape)) / SR
    if shape == "square":
        w = np.tanh(4 * np.sin(ph))
    elif shape == "tri":
        w = 2 / np.pi * np.arcsin(np.sin(ph))
    else:
        w = np.sin(ph)
    env = np.minimum(1, t / 0.004) * np.exp(-t * decay)
    return vol * w * env


def coin():
    """Petit « ding-ding » de piece de jeu video quand Kik trouve un drapeau."""
    a = tone(988, 0.07, decay=4)
    b = tone(1319, 0.38, decay=7)
    return np.concatenate([a, b])


def powerup():
    notes = [523, 659, 784, 1047]
    return np.concatenate([tone(f, 0.06, decay=3, vol=0.8) for f in notes] + [tone(1319, 0.3, decay=6, vol=0.8)])


def buzzer():
    t = np.arange(int(0.45 * SR)) / SR
    f = 140 - 40 * t
    return tone(f, 0.45, decay=2.5) * 0.9


def blip():
    return tone(1760, 0.05, "sine", decay=30, vol=0.7)


def parkour_music(dur):
    """Boucle chiptune en la mineur, 150 bpm : basse qui pousse, arpeges, charleston. Ca monte en tension."""
    bpm = 150
    beat = 60 / bpm
    n = int(dur * SR)
    mix = np.zeros(n + SR)
    prog = [(220, [440, 523, 659]), (175, [349, 440, 523]), (196, [392, 494, 587]), (165, [415, 494, 659])]
    t = 0.0
    bar = 0
    while t < dur:
        root, chord = prog[bar % 4]
        for k in range(8):  # croches de basse
            i = int((t + k * beat / 2) * SR)
            x = tone(root / 2 if k % 2 == 0 else root, beat / 2 * 0.9, "tri", decay=4, vol=0.55)
            mix[i:i + len(x)] += x[: max(0, min(len(x), len(mix) - i))]
        for k in range(16):  # doubles croches d'arpege
            i = int((t + k * beat / 4) * SR)
            f = chord[k % 3] * (2 if (bar % 8) >= 4 and k % 4 == 3 else 1)
            x = tone(f, beat / 4 * 0.8, "square", decay=14, vol=0.16)
            mix[i:i + len(x)] += x[: max(0, min(len(x), len(mix) - i))]
        for k in range(8):  # charleston sur les contretemps
            i = int((t + (k + 0.5) * beat / 2) * SR)
            hh = np.random.default_rng(bar * 8 + k).standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / SR * 120)
            mix[i:i + len(hh)] += 0.12 * hh[: max(0, min(len(hh), len(mix) - i))]
        for k in (0, 2):  # grosse caisse
            i = int((t + k * beat) * SR)
            x = tone(np.linspace(120, 45, int(0.18 * SR)), 0.18, "sine", decay=14, vol=0.9)
            mix[i:i + len(x)] += x[: max(0, min(len(x), len(mix) - i))]
        t += 4 * beat
        bar += 1
    mix = mix[:n]
    return mix / (np.abs(mix).max() or 1)


def audio(path, nf, voice=None):
    syn = kg.Synth()
    S = syn.sfx()
    n = int(nf / FPS * SR) + SR
    mix = np.zeros(n)

    def put(sec, sig, gain):
        if isinstance(sig, str):
            sig = S[sig]
        i = int(sec * SR)
        j = min(n, i + len(sig))
        mix[i:j] += gain * sig[: j - i]

    for (t, kind, _) in EVENTS:
        if kind == "found":
            put(t, coin(), 0.55)
            put(t + 0.02, "pop", 0.25)
        elif kind == "box":
            put(t, blip(), 0.4)
        elif kind == "flip":
            put(t, "whoosh", 0.55)
        elif kind == "nope":
            put(t, buzzer(), 0.5)
        elif kind == "rage":
            put(t, buzzer(), 0.6)
            put(t, "scratch", 0.4)
    for (t0, _) in ROUNDS[1:]:
        put(t0 - 0.35, powerup(), 0.45)
        put(t0, "whoosh", 0.45)
    # 2e partie
    put(P2, "whoosh", 0.5)
    put(CARDS["pick"], powerup(), 0.5)
    for k in ("c1919", "c1921", "legia", "gornik", "ruch"):
        put(CARDS[k], coin(), 0.5)
    put(CARDS["wc"], powerup(), 0.5)
    put(CARDS["clubs"], "whoosh", 0.45)
    put(CARDS["streak"], blip(), 0.5)
    put(CARDS["streak"] + 0.08, coin(), 0.5)
    put(CARDS["next"], "whoosh", 0.5)
    put(CARDS["notpl"], buzzer(), 0.45)
    put(CARDS["notpl"] + 0.05, "boing", 0.5)
    m = parkour_music(nf / FPS)
    fade = np.minimum(1, np.arange(len(m)) / (0.3 * SR)) * np.minimum(1, (len(m) - np.arange(len(m))) / (0.6 * SR))
    mix[: len(m)] += (0.16 if voice is not None else 0.3) * m * fade
    if voice is not None:
        v = voice[: n]
        mix[: len(v)] += 0.95 * v
    mix = syn.norm(np.tanh(mix * 1.05), 0.92)[: int(nf / FPS * SR)]
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())


def load_voice(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
    return v / (np.abs(v).max() or 1)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "flags_in_flag.mp4"
    mp3s = [a for a in sys.argv[2:] if a.endswith(".mp3")]
    voice = load_voice(mp3s[0]) if mp3s else None
    vid = out + ".video.mp4"
    if not os.path.exists(vid) or "--rerender" in sys.argv:
        vid, nf = render(out)
    nf = int(round(TOTAL * FPS))
    wav = out + ".wav"
    audio(wav, nf, voice)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", out], check=True)
    os.remove(wav)
    print("OK", out)

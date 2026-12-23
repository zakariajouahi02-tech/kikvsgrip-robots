#!/usr/bin/env python3
"""Kik et Grip : Missouri (environ 65 s). Part 1 : chasse aux drapeaux (Pays-Bas, France, Monaco) ;
Part 2 : le soccer au Missouri ; fin ouverte : « Wait... one more is hiding! », sans donner la reponse.
Usage : python3 missouri.py sortie.mp4   (STILLS=1.0,12.5 pour des images de controle)"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402
import canada_art as CA  # noqa: E402
import missouri_art as A  # noqa: E402
import missouri_script as MS  # noqa: E402

kg, F = S.kg, S.F
HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = [(0, 5.28), (5.28, 3.52), (8.8, 1.04), (9.84, 5.36), (15.2, 1.92), (17.12, 4.24), (21.36, 2.16),
          (23.52, 2.4), (25.92, 2.96), (28.88, 1.6), (30.48, 4.32), (34.8, 2.56), (37.36, 3.04), (40.4, 1.52),
          (41.92, 4.56), (46.48, 2.08), (48.56, 3.36), (51.92, 4.8), (56.72, 2.24), (58.96, 1.36), (60.32, 1.84),
          (62.16, 2.4)]
TALK = S.Talk(os.path.join(HERE, "voice_missouri.mp3"), MS.LINES, TIMING,
              react={1: "annoyed", 3: "surprised", 5: "annoyed", 7: "surprised", 8: "curious", 10: "amazed",
                     11: "proud", 12: "amazed", 14: "excited", 15: "proud", 17: "smug", 18: "amazed",
                     19: "smug", 20: "disappointed", 21: "smug"})
T = TALK.T
P2, END = T(MS.P2_FIRST), T(MS.END_FIRST)

# ---------------------------------------------------------------- minutage des evenements
T_RING0 = T(1, "Take off")
T_REMOVE = T(1, "circle") + 0.35
T_NL = T(1, "Netherlands")
T_ROT = T(3, "turn it") + 0.2
T_FR = T(3, "France")
T_UNROT = T(6) + 0.05
T_CUT = T(6, "blue") + 0.1
T_MC = T(7, "Monaco")
T_WAIT = T(18)
T_ASK = T(19)
T_E0 = TALK.total - 2.3   # le bouton « + FOLLOW » du montage prend la place de la pastille
FOUND = [(T_NL, "nl", "NETHERLANDS"), (T_FR, "fr", "FRANCE"), (T_MC, "mc", "MONACO")]
MINI = {"nl": A.netherlands, "fr": A.france, "mc": A.monaco, "q": A.mystery}
BW, BH = 780, 455
CY = 180 + BH / 2 + 10
SKY, GOLD = (120, 200, 255), F.GOLD


def ramp(t, t0, dur):
    return kg.ease_in_out(min(1.0, max(0.0, (t - t0) / dur)))


def fact(left, label, accent, icon=None, w=940, h=104):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=F.NAVY, outline=(10, 12, 26, 255), width=5)
    d.rounded_rectangle((0, 0, 210, h - 1), 26, fill=accent + (255,))
    d.rectangle((180, 0, 210, h - 1), fill=accent + (255,))
    a = kg.text_sprite(left, 58, (26, 26, 26, 255), stroke=0, shadow=False)
    lay.paste(a, (int(105 - a.width / 2), int(h / 2 - a.height / 2 + 4)), a)
    room = w - 232 - 26 - (icon.width + 22 if icon is not None else 0)
    size = 44
    b = kg.text_sprite(label, size, kg.WHITE, stroke=0, shadow=False)
    while b.width > room and size > 26:
        size -= 2
        b = kg.text_sprite(label, size, kg.WHITE, stroke=0, shadow=False)
    lay.paste(b, (232, int(h / 2 - b.height / 2 + 4)), b)
    if icon is not None:
        lay.paste(icon, (w - icon.width - 22, int(h / 2 - icon.height / 2)), icon)
    return lay


def mini_icon(fn, w=96, h=64):
    return F.card(fn(w, h), pad=4, r=8)


PAGES = [  # (debut, lignes (temps, cle, fabrique))
    (T(10), [
        (T(10, "1950") + 0.2, "w1950", lambda: fact("1950", "USA 1-0 ENGLAND", SKY, mini_icon(A.england))),
        (T(12, "five") + 0.1, "five", lambda: fact("5/11", "PLAYERS FROM ST. LOUIS", GOLD)),
    ]),
    (T(13), [
        (T(14, "2023") + 0.2, "c2023", lambda: fact("2023", "ST. LOUIS CITY: 1ST IN THE WEST", SKY, CA.trophy())),
        (T(16) + 0.2, "first", lambda: fact("1ST", "NEW MLS TEAM EVER TO DO IT", GOLD)),
    ]),
]
STICKERS = [(T(15) + 0.05, 2, "FIRST TRY!")]


def page_at(t):
    cur = None
    for p in PAGES:
        if t >= p[0]:
            cur = p
    return cur


def sticker(img, text, x, y, t0, t, col=(235, 40, 40, 255), size=64, rot=-4):
    a = kg.ease_out_back(min(1.0, (t - t0) / 0.25))
    st = S.cached(("st", text, size), lambda: kg.text_sprite(text, size, col, stroke=10, stroke_fill=kg.WHITE,
                                                            shadow=False))
    kg.place(img, st, (st.width / 2, st.height / 2), (x, y), 1.1 * max(0.01, a), None, rot)


def flag_state(t):
    """(remove, rot, cut) du grand drapeau au temps t."""
    if t >= P2:
        return (0.0, 0.0, 0.0)
    rot = ramp(t, T_ROT, 0.6) if t < T_UNROT else 1 - ramp(t, T_UNROT, 0.45)
    return (ramp(t, T_REMOVE, 0.45), rot, ramp(t, T_CUT, 0.55))


def big_flag(t):
    rm, rt, ct = flag_state(t)
    key = ("mo", round(rm, 2), round(rt, 2), round(ct, 2))
    return S.cached(key, lambda: A.missouri(BW, BH, rm, rt, ct))


def found_row(img, t, items, y):
    mw, mh, gap = 190, 127, 24
    n = len(items)
    for i, (t0, key, label) in enumerate(items):
        x = 540 - (n * mw + (n - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        s = kg.ease_out_back(min(1.0, max(0.0, (t - t0) / 0.3)))
        if key == "q":
            s *= 1 + 0.08 * math.sin(t * 7)
        mf = S.cached(("mini", key), lambda: F.card(MINI[key](mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = S.txt(label, 32 if len(label) > 9 else 36, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s))


def pill(text, fill, ink, size=62, padx=46, pady=20):
    s = kg.text_sprite(text, size, ink, stroke=0, shadow=False)
    w, h = s.width + 2 * padx, s.height + 2 * pady
    lay = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((6, 10, w + 6, h + 10), h // 2, fill=(10, 12, 26, 255))
    d.rounded_rectangle((6, 4, w + 6, h + 4), h // 2, fill=fill + (255,), outline=(10, 12, 26, 255), width=6)
    lay.alpha_composite(s, (6 + padx, 4 + pady + 4))
    return lay


def draw(img, t, shake):
    part2 = P2 <= t < END
    title = "MISSOURI: SOCCER STORY" if part2 else ("WAIT..." if t >= T_WAIT else "FIND THE FLAGS IN MISSOURI")
    chip = S.cached(("chip", title), lambda: kg.tag_chip(title))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    fl = big_flag(t)
    alpha = 1.0
    if P2 <= t < P2 + 0.35:  # Monaco redevient le drapeau entier
        old = S.cached(("mo_mc",), lambda: A.missouri(BW, BH, 1, 0, 1))
        k = (t - P2) / 0.35
        kg.place(img, old, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, 1 - k)
        alpha = k
    kg.place(img, fl, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, alpha)
    left, top = 540 - BW / 2 + shake, CY - BH / 2
    U = BW / 12.0
    d = ImageDraw.Draw(img)
    # Part 1 : anneau jaune autour du cercle avant de l'enlever
    if T_RING0 <= t < T_REMOVE + 0.2:
        r = A.R_OUT * U + 14 + 6 * math.sin(t * 9)
        cx, cy = left + A.SEAL_C[0] * U, top + A.SEAL_C[1] * U
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=kg.YELLOW, width=12)
    # ciseaux : ligne pointillee la ou on coupe le bleu
    if T(6, "cut") - 0.1 <= t < T_CUT + 0.3:
        y = top + BH * 2 / 3
        for xx in range(int(left) - 20, int(left + BW) + 20, 34):
            d.line((xx, y, xx + 18, y), fill=kg.YELLOW, width=8)
    row_y = CY + BH / 2 + 110
    if t < P2:
        found_row(img, t, [f for f in FOUND if t >= f[0]], row_y)
        return
    if t >= END:
        items = [(END + 0.1 * i, k, lb) for i, (_, k, lb) in enumerate(FOUND)]
        if t >= T_WAIT:
            items.append((T_WAIT, "q", "???"))
        found_row(img, t, items, row_y)
        if t >= T_WAIT:
            a = kg.ease_out_back(min(1.0, (t - T_WAIT) / 0.3))
            q1 = S.txt("ONE MORE IS HIDING!", 84, kg.YELLOW, 13)
            kg.place(img, q1, (q1.width / 2, q1.height / 2), (540, row_y + 180), max(0.01, a))
        if T_ASK <= t < T_E0:
            a = kg.ease_out_back(min(1.0, (t - T_ASK) / 0.3))
            p = S.cached(("pill",), lambda: pill("COMMENT WHICH ONE!", (255, 210, 63), (20, 20, 30, 255)))
            kg.place(img, p, (p.width / 2, p.height / 2), (540, row_y + 290), max(0.01, a) * (1 + 0.03 * math.sin(t * 8)))
        return
    # Part 2 : cartes
    p = page_at(t)
    y0 = CY + BH / 2 + 80
    if not p:
        return
    start, rows = p
    for j, (tc, key, mk) in enumerate(rows):
        if t < tc:
            continue
        c = S.cached(("card", key), mk)
        a = kg.ease_out_back(min(1.0, (t - tc) / 0.3))
        kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, y0 + j * 122), max(0.01, a))
    for ts, line, text in STICKERS:
        if t >= ts and start == PAGES[-1][0]:
            sticker(img, text, 560, y0 + line * 122 + 10, ts, t, size=88)


def sounds():
    s = [(T_RING0, F.blip(), 0.4), (T_REMOVE, "whoosh", 0.45), (T_ROT, "whoosh", 0.45), (T_UNROT, "whoosh", 0.35),
         (T_CUT, "scratch", 0.35), (P2, "whoosh", 0.5), (END, "whoosh", 0.5), (T_WAIT, F.buzzer(), 0.4),
         (T_WAIT + 0.15, F.powerup(), 0.4), (T_ASK, "pop", 0.45)]
    for t0, _, _ in FOUND:
        s += [(t0, F.coin(), 0.55), (t0 + 0.02, "pop", 0.25)]
    for st, rows in PAGES:
        s.append((st, "whoosh", 0.4))
        for tc, _, _ in rows:
            s.append((tc, F.coin(), 0.45))
    for ts, *_ in STICKERS:
        s += [(ts, F.blip(), 0.5), (ts + 0.08, F.powerup(), 0.4)]
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "missouri.mp4"
    look = lambda t: t < P2 or t >= END  # noqa: E731
    vid, nf = S.render(out, TALK, draw, hook=("4 FLAGS ARE HIDDEN", "CAN YOU FIND THEM?"), hook_end=T(1),
                       kik_look_up=look, grip_look_up=look)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2), "P2", round(P2, 2), "END", round(END, 2))

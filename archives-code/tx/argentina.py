#!/usr/bin/env python3
"""Kik et Grip : Argentine (environ 67 s). Part 1 : chasse aux drapeaux (Guatemala, Honduras) ;
Part 2 : le soccer en Argentine ; fin : le dernier drapeau, cache dans le soleil (Uruguay).
Usage : python3 argentina.py sortie.mp4   (STILLS=1.0,12.5 pour des images de controle)"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402
import canada_art as CA  # noqa: E402
import argentina_art as A  # noqa: E402
import argentina_script as AS  # noqa: E402
from ohio import ramp, fact, page_at, sticker, confetti  # noqa: E402

kg, F = S.kg, S.F
HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = [(0, 5.32), (5.32, 6.28), (11.6, 1.6), (13.2, 6.08), (19.28, 2.32), (21.6, 1.68), (23.28, 2.4), (25.68, 2.4), (28.08, 2.08), (30.16, 2.96), (33.12, 6.72), (39.84, 3.12), (42.96, 2.96), (45.92, 3.52), (49.44, 2.88), (52.32, 1.12), (53.44, 2.16), (55.6, 1.92), (57.52, 3.44), (60.96, 0.96), (61.92, 4.24), (66.16, 2.56)]
TALK = S.Talk(os.path.join(HERE, "voice_argentina_messi2.mp3"), AS.LINES, TIMING,
              react={1: "annoyed", 3: "surprised", 4: "laugh", 5: "annoyed", 6: "amazed", 7: "smug", 8: "curious",
                     11: "proud", 12: "amazed", 14: "amazed", 15: "smug", 16: "curious", 17: "smug", 18: "amazed",
                     19: "smug", 20: "laugh", 21: "smug"})
T = TALK.T
P2, END = T(AS.P2_FIRST), T(AS.END_FIRST)

# ---------------------------------------------------------------- minutage des evenements
T_ROT = T(1, "Turn it sideways") + 0.1
T_SWAP = T(1, "swap the sun") + 0.35
T_GT = T(1, "Guatemala")
T_CIRCLE1 = T(2) + 0.1
T_BACK1 = T(3, "Turn it back") + 0.1
T_HIDE = T(3, "Hide the sun") + 0.2
T_STARS = T(3, "add five") + 0.35
T_TEAL = T(3, "Honduras") - 0.35
T_HN = T(3, "Honduras")
T_CIRCLE2 = T(4) + 0.1
T_BACK2 = T(6) + 0.1
T_RING = T(6) + 1.0
T_MOVE = T(18, "Take the sun") + 0.2
T_CANTON = T(18, "Put it in the corner") + 0.3
T_STRIPES = T(18, "Add more stripes") + 0.2
T_URU = T(19)
T_NEXT = T(21)
FOUND = [(T_GT, "gt", "GUATEMALA"), (T_HN, "hn", "HONDURAS"), (T_URU, "uy", "URUGUAY")]
MINI = {"gt": A.guatemala, "hn": A.honduras, "uy": A.uruguay, "q": A.mystery}
BW, BH = 780, 480
CY = 180 + BH / 2 + 10
SKY, GOLD = (120, 200, 255), F.GOLD


def mini_icon(fn, w=96, h=64):
    return F.card(fn(w, h), pad=4, r=8)


PAGES = [  # (debut, lignes (temps, cle, fabrique))
    (T(10), [
        (T(10, "Three World Cups") + 0.2, "wc3", lambda: fact("x3", "WORLD CUPS: 1978, 1986, 2022", GOLD,
                                                               CA.trophy())),
        (T(10, "with Messi") + 0.1, "messi", lambda: fact("2022", "WORLD CHAMPION WITH MESSI", SKY)),
    ]),
    (T(11), [
        (T(11, "Messi in another final") + 0.1, "f26", lambda: fact("2026", "BACK IN THE FINAL WITH MESSI", SKY)),
        (T(12, "One-nil") + 0.1, "spain", lambda: fact("0-1", "LOST TO SPAIN (EXTRA TIME)", GOLD,
                                                       mini_icon(A.spain))),
    ]),
    (T(13) + 0.1, [
        (T(13, "1930") + 0.1, "c1930", lambda: fact("1930", "1ST WORLD CUP FINAL EVER", SKY)),
        (T(14, "Four to two") + 0.1, "lost42", lambda: fact("4-2", "ARGENTINA LOST... TO WHO?", GOLD,
                                                             mini_icon(A.mystery))),
    ]),
]
STICKERS = [(T(16) + 0.05, 2, "THE LAST FLAG?!")]


def flag_params(t):
    """Parametres du grand drapeau au temps t."""
    if t < T_BACK1:
        return dict(vert=round(ramp(t, T_ROT, 1.3), 2), swap=round(ramp(t, T_SWAP, 0.6), 2))
    if t < T_BACK2:
        return dict(hide=round(ramp(t, T_HIDE, 0.5), 2), nstar=round(ramp(t, T_STARS, 1.0), 2),
                    teal=round(ramp(t, T_TEAL, 0.5), 2))
    if t < END:
        return {}
    return dict(move=round(ramp(t, T_MOVE, 0.9), 2), canton=round(ramp(t, T_CANTON, 0.4), 2),
                stripes=round(ramp(t, T_STRIPES, 1.0), 2), ublue=round(ramp(t, T_URU - 0.1, 0.35), 2))


def big(params):
    key = ("ar",) + tuple(sorted(params.items()))
    return S.cached(key, lambda: A.argentina(BW, BH, **params))


def found_row(img, t, items, y):
    mw, mh, gap = 190, 127, 24
    n = len(items)
    for i, (t0, key, label) in enumerate(items):
        x = 540 - (n * mw + (n - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        s = kg.ease_out_back(min(1.0, max(0.0, (t - t0) / 0.3)))
        if key == "q":
            s *= 1 + 0.06 * math.sin(t * 7)
        mf = S.cached(("mini", key), lambda: F.card(MINI[key](mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = S.txt(label, 36, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s))


def chip(title):
    c = kg.tag_chip(title)
    return c


def draw(img, t, shake):
    part2 = P2 <= t < END
    title = "ARGENTINA: SOCCER STORY" if part2 else ("THE LAST FLAG..." if t >= END else "FIND THE FLAGS IN ARGENTINA")
    ch = S.cached(("chip", title), lambda: chip(title))
    sc = min(1.45, 1000 / ch.width)
    kg.place(img, ch, (ch.width / 2, ch.height / 2), (540 + shake, 92), sc)
    params = flag_params(t)
    fl = big(params)
    alpha = 1.0
    for tb, prev in ((T_BACK1, dict(vert=1.0, swap=1.0)), (T_BACK2, dict(hide=1.0, nstar=1.0, teal=1.0))):
        if tb <= t < tb + 0.35:
            old = big(prev)
            k = (t - tb) / 0.35
            kg.place(img, old, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, 1 - k)
            alpha = k
    kg.place(img, fl, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, alpha)
    left, top = 540 - BW / 2 + shake, CY - BH / 2
    d = ImageDraw.Draw(img)
    cx, cy = left + BW / 2, top + BH / 2
    # « You swapped the sun! » : cercle rouge autour de l'embleme
    if T_CIRCLE1 <= t < T_BACK1:
        k = min(1.0, (t - T_CIRCLE1) / 0.2)
        r = 135 * (1.25 - 0.25 * k)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 40, 40), width=12)
    # « Five stars? You added them! » : cercle rouge autour des etoiles
    if T_CIRCLE2 <= t < T_BACK2:
        k = min(1.0, (t - T_CIRCLE2) / 0.2)
        rx, ry = (0.208 * BW + 50) * (1.2 - 0.2 * k), (0.09 * BH + 55) * (1.2 - 0.2 * k)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(235, 40, 40), width=12)
    # le soleil qui clignote : le dernier drapeau est cache la-dedans
    if T_RING <= t < P2 or (END <= t < T_MOVE):
        r = A.SUN_D * BH / 2 + 18 + 6 * math.sin(t * 9)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=kg.YELLOW, width=12)
    row_y = CY + BH / 2 + 110
    if t < P2:
        items = [f for f in FOUND[:2] if t >= f[0]]
        if t >= T_RING:
            items = items + [(T_RING, "q", "???")]
        found_row(img, t, items, row_y)
        return
    if t >= END:
        if t >= T_NEXT:
            a = kg.ease_out_back(min(1.0, (t - T_NEXT) / 0.3))
            q1 = S.txt("WHICH STATE", 92, kg.WHITE, 13)
            q2 = S.txt("NEXT?", 116, kg.YELLOW, 14)
            kg.place(img, q1, (q1.width / 2, q1.height / 2), (540, row_y - 20), max(0.01, a))
            kg.place(img, q2, (q2.width / 2, q2.height / 2), (540, row_y + 90), max(0.01, a))
            return
        items = [f for f in FOUND[:2]] + [FOUND[2] if t >= T_URU else (END, "q", "???")]
        found_row(img, t, items, row_y)
        confetti(img, T_URU, t)
        return
    # Part 2 : cartes
    p = page_at(t) if False else None
    for pg in PAGES:
        if t >= pg[0]:
            p = pg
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
            sticker(img, text, 560, y0 + line * 122 + 10, ts, t, size=80)


def sounds():
    s = [(T_ROT, "whoosh", 0.45), (T_SWAP, F.blip(), 0.4), (T_CIRCLE1, F.buzzer(), 0.35), (T_BACK1, "whoosh", 0.4),
         (T_HIDE, "whoosh", 0.4), (T_STARS, F.blip(), 0.4), (T_CIRCLE2, F.buzzer(), 0.35), (T_BACK2, "whoosh", 0.4),
         (T_RING, F.powerup(), 0.4), (P2, "whoosh", 0.5), (END, "whoosh", 0.5), (T_MOVE, "whoosh", 0.4),
         (T_CANTON, F.blip(), 0.4), (T_STRIPES, "scratch", 0.3), (T_URU, F.powerup(), 0.5), (T_NEXT, "pop", 0.4)]
    for k in range(5):
        s.append((T_STARS + k * 0.15, "pop", 0.25))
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
    out = sys.argv[1] if len(sys.argv) > 1 else "argentina.mp4"
    look = lambda t: t < P2 or t >= END  # noqa: E731
    vid, nf = S.render(out, TALK, draw, hook=("MESSI'S FLAG HIDES 3 FLAGS", "CAN YOU FIND THEM?"), hook_end=T(1),
                       kik_look_up=look, grip_look_up=look)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2), "P2", round(P2, 2), "END", round(END, 2))

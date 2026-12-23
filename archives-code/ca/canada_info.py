#!/usr/bin/env python3
"""Kik et Grip : l'histoire du soccer au Canada (environ 55 s)."""
import math
import os
import sys

from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402
import canada_art as A  # noqa: E402
import canada_script as CS  # noqa: E402

kg, F = S.kg, S.F
HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = [(0, 1.84), (1.84, 2.48), (4.32, 2.8), (7.12, 2.8), (9.92, 1.6), (11.52, 4.64), (16.16, 0.96),
          (17.12, 3.44), (20.56, 5.04), (25.6, 5.44), (31.04, 3.92), (34.96, 3.76), (38.72, 4.72), (43.44, 3.04),
          (46.48, 2.8), (49.28, 2.72), (52.0, 1.92)]
TALK = S.Talk(os.path.join(HERE, "voice_info.mp3"), CS.INFO, TIMING,
              react={1: "laugh", 2: "annoyed", 5: "curious", 6: "sigh", 7: "sad", 8: "surprised", 9: "amazed",
                     11: "excited", 12: "proud", 13: "sad", 14: "proud", 16: "annoyed"})
T = TALK.T

NAVY, GOLD, SKY, BRONZE = F.NAVY, F.GOLD, (120, 200, 255), F.BRONZE
RED = (235, 40, 40)
PUCK_IN, PUCK_X = T(1, "hockey") - 0.4, T(2) + 1.3
P_HOCKEY = T(3)
PAGES = [  # (debut, nom, lignes (temps, cle, fabrique))
    (P_HOCKEY, "hockey", [
        (T(3, "Hockey") + 0.2, "c1994", lambda: F.fact_card("1994", "NATIONAL WINTER SPORT", SKY, A.puck(90))),
    ]),
    (T(5) + 0.1, "story", [
        (T(5, "First World Cup") + 0.3, "c1986", lambda: F.fact_card("1986", "1ST WORLD CUP: 0 GOALS", SKY)),
        (T(7) + 0.4, "c36", lambda: F.fact_card("36", "YEARS FOR THE 1ST GOAL", SKY)),
        (T(8, "After only") + 0.2, "c68", lambda: F.fact_card("68s", "1ST GOAL, 2022", GOLD)),
    ]),
    (T(9), "gold", [
        (T(9) + 0.3, "c2000", lambda: F.fact_card("2000", "GOLD CUP CHAMPIONS!", GOLD, A.trophy())),
        (T(10) + 0.3, "c2026", lambda: F.fact_card("2026", "CO-HOSTS THE WORLD CUP", SKY)),
    ]),
    (T(11), "wc26", [
        (T(11) + 0.2, "qatar", lambda: F.fact_card("6-0", "VS QATAR + HAT-TRICK", GOLD,
                                                   F.card(A.qatar(96, 64), pad=4, r=8))),
        (T(12, "South Africa") - 0.2, "rsa", lambda: F.fact_card("1-0", "1ST KNOCKOUT WIN, 92'", GOLD)),
        (T(13) + 0.3, "mar", lambda: F.fact_card("0-3", "VS MOROCCO", SKY, F.card(A.morocco(96, 64), pad=4, r=8))),
    ]),
    (T(15), "next", []),
]
STICKERS = [(T(9, "The only winner") + 0.2, "gold", "NOT USA, NOT MEXICO!", 1),
            (T(14) + 0.2, "wc26", "BEST WORLD CUP EVER!", 2)]
NOTCA = T(16) + 0.15


def page_at(t):
    cur = None
    for p in PAGES:
        if t >= p[0]:
            cur = p
    return cur


def sticker(img, text, x, y, t0, t, col=(235, 40, 40, 255), size=54, rot=-3):
    a = kg.ease_out_back(min(1.0, (t - t0) / 0.25))
    st = S.cached(("st", text, size), lambda: kg.text_sprite(text, size, col, stroke=9, stroke_fill=kg.WHITE,
                                                            shadow=False))
    kg.place(img, st, (st.width / 2, st.height / 2), (x, y), 1.1 * max(0.01, a), None, rot)


def draw(img, t, shake):
    title = "CANADA: SOCCER STORY"
    chip = S.cached(("chip", title), lambda: kg.tag_chip(title))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    bw, bh = 840, 420
    big = S.cached(("bigca",), lambda: F.card(A.canada(bw, bh)))
    sc = 1.0
    if t >= PAGES[-1][0]:
        sc = 1.0 - 0.45 * kg.ease_in_out(min(1.0, (t - PAGES[-1][0]) / 0.4))
    cy = 190 + bh * sc / 2
    kg.place(img, big, (big.width / 2, big.height / 2), (540 + shake, cy), sc)
    d = ImageDraw.Draw(img)
    if t >= NOTCA:
        k = min(1.0, (t - NOTCA) / 0.2)
        L = 300 * sc * k
        d.line((540 - L, cy - L * 0.55, 540 + L, cy + L * 0.55), fill=RED, width=30)
        d.line((540 - L, cy + L * 0.55, 540 + L, cy - L * 0.55), fill=RED, width=30)
    y0 = cy + bh * sc / 2 + 80
    # le gag du hockey : une rondelle arrive, puis se fait barrer
    if PUCK_IN <= t < P_HOCKEY + 0.3:
        pk = S.cached(("puck",), lambda: A.puck(260))
        a = kg.ease_out_back(min(1.0, (t - PUCK_IN) / 0.3))
        out = max(0.0, min(1.0, (t - P_HOCKEY) / 0.3))
        kg.place(img, pk, (pk.width / 2, pk.height / 2), (540, 820 + 10 * math.sin(t * 6)),
                 max(0.01, a * (1 - out)), None, 8 * math.sin(t * 3))
        q = S.txt("?", 120, kg.YELLOW, 12)
        if t < PUCK_X:
            kg.place(img, q, (q.width / 2, q.height / 2), (720, 740), max(0.01, a * (1 - out)))
        else:
            k = min(1.0, (t - PUCK_X) / 0.2) * (1 - out)
            L = 150 * k
            d.line((540 - L, 820 - L * 0.6, 540 + L, 820 + L * 0.6), fill=RED, width=22)
            d.line((540 - L, 820 + L * 0.6, 540 + L, 820 - L * 0.6), fill=RED, width=22)
    p = page_at(t)
    if not p:
        return
    start, name, rows = p
    if name == "next":
        a = kg.ease_out_back(min(1.0, (t - start) / 0.3))
        q1 = S.txt("WHICH COUNTRY", 96, kg.WHITE, 13)
        q2 = S.txt("NEXT?", 120, kg.YELLOW, 14)
        kg.place(img, q1, (q1.width / 2, q1.height / 2), (540, y0 + 40), max(0.01, a))
        kg.place(img, q2, (q2.width / 2, q2.height / 2), (540, y0 + 150), max(0.01, a))
        ch = S.cached(("cm",), lambda: kg.big_chip("COMMENT BELOW", 52, kg.YELLOW))
        kg.place(img, ch, (ch.width / 2, ch.height / 2), (540, y0 + 275), 1.3 * max(0.01, a))
        return
    for j, (tc, key, mk) in enumerate(rows):
        if t < tc:
            continue
        c = S.cached(("card", key), mk)
        a = kg.ease_out_back(min(1.0, (t - tc) / 0.3))
        kg.place(img, c, (c.width / 2, c.height / 2), (540 + shake, y0 + j * 122), max(0.01, a))
    for ts, pg, text, line in STICKERS:
        if pg == name and t >= ts:
            sticker(img, text, 690, y0 + line * 122 + 100, ts, t)


def sounds():
    s = [(PUCK_IN, "pop", 0.4), (PUCK_X, F.buzzer(), 0.45), (NOTCA, F.buzzer(), 0.45), (NOTCA + 0.05, "boing", 0.5)]
    for st, name, rows in PAGES:
        s.append((st, "whoosh", 0.45))
        for tc, _, _ in rows:
            s.append((tc, F.coin(), 0.45))
    for ts, *_ in STICKERS:
        s += [(ts, F.blip(), 0.5), (ts + 0.08, F.powerup(), 0.4)]
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "canada_info.mp4"
    vid, nf = S.render(out, TALK, draw, hook=("36 YEARS", "FOR ONE GOAL?!"),
                       hook_end=T(1))
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2))

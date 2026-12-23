#!/usr/bin/env python3
"""Kik et Grip : Ohio (environ 68 s). Part 1 : chasse aux drapeaux (Indonesie, Porto Rico) ;
Part 2 : le soccer en Ohio ; fin : le dernier drapeau, cache dans le O (Japon).
Usage : python3 ohio.py sortie.mp4   (STILLS=1.0,12.5 pour des images de controle)"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/home/claude/proto/ca")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402
import canada_art as CA  # noqa: E402
import ohio_art as A  # noqa: E402
import ohio_script as OS  # noqa: E402

kg, F = S.kg, S.F
HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = [(0, 5.44), (5.44, 4.48), (9.92, 1.08), (11, 5.16), (16.16, 1.36), (17.52, 1.68), (19.2, 2.8), (22, 2.72),
          (24.72, 2.24), (26.96, 2.16), (29.12, 5.2), (34.32, 4.64), (38.96, 5.04), (44, 2.48), (46.48, 4.32),
          (50.8, 1.36), (52.16, 2.48), (54.64, 2.88), (57.52, 3.44), (60.96, 0.96), (61.92, 3.84), (65.76, 2.56)]
TALK = S.Talk(os.path.join(HERE, "voice_ohio.mp3"), OS.LINES, TIMING,
              react={1: "annoyed", 3: "surprised", 4: "laugh", 5: "annoyed", 6: "amazed", 7: "smug", 8: "curious",
                     11: "proud", 12: "excited", 14: "excited", 15: "proud", 17: "smug", 18: "amazed",
                     19: "smug", 20: "laugh", 21: "smug"})
T = TALK.T
P2, END = T(OS.P2_FIRST), T(OS.END_FIRST)

# ---------------------------------------------------------------- minutage des evenements
T_BOX = T(1, "Red on top") + 0.15
T_INDO = T(1, "Indonesia")
T_REMOVE = T(3, "Now remove") + 0.6
T_CUT = T(3, "cut the tail") + 0.15
T_MOVE = T(3, "cut the tail") + 0.9
T_PR = T(3, "Puerto Rico")
T_CIRCLE = T(4) + 0.15
T_BACK = T(6) + 0.1
T_RING = T(6, "The last flag") + 1.0
T_ZOOM = T(18) + 0.2
T_JAPAN = T(19)
T_NEXT = T(21)
FOUND = [(T_INDO, "indonesia", "INDONESIA"), (T_PR, "pr", "PUERTO RICO"), (T_JAPAN, "japan", "JAPAN")]
MINI = {"indonesia": A.indonesia, "pr": A.puerto_rico, "japan": A.japan, "q": A.mystery}
BW, BH = 780, 480
CY = 180 + BH / 2 + 10
SKY, GOLD = (120, 200, 255), F.GOLD


def ramp(t, t0, dur):
    return kg.ease_in_out(min(1.0, max(0.0, (t - t0) / dur)))


def fact(left, label, accent, icon=None, w=940, h=104):
    """Carte de fait (comme F.fact_card) dont le texte se reduit s'il est trop long."""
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
        (T(10, "The Columbus Crew") + 0.3, "c1996", lambda: fact("1996", "MLS FOUNDING CLUB", SKY)),
        (T(11, "1999") + 0.2, "c1999", lambda: fact("1999", "1ST SOCCER STADIUM IN MLS", GOLD)),
    ]),
    (T(12), [
        (T(12) + 0.3, "cups", lambda: fact("x3", "MLS CUPS: 2008, 2020, 2023", GOLD, CA.trophy())),
    ]),
    (T(13) + 0.1, [
        (T(14) + 0.3, "four", lambda: fact("4", "QUALIFIERS IN COLUMBUS", SKY, mini_icon(A.mexico))),
        (T(14, "Four times") + 0.2, "twonil", lambda: fact("2-0", "EVERY TIME! (2001-2013)", GOLD)),
    ]),
]
STICKERS = [(T(15) + 0.05, 2, "DOS A CERO!")]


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
    """(remove, cut, move, zoom) du grand drapeau au temps t."""
    if t < T_BACK:
        return (ramp(t, T_REMOVE, 0.45), ramp(t, T_CUT, 0.55), ramp(t, T_MOVE, 0.6), 1.0)
    if t < END:
        # retour au drapeau entier (fondu gere a part) puis drapeau normal pendant l'histoire
        return (0.0, 0.0, 0.0, 1.0)
    z = 1.0 + 1.9 * ramp(t, T_ZOOM, 1.1)
    return (0.0, 0.0, 0.0, z)


def big_flag(t):
    rm, ct, mv, z = flag_state(t)
    key = ("ohio", round(rm, 2), round(ct, 2), round(mv, 2), round(z, 2))
    return S.cached(key, lambda: A.ohio(BW, BH, rm, ct, mv, z, frame=z > 1.001))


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


def confetti(img, t0, t):
    if not 0 <= t - t0 < 1.8:
        return
    import numpy as np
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


def draw(img, t, shake):
    part2 = P2 <= t < END
    title = "OHIO: SOCCER STORY" if part2 else ("THE LAST FLAG..." if t >= END else "FIND THE FLAGS IN OHIO")
    chip = S.cached(("chip", title), lambda: kg.tag_chip(title))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    fl = big_flag(t)
    # le drapeau revient en entier quand Grip parle du O (petit fondu)
    alpha = 1.0
    if T_BACK <= t < T_BACK + 0.35:
        old = S.cached(("ohio_pr",), lambda: A.ohio(BW, BH, 1, 1, 1, 1.0))
        k = (t - T_BACK) / 0.35
        kg.place(img, old, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, 1 - k)
        alpha = k
    kg.place(img, fl, (BW / 2, BH / 2), (540 + shake, CY), 1.0, None, 0, alpha)
    left, top = 540 - BW / 2 + shake, CY - BH / 2
    U = BW / 13.0
    d = ImageDraw.Draw(img)
    # Part 1 : cadre vert sur le rouge et le blanc (Indonesie)
    if T_BOX <= t < T_REMOVE:
        a = min(1.0, (t - T_BOX) / 0.15)
        pad = 8 * (1 - a)
        d.rounded_rectangle((left + 6.4 * U - pad, top + 2 - pad, left + 9.3 * U + pad, top + 3.2 * U + pad), 10,
                            outline=(60, 230, 80), width=12)
    # ciseaux : ligne pointillee la ou on coupe la queue
    if T_CUT - 0.4 <= t < T_CUT + 0.3:
        x = left + A.NOTCH * U
        for yy in range(int(top) - 20, int(top + BH) + 20, 34):
            d.line((x, yy, x, yy + 18), fill=kg.YELLOW, width=8)
    # « You moved a star! » : cercle rouge autour de l'etoile
    if T_CIRCLE <= t < T_BACK:
        k = min(1.0, (t - T_CIRCLE) / 0.2)
        cx, cy = left + A.PR_STAR[0] * U, top + A.PR_STAR[1] * U
        r = (A.PR_STAR[2] * U + 30) * (1.25 - 0.25 * k)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(235, 40, 40), width=12)
    # le O qui clignote : le dernier drapeau est cache la-dedans
    if T_RING <= t < P2 or (END <= t < T_ZOOM):
        r = A.O_R * U + 16 + 6 * math.sin(t * 9)
        cx, cy = left + A.O_C[0] * U, top + A.O_C[1] * U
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
        items = [f for f in FOUND[:2]] + [FOUND[2] if t >= T_JAPAN else (END, "q", "???")]
        found_row(img, t, items, row_y)
        confetti(img, T_JAPAN, t)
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
    s = [(T_BOX, F.blip(), 0.4), (T_REMOVE, "whoosh", 0.45), (T_CUT, "scratch", 0.35), (T_MOVE, F.blip(), 0.4),
         (T_CIRCLE, F.buzzer(), 0.35), (T_BACK, "whoosh", 0.4), (T_RING, F.powerup(), 0.4), (P2, "whoosh", 0.5),
         (END, "whoosh", 0.5), (T_ZOOM, F.powerup(), 0.45), (T_JAPAN, F.powerup(), 0.5), (T_NEXT, "pop", 0.4)]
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
    out = sys.argv[1] if len(sys.argv) > 1 else "ohio.mp4"
    look = lambda t: t < P2 or t >= END  # noqa: E731
    vid, nf = S.render(out, TALK, draw, hook=("3 FLAGS ARE HIDDEN", "CAN YOU FIND THEM?"), hook_end=T(1),
                       kik_look_up=look, grip_look_up=look)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2), "P2", round(P2, 2), "END", round(END, 2))

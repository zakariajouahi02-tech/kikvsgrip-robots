#!/usr/bin/env python3
"""Kik et Grip : Find the flags hidden in Canada's flag (environ 17 s). Le drapeau se transforme en direct."""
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
TIMING = [(0, 3.424), (3.424, 4.347), (7.771, 0.989), (8.76, 2.84), (11.6, 1.68), (13.28, 1.04), (14.32, 1.76)]
TALK = S.Talk(os.path.join(HERE, "voice_flags.mp3"), CS.FLAGS, TIMING,
              react={1: "annoyed", 3: "annoyed", 5: "surprised", 6: "laugh"})
T = TALK.T

T_LEAF = T(1, "Remove the leaf") + 0.25
T_SQUEEZE = T(1, "squeeze the middle") + 0.2
T_PERU = T(1, "Peru")
T_TURN = T(3, "Now turn it") + 0.2
T_AUSTRIA = T(3, "Austria")
T_TREE = T(4) + 0.5
T_LEBANON = T(5)
RAGE = T(6) + 0.1

FOUND = [(T_PERU, "peru", "PERU"), (T_AUSTRIA, "austria", "AUSTRIA"), (T_LEBANON, "lebanon", "LEBANON")]
MINI = {"peru": A.peru, "austria": A.austria, "lebanon": A.lebanon}
BW, BH = 840, 420


def ramp(t, t0, dur):
    return kg.ease_in_out(min(1.0, max(0.0, (t - t0) / dur)))


def draw(img, t, shake):
    chip = S.cached(("chip",), lambda: kg.tag_chip("FIND THE FLAGS IN CANADA"))
    kg.place(img, chip, (chip.width / 2, chip.height / 2), (540 + shake, 92), 1.45)
    leaf = 1 - ramp(t, T_LEAF, 0.35)
    wf = 0.5 - (0.5 - 1 / 3) * ramp(t, T_SQUEEZE, 0.45) + (0.5 - 1 / 3) * ramp(t, T_TREE, 0.45)
    ang = 90 * ramp(t, T_TURN, 0.6)
    cedar = kg.ease_out_back(min(1.0, max(0.0, (t - T_TREE - 0.2) / 0.4))) if t > T_TREE + 0.2 else 0
    key = ("big", round(leaf, 2), round(wf, 3), round(ang, 1), round(cedar, 2))
    fl = S.cached(key, lambda: F.card(A.morph_flag(BW, BH, wf, ang, leaf, cedar)))
    cy = 180 + BH / 2 + 10
    kg.place(img, fl, (fl.width / 2, fl.height / 2), (540 + shake, cy))
    # le nom du drapeau qu'on voit en ce moment, sous le drapeau
    mw, mh, gap = 190, 127, 20
    found = [f for f in FOUND if t >= f[0]]
    for i, (t0, key2, label) in enumerate(found):
        n = len(found)
        x = 540 - (n * mw + (n - 1) * gap) / 2 + i * (mw + gap) + mw / 2
        y = cy + BH / 2 + 110
        s = kg.ease_out_back(min(1.0, (t - t0) / 0.3))
        mf = S.cached(("mini", key2), lambda: F.card(MINI[key2](mw, mh), pad=6, r=12))
        kg.place(img, mf, (mf.width / 2, mf.height / 2), (x, y), max(0.01, s))
        lb = S.txt(label, 38, kg.WHITE, 8)
        kg.place(img, lb, (lb.width / 2, lb.height / 2), (x, y + 95), max(0.01, s))
    # petites fleches pendant les transformations
    d = ImageDraw.Draw(img)
    if T_SQUEEZE <= t < T_SQUEEZE + 0.8:
        k = min(1.0, (t - T_SQUEEZE) / 0.3)
        for side in (-1, 1):
            x = 540 + side * (BW * wf / 2 + 60)
            d.polygon([(x, cy - 30 * k), (x - side * 46 * k, cy), (x, cy + 30 * k)], fill=kg.YELLOW)
    if T_TURN <= t < T_TURN + 0.9:
        a0 = -90 * ramp(t, T_TURN, 0.6)
        d.arc((540 - 270, cy - 270, 540 + 270, cy + 270), a0 - 40, a0 + 20, fill=kg.YELLOW, width=14)


def sounds():
    s = [(T_LEAF, "whoosh", 0.45), (T_SQUEEZE, F.blip(), 0.45), (T_TURN, "whoosh", 0.5),
         (T_TREE + 0.2, "pop", 0.45), (RAGE, F.buzzer(), 0.6), (RAGE, "scratch", 0.4)]
    for t0, _, _ in FOUND:
        s += [(t0, F.coin(), 0.55), (t0 + 0.02, "pop", 0.25)]
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "flags_canada.mp4"
    vid, nf = S.render(out, TALK, draw, hook=("HOW MANY FLAGS", "CAN YOU FIND?"), hook_end=T(1),
                       rage=(RAGE, TALK.total), kik_look_up=lambda t: True, grip_look_up=lambda t: True)
    if os.environ.get("STILLS"):
        sys.exit(0)
    S.mix(out, vid, TALK, nf, sounds())
    print("OK", out, round(TALK.total, 2))

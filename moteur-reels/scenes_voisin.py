"""Scenes de « Who laughed last? » (style jour facon Backfire, Jay le moqueur et Sam le travaillant)."""
import math

import anim as A
import bf
from bf import (SS, INK, WHITE, GOLD, RED, GREEN, CYAN, PINK, NAVY, SH_RED, SH_YEL, SH_BLUE, SH_PURP, tag, big, say,
                qmark, ease, person, lawn_chair, shovel, garden_rows, shelves, speaker, snow, leaves, fridge, door, rgb)

SEG = []
_BG = {}


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    key = {"knew": "dusk", "winter": "winter", "fridge": "kitchen", "knock": "house", "end": "house"}.get(sid, "garden")
    if key not in _BG:
        _BG[key] = {"garden": lambda: bf.bg_garden(), "dusk": lambda: bf.bg_garden(dusk=1.0),
                    "winter": lambda: bf.bg_garden(winter=True), "kitchen": bf.bg_kitchen,
                    "house": bf.bg_house_night}[key]()
    return _BG[key]


def jay_chair(c, lt, t, pose="sitpoint", mood="happy", shades=False):
    lawn_chair(c, 300, 1380)
    return person(c, 250, 1420, mood, pose, SH_RED, s=1.05, t=t, shades=shades)


def sam_dig(c, t, mood="neutral", x=800):
    r = person(c, x, 1180, mood, "dig", SH_YEL, s=1.0, flip=True, t=t)
    shovel(c, r["rh"], t)
    return r


def garden(c, t, grow, sam_mood="neutral", sam_pose="dig"):
    # rang du fond, Sam, puis les rangs devant lui
    bf.garden_rows(c, y0=1120, n=1, grow=grow)
    if sam_pose == "dig":
        r = sam_dig(c, t, sam_mood)
    else:
        r = person(c, 800, 1180, sam_mood, sam_pose, SH_YEL, s=1.0, flip=True, t=t)
    c.save()
    c.translate(0, 100)
    _rows_front(c, grow)
    c.restore()
    return r


def _rows_front(c, grow):
    kinds = ("bean", "potato")
    for i in range(2):
        y = 1120 + i * 100
        A.rrect(c, 570, y, 450, 46, 20)
        A.fill_stroke(c, bf.WOOD, INK, 4)
        for k in range(5):
            g = ease(grow * 5 - ((i + 1) * 5 + k) * 0.32)
            bf.sprout(c, 615 + k * 90, y + 14, g, kinds[i])


def haha(c, x, y, lt, t, delay=0.15):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            A.txt(c, "HA HA!", x + 6 * math.sin(t * 18), y, 74, GOLD, INK, 8)


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    garden(c, t, 0.75)
    jay_chair(c, lt, t)
    haha(c, 330, 880, lt, t)
    qmark(c, 540, 720, lt, seg(1, 2.27), t)


def s_meet(c, lt, t):
    garden(c, t, 0.15 + 0.1 * lt / 7)
    r = jay_chair(c, lt, t, pose="sitdrink", shades=True)
    hx, hy = r["rh"]
    A.rrect(c, hx - 22, hy - 70, 44, 70, 8)
    A.fill_stroke(c, rgb("#ff8c42"), INK, 5)
    SS.line(c, [(hx + 8, hy - 70), (hx + 20, hy - 105)], 6, INK)
    tag(c, 250, 760, "JAY", lt, seg(0, 0.05), col=SH_RED, size=60)
    tag(c, 250, 870, "SUMMER = CHILL", lt, seg(1, 0.96), size=42)
    tag(c, 800, 620, "SAM", lt, seg(2, 3.89), col=rgb("#d99a16"), size=60)
    tag(c, 800, 730, "SUMMER = WORK", lt, seg(3, 5.23), size=42)


def s_mock(c, lt, t):
    garden(c, t, 0.35, sam_mood="neutral")
    person(c, 290, 1300, "happy", "point" if lt > seg(1, 2.38) - 0.3 else "wave", SH_RED, s=1.05, t=t, shades=True)
    say(c, 420, 640, ["BRO, IT'S SUMMER!", "ENJOY YOUR LIFE!"], lt, seg(1, 2.38), size=52, tail=(-1, 1))
    if lt > seg(1, 2.38) + 1.2:
        haha(c, 200, 820, lt, t, seg(1, 2.38) + 1.2)


def s_work(c, lt, t):
    grow = 0.35 + 0.65 * ease(lt / 6.5)
    lawn_chair(c, 300, 1380)
    person(c, 250, 1420, "neutral", "sit", SH_RED, s=1.05, t=0.0, shades=True)
    for k in range(3):
        p = (t * 0.7 + k / 3) % 1
        A.txt(c, "z", 340 + 50 * p, 900 - 120 * p - k * 6, 50 + 20 * p, (INK[0], INK[1], INK[2], 1 - p), None)
    garden(c, t, grow, sam_mood="happy")
    for k, (lab, x, y) in enumerate((("BEANS", 690, 1040), ("CORN", 880, 960), ("POTATOES", 780, 1140))):
        tag(c, x, y, lab, lt, seg(2, 2.5) + k * 0.35, size=40, col=rgb("#2b7a2b"))
    s3 = seg(3, 4.24)
    with A.Pop(c, 270, 750, lt, s3 - 0.1) as ok:
        if ok:
            shelves(c, 60, 560, 420, 380, ease((lt - s3) / 2.6))
            tag(c, 270, 545, "BASEMENT", lt, s3, size=38)


def s_party(c, lt, t):
    garden(c, t, 1.0, sam_mood="neutral")
    speaker(c, 75, 1300, t, 0.9)
    friends = lt > seg(2, 2.56) - 0.1
    if friends:
        laugh = lt > seg(3, 4.39)
        for k, (x, sh) in enumerate(((400, SH_BLUE), (555, SH_PURP))):
            with A.Pop(c, x, 1300, lt, seg(2, 2.56) + k * 0.15) as ok:
                if ok:
                    if laugh:
                        person(c, x, 1300, "happy", "point" if k else "laugh", sh, s=0.85, t=t + k)
                    else:
                        person(c, x, 1300, "happy", "dance", sh, s=0.85, t=t + k * 0.7)
    person(c, 215, 1300, "happy", "dance", SH_RED, s=1.0, t=t, shades=True)
    tag(c, 230, 760, "NEW SPEAKER", lt, seg(0, 0.05), size=42, col=CYAN)
    if lt > seg(1, 1.76):
        tag(c, 215, 1345, "NEW SHOES", lt, seg(1, 1.76), size=36, col=rgb("#d99a16"))
    tag(c, 470, 880, "PARTY EVERY FRIDAY", lt, seg(2, 2.56) + 0.2, size=40, col=PINK)
    tag(c, 800, 640, "BORING", lt, seg(3, 4.39), col=WHITE, bg=RED, size=60, rot=-6)


def s_knew(c, lt, t):
    leaves(c, t)
    person(c, 250, 1300, "happy", "dance", SH_RED, s=0.9, t=t, shades=True)
    r = garden(c, t, 1.0, sam_mood="think", sam_pose="think")
    hx, hy = r["head"]
    for k, (dx, dy, rr) in enumerate(((-70, -100, 14), (-110, -150, 22))):
        with A.Pop(c, hx + dx, hy + dy, lt, 0.1 + k * 0.1) as ok:
            if ok:
                SS.circle(c, hx + dx, hy + dy, rr, fill=WHITE, stroke=INK, width=5)
    cx, cy = hx - 220, hy - 300
    with A.Pop(c, cx, cy, lt, 0.3) as ok:
        if ok:
            for dx, dy, rr in ((-70, 10, 70), (0, -25, 85), (75, 10, 70), (0, 40, 75)):
                SS.circle(c, cx + dx, cy + dy, rr, fill=WHITE)
            for dx, dy, rr in ((-70, 10, 70), (0, -25, 85), (75, 10, 70), (0, 40, 75)):
                SS.circle(c, cx + dx, cy + dy, rr, stroke=INK, width=6)
            for dx, dy, rr in ((-70, 10, 70), (0, -25, 85), (75, 10, 70), (0, 40, 75)):
                SS.circle(c, cx + dx, cy + dy, rr - 5, fill=WHITE)
            if lt < seg(1, 1.61):
                A.txt(c, "?", cx, cy + 6 * math.sin(t * 5), 130, PINK, INK, 8)
            else:
                with A.Pop(c, cx, cy, lt, seg(1, 1.61)) as ok2:
                    if ok2:
                        for a in range(6):
                            ang = a * math.pi / 3
                            SS.line(c, [(cx, cy), (cx + 60 * math.cos(ang), cy + 60 * math.sin(ang))], 12, rgb("#59b8ff"))
                            for sgn in (-1, 1):
                                mx, my = cx + 38 * math.cos(ang), cy + 38 * math.sin(ang)
                                SS.line(c, [(mx, my), (mx + 20 * math.cos(ang + sgn * 0.8), my + 20 * math.sin(ang + sgn * 0.8))],
                                        8, rgb("#59b8ff"))


def s_winter(c, lt, t):
    # chaise longue sous la neige
    lawn_chair(c, 150, 1380)
    SS.ellipse(c, 165, 1265, 90, 18, fill=WHITE, stroke=INK, width=3)
    person(c, 380, 1300, "sad", "shiver", SH_RED, s=1.05, t=t)
    s1 = seg(1, 2.01)
    with A.Pop(c, 800, 1000, lt, s1) as ok:
        if ok:
            SS.line(c, [(730, 1300), (730, 1060)], 14, INK)
            SS.line(c, [(870, 1300), (870, 1060)], 14, INK)
            A.rrect(c, 650, 900, 300, 170, 16)
            A.fill_stroke(c, rgb("#ffe08a"), INK, 7)
            A.txt(c, "SUMMER JOB", 800, 950, 46, INK, None)
            c.save()
            c.translate(800, 1020)
            c.rotate(math.radians(-8))
            A.rrect(c, -130, -36, 260, 72, 10)
            A.fill_stroke(c, RED, INK, 6)
            A.txt(c, "CLOSED", 0, -2, 54, WHITE, None)
            c.restore()
    s2 = seg(2, 4.54)
    with A.Pop(c, 560, 700, lt, s2) as ok:
        if ok:
            A.rrect(c, 490, 560, 140, 260, 20)
            A.fill_stroke(c, INK, INK, 6)
            A.rrect(c, 504, 580, 112, 210, 10)
            A.fill_stroke(c, rgb("#1d2a5c"), INK, 3)
            A.txt(c, "0", 560, 660, 90, WHITE, None)
            A.txt(c, "CALLS", 560, 740, 34, CYAN, None)
    snow(c, t)


def s_fridge(c, lt, t):
    op = ease((lt - 0.7) / 0.7)
    fridge(c, 600, 1300, op, t)
    shock = lt > seg(1, 2.19)
    person(c, 330, 1300, "shock" if shock and lt < seg(1, 2.19) + 1.0 else ("sad" if shock else "neutral"),
           "fridge" if not shock else "shock", SH_RED, s=1.05, t=t)
    big(c, "EMPTY", 730, 680, 150, RED, lt, seg(1, 2.19))


def s_knock(c, lt, t):
    s1 = seg(1, 2.1)
    op = ease((lt - s1 + 0.2) / 0.5)
    door(c, 520, 1300, 240, 480, op)
    if op > 0.6:
        person(c, 640, 1300, "neutral" if lt < seg(2, 2.93) else "sad", "neutral", SH_YEL, s=1.0, flip=True, t=t)
        door(c, 520, 1300, 240, 480, 1.0, fill=False)
    knocking = lt < s1
    k = 1 + 0.05 * math.sin(t * 25) if knocking else 1
    person(c, 330, 1300, "sad", "knock" if knocking else "shiver", SH_RED, s=1.05 * k, t=t)
    if knocking:
        for i in range(2):
            with A.Pop(c, 520 + 10 * i, 740 + 90 * i, lt, 0.25 + i * 0.45) as ok:
                if ok:
                    A.txt(c, "KNOCK", 470 + 10 * i, 740 + 90 * i, 66, WHITE, INK, 8)
    s2 = seg(2, 2.93)
    tag(c, 240, 760, "COLD", lt, s2 + 0.1, col=WHITE, bg=rgb("#59b8ff"), size=52, rot=-6)
    tag(c, 400, 660, "HUNGRY", lt, s2 + 0.55, col=WHITE, bg=RED, size=52, rot=5)
    snow(c, t, n=40)


def s_end(c, lt, t):
    # interieur chaud : les tablettes pleines derriere Sam
    c.save()
    A.rrect(c, 520, 820, 240, 480, 8)
    c.clip()
    g_x, g_y = 520, 820
    c.set_source_rgba(1, 0.8, 0.45, 1)
    c.paint()
    shelves(c, g_x + 10, g_y + 30, 220, 300, 1.0)
    c.restore()
    person(c, 640, 1300, "neutral", "neutral", SH_YEL, s=1.0, flip=True, t=t)
    door(c, 520, 1300, 240, 480, 1.0, fill=False)
    person(c, 330, 1300, "sad", "shiver", SH_RED, s=1.05, t=t)
    tag(c, 640, 760, "FULL SHELVES", lt, 0.2, size=40, col=rgb("#2b7a2b"))
    qmark(c, 330, 720, lt, seg(1, 2.62), t)
    snow(c, t, n=40)


FN = {"hook": s_hook, "meet": s_meet, "mock": s_mock, "work": s_work, "party": s_party, "knew": s_knew,
      "winter": s_winter, "fridge": s_fridge, "knock": s_knock, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

"""Planches de style pour Red Kop : histoire « qui se retourne contre le moqueur », 2 styles a comparer."""
import math
import os
import sys

import cairocffi as cairo
import numpy as np
from PIL import Image

os.environ.setdefault("THEME", "nuit")
sys.path.insert(0, "/home/claude/proto/niche")
import anim as A  # noqa: E402
SS = A.SS
W, H = A.W, A.H
rgb = A.rgb
INK, WHITE = A.INK, A.WHITE
SHIRT_RED, SHIRT_YEL = rgb("#e8333f"), rgb("#ffc93a")


def person(c, x, y, mood, pose, shirt, s=1.0, flip=False, neon=None):
    if pose == "sitpoint":  # assis, qui pointe et rit
        base = dict(arms=[((-55, -205), (-75, -150)), ((90, -280), (175, -330))],
                    legs=[((75, -150), (85, -15)), ((95, -140), (115, -10))], tilt=-8)
    else:
        base = A.EXTRA.get(pose) or SS.POSES.get(pose) or SS.POSES["neutral"]
    arms, legs, tilt = base["arms"], base["legs"], base["tilt"]
    fx = -1 if flip else 1
    T = lambda p: (x + fx * p[0] * s, y + p[1] * s)  # noqa: E731
    lw = 20 * s
    if neon:  # halo neon autour du perso
        for k, al in ((46, 0.10), (30, 0.18)):
            for sg in [[T(SS.NECK), T(SS.HIP)]] + [[T(SS.HIP), T(k_), T(f)] for (k_, f) in legs]:
                SS.line(c, sg, k * s, neon[:3] + (al,))
    for (k_, f) in legs:
        SS.line(c, [T(SS.HIP), T(k_), T(f)], lw, INK)
    # chandail colore (torse)
    c.move_to(*T((-50, -292)))
    c.line_to(*T((50, -292)))
    c.line_to(*T((58, -138)))
    c.line_to(*T((-58, -138)))
    c.close_path()
    A.fill_stroke(c, shirt, INK, 7 * s)
    for (e, h) in arms:
        SS.line(c, [T(SS.SHOULDER), T(e), T(h)], lw, INK)
        SS.line(c, [T(SS.SHOULDER), T(e)], 10 * s, shirt)
        SS.circle(c, *T(h), 11 * s, fill=WHITE, stroke=INK, width=5 * s)
    R = 76 * s
    hx, hy = T((0, -365))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(fx * tilt))
    SS.circle(c, 0, 0, R, fill=WHITE, stroke=INK, width=10 * s)
    SS.face(c, 0, 0, R, mood, INK, WHITE, A.PINK, eye="big")
    c.restore()


def cloud(c, x, y, s):
    for dx, dy, r in ((0, 0, 50), (55, -20, 60), (115, 0, 48), (60, 18, 52)):
        SS.circle(c, x + dx * s, y + dy * s, r * s, fill=rgb("#ffffff"))


def garden_day(c):
    g = cairo.LinearGradient(0, 0, 0, 1100)
    g.add_color_stop_rgba(0, *rgb("#7fc8f8"))
    g.add_color_stop_rgba(1, *rgb("#d9f1ff"))
    c.set_source(g)
    c.paint()
    for x, y, s in ((90, 520, 1.0), (640, 600, 0.8), (820, 420, 0.7)):
        cloud(c, x, y, s)
    c.set_source_rgba(*rgb("#8bc86a"))
    c.move_to(0, 960)
    c.curve_to(300, 880, 700, 1000, W, 900)
    c.line_to(W, H)
    c.line_to(0, H)
    c.close_path()
    c.fill()
    c.set_source_rgba(*rgb("#6fae4f"))
    c.rectangle(0, 1060, W, H - 1060)
    c.fill()
    # rangs du potager (cote droit, celui qui travaille)
    for i in range(4):
        y = 1150 + i * 95
        A.rrect(c, 560, y, 470, 46, 20)
        A.fill_stroke(c, rgb("#8a5a35"), INK, 4)
        for k in range(6):
            px = 600 + k * 75
            for dx, dy in ((-14, -6), (14, -6), (0, -20)):
                SS.circle(c, px + dx, y + 8 + dy, 13, fill=rgb("#3f9e3a"), stroke=INK, width=3)
    # cloture
    for x in range(20, W, 90):
        A.rrect(c, x, 960, 26, 150, 6)
        A.fill_stroke(c, rgb("#b07a45"), INK, 4)
    for y in (990, 1060):
        c.rectangle(0, y, W, 18)
        A.fill_stroke(c, rgb("#c48a52"), INK, 4)


def garden_night(c):
    bg = A.fond()  # tableau BGR du fond nuit
    a4 = np.dstack([bg, np.full(bg.shape[:2], 255, np.uint8)])
    surf = cairo.ImageSurface.create_for_data(bytearray(a4.tobytes()), cairo.FORMAT_ARGB32, W, H)
    c.set_source_surface(surf, 0, 0)
    c.paint()
    cy = rgb("#59e1ff")
    gr = rgb("#3ddc84")
    for i in range(4):  # potager en traits neon
        y = 1150 + i * 95
        for wdt, al in ((18, 0.15), (6, 1.0)):
            A.rrect(c, 560, y, 470, 46, 20)
            c.set_source_rgba(*gr[:3], al)
            c.set_line_width(wdt)
            c.stroke()
        for k in range(6):
            SS.circle(c, 600 + k * 75, y - 4, 14, fill=gr[:3] + (0.9,))
    for wdt, al in ((20, 0.12), (6, 0.9)):  # cloture neon
        c.set_source_rgba(*cy[:3], al)
        c.set_line_width(wdt)
        for x in range(20, W, 90):
            c.move_to(x + 13, 960)
            c.line_to(x + 13, 1110)
        for y in (995, 1065):
            c.move_to(0, y)
            c.line_to(W, y)
        c.stroke()


def lawn_chair(c, x, y):
    for wdt, col in ((16, INK), (8, rgb("#4aa3df"))):
        SS.line(c, [(x - 120, y), (x - 60, y - 120), (x + 90, y - 110), (x + 130, y)], wdt, col)
        SS.line(c, [(x - 60, y - 120), (x - 110, y - 260)], wdt, col)


def frame_png(style, path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    (garden_day if style == "jour" else garden_night)(c)
    neon = None if style == "jour" else rgb("#ff4fd8")
    lawn_chair(c, 300, 1380)
    person(c, 250, 1420, "happy", "sitpoint", SHIRT_RED, s=1.05, neon=neon)  # le moqueur, assis, qui rit et pointe
    A.txt(c, "HA HA!", 330, 880, 70, A.GOLD, INK, 8)
    person(c, 800, 1180, "neutral", "hold", SHIRT_YEL, s=1.0, flip=True, neon=None if neon is None else rgb("#59e1ff"))
    SS.line(c, [(690, 900), (640, 1180)], 14, INK)  # pelle
    SS.line(c, [(690, 900), (640, 1180)], 7, rgb("#9a6a3a"))
    c.move_to(615, 1170)
    c.line_to(665, 1180)
    c.line_to(650, 1235)
    c.line_to(610, 1225)
    c.close_path()
    A.fill_stroke(c, rgb("#b8c2cc"), INK, 5)
    A.txt(c, "HE LAUGHED AT HIS", W / 2, 200, 92, WHITE, INK, 10)
    A.txt(c, "NEIGHBOR ALL SUMMER.", W / 2, 300, 92, WHITE, INK, 10)
    A.txt(c, "WHO LAUGHED LAST?", W / 2, 420, 100, A.GOLD, INK, 10)
    A.txt(c, "Il a ri de son voisin tout l'été.", W / 2, 1720, 50, WHITE, INK, 7, font="Anton")
    s.flush()
    arr = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    Image.fromarray(arr[:, :, [2, 1, 0]].copy()).save(path, quality=92)
    print(path)


if __name__ == "__main__":
    frame_png("jour", "/home/claude/proto/niche/style_jour.jpg")
    frame_png("nuit", "/home/claude/proto/niche/style_nuit.jpg")

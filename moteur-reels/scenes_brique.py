"""Scenes de « Later » (identite adulte) : chaque « later » devient une brique entre eux."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, ell, rr, circle, text, rgb, P, ACC

SEG = []
GY = 1300
HE_X, SHE_X, WALL_X = 300, 880, 620
BW, BH = 104, 44


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    return D.bg_room(GY)


def sofa(c):
    rr(c, 130, GY - 175, 380, 80, 16, P["prop"])
    rr(c, 110, GY - 360, 70, 270, 20, P["prop2"])
    for x in (150, 480):
        line(c, [(x, GY - 95), (x, GY)], 10, P["propline"])


def door(c, open_k=0.0):
    rr(c, 950, 820, 130, GY - 820, 6, P["propline"])
    rr(c, 960, 830, 120, GY - 830, 4, rgb("#E9D9A8") if open_k > 0 else P["prop"])
    if open_k > 0:
        c.move_to(960, 830)
        c.line_to(960 + 120 * (1 - open_k), 850)
        c.line_to(960 + 120 * (1 - open_k), GY - 20)
        c.line_to(960, GY)
        c.close_path()
        c.set_source_rgba(*P["prop2"])
        c.fill()


def laptop(c, h1, h2, closed=0.0, head=None):
    x0, y0 = h1[0] - 20, (h1[1] + h2[1]) / 2 + 4
    x1 = h2[0] + 60
    ang = -1.9 * (1 - closed)
    sx, sy = x1 + 120 * math.cos(math.pi + ang), y0 + 120 * math.sin(math.pi + ang)
    if closed < 0.5 and head is not None:
        c.move_to(x1 - 6, y0 - 8)
        c.line_to(sx - 6, sy)
        c.line_to(head[0] + 10, head[1] - 40)
        c.line_to(head[0] + 10, head[1] + 40)
        c.close_path()
        c.set_source_rgba(*ACC[:3], 0.10)
        c.fill()
    line(c, [(x0, y0), (x1, y0)], 12, P["propline"])
    line(c, [(x1, y0), (sx, sy)], 12, P["propline"])
    if closed < 0.5:
        line(c, [(x1 - 5, y0 - 6), (sx - 5 + 4, sy + 6)], 5, ACC[:3] + (0.9,))


def brick_pos(i):
    r, j = divmod(i, 3)
    off = 26 if r % 2 else -26
    return WALL_X - 1.5 * BW + off + j * BW, GY - (r + 1) * BH


def wall(c, n, lt=99, pop_at=None, glow_last=False, removed=(), text_on=True):
    n = int(n)
    for i in range(n):
        if i in removed:
            continue
        x, y = brick_pos(i)
        if pop_at is not None and i == n - 1 and lt - pop_at < 0.4:
            k = D.A.back((lt - pop_at) / 0.38)
            if k <= 0:
                continue
            c.save()
            c.translate(x + BW / 2, y + BH / 2)
            c.scale(k, k)
            c.translate(-x - BW / 2, -y - BH / 2)
        rr(c, x + 2, y + 2, BW - 4, BH - 4, 6, P["prop2"])
        if glow_last and i == n - 1:
            A_ = 0.6 + 0.4 * math.sin(lt * 6)
            rr(c, x + 2, y + 2, BW - 4, BH - 4, 6, None)
            c.set_source_rgba(*ACC[:3], A_)
            c.set_line_width(4)
            c.stroke()
        if text_on:
            text(c, "LATER", x + BW / 2, y + BH / 2 - 2, 20, P["label"][:3] + (0.9,), spacing=2)
        if pop_at is not None and i == n - 1 and lt - pop_at < 0.4:
            c.restore()


def he_sitting(c, t, closed=0.0, phone=False):
    p = D.LAPTOP
    h = fig(c, HE_X, GY, p, hero=True)
    laptop(c, h["hand1"], h["hand2"], closed, h["head"])
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    return h


def she(c, p=D.STAND, x=SHE_X, flip=True, lab=True):
    s_ = fig(c, x, GY, p, flip=flip, head=rgb("#C9CFDA") if P["dark"] else None, dress=True, hair=True)
    if lab:
        label(c, s_["head"][0], s_["head"][1] - 80, "HER")
    return s_


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    sofa(c)
    door(c)
    nb = 1 if lt > seg(1, 2.9) + 0.6 else 0
    wall(c, nb, lt, pop_at=seg(1, 2.9) + 0.6)
    he_sitting(c, t)
    she(c, D.REACH if lt < seg(1, 2.9) + 0.6 else D.STAND)
    bubble(c, 840, 520, "Can we talk?", lt, 0.3, tail=1)
    if lt > seg(1, 2.9):
        bubble(c, 330, 640, "Later.", lt, seg(1, 2.9), tail=-1)


def s_brick(c, lt, t):
    sofa(c)
    door(c)
    wall(c, 1, lt, glow_last=True)
    he_sitting(c, t)
    she(c, D.SAD)
    if lt > seg(1, 1.35):
        x, y = brick_pos(0)
        label(c, x + BW / 2, y - 40, "ONE BRICK", lt, seg(1, 1.35), hero=True, size=28)


def s_more(c, lt, t):
    sofa(c)
    door(c)
    asks = [("Dinner together?", seg(0, 0.05)), ("A walk tonight?", seg(1, 1.55)), ("My day was hard...", seg(2, 3.35))]
    nb = 1
    for k, (q, t0) in enumerate(asks):
        if lt > t0 + 0.9:
            nb = 2 + k
    if lt > seg(3, 5.15):
        nb = 4 + int((lt - seg(3, 5.15)) * 4)
    nb = min(nb, 21)
    last_pop = None
    for k, (q, t0) in enumerate(asks):
        if lt > t0 + 0.9:
            last_pop = t0 + 0.9
    wall(c, nb, lt, pop_at=last_pop if nb <= 4 else None)
    h = he_sitting(c, t)
    she(c, D.REACH if lt < seg(3, 5.15) else D.SAD)
    for k, (q, t0) in enumerate(asks):
        nxt = asks[k + 1][1] if k + 1 < len(asks) else seg(3, 5.15)
        if t0 <= lt < nxt:
            bubble(c, 820, 520, q, lt, t0, tail=1)
            if lt > t0 + 0.8:
                bubble(c, 330, 640, "Later.", lt, t0 + 0.8, tail=-1)
    if lt > seg(3, 5.15):
        tagbox(c, 330, 560, "BOYS: GAME NIGHT?", lt, seg(3, 5.15), size=30)
        bubble(c, 330, 700, "I'm in!", lt, seg(3, 5.15) + 0.6, tail=-1)


def s_stop(c, lt, t):
    sofa(c)
    door(c)
    nb = min(45, 21 + int(lt * 8))
    wall(c, nb, lt)
    he_sitting(c, t)
    she(c, D.SITFLOOR, x=850, flip=False)
    if lt > seg(1, 2.15):
        tagbox(c, 330, 560, "ALL GOOD?", lt, seg(1, 2.15), size=34)


def s_now(c, lt, t):
    sofa(c)
    door(c)
    wall(c, 48, lt)
    k = ease((lt - 0.6) / 0.8)
    if k < 0.02:
        he_sitting(c, t, closed=ease(lt / 0.6))
    else:
        h = fig(c, HE_X + 60 * k, GY, D.mix(D.LAPTOP, D.STAND, k), hero=True)
        label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
        rr(c, 200, GY - 175 - 8, 110, 10, 4, P["propline"])
    she(c, D.SITFLOOR, x=850, flip=False)
    if lt > seg(1, 2.15):
        bubble(c, 330, 600, ["Okay babe.", "Let's talk."], lt, seg(1, 2.15), tail=1)


def s_wall(c, lt, t):
    door(c, open_k=ease((lt - seg(2, 5.45)) / 0.8) if lt > seg(2, 5.45) else 0.0)
    wall(c, 48, lt)
    h = fig(c, 390, GY, D.WALL, hero=True)
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    if lt < seg(2, 5.45):
        she(c, D.SAD, x=880, flip=False)
    else:
        k = ease((lt - seg(2, 5.45)) / 2.0)
        s_ = fig(c, 880 + 140 * k, GY, D.walk(t * 6), flip=False, head=rgb("#C9CFDA") if P["dark"] else None,
                 alpha=1 - 0.6 * k, dress=True, hair=True)
    if lt > seg(1, 2.45):
        label(c, WALL_X, 560, "EVERY BRICK: HIS WORD", lt, seg(1, 2.45), hero=True, size=26)
    if lt > 0.8:
        for k in range(3):
            ph = (lt * 1.5 + k / 3) % 1
            if ph < 0.7:
                c.save()
                c.set_source_rgba(*ACC[:3], 0.6 * (1 - ph / 0.7))
                c.set_line_width(4)
                c.arc(470, 900, 30 + 120 * ph, -0.9, 0.9)
                c.stroke()
                c.restore()


def hole(c, i):
    x, y = brick_pos(i)
    rr(c, x + 2, y + 2, BW - 4, BH - 4, 6, ACC[:3] + (0.35,))
    rr(c, x - 10, y - 8, BW + 20, BH + 16, 12, ACC[:3] + (0.08,))


def s_try(c, lt, t):
    n_out = min(7, int(lt / 0.6))
    wall(c, 48, lt, removed=set(range(47, 47 - n_out, -1)))
    for k in range(n_out):
        hole(c, 47 - k)
    for k in range(n_out):
        rr(c, 250 + 40 * (k % 3), GY - 30 - 32 * (k // 3), BW - 10, 30, 5, P["prop2"])
    pull = 0.5 + 0.5 * math.sin(t * 5)
    p = D.pose(neck=(0.2, -5.9), h1=(lerp(0.9, 0.5, pull), -6.2), h2=(lerp(1.0, 0.6, pull), -5.8), eb=1)
    h = fig(c, 390, GY, p, hero=True)
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    if lt > seg(1, 3.05):
        tagbox(c, WALL_X, 560, "SOME NEVER MOVE", lt, seg(1, 3.05), size=32)


def lerp(a, b, k):
    return a + (b - a) * k


def s_end(c, lt, t):
    wall(c, 48, lt, removed=set(range(41, 48)))
    for k in range(7):
        hole(c, 47 - k)
    h = fig(c, 390, GY, D.STAND, hero=True)
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    qmark(c, 900, 900, lt, seg(1, 1.8), t, size=200)


FN = {"hook": s_hook, "brick": s_brick, "more": s_more, "stop": s_stop, "now": s_now, "wall": s_wall,
      "try": s_try, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

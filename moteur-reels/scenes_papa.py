"""« Two fathers » : un pere porte le sac de son fils, l'autre le laisse porter le sien. Identite bleu nuit."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC

SEG = []
GY = 1250
SA, SK = 0.8, 0.5
OLDH = rgb("#C9CFDA")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    return D.bg_outdoor(GY, moon=(940, 580))


def bag(c, hand, k=1.0, hero=False):
    x, y = hand
    k *= 1.5
    w, h = 52 * k, 60 * k
    c.set_line_width(5 * k)
    c.set_source_rgba(*(rgb("#DCE8FF") if hero else rgb("#8E9BB8")))
    c.arc(x, y + 10 * k, 14 * k, math.pi, 2 * math.pi)
    c.stroke()
    rr(c, x - w / 2, y + 8 * k, w, h, 11 * k, ACC if hero else rgb("#6B7A99"))
    rr(c, x - w / 2 + 8 * k, y + 30 * k, w - 16 * k, 20 * k, 6 * k, rgb("#DCE8FF") if hero else rgb("#2A3350"))


def school(c, lt=99):
    rr(c, 800, GY - 270, 240, 270, 6, P["prop"])
    c.move_to(784, GY - 266)
    c.line_to(920, GY - 350)
    c.line_to(1056, GY - 266)
    c.close_path()
    c.set_source_rgba(*P["prop2"])
    c.fill()
    rr(c, 893, GY - 105, 54, 105, 4, P["prop2"])
    for x in (832, 968):
        rr(c, x, GY - 215, 44, 50, 4, rgb("#F4E3B5"))
    label(c, 920, GY - 385, "SCHOOL", lt, 0.3, size=26)


def hold(extra=0.0):
    return D.pose(h2=(0.55, -3.3 + extra), h1=(-0.3, -3.75))


def s_hook(c, lt, t):
    school(c, lt)
    k = ease(lt / 5.0)
    for i, (x, hero) in enumerate(((150, False), (300, True))):
        h = fig(c, x + 210 * k, GY, D.walk(t * 7 + i), hero=hero, s=SK)
        bag(c, h["hand1"], 0.6, hero)
    tagbox(c, 400, 640, "30 YEARS LATER?", lt, seg(1, 3.2), size=40)


def s_bag(c, lt, t):
    school(c)
    h = fig(c, 360, GY, hold(), s=SA)
    bag(c, h["hand2"], 0.75)
    fig(c, 560, GY, D.STAND, s=SK)
    label(c, h["head"][0], h["head"][1] - 70, "FATHER 1", lt, 0.2, size=26)
    bubble(c, 400, 590, ["Leave it to me."], lt, seg(1, 2.9), size=38, tail=-1)


def s_fall(c, lt, t):
    school(c)
    f = fig(c, 300, GY, D.STAND, hero=True, s=SA)
    t1, t2 = seg(1, 2.5), seg(2, 4.5)
    if lt < t1:
        k = ease(lt / t1)
        h = fig(c, 500 + 120 * k, GY, D.walk(t * 7, load=0.4), hero=True, s=SK)
        bag(c, h["hand2"], 0.7, True)
    else:
        up = ease((lt - t2 - 0.5) / 1.0) if lt > t2 + 0.5 else 0.0
        fig(c, 640, GY, D.mix(D.SITFLOOR, D.CROUCH, up), hero=True, s=SK)
        bag(c, (760, GY - 62), 0.7, True)
    if lt < t2:
        label(c, f["head"][0], f["head"][1] - 70, "FATHER 2", lt, 0.2, hero=True, size=26)
    bubble(c, 360, 590, ["Try again.", "I'm right here."], lt, t2, size=38, tail=-1)


def s_mock(c, lt, t):
    for i, x in enumerate((130, 250)):
        fig(c, x, GY, D.REACH if i else D.STAND, s=0.72)
    fig(c, 560, GY, D.STAND, hero=True, s=SA)
    k = ease((lt - 0.6) / 1.6)
    h = fig(c, 800, GY, D.mix(D.CROUCH, hold(), k), hero=True, s=SK)
    if k >= 1:
        bag(c, h["hand2"], 0.7, True)
    else:
        bag(c, (900, GY - 62), 0.7, True)
    bubble(c, 300, 600, ["What kind of father", "just watches?"], lt, seg(1, 1.2), size=36, tail=-1)


def s_years(c, lt, t):
    t1 = seg(1, 3.6)
    a = min(2, int(3 * lt / t1))
    age, sk, bk = (10, 15, 20)[a], (0.5, 0.62, 0.74)[a], (0.7, 0.95, 1.2)[a]
    tagbox(c, 540, 620, f"AGE {age}", 0.2 + (lt - a * t1 / 3 if a else lt), 0.0, size=44)
    h = fig(c, 190, GY, hold(), s=SA)
    bag(c, h["hand2"], bk)
    fig(c, 370, GY, D.STAND, s=sk)
    h2 = fig(c, 740, GY, hold(), hero=True, s=sk)
    bag(c, h2["hand2"], bk, True)
    fig(c, 920, GY, D.STAND, hero=True, s=SA, flip=True)
    label(c, 280, GY + 70, "CARRIED FOR HIM", lt, t1, size=26)
    label(c, 830, GY + 70, "CARRIED HIS OWN", lt, seg(2, 5.9), hero=True, size=26)


def s_twist(c, lt, t):
    p = 0.5 + 0.5 * math.sin(t * 4)
    circle(c, 540, GY - 150, 210 + 20 * p, ACC[:3] + (0.10,))
    bag(c, (540, GY - 290), 2.3, True)
    qmark(c, 830, 800, lt, 0.5, t, size=200)


def s_thirtya(c, lt, t):
    tagbox(c, 540, 600, "AGE 30", lt, 0.1, size=44)
    fig(c, 340, GY, D.PHONE, s=SA)
    h = fig(c, 760, GY, D.old(t), s=SA, flip=True, head=OLDH)
    bag(c, h["hand2"], 1.2)
    bubble(c, 330, 700, ["Dad, can you fix it?"], lt, 0.8, size=34, tail=-1)
    label(c, h["head"][0], h["head"][1] - 70, "TIRED", lt, seg(1, 3.9), size=28)


def s_thirtyb(c, lt, t):
    tagbox(c, 540, 600, "AGE 30", lt, 0.1, size=44)
    dx = 70 * ease(lt / 3.0)
    h = fig(c, 400 + dx, GY, D.walk(t * 6, load=0.3), hero=True, s=SA)
    if lt > seg(1, 1.0):
        bag(c, h["hand2"], 1.2, True)
    fig(c, 620 + dx, GY, D.walk(t * 5 + 1.5), hero=True, s=SA * 0.95, head=OLDH)


def s_truth(c, lt, t):
    h = fig(c, 210, GY, D.old(t), s=SA, head=OLDH)
    bag(c, h["hand2"], 1.2)
    fig(c, 400, GY, D.STAND, s=SA)
    label(c, 300, GY + 70, "CARRIED THE WEIGHT", lt, 0.3, size=26)
    if lt > seg(1, 1.9) - 0.2:
        h2 = fig(c, 730, GY, hold(), hero=True, s=SA)
        bag(c, h2["hand2"], 1.2, True)
        fig(c, 900, GY, D.STAND, hero=True, s=SA * 0.95, head=OLDH, flip=True)
        label(c, 820, GY + 70, "BUILT THE BACK", lt, seg(1, 1.9), hero=True, size=26)


def s_end(c, lt, t):
    fig(c, 400, GY, D.STAND, hero=True, s=SA)
    h = fig(c, 600, GY, hold(), hero=True, s=SK)
    bag(c, h["hand2"], 0.7, True)
    qmark(c, 850, 800, lt, seg(1, 2.4), t, size=200)


FN = {"hook": s_hook, "bag": s_bag, "fall": s_fall, "mock": s_mock, "years": s_years, "twist": s_twist,
      "thirtya": s_thirtya, "thirtyb": s_thirtyb, "truth": s_truth, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

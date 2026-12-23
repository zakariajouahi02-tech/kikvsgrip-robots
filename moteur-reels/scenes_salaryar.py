"""الراتب (Same Salary) en style nuit شفرة العقل. Anas (tête grise) dépense, Ziad (tête bleue) épargne d'abord."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, coin, plus, ease, line, rr, circle, ell, rgb, P, ACC, text
import objets_nuit as O

SEG = []
GY = 1300
SA = 0.62
AX, ZX = 320, 760


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("leo10", "max10", "first"):
        return D.bg_room(GY, window=False)
    return D.bg_outdoor(GY, moon=(920, 600))


def names(c, lt, d=0.1):
    label(c, AX, GY + 50, "أنس", lt, d, size=32)
    label(c, ZX, GY + 50, "زياد", lt, d, hero=True, size=32)


def screen(c, x, y, w, h, val, col, lt, d):
    rr(c, x - w / 2 - 10, y - h / 2 - 10, w + 20, h + 20, 18, P["propline"])
    rr(c, x - w / 2, y - h / 2, w, h, 12, rgb("#070B16"))
    text(c, "الرصيد", x, y - h * 0.28, 30, rgb("#8E9BB8"))
    k = ease((lt - d) / 0.3)
    if k > 0:
        text(c, val, x, y + h * 0.12, 76, col[:3] + (k,))


def s_hook(c, lt, t):
    fig(c, AX, GY, D.STAND, hero=False, s=SA)
    fig(c, ZX, GY, D.STAND, hero=True, s=SA, flip=True)
    names(c, lt)
    tagbox(c, AX, 820, "نفس الراتب", lt, 0.2, bg=rgb("#DCE8FF"), fg=O.INKD, size=30)
    tagbox(c, ZX, 820, "نفس العمر", lt, seg(1, 1.1), bg=rgb("#DCE8FF"), fg=O.INKD, size=30)
    tagbox(c, 540, 650, "مفلس", lt, seg(2, 2.2) + 1.2, bg=O.RED, fg=rgb("#FFFFFF"), size=44)
    qmark(c, 540, 1020, lt, seg(3, 5.3), t, size=150)


def s_meet(c, lt, t):
    fig(c, AX, GY, D.STAND, hero=False, s=SA)
    fig(c, ZX, GY, D.STAND, hero=True, s=SA, flip=True)
    names(c, lt)
    for x in (AX, ZX):
        tagbox(c, x, 760, "25 سنة", lt, seg(1, 2.3), bg=P["prop2"], fg=rgb("#DCE8FF"), size=32)
    k = ease((lt - seg(2, 4.2)) / 0.6)
    if k > 0:
        for x in (AX, ZX):
            for i in range(3):
                coin(c, x - 40 + 40 * i, 640 - 20 * math.sin(i + t * 3) * (1 - k), 22)
        tagbox(c, 540, 560, "نفس الراتب", lt, seg(2, 4.2), bg=P["gold"], size=36)


def s_coffee(c, lt, t):
    fig(c, AX, GY, D.WATER, hero=False, s=SA)
    O.cup(c, AX + 70, GY - 300, 0.8, steam_t=t)
    tagbox(c, AX, 720, "قهوة غالية", lt, 0.3, bg=P["gold"], size=30)
    for i in range(int(lt * 2) % 4 + 1):
        plus(c, AX - 100, 880 - 30 * i, "-$", lt, 0.3 + i * 0.5, col=O.RED, size=36)
    fig(c, ZX, GY, D.WATER, hero=True, s=SA, flip=True)
    O.cup(c, ZX - 70, GY - 300, 0.8, steam_t=t, paper=False)
    tagbox(c, ZX, 720, "في البيت", lt, seg(1, 2.6), bg=rgb("#DCE8FF"), fg=O.INKD, size=30)
    if lt > seg(2, 4.2):
        rr(c, 0, 500, 1080, 820, 0, (0.03, 0.04, 0.08, 0.55 * ease((lt - seg(2, 4.2)) / 0.4)))
        qmark(c, 540, 860, lt, seg(2, 4.2) + 0.2, t, size=200)


def s_stuff(c, lt, t):
    line(c, [(540, 560), (540, 1300)], 3, P["gline"])
    label(c, AX, 560, "أنس", lt, 0.1, size=32)
    label(c, ZX, 560, "زياد", lt, 0.1, hero=True, size=32)
    n = 1 + int(min(3, lt / 0.6))
    for i in range(n):
        O.phone(c, AX - 110 + 110 * i, 720, 0.9)
    tagbox(c, AX, 820, "كل سنة", lt, 0.4, bg=P["gold"], size=28)
    if lt > seg(1, 2.1) - 0.1:
        O.phone(c, ZX, 720, 0.9, lit=True)
        tagbox(c, ZX, 820, "3 سنوات", lt, seg(1, 2.1), bg=rgb("#DCE8FF"), fg=O.INKD, size=28)
    k = ease((lt - seg(2, 4.9)) / 0.5)
    if k > 0:
        O.car(c, AX - 200 * (1 - k), GY, 0.75, new=True)
        tagbox(c, AX, 1060, "بالتقسيط", lt, seg(2, 4.9) + 0.4, bg=O.RED, fg=rgb("#FFFFFF"), size=30)
    k2 = ease((lt - seg(3, 7.5)) / 0.5)
    if k2 > 0:
        O.car(c, ZX + 200 * (1 - k2), GY, 0.75, new=False)
        tagbox(c, ZX, 1060, "مستعملة", lt, seg(3, 7.5) + 0.4, bg=rgb("#DCE8FF"), fg=O.INKD, size=30)


def s_years(c, lt, t):
    yr = 1 if lt < seg(1, 1.0) else 1 + min(4, int(1 + (lt - seg(1, 1.0)) / 0.25))
    fig(c, AX, GY, D.walk(t * 7), hero=False, s=SA)
    fig(c, ZX, GY, D.walk(t * 7), hero=True, s=SA)
    names(c, lt)
    tagbox(c, 540, 640, f"السنة {yr}", lt, 0.1, bg=rgb("#DCE8FF"), fg=O.INKD, size=46)
    label(c, 540, 760, "=", lt, seg(2, 2.3), size=90)


def s_leo10(c, lt, t):
    fig(c, 300, GY, D.SAD, hero=False, s=SA)
    label(c, 300, GY + 50, "أنس", lt, 0.1, size=32)
    screen(c, 700, 830, 400, 260, "43", O.RED, lt, seg(2, 2.6))
    tagbox(c, 700, 1060, "أقساط سيارة", lt, seg(2, 2.6) + 0.8, bg=O.RED, fg=rgb("#FFFFFF"), size=32)


def s_max10(c, lt, t):
    k = ease((lt - seg(1, 1.4)) / 1.6)
    v = int(36500 * k)
    fig(c, 780, GY, D.ARMSUP if k >= 1 else D.STAND, hero=True, s=SA, flip=True)
    label(c, 780, GY + 50, "زياد", lt, 0.1, hero=True, size=32)
    screen(c, 380, 830, 460, 260, f"{v:,}", P["gold"], lt, seg(1, 1.4))
    if k >= 1:
        for i in range(6):
            ph = (t * 0.8 + i / 6) % 1
            coin(c, 200 + 70 * i, 640 - 120 * ph, 18)


def s_first(c, lt, t):
    tagbox(c, 540, 560, "يوم الراتب", lt, 0.1, bg=P["gold"], size=40)
    O.jar(c, 300, GY - 80, min(1.0, 0.1 + lt / 8.0), w=160, h=220)
    label(c, 300, GY - 20, "ادّخار", lt, 0.2, hero=True, size=30)
    rr(c, 640, GY - 300, 300, 220, 14, P["prop2"])
    text(c, "مصاريف", 790, GY - 190, 34, rgb("#DCE8FF"))
    k = ((lt * 0.9) % 1.0)
    if lt > seg(2, 3.5):
        x = 790 + (300 - 790) * ease(k)
        coin(c, x, 760 + 60 * math.sin(math.pi * k), 26)
        label(c, x, 700, "10", 99, 0, col=P["gold"], size=34)
    tagbox(c, 540, 680, "تلقائيًا", lt, seg(3, 4.5), bg=rgb("#DCE8FF"), fg=O.INKD, size=34)
    if lt > seg(5, 6.4):
        kd = ease((lt - seg(5, 6.4)) / 1.5)
        txt_ = "10 × 3650 = 36,500" if kd >= 1 else f"10 × {int(1 + 3649 * kd)}"
        tagbox(c, 540, 860, txt_, lt, seg(5, 6.4), bg=P["gold"], size=40)


def s_end(c, lt, t):
    fig(c, AX, GY, D.SAD, hero=False, s=SA)
    fig(c, ZX, GY, D.STAND, hero=True, s=SA, flip=True)
    names(c, lt)
    tagbox(c, 540, 650, "خطوة أولى مختلفة", lt, seg(2, 1.1), bg=rgb("#DCE8FF"), fg=O.INKD, size=38)
    qmark(c, 540, 900, lt, seg(4, 2.8), t, size=160)


FN = {"hook": s_hook, "meet": s_meet, "coffee": s_coffee, "stuff": s_stuff, "years": s_years, "leo10": s_leo10,
      "max10": s_max10, "first": s_first, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, GY)
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

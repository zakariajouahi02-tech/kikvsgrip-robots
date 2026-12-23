"""Scenes de « The Pipe » (identite adulte). Porter des seaux ou batir un tuyau."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, coin, plus, qmark, ease, line, ell, rr, circle, text, rgb, P, ACC

SEG = []
GY = 1300
LAKE_X, TANK_X = 150, 930


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    m = {"hook": (840, 600), "pay": (860, 580), "later": (520, 545), "end": (840, 600)}.get(sid, (180, 620))
    return D.bg_outdoor(GY, moon=m)


# ---------------------------------------------------------------- decor
def lake(c):
    ell(c, 40, GY + 6, 260, 34, rgb("#0B1E3A") if P["dark"] else rgb("#BFC4CA") if D.LINE else rgb("#9FB3C8"))
    for k in range(3):
        line(c, [(10 + 60 * k, GY - 2 + 8 * k), (60 + 60 * k, GY - 2 + 8 * k)], 3,
             P["ink"] if D.LINE else ACC[:3] + (0.45,))


def houses(c):
    for x, h in ((1010, 150), (1070, 120)):
        rr(c, x - 50, GY - h, 100, h, 4, P["prop"])
        c.move_to(x - 62, GY - h + 4)
        c.line_to(x, GY - h - 60)
        c.line_to(x + 62, GY - h + 4)
        c.close_path()
        c.set_source_rgba(*P["prop2"])
        c.fill()
        rr(c, x - 16, GY - h + 40, 32, 34, 4, P["gold"][:3] + (0.8,))


def tank(c, level=0.3, glow=0.0):
    x = TANK_X
    if glow and not D.LINE:
        circle(c, x, GY - 140, 190, ACC[:3] + (0.12 * glow,))
    for dx in (-55, 55):
        line(c, [(x + dx, GY - 40), (x + dx * 1.15, GY)], 10, P["propline"])
    rr(c, x - 80, GY - 260, 160, 220, 18, P["prop"])
    rr(c, x - 60, GY - 230 + 160 * (1 - level), 120, 160 * level, 10, rgb("#DADADA") if D.LINE else ACC[:3] + (0.85,))
    rr(c, x - 60, GY - 230, 120, 160, 10, None)
    c.set_source_rgba(*P["propline"])
    c.set_line_width(4)
    c.stroke()
    ell(c, x, GY - 260, 80, 16, P["prop2"])


def bucket(c, hand, full=True, s=1.0):
    x, y = hand
    c.set_line_width(4)
    c.set_source_rgba(*P["propline"])
    c.arc(x, y + 30 * s, 30 * s, math.pi, 2 * math.pi)
    c.stroke()
    top, bot, h = 36 * s, 27 * s, 62 * s
    y0 = y + 30 * s
    c.move_to(x - top, y0)
    c.line_to(x + top, y0)
    c.line_to(x + bot, y0 + h)
    c.line_to(x - bot, y0 + h)
    c.close_path()
    c.set_source_rgba(*P["prop2"])
    c.fill_preserve()
    c.set_source_rgba(*P["propline"])
    c.set_line_width(3)
    c.stroke()
    if full and not D.LINE:
        ell(c, x, y0 + 4, top - 4, 6 * s, ACC)


def shovel(c, h1, h2, s=1.0):
    dx, dy = h2[0] - h1[0], h2[1] - h1[1]
    d = math.hypot(dx, dy) or 1
    ux, uy = dx / d, dy / d
    a = (h1[0] - ux * 30 * s, h1[1] - uy * 30 * s)
    b = (h2[0] + ux * 150 * s, h2[1] + uy * 150 * s)
    line(c, [a, b], 9 * s, P["propline"])
    ell(c, b[0] + ux * 26 * s, b[1] + uy * 26 * s, 22 * s, 34 * s, P["prop2"], math.atan2(uy, ux) - math.pi / 2)


def pipe(c, k, x0=LAKE_X + 40, x1=TANK_X - 80, flow=None, t=0.0):
    xe = x0 + (x1 - x0) * max(0.0, min(1.0, k))
    if xe <= x0:
        return xe
    rr(c, x0, GY + 6, xe - x0, 46, 8, rgb("#05080F") if P["dark"] else rgb("#5A606A"))
    line(c, [(x0, GY + 30), (xe, GY + 30)], 24, P["propline"])
    line(c, [(x0, GY + 30), (xe, GY + 30)], 16, P["prop2"])
    if flow is not None:
        for i in range(int((xe - x0) / 46) + 1):
            xx = x0 + ((i * 46 + t * 160) % (xe - x0))
            line(c, [(xx, GY + 30), (min(xe, xx + 20), GY + 30)], 8, ACC[:3] + (flow,))
    if k >= 1:
        line(c, [(x1, GY + 30), (x1, GY - 90), (TANK_X - 60, GY - 90)], 16, P["propline"])
    return xe


def dirt(c, x, s, lab=None, lt=99, delay=0.0):
    with D.A.Pop(c, x, GY, lt, delay) as ok:
        if ok:
            c.move_to(x - 70 * s, GY)
            c.curve_to(x - 40 * s, GY - 70 * s, x + 40 * s, GY - 70 * s, x + 70 * s, GY)
            c.close_path()
            c.set_source_rgba(*P["prop"])
            c.fill()
            if lab:
                text(c, lab, x, GY - 22 * s, 22, P["label"], spacing=3)


def tri(x):
    x = x % 2
    return x if x < 1 else 2 - x


def walker(c, t, x0, x1, speed, hero, s=1.0, lab=None, show=True):
    """Aller (plein) - retour (vide) entre le lac et le reservoir."""
    p = (t * speed) % 2
    going = p < 1
    k = ease(p if going else 2 - p)
    x = x0 + (x1 - x0) * k
    out = fig(c, x, GY, D.walk(t * 7, load=1.0 if going else 0.0), hero=hero, s=s, flip=not going)
    bucket(c, out["hand2"], full=going, s=s)
    if lab:
        label(c, out["head"][0], out["head"][1] - 80 * s, lab, hero=hero)
    return x, going


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, t):
    lake(c)
    houses(c)
    tank(c, 0.35)
    walker(c, t + 0.0, 300, 780, 0.16, False, lab="HIS FRIEND")
    walker(c, t + 2.6, 300, 780, 0.16, True, lab="HIM")
    if lt > seg(1, 3.2):
        tagbox(c, 540, 720, "30 YEARS LATER?", lt, seg(1, 3.2), size=38)


def s_pay(c, lt, t):
    lake(c)
    houses(c)
    tank(c, 0.45)
    x, going = walker(c, t, 280, 800, 0.22, False, s=1.05, lab="HIS FRIEND")
    for k in range(int(lt / 0.9)):
        plus(c, TANK_X, GY - 300, "+$1", lt, k * 0.9 + 0.2)
    for i in range(min(6, int(lt / 0.6))):
        coin(c, 1010, GY - 12 - 14 * i, 22)
    tagbox(c, 300, 760, "NEW PHONE", lt, seg(2, 4.5), bg=P["prop2"], fg=rgb("#E9EEF8"), size=32)
    tagbox(c, 640, 700, "NEW SHOES", lt, seg(2, 4.5) + 0.35, bg=P["prop2"], fg=rgb("#E9EEF8"), size=32)


def s_idea(c, lt, t):
    lake(c)
    houses(c)
    tank(c, 0.4)
    k = 0.32 + 0.05 * ease(lt / 5)
    xe = pipe(c, k)
    dirt(c, xe + 40, 0.8)
    h = fig(c, xe + 150, GY, D.dig(0.5 + 0.5 * math.sin(t * 4)), hero=True)
    shovel(c, h["hand1"], h["hand2"])
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    if lt > seg(2, 3.6):
        a = ease((lt - seg(2, 3.6)) / 0.8)
        x0 = xe + 10
        for i in range(int((TANK_X - 80 - x0) / 34)):
            xx = x0 + i * 34
            if (xx - x0) / max(1, TANK_X - 80 - x0) <= a:
                line(c, [(xx, GY + 30), (xx + 16, GY + 30)], 6, ACC[:3] + (0.8,))
        label(c, 700, GY + 80, "THE PLAN", lt, seg(2, 3.6) + 0.4, hero=True, size=26)


def s_mock(c, lt, t):
    lake(c)
    xe = pipe(c, 0.3)
    dirt(c, xe + 40, 0.8)
    h = fig(c, xe + 150, GY, D.dig(0.5 + 0.5 * math.sin(t * 4)), hero=True)
    shovel(c, h["hand1"], h["hand2"])
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    f = fig(c, 860, GY, D.laugh(t) if lt < seg(2, 4.0) else D.STAND, flip=True)
    label(c, f["head"][0], f["head"][1] - 80, "HIS FRIEND")
    if seg(1, 1.6) < lt < seg(2, 4.0) + 0.6:
        bubble(c, 740, 620, ["You're wasting", "your evenings."], lt, seg(1, 1.6), tail=1)
    if lt > seg(2, 4.0):
        tagbox(c, f["head"][0], f["head"][1] - 160, "$300 / WEEK", lt, seg(2, 4.0), bg=rgb("#8C96AA"), fg=rgb("#0B0E16"), size=34)
        tagbox(c, h["head"][0], h["head"][1] - 160, "$200 / WEEK", lt, seg(2, 4.0) + 0.4, size=34)


def s_years(c, lt, t):
    lake(c)
    tank(c, 0.4)
    k = 0.45 + 0.33 * ease(lt / 6)
    xe = pipe(c, k)
    labs = ("DOUBT", "BLISTERS", "COLD")
    for i, lab in enumerate(labs):
        dirt(c, LAKE_X + 150 + i * 150, 0.95, lab, lt, seg(1, 2.0) + 0.3 * i)
    h = fig(c, xe + 150, GY, D.dig(0.5 + 0.5 * math.sin(t * 4.5)), hero=True)
    shovel(c, h["hand1"], h["hand2"])
    yr = 1 if lt < seg(1, 2.0) else 2
    tagbox(c, 540, 620, f"YEAR {yr}", lt, 0.1 if yr == 1 else seg(1, 2.0) - 0.2, size=44)


def s_flow(c, lt, t):
    lake(c)
    houses(c)
    k = min(1.0, 0.82 + 0.18 * ease(lt / 0.9))
    lvl = 0.4 + 0.5 * ease((lt - 0.8) / 4)
    tank(c, lvl, glow=ease((lt - 0.8) / 1.0))
    pipe(c, k, flow=0.9 if k >= 1 else None, t=t)
    if lt > seg(2, 3.8):
        for j in range(int((lt - seg(2, 3.8)) / 0.5) + 1):
            plus(c, TANK_X, GY - 300, "+$1", lt, seg(2, 3.8) + j * 0.5)
    hh = fig(c, 560, GY, D.SITFLOOR, hero=True)
    label(c, hh["head"][0], hh["head"][1] - 80, "HIM", hero=True)
    if lt > seg(2, 3.8):
        for i in range(3):
            text(c, "z", 640 + 34 * i, 820 - 40 * i - 10 * math.sin(t * 2 + i), 40 + 8 * i, ACC[:3] + (0.8,), font="Anton",
                 weight=0)


def s_later(c, lt, t):
    lake(c)
    houses(c)
    tank(c, 0.9, glow=0.6)
    pipe(c, 1.0, flow=0.9, t=t)
    f = fig(c, 300, GY, D.old(t), flip=False)
    for hand, dx in (("hand1", -60), ("hand2", 60)):
        bucket(c, (f["foot1"][0] + dx, GY - 92), full=False)
    label(c, f["head"][0], f["head"][1] - 80, "HIS FRIEND")
    tagbox(c, f["head"][0], f["head"][1] - 150, "AGE 50", lt, 0.2, bg=rgb("#8C96AA"), fg=rgb("#0B0E16"), size=36)
    h = fig(c, 700, GY, D.STAND, hero=True)
    label(c, h["head"][0], h["head"][1] - 80, "HIM", hero=True)
    n = min(10, int(lt / 0.35))
    for i in range(n):
        coin(c, 800 + 50 * (i % 2), GY - 14 - 16 * (i // 2), 22)
    if lt > seg(2, 4.0):
        tagbox(c, h["head"][0], h["head"][1] - 150, "STILL PAYING", lt, seg(2, 4.0), size=36)


def s_end(c, lt, t):
    c.save()
    c.rectangle(0, 0, 540, D.H)
    c.clip()
    if not D.LINE:
        c.rectangle(0, 0, 540, D.H)
        c.set_source_rgba(0, 0, 0, 0.35)
        c.fill()
    walker(c, t, 120, 420, 0.25, False, s=0.85, lab="BUCKET")
    c.restore()
    line(c, [(540, 520), (540, 1380)], 4, (1, 1, 1, 0.5) if P["dark"] else (0, 0, 0, 0.4))
    c.save()
    c.rectangle(540, 0, 540, D.H)
    c.clip()
    pipe(c, 1.0, x0=560, x1=TANK_X - 80, flow=0.9, t=t)
    tank(c, 0.85, glow=0.7)
    h = fig(c, 700, GY, D.STAND, hero=True, s=0.85)
    label(c, h["head"][0], h["head"][1] - 70, "PIPE", hero=True)
    c.restore()
    qmark(c, 540, 760, lt, seg(1, 1.9), t, size=200)


FN = {"hook": s_hook, "pay": s_pay, "idea": s_idea, "mock": s_mock, "years": s_years, "flow": s_flow,
      "later": s_later, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

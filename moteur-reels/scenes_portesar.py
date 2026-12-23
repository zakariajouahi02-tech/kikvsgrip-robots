"""البابان (Two Doors) en style nuit شفرة العقل : سهل الآن / صعب الآن. Sami (tête grise), Karim (tête bleue)."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, ell, rgb, P, ACC, text
import objets_nuit as O

SEG = []
GY = 1300
SA = 0.62
GX, HX = 300, 790           # porte dorée (gauche), porte lourde (droite)


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("mike", "dre", "narrow"):
        return D.bg_room(GY, window=sid == "dre")
    return D.bg_outdoor(GY, moon=(900, 560) if sid != "wide" else (540, 520))


def doors(c, t, gk=1.0, hk=1.0, gopen=0.0, hopen=0.0, glow=1.0):
    if gk > 0:
        O.door(c, GX, GY, 250 * gk, 430 * gk, gold=True, open_k=gopen, glow=glow, t=t)
        for k in range(3):
            O.note(c, GX - 60 + 60 * k, GY - 460 * gk, t, k)
    if hk > 0:
        O.door(c, HX, GY, 170 * hk, 300 * hk, gold=False, open_k=hopen, t=t)


def s_hook(c, lt, t):
    doors(c, t)
    fig(c, 450, GY, D.STAND, hero=False, s=SA)
    fig(c, 640, GY, D.STAND, hero=True, s=SA, flip=True)
    qmark(c, 545, 640, lt, seg(1, 2.3), t, size=170)


def s_doors(c, lt, t):
    doors(c, t)
    tagbox(c, GX, GY - 560, "سهل الآن", lt, 0.2, bg=P["gold"], size=40)
    tagbox(c, HX, GY - 400, "صعب الآن", lt, seg(2, 5.5), bg=rgb("#DCE8FF"), fg=O.INKD, size=40)


def s_choose(c, lt, t):
    k = ease(lt / 1.6)
    doors(c, t, gopen=0.6 * k, hopen=0.5 * ease((lt - seg(1, 2.0)) / 1.4))
    sx = 470 - 170 * k
    fig(c, sx, GY, D.walk(t * 10), hero=False, s=SA * (1 - 0.25 * k), flip=True, alpha=1 - 0.7 * ease((lt - 1.2) / 0.5))
    label(c, 470, GY + 50, "سامي", lt, 0.1, size=30)
    kp = ease((lt - seg(1, 2.0)) / 0.5)
    fig(c, HX - 150 + 30 * kp, GY, D.WALL if kp > 0 else D.STAND, hero=True, s=SA)
    label(c, HX - 130, GY + 50, "كريم", lt, 0.1, hero=True, size=30)


def s_mike(c, lt, t):
    for k in range(26):
        ph = (t * 0.25 + k * 0.137) % 1
        x = (k * 97) % 1080
        y = 500 + ph * 800
        rr(c, x, y, 14, 8, 2, (P["gold"] if k % 2 else ACC)[:3] + (0.7,))
    fig(c, 540, GY, D.laugh(t), hero=False, s=SA * 1.1)
    items = [("سهر", 230, 600), ("تسوّق", 850, 600), ("نوم حتى الظهر", 540, 520)]
    for i, (s, x, y) in enumerate(items):
        tagbox(c, x, y, s, lt, 0.4 + 1.2 * i, bg=P["gold"], size=36)
    bubble(c, 640, 760, ["لماذا تصعّبها على نفسك؟"], lt, seg(1, 4.2), size=38, tail=-1)


def s_dre(c, lt, t):
    O.desk(c, 560, GY, 420)
    O.lamp(c, 420, GY - 400)
    fig(c, 640, GY, D.LAPTOP, hero=True, s=SA, flip=True)
    rr(c, 470, GY - 262, 120, 32, 4, rgb("#DCE8FF"))          # livre
    O.clock(c, 250, 700, "5:00", ring_t=t if lt < 2.5 else None)
    O.jar(c, 860, GY - 232, min(1.0, lt / 6.0) * 0.8)
    tagbox(c, 760, 640, "التصفيق: 0", lt, seg(1, 5.6), bg=P["prop2"], fg=rgb("#DCE8FF"), size=36)


def s_secret(c, lt, t):
    flip = 0.5 + 0.5 * math.cos(min(1.0, lt / 2.5) * math.pi * 2)
    for x, gold, w, h in ((GX, True, 250, 430), (HX, False, 170, 300)):
        c.save()
        c.translate(x, 0)
        c.scale(max(0.05, flip), 1)
        c.translate(-x, 0)
        O.door(c, x, GY, w, h, gold=gold, glow=0.6, t=t)
        c.restore()
    qmark(c, 545, 700, lt, seg(1, 2.0), t, size=170)


def corridor(c, wd, top, t, light=0.0):
    x0, x1 = 540 - wd / 2, 540 + wd / 2
    if light > 0:
        g_ = light
        rr(c, x0, top, wd, GY - top, 0, ACC[:3] + (0.10 * g_,))
    c.move_to(0, 380)
    c.line_to(x0, top)
    c.line_to(x0, GY)
    c.line_to(0, GY + 200)
    c.close_path()
    c.set_source_rgba(*rgb("#0B1222"))
    c.fill()
    c.move_to(1080, 380)
    c.line_to(x1, top)
    c.line_to(x1, GY)
    c.line_to(1080, GY + 200)
    c.close_path()
    c.fill()
    rr(c, 0, 300, 1080, top - 300, 0, rgb("#0A101E"))
    line(c, [(x0, top), (x0, GY)], 4, P["propline"])
    line(c, [(x1, top), (x1, GY)], 4, P["propline"])
    line(c, [(x0, top), (x1, top)], 4, P["propline"])


def s_narrow(c, lt, t):
    k = ease(lt / 5.0)
    corridor(c, 760 - 420 * k, 520 + 330 * k, t)
    fig(c, 540, GY, D.walk(t * 6, load=0.6), hero=False, s=SA * (1 - 0.12 * k))
    for i in range(int(1 + 9 * ease((lt - seg(1, 2.7)) / 2.0))):
        O.bill(c, 540 + (-1) ** i * (120 + 14 * i), GY - 50 - 26 * (i // 2), rot=0.2 * (-1) ** i, s=0.8)
    label(c, 540, 520, "السنة " + str(1 + int(6 * k)), lt, 0.2, size=30)


def s_wide(c, lt, t):
    k = ease(lt / 3.6)
    corridor(c, 340 + 900 * k, 850 - 650 * k, t, light=k)
    for i in range(18):
        x, y = (i * 173) % 1000 + 40, 420 + (i * 71) % 300
        circle(c, x, y, 3, rgb("#FFFFFF")[:3] + (0.8 * k,))
    fig(c, 540, GY, D.walk(t * 6), hero=True, s=SA)
    label(c, 540, GY + 50, "كريم", lt, 0.1, hero=True, size=30)


def s_backs(c, lt, t):
    k1 = ease((lt - 0.2) / 0.5)
    k2 = ease((lt - seg(2, 2.6)) / 0.5)
    O.door(c, GX, GY, 250, 430, gold=False, t=t)
    O.door(c, HX, GY, 170, 300, gold=False, t=t)
    if k1 > 0:
        tagbox(c, GX, GY - 230, "صعب لاحقًا", lt, 0.2, bg=O.RED, fg=rgb("#FFFFFF"), size=38)
        label(c, GX, GY + 50, "باب سامي", lt, 0.2, size=28)
    if k2 > 0:
        tagbox(c, HX, GY - 170, "سهل لاحقًا", lt, seg(2, 2.6), bg=ACC, size=38)
        label(c, HX, GY + 50, "باب كريم", lt, seg(2, 2.6), hero=True, size=28)


def s_end(c, lt, t):
    doors(c, t, glow=0.7)
    tagbox(c, GX, GY - 560, "سهل الآن", lt, 0.1, bg=P["gold"], size=36)
    tagbox(c, HX, GY - 400, "صعب الآن", lt, 0.1, bg=rgb("#DCE8FF"), fg=O.INKD, size=36)
    fig(c, 545, GY, D.STAND, hero=True, s=SA)
    label(c, 545, GY + 50, "أنت", lt, 0.3, hero=True, size=34)
    qmark(c, 545, 700, lt, seg(1, 2.3), t, size=170)


FN = {"hook": s_hook, "doors": s_doors, "choose": s_choose, "mike": s_mike, "dre": s_dre, "secret": s_secret,
      "narrow": s_narrow, "wide": s_wide, "backs": s_backs, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, GY)
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

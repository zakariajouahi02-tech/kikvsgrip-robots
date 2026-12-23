"""Prototype البابان court : grosse tête adulte (bonhommes5), portes numérotées 1 et 2, vote en commentaire, fin « تابعنا »."""
import math

import adulte as D
from adulte import tagbox, qmark, ease, line, rr, circle, ell, rgb, P, ACC, text
import objets_nuit as O
import bonhommes5 as B
from scenes_portesar import corridor

SEG = []
GY = 1300
SA = 0.8
GX, HX = 290, 800
SAMI = (rgb("#C9772E"), rgb("#9E5A1F"))       # veste orange : celui qui choisit le facile


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid == "narrow":
        return D.bg_room(GY, window=False)
    return D.bg_outdoor(GY, moon=(900, 560) if sid != "wide" else (540, 520))


def sami(c, x, p, mood="content", flip=False, s=SA):
    B.grossetete_adulte(c, x, GY, p, s=s, flip=flip, mood=mood, veste_col=SAMI)


def karim(c, x, p, mood="neutre", flip=False, s=SA):
    B.grossetete_adulte(c, x, GY, p, s=s, flip=flip, mood=mood)


def num(c, x, y, n, lt, d=0.0):
    k = ease((lt - d) / 0.3)
    if k <= 0:
        return
    circle(c, x, y, 46 * k + 6, rgb("#0E1220"))
    circle(c, x, y, 46 * k, P["gold"] if n == 1 else ACC)
    text(c, str(n), x, y + 2, 56 * k, rgb("#0E1220") if n == 1 else rgb("#FFFFFF"))


def doors(c, t, lt, gopen=0.0, hopen=0.0, nums=True):
    O.door(c, GX, GY, 250, 430, gold=True, open_k=gopen, glow=1.0, t=t)
    for k in range(3):
        O.note(c, GX - 60 + 60 * k, GY - 460, t, k)
    O.door(c, HX, GY, 170, 300, gold=False, open_k=hopen, t=t)
    if nums:
        num(c, GX, GY - 500, 1, lt)
        num(c, HX, GY - 360, 2, lt, 0.15)


def s_hook(c, lt, t):
    doors(c, t, lt)
    sami(c, 470, D.STAND, "content")
    karim(c, 640, D.STAND, "inquiet", flip=True)
    qmark(c, 555, 660, lt, seg(1, 2.3), t, size=150)


def s_doors(c, lt, t):
    doors(c, t, lt)
    tagbox(c, GX, GY - 600, "سهل الآن", lt, 0.2, bg=P["gold"], size=40)
    tagbox(c, HX, GY - 460, "صعب الآن", lt, seg(1, 3.0), bg=rgb("#DCE8FF"), fg=O.INKD, size=40)


def s_choose(c, lt, t):
    k = ease(lt / 1.6)
    doors(c, t, lt, gopen=0.6 * k, hopen=0.5 * ease((lt - seg(1, 2.0)) / 1.4))
    if lt < 1.5:
        sami(c, 470 - 150 * k, D.walk(t * 10), "content", flip=True)
    kp = ease((lt - seg(1, 2.0)) / 0.5)
    karim(c, HX - 170 + 30 * kp, D.WALL if kp > 0 else D.STAND, "inquiet" if kp > 0 else "neutre")


def s_narrow(c, lt, t):
    k = ease(lt / 2.6)
    corridor(c, 760 - 420 * k, 520 + 300 * k, t)
    sami(c, 540, D.walk(t * 6, load=0.6), "inquiet", s=SA * (1 - 0.15 * k))
    for i in range(int(1 + 8 * k)):
        O.bill(c, 540 + (-1) ** i * (130 + 14 * i), GY - 50 - 26 * (i // 2), rot=0.2 * (-1) ** i, s=0.8)
    num(c, 540, 470, 1, lt)


def s_wide(c, lt, t):
    k = ease(lt / 3.6)
    corridor(c, 340 + 900 * k, 820 - 620 * k, t, light=k)
    for i in range(18):
        circle(c, (i * 173) % 1000 + 40, 420 + (i * 71) % 300, 3, rgb("#FFFFFF")[:3] + (0.8 * k,))
    karim(c, 540, D.walk(t * 6) if lt < 2.4 else D.ARMSUP, "content" if lt > 2.0 else "neutre")
    num(c, 540, 470, 2, lt)


def s_backs(c, lt, t):
    O.door(c, GX, GY, 250, 430, gold=False, t=t)
    O.door(c, HX, GY, 170, 300, gold=False, t=t)
    num(c, GX, GY - 500, 1, lt)
    num(c, HX, GY - 360, 2, lt)
    tagbox(c, GX, GY - 230, "صعب لاحقًا", lt, 0.2, bg=O.RED, fg=rgb("#FFFFFF"), size=38)
    tagbox(c, HX, GY - 170, "سهل لاحقًا", lt, seg(1, 2.6), bg=ACC, size=38)


def s_end(c, lt, t):
    doors(c, t, lt)
    karim(c, 545, D.STAND, "inquiet")
    qmark(c, 545, 640, lt, 0.2, t, size=150)


def s_comment(c, lt, t):
    doors(c, t, 99)
    karim(c, 545, D.STAND, "content")
    # bulle de commentaire avec 1 / 2 qui s'alterne
    k = ease(lt / 0.4)
    rr(c, 300, 560, 480, 150, 34, rgb("#0E1220"))
    rr(c, 306, 566, 468, 138, 30, rgb("#F4F6FB")[:3] + (k,))
    c.move_to(560, 700); c.line_to(560, 760); c.line_to(610, 704); c.close_path()
    c.set_source_rgba(*rgb("#F4F6FB")[:3], k); c.fill()
    n = 1 if (lt * 1.6) % 2 < 1 else 2
    text(c, f"اخترت {n}", 540, 636, 58, (P["gold"] if n == 1 else ACC)[:3] + (k,))


def s_cta(c, lt, t):
    karim(c, 540, D.REACH, "content")
    k = ease((lt - 0.2) / 0.4)
    press = 0.92 if 0.9 < lt < 1.15 else 1.0
    done = lt > 1.15
    w, h = 420 * press, 120 * press
    x0, y0 = 540 - w / 2, 600 - h / 2
    rr(c, x0 - 6, y0 - 6, w + 12, h + 12, 66, rgb("#0E1220")[:3] + (k,))
    rr(c, x0, y0, w, h, 60, (rgb("#4ADE80") if done else ACC)[:3] + (k,))
    text(c, "تمت المتابعة" if done else "متابعة +", 540, 602, 54, rgb("#FFFFFF")[:3] + (k,))
    if 0.7 < lt < 1.4:                              # main qui appuie
        hy = 700 - 60 * ease((lt - 0.7) / 0.25)
        circle(c, 640, hy, 30, rgb("#E8C4A6")); circle(c, 640, hy, 30, (0, 0, 0, 0))
    text(c, "فضلًا وليس أمرًا", 540, 720, 44, P["label"][:3] + (k,))


FN = {"hook": s_hook, "doors": s_doors, "choose": s_choose, "narrow": s_narrow, "wide": s_wide, "backs": s_backs,
      "end": s_end, "comment": s_comment, "cta": s_cta}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

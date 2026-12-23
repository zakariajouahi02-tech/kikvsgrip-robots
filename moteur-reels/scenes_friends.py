"""« 500 Friends, Nobody to Call » : 500 amis en ligne, personne a appeler a 2 h du matin. Bleu nuit, bonhommes adultes."""
import math

import numpy as np

import adulte as D
from adulte import fig as _fig, label, tagbox, bubble, qmark, ease, line, rr, circle, rgb, P, ACC

SEG = []
GY = 1250
SA, SB = 0.82, 0.64
GOLD = P["gold"]
RED = rgb("#E5484D")
GREY = rgb("#8E9BB8")
FMT_LIKES = "{} LIKES"
NAMES = ["Alex", "Jordan", "Mike T.", "Sam", "Chris", "Taylor", "Ryan", "Jess", "Kevin", "Ashley", "Brandon", "Nate",
         "Tyler", "Megan", "Josh", "Kyle", "Lauren", "Derek"]


def fig(*a, **k):
    k.setdefault("mature", True)
    return _fig(*a, **k)


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("night", "twist", "truth"):
        return D.bg_outdoor(GY, moon=(880, 560))
    return D.bg_outdoor(GY, moon=(900, 600))


def phone(c, h, big=1.0, lit=1.0):
    px, py = h["hand2"]
    rr(c, px - 16 * big, py - 30 * big, 32 * big, 54 * big, 6 * big, rgb("#0B0E16"))
    rr(c, px - 12 * big, py - 26 * big, 24 * big, 42 * big, 4 * big, ACC[:3] + (0.9 * lit,))


def car(c, x, y, s=1.0, haz=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rr(c, -170, -95, 340, 70, 22, rgb("#26324F"))
    c.move_to(-95, -95)
    c.line_to(-55, -150)
    c.line_to(70, -150)
    c.line_to(110, -95)
    c.close_path()
    c.set_source_rgba(*rgb("#26324F"))
    c.fill()
    rr(c, -45, -140, 50, 38, 6, rgb("#0E1626"))
    rr(c, 15, -140, 55, 38, 6, rgb("#0E1626"))
    for wx in (-100, 100):
        circle(c, wx, -22, 32, rgb("#05070C"))
        circle(c, wx, -22, 13, GREY)
    if haz > 0:
        for hx in (-165, 165):
            circle(c, hx, -70, 30, (1.0, 0.62, 0.15, 0.25 * haz))
            circle(c, hx, -70, 11, (1.0, 0.7, 0.2, haz))
    c.restore()


def counter(c, x, y, s, lt, delay=0.0, bg=None, size=44):
    tagbox(c, x, y, s, lt, delay, bg=bg or GOLD, fg=rgb("#0B0E16"), size=size)


def crowd(c, alpha, t, n=9, y=GY):
    rs = np.random.RandomState(3)
    for i in range(n):
        x = 90 + i * 112 + rs.uniform(-20, 20)
        if 400 < x < 680:
            continue
        fig(c, x, y, D.pose(h2=(0.8, -4.6)), s=0.5, flip=x > 540, alpha=alpha, glow=False)


def s_hook(c, lt, t):
    t1 = seg(1, 2.4)
    fade = 1 - ease((lt - t1) / 0.8)
    if fade > 0:
        crowd(c, 0.55 * fade, t)
    h = fig(c, 540, GY, D.PHONE, hero=True, s=SA)
    phone(c, h, 1.2)
    counter(c, 540, 575, "500 FRIENDS", lt, 0.15, size=52)
    if lt > t1:
        tagbox(c, 540, 665, "NOBODY TO CALL?", lt, t1, bg=RED, size=40)


def s_party(c, lt, t):
    rs = np.random.RandomState(9)
    cols = [ACC, GOLD, rgb("#E5484D"), rgb("#2FD4C8")]
    for i in range(14):
        x, y = rs.uniform(80, 1000), rs.uniform(560, 1000)
        p = 0.5 + 0.5 * math.sin(t * 4 + i)
        circle(c, x, y, 14 + 10 * p, cols[i % 4][:3] + (0.25 + 0.3 * p,))
    for i, x in enumerate((200, 360, 720, 880)):
        bob = 18 * abs(math.sin(t * 5 + i))
        fig(c, x, GY - bob, D.ARMSUP, s=SB, flip=x > 540)
    h = fig(c, 540, GY - 14 * abs(math.sin(t * 5)), D.pose(h2=(0.6, -7.0), h1=(-0.6, -6.6), eb=1), hero=True, s=SA)
    flash = max(0.0, 1 - ((lt * 1.6) % 1.0) * 4)
    circle(c, h["hand2"][0], h["hand2"][1] - 20, 60 * flash, (1, 1, 1, 0.5 * flash))
    n = int(48 + 290 * min(1.0, lt / 3.0))
    counter(c, 540, 585, FMT_LIKES.format(n), lt, seg(1, 1.6), size=46)


def s_popular(c, lt, t):
    h = fig(c, 540, GY, D.PHONE, hero=True, s=SA)
    phone(c, h, 1.2)
    k = ease(lt / 0.5)
    rr(c, 300, 500, 480, 200, 28, rgb("#16203A"))
    D.text(c, "MOST POPULAR", 540, 545, 34, P["label"], spacing=6)
    D.text(c, "#1", 540, 635, 90 * (0.8 + 0.2 * k), GOLD)
    for i, x in enumerate((250, 830)):
        circle(c, x, 600, 30 + 6 * math.sin(t * 3 + i), GOLD[:3] + (0.35,))
    counter(c, 830, 880, "500 FRIENDS", lt, 0.3, size=40)


def s_night(c, lt, t):
    haz = 0.5 + 0.5 * math.sin(t * 7)
    line(c, [(0, GY + 2), (1080, GY + 2)], 6, rgb("#3A4A70"))
    for i in range(6):
        x = (i * 220 - t * 40) % 1300 - 110
        line(c, [(x, GY + 60), (x + 110, GY + 60)], 8, rgb("#C9CFDA")[:3] + (0.5,))
    car(c, 680, GY, 1.45, haz)
    fig(c, 300, GY, D.SAD, hero=True, s=SA)
    counter(c, 540, 650, "2:00 AM", lt, 0.2, bg=rgb("#DCE8FF"), size=54)


def s_scroll(c, lt, t):
    t1 = seg(1, 2.3)
    h = fig(c, 230, GY, D.PHONE, hero=True, s=SA)
    phone(c, h, 1.2)
    x0, y0, w, hh = 420, 560, 420, 640
    rr(c, x0 - 14, y0 - 14, w + 28, hh + 28, 40, rgb("#0B0E16"))
    rr(c, x0, y0, w, hh, 30, rgb("#16203A"))
    c.save()
    c.rectangle(x0, y0 + 10, w, hh - 20)
    c.clip()
    off = (lt * 320) % (len(NAMES) * 70)
    for i in range(len(NAMES) * 2):
        y = y0 + 40 + i * 70 - off
        if y < y0 - 40 or y > y0 + hh + 40:
            continue
        circle(c, x0 + 50, y, 22, GREY[:3] + (0.8,))
        D.text(c, NAMES[i % len(NAMES)], x0 + 90, y, 32, rgb("#DCE8FF"), anchor="l")
    c.restore()
    counter(c, 630, 1290, "500 NAMES", lt, 0.1, bg=rgb("#DCE8FF"), size=34)
    if lt > t1:
        tagbox(c, 630, 1370, "0 CALLS", lt, t1, bg=RED, size=40)


def s_twist(c, lt, t):
    car(c, 540, GY, 1.3, 0.0)
    p = 0.5 + 0.5 * math.sin(t * 4)
    circle(c, 540, GY - 120, 260 + 20 * p, ACC[:3] + (0.08,))
    qmark(c, 540, 760, lt, 0.4, t, size=230)


def s_reveal(c, lt, t):
    t1 = seg(1, 2.6)
    for r in range(3):
        for i in range(7):
            x, y = 150 + i * 130, 640 + r * 190
            k = ease((lt - t1 - 0.06 * (r * 7 + i)) / 0.4)
            a = 0.9 * (1 - k) + 0.08
            circle(c, x, y, 34, GREY[:3] + (a,))
            rr(c, x - 30, y + 40, 60, 70, 24, GREY[:3] + (a,))
            if k < 0.5:
                tagbox(c, x + 36, y - 30, "LIKE", lt, 0.05 * (r * 7 + i), bg=ACC, size=18)
    if lt > t1:
        tagbox(c, 540, 1270, "NOBODY SHOWED UP", lt, t1 + 0.6, bg=RED, size=40)


def s_oldfriend(c, lt, t):
    t1 = seg(1, 3.6)
    h = fig(c, 300, GY, D.PHONE, hero=True, s=SA)
    phone(c, h, 1.2)
    rr(c, 430, 600, 560, 120, 30, rgb("#16203A"))
    circle(c, 500, 660, 34, GOLD)
    D.text(c, "OLD FRIEND", 720, 660, 40, rgb("#DCE8FF"))
    if lt > t1 - 0.6:
        k = ease((lt - t1 + 0.6) / 0.5)
        g = fig(c, 820, GY, D.PHONE, s=SA * 0.95, head=rgb("#F2C14E"), alpha=k)
        for i in range(3):
            r = 40 + ((lt * 90 + i * 40) % 120)
            c.new_path()
            c.arc(g["head"][0], g["head"][1], r, -0.9, 0.9)
            c.set_source_rgba(*GOLD[:3], max(0.0, 0.7 - r / 180) * k)
            c.set_line_width(5)
            c.stroke()
    if lt > t1:
        tagbox(c, 560, 900, "FIRST RING", lt, t1, bg=GOLD, fg=rgb("#0B0E16"), size=42)


def s_truth(c, lt, t):
    t1 = seg(1, 1.6)
    car(c, 760, GY, 1.0, 0.5 + 0.5 * math.sin(t * 7))
    fig(c, 300, GY, D.STAND, hero=True, s=SA)
    k = ease((lt - 0.3) / 1.4)
    fig(c, 1150 - 700 * k if k < 1 else 450, GY, D.walk(t * 6) if k < 1 else D.STAND, s=SA * 0.95,
        head=rgb("#F2C14E"), flip=True)
    counter(c, 540, 560, "500", lt, 0.1, bg=GREY, size=44)
    if lt > t1:
        tagbox(c, 540, 650, "1 WHO ANSWERS", lt, t1, bg=GOLD, fg=rgb("#0B0E16"), size=44)


def s_end(c, lt, t):
    h = fig(c, 420, GY, D.PHONE, hero=True, s=SA)
    phone(c, h, 1.2)
    counter(c, 420, 680, "2:00 AM", lt, 0.1, bg=rgb("#DCE8FF"), size=44)
    qmark(c, 800, 800, lt, 0.4, t, size=210)


FN = {"hook": s_hook, "party": s_party, "popular": s_popular, "night": s_night, "scroll": s_scroll,
      "twist": s_twist, "reveal": s_reveal, "oldfriend": s_oldfriend, "truth": s_truth, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

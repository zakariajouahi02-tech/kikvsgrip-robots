"""رزق الطير : un homme ne dort pas à cause du lendemain, l'oiseau part le ventre vide et revient rassasié.
Hadith (Tirmidhi 2344, Ibn Majah 4164) affiché en Amiri, sans voix."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, ell, rgb, P, ACC, text
import objets_nuit as O

SEG = []
GY = 1300
SA = 0.62
WX, WY = 760, 760            # fenêtre
TX = 250                     # arbre
NX, NY = 360, 790            # nid
HEADH = D.pose(hip=(0, -1.85), neck=(0.35, -4.2), hd=(0.25, 0.3), f1=(0.75, 0), f2=(0.95, 0),
               h1=(0.45, -4.75), h2=(0.85, -4.65), eb=1)
H1 = "لَوْ أَنَّكُمْ تَتَوَكَّلُونَ عَلَى اللَّهِ حَقَّ تَوَكُّلِهِ،"
H2 = "لَرَزَقَكُمْ كَمَا يَرْزُقُ الطَّيْرَ،"
H3 = "تَغْدُو خِمَاصًا، وَتَرُوحُ بِطَانًا"
REF = "رواه الترمذي (2344) وابن ماجه (4164)"


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("hook", "worry", "end"):
        return D.bg_room(GY, window=False)
    if sid == "hadith":
        return D.bg_outdoor(GY, moon=None)
    return D.bg_outdoor(GY, moon=None if sid in ("dawn", "fly", "meaning") else (880, 600))


def sky_tint(c, col, a):
    g_ = c.get_source()
    rr(c, 0, 0, 1080, GY, 0, col[:3] + (a,))


def sun(c, x, y, r, col, a):
    import cairocffi as cairo
    g_ = cairo.RadialGradient(x, y, r * 0.2, x, y, r * 5)
    g_.add_color_stop_rgba(0, *col[:3], a)
    g_.add_color_stop_rgba(0.25, *col[:3], a * 0.45)
    g_.add_color_stop_rgba(1, *col[:3], 0)
    c.set_source(g_)
    c.rectangle(0, 0, 1080, GY)
    c.fill()


def bed(c):
    rr(c, 80, GY - 190, 420, 70, 18, rgb("#DCE8FF")[:3] + (0.85,))
    rr(c, 80, GY - 130, 420, 60, 8, P["prop"])
    rr(c, 60, GY - 320, 30, 320, 8, P["prop2"])


def s_hook(c, lt, t):
    bed(c)
    O.window(c, WX, WY)
    O.bird(c, WX - 40, WY + 150, 0.75, t, sleep=True)
    for i in range(3):
        ph = (t * 0.7 + i / 3) % 1
        label(c, WX + 10 + 30 * ph + 10 * i, WY + 90 - 70 * ph, "z", 99, 0, col=P["label"][:3] + (1 - ph,),
              size=20 + 8 * i)
    fig(c, 330, GY, D.SITSAD, hero=True, s=SA)
    qmark(c, 540, 700, lt, seg(1, 1.9) + 1.2, t, size=170)


def s_worry(c, lt, t):
    rr(c, 380, GY - 250, 520, 26, 6, P["prop2"])
    for xx in (400, 860):
        rr(c, xx, GY - 225, 20, 225, 4, P["prop"])
    for i in range(3):
        O.bill(c, 520 + 120 * i, GY - 290, rot=0.12 * (i - 1), s=0.7, txt="فاتورة")
    fig(c, 300, GY, HEADH, hero=True, s=SA)
    items = [("الإيجار", 360, 640), ("الفواتير", 720, 640), ("الغد", 540, 540)]
    for i, (s, x, y) in enumerate(items):
        tagbox(c, x, y, s, lt, seg(1, 2.0) + 0.75 * i, bg=O.RED if i < 2 else rgb("#DCE8FF"),
               fg=rgb("#FFFFFF") if i < 2 else O.INKD, size=36)
    qmark(c, 700, 820, lt, seg(2, 4.5), t, size=150)


def s_dawn(c, lt, t):
    sun(c, 860, GY, 90, P["gold"], 0.35 * ease(lt / 2))
    O.tree(c, TX, GY)
    O.nest(c, NX, NY)
    k = ease((lt - 0.6) / 1.6)
    bx, by = NX + 380 * k, NY - 40 - 160 * math.sin(math.pi * min(1, k) * 0.8)
    O.bird(c, bx, by, 0.95, t, fly=k > 0.05)
    tagbox(c, 740, 790, "فارغ", lt, seg(1, 2.5), bg=rgb("#DCE8FF"), fg=O.INKD, size=36)


def s_fly(c, lt, t):
    sun(c, 860, GY - 150, 80, P["gold"], 0.25)
    items = [("لا مخزن", 250, 560), ("لا راتب", 540, 560), ("لا خطة", 830, 560)]
    for i, (s, x, y) in enumerate(items):
        tagbox(c, x, y, s, lt, 0.3 + 0.8 * i, bg=P["prop2"], fg=rgb("#DCE8FF"), size=32)
    tg = seg(2, 5.5)
    if lt < tg:
        x = 540 + 360 * math.sin(t * 1.3)
        O.bird(c, x, 820 + 60 * math.sin(t * 2.6), 0.95, t, fly=True, flip=math.cos(t * 1.3) < 0)
    else:
        for i in range(14):
            circle(c, 380 + 25 * i + 8 * math.sin(i * 3), GY - 6, 5, P["gold"])
        bob = abs(math.sin((lt - tg) * 7)) * 16
        O.bird(c, 560, GY - 50 + bob, 1.0, t)
        tagbox(c, 560, 1000, "سعى", lt, tg + 0.3, bg=ACC, size=44)


def s_dusk(c, lt, t):
    sun(c, 900, GY, 110, rgb("#E58A3A"), 0.5)
    O.tree(c, TX, GY)
    O.nest(c, NX, NY)
    k = ease(lt / 1.8)
    bx, by = 900 - (900 - NX) * k, NY - 40 - 140 * math.sin(math.pi * k)
    O.bird(c, bx, by, 0.95, t, fly=k < 0.98, fat=1.0, flip=True)
    tagbox(c, NX + 60, 620, "شبعان", lt, seg(1, 2.5), bg=P["gold"], size=42)


def s_hadith(c, lt, t):
    line(c, [(560, GY - 120), (1080, GY - 150)], 16, P["prop"])
    O.nest(c, 820, GY - 150, 0.9)
    O.bird(c, 820, GY - 200, 0.8, t, sleep=True, fat=1.0, glow=0.6)
    rr(c, 60, 520, 960, 520, 30, (0.02, 0.03, 0.07, 0.72))
    for i, (s, y, d) in enumerate(((H1, 640, 0.4), (H2, 770, 1.6), (H3, 900, 2.8))):
        k = ease((lt - d) / 0.6)
        if k > 0:
            O.amiri(c, s, 540, y - 10 * (1 - k), 64, rgb("#F4F6FB")[:3] + (k,) if i < 2 else P["gold"][:3] + (k,))
    k = ease((lt - 4.0) / 0.6)
    if k > 0:
        text(c, REF, 540, 1000, 28, P["label"][:3] + (k,))


def s_meaning(c, lt, t):
    sun(c, 860, GY, 90, P["gold"], 0.3)
    fig(c, 540, GY, D.walk(t * 6), hero=True, s=SA)
    a = t * 1.6
    O.bird(c, 540 + 300 * math.cos(a), 660 + 80 * math.sin(a), 0.8, t, fly=True, flip=math.sin(a) > 0)
    k = ease((lt - seg(1, 2.7)) / 0.6)
    if k > 0:
        p_ = 0.5 + 0.5 * math.sin(t * 3)
        circle(c, 552, GY - 280, 70 + 10 * p_, ACC[:3] + (0.18 * k,))
        O.heart(c, 552, GY - 285, 0.8, ACC[:3] + (k,))
    tagbox(c, 300, 820, "تسعى", lt, seg(1, 2.7) + 0.6, bg=rgb("#DCE8FF"), fg=O.INKD, size=36)
    tagbox(c, 790, 820, "قلبك مطمئن", lt, seg(1, 2.7) + 1.8, bg=ACC, size=36)


def s_end(c, lt, t):
    O.window(c, WX, WY)
    O.bird(c, WX - 40, WY + 150, 0.75, t, sleep=True)
    fig(c, 420, GY, D.STAND, hero=True, s=SA)
    qmark(c, 420, 700, lt, 0.4, t, size=160)


FN = {"hook": s_hook, "worry": s_worry, "dawn": s_dawn, "fly": s_fly, "dusk": s_dusk, "hadith": s_hadith,
      "meaning": s_meaning, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, GY)
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

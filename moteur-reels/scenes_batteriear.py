"""البطارية (Who Gets Your 100%) en style nuit شفرة العقل. Tarek (tête bleue) donne tout au travail, rentre à 2 %."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, ell, rgb, P, ACC, text
import objets_nuit as O

SEG = []
GY = 1300
SA = 0.62
KID = 0.40


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid in ("hook", "work"):
        return D.bg_room(GY, window=False)
    if sid in ("home", "score", "nights", "reveal", "drawing"):
        return D.bg_room(GY, window=sid == "home")
    return D.bg_outdoor(GY, moon=(880, 600) if sid != "meet" else (200, 620))


def office(c):
    for x in (180, 900):
        rr(c, x - 90, 560, 180, 230, 8, P["prop"])
        rr(c, x - 78, 572, 156, 206, 6, P["wall2"])
        line(c, [(x, 572), (x, 778)], 5, P["propline"])
    O.desk(c, 540, GY, 520)


def s_hook(c, lt, t):
    office(c)
    for i, x in enumerate((250, 830)):
        fig(c, x, GY, D.laugh(t + i), hero=False, s=SA * 0.95, flip=x > 540)
    fig(c, 540, GY, D.ARMSUP, hero=True, s=SA)
    k = ease((lt - seg(1, 2.0)) / 0.5)
    if k > 0:
        O.paper(c, 540, 650 + 40 * (1 - k), 300, 220, rot=-0.06)
        text(c, "؟", 540, 650, 120, ACC[:3] + (k,))


def s_meet(c, lt, t):
    rr(c, 120, GY - 420, 220, 420, 8, P["prop"])          # porte de maison
    rr(c, 140, GY - 400, 180, 400, 6, P["gold"][:3] + (0.35,))
    fig(c, 460 + 60 * ease(lt / 2), GY, D.walk(t * 8), hero=True, s=SA)
    label(c, 480, GY + 50, "طارق", lt, 0.1, hero=True, size=32)
    O.battery(c, 800, 760, 1.0, w=210, h=96)


def s_work(c, lt, t):
    office(c)
    fig(c, 540, GY, D.laugh(t), hero=True, s=SA)
    for i, x in enumerate((220, 860)):
        fig(c, x, GY, D.STAND, hero=False, s=SA * 0.95, flip=x > 540)
    items = [("صبور", 240, 640), ("يضحك", 840, 640), ("يحلّ مشاكل الكل", 540, 560)]
    for i, (s, x, y) in enumerate(items):
        tagbox(c, x, y, s, lt, seg(i, 0.1 + 1.5 * i) + 0.2, size=34)
    lvl = 1.0 - 0.4 * ease(lt / 5.0)
    O.battery(c, 540, 470 + 280, lvl, w=170, h=78)


def s_friends(c, lt, t):
    rr(c, 230, GY - 260, 620, 30, 6, P["prop2"])
    for xx in (260, 820):
        rr(c, xx, GY - 230, 20, 230, 4, P["prop"])
    O.cup(c, 420, GY - 260, 0.8, steam_t=t)
    O.cup(c, 660, GY - 260, 0.8, steam_t=t + 0.5, paper=False)
    fig(c, 540, GY, D.SAD, hero=True, s=SA)
    for x in (200, 880):
        fig(c, x, GY, D.laugh(t + x), hero=False, s=SA * 0.95, flip=x > 540)
    bubble(c, 260, 720, ["مباراة أخيرة!"], lt, seg(1, 2.5), size=36, tail=1)
    lvl = 0.6 - 0.48 * ease(lt / 5.5)
    O.battery(c, 800, 600, lvl, w=170, h=78)


def s_home(c, lt, t):
    O.couch(c, 820, GY)
    fig(c, 420, GY, D.SAD, hero=True, s=SA)
    O.battery(c, 420, 640, 0.02, w=150, h=70, blink_t=t)
    k = ease((lt - seg(1, 2.2)) / 0.5)
    if k > 0:
        fig(c, 720, GY, D.REACH, hero=False, s=KID, flip=True)
        circle(c, 640, GY - 30, 30, ACC)
        bubble(c, 740, 900, ["نلعب؟"], lt, seg(1, 2.2), size=34, tail=-1)
    bubble(c, 330, 760, ["ليس الليلة يا بطل."], lt, seg(2, 3.8), size=34, tail=1)


def s_score(c, lt, t):
    fig(c, 300, GY, D.SAD, hero=False, s=KID)
    rr(c, 480, 600, 480, 300, 10, P["wall2"])
    n = int(1 + 11 * ease(lt / 3.4))
    for i in range(n):
        grp, k = divmod(i, 5)
        x0 = 520 + grp * 140
        if k < 4:
            O.crayon_line(c, [(x0 + 22 * k, 650), (x0 + 22 * k, 760)], rgb("#DCE8FF"), 7)
        else:
            O.crayon_line(c, [(x0 - 10, 740), (x0 + 80, 670)], O.RED, 7)
    label(c, 720, 840, "ليس الليلة", lt, 0.4, size=30)


def s_nights(c, lt, t):
    days = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء"]
    for i, d in enumerate(days):
        x = 940 - i * 200
        rr(c, x - 85, 540, 170, 170, 14, P["prop2"])
        text(c, d, x, 580, 28, rgb("#DCE8FF"))
        k = ease((lt - 0.3 - 0.8 * i) / 0.3)
        if k > 0:
            text(c, "✕", x, 650, 70, O.RED[:3] + (k,))
    fig(c, 540, GY, D.SAD, hero=False, s=KID)
    fig(c, 820, GY, D.PHONE, hero=True, s=SA, flip=True)
    O.phone(c, 770, GY - 260, 0.7)
    bubble(c, 820, 870, ["ربما غدًا..."], lt, seg(1, 2.0), size=34, tail=1)


def s_drawing(c, lt, t):
    fig(c, 260, GY, D.REACH, hero=False, s=SA, dress=True)
    label(c, 260, GY + 50, "المعلّمة", lt, 0.1, size=28)
    k = ease((lt - 0.4) / 0.8)
    O.paper(c, 400 + 240 * k, 820 - 80 * k, 200 + 220 * k, 150 + 170 * k, rot=-0.05 * (1 - k))
    if lt > seg(1, 3.2) - 0.1:
        text(c, "عائلتي", 640, 680, 64, O.INKD)
        O.crayon_line(c, [(540, 720), (740, 720)], ACC, 6)


def s_reveal(c, lt, t):
    O.paper(c, 540, 860, 900, 640)
    text(c, "عائلتي", 540, 600, 56, O.INKD)
    O.kid_person(c, 250, 1080, 1.0, rgb("#E0457B"), dress=True)
    k2 = ease((lt - 1.0) / 0.4)
    if k2 > 0:
        O.kid_cat(c, 470, 1080, 0.8 * k2 + 0.01, rgb("#E89B2C"))
    k3 = ease((lt - seg(1, 2.6)) / 0.5)
    if k3 > 0:
        cx, cy = 790, 1090
        O.crayon_line(c, [(cx - 150, cy), (cx + 150, cy), (cx + 150, cy - 70), (cx - 150, cy - 70), (cx - 150, cy)],
                      rgb("#5B6B8C"), 7)
        O.crayon_line(c, [(cx - 110, cy - 90), (cx + 80, cy - 90)], rgb("#2A3350"), 9)
        c.set_line_width(7)
        c.set_source_rgba(*rgb("#2A3350"))
        c.arc(cx - 130, cy - 110, 32, 0, 2 * math.pi)
        c.stroke()
        rr(c, cx + 60, cy - 150, 34, 56, 6, ACC)
        for i in range(3):
            label(c, cx - 110 + 26 * i, cy - 170 - 30 * i, "z", 99, 0, col=rgb("#2A3350"), size=24 + 6 * i)
        label(c, cx, cy + 60, "بابا", lt, seg(1, 2.6) + 0.3, col=O.INKD, size=30)


def s_end(c, lt, t):
    fig(c, 540, GY, D.SAD, hero=True, s=SA)
    O.battery(c, 300, 760, 0.98, w=190, h=88, show_pct=False)
    label(c, 300, 860, "العمل", lt, 0.3, size=30)
    O.battery(c, 780, 760, 0.02, w=190, h=88, show_pct=False, blink_t=t)
    label(c, 780, 860, "البيت", lt, 0.6, hero=True, size=30)
    qmark(c, 540, 600, lt, seg(1, 3.5), t, size=160)


FN = {"hook": s_hook, "meet": s_meet, "work": s_work, "friends": s_friends, "home": s_home, "score": s_score,
      "nights": s_nights, "drawing": s_drawing, "reveal": s_reveal, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, GY)
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

"""Le rat dans la jarre de riz, style bleu nuit, textes arabes."""
import math

import numpy as np

import adulte as D
from adulte import fig, label, tagbox, qmark, ease, line, ell, rr, circle, text, rgb, P, ACC

SEG = []
GY = 1300
JX, JW, JTOP, JBOT = 540, 560, 680, 1300
RICE = rgb("#EDE6D2")
RICE2 = rgb("#D9D0B6")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    if sid == "cta":
        return D.bg_outdoor(GY, moon=(180, 760))
    return D.bg_room(GY, window=False)


def top(level):
    return JBOT - 14 - level * 560


def rice(c, level):
    if level <= 0.005:
        return
    y = top(level)
    c.save()
    rr(c, JX - JW / 2 + 12, JTOP, JW - 24, JBOT - JTOP - 8, 40)
    c.clip()
    c.rectangle(JX - JW / 2, y, JW, JBOT - y)
    c.set_source_rgba(*RICE2)
    c.fill()
    ell(c, JX, y, JW / 2 - 12, 20, RICE)
    rs = np.random.RandomState(4)
    for _ in range(int(90 * level) + 6):
        ell(c, rs.uniform(JX - JW / 2 + 30, JX + JW / 2 - 30), rs.uniform(y + 14, JBOT - 16), 9, 4,
            RICE[:3] + (0.9,), rs.uniform(0, 3))
    c.restore()


def glass(c, lab=None, lt=99, delay=0.0):
    x0, x1 = JX - JW / 2, JX + JW / 2
    rr(c, x0, JTOP, JW, JBOT - JTOP, 46, (0.55, 0.75, 1.0, 0.07))
    c.set_line_width(7)
    c.set_line_cap(1)
    c.set_source_rgba(*P["propline"])
    c.move_to(x0, JTOP)
    c.line_to(x0, JBOT - 46)
    c.curve_to(x0, JBOT, x0, JBOT, x0 + 46, JBOT)
    c.line_to(x1 - 46, JBOT)
    c.curve_to(x1, JBOT, x1, JBOT, x1, JBOT - 46)
    c.line_to(x1, JTOP)
    c.stroke()
    for xx in (x0, x1):
        rr(c, xx - 14, JTOP - 16, 28, 22, 10, P["propline"])
    line(c, [(x0 + 34, JTOP + 60), (x0 + 34, JBOT - 140)], 8, (1, 1, 1, 0.16))
    if lab:
        tagbox(c, JX, JBOT + 70, lab, lt, delay, size=44)


def rat(c, x, y, s=1.0, fat=1.0, mode="sit", t=0.0, flip=False):
    f = -1 if flip else 1
    rim = ACC
    bw, bh = 92 * s * fat, 58 * s * (0.75 if mode == "weak" else 1)
    by = y - bh
    # queue
    c.set_line_cap(1)
    c.set_line_width(9 * s)
    c.set_source_rgba(*P["body"])
    c.move_to(x - f * bw * 0.9, by + 10)
    c.curve_to(x - f * (bw + 60 * s), by + 30 * s, x - f * (bw + 70 * s), by - 50 * s, x - f * (bw + 120 * s),
               by - 30 * s + 8 * math.sin(t * 4))
    c.set_source_rgba(*rim)
    c.set_line_width(13 * s)
    c.stroke_preserve()
    c.set_source_rgba(*P["body"])
    c.set_line_width(8 * s)
    c.stroke()
    for dx in (-0.45, 0.4):
        ell(c, x + f * bw * dx, y - 6 * s, 24 * s, 10 * s, P["body"])
    ell(c, x, by, bw + 3, bh + 3, rim)
    ell(c, x, by, bw, bh, P["body"])
    low = mode in ("sleep", "weak")
    hx_, hy_ = x + f * bw * 0.86, by - (4 * s if low else 46 * s)
    if mode == "eat":
        hy_ += 22 * s * (0.5 + 0.5 * math.sin(t * 11))
    for ex in (-18, 20):
        circle(c, hx_ + f * ex * s, hy_ - 38 * s, 21 * s, rim)
        circle(c, hx_ + f * ex * s, hy_ - 38 * s, 13 * s, P["body"])
    c.move_to(hx_ + f * 30 * s, hy_ - 26 * s)
    c.line_to(hx_ + f * 78 * s, hy_ + 8 * s)
    c.line_to(hx_ + f * 30 * s, hy_ + 30 * s)
    c.close_path()
    c.set_source_rgba(*rim)
    c.fill()
    circle(c, hx_, hy_, 44 * s, rim)
    circle(c, hx_ + f * 78 * s, hy_ + 8 * s, 8 * s, P["body"])
    if mode == "sleep":
        for i in range(3):
            text(c, "z", hx_ + f * (50 + 30 * i), hy_ - 90 - 34 * i - 8 * math.sin(t * 2 + i), 38 + 8 * i,
                 ACC[:3] + (0.85,), font="Anton", weight=0)
    return hx_, hy_


def jump_arrow(c, level, lab, lt, delay, x=JX + 190):
    k = ease((lt - delay) / 0.5)
    if k <= 0:
        return
    y0, y1 = top(level) - 40, JTOP - 40
    ye = y0 + (y1 - y0) * k
    n = int(abs(ye - y0) / 34)
    for i in range(n):
        yy = y0 - i * 34
        line(c, [(x, yy), (x, yy - 18)], 7, ACC)
    line(c, [(x - 22, ye + 26), (x, ye), (x + 22, ye + 26)], 7, ACC)
    if k >= 1:
        tagbox(c, x + 40, JTOP - 110, lab, lt, delay + 0.5, size=40)


# ---------------------------------------------------------------- scenes
def s_fall(c, lt, t):
    lv = 0.86
    rice(c, lv)
    k = ease(lt / 0.9)
    y = (JTOP - 420) + (top(lv) - (JTOP - 420)) * k
    y -= 40 * abs(math.sin(min(1.0, max(0.0, (lt - 0.9) / 0.5)) * math.pi)) if lt > 0.9 else 0
    rat(c, JX - 30, y, mode="sit", t=t)
    glass(c)
    if lt > seg(1, 2.6):
        jump_arrow(c, lv, "مفتوحة", lt, seg(1, 2.6))


def s_jackpot(c, lt, t):
    lv = 0.86
    rice(c, lv)
    hop = 26 * abs(math.sin(t * 6))
    hx_, hy_ = rat(c, JX - 30, top(lv) - hop, t=t)
    glass(c)
    for i in range(8):
        ph = (t * 0.9 + i / 8) % 1
        ell(c, JX - 220 + 62 * i, JTOP - 30 - 150 * math.sin(ph * math.pi), 12, 6, RICE[:3] + (1 - ph * 0.5,), t + i)
    tagbox(c, JX, 570, "طعام مجاني!", lt, seg(1, 1.9), bg=P["gold"], fg=rgb("#0B0E16"), size=46)


def s_nostruggle(c, lt, t):
    lv = 0.84
    rice(c, lv)
    rat(c, JX - 30, top(lv), mode="sleep", t=t)
    glass(c)
    for i, w in enumerate(("لا صيد", "لا تعب", "لا خوف")):
        tagbox(c, 250 + 290 * i, 570, w, lt, 0.2 + 0.7 * i, bg=P["prop2"], fg=rgb("#E9EEF8"), size=40)


def s_routine(c, lt, t):
    lv = 0.84 - 0.1 * ease(lt / 5)
    rice(c, lv)
    ph = int(lt / 1.0) % 2
    rat(c, JX - 30, top(lv), mode="eat" if ph == 0 else "sleep", t=t, fat=1.08)
    glass(c)
    tagbox(c, JX, 570, "يأكل" if ph == 0 else "ينام", lt, int(lt / 1.0) * 1.0, size=44)


def s_open(c, lt, t):
    lv = 0.72
    rice(c, lv)
    rat(c, JX - 60, top(lv), mode="sleep" if lt > seg(1, 2.3) else "sit", t=t, fat=1.12)
    glass(c)
    jump_arrow(c, lv, "قفزة صغيرة", lt, 0.3)


def s_weeks(c, lt, t):
    k = ease(lt / 4.2)
    lv = 0.72 - 0.4 * k
    rice(c, lv)
    rat(c, JX - 40, top(lv), mode="eat", t=t, fat=1.12 + 0.12 * k)
    glass(c)
    w = 1 + int(k * 5.99)
    tagbox(c, JX, 570, f"الأسبوع {w}", lt, 0.1, size=46)


def s_deeper(c, lt, t):
    k = ease(lt / 4.0)
    lv = 0.32 - 0.2 * k
    rice(c, lv)
    rat(c, JX - 70, top(lv), mode="sit", t=t, fat=1.26)
    glass(c)
    jump_arrow(c, lv, "قفزة كبيرة", lt, seg(1, 2.4))


def s_toolate(c, lt, t):
    lv = 0.06
    rice(c, lv)
    t1 = seg(1, 2.0)
    if lt < t1:
        ph = (lt * 1.1) % 1
        y = top(lv) - 230 * math.sin(ph * math.pi)
        rat(c, JX - 40, y, mode="sit", t=t, fat=1.28)
    else:
        rat(c, JX - 40, top(lv), mode="weak", t=t, fat=1.3)
        tagbox(c, JX, 570, "لا قوة للقفز", lt, t1 + 0.2, bg=rgb("#8C96AA"), fg=rgb("#0B0E16"), size=44)
    glass(c)
    line(c, [(JX - JW / 2 - 30, JTOP - 30), (JX + JW / 2 + 30, JTOP - 30)], 4, ACC[:3] + (0.5,))


def s_notjar(c, lt, t):
    rice(c, 0.03)
    rat(c, JX - 40, top(0.03), mode="weak", t=t, fat=1.3)
    t1 = seg(1, 2.6)
    glass(c, "منطقة الراحة" if lt > t1 else None, lt, t1)
    if lt < t1:
        tagbox(c, JX, 570, "الجرة؟", lt, 0.3, bg=P["prop2"], fg=rgb("#E9EEF8"), size=46)


def s_prison(c, lt, t):
    fig(c, JX, JBOT - 10, D.SITSAD if lt > seg(1, 3.0) else D.SIT, hero=True, s=0.8)
    rr(c, JX - 150, JBOT - 160, 150, 150, 12, P["prop"])
    glass(c, "منطقة الراحة", lt, 0.0)
    for i, w in enumerate(("وظيفة بلا مستقبل", "حياة بلا معنى")):
        tagbox(c, JX, 500 + 90 * i, w, lt, 0.2 + 1.2 * i, bg=P["prop2"], fg=rgb("#E9EEF8"), size=40)
    if lt > seg(1, 3.0):
        for i in range(5):
            xx = JX - JW / 2 + (i + 1) * JW / 6
            k = ease((lt - seg(1, 3.0) - 0.08 * i) / 0.35)
            if k > 0:
                line(c, [(xx, JTOP), (xx, JTOP + (JBOT - JTOP) * k)], 12, P["propline"])


def s_end(c, lt, t):
    p = D.pose(neck=(0.1, -5.9), h1=(0.5, -7.6), h2=(0.9, -7.6), eb=1) if lt > seg(1, 2.6) else D.STAND
    fig(c, JX - 60, JBOT - 10, p, hero=True, s=0.8)
    glass(c)
    qmark(c, JX, JTOP - 190, lt, seg(1, 2.6), t, size=210)


FN = {"fall": s_fall, "jackpot": s_jackpot, "nostruggle": s_nostruggle, "routine": s_routine, "open": s_open,
      "weeks": s_weeks, "deeper": s_deeper, "toolate": s_toolate, "notjar": s_notjar, "prison": s_prison,
      "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        if sid == "cta":
            D.cta(c, lt, t, GY)
        else:
            FN[sid](c, lt, t)
    finally:
        c.restore()

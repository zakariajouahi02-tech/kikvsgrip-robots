"""« One Inch at a Time » : un chaton demande un coin du lit, puis prend tout. Identite bleu nuit."""
import math

import adulte as D
from adulte import fig, label, tagbox, bubble, qmark, ease, line, rr, circle, ell, rgb, P, ACC

SEG = []
GY = 1250
SA = 0.62
BX0, BX1 = 170, 910          # lit : de la tete (gauche) au pied (droite)
BTOP = GY - 190              # dessus du matelas
CATC, CATD = rgb("#C9CFDA"), rgb("#8E9BB8")
BLANK = rgb("#2F5FB8")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    return D.bg_room(GY, window=sid not in ("small", "never", "twist"))


def bed(c, pillow=True, blanket=None):
    """blanket : (x0, x1) couverture sur le lit, None = pas de couverture."""
    rr(c, BX0 - 40, BTOP - 170, 40, 360, 10, P["prop2"])          # tete de lit
    rr(c, BX1, BTOP - 60, 30, 250, 8, P["prop2"])                  # pied de lit
    rr(c, BX0, BTOP + 50, BX1 - BX0, 70, 8, P["prop"])             # sommier
    for x in (BX0 + 20, BX1 - 40):
        rr(c, x, BTOP + 110, 22, GY - BTOP - 110, 4, P["prop2"])   # pattes
    rr(c, BX0, BTOP, BX1 - BX0, 60, 18, rgb("#DCE8FF"))            # matelas
    if pillow:
        rr(c, BX0 + 10, BTOP - 42, 150, 52, 24, rgb("#F4F6FB"))
    if blanket:
        x0, x1 = blanket
        rr(c, x0, BTOP - 6, x1 - x0, 74, 16, BLANK)
        line(c, [(x0 + 12, BTOP + 22), (x1 - 12, BTOP + 22)], 4, rgb("#5C86D6"))


def pillow_at(c, x, y):
    rr(c, x - 75, y - 26, 150, 52, 24, rgb("#F4F6FB"))


def cat(c, x, y, s, t, sleep=False, flip=False):
    """Chat assis (ou couche si sleep). (x, y) = point au sol, s = taille."""
    f = -1 if flip else 1
    if sleep:
        b = 0.04 * math.sin(t * 2.2)
        ell(c, x, y - 34 * s, 120 * s, (36 + 4 * b * 10) * s, CATC)
        hx, hy = x + f * 112 * s, y - 52 * s
        c.set_line_width(14 * s)
        c.set_line_cap(1)
        c.set_source_rgba(*CATC)
        c.move_to(x - f * 112 * s, y - 30 * s)
        c.curve_to(x - f * 170 * s, y - 20 * s, x - f * 170 * s, y + 6 * s, x - f * 120 * s, y + 2 * s)
        c.stroke()
    else:
        ell(c, x, y - 48 * s, 52 * s, 50 * s, CATC)
        hx, hy = x + f * 22 * s, y - 118 * s
        c.set_line_width(13 * s)
        c.set_line_cap(1)
        c.set_source_rgba(*CATC)
        sw = 0.3 * math.sin(t * 3)
        c.move_to(x - f * 45 * s, y - 20 * s)
        c.curve_to(x - f * 110 * s, y - 30 * s, x - f * (100 + 20 * sw) * s, y - 110 * s, x - f * (70 + 30 * sw) * s, y - 130 * s)
        c.stroke()
    circle(c, hx, hy, 36 * s, CATC)
    for dx in (-1, 1):
        c.move_to(hx + (dx * 30 - 8) * s, hy - 18 * s)
        c.line_to(hx + dx * 30 * s, hy - 58 * s)
        c.line_to(hx + (dx * 12) * s, hy - 30 * s)
        c.close_path()
        c.set_source_rgba(*CATC)
        c.fill()
    if sleep:
        for dx in (-12, 12):
            line(c, [(hx + (dx - 7) * s, hy), (hx + (dx + 7) * s, hy)], 4 * s, rgb("#2A3350"))
    else:
        for dx in (-12, 12):
            circle(c, hx + f * 8 * s + dx * s, hy - 2 * s, 6 * s, P["gold"])


def lying(c, x, y, p=None, s=SA, hero=True, flip=False):
    """Bonhomme couche : tete a gauche (flip : tete a droite). (x, y) = pieds."""
    c.save()
    c.translate(x, y)
    c.rotate(math.pi / 2 if flip else -math.pi / 2)
    out = fig(c, 0, 0, p or D.STAND, hero=hero, s=s)
    c.restore()
    return out


def zzz(c, x, y, t):
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        label(c, x + 40 * ph + 14 * i, y - 90 * ph, "z", 99, 0, size=int(26 + 16 * i), col=P["label"][:3] + (1 - ph,))


def s_hook(c, lt, t):
    bed(c, pillow=False, blanket=(BX0 + 160, BX1 - 10))
    pillow_at(c, BX0 + 90, BTOP - 16)
    cat(c, 560, BTOP + 8, 2.7, t, sleep=True)
    lying(c, 900, GY + 40, s=SA)
    zzz(c, 700, BTOP - 160, t)
    tagbox(c, 540, 610, "HOW DID IT START?", lt, seg(2, 2.6), size=44)


def s_corner(c, lt, t):
    bed(c, blanket=(BX0 + 140, BX1 - 140))
    lying(c, BX1 - 120, BTOP + 4, s=SA)
    k = ease((lt - 0.3) / 0.5)
    if k > 0:
        cat(c, BX1 - 55, BTOP + 6, 0.55 * k, t)
    if lt > seg(1, 2.0) - 0.2:
        tagbox(c, BX1 - 65, BTOP - 190, "JUST A CORNER", lt, seg(1, 2.0) - 0.2, size=32)
        c.set_dash([10, 10])
        c.set_source_rgba(*ACC)
        c.set_line_width(4)
        c.rectangle(BX1 - 130, BTOP - 110, 130, 120)
        c.stroke()
        c.set_dash([])


def s_half(c, lt, t):
    t1 = seg(1, 2.0)
    bed(c, blanket=(BX0 + 140, BX0 + 360))
    mid = (BX0 + BX1) / 2
    c.set_dash([14, 12])
    line(c, [(mid, BTOP - 200), (mid, BTOP + 50)], 4, ACC)
    c.set_dash([])
    sh = 80 * ease((lt - t1) / 0.6)
    lying(c, mid - 10 - sh * 0.4, BTOP + 4, s=SA * 0.95)
    cat(c, mid + 190, BTOP + 6, 1.15, t, sleep=True)
    label(c, (BX0 + mid) / 2, BTOP - 150, "HIS", lt, 0.2, size=34)
    label(c, (mid + BX1) / 2, BTOP - 230, "CAT'S", lt, 0.6, hero=True, size=34)
    bubble(c, 330, 680, ["It's just half."], lt, t1, size=42, tail=-1)


def s_pillow(c, lt, t):
    t1 = seg(1, 1.2)
    kb = ease((lt - t1) / 0.7)
    bed(c, pillow=False, blanket=(BX1 - 230 - 520 * kb, BX1 - 10 - 160 * kb))
    kp = ease(lt / 0.7)
    pillow_at(c, BX0 + 90 + 260 * (1 - kp), BTOP - 16)
    cat(c, 450, BTOP + 8, 2.0, t, sleep=True)
    shiver = 3 * math.sin(t * 40) * kb
    fig(c, BX1 + 30 + shiver, GY, D.SAD, hero=True, s=SA)
    label(c, BX0 + 90, BTOP - 230, "PILLOW", lt, 0.3, size=32)
    label(c, 520, BTOP - 300, "BLANKET", lt, t1, size=32)


def s_small(c, lt, t):
    items = ["CORNER", "HALF", "PILLOW", "BLANKET"]
    for i, it in enumerate(items):
        y = 610 + 120 * i
        tagbox(c, 300, y, it, lt, 0.15 + 0.35 * i, bg=P["prop2"], fg=rgb("#DCE8FF"), size=46)
        label(c, 620, y, "TOO SMALL", lt, 0.3 + 0.35 * i, hero=True, size=42)
    fig(c, 880, GY, D.pose(h1=(-0.9, -5.0), h2=(0.9, -5.0), eb=1), hero=True, s=SA * 1.1)


def s_twist(c, lt, t):
    p = 0.5 + 0.5 * math.sin(t * 4)
    circle(c, 540, GY - 170, 220 + 20 * p, ACC[:3] + (0.10,))
    cat(c, 540, GY - 20, 2.2, t)
    qmark(c, 860, 780, lt, 0.5, t, size=200)


def s_never(c, lt, t):
    fig(c, 300, GY, D.STAND, hero=True, s=SA * 1.2)
    with_k = ease((lt - 0.2) / 0.4)
    if with_k > 0:
        tagbox(c, 700, 760, "NO", lt, 0.2, bg=P["prop2"], fg=rgb("#DCE8FF"), size=90)
        k = ease((lt - 0.8) / 0.4)
        if k > 0:
            line(c, [(600, 800), (600 + 200 * k, 720)], 14, rgb("#E5484D"))
    tagbox(c, 700, 960, "0 TIMES", lt, seg(1, 1.3), size=44)


def s_inch(c, lt, t):
    t1 = seg(1, 2.0)
    k = ease(lt / max(1.0, t1 + 1.5))
    bed(c, pillow=False)
    for i in range(0, 13):
        x = BX0 + i * (BX1 - BX0) / 12
        line(c, [(x, 560 + 40), (x, 560 + (78 if i % 2 == 0 else 60))], 4, rgb("#DCE8FF"))
    line(c, [(BX0, 600), (BX1, 600)], 4, rgb("#DCE8FF"))
    cx = BX1 - 120 - 460 * k
    rr(c, cx - 8, 590, 16, 40, 6, ACC)
    cat(c, cx + 140, BTOP + 8, 1.1 + 1.2 * k, t, sleep=True, flip=True)
    off = ease((lt - t1) / 0.8)
    if off <= 0:
        lying(c, cx - 20, BTOP + 4, s=SA * 0.9, flip=False)
    else:
        lying(c, cx - 20 - 60 * off, BTOP + 4 + (GY + 40 - BTOP - 4) * off, s=SA * 0.9)


def s_end(c, lt, t):
    bed(c, pillow=False, blanket=(BX0 + 160, BX1 - 10))
    pillow_at(c, BX0 + 90, BTOP - 16)
    cat(c, 560, BTOP + 8, 2.7, t, sleep=True)
    fig(c, 925, GY, D.STAND, hero=True, s=SA, flip=True)
    qmark(c, 860, 700, lt, seg(1, 0.4), t, size=180)


FN = {"hook": s_hook, "corner": s_corner, "half": s_half, "pillow": s_pillow, "small": s_small, "twist": s_twist,
      "never": s_never, "inch": s_inch, "end": s_end}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        if sid in ("hook", "corner", "half", "pillow", "inch", "end"):
            c.translate(540, GY)
            c.scale(1.15, 1.15)
            c.translate(-540, -GY)
        FN[sid](c, lt, t)
    finally:
        c.restore()

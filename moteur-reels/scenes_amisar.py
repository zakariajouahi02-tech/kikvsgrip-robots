"""500 صديق... ولا أحد : grosse tête adulte (bonhommes5), téléphone, compteur 500, liste qui défile, vote en chiffre, fin « تابعنا »."""
import math

import cairocffi as cairo
import adulte as D
from adulte import tagbox, qmark, ease, rr, circle, rgb, P, ACC, text, bubble
import objets_nuit as O
import bonhommes5 as B
import scenes_portesv2 as PV

SEG = []
GY = 1300
S = 0.95
X = 540
INK = rgb("#0E1220")
LIKE = rgb("#FF4D6D")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


def fond_scene(sid):
    return D.bg_room(GY, window=sid in ("night", "none"))


def karim(c, p, mood="content", x=X, s=S, lit=True):
    B.grossetete_adulte(c, x, GY, p, s=s, mood=mood)
    if p is D.PHONE:
        J = B.joints(x, GY, p, s, False)
        hx, hy = J["arms"][1][2]
        O.phone(c, hx, hy - 20, s=1.25, lit=lit)


def dark(c, a):
    c.rectangle(0, 0, 1080, 1920); c.set_source_rgba(0, 0, 0, a); c.fill()


def spot(c, x, y, r, a=0.5):
    g = cairo.RadialGradient(x, y, 10, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, a); g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    c.rectangle(0, 0, 1080, 1920); c.set_source(g); c.fill()


def counter(c, x, y, n, k=1.0, crack=0.0):
    if k <= 0:
        return
    w, h = 330 * k, 110 * k
    rr(c, x - w / 2 - 6, y - h / 2 - 6, w + 12, h + 12, 60, INK)
    rr(c, x - w / 2, y - h / 2, w, h, 55, P["gold"])
    text(c, f"{n} صديق", x, y + 2, 58 * k, INK)
    if crack > 0:
        c.set_line_width(6); c.set_source_rgba(*INK); c.set_line_cap(1)
        pts = [(x - 20, y - h / 2), (x + 10, y - 15), (x - 15, y + 10), (x + 25, y + h / 2)]
        n_ = max(2, int(len(pts) * crack))
        c.move_to(*pts[0])
        for p in pts[1:n_]:
            c.line_to(*p)
        c.stroke()


def icon(c, x, y, kind, a):
    rr(c, x - 44, y - 44, 88, 88, 24, INK[:3] + (a,))
    rr(c, x - 38, y - 38, 76, 76, 20, (rgb("#FFFFFF") if kind != "heart" else LIKE)[:3] + (a,))
    if kind == "heart":
        O.heart(c, x, y + 4, 0.55, rgb("#FFFFFF")[:3] + (a,))
    elif kind == "photo":
        c.move_to(x - 30, y + 26); c.line_to(x - 8, y - 6); c.line_to(x + 8, y + 10); c.line_to(x + 18, y); c.line_to(x + 30, y + 26)
        c.close_path(); c.set_source_rgba(*ACC[:3], a); c.fill()
        circle(c, x + 16, y - 18, 8, P["gold"][:3] + (a,))
    else:  # commentaire
        for i in range(3):
            circle(c, x - 20 + 20 * i, y, 7, ACC[:3] + (a,))


def s_hook(c, lt, t):
    karim(c, D.PHONE, "inquiet")
    counter(c, X, 560, 500, ease(lt / 0.35) * (1 + 0.04 * math.sin(t * 6)))
    qmark(c, 830, 760, lt, seg(0, 0) + 1.6, t, size=130)


def s_likes(c, lt, t):
    karim(c, D.PHONE, "content")
    kinds = ("heart", "photo", "comment", "heart", "photo", "heart")
    for i in range(14):
        ph = (lt * 0.55 + i / 14) % 1.0
        if lt < i * 0.18:
            continue
        x = X + (1 if i % 2 else -1) * (170 + 30 * (i % 3) + 25 * math.sin(i * 2.1 + ph * 3))
        y = 900 - 520 * ph
        icon(c, x, y, kinds[i % len(kinds)], min(1, (1 - ph) * 2.5))
    counter(c, X, 560, 500 + int(lt * 7), 1.0)


def s_best(c, lt, t):
    karim(c, D.ARMSUP, "content")
    pos = [(220, 620), (840, 560), (250, 880), (860, 860), (540, 430)]
    for i, (x, y) in enumerate(pos):
        bubble(c, x, y, ["أنت الأفضل!"], lt, 0.15 + 0.25 * i, size=40, tail=-1 if x < 540 else 1)


def s_night(c, lt, t):
    k = ease(lt / 2.0)
    karim(c, D.PHONE, "inquiet" if lt > 1.0 else "content")
    dark(c, 0.45 * k)
    O.clock(c, 860, 480, "2:00", r=70)
    spot(c, X, 900, 420, 0.25 * k)


def s_scroll(c, lt, t):
    dark(c, 0.4)
    pw, phh = 440, 800
    x0, y0 = X - pw / 2, 470
    rr(c, x0 - 14, y0 - 14, pw + 28, phh + 28, 54, INK)
    rr(c, x0, y0, pw, phh, 44, rgb("#141B2E"))
    c.save(); c.rectangle(x0, y0 + 20, pw, phh - 40); c.clip()
    off = (lt ** 1.8) * 420
    for i in range(60):
        y = y0 + 40 + i * 96 - off
        if y < y0 - 90 or y > y0 + phh:
            continue
        circle(c, x0 + pw - 60, y + 30, 28, ACC[:3] + (0.8,))
        rr(c, x0 + 40, y + 16, 260 - (i * 37) % 90, 26, 13, rgb("#C9D3E6"))
    c.restore()
    ay = 870 + 40 * math.sin(t * 8)
    ax = X + pw / 2 + 70
    c.move_to(ax - 40, ay - 20); c.line_to(ax + 40, ay - 20); c.line_to(ax, ay + 40); c.close_path()
    c.set_source_rgba(*P["gold"]); c.fill()


def s_none(c, lt, t):
    dark(c, 0.55)
    spot(c, X, 1000, 380, 0.35)
    karim(c, D.SITSAD, "inquiet")
    counter(c, X, 560, 500, 1.0, crack=ease((lt - seg(0, 0) - 0.3) / 0.8))
    tagbox(c, X, 720, "ولا اسم واحد", lt, 1.6, bg=rgb("#DCE8FF"), fg=O.INKD, size=42)


def s_contrast(c, lt, t):
    k = ease(lt / 0.5)
    # gauche : 500 petits points (متابع)
    for i in range(80):
        cx, cy = 130 + (i % 8) * 42, 520 + (i // 8) * 42
        circle(c, cx, cy, 13 * k, rgb("#8A96B2"))
    tagbox(c, 277, 1000, "500 متابع", lt, 0.2, bg=rgb("#DCE8FF"), fg=O.INKD, size=40)
    # droite : 2 vrais amis
    k2 = ease((lt - seg(0, 0) - 1.6) / 0.5)
    if k2 > 0:
        B.grossetete_adulte(c, 730, 930, D.STAND, s=0.55 * k2, mood="content", veste_col=PV.SAMI)
        B.grossetete_adulte(c, 880, 930, D.STAND, s=0.55 * k2, mood="content")
        tagbox(c, 805, 1000, "صديقان", lt, seg(0, 0) + 1.7, bg=P["gold"], size=40)
    c.set_line_width(6); c.set_source_rgba(*rgb("#FFFFFF")[:3], 0.5)
    c.move_to(540, 470); c.line_to(540, 1060); c.stroke()


def s_question(c, lt, t):
    karim(c, D.STAND, "content")
    k = ease((lt - 1.0) / 0.4)
    if k <= 0:
        qmark(c, X, 640, lt, 0.1, t, size=150)
        return
    rr(c, 300, 560, 480, 150, 34, INK)
    rr(c, 306, 566, 468, 138, 30, rgb("#F4F6FB")[:3] + (k,))
    c.move_to(560, 700); c.line_to(560, 760); c.line_to(610, 704); c.close_path()
    c.set_source_rgba(*rgb("#F4F6FB")[:3], k); c.fill()
    n = (0, 1, 2, 3, 5)[int(lt * 1.6) % 5]
    text(c, str(n), 540, 636, 84, (P["gold"] if n else LIKE)[:3] + (k,))


def s_cta(c, lt, t):
    PV.s_cta(c, lt, t)


FN = {"hook": s_hook, "likes": s_likes, "best": s_best, "night": s_night, "scroll": s_scroll, "none": s_none,
      "contrast": s_contrast, "question": s_question, "cta": s_cta}


def scene(c, sid, lt, t, mode="psy"):
    c.save()
    try:
        FN[sid](c, lt, t)
    finally:
        c.restore()

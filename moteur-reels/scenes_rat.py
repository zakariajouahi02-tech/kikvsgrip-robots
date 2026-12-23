"""Scenes de l'episode « The rat in the rice jar » (style D)."""
import math

import numpy as np

import anim as A
import stickstyles as SS

INK, WHITE, PINK, CYAN, GOLD, RED, GREEN = A.INK, A.WHITE, A.PINK, A.CYAN, A.GOLD, A.RED, A.GREEN
rgb = A.rgb
CX = 540
TOP, BOT, JW = 700, 1340, 560
RICE, GRAIN = rgb("#f4e8c9"), rgb("#d9c79a")
SEG = []  # debuts des segments de la ligne en cours (temps local), rempli par anim


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


# ---------------------------------------------------------------- le rat
def rat(c, x, y, s=1.0, mood="happy", t=0.0, flip=False, lying=False, eating=False):
    """(x, y) = sous les pattes. Corps blanc, contour encre, oreilles et queue roses."""
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    c.scale(s, s)
    bob = 0 if lying else 3 * math.sin(t * 4)
    # queue
    c.move_to(-70, -30)
    c.curve_to(-150, -20, -170, -95, -120, -110 + 6 * math.sin(t * 3))
    c.set_line_cap(1)
    c.set_line_width(17)
    c.set_source_rgba(*INK)
    c.stroke_preserve()
    c.set_line_width(8)
    c.set_source_rgba(*rgb("#ff9fc8"))
    c.stroke()
    # corps
    ry = 38 if lying else 50
    A.SS.ellipse(c, 0, -ry + bob * 0.3, 92, ry, fill=WHITE, stroke=INK, width=10)
    for fx in (-45, 40):
        A.SS.ellipse(c, fx, -4, 20, 10, fill=rgb("#ff9fc8"), stroke=INK, width=5)
    # tete
    hx, hy = 72, (-70 if lying else -96) + bob
    for (ex, ey, r) in ((-30, -44, 26), (32, -48, 26)):
        A.SS.circle(c, hx + ex, hy + ey, r, fill=WHITE, stroke=INK, width=8)
        A.SS.circle(c, hx + ex, hy + ey, r * 0.55, fill=rgb("#ff9fc8"))
    A.SS.circle(c, hx, hy, 52, fill=WHITE, stroke=INK, width=9)
    c.save()
    c.translate(hx, hy)
    c.scale(52 / 72, 52 / 72)
    SS.face(c, 0, 0, 72, mood, INK, WHITE, PINK, eye="big")
    c.restore()
    A.SS.circle(c, hx, hy + 12, 8, fill=rgb("#ff6fa8"), stroke=INK, width=3)
    for sx in (-1, 1):
        for dy in (-4, 6):
            A.SS.line(c, [(hx + sx * 14, hy + 12 + dy * 0.3), (hx + sx * 62, hy + 8 + dy)], 3, INK)
    if eating:
        k = 1 + 0.15 * math.sin(t * 14)
        A.SS.ellipse(c, hx + 40, hy + 34, 12 * k, 7 * k, fill=RICE, stroke=INK, width=3)
    c.restore()
    if mood == "happy" and lying:
        for i in range(3):
            ph = (t * 0.7 + i * 0.33) % 1
            A.txt(c, "Z", x + (120 + 30 * i) * s * (-1 if flip else 1), y - (160 + 110 * ph) * s,
                  (40 + 14 * i) * s, (1, 1, 1, 1 - ph), INK, 5)


# ---------------------------------------------------------------- le bocal
def jar_back(c, level, top=TOP, bot=BOT, w=JW, alpha=1.0):
    x0 = CX - w / 2
    A.rrect(c, x0, top, w, bot - top, 70)
    c.set_source_rgba(*CYAN[:3], (0.22 if A.THEME in ("clair", "encre") else 0.07) * alpha)
    c.fill()
    surf = bot - 24 - (bot - top - 60) * level
    if level > 0.005:
        c.save()
        A.rrect(c, x0 + 10, top, w - 20, bot - top - 10, 62)
        c.clip()
        c.rectangle(x0, surf, w, bot - surf)
        c.set_source_rgba(*RICE[:3], alpha)
        c.fill()
        rs = np.random.RandomState(7)
        c.set_source_rgba(*GRAIN[:3], alpha)
        for _ in range(int(160 * level) + 10):
            gx, gy = rs.uniform(x0 + 20, x0 + w - 20), rs.uniform(surf + 8, bot - 20)
            c.save()
            c.translate(gx, gy)
            c.rotate(rs.uniform(0, 3.1))
            c.scale(9, 4)
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore()
            c.fill()
        c.restore()
        A.SS.line(c, [(x0 + 18, surf), (x0 + w - 18, surf)], 6, (INK[0], INK[1], INK[2], 0.6 * alpha))
    return surf


def jar_front(c, top=TOP, bot=BOT, w=JW, alpha=1.0, bars=0.0):
    x0 = CX - w / 2
    gc = {"clair": (0.23, 0.36, 0.55), "encre": (0.07, 0.07, 0.11)}.get(A.THEME, (1, 1, 1))
    if bars > 0:
        for i in range(1, 7):
            bx = x0 + i * w / 7
            A.SS.line(c, [(bx, top + 30), (bx, bot - 10)], 22, (INK[0], INK[1], INK[2], bars))
            A.SS.line(c, [(bx, top + 30), (bx, bot - 10)], 10, (0.55, 0.6, 0.72, bars))
    A.rrect(c, x0, top, w, bot - top, 70)
    c.set_line_width(9)
    c.set_source_rgba(*gc, 0.9 * alpha)
    c.stroke()
    A.rrect(c, x0 - 22, top - 34, w + 44, 46, 20)
    c.set_source_rgba(1, 1, 1, (0.55 if A.THEME in ("clair", "encre") else 0.18) * alpha)
    c.fill_preserve()
    c.set_line_width(8)
    c.set_source_rgba(*gc, 0.9 * alpha)
    c.stroke()
    A.SS.line(c, [(x0 + 40, top + 90), (x0 + 40, bot - 120)], 10, (1, 1, 1, 0.28 * alpha))
    A.SS.line(c, [(x0 + 62, top + 110), (x0 + 62, top + 260)], 6, (1, 1, 1, 0.2 * alpha))


def tag(c, x, y, label, lt, delay, strike=False, col=WHITE):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(52)
            w = c.text_extents(label)[4] + 50
            A.rrect(c, x - w / 2, y - 38, w, 76, 18)
            A.fill_stroke(c, rgb("#0d1130"), INK, 7)
            A.txt(c, label, x, y - 2, 52, col, INK, 6)
            if strike:
                p = A.eout((lt - delay - 0.25) / 0.25)
                if p > 0:
                    A.SS.line(c, [(x - w / 2 - 10, y), (x - w / 2 - 10 + (w + 20) * p, y)], 12, RED)


def stamp(c, x, y, label, lt, delay, col=RED):
    with A.Pop(c, x, y, lt, delay, rot=-12) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(130)
            w = c.text_extents(label)[4] + 70
            A.rrect(c, x - w / 2, y - 85, w, 170, 20)
            c.set_line_width(16)
            c.set_source_rgba(*col)
            c.stroke()
            A.txt(c, label, x, y - 5, 130, col, INK, 8)


def arrow_up(c, x, y0, y1, col=CYAN, a=1.0):
    A.SS.line(c, [(x, y0), (x, y1 + 40)], 26, (INK[0], INK[1], INK[2], a))
    A.SS.line(c, [(x, y0), (x, y1 + 40)], 14, (col[0], col[1], col[2], a))
    c.move_to(x - 50, y1 + 50)
    c.line_to(x, y1)
    c.line_to(x + 50, y1 + 50)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill_preserve()
    c.set_line_width(7)
    c.set_source_rgba(INK[0], INK[1], INK[2], a)
    c.stroke()


def scene(c, sid, lt, t, mode="psy"):
    if sid == "fall":
        surf = jar_back(c, 0.9)
        p = A.clamp(lt / 0.7)
        y = 520 + (surf + 4 - 520) * p * p
        rat(c, CX, y, 1.25, "shock" if p < 1 else "happy", t)
        if p >= 1 and lt < 1.4:
            for i in range(8):
                a = i * math.pi / 7.0
                d = 60 + 160 * (lt - 0.7)
                A.SS.ellipse(c, CX + math.cos(a) * d * 1.6, surf - math.sin(a) * d * 0.6, 9, 4, fill=RICE, stroke=INK,
                             width=2)
        jar_front(c)
    elif sid == "jackpot":
        surf = jar_back(c, 0.9)
        rat(c, CX, surf + 4, 1.3, "happy", t)
        for i in range(7):
            a = t * 1.3 + i * 0.9
            sx, sy = CX + math.cos(a) * 230, surf - 150 + math.sin(a) * 120
            k = 0.6 + 0.4 * math.sin(t * 5 + i)
            A.SS.line(c, [(sx - 22 * k, sy), (sx + 22 * k, sy)], 7, GOLD)
            A.SS.line(c, [(sx, sy - 22 * k), (sx, sy + 22 * k)], 7, GOLD)
        jar_front(c)
    elif sid == "nostruggle":
        surf = jar_back(c, 0.88)
        rat(c, CX - 20, surf + 4, 1.25, "happy", t, eating=True)
        jar_front(c)
        tag(c, CX - 165, 1120, "HUNT", lt, 0.0, strike=True)
        tag(c, CX + 15, 1120, "WORK", lt, seg(1, 1.6), strike=True)
        tag(c, CX + 190, 1120, "FIGHT", lt, seg(2, 2.6), strike=True)
    elif sid == "routine":
        surf = jar_back(c, 0.85)
        sleeping = seg(1, 1) <= lt < seg(2, 2)
        rat(c, CX, surf + 4, 1.25, "happy", t, lying=sleeping, eating=not sleeping)
        jar_front(c)
        tag(c, CX - 170, 1120, "EAT", lt, 0.0, col=GOLD)
        tag(c, CX + 10, 1120, "SLEEP", lt, seg(1, 1.0), col=CYAN)
        tag(c, CX + 190, 1120, "REPEAT", lt, seg(2, 2.0), col=PINK)
    elif sid == "open":
        surf = jar_back(c, 0.82)
        gave_up = lt >= seg(2, 3.5)
        rat(c, CX - 60, surf + 4, 1.2, "happy" if gave_up else "think", t, lying=gave_up)
        jar_front(c)
        if lt > 0.3:
            arrow_up(c, CX + 150, surf - 30, TOP - 110, GREEN, 0.35 if gave_up else 1.0)
            A.txt(c, "WAY OUT", CX + 330, TOP - 70, 56, GREEN if not gave_up else (0.5, 0.6, 0.6, 1), INK, 7)
    elif sid == "comfy":
        surf = jar_back(c, 0.75)
        A.rrect(c, CX - 190, surf - 30, 120, 40, 18)
        A.fill_stroke(c, rgb("#9fd6ff"), INK, 6)
        rat(c, CX, surf + 4, 1.25, "happy", t, lying=True)
        c.move_to(CX - 40, surf - 30)
        c.line_to(CX + 110, surf - 34)
        c.line_to(CX + 120, surf + 2)
        c.line_to(CX - 50, surf + 2)
        c.close_path()
        A.fill_stroke(c, PINK, INK, 6)
        jar_front(c)
    elif sid == "weeks":
        p = A.eout(lt / 4.5)
        surf = jar_back(c, 0.72 - 0.3 * p)
        rat(c, CX - 40, surf + 4, 1.2, "neutral", t)
        jar_front(c)
        wk = 1 + min(3, int(lt / 1.4))
        with A.Pop(c, CX + 160, 870, lt, 0.1):
            A.rrect(c, CX + 60, 780, 200, 190, 16)
            A.fill_stroke(c, WHITE, INK, 8)
            c.rectangle(CX + 60, 780, 200, 50)
            c.set_source_rgba(*RED)
            c.fill()
            A.rrect(c, CX + 60, 780, 200, 190, 16)
            c.set_line_width(8)
            c.set_source_rgba(*INK)
            c.stroke()
            A.txt(c, "WEEK", CX + 160, 804, 36, WHITE, None)
            A.txt(c, str(wk), CX + 160, 898, 100, INK, None)
    elif sid == "deeper":
        p = A.eout(lt / 4.0)
        surf = jar_back(c, 0.42 - 0.27 * p)
        rat(c, CX - 60, surf + 4, 1.15, "shock" if lt > seg(1, 3) else "think", t)
        jar_front(c)
        if lt > seg(1, 3):
            x = CX + 170
            A.SS.line(c, [(x, surf - 10), (x, TOP)], 10, GOLD)
            for yy in (surf - 10, TOP):
                A.SS.line(c, [(x - 30, yy), (x + 30, yy)], 10, GOLD)
            A.txt(c, "TOO HIGH", x, (surf + TOP) / 2, 60, GOLD, INK, 8)
    elif sid == "toolate":
        surf = jar_back(c, 0.15)
        rat(c, CX, surf + 4, 1.2, "sad", t)
        jar_front(c)
        stamp(c, CX, 900, "TOO LATE", lt, seg(1, 0.8))
    elif sid == "empty":
        surf = jar_back(c, 0.0)
        rat(c, CX, surf + 4, 1.2, "sad", t, lying=True)
        jar_front(c)
        with A.Pop(c, CX, 900, lt, 0.3):
            A.rrect(c, CX - 130, 840, 240, 120, 18)
            A.fill_stroke(c, rgb("#0d1130"), INK, 9)
            c.rectangle(CX + 110, 875, 26, 50)
            A.fill_stroke(c, WHITE, INK, 5)
            blink = 1 if int(t * 3) % 2 == 0 else 0.3
            c.rectangle(CX - 112, 858, 40, 84)
            c.set_source_rgba(RED[0], RED[1], RED[2], blink)
            c.fill()
    elif sid == "notjar":
        surf = jar_back(c, 0.0, alpha=0.5)
        rat(c, CX, surf + 4, 1.2, "sad", t)
        jar_front(c, alpha=0.4)
        if lt > seg(1, 1.5):
            with A.Pop(c, CX, 920, lt, seg(1, 1.5)):
                A.rrect(c, CX - 260, 850, 520, 140, 40)
                A.fill_stroke(c, PINK, INK, 9)
                A.txt(c, "COMFORT ZONE", CX, 918, 80, WHITE, INK, 9)
    elif sid in ("trap", "prison", "wait"):
        top = TOP
        if sid == "wait":
            top = TOP - 170 * A.eout(lt / 3.0)
        surf = jar_back(c, 0.0, top=top)
        mood = {"trap": "sad", "prison": "sad", "wait": "think"}[sid]
        A.perso(c, CX - 40, BOT - 20, mood, 0.9, pose="think" if sid == "wait" else "sad", t=t)
        if sid == "trap":
            # le bureau du travail sans avenir
            A.desk(c, CX + 150, BOT - 20, 0.9)
            A.rrect(c, CX + 105, BOT - 210, 110, 70, 8)
            A.fill_stroke(c, rgb("#2b2f3d"), INK, 6)
        bars = A.eout((lt - seg(1, 1.2)) / 0.6) if sid == "prison" else 0.0
        jar_front(c, top=top, bars=bars)
        if sid == "trap":
            tag(c, CX - 100, 780, "DEAD-END JOB", lt, seg(2, 2.5), col=GOLD)
            tag(c, CX + 70, 870, "NO REAL MEANING", lt, seg(3, 3.6), col=PINK)
    elif sid == "climb":
        jt = 960
        jar_back(c, 0.0, top=jt)
        jar_front(c, top=jt)
        A.perso(c, CX + 110, jt - 30, "happy", 0.9, pose="wave", t=t)
        with A.Pop(c, CX - 200, 700, lt, 0.4):
            A.bubble(c, CX - 200, 700, 260, 220, tail=(1, 1))
            A.txt(c, "?", CX - 200, 695, 170, PINK, INK, 10)
    else:
        A.perso(c, CX, A.FEET, "neutral", 1.2, t=t)

"""Scenes de l'episode « The Plant Called Us » (style neon nuit)."""
import math
import sys

sys.path.insert(0, "/home/claude/redkop")
import anim as A  # noqa: E402
import stickstyles as SS  # noqa: E402
import neonlib as N  # noqa: E402

INK, WHITE, PINK, CYAN, GOLD, RED, GREEN = A.INK, A.WHITE, A.PINK, A.CYAN, A.GOLD, A.RED, A.GREEN
ICE = A.ICE
rgb = A.rgb
CX, FLOOR = 540, 1335
SEG = []  # debuts des segments de la ligne en cours (temps local), rempli par anim
HAIR = rgb("#2a1f4a")
DRESS = rgb("#ff4fa8")


def seg(i, default):
    return SEG[i] if i < len(SEG) else default


# ---------------------------------------------------------------- persos
def fringe(c, hx, hy, R, flip):
    c.save()
    c.translate(hx, hy)
    if flip:
        c.scale(-1, 1)
    c.move_to(-R * 1.0, -R * 0.15)
    c.curve_to(-R * 0.9, -R * 1.25, R * 0.95, -R * 1.25, R * 1.0, -R * 0.25)
    c.curve_to(R * 0.5, -R * 0.75, -R * 0.3, -R * 0.8, -R * 1.0, -R * 0.15)
    c.close_path()
    A.fill_stroke(c, HAIR, INK, 8 * R / 72)
    c.restore()


def woman(c, x, y, s=1.0, mood="happy", pose=None, t=0.0, flip=False):
    R = 72 * s
    f = -1 if flip else 1
    bob = 4 * s * math.sin(t * 3.2)
    hy = y - 360 * s + bob
    SS.circle(c, x - f * R * 0.55, hy - R * 0.95, R * 0.42, fill=HAIR, stroke=INK, width=8 * s)
    res = A.perso(c, x, y, mood, s, pose=pose, t=t, flip=flip)
    c.move_to(x - 30 * s, y - 280 * s + bob)
    c.line_to(x + 30 * s, y - 280 * s + bob)
    c.line_to(x + 92 * s, y - 62 * s)
    c.line_to(x - 92 * s, y - 62 * s)
    c.close_path()
    A.fill_stroke(c, DRESS, INK, 8 * s)
    fringe(c, x, hy, R, flip)
    return res


def man(c, x, y, s=1.0, mood="happy", pose=None, t=0.0, flip=False):
    return A.perso(c, x, y, mood, s, pose=pose, t=t, flip=flip)


def sit_woman(c, x, y, s=1.0, flip=False, mood="blank", laptop=True, glow=1.0):
    """Assise sur une chaise neon devant son laptop. (x, y) = hanche."""
    f = -1 if flip else 1
    # chaise
    c.rectangle(x - 70 * s, y + 8 * s, 140 * s, 14 * s)
    A.fill_stroke(c, N.DARK, N.PURP, 6)
    for lx in (-60, 60):
        A.SS.line(c, [(x + lx * s, y + 22 * s), (x + lx * s, FLOOR)], 8, N.PURP)
    A.SS.line(c, [(x - f * 70 * s, y + 10 * s), (x - f * 70 * s, y - 150 * s)], 8, N.PURP)
    hx, hy = N.sitter(c, x, y, s, flip=flip, woman=True, mood=mood, hands="lap" if laptop else None)
    if laptop:
        bx, by = x + f * 95 * s, y - 14 * s
        A.SS.line(c, [(bx - 55 * s, by), (bx + 55 * s, by)], 10, N.CYAN)
        # ecran : un rectangle incline lumineux
        sx0, sy0 = bx - f * 55 * s, by
        sx1, sy1 = bx - f * 85 * s, by - 105 * s
        c.move_to(sx0, sy0)
        c.line_to(sx1, sy1)
        A.SS.line(c, [(sx0, sy0), (sx1, sy1)], 16, (0.55 * glow, 0.95 * glow, 1.0 * glow, 1))
    return hx, hy


def can(c, x, y, s=1.0, flip=False, tilt=0.35):
    """Arrosoir tenu par la poignee en (x, y). Retourne le bout du bec."""
    f = -1 if flip else 1
    c.save()
    c.translate(x, y)
    c.scale(f, 1)
    c.rotate(tilt)
    A.rrect(c, -20 * s, 0, 80 * s, 62 * s, 14 * s)
    A.fill_stroke(c, N.DARK, N.CYAN, 7)
    c.move_to(55 * s, 30 * s)
    c.line_to(120 * s, -8 * s)
    c.set_line_width(10)
    c.set_source_rgba(*N.CYAN)
    c.stroke()
    c.arc(18 * s, 0, 26 * s, math.pi, 2 * math.pi)
    c.set_line_width(8)
    c.stroke()
    m = c.get_matrix()
    c.restore()
    # position du bec dans le repere de la scene
    lx, ly = 120 * s, -8 * s
    ct, st = math.cos(tilt), math.sin(tilt)
    return (x + f * (lx * ct - ly * st), y + (lx * st + ly * ct))


def drops(c, sx, sy, tx, ty, t, n=7, a=1.0):
    for i in range(n):
        ph = (t * 1.8 + i / n) % 1.0
        x = sx + (tx - sx) * ph
        y = sy + (ty - sy) * ph + 60 * math.sin(math.pi * ph) * -0.3
        A.SS.ellipse(c, x, y, 7, 11, fill=(0.6, 0.95, 1.0, a), stroke=None)


def pot(c, x, y, s, health, label=True):
    N.plant(c, x, y, s, health=health, label=None)
    if label:
        A.txt(c, "US", x, y - 42 * s, 40 * s, WHITE, INK, 6)


def heart(c, x, y, r, col=PINK):
    c.move_to(x, y + r * 0.9)
    c.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.4, x, y - r * 0.5)
    c.curve_to(x + r * 0.7, y - r * 1.4, x + r * 1.6, y - r * 0.2, x, y + r * 0.9)
    c.close_path()
    A.fill_stroke(c, col, INK, 5)


def hearts(c, lt, delay, pts):
    for i, (hx, hy, r) in enumerate(pts):
        with A.Pop(c, hx, hy, lt, delay + i * 0.12) as ok:
            if ok:
                heart(c, hx, hy - 8 * math.sin(lt * 3 + i), r)


def floor(c):
    A.SS.line(c, [(60, FLOOR), (1020, FLOOR)], 5, (N.PURP[0], N.PURP[1], N.PURP[2], 0.8))


def tag(c, x, y, label, lt, delay, col=WHITE, size=52):
    with A.Pop(c, x, y, lt, delay) as ok:
        if ok:
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(size)
            w = c.text_extents(label)[4] + 50
            A.rrect(c, x - w / 2, y - size * 0.75, w, size * 1.5, 18)
            A.fill_stroke(c, rgb("#0d1130"), INK, 7)
            A.txt(c, label, x, y - 2, size, col, INK, 6)


def sky(c, x, y, day):
    if day:
        A.SS.circle(c, x, y, 46, fill=GOLD, stroke=INK, width=7)
        for i in range(8):
            a = i * math.pi / 4
            A.SS.line(c, [(x + math.cos(a) * 62, y + math.sin(a) * 62), (x + math.cos(a) * 84, y + math.sin(a) * 84)], 8, GOLD)
    else:
        A.SS.circle(c, x, y, 46, fill=ICE, stroke=INK, width=7)
        A.SS.circle(c, x + 24, y - 14, 40, fill=rgb("#13183d"), stroke=None)


def falling_leaves(c, x0, y0, lt, start, n=5):
    for i in range(n):
        u = lt - start - i * 0.35
        if u <= 0:
            continue
        p = min(1.0, u / 1.3)
        lx = x0 + (i - 2) * 40 + 50 * math.sin(u * 4 + i)
        ly = y0 + (FLOOR - 10 - y0) * p
        c.save()
        c.translate(lx, ly)
        c.rotate(u * 3 + i)
        A.SS.ellipse(c, 0, 0, 26, 12, fill=rgb("#7c8a4a"), stroke=INK, width=4)
        c.restore()


def ghost(c, alpha, fn):
    c.push_group()
    fn()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)


# ---------------------------------------------------------------- scenes
def scene(c, sid, lt, t, mode="psy"):
    c.save()
    c.translate(CX, FLOOR)
    c.scale(1.18, 1.18)
    c.translate(-CX, -FLOOR)
    try:
        _scene(c, sid, lt, t)
    finally:
        c.restore()


def _scene(c, sid, lt, t):
    floor(c)
    if sid == "buy":
        man(c, 330, FLOOR, 1.0, "happy", pose="hold", t=t)
        woman(c, 750, FLOOR, 1.0, "happy", pose="hold", t=t, flip=True)
        pot(c, CX, 1130, 1.05, 0.7)
        hearts(c, lt, seg(1, 1.6) + 0.2, [(400, 860, 26), (690, 830, 22), (545, 780, 30)])
    elif sid == "both":
        g = A.eout(lt / 1.8)
        pot(c, CX, FLOOR, 1.3, 0.7 + 0.3 * g)
        man(c, 260, FLOOR, 0.95, "happy", pose="hold", t=t)
        woman(c, 820, FLOOR, 0.95, "happy", pose="hold", t=t, flip=True)
        b1 = can(c, 405, 1095, 1.0)
        b2 = can(c, 675, 1095, 1.0, flip=True)
        drops(c, *b1, CX - 30, 1120, t)
        drops(c, *b2, CX + 30, 1120, t + 0.3)
    elif sid == "busy":
        stop = lt >= seg(1, 1.6)
        pot(c, CX, FLOOR, 1.3, 1.0)
        man(c, 230, FLOOR, 0.95, "neutral" if stop else "happy", pose="hold", t=t)
        b1 = can(c, 375, 1095, 1.0)
        drops(c, *b1, CX - 30, 1120, t)
        if stop:
            sit_woman(c, 850, 1150, 0.85, flip=False, mood="blank")
        else:
            woman(c, 830, FLOOR, 0.95, "happy", pose="hold", t=t, flip=True)
            b2 = can(c, 685, 1095, 1.0, flip=True)
            drops(c, *b2, CX + 30, 1120, t + 0.3)
        if stop:
            tag(c, 850, 760, "BUSY", lt, seg(1, 1.6), col=PINK)
    elif sid == "alone":
        day = 1 + min(29, int(lt / 3.0 * 30))
        sky(c, 880, 760, (day % 2) == 1)
        pot(c, CX, FLOOR, 1.3, 1.0)
        man(c, 260, FLOOR, 0.95, "neutral", pose="hold", t=t)
        b1 = can(c, 405, 1095, 1.0)
        drops(c, *b1, CX - 30, 1120, t)
        ghost(c, 0.45, lambda: sit_woman(c, 870, 1150, 0.8, flip=False, mood="blank"))
        with A.Pop(c, 200, 770, lt, 0.05):
            A.rrect(c, 110, 680, 180, 170, 16)
            A.fill_stroke(c, WHITE, INK, 8)
            c.rectangle(110, 680, 180, 46)
            c.set_source_rgba(*RED)
            c.fill()
            A.rrect(c, 110, 680, 180, 170, 16)
            c.set_line_width(8)
            c.set_source_rgba(*INK)
            c.stroke()
            A.txt(c, "DAY", 200, 702, 34, WHITE, None)
            A.txt(c, str(day), 200, 788, 88, INK, None)
    elif sid == "tired":
        pot(c, CX, FLOOR, 1.3, 1.0)
        # assis sur un seau renverse, l'arrosoir par terre
        A.rrect(c, 190, 1215, 130, 120, 14)
        A.fill_stroke(c, N.DARK, N.CYAN, 7)
        N.sitter(c, 255, 1210, 0.85, flip=False, woman=False, mood="sad", hands=None)
        can(c, 400, 1300, 0.9, tilt=1.4)
        for i in range(3):
            u = (t * 1.2 + i / 3) % 1
            A.SS.ellipse(c, 190 + i * 30, 900 + u * 60, 7, 11, fill=(0.6, 0.95, 1.0, 1 - u), stroke=None)
        sit_woman(c, 860, 1150, 0.8, flip=False, mood="blank")
    elif sid == "dead":
        h = 1.0 - A.eout((lt - 0.3) / 2.0)
        sky(c, 880, 760, False)
        pot(c, CX, FLOOR, 1.3, max(0.0, h))
        falling_leaves(c, CX, 1050, lt, 0.4)
        A.rrect(c, 190, 1215, 130, 120, 14)
        A.fill_stroke(c, N.DARK, N.CYAN, 7)
        N.sitter(c, 255, 1210, 0.85, flip=False, woman=False, mood="sad", hands=None)
        sit_woman(c, 860, 1150, 0.8, flip=False, mood="blank", glow=0.8)
    elif sid == "lookup":
        look = lt >= seg(1, 1.2)
        pot(c, CX, FLOOR, 1.3, 0.0)
        A.rrect(c, 190, 1215, 130, 120, 14)
        A.fill_stroke(c, N.DARK, N.CYAN, 7)
        N.sitter(c, 255, 1210, 0.85, flip=False, woman=False, mood="sad", hands=None)
        if look:
            sit_woman(c, 860, 1150, 0.8, flip=True, mood="shock", laptop=False)
        else:
            sit_woman(c, 860, 1150, 0.8, flip=False, mood="blank")
        if look:
            with A.Pop(c, 760, 820, lt, seg(1, 1.2)) as ok:
                if ok:
                    A.txt(c, "?!", 760, 820, 110, PINK, INK, 8)
    elif sid == "never":
        # retour en arriere : tous les jours ou il arrosait seul (fantomes)
        for k, gx in enumerate((250, 330, 410)):
            a = 0.18 + 0.12 * k
            ghost(c, a, lambda gx=gx: (man(c, gx, FLOOR, 0.9, "neutral", pose="hold", t=t + k)))
        man(c, 250 + 160, FLOOR, 0.9, "neutral", pose="hold", t=t)
        b1 = can(c, 545, 1100, 0.95)
        drops(c, *b1, 700, 1130, t)
        pot(c, 760, FLOOR, 1.3, 0.9 if lt < seg(1, 1.4) else max(0.0, 0.9 - A.eout((lt - seg(1, 1.4)) / 0.8)))
        tag(c, 300, 760, "1 PERSON", lt, seg(1, 1.4), col=GOLD)
    elif sid == "silent":
        broke = lt >= seg(2, 2.2)
        pot(c, CX, FLOOR, 1.3, 0.85 if not broke else 0.5)
        if broke:
            A.rrect(c, 190, 1215, 130, 120, 14)
            A.fill_stroke(c, N.DARK, N.CYAN, 7)
            N.sitter(c, 255, 1210, 0.85, flip=False, woman=False, mood="sad", hands=None)
            can(c, 400, 1300, 0.9, tilt=1.4)
        else:
            man(c, 260, FLOOR, 0.95, "neutral", pose="hold", t=t)
            b1 = can(c, 405, 1095, 1.0)
            drops(c, *b1, CX - 30, 1120, t)
            # sa bulle reste vide : il ne dit rien
            with A.Pop(c, 200, 760, lt, 0.15) as ok:
                if ok:
                    A.rrect(c, 110, 700, 180, 110, 40)
                    A.fill_stroke(c, WHITE, INK, 7)
                    c.move_to(160, 805); c.line_to(150, 850); c.line_to(200, 808); c.close_path()
                    A.fill_stroke(c, WHITE, INK, 7)
                    A.txt(c, "...", 200, 748, 70, INK, None)
        sit_woman(c, 860, 1150, 0.8, flip=False, mood="blank")
    elif sid == "who":
        A.SS.circle(c, CX, 1160, 260, fill=(1, 1, 1, 0.05), stroke=None)
        pot(c, CX, FLOOR, 1.45, 0.0)
        man(c, 250, FLOOR, 0.95, "sad", pose=None, t=t)
        woman(c, 830, FLOOR, 0.95, "sad", pose=None, t=t, flip=True)
        tag(c, 830, 820, "HER?", lt, seg(1, 2.0), col=PINK, size=70)
        tag(c, 250, 820, "HIM?", lt, seg(2, 3.4), col=A.CYAN, size=70)
        tag(c, CX, 720, "BOTH?", lt, seg(3, 5.0), col=GOLD, size=70)
    elif sid == "together":
        g = A.eout((lt - 0.4) / 2.6)
        pot(c, CX, FLOOR, 1.3, g)
        man(c, 260, FLOOR, 0.95, "happy", pose="hold", t=t)
        woman(c, 820, FLOOR, 0.95, "happy", pose="hold", t=t, flip=True)
        b1 = can(c, 405, 1095, 1.0)
        b2 = can(c, 675, 1095, 1.0, flip=True)
        drops(c, *b1, CX - 30, 1120, t)
        drops(c, *b2, CX + 30, 1120, t + 0.3)
        hearts(c, lt, seg(4, 3.6), [(330, 760, 30), (750, 740, 30), (540, 690, 40)])

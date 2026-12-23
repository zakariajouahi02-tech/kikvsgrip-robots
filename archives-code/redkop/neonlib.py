"""Outils communs pour les visuels neon de Red Kop (fond nuit, halo, textes, persos assis)."""
import math, sys
sys.path.insert(0, "/home/claude/proto/niche"); sys.path.insert(0, "/home/claude/proto/stick")
import cairocffi as cairo
import numpy as np
import cv2
import stickstyles as SS
import anim as A
from PIL import Image, ImageDraw, ImageFont

A.THEME = "nuit"
INK, WHITE = SS.rgb("#0a0c1e"), SS.rgb("#ffffff")
CYAN, MAG, PURP = SS.rgb("#3ee8ff"), SS.rgb("#ff4fd8"), SS.rgb("#9b6bff")
GOLD, GREEN = SS.rgb("#ffd43b"), SS.rgb("#4cff9a")
DARK = (0.06, 0.07, 0.2, 1)
ANTON, POP = A.ANTON, A.POP


def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def arr(s):
    s.flush()
    h, w = s.get_height(), s.get_width()
    return np.ndarray((h, w, 4), np.uint8, buffer=s.get_data()).copy()


def fond(w, h, cx=0.5, cy=0.45):
    s, c = surf(w, h)
    g = cairo.RadialGradient(w * cx, h * cy, 40, w * cx, h * cy, max(w, h) * 0.75)
    g.add_color_stop_rgba(0, *SS.rgb("#1f2f78"))
    g.add_color_stop_rgba(1, *SS.rgb("#050816"))
    c.set_source(g)
    c.paint()
    c.set_source_rgba(0.4, 0.6, 1, 0.07)
    for i in range(0, w, 54):
        c.rectangle(i, 0, 1.5, h)
    for i in range(0, h, 54):
        c.rectangle(0, i, w, 1.5)
    c.fill()
    return arr(s)[:, :, :3].astype(np.uint8)


def compose(base, layer, glow=1.0, rad=26):
    h, w = base.shape[:2]
    small = cv2.resize(layer[:, :, :3], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    k = max(3, (rad // 4) | 1)
    halo = cv2.GaussianBlur(small, (0, 0), k / 2)
    halo = cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR)
    out = cv2.addWeighted(base, 1.0, halo, glow, 0)
    a = layer[:, :, 3:4].astype(np.uint16)
    out = (out.astype(np.uint16) * (255 - a) // 255 + layer[:, :, :3].astype(np.uint16)).clip(0, 255)
    return out.astype(np.uint8)


def nstroke(c, cols, width, x0=0, y0=0, x1=1, y1=1):
    if len(cols) == 1:
        c.set_source_rgba(*cols[0])
    else:
        g = cairo.LinearGradient(x0, y0, x1, y1)
        for i, col in enumerate(cols):
            g.add_color_stop_rgba(i / (len(cols) - 1), *col)
        c.set_source(g)
    c.set_line_width(width)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def text_layer(w, h, items):
    """items: (texte, x, y, taille, couleur RGB, police)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (t, x, y, size, col, font) in items:
        f = ImageFont.truetype(font, size)
        while d.textlength(t, font=f) > w - 80:
            size -= 4
            f = ImageFont.truetype(font, size)
        d.text((x, y), t, font=f, fill=col + (255,), anchor="mm", stroke_width=max(4, size // 16),
               stroke_fill=(10, 12, 30, 255))
    a = np.array(im)
    bgra = a[:, :, [2, 1, 0, 3]].astype(np.uint16)
    bgra[:, :, :3] = bgra[:, :, :3] * bgra[:, :, 3:4] // 255
    return bgra.astype(np.uint8)


# ---------------------------------------------------------------- persos
def limb(c, pts, s):
    SS.line(c, pts, 22 * s, INK)
    SS.line(c, pts, 12 * s, WHITE)


def head(c, x, y, s, mood="neutral", woman=False, flip=False, look=None):
    R = 72 * s
    if woman:  # chignon derriere la tete
        bx = x - (1 if not flip else -1) * R * 0.55
        SS.circle(c, bx, y - R * 0.95, R * 0.42, fill=SS.rgb("#2a1f4a"), stroke=INK, width=8 * s)
    SS.circle(c, x, y, R, fill=WHITE, stroke=INK, width=11 * s)
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    if mood == "blank":  # regard vide, yeux baisses vers le cell, bouche plate
        for ex in (-0.32, 0.32):
            SS.circle(c, R * (ex + 0.12), R * 0.12, R * 0.11, fill=INK)
            SS.line(c, [(R * (ex - 0.06), -R * 0.02), (R * (ex + 0.3), -R * 0.02)], 5 * s, INK)
        SS.line(c, [(-R * 0.12, R * 0.48), (R * 0.28, R * 0.48)], 6 * s, INK)
    else:
        SS.face(c, 0, 0, R, mood, INK, WHITE, MAG, eye="big")
    c.restore()
    if woman:  # frange
        c.save()
        c.translate(x, y)
        if flip:
            c.scale(-1, 1)
        c.move_to(-R * 1.0, -R * 0.15)
        c.curve_to(-R * 0.9, -R * 1.25, R * 0.95, -R * 1.25, R * 1.0, -R * 0.25)
        c.curve_to(R * 0.5, -R * 0.75, -R * 0.3, -R * 0.8, -R * 1.0, -R * 0.15)
        c.close_path()
        c.set_source_rgba(*SS.rgb("#2a1f4a"))
        c.fill_preserve()
        c.set_source_rgba(*INK)
        c.set_line_width(8 * s)
        c.stroke()
        c.restore()
    return R


def phone(c, x, y, s, ang=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    A.rrect(c, -22 * s, -38 * s, 44 * s, 76 * s, 9 * s)
    c.set_source_rgba(*INK)
    c.fill_preserve()
    c.set_source_rgba(*CYAN)
    c.set_line_width(5 * s)
    c.stroke()
    A.rrect(c, -15 * s, -29 * s, 30 * s, 56 * s, 5 * s)
    c.set_source_rgba(0.55, 0.95, 1.0, 1)
    c.fill()
    c.restore()


def sitter(c, x, y, s=1.0, flip=False, woman=False, mood="neutral", hands=None, sleepy=False):
    """Assis, hanche en (x, y). hands: 'phone' (cell devant le visage), 'lap', None."""
    f = -1 if flip else 1
    P = lambda dx, dy: (x + f * dx * s, y + dy * s)  # noqa: E731
    # jambes : cuisse vers l'avant, mollet vers le bas
    for k in (0, 1):
        o = k * 10
        limb(c, [P(0, 0), P(120 - o, 8), P(128 - o, 140)], s)
    # robe pour elle
    if woman:
        c.move_to(*P(-30, -150))
        c.line_to(*P(30, -150))
        c.line_to(*P(115, 22))
        c.line_to(*P(-30, 22))
        c.close_path()
        c.set_source_rgba(*SS.rgb("#ff4fa8"))
        c.fill_preserve()
        c.set_source_rgba(*INK)
        c.set_line_width(8 * s)
        c.stroke()
    limb(c, [P(0, 0), P(-6, -170)], s)
    hx, hy = P(14 if hands == "phone" else -6, -270 + (12 if hands == "phone" else 0))
    if hands == "phone":
        limb(c, [P(-6, -150), P(40, -90), P(80, -175)], s)
        limb(c, [P(-6, -150), P(30, -110), P(70, -170)], s)
        phone(c, *P(80, -190), s * 1.05, ang=f * 0.25)
    elif hands == "lap":
        limb(c, [P(-6, -150), P(30, -80), P(90, -10)], s)
        limb(c, [P(-6, -150), P(20, -90), P(80, -15)], s)
    else:
        limb(c, [P(-6, -150), P(-30, -80), P(-35, -10)], s)
        limb(c, [P(-6, -150), P(30, -85), P(60, -20)], s)
    head(c, hx, hy, s, mood=mood, woman=woman, flip=flip)
    return (hx, hy)


def plant(c, x, y, s=1.0, health=1.0, label="US"):
    """Pot neon (x, y = bas du pot). health 1 = belle plante, 0 = fanee."""
    # pot
    c.move_to(x - 70 * s, y - 80 * s)
    c.line_to(x + 70 * s, y - 80 * s)
    c.line_to(x + 52 * s, y)
    c.line_to(x - 52 * s, y)
    c.close_path()
    c.set_source_rgba(*DARK)
    c.fill_preserve()
    nstroke(c, [MAG, PURP], 7 * s, x - 70 * s, y - 80 * s, x + 70 * s, y)
    # tige + feuilles
    droop = 1 - health
    top = (x + 60 * droop * s, y - (250 - 110 * droop) * s)
    c.move_to(x, y - 78 * s)
    c.curve_to(x, y - 130 * s, top[0] - 10 * s, top[1] + 40 * s, top[0], top[1])
    nstroke(c, [GREEN], 9 * s)
    for i, (fy, side) in enumerate(((0.25, -1), (0.45, 1), (0.68, -1), (0.9, 1))):
        if health < (i + 1) * 0.22 - 0.1:
            continue
        px = x + (top[0] - x) * fy
        py = (y - 78 * s) + (top[1] - (y - 78 * s)) * fy
        ang = side * (0.6 + 1.2 * droop)
        c.save()
        c.translate(px, py)
        c.rotate(ang + (math.pi / 2 if side < 0 else -math.pi / 2) * 0.3)
        c.move_to(0, 0)
        c.curve_to(side * 30 * s, -45 * s, side * 95 * s, -40 * s, side * 110 * s, 0)
        c.curve_to(side * 80 * s, 26 * s, side * 26 * s, 20 * s, 0, 0)
        c.close_path()
        g = 0.55 + 0.45 * health
        c.set_source_rgba(0.12 * g, 0.75 * g, 0.42 * g + 0.1 * droop, 1)
        c.fill_preserve()
        nstroke(c, [GREEN if health > 0.4 else SS.rgb("#9aa36b")], 5 * s)
        c.restore()
    if label:
        c.select_font_face("Anton")
        f = ImageFont.truetype(ANTON, int(46 * s))
        return label
    return None


def brain_neon(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sx in (-1, 1):
        c.move_to(0, -95)
        c.curve_to(sx * 70, -125, sx * 150, -80, sx * 140, -10)
        c.curve_to(sx * 160, 50, sx * 100, 105, sx * 30, 90)
        c.curve_to(sx * 10, 95, 0, 80, 0, 70)
        c.close_path()
        c.set_source_rgba(*DARK)
        c.fill_preserve()
        nstroke(c, [CYAN, PURP, MAG], 11, -150, -100, 150, 100)
    for (px, py, r, a0, a1) in ((-75, -40, 35, 200, 380), (-60, 30, 30, 160, 340), (75, -45, 35, 160, 340),
                                (60, 25, 30, 200, 380), (-105, 5, 22, 250, 420), (105, 0, 22, 120, 290)):
        c.new_path()
        c.arc(px, py, r, math.radians(a0), math.radians(a1))
        nstroke(c, [CYAN, PURP, MAG], 8, -150, -100, 150, 100)
    c.move_to(0, -90)
    c.line_to(0, 75)
    nstroke(c, [CYAN, MAG], 8, 0, -90, 0, 75)
    c.restore()

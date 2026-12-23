#!/usr/bin/env python3
"""3 styles de personnage pour la page psychologie, dessines au code (cairo) :
A « encre » (fond papier, trait noir epais, grands yeux), B « bean » (2.5D colore, sweat), C « neon » (fond nuit, trait lumineux).
Chaque planche : 4 emotions + une scene d'exemple « Why you're always broke »."""
import math

import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

# ---------------------------------------------------------------- poses (pixels, pieds a (0,0), y vers le bas)
# chaque bras : (coude, main) ; chaque jambe : (genou, pied) ; tilt de la tete en degres
POSES = {
    "neutral": dict(arms=[((-55, -205), (-70, -140)), ((60, -250), (95, -330))],
                    legs=[((-30, -75), (-45, 0)), ((30, -75), (45, 0))], tilt=-4),
    "happy": dict(arms=[((-70, -300), (-95, -385)), ((70, -300), (95, -385))],
                  legs=[((-35, -75), (-60, -5)), ((35, -75), (60, -5))], tilt=0),
    "shock": dict(arms=[((-85, -250), (-50, -330)), ((85, -250), (50, -330))],
                  legs=[((-40, -70), (-30, 0)), ((40, -70), (30, 0))], tilt=0),
    "think": dict(arms=[((-50, -200), (-60, -135)), ((55, -225), (20, -305))],
                  legs=[((-25, -75), (-35, 0)), ((25, -80), (30, 0))], tilt=8),
    "sad": dict(arms=[((-50, -200), (-55, -140)), ((70, -235), (120, -250))],
                legs=[((-25, -75), (-35, 0)), ((25, -75), (35, 0))], tilt=10),
}
SHOULDER, HIP, NECK = (0, -265), (0, -150), (0, -290)


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def to_pil(s):
    buf = bytes(s.get_data())
    im = Image.frombuffer("RGBA", (s.get_width(), s.get_height()), buf, "raw", "BGRA", 0, 1)
    return im.copy()


def rgb(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def line(c, pts, width, col, cap=cairo.LINE_CAP_ROUND):
    c.set_line_cap(cap)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(width)
    c.set_source_rgba(*col)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.stroke()


def circle(c, x, y, r, fill=None, stroke=None, width=0):
    c.arc(x, y, r, 0, 2 * math.pi)
    if fill:
        c.set_source_rgba(*fill)
        c.fill_preserve() if stroke else c.fill()
    if stroke:
        c.set_line_width(width)
        c.set_source_rgba(*stroke)
        c.stroke()


def ellipse(c, x, y, rx, ry, fill=None, stroke=None, width=0, rot=0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    if fill:
        c.set_source_rgba(*fill)
        c.fill_preserve() if stroke else c.fill()
    if stroke:
        c.set_line_width(width)
        c.set_source_rgba(*stroke)
        c.stroke()


# ---------------------------------------------------------------- visage commun
def face(c, hx, hy, R, mood, ink, white, accent, eye="dot"):
    ex = R * 0.36
    ey = hy - R * 0.08
    # sourcils
    if mood == "shock":
        for s in (-1, 1):
            line(c, [(hx + s * ex - 16, ey - R * 0.5), (hx + s * ex + 16, ey - R * 0.58)], 7, ink)
    elif mood == "think":
        line(c, [(hx - ex - 15, ey - R * 0.42), (hx - ex + 15, ey - R * 0.40)], 7, ink)
        line(c, [(hx + ex - 15, ey - R * 0.56), (hx + ex + 15, ey - R * 0.46)], 7, ink)
    elif mood == "sad":
        for s in (-1, 1):
            line(c, [(hx + s * ex - s * 16, ey - R * 0.38), (hx + s * ex + s * 14, ey - R * 0.48)], 7, ink)
    elif mood == "happy":
        for s in (-1, 1):
            c.set_line_width(7)
            c.set_source_rgba(*ink)
            c.arc(hx + s * ex, ey - R * 0.30, 16, math.radians(200), math.radians(340))
            c.stroke()
    # yeux
    if mood == "happy":
        for s in (-1, 1):
            c.set_line_width(8)
            c.set_source_rgba(*ink)
            c.arc(hx + s * ex, ey + 6, 14, math.radians(200), math.radians(340))
            c.stroke()
    elif mood == "shock":
        for s in (-1, 1):
            ellipse(c, hx + s * ex, ey, 19, 24, fill=white, stroke=ink, width=5)
            circle(c, hx + s * ex, ey + 2, 6, fill=ink)
    else:
        look = (6, -6) if mood == "think" else (0, 0)
        for s in (-1, 1):
            if eye == "big":
                ellipse(c, hx + s * ex, ey, 16, 21, fill=white, stroke=ink, width=5)
                circle(c, hx + s * ex + look[0], ey + 3 + look[1], 9, fill=ink)
                circle(c, hx + s * ex + look[0] + 3, ey - 1 + look[1], 3, fill=white)
            else:
                ellipse(c, hx + s * ex + look[0] * 0.5, ey + look[1] * 0.5, 11, 15, fill=ink)
                circle(c, hx + s * ex + 3 + look[0] * 0.5, ey - 5 + look[1] * 0.5, 4, fill=white)
    # joues
    if mood in ("happy", "neutral"):
        for s in (-1, 1):
            ellipse(c, hx + s * R * 0.58, hy + R * 0.22, 14, 8, fill=accent[:3] + (0.45,))
    # bouche
    my = hy + R * 0.38
    c.set_source_rgba(*ink)
    if mood == "happy":
        c.move_to(hx - 26, my - 8)
        c.curve_to(hx - 20, my + 30, hx + 20, my + 30, hx + 26, my - 8)
        c.close_path()
        c.set_source_rgba(*ink)
        c.fill()
        ellipse(c, hx, my + 12, 10, 6, fill=rgb("#ff6b7a"))
    elif mood == "shock":
        ellipse(c, hx, my + 4, 11, 15, fill=ink)
    elif mood == "sad":
        c.set_line_width(7)
        c.arc(hx, my + 16, 16, math.radians(215), math.radians(325))
        c.stroke()
    elif mood == "think":
        line(c, [(hx - 12, my + 2), (hx + 14, my - 2)], 7, ink)
    else:
        c.set_line_width(7)
        c.arc(hx, my - 12, 18, math.radians(35), math.radians(145))
        c.stroke()


# ---------------------------------------------------------------- style A : encre
def char_ink(c, x, y, mood, s=1.0):
    P = POSES[mood]
    ink, white, acc = rgb("#1b1b25"), rgb("#ffffff"), rgb("#ff7a59")
    T = lambda p: (x + p[0] * s, y + p[1] * s)  # noqa: E731
    lw = 13 * s
    line(c, [T(NECK), T(HIP)], lw, ink)
    for (e, h) in P["arms"]:
        line(c, [T(SHOULDER), T(e), T(h)], lw, ink)
        circle(c, *T(h), 9 * s, fill=ink)
    for (k, f) in P["legs"]:
        line(c, [T(HIP), T(k), T(f)], lw, ink)
        line(c, [T(f), (T(f)[0] + (12 if f[0] > 0 else -12) * s, T(f)[1])], lw, ink)
    R = 70 * s
    hx, hy = T((0, -290 - 68))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(P["tilt"]))
    circle(c, 0, 0, R, fill=white, stroke=ink, width=10 * s)
    face(c, 0, 0, R, mood, ink, white, acc, eye="big")
    c.restore()


# ---------------------------------------------------------------- style B : bean 2.5D
def char_bean(c, x, y, mood, s=1.0):
    P = POSES[mood]
    ink = rgb("#2a2440")
    skin, shirt, pants, white = rgb("#fff1e0"), rgb("#ff8a3d"), rgb("#3d4a7a"), rgb("#ffffff")
    T = lambda p: (x + p[0] * s, y + p[1] * s)  # noqa: E731
    ellipse(c, x, y + 6 * s, 70 * s, 14 * s, fill=(0, 0, 0, 0.15))
    for (k, f) in P["legs"]:
        line(c, [T((HIP[0] + (10 if f[0] > 0 else -10), HIP[1])), T(k), T(f)], 34 * s, ink)
        line(c, [T((HIP[0] + (10 if f[0] > 0 else -10), HIP[1])), T(k), T(f)], 24 * s, pants)
        ellipse(c, T(f)[0] + (10 if f[0] > 0 else -10) * s, T(f)[1] - 4 * s, 22 * s, 12 * s, fill=ink)
    for (e, h) in P["arms"]:
        line(c, [T((0, -250)), T(e), T(h)], 34 * s, ink)
        line(c, [T((0, -250)), T(e), T(h)], 24 * s, shirt)
        circle(c, *T(h), 15 * s, fill=skin, stroke=ink, width=5 * s)
    # torse : sweat arrondi avec lumiere en haut a gauche
    tx, ty = T((0, -205))
    c.save()
    c.translate(tx, ty)
    c.scale(1, 1.18)
    c.arc(0, 0, 62 * s, 0, 2 * math.pi)
    c.restore()
    g = cairo.LinearGradient(tx - 60 * s, ty - 70 * s, tx + 60 * s, ty + 70 * s)
    g.add_color_stop_rgba(0, *rgb("#ffa966"))
    g.add_color_stop_rgba(1, *rgb("#f0702a"))
    c.set_source(g)
    c.fill_preserve()
    c.set_line_width(6 * s)
    c.set_source_rgba(*ink)
    c.stroke()
    line(c, [T((-18, -248)), T((0, -230)), T((18, -248))], 6 * s, ink)
    R = 86 * s
    hx, hy = T((0, -300 - 70))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(P["tilt"]))
    c.save()
    c.scale(1.0, 0.92)
    c.arc(0, 0, R, 0, 2 * math.pi)
    c.restore()
    g = cairo.RadialGradient(-R * 0.35, -R * 0.45, R * 0.1, 0, 0, R * 1.1)
    g.add_color_stop_rgba(0, *rgb("#ffffff"))
    g.add_color_stop_rgba(1, *rgb("#ffe2c2"))
    c.set_source(g)
    c.fill_preserve()
    c.set_line_width(7 * s)
    c.set_source_rgba(*ink)
    c.stroke()
    # meche de cheveux
    c.move_to(-R * 0.55, -R * 0.62)
    c.curve_to(-R * 0.2, -R * 1.15, R * 0.4, -R * 1.05, R * 0.62, -R * 0.6)
    c.curve_to(R * 0.25, -R * 0.82, -R * 0.15, -R * 0.78, -R * 0.55, -R * 0.62)
    c.set_source_rgba(*rgb("#5a3b2e"))
    c.fill_preserve()
    c.set_source_rgba(*ink)
    c.set_line_width(5 * s)
    c.stroke()
    face(c, 0, 4, R * 0.95, mood, ink, white, rgb("#ff6b8a"), eye="dot")
    c.restore()


# ---------------------------------------------------------------- style C : neon
def char_neon(c, x, y, mood, s=1.0, col=None):
    P = POSES[mood]
    col = col or rgb("#ffffff")
    T = lambda p: (x + p[0] * s, y + p[1] * s)  # noqa: E731
    lw = 11 * s
    line(c, [T(NECK), T(HIP)], lw, col)
    for (e, h) in P["arms"]:
        line(c, [T(SHOULDER), T(e), T(h)], lw, col)
    for (k, f) in P["legs"]:
        line(c, [T(HIP), T(k), T(f)], lw, col)
    R = 68 * s
    hx, hy = T((0, -290 - 66))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(P["tilt"]))
    circle(c, 0, 0, R, fill=rgb("#0d1330"), stroke=col, width=10 * s)
    face(c, 0, 0, R, mood, col, rgb("#0d1330"), rgb("#ff4fd8"), eye="dot")
    c.restore()


STYLES = {
    "A": ("A  ·  ENCRE", "Fond papier, trait noir épais, grands yeux", char_ink),
    "B": ("B  ·  BEAN 2.5D", "Personnage coloré, sweat, ombres douces", char_bean),
    "C": ("C  ·  NÉON", "Fond nuit, trait lumineux, ambiance « cerveau »", char_neon),
}
MOODS = [("neutral", "NEUTRE"), ("happy", "CONTENT"), ("shock", "CHOQUÉ"), ("think", "RÉFLÉCHIT")]


def background(key):
    s, c = surface()
    if key == "A":
        c.set_source_rgba(*rgb("#f6f1e6"))
        c.paint()
        c.set_source_rgba(0, 0, 0, 0.035)
        for i in range(0, H, 46):
            c.rectangle(0, i, W, 2)
        c.fill()
    elif key == "B":
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, *rgb("#bfe6ff"))
        g.add_color_stop_rgba(1, *rgb("#d9f7e8"))
        c.set_source(g)
        c.paint()
        for (x, y, r, a) in ((140, 180, 120, .35), (930, 260, 160, .3), (820, 1180, 200, .25), (160, 1050, 140, .3)):
            circle(c, x, y, r, fill=(1, 1, 1, a))
    else:
        g = cairo.RadialGradient(W / 2, H * 0.35, 50, W / 2, H * 0.5, H * 0.8)
        g.add_color_stop_rgba(0, *rgb("#1c2a6b"))
        g.add_color_stop_rgba(1, *rgb("#070a1c"))
        c.set_source(g)
        c.paint()
        c.set_source_rgba(0.4, 0.6, 1, 0.07)
        for i in range(0, W, 54):
            c.rectangle(i, 0, 1.5, H)
        for i in range(0, H, 54):
            c.rectangle(0, i, W, 1.5)
        c.fill()
    return to_pil(s)


def layer(draw_fn):
    s, c = surface()
    draw_fn(c)
    return to_pil(s)


def glow(im, col=(80, 220, 255), radius=14, strength=2):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(radius))
    g = Image.new("RGBA", im.size, col + (0,))
    g.putalpha(a.point(lambda v: min(255, v * strength)))
    return g


def text(im, xy, s, size, fill, font=FONT, anchor="mm", stroke=0, stroke_fill=None):
    d = ImageDraw.Draw(im)
    d.text(xy, s, font=ImageFont.truetype(font, size), fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=stroke_fill)


def scene(key, im):
    """Scene d'exemple : le bonhomme triste avec un portefeuille vide, les pieces s'envolent."""
    dark = key == "C"
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    box = (50, 700, 1030, 1300)
    if key == "A":
        d.rounded_rectangle(box, 36, fill=(255, 255, 255, 255), outline=(27, 27, 37, 255), width=8)
    elif key == "B":
        d.rounded_rectangle((box[0] + 8, box[1] + 14, box[2] + 8, box[3] + 14), 40, fill=(42, 36, 64, 60))
        d.rounded_rectangle(box, 40, fill=(255, 250, 240, 255), outline=(42, 36, 64, 255), width=7)
    else:
        d.rounded_rectangle(box, 36, fill=(10, 14, 40, 235), outline=(80, 220, 255, 255), width=4)
    im.alpha_composite(panel)
    # titre facon miniature
    if key == "A":
        d = ImageDraw.Draw(im)
        d.rectangle((110, 748, 640, 820), fill=(255, 214, 64, 255))
        text(im, (120, 785), "WHY YOU'RE", 70, (27, 27, 37), anchor="lm")
        d.rectangle((110, 838, 760, 910), fill=(255, 214, 64, 255))
        text(im, (120, 875), "ALWAYS BROKE", 70, (27, 27, 37), anchor="lm")
    elif key == "B":
        text(im, (120, 785), "WHY YOU'RE", 72, (255, 138, 61), anchor="lm", stroke=6, stroke_fill=(42, 36, 64))
        text(im, (120, 875), "ALWAYS BROKE", 72, (255, 255, 255), anchor="lm", stroke=6, stroke_fill=(42, 36, 64))
    else:
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        text(t, (120, 785), "WHY YOU'RE", 72, (255, 255, 255), anchor="lm")
        text(t, (120, 875), "ALWAYS BROKE", 72, (255, 79, 216), anchor="lm", stroke=3, stroke_fill=(40, 8, 40))
        im.alpha_composite(glow(t, (255, 79, 216), 9, 1.1))
        im.alpha_composite(t)

    def draw(c):
        fn = STYLES[key][2]
        fn(c, 300, 1268, "sad", 0.74)
        # portefeuille vide dans la main droite
        wx, wy = 300 + 120 * 0.74, 1268 - 250 * 0.74
        outline = rgb("#ffffff") if dark else rgb("#2a2440")
        c.save()
        c.translate(wx + 20, wy - 10)
        c.rotate(math.radians(-18))
        c.rectangle(-10, -38, 92, 64)
        c.set_source_rgba(*rgb("#9b5e3c"))
        c.fill_preserve()
        c.set_line_width(6)
        c.set_source_rgba(*outline)
        c.stroke()
        c.rectangle(-10, -38, 92, 22)
        c.set_source_rgba(*rgb("#7a4529"))
        c.fill_preserve()
        c.set_source_rgba(*outline)
        c.stroke()
        c.restore()
        # pieces qui s'envolent
        for i, (px, py, r) in enumerate(((520, 1040, 26), (630, 985, 22), (740, 1040, 30), (850, 975, 24), (930, 1085, 20))):
            circle(c, px, py, r, fill=rgb("#ffcf3a"), stroke=outline, width=5)
            c.set_source_rgba(*outline)
            c.set_line_width(4)
            c.move_to(px, py - r * 0.5)
            c.line_to(px, py + r * 0.5)
            c.stroke()
            line(c, [(px - r - 30, py + 6), (px - r - 8, py + 2)], 5, outline[:3] + (0.5,))
        # bulle de pensee
        if not dark:
            pass
    lay = layer(draw)
    if dark:
        im.alpha_composite(glow(lay, (80, 220, 255), 12, 2))
    im.alpha_composite(lay)
    text(im, (760, 1210), "$0.00", 64, (230, 57, 70) if not dark else (255, 79, 216), stroke=4,
         stroke_fill=(255, 255, 255) if not dark else (10, 14, 40))


def sheet(key):
    title, sub, fn = STYLES[key]
    dark = key == "C"
    im = background(key)
    ink = (255, 255, 255) if dark else (27, 27, 37)
    text(im, (540, 62), title, 64, ink)
    text(im, (540, 118), sub, 30, (190, 205, 255) if dark else (90, 90, 110), font=POP)
    xs = [150, 410, 670, 930]

    def draw(c):
        for x, (m, _) in zip(xs, MOODS):
            fn(c, x, 600, m, 0.92)
        # bulle de pensee pour « reflechit »
        col = rgb("#ffffff") if dark else rgb("#1b1b25")
        fill = rgb("#0d1330") if dark else rgb("#ffffff")
        for (bx, by, r) in ((990, 205, 9), (1010, 180, 13)):
            circle(c, bx, by, r, fill=fill, stroke=col, width=4)
        ellipse(c, 1000, 140, 40, 30, fill=fill, stroke=col, width=5)
        # goutte de sueur pour « choque »
        c.move_to(745, 205)
        c.curve_to(732, 228, 735, 245, 748, 245)
        c.curve_to(760, 245, 762, 228, 745, 205)
        c.set_source_rgba(*rgb("#59c7ff"))
        c.fill()
        # etincelles pour « content »
        for (sx, sy) in ((330, 190), (500, 200)):
            line(c, [(sx - 14, sy), (sx + 14, sy)], 5, rgb("#ffc53a"))
            line(c, [(sx, sy - 14), (sx, sy + 14)], 5, rgb("#ffc53a"))
    lay = layer(draw)
    if dark:
        im.alpha_composite(glow(lay, (80, 220, 255), 14, 2))
    im.alpha_composite(lay)
    text(im, (1000, 142), "?", 44, ink)
    for x, (_, lab) in zip(xs, MOODS):
        text(im, (x, 650), lab, 34, ink)
    scene(key, im)
    return im.convert("RGB")


if __name__ == "__main__":
    for k in STYLES:
        sheet(k).save(f"/home/claude/Style {k} - bonhomme.jpg", quality=92)
    print("ok")


# ---------------------------------------------------------------- style D : encre + neon (personnage A en autocollant sur la nuit)
def char_hybrid(c, x, y, mood, s=1.0):
    P = POSES[mood]
    ink, white, acc = rgb("#11121c"), rgb("#ffffff"), rgb("#ff4fd8")
    T = lambda p: (x + p[0] * s, y + p[1] * s)  # noqa: E731
    segs = [[T(NECK), T(HIP)]]
    segs += [[T(SHOULDER), T(e), T(h)] for (e, h) in P["arms"]]
    segs += [[T(HIP), T(k), T(f)] for (k, f) in P["legs"]]
    for sg in segs:
        line(c, sg, 22 * s, ink)
    for sg in segs:
        line(c, sg, 12 * s, white)
    for (e, h) in P["arms"]:
        circle(c, *T(h), 10 * s, fill=white, stroke=ink, width=5 * s)
    R = 72 * s
    hx, hy = T((0, -290 - 70))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(P["tilt"]))
    circle(c, 0, 0, R, fill=white, stroke=ink, width=11 * s)
    face(c, 0, 0, R, mood, ink, white, acc, eye="big")
    c.restore()


def sheet_hybrid():
    im = background("C")
    text(im, (540, 62), "D  ·  ENCRE + NÉON", 64, (255, 255, 255))
    text(im, (540, 118), "Le personnage A sur la nuit du C, accents néon", 30, (190, 205, 255), font=POP)
    xs = [150, 410, 670, 930]

    def draw(c):
        for x, (m, _) in zip(xs, MOODS):
            char_hybrid(c, x, 600, m, 0.92)
        for (bx, by, r) in ((990, 205, 9), (1010, 180, 13)):
            circle(c, bx, by, r, fill=rgb("#ffffff"), stroke=rgb("#11121c"), width=4)
        ellipse(c, 1000, 140, 40, 30, fill=rgb("#ffffff"), stroke=rgb("#11121c"), width=5)
        c.move_to(745, 205)
        c.curve_to(732, 228, 735, 245, 748, 245)
        c.curve_to(760, 245, 762, 228, 745, 205)
        c.set_source_rgba(*rgb("#59c7ff"))
        c.fill()
        for (sx, sy) in ((330, 190), (500, 200)):
            line(c, [(sx - 14, sy), (sx + 14, sy)], 5, rgb("#ffc53a"))
            line(c, [(sx, sy - 14), (sx, sy + 14)], 5, rgb("#ffc53a"))
    lay = layer(draw)
    im.alpha_composite(glow(lay, (80, 220, 255), 16, 1.4))
    im.alpha_composite(lay)
    text(im, (1000, 142), "?", 44, (17, 18, 28))
    for x, (_, lab) in zip(xs, MOODS):
        text(im, (x, 650), lab, 34, (255, 255, 255))
    # scene : meme panneau que C, personnage D
    STYLES["D"] = ("", "", char_hybrid)
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((50, 700, 1030, 1300), 36, fill=(10, 14, 40, 235),
                                           outline=(80, 220, 255, 255), width=4)
    im.alpha_composite(panel)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text(t, (120, 785), "WHY YOU'RE", 72, (255, 255, 255), anchor="lm")
    text(t, (120, 875), "ALWAYS BROKE", 72, (255, 79, 216), anchor="lm", stroke=3, stroke_fill=(40, 8, 40))
    im.alpha_composite(glow(t, (255, 79, 216), 9, 1.1))
    im.alpha_composite(t)

    def draw2(c):
        char_hybrid(c, 300, 1268, "sad", 0.74)
        wx, wy = 300 + 120 * 0.74, 1268 - 250 * 0.74
        c.save()
        c.translate(wx + 20, wy - 10)
        c.rotate(math.radians(-18))
        c.rectangle(-10, -38, 92, 64)
        c.set_source_rgba(*rgb("#9b5e3c"))
        c.fill_preserve()
        c.set_line_width(6)
        c.set_source_rgba(*rgb("#11121c"))
        c.stroke()
        c.restore()
        for (px, py, r) in ((520, 1040, 26), (630, 985, 22), (740, 1040, 30), (850, 975, 24), (930, 1085, 20)):
            circle(c, px, py, r, fill=rgb("#ffcf3a"), stroke=rgb("#11121c"), width=5)
            c.set_source_rgba(*rgb("#11121c"))
            c.set_line_width(4)
            c.move_to(px, py - r * 0.5)
            c.line_to(px, py + r * 0.5)
            c.stroke()
    lay = layer(draw2)
    im.alpha_composite(glow(lay, (255, 207, 58), 12, 1.2))
    im.alpha_composite(lay)
    text(im, (760, 1210), "$0.00", 64, (255, 79, 216), stroke=4, stroke_fill=(10, 14, 40))
    return im.convert("RGB")

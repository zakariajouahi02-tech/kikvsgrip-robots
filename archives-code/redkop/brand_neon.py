"""Red Kop : photo de profil + couverture en style neon (meme univers que les reels « nuit »)."""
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
ANTON, POP = A.ANTON, A.POP
OUT = "/home/claude/redkop/"


def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def arr(s):
    s.flush()
    h, w = s.get_height(), s.get_width()
    a = np.ndarray((h, w, 4), np.uint8, buffer=s.get_data()).copy()
    return a  # BGRA premultiplie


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
    """layer BGRA premultiplie -> halo flou (a quart de taille) + couche nette."""
    h, w = base.shape[:2]
    small = cv2.resize(layer[:, :, :3], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    k = max(3, (rad // 4) | 1)
    halo = cv2.GaussianBlur(small, (0, 0), k / 2)
    halo = cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR)
    out = cv2.addWeighted(base, 1.0, halo, glow, 0)
    a = layer[:, :, 3:4].astype(np.uint16)
    out = (out.astype(np.uint16) * (255 - a) // 255 + layer[:, :, :3].astype(np.uint16)).clip(0, 255)
    return out.astype(np.uint8)


def neon_stroke(c, cols, width, x0, y0, x1, y1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, col in enumerate(cols):
        g.add_color_stop_rgba(i / (len(cols) - 1), *col)
    c.set_source(g)
    c.set_line_width(width)
    c.stroke()


def brain_neon(c, x, y, s=1.0):
    """Cerveau en traits neon (degrade cyan -> violet -> rose), interieur sombre."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sx in (-1, 1):
        c.move_to(0, -95)
        c.curve_to(sx * 70, -125, sx * 150, -80, sx * 140, -10)
        c.curve_to(sx * 160, 50, sx * 100, 105, sx * 30, 90)
        c.curve_to(sx * 10, 95, 0, 80, 0, 70)
        c.close_path()
        c.set_source_rgba(0.06, 0.07, 0.2, 1)
        c.fill_preserve()
        neon_stroke(c, [CYAN, PURP, MAG], 11, -150, -100, 150, 100)
    for (px, py, r, a0, a1) in ((-75, -40, 35, 200, 380), (-60, 30, 30, 160, 340), (75, -45, 35, 160, 340),
                                (60, 25, 30, 200, 380), (-105, 5, 22, 250, 420), (105, 0, 22, 120, 290)):
        c.new_path()
        c.arc(px, py, r, math.radians(a0), math.radians(a1))
        neon_stroke(c, [CYAN, PURP, MAG], 8, -150, -100, 150, 100)
    c.move_to(0, -90)
    c.line_to(0, 75)
    neon_stroke(c, [CYAN, MAG], 8, 0, -90, 0, 75)
    c.restore()


def bubble_dots(c, pts):
    for (bx, by, r) in pts:
        SS.circle(c, bx, by, r, fill=SS.rgb("#0f1233"), stroke=WHITE, width=max(5, r * 0.28))


def text_layer(w, h, items):
    """items: (texte, x, y, taille, couleur RGB, police)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (t, x, y, size, col, font) in items:
        f = ImageFont.truetype(font, size)
        d.text((x, y), t, font=f, fill=col + (255,), anchor="mm", stroke_width=max(4, size // 16),
               stroke_fill=(10, 12, 30, 255))
    a = np.array(im)
    bgra = a[:, :, [2, 1, 0, 3]].astype(np.uint16)
    bgra[:, :, :3] = bgra[:, :, :3] * bgra[:, :, 3:4] // 255
    return bgra.astype(np.uint8)


# ================================================================ photo de profil 1080x1080
S = 1080
base = fond(S, S, 0.5, 0.5)
s, c = surf(S, S)
# anneau neon
c.arc(S / 2, S / 2, 470, 0, 2 * math.pi)
neon_stroke(c, [CYAN, PURP, MAG], 30, 100, 100, 980, 980)
# bonhomme qui reflechit (buste, coupe par un cercle)
c.save()
c.arc(S / 2, S / 2, 452, 0, 2 * math.pi)
c.clip()
A.perso(c, 430, 1430, "think", 2.45, pose="think", t=0.0)
c.restore()
# bulles + cerveau neon
bubble_dots(c, [(655, 440, 22), (705, 375, 32)])
brain_neon(c, 745, 255, 1.0)
base = compose(base, arr(s), glow=1.25, rad=40)
cv2.imwrite(OUT + "Red Kop - photo de profil (neon).png", base)

# ================================================================ couverture 1640x924
CW, CH = 1640, 924
base = fond(CW, CH, 0.5, 0.48)
s, c = surf(CW, CH)
# gauche : bonhomme qui reflechit + cerveau
A.perso(c, 190, 715, "think", 0.84, pose="think", t=0.0)
bubble_dots(c, [(232, 335, 10), (258, 300, 15)])
brain_neon(c, 290, 248, 0.44)
# droite : livre ouvert (les histoires) + ampoule (l'idee), en neon
bx, by = 1450, 690
for side in (-1, 1):
    c.move_to(bx, by - 150)
    c.curve_to(bx + side * 60, by - 175, bx + side * 120, by - 170, bx + side * 165, by - 150)
    c.line_to(bx + side * 165, by)
    c.curve_to(bx + side * 120, by - 20, bx + side * 60, by - 25, bx, by)
    c.close_path()
    c.set_source_rgba(0.06, 0.07, 0.2, 1)
    c.fill_preserve()
    neon_stroke(c, [CYAN, PURP], 9, bx - 165, by - 150, bx + 165, by)
    for k in range(4):
        yy = by - 120 + k * 28
        c.move_to(bx + side * 30, yy)
        c.line_to(bx + side * (135 - (k % 2) * 30), yy - 6)
        neon_stroke(c, [CYAN, PURP], 5, bx - 165, 0, bx + 165, 0)
c.move_to(bx, by - 150)
c.line_to(bx, by)
neon_stroke(c, [CYAN, PURP], 8, 0, by - 150, 0, by)
ux, uy = 1450, 365
for i in range(8):
    ang = i * math.pi / 4
    c.move_to(ux + math.cos(ang) * 95, uy + math.sin(ang) * 95)
    c.line_to(ux + math.cos(ang) * 125, uy + math.sin(ang) * 125)
    neon_stroke(c, [MAG, MAG], 9, 0, 0, 1, 1)
c.arc(ux, uy, 70, 0, 2 * math.pi)
c.set_source_rgba(0.06, 0.07, 0.2, 1)
c.fill_preserve()
neon_stroke(c, [MAG, PURP], 10, ux - 70, uy - 70, ux + 70, uy + 70)
c.rectangle(ux - 32, uy + 66, 64, 44)
neon_stroke(c, [PURP, PURP], 8, 0, 0, 1, 1)
c.move_to(ux - 22, uy + 10)
c.line_to(ux, uy + 35)
c.line_to(ux + 22, uy + 10)
neon_stroke(c, [MAG, MAG], 7, 0, 0, 1, 1)
base = compose(base, arr(s), glow=1.2, rad=34)
# textes au centre (zone sure pour le recadrage mobile)
tl = text_layer(CW, CH, [
    ("PSYCHOLOGY & STORIES", CW // 2, 365, 100, (255, 255, 255), ANTON),
    ("THAT EXPLAIN YOUR LIFE", CW // 2, 478, 94, (255, 79, 216), ANTON),
    ("A new story every day", CW // 2, 580, 44, (62, 232, 255), POP),
])
base = compose(base, tl, glow=0.9, rad=30)
cv2.imwrite(OUT + "Red Kop - couverture (neon).png", base)
print("ok")

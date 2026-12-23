"""2 photos Red Kop pour le 15 dec. : « Together, but not really » et « 2 kinds of tired »."""
import math
import cv2
from neonlib import *  # noqa: F401,F403
import neonlib as N

W, H = 1080, 1350
OUT = "/home/claude/redkop/"

# ================================================================ photo 1 : together, but not really
base = N.fond(W, H, 0.5, 0.55)
s, c = N.surf(W, H)
# divan neon
cx, cy = 540, 1010
A.rrect(c, cx - 400, cy - 250, 800, 150, 40)
c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.PURP, N.MAG], 8, cx - 400, 0, cx + 400, 0)
A.rrect(c, cx - 440, cy - 110, 880, 120, 40)
c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.PURP, N.MAG], 8, cx - 440, 0, cx + 440, 0)
for sx in (-1, 1):
    A.rrect(c, cx + sx * 440 - 40, cy - 190, 80, 210, 30)
    c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.PURP], 8)
for lx in (cx - 380, cx + 380):
    c.move_to(lx, cy + 10); c.line_to(lx, cy + 60); N.nstroke(c, [N.PURP], 8)
# lui a gauche, elle a droite, chacun dans son cell, dos a dos
N.sitter(c, 330, cy - 105, 1.0, flip=True, woman=False, mood="blank", hands="phone")
N.sitter(c, 750, cy - 105, 1.0, flip=False, woman=True, mood="blank", hands="phone")
# la plante « US » qui fane, sur une petite table au milieu devant
c.rectangle(cx - 95, 1160, 190, 16)
c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.CYAN], 6)
c.move_to(cx - 70, 1176); c.line_to(cx - 70, 1262); N.nstroke(c, [N.CYAN], 6)
c.move_to(cx + 70, 1176); c.line_to(cx + 70, 1262); N.nstroke(c, [N.CYAN], 6)
N.plant(c, cx, 1160, 1.15, health=0.4, label=None)
base = N.compose(base, N.arr(s), glow=1.2, rad=34)
tl = N.text_layer(W, H, [
    ("TOGETHER,", W // 2, 175, 128, (255, 255, 255), N.ANTON),
    ("BUT NOT REALLY.", W // 2, 315, 128, (255, 79, 216), N.ANTON),
    ("US", cx, 1112, 46, (255, 255, 255), N.ANTON),
    ("Red Kop Daily", 930, 1310, 28, (62, 232, 255), N.POP),
])
base = N.compose(base, tl, glow=0.8, rad=30)
cv2.imwrite(OUT + "Red Kop - photo together.jpg", base, [cv2.IMWRITE_JPEG_QUALITY, 94])

# ================================================================ photo 2 : 2 kinds of tired
base = N.fond(W, H, 0.5, 0.5)
s, c = N.surf(W, H)
c.move_to(70, 690); c.line_to(W - 70, 690); N.nstroke(c, [N.CYAN, N.MAG], 4, 70, 0, W - 70, 0)


def bed(c, x, y):
    A.rrect(c, x - 330, y - 40, 660, 80, 20)
    c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.PURP, N.CYAN], 7, x - 330, 0, x + 330, 0)
    A.rrect(c, x - 350, y - 150, 40, 230, 16)
    c.set_source_rgba(*N.DARK); c.fill_preserve(); N.nstroke(c, [N.PURP], 7)
    for lx in (x - 300, x + 300):
        c.move_to(lx, y + 40); c.line_to(lx, y + 90); N.nstroke(c, [N.PURP], 7)


def lying(c, x, y, mood):
    # oreiller + tete + couverture
    A.rrect(c, x - 300, y - 95, 130, 55, 26)
    c.set_source_rgba(0.85, 0.88, 1, 1); c.fill_preserve(); N.nstroke(c, [N.INK], 6)
    N.head(c, x - 225, y - 110, 0.62, mood=mood)
    c.move_to(x - 180, y - 70)
    c.curve_to(x - 60, y - 120, x + 160, y - 110, x + 300, y - 70)
    c.line_to(x + 300, y - 40)
    c.line_to(x - 180, y - 40)
    c.close_path()
    c.set_source_rgba(0.16, 0.2, 0.5, 1); c.fill_preserve(); N.nstroke(c, [N.CYAN], 6)


# haut : corps fatigue, il dort, des « z »
bed(c, 540, 560)
lying(c, 540, 560, "happy")
for i, (zx, zy, zs) in enumerate(((420, 340, 1.0), (470, 285, 1.3), (530, 220, 1.6))):
    c.move_to(zx, zy); c.line_to(zx + 26 * zs, zy); c.line_to(zx, zy + 26 * zs); c.line_to(zx + 26 * zs, zy + 26 * zs)
    N.nstroke(c, [N.CYAN], 5)
# bas : tete fatiguee, yeux grands ouverts, le cerveau qui tourne
bed(c, 540, 1230)
lying(c, 540, 1230, "shock")
c.save(); c.translate(330, 965); c.scale(0.55, 0.55)
from neonlib import brain_neon  # noqa: E402
brain_neon(c, 0, 0, 1.0)
c.restore()
for k in range(3):  # pensees qui tournent
    c.arc(330, 965, 105 + k * 22, math.radians(200 + k * 40), math.radians(320 + k * 40))
    N.nstroke(c, [N.MAG], 5)
base = N.compose(base, N.arr(s), glow=1.2, rad=30)
tl = N.text_layer(W, H, [
    ("BODY TIRED", 760, 300, 76, (255, 255, 255), N.ANTON),
    ("Sleep fixes it.", 760, 385, 44, (62, 232, 255), N.POP),
    ("MIND TIRED", 760, 900, 76, (255, 79, 216), N.ANTON),
    ("Sleep doesn't.", 760, 985, 44, (62, 232, 255), N.POP),
    ("Red Kop Daily", W // 2, 1310, 30, (62, 232, 255), N.POP),
])
base = N.compose(base, tl, glow=0.8, rad=30)
cv2.imwrite(OUT + "Red Kop - photo tired.jpg", base, [cv2.IMWRITE_JPEG_QUALITY, 94])
print("ok")

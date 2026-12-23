import math, sys
sys.path.insert(0, "/home/claude/proto/niche"); sys.path.insert(0, "/home/claude/proto/stick")
import cairocffi as cairo
import stickstyles as SS
import anim as A
from PIL import Image, ImageDraw, ImageFont
INK, WHITE, PINK, YEL = SS.rgb("#11121c"), SS.rgb("#ffffff"), SS.rgb("#ff4fd8"), SS.rgb("#ffd43b")
ANTON = A.ANTON
POP = A.POP


def to_img(s):
    s.flush()
    return SS.to_pil(s).convert("RGB")


# ---------------- photo de profil 1080x1080
S = 1080
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
c = cairo.Context(s)
c.set_source_rgba(*YEL)
c.paint()
# tete
hx, hy, R = 470, 600, 300
SS.circle(c, hx, hy, R, fill=WHITE, stroke=INK, width=34)
c.save()
c.translate(hx, hy)
c.scale(R / 72, R / 72)
SS.face(c, 0, 0, 72, "think", INK, WHITE, PINK, eye="big")
c.restore()
# bulles de pensee + cerveau
for (bx, by, r) in ((790, 340, 26), (840, 270, 38)):
    SS.circle(c, bx, by, r, fill=WHITE, stroke=INK, width=12)
c.save()
c.translate(800, 170)
A.brain(c, 0, 0, 0.95)
c.restore()
to_img(s).save("/home/claude/redkop/Red Kop - photo de profil.png")

# ---------------- couverture 1640x924
CW, CH = 1640, 924
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH)
c = cairo.Context(s)
c.set_source_rgba(*SS.rgb("#f6f1e6"))
c.paint()
c.set_source_rgba(0, 0, 0, 0.035)
for i in range(0, CH, 46):
    c.rectangle(0, i, CW, 2)
c.fill()
# personnages : a gauche un bonhomme qui reflechit, a droite le rat dans le bocal
A.THEME = "encre"
A.perso(c, 185, 880, "think", 0.9, pose="think", t=0.3)
for (bx, by, r) in ((215, 440, 10), (230, 405, 15)):
    SS.circle(c, bx, by, r, fill=WHITE, stroke=INK, width=5)
c.save()
c.translate(205, 330)
A.brain(c, 0, 0, 0.5)
c.restore()
# a droite : un livre ouvert (les histoires) et une ampoule (l'idee)
bx, by = 1460, 820
for side in (-1, 1):
    c.move_to(bx, by - 150)
    c.curve_to(bx + side * 60, by - 175, bx + side * 120, by - 170, bx + side * 165, by - 150)
    c.line_to(bx + side * 165, by)
    c.curve_to(bx + side * 120, by - 20, bx + side * 60, by - 25, bx, by)
    c.close_path()
    A.fill_stroke(c, SS.rgb("#fffaf0"), INK, 8)
    for k in range(4):
        yy = by - 120 + k * 28
        SS.line(c, [(bx + side * 30, yy), (bx + side * (135 - (k % 2) * 30), yy - 6)], 5, SS.rgb("#b9b2a3"))
SS.line(c, [(bx, by - 150), (bx, by)], 8, INK)
ux, uy = 1460, 470
for i in range(8):
    ang = i * math.pi / 4
    SS.line(c, [(ux + math.cos(ang) * 95, uy + math.sin(ang) * 95), (ux + math.cos(ang) * 125, uy + math.sin(ang) * 125)],
            9, SS.rgb("#f2b705"))
SS.circle(c, ux, uy, 70, fill=YEL, stroke=INK, width=9)
c.rectangle(ux - 32, uy + 62, 64, 48)
A.fill_stroke(c, SS.rgb("#b9b2a3"), INK, 7)
SS.line(c, [(ux - 22, uy + 10), (ux, uy + 35), (ux + 22, uy + 10)], 6, INK)
A.card(c, 640, 760, 0.7, -12)
A.cash(c, 1000, 760, 0.7, 10)
img = to_img(s)
d = ImageDraw.Draw(img)


def surligne(txt, y, size, fill=(17, 18, 28), bg=(255, 212, 59)):
    f = ImageFont.truetype(ANTON, size)
    w = d.textlength(txt, font=f)
    d.rectangle((CW / 2 - w / 2 - 28, y - size * 0.54, CW / 2 + w / 2 + 28, y + size * 0.52), fill=bg)
    d.text((CW / 2, y), txt, font=f, fill=fill, anchor="mm")


surligne("PSYCHOLOGY & STORIES", 330, 120)
surligne("THAT EXPLAIN YOUR LIFE", 480, 96)
f = ImageFont.truetype(POP, 44)
d.text((CW / 2, 610), "New video every day", font=f, fill=(17, 18, 28), anchor="mm")
img.save("/home/claude/redkop/Red Kop - couverture.png")
print("ok")

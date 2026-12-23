import math, os
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import cairocffi as cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
import adulte as D
import anim as A
import scenes_jarra as J

W, H, GY = 1640, 624, 470
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgba(0, *D.rgb("#0B1122")); g.add_color_stop_rgba(1, *D.rgb("#1D2944"))
c.set_source(g); c.paint()
rs = np.random.RandomState(3)
for _ in range(150):
    D.circle(c, rs.uniform(0, W), rs.uniform(0, GY - 40), rs.uniform(1, 2.4), (1, 1, 1, rs.uniform(0.15, 0.5)))
c.move_to(0, GY)
for i in range(0, W + 40, 40):
    c.line_to(i, GY - 40 - 26 * math.sin(i / 170.0) - 12 * math.sin(i / 61.0))
c.line_to(W, GY); c.close_path(); c.set_source_rgba(*D.rgb("#1F2D4A")); c.fill()
c.rectangle(0, GY, W, H - GY); c.set_source_rgba(*D.rgb("#0E1424")); c.fill()
D.line(c, [(0, GY), (W, GY)], 3, D.rgb("#33456B"))
X = [820 + d for d in (405, 135, -135, -405)]   # de droite a gauche : sens de lecture arabe
k = 0.36
# 1 المال
D.fig(c, X[0] - 40, GY, D.STAND, hero=True, s=k)
for i in range(6):
    D.coin(c, X[0] + 50 + 34 * (i % 2), GY - 10 - 12 * (i // 2), 15)
# 2 العلاقات
D.fig(c, X[1] - 38, GY, D.STAND, hero=True, s=k)
D.fig(c, X[1] + 38, GY, D.STAND, s=k * 0.94, flip=True, dress=True, hair=True, head=D.rgb("#C9CFDA"))
# 3 علم النفس : le rat dans la jarre
c.save(); c.translate(X[2], GY); c.scale(0.27, 0.27); c.translate(-J.JX, -J.JBOT)
J.rice(c, 0.45); J.rat(c, J.JX - 30, J.top(0.45), t=0.3); J.glass(c)
c.restore()
# 4 النجاح : en haut des marches
for i in range(3):
    D.rr(c, X[3] - 90 + 50 * i, GY - 30 * (i + 1), 150 - 50 * i, 30 * (i + 1), 4, D.rgb("#2E3F63"))
D.fig(c, X[3] + 35, GY - 90, D.ARMSUP, hero=True, s=k * 0.8)
s.flush(); a = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data())
im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); d = ImageDraw.Draw(im)
acc = tuple(int(v * 255) for v in D.ACC[:3])
f1 = ImageFont.truetype(A.LALEZAR, 84)
t1, t2 = "قصص قصيرة", "تغيّر طريقة تفكيرك"
w1, w2 = d.textlength(t1, font=f1), d.textlength(t2, font=f1)
x0 = 820 + (w1 + w2 + 24) / 2
d.text((x0, 105), t1, font=f1, fill=(255, 255, 255), anchor="rm")
d.text((x0 - w1 - 24, 105), t2, font=f1, fill=acc, anchor="rm")
f2 = ImageFont.truetype(A.TAJAWAL, 36)
for x, lab in zip(X, ("المال", "العلاقات", "علم النفس", "النجاح")):
    w = d.textlength(lab, font=f2)
    d.rounded_rectangle((x - w / 2 - 24, 520, x + w / 2 + 24, 578), 29, fill=acc)
    d.text((x, 550), lab, font=f2, fill=(8, 12, 22), anchor="mm")
im.save("/home/claude/Page arabe - couverture (tous les sujets).jpg", quality=93)
im.resize((1093, 416)).save("/home/claude/chk/cov2.jpg")

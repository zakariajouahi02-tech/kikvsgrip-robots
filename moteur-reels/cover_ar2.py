import math, os
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import cairocffi as cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
import adulte as D
import anim as A
import scenes_jarra as J

W, H, GY = 1640, 924, 745
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
g = cairo.LinearGradient(0, 0, 0, H)
g.add_color_stop_rgba(0, *D.rgb("#0B1122")); g.add_color_stop_rgba(1, *D.rgb("#1D2944"))
c.set_source(g); c.paint()
rs = np.random.RandomState(3)
for _ in range(220):
    D.circle(c, rs.uniform(0, W), rs.uniform(0, GY - 40), rs.uniform(1, 2.4), (1, 1, 1, rs.uniform(0.15, 0.5)))
D._moon(c, 300, 215, 34)
c.move_to(0, GY)
for i in range(0, W + 40, 40):
    c.line_to(i, GY - 40 - 26 * math.sin(i / 170.0) - 12 * math.sin(i / 61.0))
c.line_to(W, GY); c.close_path(); c.set_source_rgba(*D.rgb("#1F2D4A")); c.fill()
c.rectangle(0, GY, W, H - GY); c.set_source_rgba(*D.rgb("#0E1424")); c.fill()
D.line(c, [(0, GY), (W, GY)], 3, D.rgb("#33456B"))
k = 0.34
# droite : المال / العلاقات / الدين
D.fig(c, 1440, GY, D.STAND, hero=True, s=k)
for i in range(6):
    D.coin(c, 1492 + 30 * (i % 2), GY - 10 - 12 * (i // 2), 14)
D.fig(c, 1290, GY, D.STAND, hero=True, s=k)
D.fig(c, 1350, GY, D.STAND, s=k * 0.94, flip=True, dress=True, hair=True, head=D.rgb("#C9CFDA"))
# gauche : الدين (doua) / علم النفس (jarre) / النجاح (marches)
p = D.pose(neck=(0.02, -5.9), hd=(-0.08, -0.06), h1=(0.8, -5.3), h2=(1.1, -5.2), eb=-1)
hx, hy = 455 + 28, GY - 5.3 * 88 * k
gg = cairo.RadialGradient(hx, hy - 10, 3, hx, hy - 10, 90)
gg.add_color_stop_rgba(0, 0.75, 0.86, 1, 0.5); gg.add_color_stop_rgba(1, *D.ACC[:3], 0)
c.set_source(gg); c.paint()
D.fig(c, 455, GY, p, hero=True, s=k)
c.save(); c.translate(320, GY); c.scale(0.24, 0.24); c.translate(-J.JX, -J.JBOT)
J.rice(c, 0.45); J.rat(c, J.JX - 30, J.top(0.45), t=0.3); J.glass(c)
c.restore()
for i in range(3):
    D.rr(c, 90 + 44 * i, GY - 28 * (i + 1), 132 - 44 * i, 28 * (i + 1), 4, D.rgb("#2E3F63"))
D.fig(c, 200, GY - 84, D.ARMSUP, hero=True, s=k * 0.8)
s.flush(); a = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data())
im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); d = ImageDraw.Draw(im)
acc = tuple(int(v * 255) for v in D.ACC[:3])
f1 = ImageFont.truetype(A.LALEZAR, 92)
d.text((820, 245), "قصص قصيرة", font=f1, fill=(255, 255, 255), anchor="mm")
d.text((820, 345), "تغيّر طريقة تفكيرك", font=f1, fill=acc, anchor="mm")
f2 = ImageFont.truetype(A.TAJAWAL, 32)
labs = ("المال", "العلاقات", "علم النفس", "النجاح", "الدين")
ws = [d.textlength(l, font=f2) + 44 for l in labs]
gap = 18; x = 820 + (sum(ws) + gap * 4) / 2
for l, w in zip(labs, ws):
    d.rounded_rectangle((x - w, 418, x, 470), 26, fill=acc)
    d.text((x - w / 2, 445), l, font=f2, fill=(8, 12, 22), anchor="mm")
    x -= w + gap
im.save("/home/claude/Page arabe - couverture v2 (mobile).jpg", quality=93)
# apercu mobile : recadrage 1.64 + pastille profil + icones
mw = int(H * 1186 / 725); m = im.crop(((W - mw) // 2, 0, (W + mw) // 2, H)).resize((1186, 725))
dm = ImageDraw.Draw(m)
dm.ellipse((363, 455, 823, 915), fill=(255, 255, 255)); dm.rectangle((0, 0, 1186, 130), fill=(0, 0, 0))
for xx in (60, 868, 986, 1104):
    dm.ellipse((xx - 32, 208, xx + 32, 272), outline=(255, 255, 255), width=5)
m.resize((593, 362)).save("/home/claude/chk/cov_mobile.jpg")
im.crop((0, 150, W, 774)).resize((820, 312)).save("/home/claude/chk/cov_desk.jpg")

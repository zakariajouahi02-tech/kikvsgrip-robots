import math, os
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import cairocffi as cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
import adulte as D
import anim as A

def surf(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgba(0, *D.rgb("#0B1122")); g.add_color_stop_rgba(1, *D.rgb("#1D2944"))
    c.set_source(g); c.paint()
    rs = np.random.RandomState(3)
    for _ in range(int(w * h / 9000)):
        D.circle(c, rs.uniform(0, w), rs.uniform(0, h * 0.8), rs.uniform(1, 2.6), (1, 1, 1, rs.uniform(0.15, 0.5)))
    return s, c

def to_pil(s, w, h):
    s.flush(); a = np.ndarray((h, w, 4), np.uint8, buffer=s.get_data())
    return Image.fromarray(a[:, :, [2, 1, 0]].copy())

# ---- logo 1080 x 1080 : le heros en buste dans un cercle
s, c = surf(1080, 1080)
g = cairo.RadialGradient(540, 430, 40, 540, 430, 520)
g.add_color_stop_rgba(0, *D.ACC[:3], 0.35); g.add_color_stop_rgba(1, *D.ACC[:3], 0)
c.set_source(g); c.paint()
c.save(); c.arc(540, 540, 500, 0, 2 * math.pi); c.clip()
D.rr(c, 250, 640, 580, 700, 230, D.ACC)
D.rr(c, 264, 654, 552, 700, 216, D.rgb("#070A11"))
D.circle(c, 540, 400, 190, D.ACC)
c.restore()
c.set_source_rgba(*D.ACC); c.set_line_width(14); c.arc(540, 540, 500, 0, 2 * math.pi); c.stroke()
to_pil(s, 1080, 1080).save("/home/claude/Page arabe - logo.jpg", quality=93)

# ---- couverture 1640 x 624 (zone sure au centre)
W, H = 1640, 624
s, c = surf(W, H)
mg = cairo.RadialGradient(190, 130, 20, 190, 130, 300)
mg.add_color_stop_rgba(0, 0.92, 0.94, 1, 0.3); mg.add_color_stop_rgba(1, 0.92, 0.94, 1, 0)
c.set_source(mg); c.paint(); D.circle(c, 190, 130, 44, D.rgb("#EAF0FF"))
gy = 540
c.move_to(0, gy)
for i in range(0, W + 40, 40):
    c.line_to(i, gy - 60 - 40 * math.sin(i / 170.0) - 18 * math.sin(i / 61.0))
c.line_to(W, gy); c.close_path(); c.set_source_rgba(*D.rgb("#1F2D4A")); c.fill()
c.rectangle(0, gy, W, H - gy); c.set_source_rgba(*D.rgb("#0E1424")); c.fill()
D.line(c, [(0, gy), (W, gy)], 3, D.rgb("#33456B"))
D.fig(c, 520, gy, D.pose(neck=(-0.1, -5.9), hd=(-0.12, -0.2)), hero=True, s=0.62, flip=True)
D.fig(c, 420, gy, D.STAND, s=0.6)
im = to_pil(s, W, H); d = ImageDraw.Draw(im)
f1 = ImageFont.truetype(A.LALEZAR, 104); f2 = ImageFont.truetype(A.TAJAWAL, 44)
acc = tuple(int(v * 255) for v in D.ACC[:3])
d.text((1090, 205), "قصص قصيرة", font=f1, fill=(255, 255, 255), anchor="mm")
d.text((1090, 320), "تغيّر طريقة تفكيرك", font=f1, fill=acc, anchor="mm")
d.text((1090, 425), "المال · العلاقات · علم النفس", font=f2, fill=(190, 200, 220), anchor="mm")
im.save("/home/claude/Page arabe - couverture.jpg", quality=93)
im.resize((820, 312)).save("/home/claude/chk/cov_ar.jpg")
Image.open("/home/claude/Page arabe - logo.jpg").resize((312, 312)).save("/home/claude/chk/logo_ar.jpg")

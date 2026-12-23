import math, os
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import cairocffi as cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
import adulte as D
import anim as A

S = 1080
NAME = "شِفْرَةُ العَقْل"
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
g = cairo.RadialGradient(540, 420, 60, 540, 540, 780)
g.add_color_stop_rgba(0, *D.rgb("#22335C")); g.add_color_stop_rgba(1, *D.rgb("#080D1B"))
c.set_source(g); c.paint()
rs = np.random.RandomState(7)
for _ in range(70):
    D.circle(c, rs.uniform(0, S), rs.uniform(0, S), rs.uniform(1.2, 3), (1, 1, 1, rs.uniform(0.12, 0.4)))
ink = D.rgb("#070A11")
# halo
g = cairo.RadialGradient(540, 420, 140, 540, 420, 520)
g.add_color_stop_rgba(0, *D.ACC[:3], 0.45); g.add_color_stop_rgba(1, *D.ACC[:3], 0)
c.set_source(g); c.paint()
c.save(); c.arc(540, 540, 496, 0, 2 * math.pi); c.clip()
c.translate(540, 540); c.scale(1.2, 1.2); c.translate(-540, -470)
# epaules
D.rr(c, 318, 545, 444, 600, 140, D.ACC)
D.rr(c, 332, 559, 416, 600, 126, ink)
# tete
D.circle(c, 540, 360, 176, D.ACC)
# trou de serrure : on ouvre l'esprit
D.circle(c, 540, 325, 52, ink)
c.move_to(516, 350); c.line_to(564, 350); c.line_to(586, 470); c.line_to(494, 470); c.close_path()
c.set_source_rgba(*ink); c.fill()
c.restore()
# double anneau
c.set_source_rgba(*D.ACC); c.set_line_width(12); c.arc(540, 540, 500, 0, 2 * math.pi); c.stroke()
c.set_source_rgba(*D.ACC[:3], 0.45); c.set_line_width(4); c.arc(540, 540, 474, 0, 2 * math.pi); c.stroke()
s.flush(); a = np.ndarray((S, S, 4), np.uint8, buffer=s.get_data())
im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); d = ImageDraw.Draw(im)
im.save("/home/claude/Page arabe - logo (sans titre).jpg", quality=94)
im.resize((500, 500)).save("/home/claude/chk/logo2.jpg")
im.resize((96, 96)).resize((192, 192)).save("/home/claude/chk/logo2s.jpg")

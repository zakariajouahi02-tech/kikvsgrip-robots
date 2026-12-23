import math, os
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import cairocffi as cairo, numpy as np
from PIL import Image
import adulte as D

S = 1080
ink = D.rgb("#070A11")

def base():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    g = cairo.RadialGradient(540, 420, 60, 540, 540, 780)
    g.add_color_stop_rgba(0, *D.rgb("#22335C")); g.add_color_stop_rgba(1, *D.rgb("#080D1B"))
    c.set_source(g); c.paint()
    rs = np.random.RandomState(7)
    for _ in range(70):
        D.circle(c, rs.uniform(0, S), rs.uniform(0, S), rs.uniform(1.2, 3), (1, 1, 1, rs.uniform(0.12, 0.4)))
    g = cairo.RadialGradient(540, 400, 140, 540, 400, 520)
    g.add_color_stop_rgba(0, *D.ACC[:3], 0.45); g.add_color_stop_rgba(1, *D.ACC[:3], 0)
    c.set_source(g); c.paint()
    c.save(); c.arc(540, 540, 496, 0, 2 * math.pi); c.clip()
    return s, c

def shoulders(c):
    D.rr(c, 274, 640, 532, 700, 168, D.ACC)
    D.rr(c, 290, 656, 500, 700, 152, ink)

def finish(s, c, out):
    c.restore()
    c.set_source_rgba(*D.ACC); c.set_line_width(12); c.arc(540, 540, 500, 0, 2 * math.pi); c.stroke()
    c.set_source_rgba(*D.ACC[:3], 0.45); c.set_line_width(4); c.arc(540, 540, 474, 0, 2 * math.pi); c.stroke()
    s.flush(); a = np.ndarray((S, S, 4), np.uint8, buffer=s.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); im.save(out, quality=94); return im

# A : la tete flotte au-dessus du corps, et un oeil regarde par la serrure
s, c = base(); shoulders(c)
D.ell(c, 540, 640, 150, 22, (0, 0, 0, 0.55))                      # ombre de la tete sur les epaules
hx, hy, r = 540, 330, 200
D.circle(c, hx, hy, r, D.ACC)
c.save()
c.new_path(); c.arc(hx, hy - 40, 78, 0, 2 * math.pi)
c.move_to(hx - 36, hy - 5); c.line_to(hx + 36, hy - 5); c.line_to(hx + 66, hy + 150); c.line_to(hx - 66, hy + 150); c.close_path()
c.set_source_rgba(*ink); c.fill_preserve(); c.clip()
D.ell(c, hx, hy - 40, 66, 42, (0.96, 0.97, 1, 1))                 # l'oeil
D.circle(c, hx + 14, hy - 40, 30, D.ACC)
D.circle(c, hx + 14, hy - 40, 14, ink)
D.circle(c, hx + 24, hy - 50, 6, (1, 1, 1, 1))
c.restore()
A_ = finish(s, c, "/home/claude/Page arabe - logo bizarre A (oeil).jpg")

# B : la tete est une spirale qui aspire le regard
s, c = base(); shoulders(c)
hx, hy, r = 540, 360, 215
D.circle(c, hx, hy, r, D.ACC)
c.save(); c.arc(hx, hy, r, 0, 2 * math.pi); c.clip()
c.set_line_cap(1); c.set_source_rgba(*ink)
pts = []
for i in range(0, 1500):
    a = i / 1500 * 2 * math.pi * 5.2
    rr_ = 6 + (r + 30) * (i / 1500)
    pts.append((hx + rr_ * math.cos(a), hy + rr_ * math.sin(a), 6 + 30 * (i / 1500)))
for (x0, y0, w0), (x1, y1, _) in zip(pts, pts[1:]):
    c.set_line_width(w0); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
c.restore()
D.circle(c, hx, hy, 16, (1, 1, 1, 1))
B_ = finish(s, c, "/home/claude/Page arabe - logo bizarre B (spirale).jpg")
W = Image.new("RGB", (1020, 500), "white"); W.paste(A_.resize((500, 500)), (0, 0)); W.paste(B_.resize((500, 500)), (520, 0))
W.save("/home/claude/chk/bz.jpg")

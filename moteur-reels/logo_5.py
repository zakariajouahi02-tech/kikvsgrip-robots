import math
import cairocffi as cairo, numpy as np
from PIL import Image

S = 1080
def hx(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def new(bg):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    c.set_source_rgba(*hx(bg)); c.paint(); c.set_line_cap(1); c.set_line_join(1); return s, c
def save(s, name):
    s.flush(); a = np.ndarray((S, S, 4), np.uint8, buffer=s.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); im.save(f"/home/claude/Page arabe - logo {name}.jpg", quality=94); return im
def smooth(c, pts, closed=True):
    n = len(pts)
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if closed:
        c.move_to(*mid(pts[-1], pts[0]))
        for i in range(n):
            c.curve_to(*pts[i], *pts[i], *mid(pts[i], pts[(i + 1) % n]))
        c.close_path()
    else:
        c.move_to(*pts[0])
        for i in range(1, n - 1):
            c.curve_to(*pts[i], *pts[i], *mid(pts[i], pts[i + 1]))
        c.line_to(*pts[-1])
PROF = [(0.05, -1.0), (0.45, -0.92), (0.6, -0.6), (0.6, -0.28), (0.66, -0.18), (0.88, 0.08), (0.64, 0.14), (0.7, 0.24),
        (0.62, 0.31), (0.69, 0.4), (0.6, 0.62), (0.34, 0.74), (0.24, 1.05)]
out = []

# 1. Labyrinthe : creme, noir, un point rouge au centre
s, c = new("#0F1628")
c.set_source_rgba(*hx("#EAF0FF")); c.set_line_width(26)
rs = np.random.RandomState(5)
for i, r in enumerate(range(110, 471, 60)):
    g0 = rs.uniform(0, 2 * math.pi); gap = 0.55 - 0.05 * i
    c.new_path(); c.arc(540, 540, r, g0 + gap, g0 + 2 * math.pi); c.stroke()
    a = g0 + rs.uniform(1.2, 4.5)
    if r < 470:
        c.move_to(540 + r * math.cos(a), 540 + r * math.sin(a)); c.line_to(540 + (r + 60) * math.cos(a), 540 + (r + 60) * math.sin(a)); c.stroke()
c.set_source_rgba(*hx("#3D8BFF")); c.arc(540, 540, 42, 0, 2 * math.pi); c.fill()
out.append(save(s, "1 (labyrinthe)"))

# 2. Neon : un point d'interrogation dont le point est un oeil
s, c = new("#0F1628")
def qpath():
    c.new_path(); c.arc(540, 380, 200, math.radians(180), math.radians(90))
    c.curve_to(540, 600, 540, 620, 540, 700)
for w_, al in ((90, 0.10), (60, 0.18), (34, 1.0)):
    qpath(); c.set_line_width(w_); c.set_source_rgba(*hx("#3D8BFF", al)); c.stroke()
qpath(); c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.85); c.stroke()
for r_, al in ((120, 0.10), (92, 0.18)):
    c.arc(540, 880, r_, 0, 2 * math.pi); c.set_source_rgba(*hx("#3D8BFF", al)); c.fill()
c.save(); c.translate(540, 880); c.scale(1, 0.62); c.arc(0, 0, 96, 0, 2 * math.pi); c.restore()
c.set_source_rgba(*hx("#F4FBFF")); c.fill()
c.arc(540, 880, 44, 0, 2 * math.pi); c.set_source_rgba(*hx("#3D8BFF")); c.fill()
c.arc(540, 880, 20, 0, 2 * math.pi); c.set_source_rgba(*hx("#070A11")); c.fill()
out.append(save(s, "2 (question neon)"))

# 3. Deux visages ou une serrure : noir sur or
s, c = new("#3D8BFF")
for flip in (1, -1):
    pts = [(540 + flip * (-330 + 250 * x), 540 + 360 * y) for x, y in PROF]
    poly = [(540 - flip * 560, -40)] + [(pts[0][0], -40)] + pts + [(pts[-1][0], 1120), (540 - flip * 560, 1120)]
    c.move_to(*poly[0]); c.line_to(*poly[1]); smooth_pts = pts
    c.line_to(*pts[0])
    for i in range(1, len(pts) - 1):
        m = ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
        c.curve_to(*pts[i], *pts[i], *m)
    c.line_to(*pts[-1]); c.line_to(*poly[-2]); c.line_to(*poly[-1]); c.close_path()
    c.set_source_rgba(*hx("#070A11")); c.fill()
c.set_source_rgba(*hx("#070A11")); c.arc(540, 470, 40, 0, 2 * math.pi); c.fill()
c.move_to(522, 480); c.line_to(558, 480); c.line_to(572, 580); c.line_to(508, 580); c.close_path(); c.fill()
out.append(save(s, "3 (deux visages)"))

# 4. La porte dans la tete : profil, porte ouverte, lumiere
s, c = new("#0F1628")
back = [(-0.2, -1.0), (-0.62, -0.78), (-0.8, -0.3), (-0.7, 0.25), (-0.4, 0.6), (-0.36, 1.05)]
pts = [(520 + 330 * x, 520 + 400 * y) for x, y in PROF] + [(520 + 330 * x, 520 + 400 * y) for x, y in reversed(back)]
smooth(c, pts); c.set_source_rgba(*hx("#3D8BFF")); c.fill()
c.rectangle(0, 900, S, 200); c.set_source_rgba(*hx("#0F1628")); c.fill()
dx, dy, dw, dh = 400, 330, 150, 250
c.move_to(dx, dy + dh); c.line_to(dx + dw, dy + dh); c.line_to(dx + dw + 190, dy + dh + 260); c.line_to(dx - 190, dy + dh + 260); c.close_path()
g = cairo.LinearGradient(0, dy + dh, 0, dy + dh + 260); g.add_color_stop_rgba(0, 0.92, 0.94, 1, 0.85); g.add_color_stop_rgba(1, 0.92, 0.94, 1, 0)
c.set_source(g); c.fill()
c.rectangle(dx, dy, dw, dh); c.set_source_rgba(*hx("#EAF0FF")); c.fill()
c.move_to(dx, dy); c.line_to(dx - 90, dy + 30); c.line_to(dx - 90, dy + dh + 30); c.line_to(dx, dy + dh); c.close_path()
c.set_source_rgba(*hx("#0F1628")); c.fill()
c.arc(dx + 75, dy + 120, 22, 0, 2 * math.pi); c.fill(); c.set_line_width(26); c.move_to(dx + 75, dy + 150); c.line_to(dx + 75, dy + 230); c.stroke()
out.append(save(s, "4 (la porte)"))

# 5. Cube ambigu : on est dedans ou dehors ?
s, c = new("#0F1628")
c.set_source_rgba(*hx("#3D8BFF")); c.set_line_width(30)
a0, a1, d = 250, 690, 150
F = [(a0, a0 + d), (a1, a0 + d), (a1, a1 + d), (a0, a1 + d)]
Bk = [(x + d, y - d) for x, y in F]
for sq in (F, Bk):
    c.move_to(*sq[0])
    for p in sq[1:]: c.line_to(*p)
    c.close_path(); c.stroke()
for p, q in zip(F, Bk):
    c.move_to(*p); c.line_to(*q); c.stroke()
c.set_source_rgba(*hx("#EAF0FF")); c.arc(545, 520, 46, 0, 2 * math.pi); c.fill()
c.set_line_width(60); c.move_to(545, 590); c.line_to(545, 720); c.stroke()
c.set_line_width(30)
for sx in (-1, 1):
    c.move_to(545, 720); c.line_to(545 + sx * 40, 830); c.stroke()
out.append(save(s, "5 (cube ambigu)"))

W = Image.new("RGB", (5 * 310 + 10, 320), "white")
for i, im in enumerate(out): W.paste(im.resize((300, 300)), (10 + i * 310, 10))
W.save("/home/claude/chk/l5.jpg")

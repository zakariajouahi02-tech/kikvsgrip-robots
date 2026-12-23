import math
import cairocffi as cairo, numpy as np
from PIL import Image
S = 1080
def hx(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
NAVY, BLUE, WHITE, INK = "#0F1628", "#3D8BFF", "#EAF0FF", "#070A11"
def new(bg=NAVY):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s)
    c.set_source_rgba(*hx(bg)); c.paint(); c.set_line_cap(1); c.set_line_join(1); return s, c
def save(s, name):
    s.flush(); a = np.ndarray((S, S, 4), np.uint8, buffer=s.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy()); im.save(f"/home/claude/Page arabe - logo {name}.jpg", quality=94); return im
def L(c, pts, w, col):
    c.set_line_width(w); c.set_source_rgba(*col); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
def man(c, x, gy, h, head=BLUE, body=WHITE, a=1.0, arms=None):
    u = h / 7
    for sx in (-1, 1):
        L(c, [(x + sx * u * 0.2, gy - u * 3.4), (x + sx * u * 0.4, gy)], u * 0.36, hx(body, a))
        ar = arms or [(sx * 0.55, -3.3)]
        tx, ty = ar[0] if len(ar) == 1 else ar[0 if sx < 0 else 1]
        L(c, [(x + sx * u * 0.3, gy - u * 5.5), (x + (tx if len(ar) > 1 else tx) * u, gy + ty * u)], u * 0.28, hx(body, a))
    L(c, [(x, gy - u * 5.7), (x, gy - u * 3.4)], u * 0.75, hx(body, a))
    c.arc(x, gy - u * 6.45, u * 0.55, 0, 2 * math.pi); c.set_source_rgba(*hx(head, a)); c.fill()
out = []

# 6. L'iceberg : ce qu'on montre, et tout ce qu'on cache
s, c = new()
c.rectangle(0, 400, S, 680); c.set_source_rgba(*hx("#0A1020")); c.fill()
c.move_to(540, 180); c.line_to(690, 400); c.line_to(400, 400); c.close_path(); c.set_source_rgba(*hx(WHITE)); c.fill()
c.move_to(330, 400); c.line_to(760, 400); c.line_to(850, 640); c.line_to(700, 900); c.line_to(520, 990); c.line_to(330, 860); c.line_to(230, 610); c.close_path()
c.set_source_rgba(*hx(BLUE)); c.fill()
L(c, [(0, 400), (S, 400)], 10, hx(WHITE, 0.7))
c.arc(540, 640, 50, 0, 2 * math.pi); c.set_source_rgba(*hx(INK)); c.fill()
c.move_to(518, 660); c.line_to(562, 660); c.line_to(580, 790); c.line_to(500, 790); c.close_path(); c.fill()
out.append(save(s, "6 (iceberg)"))

# 7. L'ombre : petit bonhomme, ombre de roi
s, c = new()
c.rectangle(0, 860, S, 220); c.set_source_rgba(*hx("#0A1020")); c.fill()
c.save(); c.translate(600, 860); c.scale(1, 1); 
man(c, 60, 0, 760, head="#1E3A6E", body="#1E3A6E")
cx, cy = 60, -760 / 7 * 6.45
c.move_to(cx - 90, cy - 40); c.line_to(cx - 90, cy - 150); c.line_to(cx - 45, cy - 95); c.line_to(cx, cy - 170); c.line_to(cx + 45, cy - 95); c.line_to(cx + 90, cy - 150); c.line_to(cx + 90, cy - 40); c.close_path()
c.set_source_rgba(*hx(BLUE)); c.fill()
c.restore()
man(c, 330, 860, 330)
L(c, [(0, 860), (S, 860)], 8, hx(WHITE, 0.5))
out.append(save(s, "7 (ombre de roi)"))

# 8. La cage : une tete en cage, la porte ouverte
s, c = new()
hx_, hy_, r = 540, 420, 250
c.rectangle(380, 640, 320, 500); c.set_source_rgba(*hx(INK)); c.fill()
c.set_source_rgba(*hx(BLUE)); c.set_line_width(22); c.arc(hx_, hy_, r, 0, 2 * math.pi); c.stroke()
for i in range(-3, 4):
    x = hx_ + i * 70; hh = math.sqrt(max(0, r * r - (i * 70) ** 2))
    if i in (0, 1): continue
    L(c, [(x, hy_ - hh), (x, hy_ + hh)], 16, hx(BLUE))
L(c, [(hx_ - r, hy_), (hx_ - 35, hy_)], 16, hx(BLUE)); L(c, [(hx_ + 105, hy_), (hx_ + r, hy_)], 16, hx(BLUE))
L(c, [(hx_ + 105, hy_ - 130), (hx_ + 250, hy_ - 200), (hx_ + 250, hy_ + 60), (hx_ + 105, hy_ + 130)], 14, hx(WHITE))
c.arc(hx_ + 35, hy_, 26, 0, 2 * math.pi); c.set_source_rgba(*hx(WHITE)); c.fill()
for k, (dx, dy) in enumerate(((330, -250), (400, -330))):
    L(c, [(hx_ + dx - 40, hy_ + dy - 18), (hx_ + dx, hy_ + dy), (hx_ + dx + 40, hy_ + dy - 18)], 14, hx(WHITE))
out.append(save(s, "8 (cage ouverte)"))

# 9. La marionnette : qui tire les fils ?
s, c = new()
L(c, [(300, 150), (780, 150)], 34, hx(BLUE)); L(c, [(540, 90), (540, 210)], 34, hx(BLUE))
gy, h = 930, 520; u = h / 7
tips = [(540 - 2.2 * u, gy - 4.6 * u), (540 + 2.2 * u, gy - 4.6 * u)]
for (tx, ty), bx in zip(tips, (320, 760)):
    L(c, [(bx, 165), (tx, ty)], 6, hx(WHITE, 0.7))
L(c, [(540, 165), (540, gy - 7 * u)], 6, hx(WHITE, 0.7))
man(c, 540, gy, h, arms=[(-2.2, -4.6), (2.2, -4.6)])
out.append(save(s, "9 (marionnette)"))

# 10. La piece manquante
s, c = new()
c.rectangle(360, 690, 360, 500); c.set_source_rgba(*hx(INK)); c.fill()
c.arc(540, 430, 270, 0, 2 * math.pi); c.set_source_rgba(*hx(BLUE)); c.fill()
def piece(x, y, col, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.new_path(); c.rectangle(-80, -80, 160, 160); c.arc(0, -80, 38, 0, 2 * math.pi); c.arc(80, 0, 38, 0, 2 * math.pi)
    c.set_source_rgba(*hx(col)); c.fill(); c.restore()
piece(500, 400, NAVY)
piece(850, 180, WHITE, 0.45)
out.append(save(s, "10 (piece manquante)"))

W = Image.new("RGB", (5 * 520 + 20, 540), "white")
for i, im in enumerate(out): W.paste(im.resize((500, 500)), (20 + i * 520, 20))
W.save("/home/claude/Page arabe - 5 logos suite (apercu).jpg", quality=90)
W.resize((1310, 270)).save("/home/claude/chk/l5b.jpg")

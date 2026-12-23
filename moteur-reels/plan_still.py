"""Image test : YOUR PLAN vs GOD'S PLAN (style bleu nuit)."""
import math, os
os.environ["THEME"] = "p1"; os.environ.pop("LANGUE", None)
import numpy as np, cv2
import cairocffi as cairo
import adulte as D
from adulte import fig, P, ACC, W, H, rgb, text, tagbox, rr, circle, line

GOLD = rgb("#F2C14E"); DIM = rgb("#8E9BB8"); RED = rgb("#E5484D")
bg = D.bg_outdoor(1760, moon=None)
arr = bg if isinstance(bg, np.ndarray) else None
if arr is None:
    raise SystemExit("bg type %s" % type(bg))
h, w = arr.shape[:2]
bgra = np.dstack([arr, np.full((h, w), 255, np.uint8)]) if arr.shape[2] == 3 else arr.copy()
bgra = np.ascontiguousarray(bgra)
buf = bytearray(bgra.tobytes())
s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h)
c = cairo.Context(s)

def flag(x, y, col):
    c.set_source_rgba(*rgb("#DCE8FF")); c.set_line_width(6); c.move_to(x, y); c.line_to(x, y - 120); c.stroke()
    c.move_to(x, y - 120); c.line_to(x + 70, y - 95); c.line_to(x, y - 70); c.close_path(); c.set_source_rgba(*col); c.fill()

def dash(pts, col, wd=7):
    c.set_source_rgba(*col); c.set_line_width(wd); c.set_dash([22, 16]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke(); c.set_dash([])

def pit(x, y, r=62):
    c.new_path(); c.save(); c.translate(x, y); c.scale(1, 0.42); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0.02, 0.03, 0.07, 1); c.fill_preserve(); c.set_source_rgba(*RED[:3], 0.9); c.set_line_width(4); c.stroke()

# --- ecran partage : gauche YOUR PLAN, droite GOD'S PLAN
c.new_path(); c.rectangle(0, 0, 540, H); c.set_source_rgba(0, 0, 0, 0.22); c.fill()
c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(5); c.move_to(540, 0); c.line_to(540, H); c.stroke()
tagbox(c, 270, 300, "YOUR PLAN", size=44, bg=DIM, fg=rgb("#0B0E16"))
tagbox(c, 810, 300, "GOD'S PLAN", size=44)
BOT, TOP = 1560, 560
# gauche : ligne droite vers le haut
dash([(270, BOT - 95), (270, TOP + 20)], DIM)
for y, t in ((1300, "JOB"), (1060, "HOUSE"), (820, "TRIP")):
    circle(c, 270, y, 12, DIM); text(c, t, 270 + 105, y, 30, DIM)
flag(270, TOP + 10, DIM)
fig(c, 270, BOT + 190, D.STAND, hero=False, s=0.4)
# droite : chemin sinueux qui contourne trois trous
pits = [(860, 1330), (740, 1090), (870, 850)]
for p in pits: pit(*p, r=58)
def path():
    c.new_path(); c.move_to(810, BOT - 95)
    c.curve_to(800, 1410, 660, 1410, 670, 1330)
    c.curve_to(680, 1230, 950, 1210, 940, 1090)
    c.curve_to(930, 990, 660, 960, 680, 850)
    c.curve_to(695, 760, 800, 720, 810, TOP + 20)
c.set_source_rgba(*ACC[:3], 0.25); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); path(); c.stroke()
c.set_source_rgba(*ACC); c.set_line_width(8); c.set_dash([24, 16]); path(); c.stroke(); c.set_dash([])
for (x, y) in pits: text(c, "NO", x, y - 56, 30, RED)
flag(810, TOP + 10, GOLD)
fig(c, 810, BOT + 190, D.STAND, hero=True, s=0.4)
s.flush()
out = np.frombuffer(buf, np.uint8).reshape(h, w, 4)[:, :, :3]
cv2.imwrite("/home/claude/Red Kop - test Your plan vs God plan.jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 93])

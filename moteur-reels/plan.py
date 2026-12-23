"""Reel sans voix « Your plan / God's plan » : ecran coupe haut et bas, style bleu nuit.
Usage : python3 plan.py [stills t1 t2 ...]   (LANGUE=ar pour la version arabe)"""
import math, os, subprocess, sys
os.environ.setdefault("THEME", "p1")
import numpy as np, cv2
import cairocffi as cairo
import adulte as D
from adulte import fig, pose, P, ACC, W, H, rgb, text, rr, circle, ease, lerp

AR = os.environ.get("LANGUE") == "ar"
FPS = 30
DUR = 22.0 if AR else 20.0
OUT = "plan_ar" if AR else "plan_en"
T1 = "اختيارك لنفسك" if AR else "YOUR PLAN"
T2 = "اختيار الله لك" if AR else "GOD'S PLAN"
Q = ["أيُّ قاربٍ فاتك", "وتحمد الله عليه اليوم؟"] if AR else ["WHICH MISSED BOAT", "ARE YOU THANKFUL FOR?"]
CTA = ["تابعنا للحلقات القادمة", "فضلًا وليس أمرًا"]

BGC = rgb("#080C18"); GOLD = rgb("#F2C14E"); DIM = rgb("#8E9BB8"); WHITE = rgb("#EAF0FF")
PH = 600                      # hauteur d'un panneau
PY1, PY2 = 250, 990           # haut des deux panneaux
YW = 440                      # ligne d'eau (local)
DOCK_Y, DOCK_X = 410, 420     # dessus et bout du quai
S = 0.40
U = D.U0 * S
RS = np.random.RandomState(5)
STARS = [(RS.uniform(0, W), RS.uniform(10, YW - 120), RS.uniform(1.2, 2.6), RS.uniform(0, 6)) for _ in range(46)]


def k(t, a, b):
    return ease(float(np.clip((t - a) / (b - a), 0, 1)))


def mixc(a, b, x):
    return tuple(lerp(a[i], b[i], x) for i in range(3)) + (1,)


def sky(c, t, dawn):
    top = mixc(rgb("#0D1426"), rgb("#22335E"), dawn)
    bot = mixc(rgb("#1D2944"), rgb("#6C6A8C"), dawn)
    g = cairo.LinearGradient(0, 0, 0, YW)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot)
    c.rectangle(0, 0, W, YW); c.set_source(g); c.fill()
    for x, y, r, ph in STARS:
        a = (0.35 + 0.3 * math.sin(t * 1.7 + ph)) * (1 - dawn)
        if a > 0.02:
            circle(c, x, y, r, (0.85, 0.9, 1, a))


def moon(c, x, y, a=1.0, r=40):
    g = cairo.RadialGradient(x, y, r * 0.6, x, y, r * 4)
    g.add_color_stop_rgba(0, 0.8, 0.86, 1, 0.22 * a); g.add_color_stop_rgba(1, 0.8, 0.86, 1, 0)
    c.set_source(g); c.arc(x, y, r * 4, 0, 2 * math.pi); c.fill()
    circle(c, x, y, r, (0.92, 0.94, 1, a))


def sunglow(c, x, a):
    if a <= 0:
        return
    g = cairo.RadialGradient(x, YW, 10, x, YW, 520)
    g.add_color_stop_rgba(0, 1.0, 0.80, 0.45, 0.85 * a)
    g.add_color_stop_rgba(0.35, 0.95, 0.62, 0.35, 0.35 * a)
    g.add_color_stop_rgba(1, 0.95, 0.62, 0.35, 0)
    c.rectangle(0, 0, W, YW); c.set_source(g); c.fill()
    c.arc(x, YW, 46 * a, math.pi, 2 * math.pi); c.set_source_rgba(1, 0.9, 0.62, a); c.fill()


def water(c, t, dawn):
    a = mixc(rgb("#16264A"), rgb("#2A4374"), dawn); b = mixc(rgb("#0B1326"), rgb("#152447"), dawn)
    g = cairo.LinearGradient(0, YW, 0, PH)
    g.add_color_stop_rgba(0, *a); g.add_color_stop_rgba(1, *b)
    c.rectangle(0, YW, W, PH - YW); c.set_source(g); c.fill()
    c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(5):
        y = YW + 22 + i * 30
        off = (t * (28 + i * 9) + i * 137) % 240
        c.set_source_rgba(0.75, 0.85, 1, 0.16 - i * 0.02)
        x = -240 + off
        while x < W:
            c.move_to(x, y); c.curve_to(x + 22, y - 7, x + 48, y - 7, x + 70, y); c.stroke()
            x += 240


def dock(c):
    for x in (70, 210, 350):
        rr(c, x, DOCK_Y + 6, 16, PH - DOCK_Y, 3, rgb("#1B2742"))
    rr(c, -20, DOCK_Y, DOCK_X + 20, 20, 5, rgb("#3A4D78"))
    c.set_source_rgba(*rgb("#5C74A8")); c.set_line_width(3); c.move_to(0, DOCK_Y + 1); c.line_to(DOCK_X, DOCK_Y + 1); c.stroke()
    rr(c, DOCK_X - 22, DOCK_Y - 26, 12, 28, 3, rgb("#5C74A8"))


def boat(c, x, t, col=None, draw=True):
    """Petit bateau a voile ; renvoie le y du fond (ou s'assoit le passager)."""
    col = col or rgb("#9AA7C4")
    y = YW - 2 + 4 * math.sin(t * 2.3 + x * 0.01)
    if not draw:
        return y - 24
    c.new_path(); c.move_to(x - 86, y - 26); c.line_to(x + 86, y - 26); c.curve_to(x + 70, y + 16, x - 70, y + 16, x - 86, y - 26)
    c.set_source_rgba(*col); c.fill()
    c.set_source_rgba(*rgb("#DCE8FF")); c.set_line_width(5); c.move_to(x + 30, y - 26); c.line_to(x + 30, y - 150); c.stroke()
    c.new_path(); c.move_to(x + 36, y - 146); c.line_to(x + 96, y - 44); c.line_to(x + 36, y - 44); c.close_path()
    c.set_source_rgba(*rgb("#DCE8FF")); c.fill()
    return y - 24


def island(c):
    c.new_path(); c.save(); c.translate(960, YW + 6); c.scale(1, 0.28); c.arc(0, 0, 170, math.pi, 2 * math.pi); c.restore()
    c.set_source_rgba(*rgb("#C9B37A")); c.fill()
    bx, by = 1000, YW - 38
    c.set_source_rgba(*rgb("#6B5A3E")); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(bx, by); c.curve_to(bx + 6, by - 70, bx - 26, by - 130, bx - 34, by - 176); c.stroke()
    tx, ty = bx - 34, by - 176
    c.set_source_rgba(*rgb("#3E8F6A")); c.set_line_width(11)
    for ang in (-2.9, -2.3, -1.6, -0.9, -0.3):
        ex, ey = tx + 92 * math.cos(ang), ty + 62 * math.sin(ang) + 34
        c.move_to(tx, ty); c.curve_to(tx + 40 * math.cos(ang), ty - 30, ex, ey - 44, ex, ey); c.stroke()


def ship(c, x, t):
    """Grand navire, proue a gauche, centre x."""
    y = YW + 6 + 3 * math.sin(t * 1.4)
    L, Hh = 330, 120
    c.new_path(); c.move_to(x - L, y - Hh); c.line_to(x + L - 30, y - Hh); c.line_to(x + L - 60, y + 8); c.line_to(x - L + 80, y + 8)
    c.close_path(); c.set_source_rgba(*rgb("#2F6FE0")); c.fill()
    c.rectangle(x - L + 30, y - Hh, 2 * L - 62, 16); c.set_source_rgba(*rgb("#DCE8FF")); c.fill()
    rr(c, x - 190, y - Hh - 80, 400, 82, 8, rgb("#EAF0FF"))
    rr(c, x - 110, y - Hh - 140, 250, 62, 8, rgb("#DCE8FF"))
    for i, fx in enumerate((x - 40, x + 60)):
        rr(c, fx, y - Hh - 200, 44, 64, 5, rgb("#F2C14E")); rr(c, fx, y - Hh - 200, 44, 14, 4, rgb("#0D1426"))
    fl = 0.75 + 0.25 * math.sin(t * 3.1)
    for i in range(8):
        rr(c, x - 168 + i * 46, y - Hh - 58, 26, 26, 5, (1.0, 0.82, 0.42, fl if i % 3 else 1))
    for i in range(5):
        rr(c, x - 90 + i * 46, y - Hh - 122, 24, 22, 5, (1.0, 0.82, 0.42, 1))
    for i in range(9):
        circle(c, x - L + 120 + i * 58, y - Hh + 52, 9, (1.0, 0.86, 0.5, 0.95))
    c.set_source_rgba(*rgb("#DCE8FF")); c.set_line_width(4); c.move_to(x - L + 26, y - Hh); c.line_to(x - L + 26, y - Hh - 90); c.stroke()
    c.new_path(); c.move_to(x - L + 26, y - Hh - 90); c.line_to(x - L + 80, y - Hh - 72); c.line_to(x - L + 26, y - Hh - 54)
    c.close_path(); c.set_source_rgba(*GOLD); c.fill()
    return y - Hh


def panel(c, py, draw, t):
    c.save(); c.translate(0, py)
    c.new_path(); rr(c, 24, 0, W - 48, PH, 30); c.clip()
    draw(c, t)
    c.restore()
    c.new_path(); rr(c, 24, py, W - 48, PH, 30)
    c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(3); c.stroke()


SITQ = pose(hip=(0, -1.85), neck=(0.1, -4.3), f1=(0.75, 0), f2=(0.95, 0), h1=(0.85, -2.1), h2=(1.0, -2.05))
SITSADQ = pose(hip=(0, -1.85), neck=(0.5, -4.05), hd=(0.3, 0.3), f1=(0.7, 0.25), f2=(0.9, 0.3), h1=(0.75, -2.1), h2=(0.95, -2.05))
SITB = pose(hip=(0, -1.85), neck=(0.1, -4.3), f1=(0.8, -1.25), f2=(1.0, -1.2), h1=(0.85, -2.3), h2=(1.0, -2.25))
REACHQ = pose(neck=(0.5, -5.75), hip=(0.1, -3.4), h1=(1.3, -5.0), h2=(1.85, -5.25), f1=(-0.5, 0), f2=(0.45, 0))


def top(c, t):
    sky(c, t, 0); moon(c, 860, 110)
    water(c, t, 0); island(c); dock(c)
    bx = 520 + (760 - 520) * k(t, 3.3, 9.0)
    seat = boat(c, bx, t, draw=False)
    if not (3.3 <= t < 9.0):
        boat(c, bx, t)
    if t < 2.7:                                   # il court sur le quai
        x = lerp(60, 400, k(t, 0.3, 2.7))
        fig(c, x, DOCK_Y, D.walk(t * 9), hero=False, s=S)
    elif t < 3.3:                                 # il saute dans le bateau
        u = (t - 2.7) / 0.6
        x = lerp(400, bx - 20, ease(u)); y = lerp(DOCK_Y, seat + 1.85 * U, ease(u)) - 70 * math.sin(u * math.pi)
        fig(c, x, y, D.mix(D.walk(0.6), SITB, ease(u)), hero=False, s=S)
    elif t < 9.0:                                 # traversee
        fig(c, bx - 20, seat + 1.85 * U, SITB, hero=False, s=S)
        boat(c, bx, t)
    elif t < 9.9:                                 # il descend sur l'ile
        u = (t - 9.0) / 0.9
        x = lerp(bx - 20, 895, ease(u)); y = lerp(seat + 1.85 * U, YW - 30, ease(u)) - 50 * math.sin(u * math.pi)
        fig(c, x, y, D.mix(SITB, D.STAND, ease(u)), hero=False, s=S)
    else:
        b = 0.05 * abs(math.sin(t * 5)) if t < 12.5 else 0
        p = D.ARMSUP if t < 12.5 else D.mix(D.ARMSUP, D.STAND, k(t, 12.5, 13.2))
        fig(c, 895, YW - 30 - b * U, p, hero=False, s=S)


def bottom(c, t):
    dawn = k(t, 9.6, 13.0)
    sky(c, t, dawn)
    mk = k(t, 5.6, 10.6)
    if mk < 1:
        moon(c, lerp(240, 1010, mk), 110 + 300 * mk * mk, 1 - k(t, 9.4, 10.6))
    sunglow(c, 860, dawn * 0.9)
    water(c, t, dawn); dock(c)
    bx = 520 + (1300 - 520) * k(t, 1.4, 6.5)      # le petit bateau part sans lui
    if bx < 1250:
        seat = boat(c, bx, t, draw=False)
        fig(c, bx - 20, seat + 1.85 * U, SITB, hero=False, s=S, alpha=0.9)
        boat(c, bx, t)
    sx = lerp(1560, 770, k(t, 11.0, 15.0))        # le grand navire arrive
    deck = None
    if t > 10.8:
        deck = ship(c, sx, t)
        if t > 15.0:                              # passerelle
            g = k(t, 15.0, 15.8)
            c.set_source_rgba(*rgb("#DCE8FF")); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(DOCK_X - 6, DOCK_Y + 4); c.line_to(lerp(DOCK_X - 6, sx - 300, g), lerp(DOCK_Y + 4, deck + 14, g)); c.stroke()
    ex = DOCK_X - 34
    if t < 3.5:
        x = lerp(-40, ex - 20, k(t, 0.3, 3.5)); fig(c, x, DOCK_Y, D.walk(t * 9), hero=True, s=S)
    elif t < 4.6:
        fig(c, ex - 20, DOCK_Y, D.mix(D.walk(1.0), REACHQ, k(t, 3.5, 3.8)), hero=True, s=S)
    elif t < 5.6:
        fig(c, ex - 20, DOCK_Y, D.mix(REACHQ, D.SAD, k(t, 4.6, 5.4)), hero=True, s=S)
    elif t < 14.3:
        u = k(t, 5.6, 6.5)
        fig(c, lerp(ex - 20, ex, u), lerp(DOCK_Y, DOCK_Y + 1.85 * U, u), D.mix(D.SAD, SITSADQ, u), hero=True, s=S)
    elif t < 15.2:
        u = k(t, 14.3, 15.2)
        fig(c, ex, lerp(DOCK_Y + 1.85 * U, DOCK_Y, u), D.mix(SITSADQ, D.ARMSUP, u), hero=True, s=S)
    elif t < 16.2:
        fig(c, ex, DOCK_Y - 0.06 * U * abs(math.sin(t * 6)), D.ARMSUP, hero=True, s=S)
    else:
        u = k(t, 16.2, 18.6)
        x = lerp(ex, sx - 250, u)
        y = DOCK_Y if x < DOCK_X else lerp(DOCK_Y + 4, deck + 14, min(1.0, (x - DOCK_X) / max(1, (sx - 300 - DOCK_X)))) - 4
        fig(c, x, y, D.walk(t * 8) if u < 1 else D.ARMSUP, hero=True, s=S)


def title(c, y, s, bg, fg, a=1.0):
    size = 50 if AR else 46
    w = D.tw(c, s, size * (1.25 if AR else 1)) + size * 1.5
    c.push_group()
    rr(c, W / 2 - w / 2, y - size * 0.9, w, size * 1.8, size * 0.9, bg)
    text(c, s, W / 2, y + (9 if AR else 0), size, fg)
    c.pop_group_to_source(); c.paint_with_alpha(a)


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgba(*BGC); c.paint()
    panel(c, PY1, top, t); panel(c, PY2, bottom, t)
    a = k(t, 0.0, 0.5)
    title(c, PY1 - 70, T1, DIM, rgb("#0B0E16"), a)
    title(c, PY2 - 70, T2, ACC, rgb("#0B0E16"), a)
    q = k(t, 17.2, 18.0)
    if q > 0:                                     # question finale sur le panneau du haut
        c.new_path(); rr(c, 24, PY1, W - 48, PH, 30); c.set_source_rgba(0.03, 0.05, 0.10, 0.82 * q); c.fill()
        size = 62 if AR else 58
        ctak = k(t, 18.5, 19.1) if AR else 0
        y0 = PY1 + PH / 2 - 45 - 50 * ctak
        c.push_group()
        text(c, Q[0], W / 2, y0, size, WHITE); text(c, Q[1], W / 2, y0 + (100 if AR else 86), size, GOLD)
        c.pop_group_to_source(); c.paint_with_alpha(q)
        if ctak > 0:
            c.push_group()
            text(c, CTA[0], W / 2, y0 + 250, 44, ACC); text(c, CTA[1], W / 2, y0 + 320, 38, DIM)
            c.pop_group_to_source(); c.paint_with_alpha(ctak)
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, buffer=s.get_data())[:, :, :3].copy()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in sys.argv[2:]:
            cv2.imwrite(f"{OUT}_{t}.jpg", frame(float(t)))
        sys.exit()
    out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                            "-pix_fmt", "yuv420p", f"{OUT}_video.tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        out.stdin.write(frame(i / FPS).tobytes())
    out.stdin.close(); out.wait()
    os.replace(f"{OUT}_video.tmp.mp4", f"{OUT}_video.mp4")

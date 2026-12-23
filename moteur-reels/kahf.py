"""Reel arabe sans voix : la grotte s'effondre, il fuit, et sort sur une vallee au lever du soleil.
Verset : Al-Baqara 216. Usage : python3 kahf.py [stills t1 t2 ...]"""
import math, os, subprocess, sys
os.environ["THEME"] = "p1"; os.environ["LANGUE"] = "ar"
import numpy as np, cv2
import cairocffi as cairo
import adulte as D
from adulte import fig, pose, P, ACC, W, H, rgb, text, rr, circle, ease, lerp
from doua import layer, put, fade

FPS, DUR = 30, 23.6
GY = 1330
S = 0.62
U = D.U0 * S
MOUTH = 2400
C_IN = rgb("#0E1428"); C_ROCK = rgb("#04060C"); GOLD = rgb("#F2C14E"); DIM = rgb("#8E9BB8"); WHITE = rgb("#EAF0FF")
HOOK = ["انهار عليه كلُّ شيء…", "ثم شكر الله. لماذا؟"]
MID = "ظنَّ أنها النهاية…"
V1, V2 = "وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا", "وَهُوَ خَيْرٌ لَّكُمْ"
REF = "سورة البقرة · الآية 216"
CTA = ["تابعنا للحلقات القادمة", "فضلًا وليس أمرًا"]
T_V = 15.8
ACC8 = tuple(int(v * 255) for v in ACC[:3])
LV1 = layer(V1, 100, (255, 255, 255)); LV2 = layer(V2, 112, (242, 193, 78), 0.35); LREF = layer(REF, 46, (220, 228, 245), 0.2)
RS = np.random.RandomState(11)
STAL = [(x, RS.uniform(40, 130), RS.uniform(18, 34)) for x in np.arange(-400, MOUTH - 40, 95) + RS.uniform(-25, 25, len(np.arange(-400, MOUTH - 40, 95)))]
FLOW = [(x, RS.uniform(22, 46), RS.randint(0, 4), RS.uniform(0, 6)) for x in np.arange(MOUTH + 50, 3800, 46) + RS.uniform(-14, 14, len(np.arange(MOUTH + 50, 3800, 46)))]
FCOL = [rgb("#FF7EB6"), rgb("#FFD166"), rgb("#FFFFFF"), rgb("#FF6B6B")]


def k(t, a, b):
    return ease(float(np.clip((t - a) / (b - a), 0, 1)))


def ceil_y(x):
    return GY - 560 - 30 * math.sin(x * 0.006) - 18 * math.sin(x * 0.017 + 1)


def hero_x(t):
    if t < 5.0:
        return 420.0
    if t < 10.8:
        return lerp(420, 2520, (t - 5.0) / 5.8)
    return lerp(2520, 2860, k(t, 10.8, 13.0))


def cam(t):
    if t < 10.8:
        return hero_x(t) - 400
    return lerp(2120, 2530, k(t, 10.8, 13.4))


def shake(t):
    a = 0.0
    if 2.8 < t < 10.5:
        a = 10 * k(t, 2.8, 3.6) * (1 - k(t, 9.3, 10.5))
    a += 30 * max(0.0, 1 - abs(t - 4.4) / 0.35)
    for t0 in ROCKT:
        a += 12 * max(0.0, 1 - abs(t - (t0 + 0.55)) / 0.25)
    return a * math.sin(t * 47), a * 0.7 * math.cos(t * 39)


ROCKT = [5.3, 5.9, 6.5, 7.1, 7.8, 8.5, 9.2]
ROCKS = [(3.0, 300, 15, 1), (3.3, 690, 19, 2), (3.55, 250, 16, 3), (3.85, 560, 95, 4)]
ROCKS += [(t0, hero_x(t0 + 0.55) - 210 - 30 * (i % 2), 55 + 12 * (i % 3), 5 + i) for i, t0 in enumerate(ROCKT)]


def rock(c, x, y, r, seed, rot=0.0):
    rs = np.random.RandomState(seed)
    n = 8
    pts = [(x + r * rs.uniform(0.72, 1.05) * math.cos(rot + i * 2 * math.pi / n), y + r * 0.8 * rs.uniform(0.72, 1.05) * math.sin(rot + i * 2 * math.pi / n)) for i in range(n)]
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path(); c.set_source_rgba(*rgb("#232C45")); c.fill_preserve()
    c.set_source_rgba(*rgb("#46557F")); c.set_line_width(3); c.stroke()


def outside(c, t, cx):
    g = cairo.LinearGradient(0, 0, 0, GY)
    g.add_color_stop_rgba(0, *rgb("#16224A")); g.add_color_stop_rgba(0.55, *rgb("#4F5590")); g.add_color_stop_rgba(0.88, *rgb("#E58F5E")); g.add_color_stop_rgba(1, *rgb("#F7C77B"))
    c.rectangle(0, 0, W, GY); c.set_source(g); c.fill()
    sx, sy = 3270 - cx, GY - 250
    g = cairo.RadialGradient(sx, sy, 20, sx, sy, 620)
    g.add_color_stop_rgba(0, 1, 0.93, 0.7, 0.9); g.add_color_stop_rgba(0.3, 1, 0.8, 0.5, 0.35); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.rectangle(0, 0, W, GY); c.set_source(g); c.fill()
    circle(c, sx, sy, 78, (1, 0.96, 0.8, 1))
    c.set_source_rgba(0.1, 0.12, 0.25, 0.8); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(5):
        bx = sx - 360 + i * 95 + 30 * math.sin(t * 0.6 + i); by = sy - 250 - 46 * (i % 3) + 10 * math.sin(t * 1.1 + i * 2)
        fl = 10 * math.sin(t * 7 + i)
        c.move_to(bx - 20, by - fl); c.line_to(bx, by); c.line_to(bx + 20, by - fl); c.stroke()
    for par, col, amp, base in ((0.55, rgb("#2B5D63"), 70, 200), (0.8, rgb("#2F7D55"), 46, 110)):
        c.new_path(); c.move_to(0, GY)
        for x in range(0, W + 30, 30):
            wx = x + cx * par
            c.line_to(x, GY - base - amp * math.sin(wx * 0.0042 + par * 5) - amp * 0.4 * math.sin(wx * 0.011))
        c.line_to(W, GY); c.close_path(); c.set_source_rgba(*col); c.fill()
    g = cairo.LinearGradient(0, GY, 0, H)
    g.add_color_stop_rgba(0, *rgb("#3C9A63")); g.add_color_stop_rgba(1, *rgb("#184A35"))
    c.rectangle(0, GY, W, H - GY); c.set_source(g); c.fill()
    lx, ly = 3190 - cx, GY + 210
    c.new_path(); c.save(); c.translate(lx, ly); c.scale(1, 0.24); c.arc(0, 0, 380, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*rgb("#6FB7F0")); c.fill()
    c.set_source_rgba(1, 0.95, 0.75, 0.75); c.set_line_width(5)
    for i in range(4):
        w = 150 - i * 28 + 16 * math.sin(t * 2 + i)
        c.move_to(lx + 60 - w / 2, ly - 40 + i * 26); c.line_to(lx + 60 + w / 2, ly - 40 + i * 26); c.stroke()
    for wx, sc in ((3050, 1.0), (3500, 0.85), (3760, 1.15)):
        x = wx - cx
        rr(c, x - 13 * sc, GY - 210 * sc, 26 * sc, 214 * sc, 6, rgb("#5A4632"))
        for dx, dy, r in ((0, -290, 105), (-80, -235, 78), (82, -240, 80), (0, -205, 86)):
            circle(c, x + dx * sc, GY + dy * sc, r * sc, rgb("#2E8B57"))
        for dx, dy in ((-60, -260), (40, -310), (70, -215), (-20, -200), (10, -255)):
            circle(c, x + dx * sc, GY + dy * sc, 13 * sc, GOLD)
    for wx, hgt, ci, ph in FLOW:
        x = wx - cx
        if -20 < x < W + 20:
            sw = 4 * math.sin(t * 2 + ph)
            y0 = GY + 26 + (ci * 37 + int(wx)) % 120
            c.set_source_rgba(*rgb("#1F6B45")); c.set_line_width(4); c.move_to(x, y0); c.line_to(x + sw, y0 - hgt); c.stroke()
            circle(c, x + sw, y0 - hgt, 9, FCOL[ci]); circle(c, x + sw, y0 - hgt, 3.5, rgb("#FFB703"))


def cave(c, t, cx, fire):
    mx = MOUTH - cx
    if mx < -50:
        return
    x0 = -60
    # masse de la montagne (au-dessus du plafond)
    c.new_path(); c.move_to(x0, -60); c.line_to(mx - 150, -60); c.line_to(mx - 70, 220); c.line_to(mx - 110, 430); c.line_to(mx - 20, ceil_y(MOUTH) - 90)
    c.line_to(mx, ceil_y(MOUTH))
    xs = np.arange(MOUTH, cx + x0 - 40, -40)
    for wx in xs:
        c.line_to(wx - cx, ceil_y(wx))
    c.line_to(x0, ceil_y(cx + x0)); c.close_path(); c.set_source_rgba(*C_ROCK); c.fill()
    # cavite
    c.new_path(); c.move_to(x0, GY); c.line_to(x0, ceil_y(cx + x0))
    for wx in xs[::-1]:
        c.line_to(wx - cx, ceil_y(wx))
    c.line_to(mx, ceil_y(MOUTH)); c.line_to(mx + 22, GY - 300); c.line_to(mx, GY); c.close_path()
    c.set_source_rgba(*C_IN); c.fill_preserve()
    c.save(); c.clip()
    if fire > 0:
        fx, fy = 560 - cx, GY - 60
        fl = 0.9 + 0.1 * math.sin(t * 17) * math.sin(t * 7.3)
        g = cairo.RadialGradient(fx, fy, 10, fx, fy, 620)
        g.add_color_stop_rgba(0, 1, 0.72, 0.35, 0.55 * fire * fl); g.add_color_stop_rgba(0.4, 1, 0.55, 0.25, 0.18 * fire); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
        c.set_source(g); c.paint()
    if mx < W + 900:
        g = cairo.RadialGradient(mx + 40, GY - 260, 40, mx + 40, GY - 260, 950)
        g.add_color_stop_rgba(0, 1, 0.9, 0.68, 0.62); g.add_color_stop_rgba(0.45, 1, 0.82, 0.55, 0.2); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
        c.set_source(g); c.paint()
    c.restore()
    for wx, ln, wd in STAL:
        x = wx - cx
        if -80 < x < W + 80:
            y = ceil_y(wx) - 4
            c.new_path(); c.move_to(x - wd, y); c.line_to(x + wd, y); c.line_to(x + wd * 0.15, y + ln); c.close_path()
            c.set_source_rgba(*C_ROCK); c.fill()
    c.rectangle(x0, GY, mx - x0, H - GY); c.set_source_rgba(*C_ROCK); c.fill()
    c.set_source_rgba(*rgb("#2A3555")); c.set_line_width(3); c.move_to(x0, GY); c.line_to(mx, GY); c.stroke()


def campfire(c, t, cx, fire):
    fx = 560 - cx
    for a in (-0.35, 0.35):
        c.save(); c.translate(fx, GY - 12); c.rotate(a); rr(c, -52, -9, 104, 18, 8, rgb("#4A3626")); c.restore()
    if fire > 0:
        for i, (w, hh, col) in enumerate(((44, 120, (1, 0.45, 0.15, 0.95)), (30, 86, (1, 0.72, 0.25, 0.95)), (16, 50, (1, 0.93, 0.6, 1)))):
            hh = hh * fire * (0.85 + 0.15 * math.sin(t * (13 + i * 4) + i))
            sw = 8 * math.sin(t * 9 + i * 2)
            c.new_path(); c.move_to(fx - w, GY - 22); c.curve_to(fx - w, GY - 22 - hh * 0.5, fx + sw - 6, GY - 22 - hh * 0.7, fx + sw, GY - 22 - hh)
            c.curve_to(fx + sw + 6, GY - 22 - hh * 0.7, fx + w, GY - 22 - hh * 0.5, fx + w, GY - 22); c.close_path()
            c.set_source_rgba(*col); c.fill()


def rocks(c, t, cx):
    for t0, wx, r, seed in ROCKS:
        if t < t0:
            continue
        u = min(1.0, (t - t0) / 0.55)
        y0 = ceil_y(wx) + r * 0.5; y1 = GY - r * 0.62
        y = lerp(y0, y1, u * u)
        x = wx - cx
        if -200 < x < W + 200:
            rock(c, x, y, r, seed, rot=(1 - u) * 2.2)
            d = t - (t0 + 0.55)
            if 0 <= d < 0.7:
                for i in range(6):
                    a = (1 - d / 0.7) * 0.45
                    circle(c, x + (i - 2.5) * r * 0.5 * (1 + d * 2), GY - 12 - d * 70 * (0.5 + (i % 3) * 0.4), r * 0.28 * (1 + d), (0.75, 0.8, 0.9, a))


SITF = pose(hip=(0, -0.35), neck=(0.15, -2.8), f1=(1.25, 0), f2=(1.45, 0), h1=(1.55, -1.7), h2=(1.75, -1.5))
LOOKUP = pose(hip=(0, -0.35), neck=(-0.15, -2.85), hd=(-0.15, -0.12), f1=(1.25, 0), f2=(1.45, 0), h1=(-0.5, -3.9), h2=(0.6, -4.1), eb=1)
PANIC = pose(neck=(-0.1, -5.9), h1=(-0.8, -6.6), h2=(0.75, -6.8), eb=1)


def hero(c, t, cx):
    x = hero_x(t) - cx
    if t < 3.0:
        b = 0.02 * math.sin(t * 2)
        p = dict(SITF); p["neck"] = (0.15, -2.8 + b)
        fig(c, x, GY, p, hero=True, s=S)
    elif t < 4.45:
        fig(c, x, GY, D.mix(SITF, LOOKUP, k(t, 3.0, 3.35)), hero=True, s=S)
    elif t < 5.0:
        fig(c, x, GY, D.mix(LOOKUP, PANIC, k(t, 4.45, 4.85)), hero=True, s=S)
    elif t < 10.8:
        p = D.walk(t * 15); p["neck"] = (p["neck"][0] + 0.5, p["neck"][1] + 0.12)
        fig(c, x, GY, p, hero=True, s=S)
    elif t < 13.0:
        fig(c, x, GY, D.walk(t * 6.5), hero=True, s=S)
    elif t < 15.4:
        b = 0.05 * abs(math.sin(t * 5))
        fig(c, x, GY - b * U, D.mix(D.STAND, D.ARMSUP, k(t, 13.0, 13.5)), hero=True, s=S)
    else:
        fig(c, x, GY, D.mix(D.ARMSUP, D.STAND, k(t, 15.4, 16.2)), hero=True, s=S)


def txt2(c, lines, y, a, cols, size=64, gap=104):
    if a <= 0:
        return
    c.push_group()
    for i, s in enumerate(lines):
        text(c, s, W / 2 + 3, y + i * gap + 4, size, (0, 0, 0, 0.6)); text(c, s, W / 2, y + i * gap, size, cols[i])
    c.pop_group_to_source(); c.paint_with_alpha(a)


def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sx, sy = shake(t)
    cx = cam(t) + sx
    c.translate(0, sy)
    c.set_source_rgba(*C_ROCK); c.paint()
    fire = 1 - k(t, 4.3, 4.5)
    if cx + W > MOUTH - 100:
        outside(c, t, cx)
    cave(c, t, cx, fire)
    campfire(c, t, cx, fire)
    rocks(c, t, cx)
    hero(c, t, cx)
    c.identity_matrix()
    txt2(c, HOOK, 400, k(t, 0.0, 0.3) * (1 - k(t, 4.6, 5.1)), (WHITE, GOLD), size=66)
    txt2(c, [MID], 430, k(t, 6.2, 6.6) * (1 - k(t, 9.4, 9.9)), (WHITE,), size=66)
    v = k(t, T_V - 0.6, T_V + 0.2)
    if v > 0:
        g = cairo.LinearGradient(0, 0, 0, 1050)
        g.add_color_stop_rgba(0, 0.03, 0.05, 0.12, 0.78 * v); g.add_color_stop_rgba(0.75, 0.03, 0.05, 0.12, 0.55 * v); g.add_color_stop_rgba(1, 0.03, 0.05, 0.12, 0)
        c.rectangle(0, 0, W, 1050); c.set_source(g); c.fill()
    ck = k(t, 19.5, 20.1)
    if ck > 0:
        c.push_group()
        text(c, CTA[0], W / 2, 800, 46, ACC); text(c, CTA[1], W / 2, 868, 40, WHITE)
        c.pop_group_to_source(); c.paint_with_alpha(ck)
    s.flush()
    fr = np.ndarray((H, W, 4), np.uint8, buffer=s.get_data())[:, :, :3].copy()
    k1 = fade(t, T_V); k2 = fade(t, T_V + 1.5); k3 = fade(t, T_V + 2.8)
    put(fr, LV1, W / 2, 400 + (1 - k1) * 18, k1)
    put(fr, LV2, W / 2, 555 + (1 - k2) * 18, k2)
    put(fr, LREF, W / 2, 690, k3)
    return fr


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in sys.argv[2:]:
            cv2.imwrite(f"kahf_{t}.jpg", frame(float(t)))
        sys.exit()
    out = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                            "-pix_fmt", "yuv420p", "kahf_video.tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(FPS * DUR)):
        out.stdin.write(frame(i / FPS).tobytes())
    out.stdin.close(); out.wait()
    os.replace("kahf_video.tmp.mp4", "kahf_video.mp4")

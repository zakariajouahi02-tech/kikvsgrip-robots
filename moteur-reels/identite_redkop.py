import math, random
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 540, 960
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def hx(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def line(c, pts, w, col):
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgba(*col)
    c.stroke()


def figure(c, x, gy, Ht, head, rim, body=hx("0B0C10"), glow=None, lean=0.0, arm=None):
    u = Ht / 7.0
    top = gy - Ht
    hip = top + u * 3.45
    nk = top + u * 1.05
    parts = []
    for s in (-1, 1):
        parts.append(([(x + s * u * 0.17, hip), (x + s * u * 0.32 + lean * 0.3, top + u * 5.15),
                       (x + s * u * 0.36, gy - u * 0.08)], u * 0.3))
    parts.append(([(x + lean * 0.6, nk), (x + lean * 0.3, hip)], u * 0.62))
    for s in (-1, 1):
        parts.append(([(x + s * u * 0.27 + lean * 0.6, top + u * 1.35), (x + s * u * 0.5, top + u * 2.4),
                       (x + s * u * 0.46, top + u * 3.25)], u * 0.25))
    if glow:
        g = cairo.RadialGradient(x + lean, top + u * 0.5, 0, x + lean, top + u * 0.5, u * 1.6)
        g.add_color_stop_rgba(0, *glow[:3], 0.35)
        g.add_color_stop_rgba(1, *glow[:3], 0)
        c.set_source(g)
        c.arc(x + lean, top + u * 0.5, u * 1.6, 0, 2 * math.pi)
        c.fill()
    for pts, w in parts:
        line(c, pts, w + 5, rim)
    for s in (-1, 1):
        c.save()
        c.translate(x + s * u * 0.42, gy - u * 0.06)
        c.scale(u * 0.24, u * 0.1)
        c.arc(0, 0, 1, 0, 2 * math.pi)
        c.restore()
        c.set_source_rgba(*body)
        c.fill()
    for pts, w in parts:
        line(c, pts, w, body)
    if arm:
        pts, w = parts[-1]
        line(c, pts, w * 0.45, arm)
    c.arc(x + lean, top + u * 0.5, u * 0.5, 0, 2 * math.pi)
    c.set_source_rgba(*head)
    c.fill()


def scene(accent, name, hero_head, glow, sub):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hx("0E1015"))
    g.add_color_stop_rgba(0.75, *hx("20232C"))
    c.set_source(g)
    c.paint()
    random.seed(4)
    for _ in range(40):
        c.arc(random.uniform(0, W), random.uniform(320, 640), random.uniform(0.6, 1.6), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, random.uniform(0.15, 0.5))
        c.fill()
    mg = cairo.RadialGradient(455, 615, 8, 455, 615, 100)
    mg.add_color_stop_rgba(0, *hx("F4EFE6", 0.25))
    mg.add_color_stop_rgba(1, *hx("F4EFE6", 0))
    c.set_source(mg)
    c.arc(455, 615, 100, 0, 2 * math.pi)
    c.fill()
    c.arc(455, 615, 20, 0, 2 * math.pi)
    c.set_source_rgba(*hx("EDE7DC"))
    c.fill()
    c.move_to(0, 720)
    for i in range(0, W + 30, 30):
        c.line_to(i, 700 - 30 * math.sin(i / 90.0) - 15 * math.sin(i / 37.0))
    c.line_to(W, 760)
    c.line_to(0, 760)
    c.close_path()
    c.set_source_rgba(*hx("262A35"))
    c.fill()
    gy = 790
    c.rectangle(0, gy - 30, W, H)
    c.set_source_rgba(*hx("15171D"))
    c.fill()
    line(c, [(0, gy - 30), (W, gy - 30)], 2, hx("3A3F4C"))
    figure(c, 190, gy, 400, hero_head, accent, glow=glow, arm=accent)
    figure(c, 355, gy, 400, hx("8C919C"), hx("4A4F5C"))
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(im)
    acc = tuple(int(v * 255) for v in accent[:3])
    f1 = ImageFont.truetype(ANTON, 80)
    for t, y, col in (("SAME SALARY.", 120, (245, 242, 236)), ("WHO'S BROKE?", 210, acc)):
        w = d.textlength(t, font=f1)
        d.text(((W - w) / 2, y), t, font=f1, fill=col)
    f3 = ImageFont.truetype(POP, 20)
    for t, x, col in (("HIM", 190, acc), ("HIS FRIEND", 355, (170, 175, 185))):
        t2 = " ".join(t)
        w = d.textlength(t2, font=f3)
        d.text((x - w / 2, 345), t2, font=f3, fill=col)
    f4 = ImageFont.truetype(POP, 26)
    w = d.textlength(sub, font=f4)
    d.text(((W - w) / 2, 810), sub, font=f4, fill=(240, 238, 232))
    f2 = ImageFont.truetype(POP, 28)
    w = d.textlength(name, font=f2)
    d.rounded_rectangle(((W - w) / 2 - 22, 878, (W + w) / 2 + 22, 928), 25, fill=acc)
    d.text(((W - w) / 2, 884), name, font=f2, fill=(15, 15, 18))
    return im


if __name__ == "__main__":
    opts = [
        (hx("E0393E"), "A. ROUGE RED KOP", hx("E0393E"), hx("E0393E"), "Same job. Same city."),
        (hx("E8B64C"), "B. OR", hx("E8B64C"), hx("E8B64C"), "Same job. Same city."),
        (hx("F2F0EA"), "C. BLANC PUR", hx("F2F0EA"), hx("F2F0EA"), "Same job. Same city."),
    ]
    ims = [scene(*o) for o in opts]
    sheet = Image.new("RGB", (W * 3 + 30, H + 20), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, (10 + i * (W + 5), 10))
    sheet.save("/home/claude/Red Kop - identite (3 accents).jpg", quality=88)
    sheet.resize((sheet.width // 2, sheet.height // 2)).save("identite_chk.jpg", quality=80)

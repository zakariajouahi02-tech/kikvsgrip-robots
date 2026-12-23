import math
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W, H = 540, 960
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def hx(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def ell(c, x, y, rx, ry):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()


def seg(c, pts, w):
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)


class Paint:
    """mode fill: flat colors / line: bg fill + black stroke / sil: everything one color"""

    def __init__(self, c, mode, line=None, lw=3.0, sil=None):
        self.c, self.mode, self.line, self.lw, self.sil = c, mode, line, lw, sil

    def shape(self, col):
        c = self.c
        if self.mode == "sil" and col is not None and col[3] > 0.99 and not getattr(self, "accent", False):
            col = self.sil
        if self.mode == "line":
            c.set_source_rgba(*col)
            c.fill_preserve()
            c.set_source_rgba(*self.line)
            c.set_line_width(self.lw)
            c.stroke()
        else:
            c.set_source_rgba(*col)
            c.fill()

    def limb(self, pts, w, col):
        c = self.c
        if self.mode == "line":
            seg(c, pts, w + self.lw * 2)
            c.set_source_rgba(*self.line)
            c.stroke()
            seg(c, pts, w)
            c.set_source_rgba(*col)
            c.stroke()
        else:
            if self.mode == "sil":
                col = self.sil
            seg(c, pts, w)
            c.set_source_rgba(*col)
            c.stroke()


def person(c, P, x, gy, Ht, sex, pal, lean=0.0, accent=None):
    u = Ht / 7.0
    top = gy - Ht
    hy = top + u * 0.52
    rx, ry = u * 0.37, u * 0.5
    ysh = top + u * 1.28
    skin, hair = pal["skin"], pal["hair"]
    shoe = pal["shoe"]
    if sex == "m":
        sw = u * 0.92
        coat, pants = pal["coat"], pal["pants"]
        # legs
        for s in (-1, 1):
            P.limb([(x + s * u * 0.24, top + u * 3.6), (x + s * u * 0.27, gy - u * 0.18)], u * 0.34, pants)
        for s in (-1, 1):
            rr(c, x + s * u * 0.27 - u * 0.22 + s * u * 0.08, gy - u * 0.2, u * 0.46, u * 0.2, u * 0.1)
            P.shape(shoe)
        # arms behind coat edges
        for s in (-1, 1):
            P.limb([(x + s * sw * 0.86, ysh + u * 0.25), (x + s * (sw + u * 0.1), top + u * 2.55),
                    (x + s * (sw + u * 0.02), top + u * 3.55)], u * 0.3, coat)
            ell(c, x + s * (sw + u * 0.02), top + u * 3.72, u * 0.13, u * 0.15)
            P.shape(skin)
        # coat
        c.move_to(x - sw + u * 0.12, ysh)
        c.curve_to(x - sw - u * 0.06, ysh + u * 0.05, x - sw, ysh + u * 0.3, x - sw + u * 0.05, ysh + u * 0.5)
        c.line_to(x - u * 0.72, top + u * 3.95)
        c.line_to(x + u * 0.72, top + u * 3.95)
        c.line_to(x + sw - u * 0.05, ysh + u * 0.5)
        c.curve_to(x + sw, ysh + u * 0.3, x + sw + u * 0.06, ysh + u * 0.05, x + sw - u * 0.12, ysh)
        c.close_path()
        P.shape(coat)
        # collar V / shirt
        c.move_to(x - u * 0.24, ysh - u * 0.02)
        c.line_to(x, ysh + u * 0.62)
        c.line_to(x + u * 0.24, ysh - u * 0.02)
        c.close_path()
        P.shape(pal.get("shirt", skin))
        if accent:
            P.accent = True
            c.move_to(x - u * 0.07, ysh + u * 0.08)
            c.line_to(x + u * 0.07, ysh + u * 0.08)
            c.line_to(x + u * 0.1, ysh + u * 0.6)
            c.line_to(x, ysh + u * 0.72)
            c.line_to(x - u * 0.1, ysh + u * 0.6)
            c.close_path()
            P.shape(accent)
            P.accent = False
    else:
        sw = u * 0.74
        dress = pal["dress"]
        hem = top + u * 4.75
        for s in (-1, 1):
            P.limb([(x + s * u * 0.22, hem - u * 0.2), (x + s * u * 0.25, gy - u * 0.14)], u * 0.17,
                   pal.get("legs", skin))
        for s in (-1, 1):
            rr(c, x + s * u * 0.25 - u * 0.16 + s * u * 0.07, gy - u * 0.17, u * 0.34, u * 0.17, u * 0.08)
            P.shape(shoe)
        # long hair behind
        rr(c, x - rx * 1.28, hy - ry * 0.9, rx * 2.56, ry * 2.25, rx * 0.9)
        P.shape(hair)
        for s in (-1, 1):
            P.limb([(x + s * sw * 0.85, ysh + u * 0.22), (x + s * (sw + u * 0.14), top + u * 2.45),
                    (x + s * (sw + u * 0.12), top + u * 3.35)], u * 0.2, pal.get("sleeve", dress))
            ell(c, x + s * (sw + u * 0.12), top + u * 3.48, u * 0.1, u * 0.12)
            P.shape(skin)
        c.move_to(x - sw + u * 0.1, ysh)
        c.curve_to(x - sw - u * 0.04, ysh + u * 0.06, x - sw, ysh + u * 0.3, x - sw + u * 0.08, ysh + u * 0.55)
        c.line_to(x - u * 0.5, top + u * 2.85)
        c.line_to(x - u * 1.08, hem)
        c.line_to(x + u * 1.08, hem)
        c.line_to(x + u * 0.5, top + u * 2.85)
        c.line_to(x + sw - u * 0.08, ysh + u * 0.55)
        c.curve_to(x + sw, ysh + u * 0.3, x + sw + u * 0.04, ysh + u * 0.06, x + sw - u * 0.1, ysh)
        c.close_path()
        P.shape(dress)
        if accent:
            P.accent = True
            c.move_to(x - sw + u * 0.08, ysh + u * 0.02)
            c.curve_to(x - u * 0.2, ysh + u * 0.45, x + u * 0.2, ysh + u * 0.45, x + sw - u * 0.08, ysh + u * 0.02)
            c.curve_to(x + u * 0.2, ysh + u * 0.25, x - u * 0.2, ysh + u * 0.25, x - sw + u * 0.08, ysh + u * 0.02)
            c.close_path()
            P.shape(accent)
            P.accent = False
    # neck
    rr(c, x - u * 0.13, hy + ry * 0.6, u * 0.26, ysh - hy - ry * 0.5, u * 0.06)
    P.shape(skin)
    # head (faceless)
    ell(c, x + lean, hy, rx, ry)
    P.shape(skin)
    # hair front
    c.save()
    c.rectangle(0, hy - ry * 2, W, ry * (1.55 if sex == "f" else 1.45))
    c.clip()
    ell(c, x + lean, hy - ry * 0.04, rx * 1.06, ry * 1.04)
    P.shape(hair)
    c.restore()
    if sex == "f":
        ell(c, x + lean + rx * 0.55, hy - ry * 0.95, rx * 0.42, ry * 0.32)
        P.shape(hair)


def mannequin(c, x, gy, Ht, sex, base):
    u = Ht / 7.0
    top = gy - Ht

    def grad_fill(x0, x1):
        g = cairo.LinearGradient(x0, 0, x1, 0)
        r, gg, b, _ = base
        g.add_color_stop_rgba(0, min(1, r * 1.25), min(1, gg * 1.25), min(1, b * 1.25), 1)
        g.add_color_stop_rgba(0.55, r, gg, b, 1)
        g.add_color_stop_rgba(1, r * 0.62, gg * 0.62, b * 0.62, 1)
        c.set_source(g)
        c.fill()

    def limb(p0, p1, w):
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        c.save()
        c.translate(*p0)
        c.rotate(ang)
        rr(c, -w * 0.5, -w * 0.5, L + w, w, w * 0.5)
        c.restore()
        grad_fill(min(p0[0], p1[0]) - w / 2, max(p0[0], p1[0]) + w / 2)

    def joint(p, r):
        c.arc(p[0], p[1], r, 0, 2 * math.pi)
        grad_fill(p[0] - r, p[0] + r)

    hy = top + u * 0.52
    ysh = top + u * 1.3
    sw = u * (0.88 if sex == "m" else 0.72)
    hip = u * (0.55 if sex == "m" else 0.68)
    yhip = top + u * 3.5
    # legs
    for s in (-1, 1):
        k = (x + s * hip * 0.55, top + u * 5.15)
        a = (x + s * hip * 0.55, gy - u * 0.25)
        limb((x + s * hip * 0.55, yhip + u * 0.1), k, u * (0.42 if sex == "m" else 0.38))
        limb(k, a, u * 0.3)
        joint(k, u * 0.2)
        rr(c, a[0] - u * 0.16 + s * u * 0.08, gy - u * 0.24, u * 0.4, u * 0.24, u * 0.1)
        grad_fill(a[0] - u * 0.2, a[0] + u * 0.3)
    # pelvis
    ell(c, x, yhip + u * 0.05, hip, u * 0.42)
    grad_fill(x - hip, x + hip)
    # torso
    c.move_to(x - sw, ysh)
    c.line_to(x + sw, ysh)
    c.line_to(x + u * 0.5, top + u * 3.0)
    c.line_to(x - u * 0.5, top + u * 3.0)
    c.close_path()
    grad_fill(x - sw, x + sw)
    ell(c, x, ysh + u * 0.55, sw * 0.98, u * 0.62)
    grad_fill(x - sw, x + sw)
    ell(c, x, top + u * 3.05, u * 0.48, u * 0.35)
    grad_fill(x - u * 0.5, x + u * 0.5)
    # arms
    for s in (-1, 1):
        sh = (x + s * sw * 0.95, ysh + u * 0.2)
        el = (x + s * (sw + u * 0.12), top + u * 2.6)
        wr = (x + s * (sw + u * 0.08), top + u * 3.6)
        limb(sh, el, u * 0.3)
        limb(el, wr, u * 0.25)
        joint(sh, u * 0.22)
        joint(el, u * 0.15)
        ell(c, wr[0], wr[1] + u * 0.12, u * 0.12, u * 0.18)
        grad_fill(wr[0] - u * 0.12, wr[0] + u * 0.12)
    # neck + head
    rr(c, x - u * 0.12, hy + u * 0.3, u * 0.24, u * 0.6, u * 0.08)
    grad_fill(x - u * 0.12, x + u * 0.12)
    ell(c, x, hy, u * 0.36, u * 0.5)
    grad_fill(x - u * 0.36, x + u * 0.36)


def geo(c, x, gy, Ht, sex, pal):
    u = Ht / 7.0
    top = gy - Ht
    dark = pal["limb"]
    seg_w = u * 0.2
    # legs
    for s in (-1, 1):
        seg(c, [(x + s * u * 0.3, top + u * 4.4), (x + s * u * 0.36, gy - u * 0.05)], seg_w)
        c.set_source_rgba(*dark)
        c.stroke()
    # arms
    for s in (-1, 1):
        seg(c, [(x + s * u * 0.6, top + u * 1.55), (x + s * u * 1.05, top + u * 3.4)], seg_w)
        c.set_source_rgba(*dark)
        c.stroke()
    if sex == "m":
        rr(c, x - u * 0.82, top + u * 1.25, u * 1.64, u * 3.2, u * 0.12)
        c.set_source_rgba(*pal["m"])
        c.fill()
        c.arc(x, top + u * 2.0, u * 0.18, 0, 2 * math.pi)
        c.set_source_rgba(*pal["dot"])
        c.fill()
    else:
        c.move_to(x, top + u * 1.2)
        c.line_to(x + u * 1.15, top + u * 4.6)
        c.line_to(x - u * 1.15, top + u * 4.6)
        c.close_path()
        c.set_source_rgba(*pal["f"])
        c.fill()
    c.arc(x, top + u * 0.55, u * 0.48, 0, 2 * math.pi)
    c.set_source_rgba(*pal["head"])
    c.fill()
    if sex == "f":
        c.arc(x, top + u * 0.55, u * 0.48, math.pi, 2 * math.pi)
        c.set_source_rgba(*pal["hair"])
        c.fill()


def shadow(c, x, gy, w, a=0.16):
    ell(c, x, gy, w, w * 0.12)
    c.set_source_rgba(0, 0, 0, a)
    c.fill()


def panel(style):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    gy, Ht = 790, 430
    xm, xf = 195, 345
    if style == 1:
        c.set_source_rgba(*hx("F2ECE3"))
        c.paint()
        c.rectangle(0, gy - 20, W, H)
        c.set_source_rgba(*hx("E5DBCC"))
        c.fill()
        for x in (xm, xf):
            shadow(c, x, gy, 90)
        P = Paint(c, "fill")
        person(c, P, xm, gy, Ht, "m", dict(skin=hx("D6A486"), hair=hx("2A211D"), shoe=hx("1F1F1F"),
                                            coat=hx("27364A"), pants=hx("3B3B3B"), shirt=hx("EDE6DC")))
        person(c, P, xf, gy, Ht * 0.93, "f", dict(skin=hx("E2B597"), hair=hx("4A2E22"), shoe=hx("1F1F1F"),
                                                   dress=hx("B9573E")))
        txt = (hx("1C1C1C"), hx("B9573E"), "MINIMAL SANS VISAGE")
    elif style == 2:
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, *hx("2C2340"))
        g.add_color_stop_rgba(0.55, *hx("C8624A"))
        g.add_color_stop_rgba(0.8, *hx("F2B66B"))
        c.set_source(g)
        c.paint()
        c.arc(W / 2, gy - 40, 120, 0, 2 * math.pi)
        c.set_source_rgba(*hx("FCE3A8", 0.85))
        c.fill()
        c.rectangle(0, gy - 20, W, H)
        c.set_source_rgba(*hx("15121C"))
        c.fill()
        P = Paint(c, "sil", sil=hx("15121C"))
        gold = hx("E8B64C")
        person(c, P, xm, gy, Ht, "m", dict(skin=hx("000000"), hair=hx("000000"), shoe=hx("000000"),
                                            coat=hx("000000"), pants=hx("000000")), accent=gold)
        person(c, P, xf, gy, Ht * 0.93, "f", dict(skin=hx("000000"), hair=hx("000000"), shoe=hx("000000"),
                                                   dress=hx("000000")), accent=gold)
        txt = (hx("FFFFFF"), hx("E8B64C"), "SILHOUETTE + 1 ACCENT")
    elif style == 3:
        c.set_source_rgba(*hx("FAF7F2"))
        c.paint()
        seg(c, [(40, gy), (W - 40, gy)], 3)
        c.set_source_rgba(*hx("1A1A1A"))
        c.stroke()
        P = Paint(c, "line", line=hx("1A1A1A"), lw=3.2)
        white = hx("FAF7F2")
        person(c, P, xm, gy, Ht, "m", dict(skin=white, hair=hx("1A1A1A"), shoe=hx("1A1A1A"),
                                            coat=white, pants=white, shirt=white))
        person(c, P, xf, gy, Ht * 0.93, "f", dict(skin=white, hair=hx("1A1A1A"), shoe=hx("1A1A1A"),
                                                   dress=hx("D2463C"), sleeve=white, legs=white))
        txt = (hx("1A1A1A"), hx("D2463C"), "TRAIT FIN + ROUGE")
    elif style == 4:
        g = cairo.RadialGradient(W / 2, 520, 60, W / 2, 520, 620)
        g.add_color_stop_rgba(0, *hx("ECECEC"))
        g.add_color_stop_rgba(1, *hx("A9ADB3"))
        c.set_source(g)
        c.paint()
        for x in (xm, xf):
            shadow(c, x, gy, 95, 0.22)
        mannequin(c, xm, gy, Ht, "m", hx("8E949C"))
        mannequin(c, xf, gy, Ht * 0.93, "f", hx("C7B8A6"))
        txt = (hx("1C1C1C"), hx("6E7681"), "MANNEQUIN")
    else:
        c.set_source_rgba(*hx("E9EEF0"))
        c.paint()
        c.rectangle(0, gy, W, H)
        c.set_source_rgba(*hx("D7DFE2"))
        c.fill()
        pal = dict(limb=hx("1E2A33"), m=hx("1F6F78"), f=hx("E3A72F"), head=hx("1E2A33"),
                   hair=hx("D9583B"), dot=hx("E9EEF0"))
        geo(c, xm, gy, Ht, "m", pal)
        geo(c, xf, gy, Ht * 0.93, "f", pal)
        txt = (hx("1E2A33"), hx("D9583B"), "GÉOMÉTRIQUE")
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    im = Image.fromarray(a[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(ANTON, 76)
    col1, col2, name = txt
    c1 = tuple(int(v * 255) for v in col1[:3])
    c2 = tuple(int(v * 255) for v in col2[:3])
    for t, y, cc in (("WHAT WAS HE", 110, c1), ("CARRYING?", 195, c2)):
        w = d.textlength(t, font=f1)
        d.text(((W - w) / 2, y), t, font=f1, fill=cc)
    f2 = ImageFont.truetype(POP, 30)
    lab = f"{style}. {name}"
    w = d.textlength(lab, font=f2)
    d.rounded_rectangle(((W - w) / 2 - 22, 860, (W + w) / 2 + 22, 912), 26, fill=(255, 255, 255))
    d.text(((W - w) / 2, 866), lab, font=f2, fill=(25, 25, 25))
    return im


if __name__ == "__main__":
    ims = [panel(s) for s in range(1, 6)]
    sheet = Image.new("RGB", (W * 5 + 40, H + 20), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im, (10 + i * (W + 5), 10))
        im.save(f"style_adulte_{i + 1}.jpg", quality=90)
    sheet.save("/home/claude/Red Kop - 5 styles adultes.jpg", quality=88)
    sheet.resize((sheet.width // 2, sheet.height // 2)).save("styles_chk.jpg", quality=80)

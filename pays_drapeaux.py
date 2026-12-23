"""Kik vs Grip : drapeaux simplifies des pays (dessines en code, coordonnees relatives 0..1)."""
import math

W_ = (255, 255, 255)
K_ = (0, 0, 0)


class F:
    """Dessin d'un drapeau en coordonnees relatives (x et y entre 0 et 1)."""

    def __init__(self, d, w, h):
        self.d, self.w, self.h = d, w, h

    def P(self, pts):
        return [(x * self.w, y * self.h) for (x, y) in pts]

    def fill(self, c):
        self.d.rectangle((0, 0, self.w, self.h), fill=c)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle((x0 * self.w, y0 * self.h, x1 * self.w, y1 * self.h), fill=c)

    def poly(self, pts, c):
        self.d.polygon(self.P(pts), fill=c)

    def hb(self, cols, weights=None):
        weights = weights or [1] * len(cols)
        tot, y = float(sum(weights)), 0.0
        for c, wt in zip(cols, weights):
            self.rect(0, y, 1, y + wt / tot + 0.002, c)
            y += wt / tot

    def vb(self, cols, weights=None):
        weights = weights or [1] * len(cols)
        tot, x = float(sum(weights)), 0.0
        for c, wt in zip(cols, weights):
            self.rect(x, 0, x + wt / tot + 0.002, 1, c)
            x += wt / tot

    def stripes(self, n, c1, c2, y0=0.0, y1=1.0):
        for i in range(n):
            self.rect(0, y0 + (y1 - y0) * i / n, 1, y0 + (y1 - y0) * (i + 1) / n + 0.002, c1 if i % 2 == 0 else c2)

    def circ(self, x, y, r, c):
        """r en fraction de la hauteur."""
        rr = r * self.h
        self.d.ellipse((x * self.w - rr, y * self.h - rr, x * self.w + rr, y * self.h + rr), fill=c)

    def ring(self, x, y, r, c, t):
        rr = r * self.h
        self.d.ellipse((x * self.w - rr, y * self.h - rr, x * self.w + rr, y * self.h + rr), outline=c,
                       width=max(1, int(t * self.h)))

    def star(self, x, y, r, c, rot=0.0, n=5, inner=0.4):
        pts = []
        for i in range(2 * n):
            a = math.radians(-90 + 180.0 / n * i + rot)
            rr = (r if i % 2 == 0 else r * inner) * self.h
            pts.append((x * self.w + rr * math.cos(a), y * self.h + rr * math.sin(a)))
        self.d.polygon(pts, fill=c)

    def crescent(self, x, y, r, c, bg, dx=0.25, k=0.8, ang=0.0):
        """Croissant : disque c puis disque bg decale vers ang (degres, 0 = vers la droite)."""
        self.circ(x, y, r, c)
        a = math.radians(ang)
        off = dx * r * 2
        self.circ(x + off * math.cos(a) * self.h / self.w, y + off * math.sin(a), r * k, bg)

    def line(self, x0, y0, x1, y1, c, t):
        self.d.line([(x0 * self.w, y0 * self.h), (x1 * self.w, y1 * self.h)], fill=c, width=max(1, int(t * self.h)))

    def band(self, x0, y0, x1, y1, t, c):
        """Bande droite d'epaisseur t (fraction de la hauteur) entre deux points relatifs."""
        X0, Y0, X1, Y1 = x0 * self.w, y0 * self.h, x1 * self.w, y1 * self.h
        L = math.hypot(X1 - X0, Y1 - Y0) or 1
        nx, ny = -(Y1 - Y0) / L * t * self.h / 2, (X1 - X0) / L * t * self.h / 2
        ex, ey = (X1 - X0) / L * self.h * 0.3, (Y1 - Y0) / L * self.h * 0.3
        self.d.polygon([(X0 - ex + nx, Y0 - ey + ny), (X1 + ex + nx, Y1 + ey + ny), (X1 + ex - nx, Y1 + ey - ny),
                        (X0 - ex - nx, Y0 - ey - ny)], fill=c)

    def nordic(self, bg, cross, border=None, xc=0.36, t=0.2, tb=0.32):
        self.fill(bg)
        if border:
            self.rect(xc - tb * self.h / self.w / 2, 0, xc + tb * self.h / self.w / 2, 1, border)
            self.rect(0, 0.5 - tb / 2, 1, 0.5 + tb / 2, border)
        self.rect(xc - t * self.h / self.w / 2, 0, xc + t * self.h / self.w / 2, 1, cross)
        self.rect(0, 0.5 - t / 2, 1, 0.5 + t / 2, cross)

    def union_jack(self, x0=0.0, y0=0.0, x1=0.5, y1=0.5):
        sub = F(self.d, self.w, self.h)
        blue, red = (1, 33, 105), (200, 16, 46)
        self.rect(x0, y0, x1, y1, blue)
        hh = (y1 - y0)
        for (a, b, c, e) in ((x0, y0, x1, y1), (x0, y1, x1, y0)):
            sub.band(a, b, c, e, hh * 0.2, W_)
            sub.band(a, b, c, e, hh * 0.07, red)
        self.rect(x0, y0 + hh * 0.33, x1, y0 + hh * 0.67, W_)
        cx = (x0 + x1) / 2
        self.rect(cx - hh * 0.17 * self.h / self.w, y0, cx + hh * 0.17 * self.h / self.w, y1, W_)
        self.rect(x0, y0 + hh * 0.4, x1, y0 + hh * 0.6, red)
        self.rect(cx - hh * 0.1 * self.h / self.w, y0, cx + hh * 0.1 * self.h / self.w, y1, red)

    def sun(self, x, y, r, c, rays=16, ray_len=1.6, core=None):
        for i in range(rays):
            a = 2 * math.pi * i / rays
            a2 = a + math.pi / rays
            p = [(x + r * 0.8 * math.cos(a - 0.12) * self.h / self.w, y + r * 0.8 * math.sin(a - 0.12)),
                 (x + r * ray_len * math.cos(a2 - math.pi / rays) * self.h / self.w,
                  y + r * ray_len * math.sin(a2 - math.pi / rays)),
                 (x + r * 0.8 * math.cos(a + 0.12) * self.h / self.w, y + r * 0.8 * math.sin(a + 0.12))]
            self.poly(p, c)
        self.circ(x, y, r, c)
        if core:
            self.circ(x, y, r * 0.55, core)


def draw(key, d, w, h):
    """Dessine le drapeau du pays key. Retourne False si le pays est inconnu."""
    f = F(d, w, h)
    fn = FLAGS.get(key)
    if fn is None:
        return False
    fn(f)
    return True


def _usa(f):
    f.stripes(13, (178, 34, 52), W_)
    f.rect(0, 0, 0.42, 7 / 13, (60, 59, 110))
    for r in range(5):
        for c in range(6 if r % 2 == 0 else 5):
            x = 0.04 + c * 0.066 + (0.033 if r % 2 else 0)
            f.circ(x, 0.06 + r * 0.105, 0.024, W_)


def _greece(f):
    f.stripes(9, (13, 94, 175), W_)
    f.rect(0, 0, 0.37, 5 / 9, (13, 94, 175))
    f.rect(0.37 / 2 - 0.035, 0, 0.37 / 2 + 0.035, 5 / 9, W_)
    f.rect(0, 2 / 9, 0.37, 3 / 9, W_)


def _uruguay(f):
    f.stripes(9, W_, (0, 56, 168))
    f.rect(0, 0, 0.36, 5 / 9, W_)
    f.sun(0.18, 0.28, 0.1, (252, 209, 22), rays=16, ray_len=1.7)


def _liberia(f):
    f.stripes(11, (191, 10, 48), W_)
    f.rect(0, 0, 0.32, 5 / 11, (0, 40, 104))
    f.star(0.16, 0.23, 0.14, W_)


def _malaysia(f):
    f.stripes(14, (204, 0, 1), W_)
    f.rect(0, 0, 0.5, 8 / 14, (1, 0, 102))
    f.crescent(0.17, 0.29, 0.2, (255, 204, 0), (1, 0, 102), dx=0.12, k=0.85)
    f.star(0.32, 0.29, 0.15, (255, 204, 0), n=14, inner=0.45)


def _croatia(f):
    f.hb([(255, 0, 0), W_, (23, 23, 150)])
    x0, y0, s = 0.43, 0.3, 0.07
    f.rect(x0 - 0.005, y0 - 0.01, x0 + 5 * s * f.h / f.w * 1.0 + 0.005, y0 + 5 * s + 0.01, (255, 0, 0))
    for i in range(5):
        for j in range(5):
            c = (255, 0, 0) if (i + j) % 2 == 0 else W_
            f.rect(x0 + i * s * f.h / f.w, y0 + j * s, x0 + (i + 1) * s * f.h / f.w, y0 + (j + 1) * s, c)


def _georgia(f):
    f.fill(W_)
    red = (255, 0, 0)
    f.rect(0.45, 0, 0.55, 1, red)
    f.rect(0, 0.42, 1, 0.58, red)
    for (x, y) in ((0.225, 0.21), (0.775, 0.21), (0.225, 0.79), (0.775, 0.79)):
        f.rect(x - 0.018, y - 0.1, x + 0.018, y + 0.1, red)
        f.rect(x - 0.07, y - 0.028, x + 0.07, y + 0.028, red)


def _bosnia(f):
    f.fill((0, 35, 149))
    f.poly([(0.27, 0), (0.73, 0), (0.73, 1)], (254, 203, 0))
    for i in range(-1, 8):
        t = (i + 0.5) / 7.5
        x = 0.27 + (0.73 - 0.27) * t - 0.075
        f.star(x, t, 0.06, W_)


def _macedonia(f):
    f.fill((206, 32, 39))
    y = (248, 227, 22)
    cx, cy = 0.5, 0.5
    for (ex, ey) in ((0, 0), (0.5, 0), (1, 0), (1, 0.5), (1, 1), (0.5, 1), (0, 1), (0, 0.5)):
        a = math.atan2(ey - cy, (ex - cx) * 1.5)
        dx, dy = -math.sin(a) * 0.1, math.cos(a) * 0.1
        f.poly([(cx, cy), (ex + dx * 0.7, ey + dy), (ex - dx * 0.7, ey - dy)], y)
    f.circ(cx, cy, 0.2, (206, 32, 39))
    f.circ(cx, cy, 0.16, y)


def _malta(f):
    f.vb([W_, (207, 20, 43)])
    f.rect(0.06, 0.07, 0.2, 0.28, (190, 190, 190))
    f.rect(0.115, 0.08, 0.145, 0.27, (150, 150, 150))
    f.rect(0.065, 0.16, 0.195, 0.19, (150, 150, 150))


def _portugal(f):
    f.vb([(0, 102, 0), (255, 0, 0)], [2, 3])
    f.ring(0.4, 0.5, 0.22, (255, 220, 0), 0.06)
    f.rect(0.36, 0.38, 0.44, 0.6, (255, 0, 0))
    f.rect(0.375, 0.41, 0.425, 0.57, W_)


def _switzerland(f):
    f.fill((218, 41, 28))
    f.rect(0.5 - 0.1 * f.h / f.w, 0.2, 0.5 + 0.1 * f.h / f.w, 0.8, W_)
    f.rect(0.5 - 0.3 * f.h / f.w, 0.4, 0.5 + 0.3 * f.h / f.w, 0.6, W_)


def _turkey(f):
    red = (227, 10, 23)
    f.fill(red)
    f.circ(0.36, 0.5, 0.25, W_)
    f.circ(0.405, 0.5, 0.2, red)
    f.star(0.57, 0.5, 0.125, W_, rot=-90)


def _czech(f):
    f.hb([W_, (215, 20, 26)])
    f.poly([(0, 0), (0.5, 0.5), (0, 1)], (17, 69, 126))


def _scotland(f):
    f.fill((0, 94, 184))
    f.band(0, 0, 1, 1, 0.2, W_)
    f.band(0, 1, 1, 0, 0.2, W_)


def _mexico(f):
    f.vb([(0, 104, 71), W_, (206, 17, 38)])
    f.circ(0.5, 0.47, 0.13, (150, 95, 40))
    f.d.arc((0.42 * f.w, 0.42 * f.h, 0.58 * f.w, 0.68 * f.h), 20, 160, fill=(0, 104, 71), width=int(0.04 * f.h))


def _argentina(f):
    lb = (116, 172, 223)
    f.hb([lb, W_, lb])
    f.sun(0.5, 0.5, 0.075, (246, 180, 14), rays=16, ray_len=1.8)


def _chile(f):
    f.rect(0, 0, 1, 0.5, W_)
    f.rect(0, 0.5, 1, 1, (213, 43, 30))
    f.rect(0, 0, 0.5 * f.h / f.w, 0.5, (0, 57, 166))
    f.star(0.25 * f.h / f.w, 0.25, 0.13, W_)


def _paraguay(f):
    f.hb([(213, 43, 30), W_, (0, 56, 168)])
    f.ring(0.5, 0.5, 0.12, (0, 56, 168), 0.025)
    f.star(0.5, 0.5, 0.06, (252, 209, 22))


def _ecuador(f):
    f.hb([(255, 221, 0), (3, 78, 162), (237, 28, 36)], [2, 1, 1])
    f.d.ellipse((0.44 * f.w, 0.32 * f.h, 0.56 * f.w, 0.66 * f.h), fill=(80, 140, 200), outline=(120, 80, 30),
                width=int(0.03 * f.h))
    f.poly([(0.42, 0.3), (0.5, 0.22), (0.58, 0.3), (0.5, 0.27)], (90, 60, 30))


def _venezuela(f):
    f.hb([(255, 204, 0), (0, 36, 125), (207, 20, 43)])
    for i in range(8):
        a = math.radians(200 + 140 * i / 7)
        f.star(0.5 + 0.17 * math.cos(a), 0.62 + 0.22 * math.sin(a), 0.035, W_)


def _cuba(f):
    f.stripes(5, (0, 42, 143), W_)
    f.poly([(0, 0), (0.866 * f.h / f.w, 0.5), (0, 1)], (203, 21, 21))
    f.star(0.29 * f.h / f.w, 0.5, 0.15, W_)


def _jamaica(f):
    f.fill((0, 155, 58))
    f.poly([(0, 0), (0.5, 0.5), (0, 1)], K_)
    f.poly([(1, 0), (0.5, 0.5), (1, 1)], K_)
    f.band(0, 0, 1, 1, 0.13, (254, 209, 0))
    f.band(0, 1, 1, 0, 0.13, (254, 209, 0))


def _panama(f):
    f.fill(W_)
    f.rect(0.5, 0, 1, 0.5, (210, 16, 52))
    f.rect(0, 0.5, 0.5, 1, (0, 82, 147))
    f.star(0.25, 0.25, 0.12, (0, 82, 147))
    f.star(0.75, 0.75, 0.12, (210, 16, 52))


def _honduras(f):
    b = (0, 115, 207)
    f.hb([b, W_, b])
    for (x, y) in ((0.5, 0.5), (0.4, 0.43), (0.6, 0.43), (0.4, 0.57), (0.6, 0.57)):
        f.star(x, y, 0.045, b)


def _guatemala(f):
    f.vb([(73, 151, 208), W_, (73, 151, 208)])
    f.ring(0.5, 0.5, 0.13, (60, 140, 60), 0.035)
    f.circ(0.5, 0.48, 0.05, (40, 140, 100))


def _salvador(f):
    b = (15, 71, 175)
    f.hb([b, W_, b])
    f.ring(0.5, 0.5, 0.12, (220, 180, 40), 0.025)
    f.poly([(0.46, 0.56), (0.5, 0.42), (0.54, 0.56)], (40, 120, 200))


def _nicaragua(f):
    b = (0, 103, 198)
    f.hb([b, W_, b])
    f.ring(0.5, 0.5, 0.11, (200, 160, 40), 0.02)
    f.poly([(0.465, 0.56), (0.5, 0.43), (0.535, 0.56)], (40, 150, 90))


def _dominican(f):
    f.fill(W_)
    t = 0.07
    f.rect(0, 0, 0.5 - t, 0.5 - t * 1.4, (0, 45, 98))
    f.rect(0.5 + t, 0, 1, 0.5 - t * 1.4, (206, 17, 38))
    f.rect(0, 0.5 + t * 1.4, 0.5 - t, 1, (206, 17, 38))
    f.rect(0.5 + t, 0.5 + t * 1.4, 1, 1, (0, 45, 98))
    f.circ(0.5, 0.5, 0.06, (0, 110, 60))


def _haiti(f):
    f.hb([(0, 32, 159), (210, 16, 52)])
    f.rect(0.4, 0.36, 0.6, 0.64, W_)
    f.poly([(0.47, 0.6), (0.5, 0.42), (0.53, 0.6)], (40, 130, 60))


def _trinidad(f):
    f.fill((206, 17, 38))
    f.band(0.05, 0, 0.95, 1, 0.42, W_)
    f.band(0.05, 0, 0.95, 1, 0.3, K_)


def _puerto_rico(f):
    f.stripes(5, (237, 0, 0), W_)
    f.poly([(0, 0), (0.866 * f.h / f.w, 0.5), (0, 1)], (0, 80, 240))
    f.star(0.29 * f.h / f.w, 0.5, 0.15, W_)


def _bahamas(f):
    f.hb([(0, 119, 139), (255, 199, 44), (0, 119, 139)])
    f.poly([(0, 0), (0.45, 0.5), (0, 1)], K_)


def _costa_rica(f):
    f.hb([(0, 43, 127), W_, (206, 17, 38), W_, (0, 43, 127)], [1, 1, 2, 1, 1])


def _south_africa(f):
    f.rect(0, 0, 1, 0.5, (222, 56, 49))
    f.rect(0, 0.5, 1, 1, (0, 35, 149))
    xj = 0.42
    for (t, c) in ((0.34, W_), (0.2, (0, 119, 73))):
        f.band(0, 0, xj, 0.5, t, c)
        f.band(0, 1, xj, 0.5, t, c)
        f.rect(xj, 0.5 - t / 2, 1, 0.5 + t / 2, c)
    f.poly([(0, 0.12), (0.33, 0.5), (0, 0.88)], (255, 184, 28))
    f.poly([(0, 0.22), (0.26, 0.5), (0, 0.78)], K_)


def _kenya(f):
    f.hb([K_, W_, (187, 0, 0), W_, (0, 102, 0)], [6, 1, 6, 1, 6])
    f.line(0.38, 0.85, 0.62, 0.15, W_, 0.03)
    f.line(0.62, 0.85, 0.38, 0.15, W_, 0.03)
    f.d.ellipse((0.44 * f.w, 0.18 * f.h, 0.56 * f.w, 0.82 * f.h), fill=K_)
    f.d.ellipse((0.465 * f.w, 0.18 * f.h, 0.535 * f.w, 0.82 * f.h), fill=(187, 0, 0))
    f.d.ellipse((0.49 * f.w, 0.3 * f.h, 0.51 * f.w, 0.7 * f.h), fill=W_)


def _tanzania(f):
    f.fill((30, 181, 58))
    f.poly([(1, 0), (1, 1), (0, 1)], (0, 163, 221))
    f.band(0, 1, 1, 0, 0.42, (252, 209, 22))
    f.band(0, 1, 1, 0, 0.3, K_)


def _ethiopia(f):
    f.hb([(7, 137, 48), (252, 221, 9), (218, 18, 26)])
    f.circ(0.5, 0.5, 0.26, (15, 71, 175))
    f.star(0.5, 0.5, 0.2, (252, 221, 9), inner=0.4)
    f.star(0.5, 0.5, 0.11, (15, 71, 175), inner=0.4, rot=36)


def _algeria(f):
    g, red = (0, 98, 51), (210, 16, 52)
    f.vb([g, W_])
    f.circ(0.5, 0.5, 0.25, red)
    rr = 0.2 * f.h
    cx = 0.5 * f.w + 0.075 * f.h
    box = (cx - rr, 0.5 * f.h - rr, cx + rr, 0.5 * f.h + rr)
    f.d.ellipse(box, fill=g)
    th = math.degrees(math.acos(max(-1.0, min(1.0, (0.5 * f.w - cx) / rr))))
    f.d.chord(box, -th, th, fill=W_)
    f.star(0.5 + 0.17 * f.h / f.w, 0.5, 0.11, red, rot=-90 + 18)


def _tunisia(f):
    red = (231, 0, 19)
    f.fill(red)
    f.circ(0.5, 0.5, 0.25, W_)
    f.circ(0.49, 0.5, 0.19, red)
    f.circ(0.52, 0.5, 0.155, W_)
    f.star(0.53, 0.5, 0.11, red, rot=-90)


def _dr_congo(f):
    f.fill((0, 127, 255))
    f.band(0, 1, 1, 0, 0.36, (247, 212, 23))
    f.band(0, 1, 1, 0, 0.26, (206, 16, 33))
    f.star(0.16, 0.22, 0.16, (247, 212, 23))


def _congo(f):
    f.fill((0, 149, 67))
    f.poly([(1, 0), (1, 1), (0, 1)], (220, 36, 31))
    f.band(0, 1, 1, 0, 0.42, (251, 222, 74))


def _rwanda(f):
    f.hb([(0, 161, 222), (250, 210, 1), (32, 96, 61)], [2, 1, 1])
    f.sun(0.82, 0.25, 0.07, (229, 190, 1), rays=24, ray_len=1.7)


def _madagascar(f):
    f.rect(0, 0, 1, 0.5, (252, 61, 50))
    f.rect(0, 0.5, 1, 1, (0, 126, 58))
    f.rect(0, 0, 1 / 3, 1, W_)


def _botswana(f):
    f.fill((117, 170, 219))
    f.rect(0, 0.36, 1, 0.64, W_)
    f.rect(0, 0.41, 1, 0.59, K_)


def _namibia(f):
    f.fill((0, 53, 128))
    f.poly([(1, 0), (1, 1), (0, 1)], (0, 149, 67))
    f.band(0, 1, 1, 0, 0.42, W_)
    f.band(0, 1, 1, 0, 0.3, (210, 16, 52))
    f.sun(0.17, 0.26, 0.09, (255, 206, 0), rays=12, ray_len=1.8)


def _benin(f):
    f.rect(0, 0, 1, 0.5, (252, 209, 22))
    f.rect(0, 0.5, 1, 1, (232, 17, 45))
    f.rect(0, 0, 0.4, 1, (0, 135, 81))


def _gambia(f):
    f.hb([(206, 17, 38), W_, (12, 28, 140), W_, (58, 119, 40)], [6, 1, 4, 1, 6])


def _cape_verde(f):
    f.fill((0, 56, 147))
    f.rect(0, 6 / 12, 1, 7 / 12, W_)
    f.rect(0, 7 / 12, 1, 8 / 12, (207, 32, 39))
    f.rect(0, 8 / 12, 1, 9 / 12, W_)
    for i in range(10):
        a = 2 * math.pi * i / 10
        f.star(0.375 + 0.2 * math.cos(a) * f.h / f.w, 0.625 + 0.2 * math.sin(a), 0.035, (247, 208, 23))


def _mauritania(f):
    f.fill((0, 98, 51))
    f.rect(0, 0, 1, 0.18, (210, 16, 52))
    f.rect(0, 0.82, 1, 1, (210, 16, 52))
    y = (255, 196, 0)
    rr = 0.22 * f.h
    f.d.chord((0.5 * f.w - rr, 0.34 * f.h - rr, 0.5 * f.w + rr, 0.34 * f.h + rr), 0, 180, fill=y)
    f.d.chord((0.5 * f.w - rr * 0.82, 0.3 * f.h - rr * 0.82, 0.5 * f.w + rr * 0.82, 0.3 * f.h + rr * 0.82), 0, 180,
              fill=(0, 98, 51))
    f.star(0.5, 0.4, 0.09, y)


def _china(f):
    f.fill((238, 28, 37))
    y = (255, 255, 0)
    f.star(0.167, 0.25, 0.15, y)
    for (x, yy, rot) in ((0.333, 0.1, 23), (0.4, 0.2, 45), (0.4, 0.35, 70), (0.333, 0.45, 20)):
        f.star(x, yy, 0.05, y, rot=rot)


def _india(f):
    f.hb([(255, 153, 51), W_, (19, 136, 8)])
    f.ring(0.5, 0.5, 0.13, (0, 0, 128), 0.025)
    for i in range(12):
        a = math.pi * i / 12
        f.line(0.5 - 0.12 * math.cos(a) * f.h / f.w, 0.5 - 0.12 * math.sin(a),
               0.5 + 0.12 * math.cos(a) * f.h / f.w, 0.5 + 0.12 * math.sin(a), (0, 0, 128), 0.012)


def _korea(f):
    f.fill(W_)
    cx, cy, r = 0.5, 0.5, 0.25
    R = r * f.h
    box = (cx * f.w - R, cy * f.h - R, cx * f.w + R, cy * f.h + R)
    f.d.pieslice(box, 180, 360, fill=(205, 46, 58))
    f.d.pieslice(box, 0, 180, fill=(0, 71, 160))
    f.circ(cx - r / 2 * f.h / f.w, cy, r / 2, (205, 46, 58))
    f.circ(cx + r / 2 * f.h / f.w, cy, r / 2, (0, 71, 160))
    patterns = {"tl": (1, 1, 1), "br": (0, 0, 0), "tr": (0, 1, 0), "bl": (1, 0, 1)}
    for key, (px, py, ang) in (("tl", (0.2, 0.22, 33)), ("br", (0.8, 0.78, 33)), ("tr", (0.8, 0.22, -33)),
                               ("bl", (0.2, 0.78, -33))):
        bars = patterns[key]
        a = math.radians(ang)
        for i, solid in enumerate(bars):
            off = (i - 1) * 0.07
            ox, oy = -math.sin(a) * off, math.cos(a) * off
            segs = [(-0.1, 0.1)] if solid else [(-0.1, -0.015), (0.015, 0.1)]
            for (s0, s1) in segs:
                p0 = (px + (ox + math.cos(a) * s0) * f.h / f.w, py + oy + math.sin(a) * s0)
                p1 = (px + (ox + math.cos(a) * s1) * f.h / f.w, py + oy + math.sin(a) * s1)
                f.line(p0[0], p0[1], p1[0], p1[1], K_, 0.04)


def _thailand(f):
    f.hb([(165, 25, 49), W_, (45, 42, 74), W_, (165, 25, 49)], [1, 1, 2, 1, 1])


def _vietnam(f):
    f.fill((218, 37, 29))
    f.star(0.5, 0.52, 0.3, (255, 255, 0))


def _philippines(f):
    f.rect(0, 0, 1, 0.5, (0, 56, 168))
    f.rect(0, 0.5, 1, 1, (206, 17, 38))
    ax = 0.866 * f.h / f.w
    f.poly([(0, 0), (ax, 0.5), (0, 1)], W_)
    y = (252, 209, 22)
    f.sun(ax * 0.36, 0.5, 0.07, y, rays=8, ray_len=2.0)
    for (x, yy) in ((0.06, 0.1), (0.06, 0.9), (ax * 0.84, 0.5)):
        f.star(x, yy, 0.045, y)


def _singapore(f):
    f.hb([(239, 51, 64), W_])
    f.crescent(0.17, 0.25, 0.15, W_, (239, 51, 64), dx=0.15, k=0.85)
    for i in range(5):
        a = math.radians(-90 + 72 * i)
        f.star(0.27 + 0.07 * math.cos(a) * f.h / f.w, 0.25 + 0.07 * math.sin(a), 0.03, W_)


def _uae(f):
    f.hb([(0, 115, 47), W_, K_])
    f.rect(0, 0, 0.25, 1, (255, 0, 0))


def _qatar(f):
    f.fill((138, 21, 56))
    f.rect(0, 0, 0.28, 1, W_)
    n = 9
    for i in range(n):
        f.poly([(0.279, i / n), (0.37, (i + 0.5) / n), (0.279, (i + 1) / n)], W_)


def _bahrain(f):
    f.fill((206, 17, 38))
    f.rect(0, 0, 0.25, 1, W_)
    n = 5
    for i in range(n):
        f.poly([(0.249, i / n), (0.38, (i + 0.5) / n), (0.249, (i + 1) / n)], W_)


def _iran(f):
    f.hb([(35, 159, 64), W_, (218, 0, 0)])
    # embleme rouge simplifie au centre (tulipe stylisee)
    f.poly([(0.5, 0.36), (0.535, 0.5), (0.5, 0.64), (0.465, 0.5)], (218, 0, 0))
    f.circ(0.455, 0.5, 0.035, (218, 0, 0))
    f.circ(0.545, 0.5, 0.035, (218, 0, 0))


def _jordan(f):
    f.hb([K_, W_, (0, 122, 61)])
    f.poly([(0, 0), (0.5, 0.5), (0, 1)], (206, 17, 38))
    f.star(0.18, 0.5, 0.09, W_, n=7, inner=0.45)


def _kuwait(f):
    f.hb([(0, 122, 61), W_, (206, 17, 38)])
    f.poly([(0, 0), (0.25, 0.333), (0.25, 0.667), (0, 1)], K_)


def _lebanon(f):
    f.hb([(237, 28, 36), W_, (237, 28, 36)], [1, 2, 1])
    g = (0, 166, 81)
    for i, (w2, y) in enumerate(((0.06, 0.34), (0.1, 0.44), (0.14, 0.54), (0.17, 0.64))):
        f.poly([(0.5 - w2, y + 0.07), (0.5, y - 0.06), (0.5 + w2, y + 0.07)], g)
    f.rect(0.49, 0.66, 0.51, 0.72, (120, 80, 40))


def _pakistan(f):
    g = (1, 65, 28)
    f.fill(g)
    f.rect(0, 0, 0.25, 1, W_)
    f.crescent(0.62, 0.52, 0.27, W_, g, dx=0.15, k=0.82, ang=-40)
    f.star(0.71, 0.36, 0.08, W_, rot=-20)


def _bangladesh(f):
    f.fill((0, 106, 78))
    f.circ(0.45, 0.5, 0.3, (244, 42, 65))


def _uzbekistan(f):
    f.hb([(0, 153, 181), (206, 17, 38), W_, (206, 17, 38), (30, 181, 58)], [10, 1, 8, 1, 10])
    f.crescent(0.12, 0.17, 0.11, W_, (0, 153, 181), dx=0.18, k=0.85)
    for r, n in ((0, 3), (1, 4), (2, 5)):
        for c in range(n):
            f.star(0.34 - c * 0.05 + 0.0, 0.08 + r * 0.09, 0.025, W_)


def _kazakhstan(f):
    f.fill((0, 175, 202))
    gold = (254, 197, 14)
    f.sun(0.55, 0.42, 0.11, gold, rays=24, ray_len=1.6)
    f.d.arc((0.38 * f.w, 0.5 * f.h, 0.72 * f.w, 0.8 * f.h), 200, 340, fill=gold, width=int(0.05 * f.h))
    for i in range(6):
        y = (i + 0.5) / 6
        f.poly([(0.05, y - 0.05), (0.1, y), (0.05, y + 0.05), (0.07, y)], gold)


def _mongolia(f):
    f.vb([(196, 39, 47), (1, 93, 170), (196, 39, 47)])
    y = (255, 210, 0)
    x = 1 / 6
    f.poly([(x - 0.03, 0.2), (x, 0.1), (x + 0.03, 0.2)], y)
    f.circ(x, 0.27, 0.06, y)
    f.crescent(x, 0.37, 0.06, y, (196, 39, 47), dx=0.3, k=0.9, ang=-90)
    f.poly([(x - 0.06, 0.45), (x, 0.52), (x + 0.06, 0.45)], y)
    f.rect(x - 0.06, 0.54, x + 0.06, 0.58, y)
    f.circ(x, 0.66, 0.06, y)
    f.rect(x - 0.06, 0.74, x + 0.06, 0.78, y)
    f.rect(x - 0.08, 0.4, x - 0.06, 0.85, y)
    f.rect(x + 0.06, 0.4, x + 0.08, 0.85, y)


def _kyrgyzstan(f):
    red = (232, 17, 45)
    f.fill(red)
    y = (255, 239, 0)
    f.sun(0.5, 0.5, 0.18, y, rays=20, ray_len=1.6)
    f.circ(0.5, 0.5, 0.11, red)
    f.ring(0.5, 0.5, 0.11, y, 0.02)
    for dx in (-0.04, 0.04):
        f.d.arc(((0.5 + dx) * f.w - 0.12 * f.h, 0.39 * f.h, (0.5 + dx) * f.w + 0.12 * f.h, 0.61 * f.h),
                90 if dx < 0 else 270, 270 if dx < 0 else 450, fill=y, width=int(0.02 * f.h))


def _cambodia(f):
    f.hb([(3, 46, 161), (224, 0, 37), (3, 46, 161)], [1, 2, 1])
    W2 = W_
    f.rect(0.33, 0.62, 0.67, 0.68, W2)
    for (x, h) in ((0.38, 0.18), (0.44, 0.24), (0.5, 0.3), (0.56, 0.24), (0.62, 0.18)):
        f.rect(x - 0.025, 0.62 - h * 0.6, x + 0.025, 0.62, W2)
        f.poly([(x - 0.025, 0.62 - h * 0.6), (x, 0.62 - h), (x + 0.025, 0.62 - h * 0.6)], W2)


def _laos(f):
    f.hb([(206, 17, 38), (0, 40, 104), (206, 17, 38)], [1, 2, 1])
    f.circ(0.5, 0.5, 0.2, W_)


def _myanmar(f):
    f.hb([(254, 203, 0), (52, 178, 51), (234, 40, 57)])
    f.star(0.5, 0.54, 0.38, W_)


def _australia(f):
    f.fill((1, 33, 105))
    f.union_jack()
    f.star(0.25, 0.75, 0.13, W_, n=7, inner=0.45)
    for (x, y, r) in ((0.75, 0.82, 0.07), (0.62, 0.48, 0.07), (0.75, 0.2, 0.07), (0.87, 0.42, 0.07),
                      (0.8, 0.55, 0.035)):
        f.star(x, y, r, W_, n=7 if r > 0.05 else 5, inner=0.45)


def _new_zealand(f):
    f.fill((1, 33, 105))
    f.union_jack()
    for (x, y, r) in ((0.75, 0.82, 0.08), (0.64, 0.45, 0.07), (0.75, 0.18, 0.07), (0.86, 0.4, 0.06)):
        f.star(x, y, r * 1.3, W_)
        f.star(x, y, r, (200, 16, 46))


def _fiji(f):
    f.fill((104, 191, 229))
    f.union_jack()
    f.rect(0.66, 0.3, 0.84, 0.66, W_)
    f.poly([(0.66, 0.66), (0.75, 0.8), (0.84, 0.66)], W_)
    f.rect(0.66, 0.3, 0.84, 0.4, (206, 17, 38))
    f.rect(0.745, 0.4, 0.755, 0.78, (206, 17, 38))
    f.rect(0.66, 0.53, 0.84, 0.55, (206, 17, 38))


def _samoa(f):
    f.fill((206, 17, 38))
    f.rect(0, 0, 0.5, 0.5, (0, 43, 127))
    for (x, y, r) in ((0.25, 0.4, 0.06), (0.17, 0.22, 0.05), (0.33, 0.18, 0.05), (0.25, 0.08, 0.045),
                      (0.3, 0.29, 0.03)):
        f.star(x, y, r, W_)


def _tonga(f):
    f.fill((193, 0, 0))
    f.rect(0, 0, 0.42, 0.5, W_)
    f.rect(0.18, 0.06, 0.24, 0.44, (193, 0, 0))
    f.rect(0.08, 0.2, 0.34, 0.3, (193, 0, 0))


def _ghana(f):
    f.hb([(206, 17, 38), (252, 209, 22), (0, 107, 63)])
    f.star(0.5, 0.52, 0.16, K_)


def _cameroon(f):
    f.vb([(0, 122, 94), (206, 17, 38), (252, 209, 22)])
    f.star(0.5, 0.52, 0.14, (252, 209, 22))


def _senegal(f):
    f.vb([(0, 133, 63), (253, 239, 66), (227, 27, 35)])
    f.star(0.5, 0.52, 0.14, (0, 133, 63))


def _burkina(f):
    f.hb([(239, 43, 45), (0, 158, 73)])
    f.star(0.5, 0.52, 0.15, (252, 209, 22))


def _ukraine(f):
    f.hb([(0, 87, 183), (255, 215, 0)])


def _iceland(f):
    f.nordic((2, 82, 156), (220, 30, 53), border=W_, xc=0.36, t=0.11, tb=0.22)


def _norway(f):
    f.nordic((186, 12, 47), (0, 32, 91), border=W_, xc=0.36, t=0.12, tb=0.25)


def _sweden(f):
    f.nordic((0, 106, 167), (254, 204, 0), xc=0.38, t=0.2)


def _denmark(f):
    f.nordic((198, 12, 48), W_, xc=0.38, t=0.14)


def _finland(f):
    f.nordic(W_, (0, 47, 108), xc=0.36, t=0.27)


SIMPLE_H = {
    "germany": [K_, (221, 0, 0), (255, 206, 0)],
    "netherlands": [(174, 28, 40), W_, (33, 70, 139)],
    "austria": [(237, 41, 57), W_, (237, 41, 57)],
    "poland": [W_, (220, 20, 60)],
    "hungary": [(206, 41, 57), W_, (71, 112, 80)],
    "bulgaria": [W_, (0, 150, 110), (214, 38, 18)],
    "serbia": [(198, 54, 60), (12, 64, 118), W_],
    "estonia": [(0, 114, 206), K_, W_],
    "lithuania": [(253, 185, 19), (0, 106, 68), (193, 39, 45)],
    "armenia": [(217, 0, 18), (0, 51, 160), (242, 168, 0)],
    "bolivia": [(213, 43, 30), (249, 228, 0), (0, 122, 51)],
    "gabon": [(0, 158, 96), (252, 209, 22), (58, 117, 196)],
    "sierra_leone": [(30, 181, 58), W_, (0, 114, 198)],
    "indonesia": [(206, 17, 38), W_],
}
SIMPLE_HW = {
    "spain": ([(170, 21, 27), (241, 191, 0), (170, 21, 27)], [1, 2, 1]),
    "latvia": ([(158, 48, 57), W_, (158, 48, 57)], [2, 1, 2]),
    "colombia": ([(252, 209, 22), (0, 56, 147), (206, 17, 38)], [2, 1, 1]),
}
SIMPLE_V = {
    "italy": [(0, 146, 70), W_, (206, 43, 55)],
    "belgium": [K_, (253, 218, 36), (239, 51, 64)],
    "ireland": [(22, 155, 98), W_, (255, 136, 62)],
    "romania": [(0, 43, 127), (252, 209, 22), (206, 17, 38)],
    "peru": [(217, 16, 35), W_, (217, 16, 35)],
    "nigeria": [(0, 135, 81), W_, (0, 135, 81)],
    "ivory_coast": [(247, 127, 0), W_, (0, 158, 96)],
    "mali": [(20, 181, 58), (252, 209, 22), (206, 17, 38)],
    "guinea": [(206, 17, 38), (252, 209, 22), (0, 148, 96)],
}

FLAGS = {
    "usa": _usa, "greece": _greece, "uruguay": _uruguay, "liberia": _liberia, "malaysia": _malaysia,
    "croatia": _croatia, "georgia": _georgia, "bosnia": _bosnia, "north_macedonia": _macedonia, "malta": _malta,
    "portugal": _portugal, "switzerland": _switzerland, "turkey": _turkey, "czechia": _czech,
    "scotland": _scotland, "mexico": _mexico, "argentina": _argentina, "chile": _chile, "paraguay": _paraguay,
    "ecuador": _ecuador, "venezuela": _venezuela, "cuba": _cuba, "jamaica": _jamaica, "panama": _panama,
    "honduras": _honduras, "guatemala": _guatemala, "el_salvador": _salvador, "nicaragua": _nicaragua,
    "dominican_rep": _dominican, "haiti": _haiti, "trinidad": _trinidad, "puerto_rico": _puerto_rico,
    "bahamas": _bahamas, "costa_rica": _costa_rica, "south_africa": _south_africa, "kenya": _kenya,
    "tanzania": _tanzania, "ethiopia": _ethiopia, "algeria": _algeria, "tunisia": _tunisia, "dr_congo": _dr_congo,
    "congo": _congo, "rwanda": _rwanda, "madagascar": _madagascar, "botswana": _botswana, "namibia": _namibia,
    "benin": _benin, "gambia": _gambia, "cape_verde": _cape_verde, "mauritania": _mauritania, "china": _china,
    "india": _india, "south_korea": _korea, "thailand": _thailand, "vietnam": _vietnam,
    "philippines": _philippines, "singapore": _singapore, "uae": _uae, "qatar": _qatar, "iran": _iran, "bahrain": _bahrain,
    "jordan": _jordan, "kuwait": _kuwait, "lebanon": _lebanon, "pakistan": _pakistan, "bangladesh": _bangladesh,
    "uzbekistan": _uzbekistan, "kazakhstan": _kazakhstan, "mongolia": _mongolia, "kyrgyzstan": _kyrgyzstan,
    "cambodia": _cambodia, "laos": _laos, "myanmar": _myanmar, "australia": _australia,
    "new_zealand": _new_zealand, "fiji": _fiji, "samoa": _samoa, "tonga": _tonga, "ghana": _ghana,
    "cameroon": _cameroon, "senegal": _senegal, "burkina_faso": _burkina, "ukraine": _ukraine,
    "iceland": _iceland, "norway": _norway, "sweden": _sweden, "denmark": _denmark, "finland": _finland,
}
for _k, _c in SIMPLE_H.items():
    FLAGS[_k] = (lambda c: (lambda f: f.hb(c)))(_c)
for _k, (_c, _w) in SIMPLE_HW.items():
    FLAGS[_k] = (lambda c, w: (lambda f: f.hb(c, w)))(_c, _w)
for _k, _c in SIMPLE_V.items():
    FLAGS[_k] = (lambda c: (lambda f: f.vb(c)))(_c)

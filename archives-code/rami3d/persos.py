"""Rami, Rima et Ramzo animes : corps et tetes 3D (rendus d'avance, par angle et par pose) + visages dessines en 2D
par-dessus (yeux, sourcils, bouche, joues), pour qu'ils parlent, clignent, regardent et changent d'expression."""
import math
import os

import cairocffi as cairo
import numpy as np
from PIL import Image

SPR = "/home/claude/proto/brand/spr"
SC = 600.0            # echelle des rendus (px par unite)
U = 500.0             # echelle a l'ecran (px par unite)
F = U / SC
C8, S8 = math.cos(math.radians(8)), math.sin(math.radians(8))
R = 0.19              # rayon de tete (unites)
HY = 0.693
HEAD_YAWS = list(range(-40, 41, 10))
BODY_YAWS = [-20, -10, 0, 10, 20]
NAVY = (0.125, 0.2, 0.33)
HAIR = (0.23, 0.17, 0.32)
CHEEK = (1.0, 0.45, 0.55)
MOUTH_IN = (0.45, 0.11, 0.2)
TONGUE = (0.95, 0.45, 0.52)
COLORS = {"rima": (255, 100, 136), "rami": (32, 184, 176), "ramzo": (240, 170, 0)}

_cache = {}


def sprite(name):
    if name not in _cache:
        im = Image.open(os.path.join(SPR, name + ".png")).convert("RGBA")
        _cache[name] = im.resize((round(im.width * F), round(im.height * F)), Image.LANCZOS)
    return _cache[name]


def nearest(v, opts):
    return min(opts, key=lambda o: abs(o - v))


# ---------------------------------------------------------------- dessin de traits en cairo -> PIL
def new_layer(w, h):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return surf, cairo.Context(surf)


def to_pil(surf):
    w, h = surf.get_width(), surf.get_height()
    a = np.ndarray((h, w, 4), np.uint8, buffer=surf.get_data()).copy()
    al = a[..., 3:4].astype(np.float32)
    rgb = a[..., [2, 1, 0]].astype(np.float32)
    rgb = np.where(al > 0, np.clip(rgb * 255.0 / np.maximum(al, 1), 0, 255), 0)
    return Image.fromarray(np.concatenate([rgb, al], axis=2).astype(np.uint8), "RGBA")


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


# ---------------------------------------------------------------- un visage sur une surface 3D (tete ou cube)
class Face:
    """Projette des points du visage (coordonnees locales, en unites, autour du centre de la tete) a l'ecran."""

    def __init__(self, center_px, yaw, surface, scale=U):
        self.cx, self.cy = center_px
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.surface = surface   # f(x, y) -> (z, nx, ny, nz) en local
        self.k = scale

    def p(self, x, y):
        z, nx, ny, nz = self.surface(x, y)
        wx, wz = self.c * x + self.s * z, -self.s * x + self.c * z
        return self.cx + wx * self.k, self.cy - (y * C8 - wz * S8) * self.k

    def squash(self, x, y):
        z, nx, ny, nz = self.surface(x, y)
        return max(0.18, -self.s * nx + self.c * nz)


def ell_pts(face, x, y, rx, ry, n=28, rot=0.0):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        dx, dy = rx * math.cos(a), ry * math.sin(a)
        if rot:
            ca, sa = math.cos(rot), math.sin(rot)
            dx, dy = ca * dx - sa * dy, sa * dx + ca * dy
        out.append(face.p(x + dx, y + dy))
    return out


def draw_face(ctx, face, r, ex=0.30, ey=-0.12, mouth_y=-0.30, expr="happy", mouth=0.0, blink=False, gaze=(0, 0),
              lashes=False, eye_scale=1.0, cheeks=True, brows=True):
    """r = rayon de reference (unites). gaze : (dx, dy) ecran, -1..1. mouth : ouverture 0..1 (parole)."""
    gx, gy = gaze
    big = eye_scale * (1.22 if expr == "wow" else 1.0)
    # joues
    if cheeks:
        for sx in (-1, 1):
            ctx.set_source_rgba(*CHEEK, 0.42)
            poly(ctx, ell_pts(face, sx * 0.53 * r, (ey - 0.17) * r, 0.12 * r, 0.07 * r))
            ctx.fill()
    # yeux
    for sx in (-1, 1):
        x0 = sx * ex * r + gx * 0.05 * r
        y0 = ey * r - gy * 0.045 * r
        rx, ry = 0.08 * r * big, 0.112 * r * big
        ctx.set_source_rgb(*NAVY)
        if blink or expr in ("laugh",):
            # yeux fermes : petit arc (content) ou trait (clignement)
            ctx.set_line_width(max(2.0, 0.035 * r * face.k))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if expr == "laugh" and not blink:
                pts = [face.p(x0 + rx * 1.1 * math.cos(a), y0 - ry * 0.25 + ry * 0.8 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 10)]
            else:
                pts = [face.p(x0 + rx * 1.05 * math.cos(a), y0 - ry * 0.15 - ry * 0.45 * math.sin(a)) for a in np.linspace(0.2, math.pi - 0.2, 10)]
            poly(ctx, pts, close=False)
            ctx.stroke()
        elif expr == "strain":
            ctx.set_line_width(max(2.0, 0.04 * r * face.k))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            pts = [face.p(x0 - sx * rx, y0 + ry * 0.6), face.p(x0 + sx * rx, y0), face.p(x0 - sx * rx, y0 - ry * 0.6)]
            poly(ctx, pts, close=False)
            ctx.stroke()
        elif expr == "dizzy":
            ctx.set_line_width(max(2.0, 0.03 * r * face.k))
            pts = []
            for k in range(40):
                a = k / 39 * 4 * math.pi
                rr = rx * 1.1 * k / 39
                pts.append(face.p(x0 + rr * math.cos(a), y0 + rr * math.sin(a)))
            poly(ctx, pts, close=False)
            ctx.stroke()
        else:
            poly(ctx, ell_pts(face, x0, y0, rx, ry))
            ctx.fill()
            ctx.set_source_rgb(1, 1, 1)
            poly(ctx, ell_pts(face, x0 - 0.32 * rx, y0 + 0.38 * ry, 0.3 * rx, 0.27 * ry, n=14))
            ctx.fill()
            if lashes:
                ctx.set_source_rgb(*NAVY)
                ctx.set_line_width(max(1.6, 0.024 * r * face.k))
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                a, b = face.p(x0 + sx * 0.75 * rx, y0 + 0.6 * ry), face.p(x0 + sx * 1.35 * rx, y0 + 0.95 * ry)
                ctx.move_to(*a)
                ctx.line_to(*b)
                ctx.stroke()
    # sourcils
    if brows:
        ctx.set_source_rgb(*HAIR)
        ctx.set_line_width(max(2.2, 0.045 * r * face.k))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-1, 1):
            bx, by = sx * ex * r + gx * 0.03 * r, (ey + 0.2) * r
            tilt, lift = 0.0, 0.0
            if expr == "wow":
                lift = 0.07 * r
            elif expr in ("excited", "laugh"):
                lift = 0.04 * r
            elif expr == "doubt":
                lift = 0.07 * r if sx > 0 else -0.01 * r
                tilt = 0.25 * sx if sx > 0 else 0.0
            elif expr in ("determined", "strain"):
                tilt = -0.35 * sx
                lift = -0.015 * r
            elif expr == "think":
                lift = 0.06 * r if sx < 0 else 0.0
                tilt = 0.2 * sx if sx < 0 else -0.1 * sx
            elif expr == "worried":
                tilt = 0.3 * sx
            hl = 0.095 * r
            pts = []
            for k in range(8):
                u = -1 + 2 * k / 7
                yy = by + lift + 0.025 * r * (1 - u * u) + tilt * hl * u * sx * (-1)
                pts.append(face.p(bx + u * hl, yy))
            poly(ctx, pts, close=False)
            ctx.stroke()
    # bouche
    my = mouth_y * r
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    open_ = mouth
    if expr == "laugh":
        open_ = max(open_, 0.75)
    if expr == "wow" and mouth < 0.15:
        ctx.set_source_rgb(*MOUTH_IN)
        poly(ctx, ell_pts(face, 0, my - 0.02 * r, 0.075 * r, 0.1 * r))
        ctx.fill()
        return
    if expr == "strain" and mouth < 0.15:
        ctx.set_source_rgb(*NAVY)
        ctx.set_line_width(max(2.0, 0.035 * r * face.k))
        pts = [face.p(-0.15 * r + 0.3 * r * k / 8, my + 0.025 * r * (1 if k % 2 else -1)) for k in range(9)]
        poly(ctx, pts, close=False)
        ctx.stroke()
        return
    if expr in ("doubt", "think") and mouth < 0.15:
        ctx.set_source_rgb(*NAVY)
        ctx.set_line_width(max(2.0, 0.035 * r * face.k))
        a, b = face.p(-0.09 * r, my + 0.01 * r), face.p(0.1 * r, my + (0.035 if expr == "doubt" else -0.01) * r)
        ctx.move_to(*a)
        ctx.line_to(*b)
        ctx.stroke()
        return
    if open_ < 0.12:
        # sourire ferme
        ctx.set_source_rgb(*NAVY)
        ctx.set_line_width(max(2.0, 0.035 * r * face.k))
        w = 0.16 * r * (1.15 if expr in ("excited",) else 1.0)
        pts = [face.p(w * math.cos(a), my + 0.05 * r - w * 0.75 * math.sin(a)) for a in np.linspace(0.35, math.pi - 0.35, 12)]
        poly(ctx, pts, close=False)
        ctx.stroke()
        return
    # bouche ouverte en D (parole, rire)
    w = (0.14 + 0.05 * open_) * r * (1.2 if expr == "laugh" else 1.0)
    h = (0.05 + 0.2 * open_) * r
    top = [face.p(-w + 2 * w * k / 10, my + 0.03 * r + 0.012 * r * math.sin(math.pi * k / 10)) for k in range(11)]
    bot = [face.p(w * math.cos(a), my + 0.03 * r - h * math.sin(a)) for a in np.linspace(0, math.pi, 14)]
    shape = top + bot[::-1][1:-1]
    ctx.set_source_rgb(*MOUTH_IN)
    poly(ctx, shape)
    ctx.fill_preserve()
    ctx.set_source_rgb(*NAVY)
    ctx.set_line_width(max(1.6, 0.022 * r * face.k))
    ctx.stroke()
    if h > 0.07 * r:
        ctx.save()
        poly(ctx, shape)
        ctx.clip()
        ctx.set_source_rgb(*TONGUE)
        poly(ctx, ell_pts(face, 0, my + 0.03 * r - h * 0.95, w * 0.55, h * 0.45))
        ctx.fill()
        ctx.restore()


# ---------------------------------------------------------------- surfaces des visages
def rami_surface(x, y):
    return 0.172, 0.0, 0.0, 1.0


RX, RY, RZ = 0.9 * R, 1.08 * R, 0.17


def rima_surface(x, y):
    q = 1 - (x / RX) ** 2 - (y / RY) ** 2
    z = RZ * math.sqrt(max(0.05, q)) + 0.002
    n = np.array([x / RX ** 2, y / RY ** 2, z / RZ ** 2])
    n /= np.linalg.norm(n)
    return z, n[0], n[1], n[2]


def ramzo_surface(x, y):
    return 0.142, 0.0, 0.0, 1.0


# ---------------------------------------------------------------- un enfant complet
POSES = {"rima": ("idle", "cheer", "point_r", "think_r"), "rami": ("idle", "cheer", "point_l", "think_l")}
CANVAS = (470, 640)
FEET = (235, 615)


def kid(name, yaw=0.0, body_yaw=None, pose="idle", expr="happy", mouth=0.0, blink=False, gaze=(0, 0), roll=0.0,
        head_dy=0.0):
    """Le personnage sur un calque CANVAS, pieds au point FEET."""
    body_yaw = yaw * 0.45 if body_yaw is None else body_yaw
    by = nearest(body_yaw, BODY_YAWS)
    hy = nearest(yaw, HEAD_YAWS)
    cv = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    body = sprite(f"{name}_body_{pose}_{by}")
    bfx, bfy = 260 * F, 505 * F
    cv.alpha_composite(body, (round(FEET[0] - bfx), round(FEET[1] - bfy)))
    # tete + visage, puis inclinaison autour du cou
    head = sprite(f"{name}_head_{hy}").copy()
    hc = (240 * F, 240 * F)
    surf, ctx = new_layer(head.width, head.height)
    face = Face(hc, hy + (yaw - hy) * 0.0, rami_surface if name == "rami" else rima_surface)
    draw_face(ctx, face, R, expr=expr, mouth=mouth, blink=blink, gaze=gaze, lashes=(name == "rima"), eye_scale=1.15)
    head.alpha_composite(to_pil(surf))
    pivot_h = (240 * F, (240 + (HY - 0.53) * C8 * SC) * F)
    pivot_c = (FEET[0], FEET[1] - 0.53 * C8 * U + head_dy)
    if abs(roll) > 0.2:
        big = Image.new("RGBA", (head.width * 2, head.height * 2), (0, 0, 0, 0))
        off = (round(head.width - pivot_h[0]), round(head.height - pivot_h[1]))
        big.alpha_composite(head, off)
        big = big.rotate(roll, resample=Image.BICUBIC, center=(head.width, head.height))
        cv.alpha_composite(big, (round(pivot_c[0] - head.width), round(pivot_c[1] - head.height)))
    else:
        cv.alpha_composite(head, (round(pivot_c[0] - pivot_h[0]), round(pivot_c[1] - pivot_h[1])))
    return cv


RZ_CANVAS = (360, 360)
RZ_CENTER = (180, 185)


def ramzo(yaw=0.0, pose="idle", expr="happy", mouth=0.0, blink=False, gaze=(0, 0)):
    """Ramzo le cube, centre du cube au point RZ_CENTER du calque."""
    y = nearest(yaw, HEAD_YAWS)
    spr = sprite(f"ramzo_{pose}_{y}").copy()
    c = (210 * F, 215 * F)
    surf, ctx = new_layer(spr.width, spr.height)
    s = 0.5 * 0.35
    face = Face(c, y, ramzo_surface)
    draw_face(ctx, face, s, ex=0.3, ey=0.04, mouth_y=-0.2, expr=expr, mouth=mouth, blink=blink, gaze=gaze, eye_scale=1.12,
              brows=expr in ("wow", "doubt", "determined", "strain", "worried", "think"))
    spr.alpha_composite(to_pil(surf))
    cv = Image.new("RGBA", RZ_CANVAS, (0, 0, 0, 0))
    cv.alpha_composite(spr, (round(RZ_CENTER[0] - c[0]), round(RZ_CENTER[1] - c[1])))
    return cv


LOUPE_SC = 0.66


def loupe(expr="happy", mouth=0.0, blink=False, gaze=(0, 0), mag=None, glass_rgb=(212, 240, 255), face=True):
    """Ramzo en loupe. Retourne (calque, (cx, cy) du verre, rayon du verre)."""
    if "loupe" not in _cache:
        im = Image.open(os.path.join(SPR, "loupe.png")).convert("RGBA")
        _cache["loupe"] = im.resize((round(im.width * LOUPE_SC), round(im.height * LOUPE_SC)), Image.LANCZOS)
    ring = _cache["loupe"]
    cx, cy = 230 * LOUPE_SC, 340 * LOUPE_SC
    rg = 0.25 * SC * LOUPE_SC
    cv = Image.new("RGBA", ring.size, (0, 0, 0, 0))
    surf, ctx = new_layer(ring.width, ring.height)
    if mag is None:
        g = cairo.RadialGradient(cx - rg * 0.3, cy - rg * 0.35, rg * 0.1, cx, cy, rg * 1.05)
        g.add_color_stop_rgb(0, 0.93, 0.98, 1.0)
        g.add_color_stop_rgb(1, glass_rgb[0] / 255 * 0.92, glass_rgb[1] / 255 * 0.95, glass_rgb[2] / 255)
        ctx.set_source(g)
        ctx.arc(cx, cy, rg + 4, 0, 2 * math.pi)
        ctx.fill()
    cv_glass = to_pil(surf)
    if mag is not None:
        m = mag.resize((int(2 * rg + 8), int(2 * rg + 8)), Image.LANCZOS)
        mask = Image.new("L", m.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(mask).ellipse((0, 0, m.width - 1, m.height - 1), fill=255)
        cv.paste(m, (round(cx - m.width / 2), round(cy - m.height / 2)), mask)
    else:
        cv.alpha_composite(cv_glass)
    # visage de Ramzo dans le verre, reflets
    surf, ctx = new_layer(ring.width, ring.height)
    if mag is None and face:
        face = Face((cx, cy), 0, lambda x, y: (0.0, 0.0, 0.0, 1.0), scale=1.0)
        draw_face(ctx, face, rg, ex=0.34, ey=0.12, mouth_y=-0.32, expr=expr, mouth=mouth, blink=blink, gaze=gaze,
                  eye_scale=1.25, brows=expr in ("wow", "doubt", "determined", "strain", "worried", "think"))
    ctx.set_source_rgba(1, 1, 1, 0.55)
    ctx.set_line_width(rg * 0.09)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(cx, cy, rg * 0.78, math.radians(200), math.radians(245))
    ctx.stroke()
    ctx.arc(cx - rg * 0.56, cy - rg * 0.18, rg * 0.06, 0, 2 * math.pi)
    ctx.fill()
    cv.alpha_composite(to_pil(surf))
    cv.alpha_composite(ring)
    if mag is not None and face:   # les yeux de Ramzo depassent du cerclage pendant qu'il fouille
        surf, ctx = new_layer(ring.width, ring.height)
        for sx in (-1, 1):
            x, y = cx + sx * rg * 0.36, cy - rg - 0.05 * SC * LOUPE_SC
            ctx.set_source_rgb(1.0, 0.83, 0.28)
            ctx.arc(x, y, rg * 0.2, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgb(*NAVY)
            ctx.save()
            ctx.translate(x + gaze[0] * 4, y + 2)
            ctx.scale(rg * 0.085, rg * 0.115)
            ctx.arc(0, 0, 1, 0, 2 * math.pi)
            ctx.restore()
            ctx.fill()
        cv.alpha_composite(to_pil(surf))
    return cv, (cx, cy), rg

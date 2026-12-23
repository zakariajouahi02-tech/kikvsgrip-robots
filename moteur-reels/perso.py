"""Personnage « réaliste » dessiné en code (gratuit), style nuit شفرة العقل.
Même squelette que adulte.fig (poses, IK), mais corps en volume, vêtements, visage, cheveux, barbe,
contre-jour bleu. Tenues : casual, qamis, costume. Humeurs : neutre, triste, content, inquiet."""
import math

import adulte as D
from adulte import P, ACC, rgb, ell, circle, line, _ik

U0 = D.U0
SKIN, SKIN2 = rgb("#B98263"), rgb("#94634A")
HAIR = rgb("#16120F")
OUTLINE = rgb("#070A12")
TENUES = {
    "casual": dict(top=rgb("#22304F"), top2=rgb("#18223A"), under=rgb("#7E879A"), pants=rgb("#262A34"),
                   pants2=rgb("#1B1E26"), shoe=rgb("#E6E9EF"), sole=rgb("#9AA3B5"), robe=False, cap=None),
    "qamis": dict(top=rgb("#E7EBF2"), top2=rgb("#C3CAD8"), under=rgb("#E7EBF2"), pants=rgb("#E7EBF2"),
                  pants2=rgb("#C3CAD8"), shoe=rgb("#5A4636"), sole=rgb("#3A2C22"), robe=True, cap=rgb("#F4F6FB")),
    "costume": dict(top=rgb("#1A1D26"), top2=rgb("#101219"), under=rgb("#F2F4F8"), pants=rgb("#1A1D26"),
                    pants2=rgb("#101219"), shoe=rgb("#0C0D10"), sole=rgb("#26282E"), robe=False, cap=None, tie=True),
}


def _poly(c, pts, col, outline=True, ow=3.0):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*col)
    if outline:
        c.fill_preserve()
        c.set_source_rgba(*OUTLINE)
        c.set_line_width(ow)
        c.set_line_join(1)
        c.stroke()
    else:
        c.fill()


def _seg(a, b, wa, wb):
    """Quadrilatère effilé entre a (largeur wa) et b (largeur wb)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    return [(a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2),
            (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2)]


def _limb(c, pts, widths, col, col_joint=None):
    for (a, b), (wa, wb) in zip(zip(pts, pts[1:]), zip(widths, widths[1:])):
        _poly(c, _seg(a, b, wa, wb), col)
    for p, w in zip(pts[1:-1], widths[1:-1]):
        circle(c, p[0], p[1], w / 2 - 1, col_joint or col)


def _shoe(c, ft, f, u, T):
    x, y = ft
    c.save()
    c.translate(x + f * 0.12 * u, y - 0.08 * u)
    c.scale(f, 1)
    c.move_to(-0.22 * u, 0.06 * u)
    c.curve_to(-0.24 * u, -0.12 * u, 0.05 * u, -0.16 * u, 0.2 * u, -0.06 * u)
    c.curve_to(0.34 * u, 0.0, 0.34 * u, 0.08 * u, 0.28 * u, 0.08 * u)
    c.close_path()
    c.set_source_rgba(*T["shoe"])
    c.fill_preserve()
    c.set_source_rgba(*OUTLINE)
    c.set_line_width(2.5)
    c.stroke()
    c.rectangle(-0.22 * u, 0.04 * u, 0.5 * u, 0.04 * u)
    c.set_source_rgba(*T["sole"])
    c.fill()
    c.restore()


def _hand(c, p, u, f):
    circle(c, p[0], p[1], 0.16 * u + 1.5, OUTLINE)
    circle(c, p[0], p[1], 0.16 * u, SKIN)
    ell(c, p[0] + f * 0.08 * u, p[1] - 0.06 * u, 0.06 * u, 0.04 * u, SKIN2, 0.5 * f)


def _head(c, hp, u, f, mood, T, look=(0.0, 0.0)):
    hx, hy = hp
    rx, ry = 0.47 * u, 0.6 * u
    # oreille (côté opposé au regard)
    ell(c, hx - f * 0.36 * u, hy + 0.02 * u, 0.1 * u + 1.5, 0.15 * u + 1.5, OUTLINE)
    ell(c, hx - f * 0.36 * u, hy + 0.02 * u, 0.1 * u, 0.15 * u, SKIN2)
    # visage (ovale, menton vers l'avant)
    c.save()
    c.translate(hx, hy)
    c.scale(f, 1)
    c.move_to(-rx, -0.1 * u)
    c.curve_to(-rx, -ry, rx * 0.9, -ry, rx, -0.12 * u)
    c.curve_to(rx * 1.08, 0.18 * u, rx * 0.7, 0.5 * u, rx * 0.15, ry * 0.98)
    c.curve_to(-rx * 0.4, ry * 1.0, -rx * 0.95, 0.35 * u, -rx, -0.1 * u)
    c.close_path()
    c.set_source_rgba(*SKIN)
    c.fill_preserve()
    c.set_source_rgba(*OUTLINE)
    c.set_line_width(3)
    c.stroke()
    # ombre de joue
    c.move_to(-rx * 0.9, 0.05 * u)
    c.curve_to(-rx * 0.6, 0.45 * u, -rx * 0.1, 0.5 * u, rx * 0.1, ry * 0.9)
    c.line_to(-rx * 0.95, 0.4 * u)
    c.close_path()
    c.set_source_rgba(*SKIN2[:3], 0.55)
    c.fill()
    # barbe courte
    c.move_to(-rx * 0.85, 0.02 * u)
    c.curve_to(-rx * 0.7, 0.42 * u, -rx * 0.2, 0.56 * u, rx * 0.15, ry * 0.98)
    c.curve_to(rx * 0.7, 0.5 * u, rx * 1.02, 0.2 * u, rx * 0.98, 0.0)
    c.curve_to(rx * 0.75, 0.22 * u, rx * 0.35, 0.3 * u, rx * 0.25, 0.22 * u)
    c.curve_to(rx * 0.05, 0.3 * u, -rx * 0.3, 0.22 * u, -rx * 0.85, 0.02 * u)
    c.close_path()
    c.set_source_rgba(*HAIR[:3], 0.85)
    c.fill()
    # cheveux / calotte
    if T["cap"] is not None:
        c.move_to(-rx * 1.02, -0.2 * u)
        c.curve_to(-rx * 1.0, -ry * 1.15, rx * 1.0, -ry * 1.15, rx * 1.02, -0.22 * u)
        c.close_path()
        c.set_source_rgba(*T["cap"])
        c.fill_preserve()
        c.set_source_rgba(*OUTLINE)
        c.set_line_width(3)
        c.stroke()
        for k in range(5):
            c.move_to(-rx * 0.8 + k * rx * 0.4, -0.28 * u)
            c.line_to(-rx * 0.8 + k * rx * 0.4, -0.4 * u)
        c.set_source_rgba(*rgb("#C3CAD8"))
        c.set_line_width(2)
        c.stroke()
    else:
        c.move_to(-rx * 1.05, 0.0)
        c.curve_to(-rx * 1.25, -ry * 1.05, rx * 0.4, -ry * 1.35, rx * 1.02, -ry * 0.55)
        c.curve_to(rx * 0.75, -ry * 0.62, rx * 0.5, -ry * 0.55, rx * 0.35, -ry * 0.42)
        c.curve_to(rx * 0.2, -ry * 0.62, -rx * 0.35, -ry * 0.5, -rx * 0.6, -ry * 0.2)
        c.curve_to(-rx * 0.7, -0.05 * u, -rx * 0.8, 0.02 * u, -rx * 1.05, 0.0)
        c.close_path()
        c.set_source_rgba(*HAIR)
        c.fill()
    # yeux
    lx, ly = look
    sad = mood in ("triste", "inquiet")
    for ex in (0.08, 0.36):
        cx, cy = ex * u, -0.06 * u
        ell(c, cx, cy, 0.075 * u, 0.05 * u if not sad else 0.04 * u, rgb("#F2F2F0"))
        circle(c, cx + 0.025 * u + lx * 0.02 * u, cy + 0.005 * u + ly * 0.02 * u, 0.034 * u, rgb("#2A1C14"))
        circle(c, cx + 0.035 * u, cy - 0.012 * u, 0.01 * u, rgb("#FFFFFF"))
        c.set_source_rgba(*OUTLINE)
        c.set_line_width(2.4)
        c.move_to(cx - 0.08 * u, cy - 0.03 * u)
        c.curve_to(cx - 0.03 * u, cy - 0.065 * u, cx + 0.04 * u, cy - 0.065 * u, cx + 0.085 * u, cy - 0.025 * u)
        c.stroke()
        # sourcils
        c.set_line_width(4.5)
        c.set_source_rgba(*HAIR)
        if sad:
            c.move_to(cx - 0.08 * u, cy - 0.11 * u)
            c.line_to(cx + 0.08 * u, cy - 0.15 * u if ex > 0.2 else cy - 0.13 * u)
        elif mood == "content":
            c.move_to(cx - 0.08 * u, cy - 0.13 * u)
            c.curve_to(cx - 0.02 * u, cy - 0.17 * u, cx + 0.04 * u, cy - 0.17 * u, cx + 0.09 * u, cy - 0.13 * u)
        else:
            c.move_to(cx - 0.08 * u, cy - 0.13 * u)
            c.line_to(cx + 0.09 * u, cy - 0.14 * u)
        c.stroke()
    # nez
    c.set_source_rgba(*SKIN2)
    c.set_line_width(3)
    c.move_to(0.32 * u, -0.02 * u)
    c.curve_to(0.4 * u, 0.1 * u, 0.42 * u, 0.13 * u, 0.33 * u, 0.15 * u)
    c.stroke()
    # bouche
    c.set_source_rgba(*rgb("#5A2E24"))
    c.set_line_width(3)
    if mood == "content":
        c.move_to(0.12 * u, 0.27 * u)
        c.curve_to(0.18 * u, 0.33 * u, 0.3 * u, 0.33 * u, 0.36 * u, 0.26 * u)
    elif sad:
        c.move_to(0.14 * u, 0.31 * u)
        c.curve_to(0.2 * u, 0.27 * u, 0.28 * u, 0.27 * u, 0.34 * u, 0.31 * u)
    else:
        c.move_to(0.15 * u, 0.29 * u)
        c.line_to(0.33 * u, 0.29 * u)
    c.stroke()
    c.restore()


def homme(c, x, gy, p, s=1.0, flip=False, tenue="casual", mood="neutre", rim=True, ombre=True, look=(0, 0)):
    """Dessine l'homme. p : pose adulte (D.STAND, D.walk(ph), D.SAD...). Renvoie les points (mains, tête)."""
    T = TENUES[tenue]
    u = U0 * s
    f = -1 if flip else 1

    def X(pt):
        return (x + f * pt[0] * u, gy + pt[1] * u)

    hip, neck = X(p["hip"]), X(p["neck"])
    tx, ty = neck[0] - hip[0], neck[1] - hip[1]
    tl = math.hypot(tx, ty)
    ux, uy = tx / tl, ty / tl
    px, py = -uy, ux
    sh = (neck[0] - ux * 0.32 * u, neck[1] - uy * 0.32 * u)
    hp = (neck[0] + ux * 0.62 * u + f * p["hd"][0] * u, neck[1] + uy * 0.62 * u + p["hd"][1] * u)
    kb, eb = p["kb"] * f, p["eb"] * f
    legs, arms = [], []
    for k in ("1", "2"):
        kn, ft = _ik(hip, X(p["f" + k]), 1.72 * u, 1.72 * u, -kb)
        legs.append([hip, kn, ft])
        el, hd = _ik(sh, X(p["h" + k]), 1.02 * u, 0.95 * u, -eb)
        arms.append([sh, el, hd])
    if ombre:
        ell(c, x, gy + 4, 0.9 * u, 0.13 * u, (0, 0, 0, 0.35))
    if rim:  # contre-jour bleu : silhouette décalée dessinée d'abord
        c.save()
        c.translate(-f * 4, -3)
        _silhouette(c, legs, arms, hip, neck, sh, hp, u, ux, uy, px, py, ACC[:3] + (0.6,))
        c.restore()
    # bras et jambe du fond
    _jambe(c, legs[1], u, T, f, back=True)
    _bras(c, arms[1], u, T, f, back=True)
    # torse
    _torse(c, hip, neck, sh, u, ux, uy, px, py, T, f)
    _jambe(c, legs[0], u, T, f)
    # cou
    _poly(c, _seg(neck, (neck[0] + ux * 0.32 * u, neck[1] + uy * 0.32 * u), 0.26 * u, 0.24 * u), SKIN)
    _head(c, hp, u, f, mood, T, look)
    _bras(c, arms[0], u, T, f)
    return {"hand1": arms[0][2], "hand2": arms[1][2], "head": hp, "neck": neck, "hip": hip, "sh": sh}


def _jambe(c, leg, u, T, f, back=False):
    col = T["pants2"] if back else T["pants"]
    if T["robe"]:
        _limb(c, [leg[1], leg[2]], [0.3 * u, 0.26 * u], col)
    else:
        _limb(c, leg, [0.58 * u, 0.4 * u, 0.28 * u], col)
    _shoe(c, leg[2], f, u, T)


def _bras(c, arm, u, T, f, back=False):
    col = T["top2"] if back else T["top"]
    _limb(c, arm, [0.4 * u, 0.32 * u, 0.25 * u], col)
    _hand(c, arm[2], u, f)


def _torse(c, hip, neck, sh, u, ux, uy, px, py, T, f):
    top = (neck[0] - ux * 0.22 * u, neck[1] - uy * 0.22 * u)
    if T["robe"]:   # qamis jusqu'aux chevilles
        hem = (hip[0] - ux * 3.0 * u, hip[1] - uy * 3.0 * u)
        pts = [(top[0] + px * 0.7 * u, top[1] + py * 0.7 * u), (hip[0] + px * 0.62 * u, hip[1] + py * 0.62 * u),
               (hem[0] + px * 0.78 * u, hem[1] + py * 0.78 * u), (hem[0] - px * 0.78 * u, hem[1] - py * 0.78 * u),
               (hip[0] - px * 0.62 * u, hip[1] - py * 0.62 * u), (top[0] - px * 0.7 * u, top[1] - py * 0.7 * u)]
        _poly(c, pts, T["top"])
        for k in (0.35, 0.7):
            a = (hip[0] - ux * 3.0 * k * u + px * 0.18 * u, hip[1] - uy * 3.0 * k * u + py * 0.18 * u)
            line(c, [a, (a[0] - ux * 0.5 * u, a[1] - uy * 0.5 * u)], 2.5, T["top2"])
        line(c, [top, (top[0] - ux * 0.9 * u, top[1] - uy * 0.9 * u)], 2.5, T["top2"])
        return
    bot = (hip[0] - ux * 0.25 * u, hip[1] - uy * 0.25 * u)
    pts = [(top[0] + px * 0.7 * u, top[1] + py * 0.7 * u), (bot[0] + px * 0.55 * u, bot[1] + py * 0.55 * u),
           (bot[0] - px * 0.55 * u, bot[1] - py * 0.55 * u), (top[0] - px * 0.7 * u, top[1] - py * 0.7 * u)]
    _poly(c, pts, T["top"])
    # dessous visible (hoodie / chemise) + fermeture
    v = [(top[0] + px * 0.16 * u, top[1] + py * 0.16 * u), (top[0] - ux * 1.2 * u, top[1] - uy * 1.2 * u),
         (top[0] - px * 0.16 * u, top[1] - py * 0.16 * u)]
    _poly(c, v, T["under"], ow=2)
    if T.get("tie"):
        t0 = (top[0] - ux * 0.1 * u, top[1] - uy * 0.1 * u)
        _poly(c, _seg(t0, (top[0] - ux * 1.05 * u, top[1] - uy * 1.05 * u), 0.08 * u, 0.13 * u), ACC, ow=1.5)
    line(c, [(top[0] - ux * 1.2 * u, top[1] - uy * 1.2 * u), (bot[0], bot[1])], 2.5, OUTLINE)
    for sgn in (1, -1):
        a = (bot[0] + px * sgn * 0.36 * u + ux * 0.35 * u, bot[1] + py * sgn * 0.28 * u + uy * 0.35 * u)
        line(c, [a, (a[0] + px * sgn * 0.08 * u, a[1] + py * sgn * 0.08 * u)], 3, OUTLINE)


def _silhouette(c, legs, arms, hip, neck, sh, hp, u, ux, uy, px, py, col):
    for leg in legs:
        for a, b in zip(leg, leg[1:]):
            line(c, [a, b], 0.5 * u, col)
    for arm in arms:
        for a, b in zip(arm, arm[1:]):
            line(c, [a, b], 0.36 * u, col)
    line(c, [hip, neck], 1.25 * u, col)
    ell(c, hp[0], hp[1], 0.46 * u, 0.58 * u, col)

"""5 propositions de bonhomme (gratuit, code), même squelette que adulte.fig."""
import math, random
import cairocffi as cairo
import adulte as D
from adulte import P, ACC, rgb, ell, circle, line, _ik

U0 = D.U0
WHITE, INK = rgb("#F4F6FB"), rgb("#05070D")


def joints(x, gy, p, s, flip):
    u = U0 * s
    f = -1 if flip else 1
    X = lambda pt: (x + f * pt[0] * u, gy + pt[1] * u)
    hip, neck = X(p["hip"]), X(p["neck"])
    tx, ty = neck[0] - hip[0], neck[1] - hip[1]
    tl = math.hypot(tx, ty); ux, uy = tx / tl, ty / tl
    sh = (neck[0] - ux * 0.3 * u, neck[1] - uy * 0.3 * u)
    legs, arms = [], []
    for k in ("1", "2"):
        kn, ft = _ik(hip, X(p["f" + k]), 1.72 * u, 1.72 * u, -p["kb"] * f)
        legs.append([hip, kn, ft])
        el, hd = _ik(sh, X(p["h" + k]), 1.02 * u, 0.95 * u, -p["eb"] * f)
        arms.append([sh, el, hd])
    return dict(u=u, f=f, hip=hip, neck=neck, sh=sh, ux=ux, uy=uy, legs=legs, arms=arms,
                head=(neck[0] + ux * 0.62 * u + f * p["hd"][0] * u, neck[1] + uy * 0.62 * u + p["hd"][1] * u))


def eyes(c, hx, hy, r, f, mood, col_white=WHITE, col_pupil=INK, big=1.0, brow=INK):
    for dx in (-0.32, 0.32):
        ex, ey = hx + (dx + 0.12 * f) * r, hy - 0.05 * r
        ell(c, ex, ey, 0.2 * r * big, 0.26 * r * big, col_white)
        circle(c, ex + 0.06 * r * f, ey + 0.04 * r, 0.11 * r * big, col_pupil)
        circle(c, ex + 0.1 * r * f, ey - 0.02 * r, 0.04 * r * big, WHITE)
        c.set_line_width(0.09 * r); c.set_line_cap(1); c.set_source_rgba(*brow)
        if mood == "inquiet":
            c.move_to(ex - 0.2 * r, ey - 0.36 * r * big + (0.12 if dx < 0 else -0.04) * r)
            c.line_to(ex + 0.2 * r, ey - 0.36 * r * big + (-0.04 if dx < 0 else 0.12) * r)
        else:
            c.move_to(ex - 0.2 * r, ey - 0.38 * r * big)
            c.curve_to(ex - 0.08 * r, ey - 0.48 * r * big, ex + 0.08 * r, ey - 0.48 * r * big, ex + 0.2 * r, ey - 0.38 * r * big)
        c.stroke()


def mouth(c, hx, hy, r, f, mood, col=INK, w=None):
    c.set_line_width(w or 0.08 * r); c.set_line_cap(1); c.set_source_rgba(*col)
    mx, my = hx + 0.12 * r * f, hy + 0.42 * r
    if mood == "content":
        c.arc(mx, my - 0.1 * r, 0.2 * r, 0.3, math.pi - 0.3)
    else:
        c.move_to(mx - 0.16 * r, my + 0.03 * r); c.curve_to(mx - 0.05 * r, my - 0.06 * r, mx + 0.05 * r, my - 0.06 * r, mx + 0.16 * r, my + 0.03 * r)
    c.stroke()


# 1. NÉON : trait blanc lumineux, halo bleu, visage expressif
def neon(c, x, gy, p, s=1.0, flip=False, mood="inquiet"):
    J = joints(x, gy, p, s, flip); u = J["u"]
    paths = [J["legs"][0], J["legs"][1], J["arms"][0], J["arms"][1], [J["hip"], J["neck"]]]
    for w, a in ((0.55, 0.08), (0.38, 0.14), (0.24, 0.35)):
        for pt in paths: line(c, pt, w * u, ACC[:3] + (a,))
    for pt in paths: line(c, pt, 0.13 * u, WHITE)
    hx, hy = J["head"]; r = 0.62 * u
    for rr_, a in ((1.5, 0.08), (1.25, 0.16)): circle(c, hx, hy, r * rr_, ACC[:3] + (a,))
    circle(c, hx, hy, r, rgb("#0B1430"))
    c.set_line_width(0.13 * u); c.set_source_rgba(*WHITE); c.arc(hx, hy, r, 0, 2 * math.pi); c.stroke()
    eyes(c, hx, hy, r, J["f"], mood, col_white=WHITE, col_pupil=INK, brow=WHITE)
    mouth(c, hx, hy, r, J["f"], mood, col=WHITE)


# 2. GROSSE TÊTE : tête ronde claire et expressive, petit corps sombre, écharpe bleue
def grossetete(c, x, gy, p, s=1.0, flip=False, mood="inquiet"):
    J = joints(x, gy, p, s * 0.92, flip); u = J["u"]
    for pt in J["legs"] + [J["arms"][1]]: line(c, pt, 0.36 * u, ACC); line(c, pt, 0.28 * u, rgb("#3A4E7A"))
    line(c, [J["hip"], J["neck"]], 0.83 * u, ACC); line(c, [J["hip"], J["neck"]], 0.75 * u, rgb("#3A4E7A"))
    for ft in (J["legs"][0][2], J["legs"][1][2]): ell(c, ft[0] + J["f"] * 0.1 * u, ft[1] - 0.06 * u, 0.24 * u, 0.12 * u, WHITE)
    line(c, J["arms"][0], 0.36 * u, ACC); line(c, J["arms"][0], 0.28 * u, rgb("#4A5F8C"))
    n = J["neck"]; line(c, [(n[0] - 0.35 * u, n[1] + 0.05 * u), (n[0] + 0.35 * u, n[1] + 0.05 * u)], 0.28 * u, ACC)
    line(c, [(n[0] - J["f"] * 0.25 * u, n[1] + 0.05 * u), (n[0] - J["f"] * 0.4 * u, n[1] + 0.8 * u)], 0.2 * u, ACC)
    hx, hy = J["head"]; hy -= 0.35 * u; r = 1.0 * u
    circle(c, hx, hy, r + 4, ACC); circle(c, hx, hy, r, rgb("#DCE6F7"))
    ell(c, hx - 0.55 * r * J["f"], hy + 0.3 * r, 0.16 * r, 0.1 * r, rgb("#F2A7B4")[:3] + (0.6,))
    eyes(c, hx, hy, r, J["f"], mood, col_white=WHITE, col_pupil=rgb("#11182B"), big=1.15, brow=rgb("#11182B"))
    mouth(c, hx, hy, r, J["f"], mood, col=rgb("#11182B"))
    c.move_to(hx - r * 0.95, hy - 0.2 * r); c.curve_to(hx - r * 0.9, hy - 1.25 * r, hx + r * 0.9, hy - 1.25 * r, hx + r * 0.95, hy - 0.25 * r)
    c.curve_to(hx + 0.4 * r, hy - 0.75 * r, hx - 0.4 * r, hy - 0.7 * r, hx - r * 0.95, hy - 0.2 * r)
    c.set_source_rgba(*rgb("#0F1424")); c.fill()


# 3. SILHOUETTE CINÉMA : corps plein noir, contre-jour bleu fort, yeux lumineux
def silhouette(c, x, gy, p, s=1.0, flip=False, mood="inquiet"):
    J = joints(x, gy, p, s, flip); u = J["u"]; f = J["f"]
    def draw(col, dx=0, dy=0, extra=0):
        c.save(); c.translate(dx, dy)
        for pt in J["legs"]: line(c, pt, (0.42 + extra) * u, col)
        for pt in J["arms"]: line(c, pt, (0.32 + extra) * u, col)
        line(c, [J["hip"], J["neck"]], (1.0 + extra) * u, col)
        hx, hy = J["head"]; ell(c, hx, hy, (0.5 + extra / 2) * u, (0.6 + extra / 2) * u, col)
        c.move_to(hx - 0.55 * u, hy - 0.1 * u); c.curve_to(hx - 0.6 * u, hy - 0.9 * u, hx + 0.6 * u, hy - 0.9 * u, hx + 0.55 * u, hy - 0.2 * u)
        c.set_source_rgba(*col); c.fill()
        c.restore()
    draw(ACC[:3] + (0.35,), -f * 10, -6, 0.12)
    draw(ACC, -f * 4, -3, 0.0)
    draw(INK)
    hx, hy = J["head"]
    for dx in (0.12, 0.36):
        ell(c, hx + f * dx * u, hy - 0.02 * u, 0.09 * u, 0.035 * u if mood != "inquiet" else 0.05 * u, rgb("#BFE0FF"))


# 4. CRAIE : trait blanc dessiné à la main, ombres hachurées
def craie(c, x, gy, p, s=1.0, flip=False, mood="inquiet", seed=3):
    J = joints(x, gy, p, s, flip); u = J["u"]; R = random.Random(seed)
    def sk(pts, w):
        for k in range(2):
            pp = [(px_ + R.uniform(-3, 3), py_ + R.uniform(-3, 3)) for px_, py_ in pts]
            line(c, pp, w * (1 - 0.35 * k), WHITE[:3] + (0.85 - 0.3 * k,))
    for pt in J["legs"] + J["arms"]: sk(pt, 0.11 * u)
    n, h = J["neck"], J["hip"]
    sk([(n[0] - 0.35 * u, n[1]), (h[0] - 0.3 * u, h[1]), (h[0] + 0.3 * u, h[1]), (n[0] + 0.35 * u, n[1]), (n[0] - 0.35 * u, n[1])], 0.1 * u)
    for k in range(6):
        y = n[1] + (h[1] - n[1]) * (k + 0.5) / 6
        line(c, [(n[0] - 0.25 * u, y), (n[0] + 0.05 * u, y - 0.2 * u)], 2, ACC[:3] + (0.8,))
    hx, hy = J["head"]; r = 0.6 * u
    for k in range(2):
        c.set_line_width(0.1 * u * (1 - 0.35 * k)); c.set_source_rgba(*WHITE[:3], 0.85 - 0.3 * k)
        c.arc(hx + R.uniform(-2, 2), hy + R.uniform(-2, 2), r, 0, 2 * math.pi); c.stroke()
    eyes(c, hx, hy, r, J["f"], mood, col_white=rgb("#0B1020"), col_pupil=WHITE, brow=WHITE)
    mouth(c, hx, hy, r, J["f"], mood, col=WHITE)


# 5. HOODIE : corps blanc arrondi, hoodie bleu avec capuche, visage minimal expressif
def hoodie(c, x, gy, p, s=1.0, flip=False, mood="inquiet"):
    J = joints(x, gy, p, s, flip); u = J["u"]; f = J["f"]
    for pt in J["legs"]:
        line(c, pt, 0.38 * u, INK); line(c, pt, 0.3 * u, rgb("#2A3550"))
    for ft in (J["legs"][0][2], J["legs"][1][2]):
        ell(c, ft[0] + f * 0.12 * u, ft[1] - 0.07 * u, 0.28 * u, 0.13 * u, INK); ell(c, ft[0] + f * 0.12 * u, ft[1] - 0.07 * u, 0.24 * u, 0.1 * u, WHITE)
    line(c, J["arms"][1], 0.36 * u, INK); line(c, J["arms"][1], 0.28 * u, rgb("#2C6FD6"))
    line(c, [J["hip"], J["neck"]], 1.1 * u, INK); line(c, [J["hip"], J["neck"]], 1.0 * u, ACC)
    h = J["hip"]; line(c, [(h[0] - 0.3 * u, h[1] - 0.6 * u), (h[0] + 0.3 * u, h[1] - 0.6 * u)], 0.08 * u, rgb("#2C6FD6"))
    line(c, J["arms"][0], 0.36 * u, INK); line(c, J["arms"][0], 0.28 * u, ACC)
    for a in J["arms"]: circle(c, a[2][0], a[2][1], 0.15 * u, WHITE)
    hx, hy = J["head"]; r = 0.7 * u
    circle(c, hx - f * 0.08 * u, hy - 0.04 * u, r * 1.2 + 4, INK); circle(c, hx - f * 0.08 * u, hy - 0.04 * u, r * 1.2, ACC)
    circle(c, hx, hy + 0.04 * u, r * 0.9, WHITE)
    eyes(c, hx, hy + 0.06 * u, r * 0.9, f, mood, col_white=WHITE, col_pupil=INK, big=0.9)
    mouth(c, hx, hy + 0.06 * u, r * 0.9, f, mood)


STYLES = [("1. Néon", neon), ("2. Grosse tête", grossetete), ("3. Silhouette cinéma", silhouette),
          ("4. Craie", craie), ("5. Hoodie", hoodie)]


# 2b. GROSSE TÊTE ADULTE : tête un peu moins grosse, barbe courte, coiffure d'adulte, veste et jean, contour encre
def grossetete_adulte(c, x, gy, p, s=1.0, flip=False, mood="inquiet", clair=False, tenue="veste", veste_col=None):
    J = joints(x, gy, p, s, flip); u = J["u"]; f = J["f"]
    ink = rgb("#0E1220")
    veste, veste2 = (rgb("#2F5FB8"), rgb("#244A91")) if tenue == "veste" else (rgb("#E9EDF4"), rgb("#C9D0DD"))
    if veste_col:
        veste, veste2 = veste_col
    jean = rgb("#2B3550") if tenue == "veste" else rgb("#DDE3EC")
    def seg(pts, w, col):
        line(c, pts, w + 6, ink); line(c, pts, w, col)
    seg(J["legs"][1], 0.36 * u, jean)
    seg(J["arms"][1], 0.3 * u, veste2)
    seg(J["legs"][0], 0.36 * u, jean)
    for ft in (J["legs"][0][2], J["legs"][1][2]):
        ell(c, ft[0] + f * 0.12 * u, ft[1] - 0.07 * u, 0.3 * u, 0.14 * u, ink)
        ell(c, ft[0] + f * 0.12 * u, ft[1] - 0.08 * u, 0.25 * u, 0.1 * u, WHITE)
    n, h = J["neck"], J["hip"]
    line(c, [h, n], 0.98 * u, ink); line(c, [h, n], 0.9 * u, veste)
    line(c, [(n[0], n[1] + 0.1 * u), (h[0], h[1] - 0.1 * u)], 3, veste2)
    if tenue == "veste":
        c.move_to(n[0] - 0.18 * u, n[1] - 0.05 * u); c.line_to(n[0], n[1] + 0.45 * u); c.line_to(n[0] + 0.18 * u, n[1] - 0.05 * u)
        c.close_path(); c.set_source_rgba(*rgb("#DCE3EE")); c.fill()
    seg(J["arms"][0], 0.3 * u, veste)
    for a in J["arms"]:
        circle(c, a[2][0], a[2][1], 0.16 * u + 3, ink); circle(c, a[2][0], a[2][1], 0.16 * u, rgb("#E8C4A6"))
    hx, hy = J["head"]; hy -= 0.22 * u; r = 0.82 * u
    if not clair:
        circle(c, hx, hy, r + 9, ACC[:3] + (0.35,))
    circle(c, hx, hy, r + 3, ink); circle(c, hx, hy, r, rgb("#E8C4A6"))
    # barbe courte : bande fine sous le menton + moustache
    c.new_path()
    c.arc(hx, hy, r * 0.99, math.radians(15), math.radians(165))
    c.arc_negative(hx, hy - 0.12 * r, r * 0.9, math.radians(160), math.radians(20))
    c.close_path(); c.set_source_rgba(*rgb("#2A1E18")[:3], 0.8); c.fill()
    mx_ = hx + 0.12 * r * f
    ell(c, mx_, hy + 0.3 * r, 0.22 * r, 0.06 * r, rgb("#2A1E18")[:3] + (0.75,))
    # cheveux / calotte
    if tenue == "qamis":
        c.move_to(hx - r * 0.98, hy - 0.25 * r); c.curve_to(hx - r * 0.95, hy - 1.2 * r, hx + r * 0.95, hy - 1.2 * r, hx + r * 0.98, hy - 0.25 * r)
        c.close_path(); c.set_source_rgba(*WHITE); c.fill_preserve(); c.set_source_rgba(*ink); c.set_line_width(4); c.stroke()
    else:
        c.move_to(hx - r * 1.0, hy - 0.05 * r); c.curve_to(hx - r * 1.1, hy - 1.25 * r, hx + r * 1.05, hy - 1.3 * r, hx + r * 1.0, hy - 0.2 * r)
        c.curve_to(hx + 0.7 * r, hy - 0.6 * r, hx + 0.2 * r, hy - 0.55 * r, hx - 0.1 * r, hy - 0.68 * r)
        c.curve_to(hx - 0.4 * r, hy - 0.5 * r, hx - 0.75 * r, hy - 0.45 * r, hx - r * 1.0, hy - 0.05 * r)
        c.set_source_rgba(*rgb("#1A1410")); c.fill()
    eyes(c, hx, hy, r, f, mood, col_white=WHITE, col_pupil=rgb("#2A1C14"), big=0.95, brow=rgb("#1A1410"))
    mouth(c, hx, hy + 0.04 * r, r, f, mood, col=rgb("#5A2E24"))

#!/usr/bin/env python3
"""VEXO Flag Quiz : « Guess the Country on the Map ». Carte du monde en perspective (cv2) + VEXO, avion et balles 3D (sprites.py).
Geographie et camera reprises du World Map Engine (Natural Earth, domaine public ; zoom van Wijk). Habillage : ciel de Ballia.
  python3 carte.py stills 0 3 8.5   -> out/planche.jpg      python3 carte.py video   python3 carte.py part k n"""
import json, math, os, subprocess, sys
import cairocffi as cairo
import cv2
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, "out")
sys.path.insert(0, os.path.dirname(os.path.dirname(ICI)))
W, H, FPS = 1920, 1080, 30
FONT = "Archivo Black"
hx = lambda s: tuple(int(s[i:i + 2], 16) / 255 for i in (1, 3, 5))
NUIT, VIOLET, TURQ, JAUNE, BLANC, ROSE = map(hx, ("#1B0F4A", "#7B3DFF", "#2BF0E4", "#FFE14A", "#FFFFFF", "#FF6FB5"))
bgr = lambda c: tuple(int(round(v * 255)) for v in c[::-1])
TERRE, COTE, TRANCHE, BORD = bgr(hx("#7A48F2")), bgr(hx("#8FF6F2")), bgr(hx("#3A1F9E")), bgr(hx("#3DF0EA"))
LEVE, LEVE_T = bgr(hx("#9A66FF")), bgr(hx("#4A22C4"))
# frontieres contestees (Crimee, Kosovo, Sahara occidental, Cachemire...) : pas de trait dessine pour ces pays
SANS_TRAIT = {"RUS", "UKR", "SRB", "KOS", "ISR", "PSX", "MAR", "SAH", "IND", "PAK", "CHN", "TWN", "KAS", "SYR", "CYP", "CYN", "GEO"}

clamp = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
seg = lambda t, a, b: clamp((t - a) / (b - a))
lerp = lambda a, b, u: a + (b - a) * u
io_ = lambda u: 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
out3 = lambda u: 1 - (1 - clamp(u)) ** 3
def back(u, s=1.9):
    u = clamp(u) - 1
    return max(0.001, 1 + (s + 1) * u ** 3 + s * u ** 2)


def ne_xy(lon, lat):
    l, p = np.radians(lon), np.radians(lat); p2 = p * p; p4 = p2 * p2
    return (l * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))),
            p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4))))


class Monde:
    def __init__(self):
        d = json.load(open(os.path.join(ICI, "cartes", "ne_50m_admin_0_countries.geojson")))
        self.c, ll, n = {}, [], 0
        for f in d["features"]:
            iso = f["properties"]["ADM0_A3"]
            if iso == "ATA":
                continue
            g = f["geometry"]; ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            ann, best = [], (0, None)
            for poly in ps:
                for k, r in enumerate(poly):
                    a = np.asarray(r, float)[:, :2]; ll.append(a); ann.append((n, n + len(a))); n += len(a)
                    if k == 0:
                        x, y = ne_xy(a[:, 0], a[:, 1]); s = abs(np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])) / 2
                        if s > best[0]:
                            cr = x[:-1] * y[1:] - x[1:] * y[:-1]; A = cr.sum() / 2
                            best = (s, (x.min(), y.min(), x.max(), y.max()), (((x[:-1] + x[1:]) * cr).sum() / 6 / A, ((y[:-1] + y[1:]) * cr).sum() / 6 / A))
            self.c[iso] = dict(ann=ann, box=best[1], cen=best[2], a=ann[0][0], b=ann[-1][1])
        self.ll = np.vstack(ll); x, y = ne_xy(self.ll[:, 0], self.ll[:, 1]); self.xy = np.column_stack([x, y])
        for c in self.c.values():
            p = self.xy[c["a"]:c["b"]]; c["bb"] = (p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max())


M = Monde()
CX, CY, D = 1080, 455, 2300.0  # centre du cadrage a l'ecran, distance de la camera


class Vue:
    def __init__(s, x, y, z, tilt=0.62): s.x, s.y, s.z, s.tilt = x, y, z, tilt
    def proj(s, P, h=0.0):
        X, Y = (P[..., 0] - s.x) * s.z, (P[..., 1] - s.y) * s.z
        sn, cs = math.sin(s.tilt), math.cos(s.tilt)
        k = D / np.maximum(D + Y * sn - h * cs, D * 0.3)
        return np.stack([CX + X * k, CY - (Y * cs + h * sn) * k], -1)


def cadre(iso, w=880, h=520):
    b = M.c[iso]["box"]
    z = min(w / (b[2] - b[0]), h / ((b[3] - b[1]) * math.cos(0.62)))
    return Vue((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, z)


def zoomer(a, b, t, rho=1.15):
    """van Wijk et Nuij : deplacement et zoom fluides."""
    w0, w1 = W / a.z, W / b.z; dx, dy = b.x - a.x, b.y - a.y; d1 = math.hypot(dx, dy); tilt = lerp(a.tilt, b.tilt, t)
    if d1 < 1e-6:
        return Vue(a.x, a.y, W / (w0 * (w1 / w0) ** t), tilt)
    r2, r4 = rho ** 2, rho ** 4
    b0 = (w1 * w1 - w0 * w0 + r4 * d1 * d1) / (2 * w0 * r2 * d1); b1 = (w1 * w1 - w0 * w0 - r4 * d1 * d1) / (2 * w1 * r2 * d1)
    q0, q1 = math.log(math.sqrt(b0 * b0 + 1) - b0), math.log(math.sqrt(b1 * b1 + 1) - b1)
    S = (q1 - q0) / rho; s = t * S; c0 = math.cosh(q0)
    u = w0 / (r2 * d1) * (c0 * math.tanh(rho * s + q0) - math.sinh(q0)); w = w0 * c0 / math.cosh(rho * s + q0)
    return Vue(a.x + u * dx, a.y + u * dy, W / w, tilt)


# ------------------------------------------------------------------ episode (prototype)
MONDE_V = Vue(0.05, 0.12, 330, 0.0)
MANCHES = [  # t0 = debut de manche, tc = depart du chrono (5 s), tr = revelation (None = jamais), tb = transformation en balle, tf = depart
    dict(iso="USA", code="us", nom="UNITED STATES", ch=[("ca", "CANADA"), ("us", "UNITED STATES"), ("mx", "MEXICO")], niv=(1, "EASY"), t0=-1.0, tc=0.4, tr=6.35, tb=8.15, tf=10.3),
    dict(iso="BRA", code="br", nom="BRAZIL", ch=[("br", "BRAZIL"), ("co", "COLOMBIA"), ("ar", "ARGENTINA")], niv=(1, "EASY"), t0=13.5, tc=14.3, tr=19.45, tb=21.0, tf=22.6),
    dict(iso="BFA", code="bf", nom="?", ch=[("gh", "GHANA"), ("ml", "MALI"), ("bf", "BURKINA FASO")], niv=(4, "IMPOSSIBLE"), t0=27.6, tc=28.4, tr=None, tb=None, tf=99),
]
FIN = 41.2
VOIX = [(0.12, 1), (3.15, 2), (5.45, 3), (8.35, 4), (9.65, 5), (13.9, 6), (17.25, 7), (21.2, 8), (22.5, 9), (28.0, 10), (33.6, 11), (37.4, 12)]
VUES = {m["iso"]: cadre(m["iso"]) for m in MANCHES}
VUES["BFA"] = cadre("BFA", 760, 400)
Z1, Z2, Z3, Z4, Z5 = 22.6, 23.8, 24.7, 26.0, 26.7   # dezoom, plie en globe, tourne, deplie, plonge
Z6 = 27.8


def camera(t):
    """(vue plate, pli 0..1, lon0 du globe)"""
    lon = lerp(-55, -2 , io_(seg(t, Z2 - 0.4, Z4 + 0.3))) if t > Z2 - 1 else -55
    if t < 10.4: v = VUES["USA"]; v = Vue(v.x, v.y, v.z * (1 + 0.012 * t), v.tilt)
    elif t < 13.7: a = VUES["USA"]; v = zoomer(Vue(a.x, a.y, a.z * 1.125, a.tilt), VUES["BRA"], io_(seg(t, 10.4, 13.7)))
    elif t < Z1: v = VUES["BRA"]; v = Vue(v.x, v.y, v.z * (1 + 0.008 * (t - 13.7)), v.tilt)
    elif t < Z2: a = VUES["BRA"]; v = zoomer(Vue(a.x, a.y, a.z * 1.071, a.tilt), MONDE_V, io_(seg(t, Z1, Z2)))
    elif t < Z5: v = MONDE_V
    else:
        v = zoomer(MONDE_V, VUES["BFA"], io_(seg(t, Z5, Z6)))
        if t > Z6: v = Vue(v.x, v.y, v.z * (1 + 0.006 * (t - Z6)), v.tilt)
    pli = io_(seg(t, Z2, Z3)) if t < (Z3 + Z4) / 2 else 1 - io_(seg(t, Z4, Z5))
    return v, pli, lon


# ------------------------------------------------------------------ fond
def degrade(cols):
    y = np.linspace(0, 1, H); g = np.stack([np.interp(y, [c[0] for c in cols], [hx(c[1])[2 - k] * 255 for c in cols]) for k in range(3)], -1)
    return cv2.merge([np.repeat(g[:, k:k + 1], W, 1).astype(np.uint8) for k in range(3)] + [np.full((H, W), 255, np.uint8)])


OCEAN = degrade([(0, "#8DF3F7"), (0.3, "#3ADDEE"), (1, "#0C9FE0")])
CIEL = degrade([(0, "#0AA6E8"), (0.45, "#22D3EE"), (0.8, "#8DF3F7"), (1, "#E4FEFF")])
RNG = np.random.default_rng(4)
VAGUES = np.column_stack([RNG.uniform(-2.7, 2.7, 9000), RNG.uniform(-1.3, 1.3, 9000)])


def fixe(P): return np.round(np.clip(P, -30000, 30000) * 16).astype(np.int32)


def remplir(img, polys, col): cv2.fillPoly(img, polys, (*col, 255), cv2.LINE_AA, 4)


def dessine_carte(t, v, pli, lon0, sel):
    """Tout le monde. sel = (iso, hauteur, echelle, revele 0..1, code drapeau, secousse) pays souleve."""
    img = (OCEAN.copy() if pli <= 0 else cv2.addWeighted(CIEL, pli, OCEAN, 1 - pli, 0)); img[..., 3] = 255
    ep = clamp(v.z / 330, 0.6, 1.0)
    if pli <= 0:
        x0, y0 = v.x - 1700 / v.z, v.y - 1000 / v.z
        q = VAGUES if v.z < 700 else np.column_stack([x0 + (VAGUES[:260, 0] / 5.4 + 0.5) * 3400 / v.z, y0 + (VAGUES[:260, 1] / 2.6 + 0.5) * 2400 / v.z])
        q = q[:: (1 if v.z >= 700 else 16)]
        S = v.proj(q)
        for i, (x, y) in enumerate(S):
            if 0 < x < W and 0 < y < H:
                l = 13 + 7 * math.sin(i * 1.7 + t * 1.6); cv2.line(img, (int(x - l), int(y)), (int(x + l), int(y)), bgr(hx("#C9FBFF")) + (255,), 3, cv2.LINE_AA)
        P = v.proj(M.xy)
        vis = lambda c: True
    else:
        P = v.proj(M.xy); R = 335.0; gx, gy = 960, 500
        l, p = np.radians(M.ll[:, 0] - lon0), np.radians(M.ll[:, 1]); p0 = math.radians(14)
        cc = math.sin(p0) * np.sin(p) + math.cos(p0) * np.cos(p) * np.cos(l)
        x = np.cos(p) * np.sin(l); y = math.cos(p0) * np.sin(p) - math.sin(p0) * np.cos(p) * np.cos(l)
        dos = cc < 0; n = np.sqrt(x * x + y * y) + 1e-9; x = np.where(dos, x / n, x); y = np.where(dos, y / n, y)
        P = np.column_stack([gx + R * x, gy - R * y]) * pli + P * (1 - pli)
        Rg = int(R * (1 + 2.4 * (1 - pli)))
        if pli > 0.02:
            cal = img.copy(); cv2.circle(cal, (gx, gy), int(Rg * 1.09), bgr(hx("#D9FFFF")) + (255,), -1, cv2.LINE_AA); cv2.circle(cal, (gx, gy), Rg, bgr(hx("#18BEEA")) + (255,), -1, cv2.LINE_AA)
            cv2.addWeighted(cal, clamp(pli * 1.4), img, 1 - clamp(pli * 1.4), 0, img)
    F = fixe(P); lst = []
    for iso, c in M.c.items():
        p = P[c["a"]:c["b"]]; mn, mx = p.min(0), p.max(0)
        if mx[0] < -60 or mn[0] > W + 60 or mx[1] < -60 or mn[1] > H + 60 or (mx - mn).max() < 0.8:
            continue
        if pli > 0.3 and cc[c["a"]:c["b"]].max() < 0:
            continue
        an = c["ann"] if pli > 0 else [(a, b) for a, b in c["ann"] if (P[a:b].max(0) - P[a:b].min(0)).max() > 15]  # les ilots minuscules font des taches
        if an: lst.append((iso, [F[a:b] for a, b in an]))
    e = int((16 if pli <= 0 else 7) * 16 * ep)
    dec = np.array([0, e], np.int32)
    lw = 9 if v.z > 700 and pli <= 0 else 4
    for iso, ps in lst: cv2.polylines(img, [q + dec for q in ps], True, COTE + (255,), lw * 2, cv2.LINE_AA, 4)
    for iso, ps in lst: remplir(img, [q + dec for q in ps], TRANCHE)
    if pli <= 0:
        for k in (0.66, 0.33):
            for iso, ps in lst: remplir(img, [q + (dec * k).astype(np.int32) for q in ps], TRANCHE)
    for iso, ps in lst: cv2.polylines(img, ps, True, BORD + (255,), max(2, lw - 2), cv2.LINE_AA, 4)
    for iso, ps in lst: remplir(img, ps, TERRE)
    fr = bgr(hx("#A98BFF")) + (255,)
    for iso, ps in lst:
        if iso not in SANS_TRAIT: cv2.polylines(img, ps, True, fr, 2, cv2.LINE_AA, 4)
    if sel and pli <= 0: dessine_leve(img, v, *sel)
    return img


DRAPS = {}
def drap(code):
    if code not in DRAPS:
        import cairosvg
        b = cairosvg.svg2png(url=os.path.join(ICI, "..", "vexo3d", "node_modules", "flag-icons", "flags", "4x3", code + ".svg"), output_width=1200, output_height=900)
        DRAPS[code] = cv2.cvtColor(cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2BGRA)
    return DRAPS[code]


def dessine_leve(img, v, iso, h, ech, rev, code, sec):
    c = M.c[iso]; cen = np.array(c["cen"]); P = (M.xy[c["a"]:c["b"]] - cen) * ech + cen
    P = P + np.array([sec / v.z, 0]); A = c["a"]; B = c["box"]; mx, my = 0.12 * (B[2] - B[0]), 0.12 * (B[3] - B[1])
    # seulement le bloc principal et ses iles proches (pas l'Alaska, la Guyane...)
    an = [(a, b) for a, b in c["ann"] if M.xy[a:b, 0].mean() > B[0] - mx and M.xy[a:b, 0].mean() < B[2] + mx and M.xy[a:b, 1].mean() > B[1] - my and M.xy[a:b, 1].mean() < B[3] + my]
    polys = lambda S: [S[a - A:b - A] for a, b in an]
    if ech < 0.03: return
    om = polys(fixe(v.proj(P) + np.array([26, 40]) * (h / 70)))
    cal = img.copy(); cv2.fillPoly(cal, om, bgr(NUIT) + (255,), cv2.LINE_AA, 4); cv2.addWeighted(cal, 0.42, img, 0.58, 0, img)
    n = max(2, int(h / 5))
    for k in range(n): remplir(img, polys(fixe(v.proj(P, h * k / n))), LEVE_T)
    T = v.proj(P, h); F = polys(fixe(T))
    cv2.polylines(img, F, True, bgr(BLANC) + (255,), 13, cv2.LINE_AA, 4)
    cv2.polylines(img, F, True, BORD + (255,), 8, cv2.LINE_AA, 4)
    remplir(img, F, LEVE)
    if rev > 0:
        b = c["box"]; q = (np.array([[b[0], b[3]], [b[2], b[3]], [b[2], b[1]], [b[0], b[1]]]) - cen) * ech + cen
        q = v.proj(q, h).astype(np.float32); f = drap(code); fh, fw = f.shape[:2]
        Mt = cv2.getPerspectiveTransform(np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]]), q)
        im = cv2.warpPerspective(f, Mt, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, F, 255, cv2.LINE_AA, 4)
        if rev < 1:
            r = np.zeros((H, W), np.uint8); o = v.proj(cen[None], h)[0]; cv2.circle(r, (int(o[0]), int(o[1])), int(rev * 760), 255, -1, cv2.LINE_AA); m = cv2.min(m, r)
        x, y, w, hh = cv2.boundingRect(m)
        if w:
            s = np.s_[y:y + hh, x:x + w]; mm = cv2.merge([m[s]] * 4).astype(np.uint16)
            img[s] = ((im[s] * mm + img[s] * (255 - mm)) // 255).astype(np.uint8)
        cv2.polylines(img, F, True, bgr(BLANC) + (255,), 4, cv2.LINE_AA, 4)


# ------------------------------------------------------------------ cairo : textes, sprites
SPR = {}
def spr(n, taille=700):
    if n not in SPR:
        a = cv2.imread(os.path.join(ICI, "sprites", n + ".png"), cv2.IMREAD_UNCHANGED); a = cv2.resize(a, (taille, taille), interpolation=cv2.INTER_AREA)
        al = a[..., 3:4].astype(np.uint16); a = np.dstack([(a[..., :3] * al // 255).astype(np.uint8), a[..., 3]])
        SPR[n] = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, taille, taille, taille * 4)
    return SPR[n]


def pose(ctx, n, x, y, larg, rot=0.0, sx=1.0, sy=1.0, al=1.0):
    s = spr(n); k = larg / 700
    if k * min(sx, sy) < 0.002: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k * sx, k * sy); ctx.set_source_surface(s, -350, -350); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(al); ctx.restore()


def mesure(ctx, s, px): ctx.select_font_face(FONT); ctx.set_font_size(px); return ctx.text_extents(s)[4]


def txt(ctx, mots, x, y, px, al=1.0, sc=1.0, tr=None):
    """mots = [(texte, couleur), ...] centre en x,y, contour violet nuit."""
    if isinstance(mots, str): mots = [(mots, BLANC)]
    tot = sum(mesure(ctx, m, px) for m, _ in mots); tr = px * 0.2 if tr is None else tr
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for passe in (0, 1, 2):
        cx = -tot / 2
        for m, col in mots:
            ctx.move_to(cx, px * 0.35 + (px * 0.09 if passe == 0 else 0)); ctx.text_path(m); cx += mesure(ctx, m, px)
            if passe < 2: ctx.set_source_rgba(*NUIT, al); ctx.set_line_width(tr * 2); ctx.stroke()
            else: ctx.set_source_rgba(*col, al); ctx.fill()
    ctx.restore(); return tot


def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2); ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()


def puce(ctx, s, x, y, px, fond, col=NUIT, al=1.0, sc=1.0, pad=30):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); w = mesure(ctx, s, px) + 2 * pad; h = px * 1.6
    rr(ctx, -w / 2, -h / 2 + 7, w, h, h / 2); ctx.set_source_rgba(*NUIT, al); ctx.set_line_width(12); ctx.stroke_preserve(); ctx.fill()
    rr(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.set_source_rgba(*NUIT, al); ctx.set_line_width(12); ctx.stroke_preserve(); ctx.set_source_rgba(*fond, al); ctx.fill()
    ctx.move_to(-w / 2 + pad, px * 0.35); ctx.text_path(s); ctx.set_source_rgba(*col, al); ctx.fill(); ctx.restore(); return w


def chrono(ctx, reste, x=1770, y=150, sc=1.0):
    ctx.save(); ctx.translate(x, y); n = max(1, math.ceil(reste - 1e-6)); b = 1 + 0.10 * max(0, 1 - ((n - reste) / 0.25)) if reste < 5 else 1; ctx.scale(sc * b, sc * b)
    ctx.arc(0, 6, 104, 0, 7); ctx.set_source_rgb(*NUIT); ctx.fill(); ctx.arc(0, 0, 96, 0, 7); ctx.set_source_rgb(*BLANC); ctx.fill()
    ctx.set_line_width(17); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.arc(0, 0, 85, -math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(reste / 5) + 0.001); ctx.set_source_rgb(*TURQ); ctx.stroke()
    ctx.arc(0, 0, 73, 0, 7); ctx.set_source_rgb(*VIOLET); ctx.fill(); ctx.restore(); txt(ctx, str(n), x, y, 92 , sc=sc * b, tr=9)


def visage(ctx, x, y, s, u, t):
    """Yeux facon countryball + sourire, sur le pays revele."""
    k = max(0.01, back(u) * s); cl = 0.12 if (t * 1.0) % 2.3 < 0.1 else 1
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    for sx in (-1, 1):
        for rx, ry, c in ((0.36, 0.45, NUIT), (0.30, 0.39, BLANC)):
            ctx.save(); ctx.translate(sx * 0.42, 0); ctx.scale(rx, ry * cl); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); ctx.set_source_rgb(*c); ctx.fill()
        if cl == 1:
            ctx.save(); ctx.translate(sx * 0.42 - sx * 0.05, 0.04); ctx.scale(0.15, 0.19); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); ctx.set_source_rgb(0.03, 0.03, 0.07); ctx.fill()
            ctx.arc(sx * 0.42 - sx * 0.05 + 0.05, -0.05, 0.05, 0, 7); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.arc(0, 0.45, 0.26, 0.12 * math.pi, 0.88 * math.pi); ctx.close_path(); ctx.set_source_rgb(*NUIT); ctx.set_line_width(0.12); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve(); ctx.set_source_rgb(*ROSE); ctx.fill()
    ctx.restore()


CONF = [(RNG.uniform(-1, 1), RNG.uniform(-1.5, -0.4), RNG.uniform(0, 6), RNG.uniform(4, 9), k % 5, RNG.uniform(14, 28)) for k in range(80)]
def confettis(ctx, x, y, u):
    if not 0 < u < 2: return
    for vx, vy, r, w, c, s in CONF:
        ctx.save(); ctx.translate(x + vx * 760 * (1 - math.exp(-2.2 * u)), y + vy * 560 * u + 620 * u * u); ctx.rotate(r + w * u); ctx.scale(1, abs(math.cos(w * u)) * 0.8 + 0.2)
        ctx.rectangle(-s / 2, -s / 2, s, s); ctx.set_source_rgba(*(TURQ, JAUNE, ROSE, BLANC, VIOLET)[c], clamp(1.8 - u)); ctx.fill(); ctx.restore()


def bulle(ctx, s, x, y, px, u):
    if u <= 0: return
    k = back(u); ctx.save(); ctx.translate(x, y); ctx.scale(k, k); w = mesure(ctx, s, px) + 80; h = px * 1.9
    for passe in (0, 1):
        rr(ctx, 0, -h, w, h, 44); ctx.move_to(46, -14); ctx.line_to(-34, 40); ctx.line_to(120, -14); ctx.close_path()
        if passe == 0: ctx.set_source_rgb(*NUIT); ctx.set_line_width(18); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        else: ctx.set_source_rgb(*BLANC); ctx.fill()
    ctx.move_to(40, -h / 2 + px * 0.35); ctx.text_path(s); ctx.set_source_rgb(*VIOLET); ctx.fill(); ctx.restore()


def abonne(ctx, x, y, t, t0, sc=1.0):
    u = t - t0
    if u < 0: return
    k = back(clamp(u / 0.35)) * sc * (1 + 0.04 * math.sin(u * 9)) * (0.9 if 0.75 < u < 0.9 else 1)
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); w, h = 760, 164
    rr(ctx, -w / 2, -h / 2 + 14, w, h, 82); ctx.set_source_rgb(*NUIT); ctx.set_line_width(20); ctx.stroke_preserve(); ctx.fill()
    rr(ctx, -w / 2, -h / 2, w, h, 82); ctx.stroke_preserve(); ctx.set_source_rgb(*JAUNE); ctx.fill()
    rr(ctx, -w / 2 + 40, -h / 2 + 14, w - 80, 34, 17); ctx.set_source_rgba(1, 1, 1, 0.45); ctx.fill()
    ctx.select_font_face(FONT); ctx.set_font_size(96); a = ctx.text_extents("SUBSCRIBE")[4]; ctx.move_to(-a / 2, 34); ctx.text_path("SUBSCRIBE"); ctx.set_source_rgb(*NUIT); ctx.fill(); ctx.restore()


RANG = [700, 1080, 1460]; YB = 868
def socle(ctx, x, y, sc):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    for dy, c, r in ((34, NUIT, 134), (22, hx("#4A22C4"), 126), (0, hx("#9A66FF"), 126)):
        ctx.save(); ctx.translate(0, dy); ctx.scale(1, 0.30); ctx.arc(0, 0, r, 0, 7); ctx.restore(); ctx.set_source_rgb(*c); ctx.fill()
    ctx.save(); ctx.scale(1, 0.30); ctx.arc(0, 0, 118, 0, 7); ctx.restore(); ctx.set_source_rgb(*TURQ); ctx.set_line_width(7); ctx.stroke(); ctx.restore()


def balles(ctx, t, m, cible):
    """3 balles reponses. A la revelation, la bonne saute dans le pays, les autres tombent."""
    premier = m["t0"] < 0; sortie = m["tf"]
    for k, (code, nom) in enumerate(m["ch"]):
        u = 1.0 if premier else clamp((t - m["t0"] - 0.35 - 0.12 * k) / 0.45)
        if u <= 0: continue
        x, sc = RANG[k], back(u); bon = code == m["code"] and m["tr"]
        y, r, hu, rot = YB - 78 + (1 - out3(u)) * -200, 1.0, "normal", 0.05 * math.sin(t * 2.2 + k)
        att = t - (m["tr"] - 0.45) if m["tr"] else -1
        if att > 0:
            q = clamp(att / 0.45)
            if bon:
                if q >= 1: continue
                x, y = lerp(x, cible[0], io_(q)), lerp(y, cible[1], q) - 170 * math.sin(math.pi * q); r = 1 - 0.35 * q; rot = 7 * q
            else:
                w = max(0, att - 0.45 - 0.1 * k); hu = "peur"; y += 1500 * w * w; rot = 4 * w * (1 if k else -1)
                if y > H + 200: continue
        socle_y = YB + (1500 * max(0, att - 0.5) ** 2 if att > 0 else 0)
        if socle_y < H + 100:
            socle(ctx, RANG[k], socle_y, sc)
        saut = 10 * abs(math.sin(t * 3.1 + k * 0.9)) if att <= 0 else 0
        pose(ctx, f"balle_{code}_{hu}", x, y - saut, 216 * sc * r, rot)
        if att <= 0: puce(ctx, nom, RANG[k], YB + 98, 38, BLANC, sc=sc, pad=26)


HOLD = (300, 505)
def vexo(ctx, t):
    """Position, pose et inclinaison de l'avion."""
    x, y = HOLD; rot, sx, larg = -0.03 + 0.03 * math.sin(t * 1.9), 1, 640
    p = "pilote"
    for a, b, q in ((3.1, 5.4, "cherche"), (5.4, 6.4, "wow"), (6.4, 10.2, "joie"), (10.2, 13.6, "clin"), (14.0, 16.2, "pilote"), (16.2, 19.3, "cherche"), (19.3, 22.4, "joie"), (22.4, 25, "wow"), (28, 30.2, "pilote"), (30.2, 33.5, "cherche"), (33.5, 37.2, "clin"), (37.2, 99, "joie")):
        if a <= t < b: p = q
    vol = 0
    for a, b in ((10.4, 13.7), (Z1, Z6)):
        u = seg(t, a, b); vol = max(vol, math.sin(math.pi * u) if 0 < u < 1 else 0)
    if 10.4 < t < 13.7: u = seg(t, 10.4, 13.7); x += 640 * math.sin(math.pi * u); y -= 120 * math.sin(math.pi * u); rot += 0.20 * math.sin(2 * math.pi * u)
    if Z1 < t < Z6:  # tourne autour du globe
        g = seg(t, Z1, Z6); x += 60 * math.sin(math.pi * g); y -= 90 * math.sin(math.pi * g); larg = lerp(640, 430, math.sin(math.pi * g))
    y += 11 * math.sin(t * 2.4)
    if vol > 0.15:
        for k in range(5):
            f = (t * 2.2 + k / 5) % 1; ctx.arc(x - larg * 0.36 - f * 210 * vol, y + larg * 0.02 + 14 * math.sin(k * 2 + t), (26 - 15 * f) * vol, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.8 * (1 - f)); ctx.fill()
    pose(ctx, f"vexo_{p}_{int(t * FPS) % 3}", x, y, larg, rot, sx)
    return x, y


NUAGES = [(180, 90, 0.9, 330, 9), (1500, 250, 0.7, 300, 7), (900, 40, 0.5, 240, 5), (1860, 700, 1.0, 420, 11), (60, 930, 1.0, 430, 10)]
BLOCS = [("turq", 1580, 420, 74, 0.0), ("jaune", 1800, 560, 88, 1.3), ("rose", 1690, 700, 60, 2.2), ("blanc", 70, 250, 62, 3.1), ("jaune", 520, 210, 50, 4.0)]
def decor(ctx, t, v, pli):
    mx, my = v.x * 380, v.y * 380
    if pli > 0.6:  # reflet du globe
        g = cairo.RadialGradient(850, 370, 5, 850, 370, 230); al = (pli - 0.6) / 0.4
        g.add_color_stop_rgba(0, 1, 1, 1, 0.42 * al); g.add_color_stop_rgba(1, 1, 1, 1, 0); ctx.set_source(g); ctx.arc(850, 370, 230, 0, 7); ctx.fill()
    for n, x, y, s, ph in BLOCS:
        pose(ctx, "bloc_" + n, (x - mx * 0.7 + 300) % (W + 600) - 300, y + 14 * math.sin(t * 1.3 + ph), s * 2.1, 0.25 * math.sin(t * 0.7 + ph))
    for x, y, d, s, vt in NUAGES:
        pose(ctx, "nuage", (x - mx * d + vt * t + 400) % (W + 800) - 400, y + my * d * 0.3, s * 1.45, al=0.93)


def image(t):
    v, pli, lon = camera(t); man = None
    for m in MANCHES:
        if m["t0"] <= t < m["tf"] + 0.4: man = m
    sel, cible = None, (CX, CY)
    if man:
        u = 1.0 if man["t0"] < 0 else back(clamp((t - man["t0"]) / 0.5), 2.2); h = 62 * u + 6 * math.sin(t * 2.6)
        tr, tb = man["tr"], man["tb"]; rev = clamp((t - tr) / 0.55) if tr else 0; ech = 1.0; sec = 0
        fc = man["tc"] + 5
        if tr is None and t > fc: sec = 0
        elif fc < t < (tr or 0): sec = 7 * math.sin(t * 55)
        if tr and 0 < t - tr < 0.3: ech = 1 + 0.07 * math.sin(math.pi * (t - tr) / 0.3)
        if tb: ech *= 1 - io_(clamp((t - tb) / 0.35))
        cible = v.proj(np.array(M.c[man["iso"]]["cen"])[None], h)[0]
        if h > 1 and ech > 0.02: sel = (man["iso"], max(h, 1), ech, out3(rev), man["code"], sec)
    img = np.ascontiguousarray(dessine_carte(t, v, pli, lon, sel))
    surf = cairo.ImageSurface.create_for_data(memoryview(img).cast("B"), cairo.FORMAT_ARGB32, W, H, W * 4); ctx = cairo.Context(surf)
    decor(ctx, t, v, pli)
    if man:
        tr, tb, tc = man["tr"], man["tb"], man["tc"]
        balles(ctx, t, man, cible)
        if tr and tr + 0.45 < t < tb + 0.2:
            visage(ctx, cible[0], cible[1], 128 * (1 - clamp((t - tb) / 0.2)), clamp((t - tr - 0.45) / 0.3), t)
        if tb and tb + 0.1 < t < man["tf"] + 0.4:  # le pays est devenu une balle
            w = t - tb - 0.1; g = back(clamp(w / 0.35)); s = 0 if w < 0.35 else abs(math.sin((w - 0.35) * 5.2)); ec = 0.10 * max(0, 1 - s * 5) if w > 0.35 else 0
            f = clamp((t - man["tf"]) / 0.35)
            pose(ctx, f"balle_{man['code']}_normal", cible[0], cible[1] + 40 - 110 * s - 900 * f * f, 380 * g, (1 - clamp(w / 0.35)) * 5, 1 + ec, 1 - ec)
        if tr: confettis(ctx, cible[0], cible[1] - 40, t - tr)
    vexo(ctx, t)
    if man:
        n, lab = man["niv"]; al = 1.0
        a = puce(ctx, f"LEVEL {n}", 150, 92, 38, VIOLET, BLANC, pad=24); w2 = mesure(ctx, lab, 38) + 48; puce(ctx, lab, 150 + a / 2 + 18 + w2 / 2, 92, 38, JAUNE if n == 4 else TURQ, pad=24)
        if tr and t > tr:
            txt(ctx, [(man["nom"] + "!", JAUNE)], 1090, 98, min(100, 100 * 860 / mesure(ctx, man["nom"] + "!", 100)), sc=back(clamp((t - tr) / 0.3)))
            if t > tr + 0.5: puce(ctx, "+1 IF YOU GOT IT!", 1080, 950, 58, TURQ, sc=back(clamp((t - tr - 0.5) / 0.3)), pad=24)
        elif tr is None and t > tc + 5:
            pass
        else:
            txt(ctx, [("WHICH ", BLANC), ("COUNTRY", JAUNE), (" IS THIS?", BLANC)] if man["tr"] else [("DO YOU ", BLANC), ("KNOW", JAUNE), (" IT?", BLANC)], 1130, 92, 66, sc=1 if man["t0"] < 0 else back(clamp((t - man["t0"]) / 0.35)))
            if t < tc + 5 + 0.05: chrono(ctx, clamp(5 - (t - tc), 0.001, 5), sc=1 if man["t0"] < 0 else back(clamp((t - man["t0"] - 0.2) / 0.3)))
        if tb and tb + 0.25 < t < man["tf"]: bulle(ctx, "THAT'S ME!", cible[0] + 215, cible[1] - 20, 62, clamp((t - tb - 0.25) / 0.25))
        if tr is None and t > tc + 5:
            w = t - tc - 5; txt(ctx, [("?", JAUNE)], cible[0], cible[1], 300, sc=back(clamp(w / 0.35)) * (1 + 0.05 * math.sin(t * 6)), tr=26)
            txt(ctx, [("COMMENT ", BLANC), ("YOUR ANSWER!", JAUNE)], 1180, 98, 74, sc=back(clamp(w / 0.35)))
    if 10.9 < t < 13.75: abonne(ctx, 960, 905 + 320 * io_(seg(t, 13.35, 13.75)), t, 10.9)
    if t > 37.4: abonne(ctx, 318, 900, t, 37.4, 0.68)
    if 24.75 < t < 26.6:
        k = back(clamp((t - 24.75) / 0.35)) * (1 - io_(seg(t, 26.3, 26.6))) + 0.001
        txt(ctx, [("LEVEL 4 ", BLANC), ("IMPOSSIBLE", JAUNE)], 960, 965, 118, sc=k)
    if t > FIN - 0.3 and not image.boucle:  # fondu vers la premiere image
        image.boucle = True; b = image(0.0); image.boucle = False; surf.flush(); return cv2.addWeighted(b, seg(t, FIN - 0.3, FIN), img, 1 - seg(t, FIN - 0.3, FIN), 0)
    surf.flush(); return img
image.boucle = False


def son(path):
    from core.audio import sons
    m = sons.Mixeur(FIN, "ballia"); m.musique(gain=0.30); ev = m.evenement
    for r in MANCHES:
        if r["t0"] > 0: ev(r["t0"], "apparition"); [ev(r["t0"] + 0.35 + 0.12 * k, "apparition", 0.8) for k in range(3)]
        for k in range(5): ev(r["tc"] + k, "tic_final" if k == 4 else "tic", 0.8)
        if r["tr"]: ev(r["tr"] - 0.45, "transition", 0.5); ev(r["tr"], "bonne_reponse"); ev(r["tb"], "apparition"); ev(r["tb"] + 0.5, "apparition", 0.6)
        else: ev(r["tc"] + 5, "suspense", 0.7)
    for t in (10.4, Z1, Z4): ev(t, "transition")
    ev(10.9, "cta"); ev(37.4, "cta"); ev(24.75, "niveau_suivant")
    haut = os.path.join(OUT, "moi_{}.wav")
    for n in (4, 8):  # la balle parle avec une petite voix (hauteur montee en code, 0 credit)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ICI, "voix", "proto", f"{n:02d}.mp3"), "-af", "aresample=44100,asetrate=44100*1.42,aresample=44100,atempo=0.86", haut.format(n)], check=True)
    for t, n in VOIX:
        f = haut.format(n) if n in (4, 8) else os.path.join(ICI, "voix", "proto", f"{n:02d}.mp3")
        d = m.parole(t, f, robot_force=0.0 if n in (4, 8) else None); print(f"{n:02d} {m.journal[-1][0]:.2f} -> {m._fin_voix:.2f}")
    m.ecrire(path)


def main():
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if a[0] == "stills":
        import time; ims = []; t0 = time.time()
        for t in a[1:]: ims.append(cv2.resize(image(float(t))[..., :3], (960, 540), interpolation=cv2.INTER_AREA))
        print(f"{(time.time() - t0) / len(ims):.2f} s par image"); n = -(-len(ims) // 2); pl = np.zeros((540 * n, 1920, 3), np.uint8)
        for i, im in enumerate(ims): pl[i // 2 * 540:i // 2 * 540 + 540, i % 2 * 960:i % 2 * 960 + 960] = im
        cv2.imwrite(os.path.join(OUT, "planche.jpg"), pl, [1, 88])
    elif a[0] == "son": son(os.path.join(OUT, "son.wav"))
    elif a[0] == "part":
        cv2.setNumThreads(1); k, n = int(a[1]), int(a[2]); N = round(FIN * FPS); A, B = N * k // n, N * (k + 1) // n
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(OUT, f"p{k}.mp4")], stdin=subprocess.PIPE)
        for i in range(A, B): p.stdin.write(cv2.cvtColor(image(i / FPS), cv2.COLOR_BGRA2RGB).tobytes())
        p.stdin.close(); p.wait()
    else:
        son(os.path.join(OUT, "son.wav")); n = os.cpu_count() or 2
        ps = [subprocess.Popen([sys.executable, __file__, "part", str(k), str(n)]) for k in range(n)]
        if any(p.wait() for p in ps): sys.exit("rendu incomplet")
        open(os.path.join(OUT, "l.txt"), "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(n)))
        f = os.path.join(OUT, "vexo_guess_country_map_prototype.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", os.path.join(OUT, "l.txt"), "-i", os.path.join(OUT, "son.wav"), "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f], check=True); print(f)


if __name__ == "__main__": main()

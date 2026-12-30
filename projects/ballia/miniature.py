#!/usr/bin/env python3
"""Vraies miniatures VEXO (0 credit) : objets 3D detoures avec contour blanc, fond en rayons, gros visages, 3 mots.
  python3 miniature.py grows01   -> out/<ep>/miniature.jpg (1080x1920)"""
import base64, functools, http.server, math, os, sys, threading
import cairocffi as cairo, cv2, numpy as np
from playwright.sync_api import sync_playwright
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); W, H = 1080, 1920
hx = lambda s: tuple(int(s[i:i + 2], 16) / 255 for i in (1, 3, 5))
NUIT, VIOLET, TURQ, JAUNE, BLANC, ROSE = map(hx, ("#1B0F4A", "#7B3DFF", "#2BF0E4", "#FFE14A", "#FFFFFF", "#FF4FA3"))
SUITE = r'''
function sc() { const s = new THREE.Scene(); s.add(new THREE.HemisphereLight(0xffffff, 0x9A7BFF, 1.9)); const a = new THREE.DirectionalLight(0xFFF6E0, 2.7); a.position.set(-5, 9, 12); s.add(a); const b = new THREE.DirectionalLight(0xFFE14A, 1.6); b.position.set(9, 5, -6); s.add(b); const c = new THREE.DirectionalLight(0x2BF0E4, 1.4); c.position.set(-9, 2, -6); s.add(c); return s; }
const kam = (f, p, v) => { const c = new THREE.PerspectiveCamera(f, 1, 0.1, 200); c.position.set(...p); c.lookAt(...v); c.updateMatrixWorld(); return c; };
const rendu = (s, c) => { renderer.setClearColor(0, 0); renderer.render(s, c); return canvas.toDataURL('image/png'); };
function yeux(g, z, o) { // gros yeux de dessin anime poses sur la face du cube
  const S = new THREE.SphereGeometry(1, 40, 30);
  for (const sx of [-1, 1]) { const e = new THREE.Group(); e.position.set(sx * 0.68, 0.1, z);
    const b = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x14102A })); b.scale.set(0.66, 0.82, 0.12); const w = new THREE.Mesh(S, toy(0xffffff, { roughness: 0.15, emissive: 0xffffff, emissiveIntensity: 0.25 })); w.scale.set(0.57, 0.73, 0.2);
    const p = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x0B0D12 })); p.scale.set(0.24, 0.3, 0.08); p.position.set(o.rx, o.ry, 0.17); const r = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0xffffff })); r.scale.set(0.085, 0.1, 0.03); r.position.set(o.rx + 0.09, o.ry + 0.12, 0.25);
    const so = new THREE.Mesh(new RoundedBoxGeometry(0.95, 0.22, 0.2, 4, 0.1), new THREE.MeshBasicMaterial({ color: 0x14102A })); so.position.set(0, 1.02, 0.12); so.rotation.z = -sx * 0.34 * (o.sc ?? 1); if ((o.sc ?? 1) < 0) so.position.y = 0.8;
    e.add(b, w, p, r, so); g.add(e); }
}
window.cube = (o) => { const s = sc(), g = new THREE.Group(); s.add(g);
  g.add(new THREE.Mesh(new RoundedBoxGeometry(3.9, 3.9, 3.9, 8, 0.36), toy(0x140B38, { roughness: 0.3 })));
  const t = new RoundedBoxGeometry(1.14, 1.14, 0.3, 6, 0.14);
  const m = [...o.c].map((c) => toy(c, { roughness: 0.2, clearcoat: 1, emissive: c, emissiveIntensity: 0.18 }));
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
    const M = (F, i, j) => (o.g ? m[o.g[F][i][j]] : m[F === 2 ? 0 : i]); const f = new THREE.Mesh(t, M(0, r, c)); f.position.set((c - 1) * 1.22, (1 - r) * 1.22, 1.93); g.add(f);
    for (const sx of [-1, 1]) { const d = new THREE.Mesh(t, M(1, r, c)); d.rotation.y = Math.PI / 2; d.position.set(sx * 1.93, (1 - r) * 1.22, (c - 1) * 1.22); g.add(d); }
    const h = new THREE.Mesh(t, M(2, r, c)); h.rotation.x = Math.PI / 2; h.position.set((c - 1) * 1.22, 1.93, (r - 1) * 1.22); g.add(h); }
  yeux(g, 2.1, { rx: o.rx ?? 0, ry: o.ry ?? 0, sc: o.sc });
  g.rotation.set(...o.rot); return rendu(s, kam(24, [0, 1.6, 17.5], [0, 0, 0])); };
window.balle = async (o) => { if (!IMG[o.code]) await loadFlag(o.code); const s = sc(), b = ball(o.code, { r: 1, seg: 96, humeur: o.humeur, regard: o.regard }); b.rotation.set(0, o.ry, o.rz ?? 0); s.add(b); return rendu(s, kam(22, [0, 0.5, 6.4], [0, 0, 0])); };
window.vex = (o) => { const s = sc(), v = vexo({ humeur: o.humeur, mainD: V(...o.d), mainG: V(...o.g), tete: o.tete }); v.children[0].visible = false; v.rotation.y = o.ry; s.add(v); return rendu(s, kam(24, [0, 2.6, 15], [0, 2.3, 0])); };
window.pret = true;
'''


def objets(demandes):
    src = open(os.path.join(ICI, "scene.js")).read().split("// ---------- decor : le ciel de Ballia")[0]
    src = src.replace("const W = 1080, H = 1920;", "const W = 1400, H = 1400;").replace("antialias: true,", "antialias: true, alpha: true,")
    pages = {"/ballia/m.html": ('<canvas id="c" width="1400" height="1400"></canvas><script type="importmap">{"imports":{"three":"/vexo3d/node_modules/three/build/three.module.js","three/addons/":"/vexo3d/node_modules/three/examples/jsm/"}}</script><script type="module" src="m.js"></script>', "text/html"), "/ballia/m.js": (src + SUITE, "text/javascript")}
    class S(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            if self.path in pages:
                b, t = pages[self.path]; b = b.encode(); self.send_response(200); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            else: super().do_GET()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(S, directory=RACINE)); threading.Thread(target=srv.serve_forever, daemon=True).start(); r = {}
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); page = nav.new_page()
        page.on("pageerror", lambda e: print("[erreur]", e)); page.goto(f"http://127.0.0.1:{srv.server_address[1]}/ballia/m.html"); page.wait_for_function("window.pret === true", timeout=60000)
        for n, (fn, o) in demandes.items(): r[n] = cv2.imdecode(np.frombuffer(base64.b64decode(page.evaluate(f"(o) => window.{fn}(o)", o).split(",", 1)[1]), np.uint8), cv2.IMREAD_UNCHANGED)
        nav.close()
    return r


def colle(im, ob, x, y, larg, rot=0, bord=12, ombre=(16, 26), miroir=False):
    """pose un objet recadre : larg = largeur visible, contour blanc de sticker + ombre nuit."""
    a = ob[..., 3]; ys, xs = np.where(a > 20); ob = ob[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if miroir: ob = ob[:, ::-1]
    k = larg / ob.shape[1]; h, w = ob.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, k); M[:, 2] += (x - w / 2, y - h / 2)
    f = ob.astype(np.float32); f[..., :3] *= f[..., 3:4] / 255; f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA)
    al = f[..., 3]; ker = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); bl = cv2.GaussianBlur(cv2.dilate(al, ker(bord)), (0, 0), 1.2)
    om = cv2.GaussianBlur(cv2.warpAffine(bl, np.float32([[1, 0, ombre[0]], [0, 1, ombre[1]]]), (W, H)), (0, 0), 14)[..., None] / 255 * 0.55
    im[:] = im * (1 - om) + np.float32([74, 15, 27]) * om; q = bl[..., None] / 255; im[:] = im * (1 - q) + 255 * q; im[:] = im * (1 - al[..., None] / 255) + f[..., :3]


def fond(cx, cy, c1, c2, halo):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); an = np.arctan2(yy - cy, xx - cx); d = np.hypot(xx - cx, yy - cy)
    s = np.clip(np.sin(an * 11) * d * 0.09 + 0.5, 0, 1)[..., None]; b = lambda c: np.float32([v * 255 for v in hx(c)[::-1]])
    im = b(c1) * (1 - s) + b(c2) * s; im *= (1 - 0.42 * np.clip((d - 700) / 700, 0, 1))[..., None]; g = np.exp(-(d / 430) ** 2)[..., None]; return im * (1 - g) + b(halo) * g


class Texte:
    def __init__(s, im): s.a = np.dstack([np.clip(im, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)]); s.a = np.ascontiguousarray(s.a); s.c = cairo.Context(cairo.ImageSurface.create_for_data(memoryview(s.a).cast("B"), cairo.FORMAT_ARGB32, W, H, W * 4)); s.c.select_font_face("Archivo Black")
    def mot(s, t, x, y, larg, col, rot=0, haut=1.0):
        c = s.c; c.set_font_size(100); px = 100 * larg / c.text_extents(t)[4]; c.set_font_size(px); c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, haut); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for dy, lw, k in ((px * 0.10, 0.34, NUIT), (0, 0.34, NUIT), (0, 0, col)):
            c.move_to(-larg / 2, px * 0.36 + dy); c.text_path(t); c.set_source_rgb(*k)
            if lw: c.set_line_width(px * lw); c.stroke()
            else: c.fill()
        c.restore()
    def bulle(s, t, x, y, px, rot, queue, col):
        c = s.c; c.set_font_size(px); w = c.text_extents(t)[4] + px * 0.9; h = px * 1.6; c.save(); c.translate(x, y); c.rotate(rot); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for k in (0, 1):
            r = h / 2.4; c.new_path(); c.new_sub_path()
            for ax, ay, a in ((w / 2 - r, -h / 2 + r, -.5), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, .5), (-w / 2 + r, -h / 2 + r, 1)): c.arc(ax, ay, r, a * math.pi, (a + .5) * math.pi)
            c.close_path(); c.move_to(queue[0] + 30, h / 2 - 12); c.line_to(*queue[1:]); c.line_to(queue[0] - 30, h / 2 - 12); c.close_path()
            if k: c.set_source_rgb(*BLANC); c.fill()
            else: c.set_source_rgb(*NUIT); c.set_line_width(30); c.stroke()
        c.move_to(-w / 2 + px * 0.45, px * 0.36); c.text_path(t); c.set_source_rgb(*col); c.fill(); c.restore()


def grows01():
    o = objets(dict(cube=("cube", dict(c=[0xE0102E, 0xFFFFFF, 0x0A0A12], rot=[0.12, -0.5, 0.06], rx=0.0, ry=-0.3)), ye=("balle", dict(code="ye", humeur="joie", regard=[0.9, 0.9], ry=0.3)), eg=("balle", dict(code="eg", humeur="fonce", regard=[-1.0, 0.5], ry=-0.3)),
        vexo=("vex", dict(humeur="wow", d=[-1.3, 3.5, 0.6], g=[1.3, 3.5, 0.6], tete=[-0.05, 0, 0.05], ry=0))))
    im = fond(540, 800, "#6A28F5", "#8E52FF", "#FFF3A0")
    colle(im, o["vexo"], 868, 500, 320, -14); colle(im, o["cube"], 520, 815, 800, 4, 15)
    colle(im, o["ye"], 270, 1560, 490, 6, 14); colle(im, o["eg"], 812, 1560, 490, -6, 14)
    t = Texte(im); t.mot("WHO AM I?", 540, 220, 940, JAUNE, -0.03, 1.25)
    t.bulle("ME!", 235, 1222, 108, -0.07, (0, 14, 122), VIOLET); t.bulle("NO, ME!", 800, 1222, 90, 0.05, (0, 6, 118), ROSE); return t.a[..., :3]


GRILLE = [[[1, 0, 2], [2, 1, 0], [0, 2, 1]], [[2, 1, 0], [0, 2, 1], [1, 0, 2]], [[0, 2, 1], [2, 1, 0], [1, 0, 2]]]
ALLEMAGNE = [0x15151C, 0xE0102E, 0xFFC800]


def cube02():
    """variante DUEL : ecran coupe en diagonale, VEXO geant contre le cube fache, VS au milieu."""
    o = objets(dict(cube=("cube", dict(c=ALLEMAGNE, g=GRILLE, rot=[0.1, 0.42, -0.08], rx=-0.2, ry=0.28, sc=-1)),
        vexo=("vex", dict(humeur="fonce", d=[-1.5, 2.2, 1.2], g=[1.5, 3.0, 1.2], tete=[0.12, 0.35, 0.06], ry=0.25))))
    a = fond(330, 520, "#6A28F5", "#8E52FF", "#D9C4FF"); b = fond(760, 1390, "#FFB800", "#FFD640", "#FFF7C8")
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32([[0, 1180], [W, 800], [W, H], [0, H]])], 1, cv2.LINE_AA); im = a * (1 - m[..., None]) + b * m[..., None]
    cv2.line(im, (-20, 1187), (W + 20, 793), (255, 255, 255), 26, cv2.LINE_AA)
    colle(im, o["vexo"], 420, 800, 700, 5, 15); colle(im, o["cube"], 690, 1440, 780, -5, 15)
    t = Texte(im); t.mot("CAN YOU", 540, 130, 560, BLANC, -0.04, 1.05); t.mot("BEAT IT?", 540, 300, 900, JAUNE, -0.04, 1.1); t.mot("VS", 165, 1290, 260, ROSE, -0.12, 1.15); return t.a[..., :3]


def cube02b():
    """variante ACTION : le cube tombe du ciel sur une balle terrifiee, plongee, lignes de vitesse."""
    o = objets(dict(cube=("cube", dict(c=ALLEMAGNE, g=GRILLE, rot=[0.45, -0.55, 0.16], rx=0.05, ry=-0.36, sc=-1)), de=("balle", dict(code="de", humeur="peur", regard=[0.1, 1.2], ry=0.0))))
    im = fond(560, 1230, "#FF4FA3", "#FF7CBC", "#FFF3A0"); r = np.random.default_rng(3)
    for k in range(16):
        x = int(r.uniform(0, W)); y = int(r.uniform(0, 900)); cv2.line(im, (x, y), (x + int((560 - x) * -0.12), y + int(r.uniform(150, 420))), (255, 255, 255), int(r.uniform(6, 16)), cv2.LINE_AA)
    colle(im, o["de"], 540, 1455, 560, 0, 15); colle(im, o["cube"], 540, 740, 960, 7, 16)
    t = Texte(im); t.mot("8 MOVES", 540, 165, 800, BLANC, 0.03, 1.2); t.mot("LEFT!", 540, 1770, 620, JAUNE, -0.04, 1.1); return t.a[..., :3]


def ep07():
    """variante TRES GROS PLAN : visage geant coupe par le bord, ondes sonores, une seule question."""
    o = objets(dict(kr=("balle", dict(code="za", humeur="peur", regard=[-1.0, 0.7], ry=-0.12)), vexo=("vex", dict(humeur="cherche", d=[-1.3, 3.2, 0.6], g=[1.3, 1.6, 0.6], tete=[0.0, 0.35, 0.12], ry=0.35))))
    im = fond(200, 760, "#FF6A13", "#FF8F3A", "#FFF0A0")
    lay = np.zeros((H, W), np.float32)
    for k, R in enumerate((190, 300, 410, 520)): cv2.ellipse(lay, (150, 790), (R, R), 0, -48, 52, 1.0, 46 - 5 * k, cv2.LINE_AA)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)); b = cv2.dilate(lay, ker)[..., None]; im = im * (1 - b) + np.float32([74, 15, 27]) * b; q = lay[..., None]; im = im * (1 - q) + np.float32([255, 255, 255]) * q
    colle(im, o["kr"], 800, 1330, 1240, -8, 18); colle(im, o["vexo"], 215, 800, 420, 6, 13)
    t = Texte(im); t.mot("CAN YOU", 540, 160, 720, BLANC, -0.03, 1.1); t.mot("HEAR IT?!", 540, 370, 860, JAUNE, -0.03, 1.2); return t.a[..., :3]


def cube03():
    """variante FOULE : plein de balles regardent le cube, tout le monde veut savoir si c'est lui."""
    fo = [("be", "peur"), ("ci", "joie"), ("ye", "fonce"), ("lt", "peur"), ("lu", "joie"), ("bo", "fonce"), ("sl", "peur"), ("gh", "joie")]
    d = {c: ("balle", dict(code=c, humeur=h, regard=[rx, 1.0], ry=ry)) for (c, h), rx, ry in zip(fo, (.8, .4, -.4, -.8, .7, .2, -.3, -.8), (.3, .15, -.15, -.3, .35, .1, -.1, -.35))}
    d["cube"] = ("cube", dict(c=[0xFFB400, 0x00753F, 0xD42A30], g=GRILLE, rot=[0.1, -0.38, 0.05], rx=0.0, ry=-0.36, sc=1))
    d["vexo"] = ("vex", dict(humeur="clin", d=[-1.35, 3.3, 0.4], g=[1.3, 1.6, 0.6], tete=[0.0, 0.1, 0.08], ry=-0.2))
    o = objets(d); im = fond(540, 800, "#E5127D", "#FF3D9A", "#FFF3A0")
    colle(im, o["vexo"], 905, 640, 300, -8, 12); colle(im, o["cube"], 500, 810, 690, 3, 15)
    for c, x, y, l, r in (("be", 165, 1290, 310, 8), ("ci", 420, 1250, 290, 3), ("ye", 670, 1250, 290, -3), ("lt", 920, 1290, 310, -8), ("lu", 150, 1600, 390, 10), ("bo", 410, 1660, 400, 4), ("sl", 680, 1660, 400, -4), ("gh", 940, 1600, 390, -10)): colle(im, o[c], x, y, l, r, 12)
    t = Texte(im); t.mot("WHICH ONE", 540, 170, 900, BLANC, -0.03, 1.15); t.mot("IS IT?", 540, 370, 620, JAUNE, -0.03, 1.15); return t.a[..., :3]


def real02():
    """variante JUMEAUX : deux visages geants presque identiques, coupes par les bords, eclair au milieu."""
    o = objets(dict(ro=("balle", dict(code="ro", humeur="fonce", regard=[1.0, 0.15], ry=0.16)), td=("balle", dict(code="td", humeur="fonce", regard=[-1.0, 0.15], ry=-0.16)), vexo=("vex", dict(humeur="wow", d=[-1.3, 3.5, 0.6], g=[1.3, 3.5, 0.6], tete=[-0.05, 0, 0], ry=0))))
    a = fond(180, 1000, "#0E8BE8", "#35B5FF", "#E6FBFF"); b = fond(900, 1000, "#12B76A", "#3DDC8E", "#F1FFD0")
    z = np.int32([[590, -20], [500, 420], [600, 440], [480, 900], [610, 930], [470, 1420], [600, 1450], [500, H + 20]])
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.vstack([z, [[W + 20, H + 20], [W + 20, -20]]]).astype(np.int32)], 1, cv2.LINE_AA); im = a * (1 - m[..., None]) + b * m[..., None]
    for c, w in (((74, 15, 27), 74), ((255, 255, 255), 46), ((74, 225, 255), 24)): cv2.polylines(im, [z], False, c, w, cv2.LINE_AA)
    colle(im, o["ro"], 262, 860, 540, 6, 16); colle(im, o["td"], 818, 860, 540, -6, 16)
    colle(im, o["vexo"], 540, 1500, 560, 0, 15)
    t = Texte(im); t.mot("WHO IS", 540, 165, 640, BLANC, -0.03, 1.15); t.mot("FAKE?!", 540, 375, 820, JAUNE, -0.03, 1.2); return t.a[..., :3]


def note(im, x, y, k, col):
    """note de musique avec contour nuit puis blanc."""
    for e, c in ((30, (74, 15, 27)), (18, (255, 255, 255)), (0, col)):
        q = lambda v: int(v * k)
        cv2.ellipse(im, (x, y), (q(46) + e, q(34) + e), -20, 0, 360, c, -1, cv2.LINE_AA); cv2.line(im, (x + q(38), y - q(8)), (x + q(38), y - q(170)), c, q(18) + 2 * e, cv2.LINE_AA); cv2.line(im, (x + q(38), y - q(166)), (x + q(100), y - q(120)), c, q(26) + 2 * e, cv2.LINE_AA)


def ep08():
    """variante CHORALE : trois pays en escalier qui chantent, notes de musique."""
    o = objets(dict(de=("balle", dict(code="de", humeur="joie", regard=[.7, .6], ry=.2)), se=("balle", dict(code="se", humeur="peur", regard=[0, .8], ry=0)), ke=("balle", dict(code="ke", humeur="joie", regard=[-.7, .6], ry=-.2)), vexo=("vex", dict(humeur="content", d=[-1.4, 3.3, 0.6], g=[1.4, 2.4, 0.6], tete=[0, 0, .08], ry=0))))
    im = fond(540, 1060, "#F5A800", "#FFC933", "#FFFBE0")
    colle(im, o["de"], 262, 1480, 520, -8, 15); colle(im, o["ke"], 818, 1480, 520, 8, 15); colle(im, o["se"], 540, 960, 600, 0, 16); colle(im, o["vexo"], 540, 1700, 330, 0, 13)
    for x, y, k, c in ((130, 860, 1.25, (255, 61, 123)), (925, 900, 1.35, (163, 79, 255)), (150, 1150, .85, (228, 240, 43)), (905, 1170, .8, (255, 61, 123))): note(im, x, y, k, c)
    t = Texte(im); t.mot("WHO SINGS", 540, 160, 920, BLANC, -0.03, 1.15); t.mot("THIS?!", 540, 380, 720, (0.48, 0.24, 1.0), -0.03, 1.2); return t.a[..., :3]


def grows02():
    """variante AVANT / APRES : cube 3x3 sur en haut, vrai pays geant en bas."""
    o = objets(dict(cube=("cube", dict(c=[0x046A38, 0xFFFFFF, 0xE0102E], g=[[[0, 2, 2]] * 3, [[2, 2, 2]] * 3, [[0, 2, 2]] * 3], rot=[0.1, -0.35, 0.05], rx=0, ry=-.3)), pt=("balle", dict(code="pt", humeur="fonce", regard=[0, .8], ry=0)), vexo=("vex", dict(humeur="wow", d=[-1.3, 3.5, 0.6], g=[1.3, 3.5, 0.6], tete=[-0.05, 0, 0.05], ry=-.2))))
    a = fond(540, 560, "#0E8BE8", "#35B5FF", "#E6FBFF"); b = fond(540, 1420, "#E5127D", "#FF3D9A", "#FFE1F0"); m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32([[0, 1010], [W, 930], [W, H], [0, H]])], 1, cv2.LINE_AA); im = a * (1 - m[..., None]) + b * m[..., None]; cv2.line(im, (-20, 1011), (W + 20, 929), (255, 255, 255), 26, cv2.LINE_AA)
    colle(im, o["cube"], 360, 660, 520, 4, 14); colle(im, o["vexo"], 860, 720, 300, -8, 12); colle(im, o["pt"], 540, 1390, 760, 0, 17)
    t = Texte(im); t.mot("ITALY?", 540, 205, 780, BLANC, -0.03, 1.2); t.mot("NOPE!!", 540, 1770, 760, JAUNE, 0.03, 1.15); return t.a[..., :3]


if __name__ == "__main__":
    ep = sys.argv[1]; f = os.path.join(ICI, "out", ep.rstrip("bc"), f"miniature{ep[len(ep.rstrip('bc')):]}.jpg"); cv2.imwrite(f, globals()[ep](), [1, 93]); print(f)

#!/usr/bin/env python3
"""Images detourees (PNG transparents) de VEXO dans son avion et des countryballs, pour la carte (carte.py).
Reprend tel quel le modele officiel de projects/ballia/scene.js (VEXO 3D, ball). python3 sprites.py us ca mx ..."""
import base64, functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); OUT = os.path.join(ICI, "sprites")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

SUITE = r'''
function scene0() {
  const s = new THREE.Scene();
  s.add(new THREE.HemisphereLight(0xE8FBFF, 0x8E6BFF, 1.7));
  const sol = new THREE.DirectionalLight(0xFFF6E0, 2.6); sol.position.set(6, 12, 12); s.add(sol);
  const rim = new THREE.DirectionalLight(0xA070FF, 0.9); rim.position.set(-8, 6, -10); s.add(rim);
  return s;
}
function avion(o) {
  const g = new THREE.Group();
  const turq = toy(0x19D8E6, { roughness: 0.28, clearcoat: 1 }), viol = toy(VIOLET, { roughness: 0.3 }), jaune = toy(JAUNE), blanc = toy(BLANC), nuit = toy(NUIT);
  const rb = (w, h, d, r, m, x, y, z) => { const q = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 8, r), m); q.position.set(x, y, z); g.add(q); return q; };
  // nez vers +x
  const corps = new THREE.Mesh(new THREE.CapsuleGeometry(1.0, 2.9, 12, 40), turq); corps.rotation.z = Math.PI / 2; corps.scale.set(1, 1, 1.06); g.add(corps);
  const queue = new THREE.Mesh(new THREE.CapsuleGeometry(0.5, 1.5, 10, 30), turq); queue.rotation.z = Math.PI / 2 - 0.16; queue.position.set(-2.75, 0.28, 0); g.add(queue);
  rb(3.3, 0.34, 0.1, 0.05, blanc, 0.1, -0.02, 1.06);
  const nez = new THREE.Mesh(new THREE.SphereGeometry(0.78, 32, 24), viol); nez.scale.set(0.75, 1, 1.05); nez.position.set(2.15, 0, 0); g.add(nez);
  const moyeu = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 18), jaune); moyeu.position.set(2.82, 0, 0); g.add(moyeu);
  rb(1.5, 0.24, 6.4, 0.12, viol, 0.25, -0.28, 0);
  for (const z of [-2.95, 2.95]) rb(1.54, 0.27, 0.62, 0.13, jaune, 0.25, -0.28, z);
  rb(0.95, 0.2, 2.5, 0.1, viol, -3.4, 0.5, 0);
  const d = rb(1.05, 1.4, 0.22, 0.1, viol, -3.5, 1.1, 0); d.rotation.z = 0.24;
  const col = new THREE.Mesh(new THREE.TorusGeometry(0.86, 0.15, 16, 40), nuit); col.rotation.x = Math.PI / 2; col.position.set(-0.25, 0.86, 0); g.add(col);
  const h = new THREE.Mesh(new THREE.CircleGeometry(1.55, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.38, side: THREE.DoubleSide, depthWrite: false }));
  h.rotation.y = Math.PI / 2; h.position.set(2.95, 0, 0); g.add(h);
  for (let k = 0; k < 3; k++) { const p = new THREE.Mesh(new RoundedBoxGeometry(0.1, 1.5, 0.28, 4, 0.05), blanc); const a = o.helice + k * 2.0944; p.position.set(2.9, Math.cos(a) * 0.76, Math.sin(a) * 0.76); p.rotation.x = a; g.add(p); }
  return g;
}
const cam = (fov, pos, vise) => { const c = new THREE.PerspectiveCamera(fov, W / H, 0.1, 200); c.position.set(...pos); c.lookAt(...vise); c.updateMatrixWorld(); return c; };
window.faireVexo = (o) => {
  const s = scene0(), a = new THREE.Group(); a.add(avion(o));
  const v = vexo({ humeur: o.humeur, mainD: V(...o.mainD), mainG: V(...o.mainG), tete: o.tete });
  v.children[0].visible = false; v.scale.setScalar(0.98); v.position.set(-0.25, -0.95, 0); v.rotation.y = 0.62; a.add(v);
  a.rotation.y = -0.5; a.rotation.z = 0.05; s.add(a);
  renderer.setClearColor(0, 0); renderer.render(s, cam(26, [0.2, 4.4, 17.5], [-0.35, 1.0, 0]));
  return canvas.toDataURL('image/png');
};
window.faireBalle = async (o) => {
  if (!IMG[o.code]) await loadFlag(o.code);
  const s = scene0(), b = ball(o.code, { r: 1, humeur: o.humeur, regard: o.regard || [0, 0] }); b.rotation.y = o.ry || 0; s.add(b);
  renderer.setClearColor(0, 0); renderer.render(s, cam(20, [0, 0.9, 6.6], [0, 0.0, 0]));
  return canvas.toDataURL('image/png');
};
window.faireDecor = (o) => {
  const s = scene0();
  if (o.type === 'nuage') {
    const m = new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0xAEEFF5, emissiveIntensity: 0.35 });
    for (const [dx, dy, r] of [[0, 0, 1], [1.1, 0.15, 0.8], [-1.1, 0.05, 0.75], [0.4, 0.55, 0.7], [2.0, -0.05, 0.55], [-2.0, -0.1, 0.5]]) { const q = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), m); q.position.set(dx, dy, 0); q.scale.y = 0.8; s.add(q); }
  } else { const q = new THREE.Mesh(new RoundedBoxGeometry(2.4, 2.4, 2.4, 6, 0.42), toy(o.c)); q.rotation.set(0.5, 0.7, 0.15); s.add(q); }
  renderer.setClearColor(0, 0); renderer.render(s, cam(30, [0, 0, 11], [0, 0, 0]));
  return canvas.toDataURL('image/png');
};
window.pret = true;
'''


def main():
    codes = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    src = open(os.path.join(RACINE, "ballia", "scene.js")).read().split("// ---------- decor : le ciel de Ballia")[0]
    src = src.replace("const W = 1080, H = 1920;", "const W = 1000, H = 1000;").replace("antialias: true,", "antialias: true, alpha: true,")
    js = src + SUITE
    html = ('<canvas id="c" width="1000" height="1000"></canvas><script type="importmap">{"imports":{"three":"/vexo3d/node_modules/three/build/three.module.js",'
            '"three/addons/":"/vexo3d/node_modules/three/examples/jsm/"}}</script><script type="module" src="gen.js"></script>')

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            for n, c, t in (("/vexocarte/gen.html", html, "text/html"), ("/vexocarte/gen.js", js, "text/javascript")):
                if self.path == n:
                    b = c.encode(); self.send_response(200); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            super().do_GET()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RACINE))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=CHROME, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = nav.new_page(viewport={"width": 1000, "height": 1000})
        page.on("pageerror", lambda e: print("[erreur]", e))
        page.goto(f"http://127.0.0.1:{srv.server_address[1]}/vexocarte/gen.html")
        page.wait_for_function("window.pret === true", timeout=60000)

        def garde(nom, fn, o):
            d = page.evaluate(f"(o) => window.{fn}(o)", o)
            open(os.path.join(OUT, nom + ".png"), "wb").write(base64.b64decode(d.split(",", 1)[1]))
        poses = {"pilote": ("content", [-0.55, 1.35, 1.0], [0.55, 1.35, 1.0], [0, 0, 0]),
                 "cherche": ("cherche", [-0.35, 2.3, 1.05], [0.7, 1.35, 0.9], [0.02, 0.1, 0.1]),
                 "wow": ("wow", [-1.35, 2.9, 0.4], [1.35, 2.9, 0.4], [-0.08, 0, 0]),
                 "joie": ("content", [-1.45, 3.1, 0.4], [1.45, 3.1, 0.4], [-0.05, 0, -0.08]),
                 "clin": ("clin", [-0.55, 1.35, 1.0], [1.55, 2.7, 0.7], [0, 0, 0.1])}
        for n, (hu, md, mg, te) in poses.items():
            for k in range(3):
                garde(f"vexo_{n}_{k}", "faireVexo", dict(humeur=hu, mainD=md, mainG=mg, tete=te, helice=k * 0.7))
        garde("nuage", "faireDecor", dict(type="nuage"))
        for n, c in (("turq", 0x19D8E6), ("jaune", 0xFFD93B), ("rose", 0xFF6FB5), ("blanc", 0xF5F6FC)):
            garde("bloc_" + n, "faireDecor", dict(type="bloc", c=c))
        for c in codes:
            for hu in ("normal", "joie", "peur"):
                garde(f"balle_{c}_{hu}", "faireBalle", dict(code=c, humeur=hu))
        nav.close()
    srv.shutdown()


main()

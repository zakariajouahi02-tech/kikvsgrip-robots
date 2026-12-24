// VEXO Flag Quiz : monde 3D jouet (countryballs + VEXO), rendu en code avec three.js.
// Tout est pilote par le temps t (secondes) : une image fixe = renderScene(nom, t).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const ROUGE = 0xE63946, COQUE = 0xF2F4F8, GRIS = 0xC9D0DC, ECRAN = 0x0A0E16, CYAN = '#3DF5FF';

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
const toy = (color, o = {}) => new THREE.MeshPhysicalMaterial({
  color, roughness: 0.42, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.3, ...o });

// ---------- drapeaux (flag-icons, MIT, jamais modifies) ----------
const IMG = {};
function loadFlag(code) {
  return new Promise((ok, ko) => {
    const im = new Image();
    im.onload = () => { IMG[code] = im; ok(); };
    im.onerror = ko;
    im.src = `node_modules/flag-icons/flags/1x1/${code}.svg`;
  });
}
function flagTex(code, cache = false) {
  return canvasTex(768, 768, (g, w, h) => {
    g.drawImage(IMG[code], 0, 0, w, h);
    if (!cache) return;
    // couche "carte a gratter" : argent + traces grattees qui laissent voir le drapeau
    const s = document.createElement('canvas'); s.width = w; s.height = h;
    const k = s.getContext('2d');
    const gr = k.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#F4F6FA'); gr.addColorStop(0.5, '#B9C1CE'); gr.addColorStop(1, '#E6EAF0');
    k.fillStyle = gr; k.fillRect(0, 0, w, h);
    k.fillStyle = '#7B5CFF'; k.font = '900 130px ArchivoBlack';
    k.textAlign = 'center'; k.textBaseline = 'middle';
    for (const [x, y] of [[150, 170], [600, 200], [180, 610], [610, 600], [390, 110], [385, 690]]) k.fillText('?', x, y);
    k.globalCompositeOperation = 'destination-out';
    k.lineCap = 'round'; k.lineJoin = 'round'; k.lineWidth = 78;
    k.beginPath();
    k.moveTo(230, 500); k.lineTo(540, 400); k.lineTo(250, 420); k.lineTo(560, 310); k.lineTo(300, 330); k.lineTo(500, 250);
    k.stroke();
    g.drawImage(s, 0, 0);
  });
}

// ---------- countryball ----------
function oeil(sx, o) {
  const e = new THREE.Group();
  const dir = V(sx * 0.33, 0.4, 0.86).normalize();
  e.position.copy(dir).multiplyScalar(0.955);
  e.lookAt(dir.clone().multiplyScalar(4));
  const S = new THREE.SphereGeometry(1, 32, 24);
  const k = (o.humeur === 'peur' ? 1.18 : 1) * 0.86;
  const bord = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x10131A }));
  bord.scale.set(0.275 * k, 0.335 * k, 0.085);
  const blanc = new THREE.Mesh(S, toy(0xffffff, { roughness: 0.2 }));
  blanc.scale.set(0.235 * k, 0.295 * k, 0.115); blanc.position.z = 0.012;
  const pk = o.humeur === 'peur' ? 0.6 : 1;
  const pup = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x0B0D12 }));
  pup.scale.set(0.1 * pk, 0.122 * pk, 0.05);
  pup.position.set(o.regard[0] * 0.07, o.regard[1] * 0.085, 0.098);
  const refl = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0xffffff }));
  refl.scale.set(0.038, 0.045, 0.02);
  refl.position.set(pup.position.x + 0.04, pup.position.y + 0.055, 0.14);
  e.add(bord, blanc, pup, refl);
  if (o.humeur === 'fonce') { // sourcil decide
    const s = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.1, 0.08, 3, 0.04), new THREE.MeshBasicMaterial({ color: 0x10131A }));
    s.position.set(0, 0.3, 0.1); s.rotation.z = -sx * 0.38;
    e.add(s);
  }
  return e;
}
function ball(code, o = {}) {
  o = { r: 0.9, humeur: 'normal', regard: [0, 0], cache: false, ...o };
  const g = new THREE.Group();
  const geo = new THREE.SphereGeometry(1, 72, 48);
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) * 0.5 + 0.5, p.getY(i) * 0.5 + 0.5);
  const corps = new THREE.Mesh(geo, toy(0xffffff, { map: flagTex(code, o.cache), roughness: 0.38 }));
  g.add(corps);
  if (!o.cache) g.add(oeil(-1, o), oeil(1, o));
  g.scale.setScalar(o.r);
  g.userData.r = o.r;
  return g;
}
// pose d'une balle : position au sol (x, z), hauteur du saut, ecrasement, inclinaison
function poser(b, x, z, saut = 0, ecrase = 0, rz = 0, ry = 0, rx = 0) {
  const r = b.userData.r;
  b.position.set(x, r * (1 - ecrase * 0.5) + saut, z);
  b.scale.set(r * (1 + ecrase * 0.35), r * (1 - ecrase), r * (1 + ecrase * 0.35));
  b.rotation.set(rx, ry, rz);
  return b;
}
function poussiere(scene, x, z, n = 4, s = 1) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.75 });
  for (let i = 0; i < n; i++) {
    const q = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), m);
    const k = (0.16 + 0.1 * ((i * 37) % 5) / 5) * s;
    q.scale.setScalar(k);
    q.position.set(x + (i - n / 2) * 0.32 * s, k * 0.9 + i * 0.07, z - 0.5 - i * 0.28);
    scene.add(q);
  }
}

// ---------- VEXO (tete-ecran, fanion, globe, base qui flotte) ----------
function membre(a, b, r, mat) {
  const d = b.clone().sub(a);
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, d.length(), 6, 16), mat);
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().normalize());
  return m;
}
function visageTex(humeur) {
  return canvasTex(512, 360, (g) => {
    g.shadowColor = CYAN; g.shadowBlur = 26; g.fillStyle = CYAN; g.strokeStyle = CYAN; g.lineCap = 'round';
    const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
    if (humeur === 'content') {
      g.lineWidth = 26;
      for (const x of [160, 352]) { g.beginPath(); g.arc(x, 165, 46, Math.PI + 0.3, 2 * Math.PI - 0.3); g.stroke(); }
    } else if (humeur === 'wow') {
      for (const x of [160, 352]) { g.beginPath(); g.arc(x, 135, 56, 0, 7); g.fill(); }
      g.shadowBlur = 0; g.fillStyle = '#0A0E16';
      for (const x of [160, 352]) { g.beginPath(); g.arc(x, 135, 22, 0, 7); g.fill(); }
      g.fillStyle = CYAN; g.shadowBlur = 26;
    } else {
      rr(118, 78, 84, 118, 30); rr(310, 78, 84, 118, 30);
    }
    if (humeur === 'wow') { g.beginPath(); g.ellipse(256, 280, 34, 40, 0, 0, 7); g.fill(); }
    else { // bouche "egaliseur"
      const hs = [26, 44, 62, 62, 44, 26];
      hs.forEach((h, i) => rr(172 + i * 29, 292 - h / 2, 17, h, 7));
    }
  });
}
function vexo(o = {}) {
  o = { humeur: 'normal', mainD: V(-1.0, 1.1, 0.3), mainG: V(1.0, 1.1, 0.3), doigtD: false, doigtG: false, tete: [0, 0, 0], penche: 0, ...o };
  const g = new THREE.Group();
  const blanc = toy(COQUE, { roughness: 0.3, clearcoat: 0.8 });
  const gris = toy(GRIS), rouge = toy(ROUGE, { roughness: 0.35 });
  // lueur au sol + base
  const lueur = new THREE.Mesh(new THREE.CircleGeometry(0.85, 40), new THREE.MeshBasicMaterial({
    map: canvasTex(128, 128, (k) => { const r = k.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, 'rgba(255,60,70,0.85)'); r.addColorStop(1, 'rgba(255,60,70,0)'); k.fillStyle = r; k.fillRect(0, 0, 128, 128); }),
    transparent: true, depthWrite: false }));
  lueur.rotation.x = -Math.PI / 2; lueur.position.y = 0.03; lueur.userData.noShadow = true;
  g.add(lueur);
  const haut = new THREE.Group(); // tout ce qui flotte
  haut.position.y = 0.32; haut.rotation.x = o.penche;
  g.add(haut);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.42, 0.2, 40), blanc); base.position.y = 0.32;
  const anneau = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.05, 12, 40), rouge); anneau.rotation.x = Math.PI / 2; anneau.position.y = 0.2;
  const corps = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 36), blanc); corps.scale.set(0.64, 0.8, 0.58); corps.position.y = 1.15;
  const globe = new THREE.Mesh(new THREE.CircleGeometry(0.21, 40), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(256, 256, (k) => {
    k.fillStyle = '#E63946'; k.beginPath(); k.arc(128, 128, 122, 0, 7); k.fill();
    k.strokeStyle = '#fff'; k.lineWidth = 13;
    k.beginPath(); k.arc(128, 128, 78, 0, 7); k.stroke();
    k.beginPath(); k.ellipse(128, 128, 34, 78, 0, 0, 7); k.stroke();
    k.beginPath(); k.moveTo(50, 128); k.lineTo(206, 128); k.stroke();
  }) }));
  globe.position.set(0, 1.28, 0.572); globe.rotation.x = -0.16;
  const cou = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.18, 0.3, 24), gris); cou.position.y = 1.98;
  haut.add(base, anneau, corps, globe, cou);
  // tete
  const tete = new THREE.Group(); tete.position.y = 2.68; tete.rotation.set(...o.tete);
  tete.add(new THREE.Mesh(new RoundedBoxGeometry(1.6, 1.22, 1.02, 8, 0.33), blanc));
  const ecr = new THREE.Mesh(new RoundedBoxGeometry(1.26, 0.9, 0.2, 6, 0.1), toy(ECRAN, { roughness: 0.12, clearcoat: 1 })); ecr.position.z = 0.43;
  const vis = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.775), new THREE.MeshBasicMaterial({ map: visageTex(o.humeur), transparent: true, toneMapped: false }));
  vis.position.z = 0.535; vis.userData.noShadow = true;
  tete.add(ecr, vis);
  for (const sx of [-1, 1]) {
    const or = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.16, 28), rouge);
    or.rotation.z = Math.PI / 2; or.position.x = sx * 0.83; tete.add(or);
  }
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 10), gris); ant.position.set(0.3, 0.84, 0);
  const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.36, -0.1); sh.lineTo(0, -0.22); sh.closePath();
  const fan = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshLambertMaterial({ color: ROUGE, side: THREE.DoubleSide })); fan.position.set(0.32, 1.1, 0);
  const bout = new THREE.Mesh(new THREE.SphereGeometry(0.055, 12, 10), blanc); bout.position.set(0.3, 1.11, 0);
  tete.add(ant, fan, bout);
  haut.add(tete);
  // bras
  for (const [sx, main, doigt] of [[-1, o.mainD, o.doigtD], [1, o.mainG, o.doigtG]]) {
    const ep = V(sx * 0.58, 1.55, 0.05);
    const coude = ep.clone().lerp(main, 0.5).add(V(sx * 0.16, -0.14, -0.12));
    haut.add(membre(ep, coude, 0.085, gris), membre(coude, main, 0.085, gris));
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.115, 16, 12), rouge); c.position.copy(coude);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.175, 20, 16), blanc); m.position.copy(main);
    haut.add(c, m);
    if (doigt) {
      const d = main.clone().sub(coude).normalize();
      haut.add(membre(main.clone().add(d.clone().multiplyScalar(0.12)), main.clone().add(d.multiplyScalar(0.4)), 0.055, blanc));
    }
  }
  return g;
}

// ---------- decor jouet ----------
function monde(scene, o = {}) {
  scene.background = canvasTex(8, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#1E86F5'); gr.addColorStop(0.55, '#74C8FF'); gr.addColorStop(1, '#D9F4FF');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
  scene.fog = new THREE.Fog(0xBFE9FF, o.fog?.[0] ?? 45, o.fog?.[1] ?? 130);
  scene.add(new THREE.HemisphereLight(0xDDF1FF, 0x7CCB5A, 1.5));
  const sol = new THREE.DirectionalLight(0xFFF3DC, 2.6);
  sol.position.set(7, 16, 10); sol.castShadow = true;
  sol.shadow.mapSize.set(4096, 4096);
  Object.assign(sol.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 60 });
  sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.03; sol.shadow.radius = 4;
  scene.add(sol);
}
function nuages(scene, liste) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0x99aabb, emissiveIntensity: 0.35 });
  for (const [x, y, z, s] of liste) {
    const n = new THREE.Group();
    for (const [dx, dy, r] of [[0, 0, 1], [1.1, 0.15, 0.8], [-1.1, 0.05, 0.75], [0.4, 0.55, 0.7], [2.0, -0.05, 0.55]]) {
      const q = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), m); q.position.set(dx, dy, 0); q.scale.y = 0.8; n.add(q);
    }
    n.position.set(x, y, z); n.scale.setScalar(s); n.userData.noShadow = true;
    n.traverse((q) => { q.userData.noShadow = true; });
    scene.add(n);
  }
}
function arbre(x, z, s = 1, teinte = 0x2FA84F) {
  const a = new THREE.Group();
  const tronc = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.24, 0.9, 10), toy(0x9A6B3F)); tronc.position.y = 0.45;
  a.add(tronc);
  [[1.0, 1.5, 1.3], [0.8, 1.3, 2.1], [0.55, 1.1, 2.85]].forEach(([r, h, y]) => {
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 14), toy(teinte, { roughness: 0.6 })); c.position.y = y; a.add(c);
  });
  a.position.set(x, 0, z); a.scale.setScalar(s);
  return a;
}
function collines(scene) {
  const verts = [0x58C442, 0x49B53B, 0x66D04E, 0x3FA838];
  [[-17, -8, 9], [16, -14, 10], [-22, -34, 14], [21, -40, 13], [-13, -58, 11], [12, -66, 12], [0, -95, 20], [-30, -80, 18], [30, -85, 17]]
    .forEach(([x, z, r], i) => {
      const c = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 24), toy(verts[i % 4], { roughness: 0.8, clearcoat: 0 }));
      c.position.set(x, -r * 0.45, z); c.scale.y = 0.75; scene.add(c);
    });
}
function fanions(scene, a, b, n = 11) {
  const cols = [0xE63946, 0xFFC93C, 0x2EC4B6, 0x7B5CFF, 0xFF8A3D, 0xffffff];
  for (let i = 0; i < n; i++) {
    const k = (i + 0.5) / n;
    const p = a.clone().lerp(b, k); p.y -= Math.sin(k * Math.PI) * 0.9;
    const sh = new THREE.Shape(); sh.moveTo(-0.28, 0); sh.lineTo(0.28, 0); sh.lineTo(0, -0.62); sh.closePath();
    const f = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshLambertMaterial({ color: cols[i % cols.length], side: THREE.DoubleSide }));
    f.position.copy(p); scene.add(f);
  }
}

// ---------- scene 1 : la course sur la route ----------
function sceneRoute(scene, t) {
  monde(scene);
  const herbe = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), toy(0x6FD44B, { roughness: 0.85, clearcoat: 0 }));
  herbe.rotation.x = -Math.PI / 2; herbe.position.y = -0.02; scene.add(herbe);
  const tex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#3A4256'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 4; i++) { // bordures rouge / blanc
      g.fillStyle = i % 2 ? '#fff' : '#E63946';
      g.fillRect(0, i * h / 4, 38, h / 4); g.fillRect(w - 38, i * h / 4, 38, h / 4);
    }
    g.fillStyle = '#FFD23F'; g.fillRect(w / 2 - 9, 40, 18, h / 2 - 60); // tirets jaunes
    g.fillStyle = 'rgba(255,255,255,0.85)';
    for (const x of [w * 0.27, w * 0.73]) g.fillRect(x - 5, 20, 10, h * 0.3);
  });
  tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(1, 26); tex.offset.y = (t * 1.7) % 1;
  const route = new THREE.Mesh(new THREE.PlaneGeometry(8.4, 180), toy(0xffffff, { map: tex, roughness: 0.7, clearcoat: 0.15 }));
  route.rotation.x = -Math.PI / 2; route.position.z = -70; scene.add(route);
  collines(scene);
  for (let i = 0; i < 12; i++) {
    const z = 6 - i * 7 + ((t * 11) % 7);
    scene.add(arbre(-6.2 - (i % 3) * 1.4, z, 0.9 + (i % 3) * 0.25, i % 2 ? 0x2FA84F : 0x23923F));
    scene.add(arbre(6.3 + ((i + 1) % 3) * 1.5, z - 3, 0.95 + ((i + 2) % 3) * 0.22, i % 2 ? 0x23923F : 0x35B659));
  }
  // cubes jouets au bord de la route
  [[-5.0, 3, 0xFFC93C], [5.1, -1, 0x7B5CFF], [-5.2, -9, 0x2EC4B6], [5.0, -14, 0xFF8A3D], [-5.1, -22, 0xE63946]].forEach(([x, z, c]) => {
    const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.16), toy(c)); q.position.set(x, 0.5, z); q.rotation.y = z; scene.add(q);
  });
  // arche de depart au loin
  for (const sx of [-1, 1]) {
    const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 7.5, 24), toy(sx < 0 ? 0xE63946 : 0x2D7DF6)); pil.position.set(sx * 4.9, 3.75, -30); scene.add(pil);
  }
  const ban = new THREE.Mesh(new RoundedBoxGeometry(11, 2.1, 0.5, 4, 0.2), [0, 1, 2, 3, 4, 5].map((i) => i === 4
    ? new THREE.MeshBasicMaterial({ map: canvasTex(1024, 196, (g, w, h) => { g.fillStyle = '#FFD23F'; g.fillRect(0, 0, w, h); g.fillStyle = '#10131A'; g.font = '150px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('FLAG RUN', w / 2, h / 2 + 8); }) })
    : toy(0xFFD23F)));
  ban.position.set(0, 7.6, -30); scene.add(ban);
  nuages(scene, [[-11, 17, -50, 2.2], [9, 21, -62, 2.8], [-3, 25, -80, 3.2], [15, 14, -42, 1.7]]);
  fanions(scene, V(-4.9, 6.2, -30), V(4.9, 6.2, -30), 13);

  const h = (ph) => Math.abs(Math.sin(t * 7 + ph)); // saut
  const pack = [
    ['ma', -2.15, 2.6, 0.0, 'fonce', [0.3, -0.2]], ['ng', 2.2, 1.9, 1.3, 'normal', [-0.5, 0.2]],
    ['br', 0.1, -1.4, 2.2, 'fonce', [0, -0.3]], ['eg', -2.6, -4.6, 0.7, 'normal', [0.5, 0]],
    ['jp', 2.55, -4.0, 2.9, 'peur', [-0.3, 0.4]], ['fr', 0.3, -8.6, 1.8, 'normal', [0, 0.2]],
  ];
  for (const [code, x, z, ph, humeur, regard] of pack) {
    const s = h(ph), b = ball(code, { humeur, regard });
    poser(b, x, z, s * 1.05, s < 0.12 ? 0.16 : -0.05 * s, (x > 0 ? -1 : 1) * 0.1, -x * 0.05, 0.16);
    scene.add(b);
    if (s < 0.5) poussiere(scene, x, z, 4);
  }
  const v = vexo({ humeur: 'content', penche: 0.2, mainD: V(-0.95, 1.95, 0.5), mainG: V(0.9, 0.95, -0.35), tete: [-0.1, 0.12, 0.05] });
  v.position.set(-0.15, 0.12, 6.4); v.scale.setScalar(0.92); v.rotation.y = 0.1; scene.add(v);
  poussiere(scene, -0.15, 6.0, 5, 1.2);

  const cam = new THREE.PerspectiveCamera(50, W / H, 0.1, 400);
  cam.position.set(0.5, 6.6, 15.6); cam.lookAt(0, 2.0, -3.5);
  return { cam, hud: `<div class="titre">WHICH FLAG<br>WINS THE RACE?</div><div class="chrono"><b>3</b></div>` };
}

// ---------- scene 2 : l'arene (Last One Standing) ----------
function sceneArene(scene, t) {
  monde(scene, { fog: [60, 160] });
  const eau = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), toy(0x1FA8F0, { roughness: 0.12, clearcoat: 1 }));
  eau.rotation.x = -Math.PI / 2; eau.position.y = -3.2; scene.add(eau);
  const top = canvasTex(1024, 1024, (g, w) => {
    const cols = ['#FFC93C', '#FF8A3D', '#2EC4B6', '#7B5CFF', '#FF5C8A', '#4CC9F0', '#8AC926', '#F94144'];
    cols.forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 512, i * Math.PI / 4, (i + 1) * Math.PI / 4); g.fill(); });
    g.strokeStyle = '#fff'; g.lineWidth = 30; g.beginPath(); g.arc(512, 512, 495, 0, 7); g.stroke();
    g.lineWidth = 16; g.beginPath(); g.arc(512, 512, 250, 0, 7); g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(512, 512, 96, 0, 7); g.fill();
  });
  const R = 6.4;
  const plat = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.93, 1.1, 96), [toy(0xF2F4F8), toy(0xffffff, { map: top, roughness: 0.5 }), toy(0xC9D0DC)]);
  plat.position.y = -0.55; scene.add(plat);
  const pied = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 3.4, 3, 48), toy(0x2D7DF6)); pied.position.y = -2.4; scene.add(pied);
  // barre qui tourne
  const a = t * 1.6;
  const axe = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.5, 1.7, 28), toy(0xFFD23F)); axe.position.y = 0.85; scene.add(axe);
  const bt = canvasTex(1024, 64, (g, w, h) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#fff' : '#E63946'; g.fillRect(i * w / 16, 0, w / 16, h); } });
  const barre = new THREE.Mesh(new THREE.CapsuleGeometry(0.36, 11.4, 8, 24), toy(0xffffff, { map: bt }));
  barre.rotation.set(0, a, Math.PI / 2); barre.rotation.order = 'YXZ'; barre.position.y = 0.95; scene.add(barre);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 16), toy(0xE63946)); cap.position.y = 1.8; scene.add(cap);

  const B = [
    ['ma', -3.3, 2.9, 0.0, 0, 'fonce', [0.4, 0.1]], ['ng', 3.5, 2.3, 1.45, -0.05, 'fonce', [-0.4, 0.3]],
    ['br', -0.4, 4.3, 0.0, 0.14, 'normal', [0.1, 0.3]], ['eg', -4.0, -1.6, 0.0, 0, 'peur', [0.5, -0.2]],
    ['jp', 2.6, -3.2, 1.9, -0.05, 'normal', [-0.2, -0.4]],
  ];
  for (const [code, x, z, saut, ec, humeur, regard] of B) {
    scene.add(poser(ball(code, { humeur, regard }), x, z, saut, ec, x > 0 ? -0.12 : 0.12, 0, 0.3));
  }
  // la France vient de se faire ejecter
  const out = ball('fr', { humeur: 'peur', regard: [-0.5, 0.5] });
  out.position.set(5.6, 3.6, 2.2); out.rotation.set(0.5, -0.3, -0.7); scene.add(out);
  const tm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55 });
  for (let i = 1; i <= 5; i++) { const q = new THREE.Mesh(new THREE.SphereGeometry(0.34 - i * 0.045, 12, 10), tm); q.position.set(5.6 - i * 0.55, 3.6 - i * 0.42, 2.2 - i * 0.2); q.userData.noShadow = true; scene.add(q); }
  // VEXO sur son plot, au fond
  const plot = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.2, 4.4, 40), toy(0x7B5CFF)); plot.position.set(-3.4, -1.0, -8.6); scene.add(plot);
  const v = vexo({ humeur: 'wow', mainD: V(-1.05, 2.25, 0.3), mainG: V(1.1, 1.6, 0.75), doigtG: true, tete: [0.12, 0.3, -0.06] });
  v.position.set(-3.4, 1.2, -8.6); v.scale.setScalar(1.6); v.rotation.y = 0.3; scene.add(v);
  nuages(scene, [[-14, 9, -40, 2.4], [12, 13, -55, 3.0], [2, 6, -70, 2.6], [-22, 4, -60, 2.0]]);
  [[-16, -22, 4], [15, -30, 5], [24, -12, 3.4]].forEach(([x, z, r], i) => { // iles
    const il = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), toy(0x58C442, { roughness: 0.8, clearcoat: 0 })); il.scale.y = 0.5; il.position.set(x, -3.4, z); scene.add(il);
    scene.add(arbre(x, z, 1.3 + i * 0.2).translateY(-2.0 + r * 0.42));
  });
  const cam = new THREE.PerspectiveCamera(46, W / H, 0.1, 500);
  cam.position.set(0.6, 15.5, 22.5); cam.lookAt(0.2, 1.6, -2.2);
  return { cam, hud: `<div class="titre">WHO IS THE LAST<br>ONE STANDING?</div><div class="reste">5 LEFT</div>` };
}

// ---------- scene 3 : le drapeau cache ----------
function sceneCache(scene, t) {
  monde(scene, { fog: [40, 120] });
  const dm = canvasTex(256, 256, (g) => { g.fillStyle = '#FFE08A'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#FFC93C'; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128); });
  dm.wrapS = dm.wrapT = THREE.RepeatWrapping; dm.repeat.set(30, 30);
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), toy(0xffffff, { map: dm, roughness: 0.45 }));
  sol.rotation.x = -Math.PI / 2; sol.position.z = -30; scene.add(sol);
  collines(scene);
  for (const [x, z, s] of [[-5.5, -9, 1.5], [5.8, -11, 1.7], [-8.5, -16, 1.9], [8.5, -19, 2.0], [-3.8, -22, 1.6]]) scene.add(arbre(x, z, s));
  nuages(scene, [[-7, 13, -40, 2.0], [8, 16, -50, 2.4], [0, 20, -70, 3]]);
  fanions(scene, V(-7, 9.4, -6), V(7, 9.4, -6), 15);
  // colonne + balle a gratter
  const st = canvasTex(64, 256, (g) => { for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? '#fff' : '#2D7DF6'; g.fillRect(0, i * 64, 64, 64); } });
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.1, 3.3, 48), toy(0xffffff, { map: st })); col.position.set(1.0, 1.65, 0); scene.add(col);
  const pl = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.45, 0.28, 48), toy(0xE63946)); pl.position.set(1.0, 3.44, 0); scene.add(pl);
  const m = ball('ma', { r: 1.38, cache: true });
  m.position.set(1.0, 3.58 + 1.38 + 0.12 * Math.sin(t * 3), 0); m.rotation.set(0.05, -0.12, 0.06); scene.add(m);
  // etincelles autour
  const em = new THREE.MeshBasicMaterial({ color: 0xFFF3A0 });
  for (let i = 0; i < 9; i++) { const a = i * 0.7 + t; const q = new THREE.Mesh(new THREE.OctahedronGeometry(0.1 + (i % 3) * 0.05), em); q.position.set(1.0 + Math.cos(a) * 1.95, 5.0 + Math.sin(a * 1.3) * 1.5, Math.sin(a) * 0.9 + 0.5); q.userData.noShadow = true; scene.add(q); }
  // VEXO devant, qui montre la balle
  const v = vexo({ humeur: 'normal', mainD: V(-0.95, 1.15, 0.45), mainG: V(1.05, 2.5, 0.35), doigtG: true, tete: [-0.12, 0.3, -0.1] });
  v.position.set(-0.95, 0.1, 3.3); v.rotation.y = 0.3; scene.add(v);
  // deux curieux en bas a droite
  scene.add(poser(ball('ng', { r: 0.66, regard: [-0.4, 0.8] }), 1.75, 3.0, 0, 0.06, -0.15, -0.2, -0.22));
  scene.add(poser(ball('br', { r: 0.62, regard: [-0.5, 0.8], humeur: 'peur' }), 2.75, -1.2, 0.3, 0, 0.1, -0.2, -0.2));
  const cam = new THREE.PerspectiveCamera(44, W / H, 0.1, 400);
  cam.position.set(0.25, 3.5, 12.6); cam.lookAt(0.3, 3.15, 0);
  return { cam, hud: `<div class="titre">WHICH FLAG<br>IS HIDING?</div><div class="chrono"><b>3</b></div>` };
}

const SCENES = { route: sceneRoute, arene: sceneArene, cache: sceneCache };
window.renderScene = (nom, t = 0) => {
  const scene = new THREE.Scene();
  const { cam, hud } = SCENES[nom](scene, t);
  scene.traverse((o) => { if (o.isMesh && !o.userData.noShadow && !o.material.transparent) { o.castShadow = true; o.receiveShadow = true; } });
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = hud;
  return true;
};
Promise.all([...['ma', 'ng', 'br', 'eg', 'jp', 'fr'].map(loadFlag), document.fonts.load('100px ArchivoBlack')]).then(() => { window.pret = true; });

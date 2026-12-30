// VEXO Flag Quiz : monde 3D jouet (countryballs + VEXO), rendu en code avec three.js.
// Tout est pilote par le temps t (secondes) : une image fixe = renderScene(nom, t).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const F169 = new URLSearchParams(location.search).get('f') === '16x9'; // longues en horizontal
const W = F169 ? 1920 : 1080, H = F169 ? 1080 : 1920;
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
      const hs = humeur === 'parle' ? [50, 96, 130, 130, 96, 50] : [26, 44, 62, 62, 44, 26];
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
  vis.position.z = 0.535; vis.userData.noShadow = true; g.userData.vis = vis;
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
  sol.shadow.mapSize.set(o.ombre ?? 4096, o.ombre ?? 4096);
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

// =====================================================================
// JEU : « IF YOUR FLAG HAS... YOU FALL » (arene a trappes, un seul pays reste)
// =====================================================================
let EP, S, F, OUT, DUREE, VICT, RETOUR, NM, chuteDe, PAROLES, EVTS, HOOK = 3.0, RB = 1.05;
const MANCHE = 7.8, PENSE = 0.8, CHUTE = 5.8, FINALE = 9.3;
function initEpisode(ep) {
  if (ep.style === 'grille') return initGrille(ep);
  if (ep.style === 'son') return initSon(ep);
  if (ep.style === 'carte') return initCarte(ep);
  if (ep.style === 'vraifaux') return initVF(ep);
  EP = ep; EP.voix = EP.voix.map((d) => d / 1.08); NM = EP.manches.length;
  if (EP.direct) { // pas d'intro : la regle des la premiere image, premiere chute avant 4 s, balles plus grosses
    HOOK = 0; RB = 1.22;
    S = EP.manches.map((_, i) => (i === 0 ? 0 : 5.6 + (i - 1) * MANCHE)); F = S.map((s, i) => s + (i === 0 ? 3.8 : CHUTE));
  } else { S = EP.manches.map((_, i) => HOOK + i * MANCHE); F = S.map((s) => s + CHUTE); }
  OUT = S[NM - 1] + FINALE; DUREE = OUT + (EP.sortie ?? 4.5); VICT = F[NM - 1] + 1.6; RETOUR = DUREE - 1.3;
  chuteDe = {}; EP.manches.forEach((m, i) => m.tombent.forEach((c) => { chuteDe[c] = F[i]; }));
  // horaire des voix (meme regle de file d'attente que core/audio : une phrase attend la precedente)
  PAROLES = [];
  const dem = EP.direct ? [] : [[0.05, 0]]; S.forEach((s, i) => { dem.push([s, 1 + 2 * i]); dem.push([F[i] + 0.05, 2 + 2 * i]); }); dem.push([OUT + 0.1, 2 * NM + 1]);
  let fin = -1; for (const [t, l] of dem) { const d = Math.max(t, fin + 0.08); PAROLES.push({ t: d, ligne: l, fin: d + EP.voix[l] }); fin = d + EP.voix[l]; }
  EVTS = [{ t: 0, nom: 'apparition' }];
  S.forEach((s, i) => { EVTS.push({ t: s, nom: 'transition' }); const nt = Math.round(F[i] - s - PENSE); for (let k = 0; k < nt; k++) EVTS.push({ t: s + PENSE + k, nom: k === nt - 1 ? 'tic_final' : 'tic' }); EVTS.push({ t: F[i], nom: 'elimination' }); });
  EVTS.push({ t: VICT, nom: 'victoire' }, { t: OUT, nom: 'cta' });
  window.jeuInfo = { nom: EP.nom, duree: DUREE, evenements: EVTS, paroles: PAROLES };
}

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lisse = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const rebond = (x) => { x = clamp(x); const c = 1.70158; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
let J = null;
function construireJeu() {
  const scene = new THREE.Scene();
  monde(scene, { fog: [70, 170], ombre: 2048 });
  const eau = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), toy(0x1FA8F0, { roughness: 0.12, clearcoat: 1 }));
  eau.rotation.x = -Math.PI / 2; eau.position.y = -3.2; scene.add(eau);
  nuages(scene, [[-14, 9, -40, 2.4], [12, 13, -55, 3.0], [2, 6, -70, 2.6], [-22, 4, -60, 2.0], [40, 8, 10, 2.6], [-45, 10, 5, 3], [10, 9, 50, 2.8], [-20, 12, 45, 2.4]]);
  [[-16, -22, 4], [15, -30, 5], [26, -8, 3.4], [-28, 6, 4.2], [20, 24, 4.6], [-12, 30, 3.8]].forEach(([x, z, r], i) => {
    const il = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 20), toy(0x58C442, { roughness: 0.8, clearcoat: 0 })); il.scale.y = 0.5; il.position.set(x, -3.4, z); scene.add(il);
    scene.add(arbre(x, z, 1.3 + (i % 3) * 0.2).translateY(-2.0 + r * 0.42));
  });
  // moyeu central + pilier
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(1.72, 1.72, 0.7, 48), [toy(0xF2F4F8), toy(0xffffff), toy(0xC9D0DC)]); hub.position.y = -0.35; scene.add(hub);
  const lis = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.09, 10, 48), toy(ROUGE)); lis.rotation.x = Math.PI / 2; lis.position.y = 0.02; scene.add(lis);
  const pied = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 2.6, 3.2, 40), toy(0x2D7DF6)); pied.position.y = -2.3; scene.add(pied);
  // 8 trappes + 8 balles
  const R = 6.5, cols = [0xFFC93C, 0x2EC4B6, 0xFF8A3D, 0x7B5CFF, 0x8AC926, 0xFF5C8A, 0x4CC9F0, 0xF94144];
  const joueurs = EP.pays.map(([code, nom], k) => {
    const a0 = k * Math.PI / 4 + 0.014, a1 = (k + 1) * Math.PI / 4 - 0.014;
    const sh = new THREE.Shape(); sh.absarc(0, 0, R, a0, a1, false); sh.absarc(0, 0, 1.8, a1, a0, true);
    const tuile = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.55, bevelEnabled: true, bevelSize: 0.07, bevelThickness: 0.07, bevelSegments: 2, curveSegments: 18 }), toy(cols[k]));
    tuile.rotation.x = -Math.PI / 2; tuile.position.y = -0.62;
    const trappe = new THREE.Group(); trappe.add(tuile); scene.add(trappe);
    const th = (k + 0.5) * Math.PI / 4, x = 4.25 * Math.cos(th), z = -4.25 * Math.sin(th);
    const b = ball(code, { r: RB, regard: [0, 0.1] }), peur = ball(code, { r: RB, humeur: 'peur', regard: [0, -0.6] });
    peur.visible = false; scene.add(b, peur);
    // eclaboussure
    const anneau = new THREE.Mesh(new THREE.TorusGeometry(1, 0.12, 8, 40), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true }));
    anneau.rotation.x = Math.PI / 2; anneau.position.set(x, -3.12, z); anneau.visible = false; scene.add(anneau);
    const gouttes = [...Array(7)].map((_, i) => { const q = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), new THREE.MeshBasicMaterial({ color: 0xE8F7FF, transparent: true })); q.visible = false; q.userData.a = i * 0.9 + k; scene.add(q); return q; });
    return { code, nom, x, z, b, peur, trappe, anneau, gouttes, ph: k * 1.7, tc: chuteDe[code] ?? null };
  });
  // VEXO : 3 poses + bouche qui parle
  const poses = {
    repos: vexo({ humeur: 'normal', mainD: V(-0.95, 1.0, 0.35), mainG: V(0.95, 1.0, 0.35) }),
    annonce: vexo({ humeur: 'normal', mainD: V(-0.95, 1.1, 0.4), mainG: V(1.0, 2.6, 0.35), doigtG: true, tete: [-0.08, 0, 0.05] }),
    joie: vexo({ humeur: 'wow', mainD: V(-1.1, 2.5, 0.25), mainG: V(1.1, 2.5, 0.25), tete: [-0.15, 0, 0] }),
  };
  const bouches = { normal: visageTex('normal'), parle: visageTex('parle') };
  for (const p of Object.values(poses)) { p.scale.setScalar(1.05); scene.add(p); }
  // confettis
  const conf = [...Array(90)].map((_, i) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.16), new THREE.MeshBasicMaterial({ color: cols[i % 8], side: THREE.DoubleSide, transparent: true })); q.visible = false; scene.add(q); return q; });
  scene.traverse((o) => { if (o.isMesh && !o.userData.noShadow && !o.material.transparent) { o.castShadow = true; o.receiveShadow = true; } });
  const cam = new THREE.PerspectiveCamera(46, W / H, 0.1, 500);
  J = { scene, cam, joueurs, poses, bouches, conf };
}
function majJeu(t) {
  const { cam, joueurs, poses, bouches, conf } = J;
  const gagn = joueurs.find((j) => j.code === EP.gagnant);
  // camera : un tour complet pendant la video (la boucle retombe sur la premiere image), zoom sur le gagnant, secousse a chaque chute
  const a = -0.55 + 2 * Math.PI * t / DUREE;
  const z = lisse((t - VICT) / 1.2) * (1 - lisse((t - RETOUR) / 1.0));
  const pres = EP.direct ? 2.9 : 0, Rc = 19.6 - pres - (5.5 - pres) * z, hc = 13.6 - pres * 0.62 - (5 - pres * 0.62) * z;
  let sx = 0, sy = 0;
  for (const f of F) { const d = t - f - 0.55; if (d > 0 && d < 0.6) { const k = 0.28 * Math.exp(-6 * d); sx += k * Math.sin(d * 70); sy += k * Math.cos(d * 55); } }
  cam.position.set(Math.sin(a) * Rc + sx, hc + sy, Math.cos(a) * Rc);
  cam.lookAt(gagn.x * z * 0.7, 2.3 - 0.6 * z, gagn.z * z * 0.7);
  const mi = S.findIndex((s, i) => t >= s && t < (i < NM - 1 ? S[i + 1] : OUT));
  const pense = mi >= 0 && t >= S[mi] + PENSE && t < F[mi];
  for (const j of joueurs) {
    const lac = Math.atan2(cam.position.x - j.x, cam.position.z - j.z);
    const ret = j.tc !== null ? rebond((t - RETOUR - 0.25) / 0.7) : 0; // retour pour la boucle
    const d = j.tc === null ? -1 : t - j.tc;
    if (d < 0 || (j.tc !== null && t > RETOUR + 0.25)) { // en vie (ou revenu pour la boucle)
      const joie = F.some((f) => t > f + 0.5 && t < f + 1.9) || (j === gagn && t > VICT && t < RETOUR);
      const h = pense ? 0.1 * Math.abs(Math.sin(t * 13 + j.ph)) : joie ? (j === gagn && t > VICT ? 1.5 : 0.75) * Math.abs(Math.sin(t * 6 + j.ph)) : 0.22 * Math.abs(Math.sin(t * 4.2 + j.ph));
      const ec = h < 0.05 ? 0.1 : -0.03;
      poser(j.b, j.x + (pense ? 0.04 * Math.sin(t * 40 + j.ph) : 0), j.z, h, ec, 0.06 * Math.sin(t * 2 + j.ph), lac, 0.12);
      if (d >= 0) j.b.scale.multiplyScalar(Math.max(0.001, ret));
      j.b.visible = true; j.peur.visible = false;
      j.trappe.position.y = d >= 0 ? -12 * (1 - rebond((t - RETOUR) / 0.7)) : 0; j.trappe.rotation.z = 0;
      j.anneau.visible = false; j.gouttes.forEach((q) => { q.visible = false; });
    } else { // la trappe s'ouvre, la balle reste une fraction de seconde en l'air puis tombe
      j.trappe.position.y = -14 * Math.pow(clamp(d / 0.55), 2); j.trappe.rotation.z = 0.25 * clamp(d / 0.55);
      const tau = Math.max(0, d - 0.16), y = RB - 0.5 * 26 * tau * tau;
      j.b.visible = false; j.peur.visible = y > -3.6;
      j.peur.position.set(j.x, y + (d < 0.16 ? 0.12 * Math.sin(d * 60) : 0), j.z); j.peur.rotation.set(-0.25, lac, 0.5 * tau);
      j.peur.scale.set(RB * 0.94, RB * 1.12, RB * 0.94);
      const e = d - 0.74; // eclaboussure
      j.anneau.visible = e > 0 && e < 0.9;
      if (j.anneau.visible) { j.anneau.scale.setScalar(0.6 + 4 * e); j.anneau.material.opacity = 0.85 * (1 - e / 0.9); }
      j.gouttes.forEach((q, i) => { q.visible = e > 0 && e < 0.8; if (q.visible) { const an = q.userData.a; q.position.set(j.x + Math.cos(an) * 2.4 * e, -3.1 + 9 * e - 13 * e * e, j.z + Math.sin(an) * 2.4 * e); q.material.opacity = 1 - e / 0.8; } });
    }
  }
  // VEXO
  const parle = PAROLES.some((p) => t >= p.t && t < p.fin);
  const pose = F.some((f) => t > f + 0.2 && t < f + 1.8) || (t > VICT && t < OUT) ? 'joie' : parle ? 'annonce' : 'repos';
  for (const [n, p] of Object.entries(poses)) {
    p.visible = n === pose;
    p.position.set(0, 0.02 + 0.1 * Math.sin(t * 3.1) + 4.2 * z, 0); // s'envole pendant la victoire pour ne pas cacher le gagnant
    p.rotation.y = Math.atan2(cam.position.x, cam.position.z) + 0.12 * Math.sin(t * 1.3);
    if (n !== 'joie') p.userData.vis.material.map = parle && Math.floor(t * 9) % 2 ? bouches.parle : bouches.normal;
  }
  // confettis
  const tc = t - VICT;
  conf.forEach((q, i) => {
    q.visible = tc > 0 && tc < 3.6;
    if (!q.visible) return;
    const an = i * 2.4, r = 1 + (i % 7) * 0.75, v0 = 9 + (i % 5) * 1.6;
    q.position.set(gagn.x * 0.6 + Math.cos(an) * r * Math.min(1, tc * 1.4), 1 + v0 * tc - 3.3 * tc * tc, gagn.z * 0.6 + Math.sin(an) * r * Math.min(1, tc * 1.4));
    q.rotation.set(tc * 7 + i, tc * 5 + i * 2, i); q.material.opacity = clamp((3.6 - tc) * 2);
  });
}
// ---------- textes a l'ecran (canvas 2D par-dessus le rendu 3D) ----------
const sortie = document.createElement('canvas'); sortie.width = W; sortie.height = H;
const g2 = sortie.getContext('2d');
function txt(s, x, y, px, o = {}) {
  g2.save(); g2.translate(x, y); g2.scale(o.s ?? 1, o.s ?? 1); g2.rotate(o.rot ?? 0);
  g2.font = `${px}px ArchivoBlack`; g2.textAlign = o.align ?? 'center'; g2.textBaseline = 'middle'; g2.lineJoin = 'round';
  g2.fillStyle = '#10131A'; g2.fillText(s, 0, px * 0.1); g2.lineWidth = px * 0.22; g2.strokeStyle = '#10131A';
  g2.strokeText(s, 0, px * 0.1); g2.strokeText(s, 0, 0);
  g2.fillStyle = o.c ?? '#fff'; g2.fillText(s, 0, 0); g2.restore();
}
function puce(s, x, y, px, fond, o = {}) {
  g2.save(); g2.translate(x, y); g2.scale(o.s ?? 1, o.s ?? 1); g2.rotate(o.rot ?? 0);
  g2.font = `${px}px ArchivoBlack`; const w = g2.measureText(s).width + px * 0.9, h = px * 1.45;
  g2.fillStyle = '#10131A'; g2.beginPath(); g2.roundRect(-w / 2 - 12, -h / 2 - 12, w + 24, h + 24 + px * 0.12, h / 2 + 12); g2.fill();
  g2.fillStyle = '#fff'; g2.beginPath(); g2.roundRect(-w / 2, -h / 2, w, h, h / 2); g2.fill();
  g2.fillStyle = fond; g2.beginPath(); g2.roundRect(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20, h / 2 - 10); g2.fill();
  g2.fillStyle = o.c ?? '#fff'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText(s, 0, px * 0.06); g2.restore();
}
function hudJeu(t, o = {}) {
  const { cam, joueurs } = J;
  // nom du pays au-dessus de chaque balle encore en jeu
  for (const j of joueurs) {
    const d = j.tc === null ? -1 : t - j.tc;
    if (d >= 0 && t < RETOUR + 0.6) continue;
    const p = V(j.x, RB * 2 + 0.65, j.z).project(cam);
    txt(j.nom, (p.x * 0.5 + 0.5) * W, (-p.y * 0.5 + 0.5) * H, EP.direct ? 40 : 34);
  }
  if (o.couverture) { txt('WHICH FLAG', W / 2, 235, 128, { rot: -0.03 }); txt('SURVIVES?', W / 2, 375, 150, { c: '#FFD23F', rot: -0.03 }); return; }
  const reste = joueurs.filter((j) => j.tc === null || t < j.tc + 0.7 || t > RETOUR + 0.6).length;
  const mi = S.findIndex((s, i) => t >= s && t < (i < NM - 1 ? S[i + 1] : OUT));
  if (t < HOOK) {
    const k = rebond(t / 0.01 > 1 ? 1 : 1); // la premiere image est deja complete
    txt(EP.accroche[0], W / 2, 235, 124, { s: k }); txt(EP.accroche[1], W / 2, 370, 150, { s: k, c: '#FFD23F' });
    if (t > 1.3) puce('IS IT YOURS?', W / 2, 1420, 84, '#E63946', { s: rebond((t - 1.3) / 0.3) });
  } else if (mi >= 0) {
    const m = EP.manches[mi], ts = t - S[mi] + (EP.direct && mi === 0 ? 1 : 0), dur = F[mi] - S[mi] - PENSE;
    if (t < F[mi]) {
      txt(m.finale ? 'FINAL! IF YOUR FLAG HAS' : 'IF YOUR FLAG HAS', W / 2, 215, m.finale ? 66 : 78, { s: rebond(ts / 0.25) });
      puce(m.mot, W / 2, 365, m.mot.length > 9 ? 104 : 150, m.puce, { s: rebond((ts - 0.12) / 0.3), rot: -0.02 });
      if (ts > 0.5) txt('...YOU FALL!', W / 2, 520, 78, { c: '#FFD23F', s: rebond((ts - 0.5) / 0.25) });
      const tc0 = t - S[mi];
      if (tc0 >= PENSE) { // chrono (5 s, ou 3 s pour la premiere manche directe)
        const tau = tc0 - PENSE, n = Math.max(1, Math.round(dur) - Math.floor(tau)), fr = tau % 1, s = 1 + 0.22 * Math.exp(-9 * fr);
        g2.save(); g2.translate(W / 2, 1500); g2.scale(s, s);
        g2.fillStyle = '#10131A'; g2.beginPath(); g2.arc(0, 8, 128, 0, 7); g2.fill(); g2.beginPath(); g2.arc(0, 0, 128, 0, 7); g2.fill();
        g2.fillStyle = '#fff'; g2.beginPath(); g2.arc(0, 0, 112, 0, 7); g2.fill();
        g2.fillStyle = n <= 2 ? '#E63946' : '#2D7DF6'; g2.beginPath(); g2.moveTo(0, 0); g2.arc(0, 0, 98, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * (1 - tau / dur)); g2.closePath(); g2.fill();
        g2.restore(); txt(String(n), W / 2, 1504, 130, { s });
      }
    } else {
      const tf = t - F[mi];
      if (m.finale && t >= VICT) { txt(EP.nomGagnant, W / 2, 240, 150, { c: '#FFD23F', s: rebond((t - VICT) / 0.3) }); txt('SURVIVES!', W / 2, 395, 130, { s: rebond((t - VICT - 0.15) / 0.3) }); }
      else puce(m.out, W / 2, 300, m.out.length > 16 ? 76 : 92, '#E63946', { s: rebond(tf / 0.25), rot: -0.03 });
    }
  } else if (t >= OUT) {
    const to = t - OUT, fin = 1 - lisse((t - RETOUR - 0.5) / 0.5);
    g2.globalAlpha = fin;
    txt('WOULD YOUR FLAG', W / 2, 225, 96, { s: rebond(to / 0.25) }); txt('SURVIVE?', W / 2, 345, 140, { c: '#FFD23F', s: rebond((to - 0.1) / 0.3) });
    if (to > 0.6) { // bouton SUBSCRIBE rouge
      const s = rebond((to - 0.6) / 0.35) * (1 + 0.05 * Math.sin(to * 9));
      g2.save(); g2.translate(W / 2, 1385); g2.scale(s, s);
      g2.fillStyle = '#10131A'; g2.beginPath(); g2.roundRect(-342, -92, 684, 204, 60); g2.fill();
      g2.fillStyle = '#fff'; g2.beginPath(); g2.roundRect(-330, -80, 660, 160, 50); g2.fill();
      g2.fillStyle = '#FF0000'; g2.beginPath(); g2.roundRect(-318, -68, 636, 136, 40); g2.fill();
      g2.fillStyle = '#fff'; g2.font = '100px ArchivoBlack'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText('SUBSCRIBE', 0, 8); g2.restore();
      if (to > 1.3) txt('COMMENT YOUR COUNTRY', W / 2, 1540, 58, { s: rebond((to - 1.3) / 0.3) });
    }
    g2.globalAlpha = 1;
  }
  if (t >= HOOK && t < OUT) puce(`${reste} LEFT`, 170, 660, 56, '#FFD23F', { c: '#10131A' });
}
window.imageJeu = (t, o = {}) => {
  if (EP.style === 'grille') return imageGrilleT(t, o);
  if (EP.style === 'son') return imageSon(t, o);
  if (EP.style === 'carte') return imageCarte(t, o);
  if (EP.style === 'vraifaux') return imageVF(t, o);
  if (!J) construireJeu();
  majJeu(t);
  renderer.render(J.scene, J.cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  hudJeu(t, o);
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
};

// ---------- couverture moderne (fond sombre, neons, grosses balles, typo propre) ----------
window.couvertureModerne = (o = {}) => {
  const codes = o.codes ?? EP.pays.slice(0, 4).map((p) => p[0]);
  const scene = new THREE.Scene();
  scene.background = canvasTex(540, 960, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#070B1F'); gr.addColorStop(0.55, '#1B1150'); gr.addColorStop(1, '#070B1F');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (const [x, y, r, c] of [[270, 470, 420, 'rgba(124,92,255,0.55)'], [90, 700, 300, 'rgba(61,245,255,0.28)'], [470, 300, 280, 'rgba(255,60,120,0.30)']]) {
      const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, c); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, w, h);
    }
    g.strokeStyle = 'rgba(255,255,255,0.05)'; g.lineWidth = 1; // grille fine
    for (let i = 0; i < w; i += 36) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); }
    for (let j = 0; j < h; j += 36) { g.beginPath(); g.moveTo(0, j); g.lineTo(w, j); g.stroke(); }
  });
  scene.add(new THREE.HemisphereLight(0xCfd8ff, 0x1B1150, 1.25));
  const cle = new THREE.DirectionalLight(0xffffff, 2.3); cle.position.set(3, 6, 9); scene.add(cle);
  for (const [c, x, y, z] of [[0x3DF5FF, -7, 1, 2], [0xFF3C78, 7, 3, 1], [0x7B5CFF, 0, -6, 4]]) { const l = new THREE.PointLight(c, 260, 40); l.position.set(x, y, z); scene.add(l); }
  const P = [[-1.12, 0.5, 0, 0.98, 0.14, 'fonce', [0.3, -0.2]], [1.15, 0.05, 0.4, 0.98, -0.12, 'peur', [-0.3, 0.3]], [-1.2, -1.7, 0.7, 0.86, -0.1, 'peur', [0.2, 0.5]], [1.3, -2.05, 0.2, 0.8, 0.16, 'fonce', [-0.4, 0.2]]];
  codes.slice(0, 4).forEach((c, i) => {
    const [x, y, z, r, rz, humeur, regard] = P[i];
    const b = ball(c, { r, humeur, regard }); b.position.set(x, y, z); b.rotation.set(0.05, -x * 0.12, rz); scene.add(b);
    const halo = new THREE.Mesh(new THREE.RingGeometry(r * 1.08, r * 1.16, 64), new THREE.MeshBasicMaterial({ color: [0x3DF5FF, 0xFF3C78, 0xFFD23F, 0x7B5CFF][i], transparent: true, opacity: 0.9 }));
    halo.position.set(x, y, z - 0.6); scene.add(halo);
  });
  const v = vexo({ humeur: 'wow', mainD: V(-1.1, 2.45, 0.3), mainG: V(1.1, 2.45, 0.3), tete: [-0.1, 0, 0.04] });
  v.children[0].visible = false; v.position.set(0, -5.55, 3.2); v.scale.setScalar(0.95); scene.add(v);
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 100); cam.position.set(0, 0, 14.5); cam.lookAt(0, 0, 0);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  const T = (s, y, px, c) => { g2.save(); g2.translate(W / 2, y); g2.transform(1, 0, -0.12, 1, 0, 0); g2.font = `${px}px ArchivoBlack`; g2.textAlign = 'center'; g2.textBaseline = 'middle';
    g2.shadowColor = 'rgba(0,0,0,0.65)'; g2.shadowBlur = 34; g2.shadowOffsetY = 12; g2.fillStyle = c; g2.fillText(s, 0, 0); g2.restore(); };
  g2.save(); g2.font = '40px ArchivoBlack'; const tw = g2.measureText(o.tag ?? 'FLAG GAME').width + 70;
  g2.fillStyle = 'rgba(255,255,255,0.12)'; g2.strokeStyle = '#3DF5FF'; g2.lineWidth = 4; g2.beginPath(); g2.roundRect(W / 2 - tw / 2, 196, tw, 76, 38); g2.fill(); g2.stroke();
  g2.fillStyle = '#3DF5FF'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText(o.tag ?? 'FLAG GAME', W / 2, 237); g2.restore();
  const gr = g2.createLinearGradient(0, 430, 0, 600); gr.addColorStop(0, '#FFE873'); gr.addColorStop(1, '#FF9F1C');
  T(o.l1 ?? 'ONLY 1 FLAG', 372, 122, '#fff'); T(o.l2 ?? 'SURVIVES', 512, 158, gr);
  return sortie.toDataURL('image/jpeg', 0.94);
};
// ---------- style « grille » : 25 countryballs dans une carte, regle en haut, gros mot en bas ----------
const GRILLE = [['ch', 'SWITZERLAND'], ['sg', 'SINGAPORE'], ['vn', 'VIETNAM'], ['id', 'INDONESIA'], ['ar', 'ARGENTINA'], ['nl', 'NETHERLANDS'], ['au', 'AUSTRALIA'], ['se', 'SWEDEN'], ['my', 'MALAYSIA'], ['th', 'THAILAND'],
  ['gr', 'GREECE'], ['kr', 'SOUTH KOREA'], ['ca', 'CANADA'], ['fr', 'FRANCE'], ['jp', 'JAPAN'], ['ma', 'MOROCCO'], ['co', 'COLOMBIA'], ['ph', 'PHILIPPINES'], ['de', 'GERMANY'], ['no', 'NORWAY'],
  ['pl', 'POLAND'], ['gb', 'UK'], ['eg', 'EGYPT'], ['ng', 'NIGERIA'], ['br', 'BRAZIL']];
window.imageGrille = async (o = {}) => {
  await Promise.all(GRILLE.filter((p) => !IMG[p[0]]).map((p) => loadFlag(p[0])));
  const out = o.out ?? [], CX = 70, CY = 455, CW = 940, CH = 900, R = 62;
  const scene = new THREE.Scene();
  scene.background = canvasTex(W, H, (g) => {
    const bandes = [['#FF7FA8', 0], ['#FF9DBB', 300], ['#FFC9D9', 430], ['#8FE3D0', 1340], ['#5FD0C0', 1470], ['#FFE27A', 1600], ['#FFC93C', 1760]];
    bandes.forEach(([c, y], i) => { g.fillStyle = c; g.fillRect(0, y, W, (bandes[i + 1]?.[1] ?? H) - y); });
    g.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 26; i++) { g.beginPath(); g.arc((i * 211) % W, 40 + ((i * 137) % 400), 5 + (i % 4) * 3, 0, 7); g.fill(); }
    g.fillStyle = '#10131A'; g.beginPath(); g.roundRect(CX - 12, CY - 12, CW + 24, CH + 40, 58); g.fill();
    g.fillStyle = '#FFFDF6'; g.beginPath(); g.roundRect(CX, CY, CW, CH, 46); g.fill();
  });
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d0c8, 1.7));
  const l = new THREE.DirectionalLight(0xffffff, 2.0); l.position.set(-300, 500, 900); scene.add(l);
  const pos = (i) => [CX + (i % 5 + 0.5) * CW / 5, CY + 26 + (Math.floor(i / 5) + 0.44) * (CH - 30) / 5];
  GRILLE.forEach(([c], i) => {
    const [px, py] = pos(i), k = out.indexOf(c), o2 = k >= 0;
    const b = ball(c, { r: R, humeur: o2 ? 'peur' : 'normal', regard: o2 ? [0, -0.7] : [((i * 7) % 5 - 2) * 0.18, 0.15] });
    b.position.set(px - 540 + (o2 ? (k - 1) * 30 : 0), 960 - py - (o2 ? 60 + k * 26 : 0), o2 ? 200 : 0);
    b.rotation.set(0.05, 0, o2 ? 0.45 - k * 0.4 : ((i * 3) % 5 - 2) * 0.03); if (o2) b.scale.setScalar(R * 1.12);
    scene.add(b);
  });
  const v = vexo({ humeur: o.humeurVexo ?? 'normal', mainD: V(-0.95, 1.1, 0.4), mainG: V(1.05, 2.5, 0.35), doigtG: true, tete: [-0.05, 0.25, 0.05] });
  v.children[0].visible = false; v.scale.setScalar(64); v.position.set(145 - 540, 960 - 425, 300); v.rotation.y = 0.35; scene.add(v);
  const cam = new THREE.OrthographicCamera(-540, 540, 960, -960, 1, 4000); cam.position.set(0, 0, 2000); cam.lookAt(0, 0, 0);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  g2.textAlign = 'center'; g2.textBaseline = 'middle';
  GRILLE.forEach(([c, nom], i) => { // noms sous les balles, croix rouge sur les elimines
    const [px, py] = pos(i);
    g2.font = `${nom.length > 10 ? 19 : 22}px ArchivoBlack`; g2.fillStyle = out.includes(c) ? '#B9BEC8' : '#10131A'; g2.fillText(nom, px, py + R + 20);
    if (out.includes(c)) { g2.strokeStyle = 'rgba(16,19,26,0.16)'; g2.lineWidth = 5; g2.setLineDash([12, 10]); g2.beginPath(); g2.arc(px, py, R, 0, 7); g2.stroke(); g2.setLineDash([]); }
  });
  txt(o.titre ?? 'WILL YOUR FLAG SURVIVE?', 540, 150, 58);
  if (o.regle) puce(o.regle, 640, 300, 88, o.couleur ?? '#10131A', { rot: -0.02 });
  if (o.reste) puce(`${o.reste} LEFT`, 900, 405, 40, '#FFD23F', { c: '#10131A' });
  if (o.mot) txt(o.mot, 540, 1500, 170, { c: o.cmot ?? '#fff' });
  if (o.chrono) { g2.save(); g2.translate(540, 1730);
    g2.fillStyle = '#10131A'; g2.beginPath(); g2.arc(0, 8, 96, 0, 7); g2.fill(); g2.beginPath(); g2.arc(0, 0, 96, 0, 7); g2.fill();
    g2.fillStyle = '#fff'; g2.beginPath(); g2.arc(0, 0, 84, 0, 7); g2.fill();
    g2.fillStyle = '#E63946'; g2.beginPath(); g2.moveTo(0, 0); g2.arc(0, 0, 72, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * 0.6); g2.closePath(); g2.fill(); g2.restore(); txt(String(o.chrono), 540, 1733, 98); }
  return sortie.toDataURL('image/jpeg', 0.93);
};
// ---------- jeu « grille » anime : 25 countryballs, une regle par manche, les pays tombent de la carte ----------
let GR = null;
function initGrille(ep) {
  EP = ep; const d = ep.voix.map((x) => x / (ep.tempo ?? 1.08)), n = ep.manches.length, pense = ep.pense ?? 3;
  const S = [], A = [], Fg = [], E = []; PAROLES = []; EVTS = [{ t: 0, nom: 'apparition' }];
  let t = 0;
  ep.manches.forEach((m, i) => {
    S[i] = t; if (i) EVTS.push({ t, nom: 'transition' });
    PAROLES.push({ t: t + (i ? 0.05 : 0), ligne: m.la, fin: t + 0.05 + d[m.la] });
    A[i] = t + 0.05 + d[m.la]; for (let k = 0; k < pense; k++) EVTS.push({ t: A[i] + k, nom: k === pense - 1 ? 'tic_final' : 'tic' });
    Fg[i] = A[i] + pense; EVTS.push({ t: Fg[i], nom: 'elimination' });
    let e = Fg[i] + 1.25;
    if (m.lo != null) { PAROLES.push({ t: Fg[i] + 0.12, ligne: m.lo, fin: Fg[i] + 0.12 + d[m.lo] }); e = Math.max(e, Fg[i] + 0.12 + d[m.lo] + 0.2); }
    E[i] = e; t = e;
  });
  OUT = t; VICT = Fg[n - 1] + 0.5; EVTS.push({ t: VICT, nom: 'victoire' }, { t: OUT, nom: 'cta' });
  PAROLES.push({ t: OUT + 0.1, ligne: ep.ligneFin, fin: OUT + 0.1 + d[ep.ligneFin] });
  DUREE = Math.round((OUT + 0.1 + d[ep.ligneFin] + 0.7) * 30) / 30; RETOUR = DUREE - 1.0;
  for (const p of PAROLES) { // mots de la ligne, repartis sur sa duree (plus long = plus de temps)
    const mots = ep.lignes[p.ligne].split(' '), w = mots.map((x) => x.length + 2 + (/[.!?]$/.test(x) ? 3 : 0)), tot = w.reduce((a, b) => a + b, 0);
    let c = p.t; p.mots = mots.map((x, i) => { const a = c; c += (p.fin - p.t) * w[i] / tot; return { a, m: x.replace(/[.,]/g, '').toUpperCase() }; });
  }
  window.jeuInfo = { nom: ep.nom, duree: DUREE, tempo: ep.tempo ?? 1.08, evenements: EVTS, paroles: PAROLES.map(({ t, ligne, fin }) => ({ t, ligne, fin })) };
  GR = { S, A, F: Fg, E, n };
}
function construireGrille() {
  const CX = 70, CY = 455, CW = 940, CH = 900, R = 62;
  const scene = new THREE.Scene();
  scene.background = canvasTex(W, H, (g) => {
    const bandes = [['#FF7FA8', 0], ['#FF9DBB', 300], ['#FFC9D9', 430], ['#8FE3D0', 1340], ['#5FD0C0', 1470], ['#FFE27A', 1600], ['#FFC93C', 1760]];
    bandes.forEach(([c, y], i) => { g.fillStyle = c; g.fillRect(0, y, W, (bandes[i + 1]?.[1] ?? H) - y); });
    g.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 26; i++) { g.beginPath(); g.arc((i * 211) % W, 40 + ((i * 137) % 400), 5 + (i % 4) * 3, 0, 7); g.fill(); }
    g.fillStyle = '#10131A'; g.beginPath(); g.roundRect(CX - 12, CY - 12, CW + 24, CH + 40, 58); g.fill();
    g.fillStyle = '#FFFDF6'; g.beginPath(); g.roundRect(CX, CY, CW, CH, 46); g.fill();
  });
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d0c8, 1.7));
  const l = new THREE.DirectionalLight(0xffffff, 2.0); l.position.set(-300, 500, 900); scene.add(l);
  const tour = {}; EP.manches.forEach((m, i) => m.tombent.forEach((c, k) => { tour[c] = [i, k]; }));
  const J = EP.pays.map(([code, nom], i) => {
    const px = CX + (i % 5 + 0.5) * CW / 5, py = CY + 26 + (Math.floor(i / 5) + 0.44) * (CH - 30) / 5;
    const b = ball(code, { r: R, regard: [((i * 7) % 5 - 2) * 0.18, 0.15] }), p = ball(code, { r: R, humeur: 'peur', regard: [0, -0.7] });
    p.visible = false; scene.add(b, p);
    const tr = tour[code];
    return { code, nom, px, py, b, p, ph: i * 1.37, tc: tr ? GR.F[tr[0]] + tr[1] * 0.07 : null, dir: (i % 5 < 2 ? -1 : i % 5 > 2 ? 1 : (i % 2 ? 1 : -1)) };
  });
  const mk = (o) => { const v = vexo(o); v.children[0].visible = false; v.scale.setScalar(64); v.rotation.y = 0.35; scene.add(v); return v; };
  const poses = {
    repos: mk({ humeur: 'normal', mainD: V(-0.95, 1.0, 0.35), mainG: V(0.95, 1.0, 0.35), tete: [-0.05, 0.25, 0.05] }),
    annonce: mk({ humeur: 'normal', mainD: V(-0.95, 1.1, 0.4), mainG: V(1.05, 2.5, 0.35), doigtG: true, tete: [-0.05, 0.25, 0.05] }),
    joie: mk({ humeur: 'wow', mainD: V(-1.1, 2.5, 0.25), mainG: V(1.1, 2.5, 0.25), tete: [-0.12, 0.2, 0] }),
  };
  const cam = new THREE.OrthographicCamera(-540, 540, 960, -960, 1, 4000); cam.position.set(0, 0, 2000); cam.lookAt(0, 0, 0);
  GR.sc = { scene, cam, J, poses, bouches: { normal: visageTex('normal'), parle: visageTex('parle') }, R, gagn: J.find((j) => j.code === EP.gagnant) };
}
function imageGrilleT(t, o = {}) {
  if (!GR.sc) construireGrille();
  const { scene, cam, J, poses, bouches, R, gagn } = GR.sc, { S, A, F: Fg, E, n } = GR;
  const mi = Math.max(0, S.findIndex((s, i) => t >= s && t < E[i])), enJeu = t < OUT;
  const m = EP.manches[t >= OUT ? n - 1 : mi];
  const vz = lisse((t - VICT) / 0.6) * (1 - lisse((t - RETOUR) / 0.6)); // le gagnant vient au centre
  for (const j of J) {
    const d = j.tc === null ? -1 : t - j.tc, revenu = j.tc !== null && t > RETOUR + 0.1;
    let x = j.px - 540, y = 960 - j.py;
    if (d < 0 || revenu) {
      const joie = Fg.some((f) => t > f + 0.3 && t < f + 1.2);
      y += joie ? 22 * Math.abs(Math.sin((t + j.ph) * 9)) : 4 * Math.sin(t * 3 + j.ph);
      let sc = R, z = 0;
      if (j === gagn && vz > 0) { x += (0 - x) * vz; y += (960 - 900 - y) * vz + vz * 40 * Math.abs(Math.sin(t * 7)); sc = R * (1 + 1.9 * vz); z = 500; }
      if (revenu) sc *= Math.max(0.001, rebond((t - RETOUR - 0.1 - (j.ph % 0.3)) / 0.5));
      j.b.visible = true; j.p.visible = false; j.b.position.set(x, y, z); j.b.scale.setScalar(sc); j.b.rotation.set(0.05, 0, 0.05 * Math.sin(t * 2 + j.ph));
    } else {
      const tau = Math.max(0, d - 0.2);
      j.b.visible = false; j.p.visible = y - 0.5 * 5600 * tau * tau > -1150;
      j.p.position.set(x + (d < 0.2 ? 7 * Math.sin(d * 90) : j.dir * 170 * tau), y - 0.5 * 5600 * tau * tau + (tau > 0 ? 520 * tau : 0), 300);
      j.p.rotation.set(0.05, 0, j.dir * -3.2 * tau); j.p.scale.setScalar(R * 1.1);
    }
  }
  const pa = PAROLES.find((p) => t >= p.t && t < p.fin);
  const pose = Fg.some((f) => t > f + 0.1 && t < f + 1.3) || (t > VICT && t < OUT) ? 'joie' : pa ? 'annonce' : 'repos';
  for (const [nm, p] of Object.entries(poses)) {
    p.visible = nm === pose; p.position.set(145 - 540, 960 - 425 + 6 * Math.sin(t * 3.1), 300);
    if (nm !== 'joie') p.userData.vis.material.map = pa && Math.floor(t * 9) % 2 ? bouches.parle : bouches.normal;
  }
  if (o.couverture) for (const p of Object.values(poses)) p.visible = false;
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  g2.textAlign = 'center'; g2.textBaseline = 'middle';
  let reste = 0;
  for (const j of J) { // noms, emplacements vides
    const parti = j.tc !== null && t >= j.tc && t <= RETOUR + 0.1; if (!parti) reste++;
    if (j === gagn && vz > 0.05) continue;
    if (vz > 0.05 && Math.hypot(j.px - 540, j.py - 900) < R * 3.3) continue; // rien d'ecrit par-dessus le gagnant
    g2.font = `${j.nom.length > 10 ? 19 : 22}px ArchivoBlack`; g2.fillStyle = parti ? '#C3C7D0' : '#10131A'; g2.fillText(j.nom, j.px, j.py + R + 20);
    if (parti) { g2.strokeStyle = 'rgba(16,19,26,0.15)'; g2.lineWidth = 5; g2.setLineDash([12, 10]); g2.beginPath(); g2.arc(j.px, j.py, R, 0, 7); g2.stroke(); g2.setLineDash([]); }
  }
  if (o.couverture) { txt('WILL YOUR FLAG', 540, 150, 92); txt('SURVIVE?', 540, 300, 150, { c: '#FFD23F' }); return sortie.toDataURL('image/jpeg', o.q ?? 0.93); }
  txt(EP.titre, 540, 150, 58);
  const ts = t - (enJeu ? S[mi] : OUT), sorti = enJeu && t >= Fg[mi];
  if (enJeu) puce(`${m.regle} = OUT`, 640, 300, m.regle.length > 7 ? 66 : 88, sorti ? '#E63946' : m.puce, { c: sorti ? '#fff' : (m.ctexte ?? '#fff'), rot: -0.02, s: mi === 0 && t < 1 ? 1 : rebond(ts / 0.25) });
  puce(`${reste} LEFT`, 900, 405, 40, '#FFD23F', { c: '#10131A' });
  if (pa && t < OUT) { // gros mot qui suit la voix
    const k = pa.mots.filter((q) => q.a <= t).length - 1, q = pa.mots[Math.max(0, k)];
    const px = q.m.length > 9 ? 112 : q.m.length > 6 ? 140 : 170;
    txt(q.m, 540, 1500, px, { c: /OUT|GONE|BYE|FALLS/.test(q.m) ? '#FF5A4F' : /SURVIVES/.test(q.m) ? '#FFD23F' : '#fff', s: 0.82 + 0.18 * rebond((t - q.a) / 0.12) });
  }
  if (enJeu && t >= A[mi] && t < Fg[mi]) { // chrono
    const tau = t - A[mi], dur = Fg[mi] - A[mi], nn = Math.max(1, Math.ceil(dur - tau)), s = 1 + 0.2 * Math.exp(-9 * (tau % 1));
    g2.save(); g2.translate(540, 1730); g2.scale(s, s);
    g2.fillStyle = '#10131A'; g2.beginPath(); g2.arc(0, 8, 96, 0, 7); g2.fill(); g2.beginPath(); g2.arc(0, 0, 96, 0, 7); g2.fill();
    g2.fillStyle = '#fff'; g2.beginPath(); g2.arc(0, 0, 84, 0, 7); g2.fill();
    g2.fillStyle = '#E63946'; g2.beginPath(); g2.moveTo(0, 0); g2.arc(0, 0, 72, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * (1 - tau / dur)); g2.closePath(); g2.fill(); g2.restore();
    txt(String(nn), 540, 1733, 98, { s });
  }
  if (t > VICT && t < RETOUR) { // confettis
    const tc = t - VICT, cols = ['#E63946', '#FFD23F', '#2EC4B6', '#7B5CFF', '#FF8A3D', '#4CC9F0'];
    for (let i = 0; i < 70; i++) { const x = (i * 197) % W, v0 = 500 + (i % 7) * 90, y = -60 + v0 * ((tc + i * 0.045) % 2.6) + 40 * Math.sin(tc * 5 + i);
      g2.save(); g2.translate(x + 30 * Math.sin(tc * 3 + i), y); g2.rotate(tc * 6 + i); g2.fillStyle = cols[i % 6]; g2.fillRect(-11, -6, 22, 12); g2.restore(); }
  }
  if (t >= OUT) { // fin : question + bouton SUBSCRIBE
    const to = t - OUT, fin = 1 - lisse((t - RETOUR - 0.3) / 0.5);
    g2.globalAlpha = fin;
    txt('WOULD YOUR', 540, 1440, 96, { s: rebond(to / 0.25) }); txt('FLAG SURVIVE?', 540, 1555, 104, { c: '#FFD23F', s: rebond((to - 0.1) / 0.25) });
    if (to > 0.5) { const s = rebond((to - 0.5) / 0.35) * (1 + 0.05 * Math.sin(to * 9));
      g2.save(); g2.translate(540, 1150); g2.scale(s, s);
      g2.fillStyle = '#10131A'; g2.beginPath(); g2.roundRect(-342, -92, 684, 204, 60); g2.fill();
      g2.fillStyle = '#fff'; g2.beginPath(); g2.roundRect(-330, -80, 660, 160, 50); g2.fill();
      g2.fillStyle = '#FF0000'; g2.beginPath(); g2.roundRect(-318, -68, 636, 136, 40); g2.fill();
      g2.fillStyle = '#fff'; g2.font = '100px ArchivoBlack'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText('SUBSCRIBE', 0, 8); g2.restore();
      if (to > 1.1) txt('COMMENT YOUR COUNTRY', 540, 1290, 56, { s: rebond((to - 1.1) / 0.3) }); }
    g2.globalAlpha = 1;
  }
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}
// ---------- jeu « devine le drapeau a son son » : un point lumineux dessine le drapeau, la note suit sa hauteur ----------
let SN = null;
async function tracerDrapeau(code) { // contours du drapeau (fichier flag-icons 4x3), en points 0..1
  const txt = await (await fetch(`node_modules/flag-icons/flags/4x3/${code}.svg`)).text();
  const svg = document.importNode(new DOMParser().parseFromString(txt, 'image/svg+xml').documentElement, true);
  svg.setAttribute('width', 640); svg.setAttribute('height', 480); svg.style.cssText = 'position:absolute;left:-9999px;top:0';
  for (let k = 0; k < 6; k++) for (const u of [...svg.querySelectorAll('use')]) { // copies <use> : remplacees par de vrais traits
    const h = (u.getAttribute('href') ?? u.getAttribute('xlink:href') ?? '').slice(1), src = h && [...svg.querySelectorAll('[id]')].find((e) => e.id === h); if (!src || src.contains(u)) { u.remove(); continue; }
    const G0 = document.createElementNS('http://www.w3.org/2000/svg', 'g'), tf = u.getAttribute('transform') ?? '';
    G0.setAttribute('transform', `${tf} translate(${parseFloat(u.getAttribute('x') ?? 0) || 0} ${parseFloat(u.getAttribute('y') ?? 0) || 0})`); const c = src.cloneNode(true); c.removeAttribute('id'); G0.appendChild(c); u.replaceWith(G0);
  }
  document.body.appendChild(svg);
  const polys = [];
  for (const e of svg.querySelectorAll('path,rect,circle,ellipse,polygon,polyline,line')) {
    if (e.closest('defs,clipPath,mask')) continue;
    const m = e.getCTM(), ech = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1, L = e.getTotalLength(); if (!(L * ech > 12)) continue;
    const pts = []; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (let d = 0; d <= L; d += 3 / ech) { const p = e.getPointAtLength(d).matrixTransform(m); const x = clamp(p.x / 640), y = clamp(p.y / 480); pts.push([x, y]); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    // on ne dessine pas ce qui longe le bord du drapeau (le cadre de la carte le montre deja)
    const bord = (p) => p[0] < 0.006 || p[0] > 0.994 || p[1] < 0.006 || p[1] > 0.994;
    let cur = [];
    const pousse = () => { if (cur.length > 3) { const a = cur[0], z = cur[cur.length - 1]; const pres = (u, v) => Math.hypot(u[0] - v[0], u[1] - v[1]) < 0.012;
      if (!polys.some((q) => Math.abs(q.length - cur.length) < 6 && ((pres(q[0], a) && pres(q[q.length - 1], z)) || (pres(q[0], z) && pres(q[q.length - 1], a))))) polys.push(cur); } cur = []; };
    for (let i = 0; i < pts.length; i++) {
      if (bord(pts[i])) { pousse(); continue; }
      if (cur.length && Math.hypot((pts[i][0] - cur[cur.length - 1][0]) * 640, (pts[i][1] - cur[cur.length - 1][1]) * 480) > 14) pousse();
      cur.push(pts[i]);
    }
    pousse();
  }
  svg.remove();
  const img = await new Promise((ok) => { const im = new Image(); im.onload = () => ok(im); im.src = `node_modules/flag-icons/flags/4x3/${code}.svg`; });
  let n = 0; for (const p of polys) n += p.length;
  return { polys, n, img };
}
const SON_T = { trace: 4.7, chrono: 5, rev: 2.4, fin: 4.2, carte: 2.4 };
async function initSon(ep) {
  EP = ep; const n = ep.manches.length, tr = {};
  for (const m of ep.manches) for (const c of [m.code, ...(m.montre ?? [])]) if (!tr[c]) tr[c] = await tracerDrapeau(c);
  PAROLES = []; EVTS = [{ t: 0, nom: 'apparition' }]; const tons = [], SEG = [];
  let t = 0;
  const dit = (tt, f, d = 1.5) => PAROLES.push({ t: tt, fichier: f.includes('/') ? `../redkop/voix/${f}` : `../redkop/voix/${f}.ogg`, fin: tt + d });
  if (ep.intro) { SEG.push({ type: 'intro', t0: 0, t1: ep.intro }); (ep.voixIntro ?? []).forEach((f, k) => dit(0.1 + k * 1.35, f, 1.3)); t = ep.intro; }
  ep.manches.forEach((m, i) => {
    if (m.carte) { SEG.push({ type: 'carte', t0: t, t1: t + SON_T.carte, m, i }); EVTS.push({ t, nom: 'niveau_suivant' }); dit(t + 0.15, m.carte.voix); t += SON_T.carte; }
    SEG.push({ type: 'q', t0: t, t1: t + SON_T.chrono + (m.muet ?? SON_T.rev), m, i });
    if (i) EVTS.push({ t, nom: 'transition', gain: 0.6 });
    if (m.voixDebut) dit(t + 0.05, m.voixDebut);
    for (let k = 0; k < SON_T.chrono; k++) EVTS.push({ t: t + k, nom: k === SON_T.chrono - 1 ? 'tic_final' : 'tic', gain: 0.4 });
    EVTS.push({ t: t + SON_T.chrono, nom: m.muet ? 'suspense' : 'bonne_reponse' });
    if (m.muet) dit(t + SON_T.chrono + 0.1, m.voixMuet, 2.8); // derniere manche : jamais de reponse
    if (m.voixRep) dit(t + SON_T.chrono + 0.15, m.voixRep);
    // hauteur du point, 60 fois par seconde, pour fabriquer la note
    const T = tr[m.code], ys = [], all = T.polys.flat(), sauts = new Set(); let c = 0; for (const p of T.polys) { sauts.add(c); c += p.length; }
    for (let k = 0; k <= SON_T.trace * 60; k++) { const idx = Math.min(all.length - 1, Math.floor(k / (SON_T.trace * 60) * all.length)); ys.push(sauts.has(idx) && k && T.polys.length < 40 ? null : Math.round(all[idx][1] * 1000) / 1000); }
    tons.push({ t: t + 0.15, dt: 1 / 60, ys });
    t += SON_T.chrono + (m.muet ?? SON_T.rev);
  });
  (ep.relances ?? []).forEach((q) => { dit(q.t, q.voix, 1); EVTS.push({ t: q.t, nom: 'cta' }); });
  const muet = ep.manches[n - 1].muet; OUT = t; if (!muet) EVTS.push({ t: OUT, nom: 'cta' });
  const fin = muet ? 0 : ep.format === '16x9' ? 6 : SON_T.fin;
  if (!muet) SEG.push({ type: 'fin', t0: OUT, t1: OUT + fin });
  if (ep.voixFin) dit(OUT + 0.2, ep.voixFin);
  DUREE = OUT + fin; RETOUR = DUREE - 0.8;
  window.jeuInfo = { nom: ep.nom, duree: DUREE, evenements: EVTS, paroles: PAROLES, tons, musique: 0.2 };
  SN = { tr, n, SEG };
}
function fondVif(g, t) { // fond qui frappe l'oeil : degrade violet / rose / orange, halos neon qui bougent, trame de points
  const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#3D12E8'); gr.addColorStop(0.38, '#A413F5'); gr.addColorStop(0.7, '#FF2A8D'); gr.addColorStop(1, '#FF7A1A');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const M = Math.max(W, H);
  [['0,229,255', 0.13, 0.0, 0.42], ['255,230,0', 0.11, 1.9, 0.36], ['255,45,141', 0.09, 3.7, 0.5], ['120,60,255', 0.16, 5.1, 0.55]].forEach(([c, v, ph, r], i) => {
    const x = W * (0.5 + 0.46 * Math.sin(t * v + ph)), y = H * (0.5 + 0.46 * Math.cos(t * v * 1.3 + ph * 1.7)), rg = g.createRadialGradient(x, y, 0, x, y, M * r);
    rg.addColorStop(0, `rgba(${c},0.5)`); rg.addColorStop(1, `rgba(${c},0)`); g.fillStyle = rg; g.fillRect(0, 0, W, H);
  });
}
function construireSon() {
  const scene = new THREE.Scene(), L = W > H;
  const trame = document.createElement('canvas'); trame.width = W; trame.height = H; // trame de points, dessinee une fois
  { const g = trame.getContext('2d'); for (let y = 0; y < H; y += 30) for (let x = (y / 30) % 2 ? 15 : 0; x < W; x += 30) { const k = 0.5 + 0.5 * Math.sin(x * 0.004 + y * 0.006); g.fillStyle = `rgba(255,255,255,${0.05 + 0.09 * k})`; g.beginPath(); g.arc(x, y, 1.5 + 3 * k, 0, 7); g.fill(); }
    const vg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75); vg.addColorStop(0, 'rgba(10,0,40,0)'); vg.addColorStop(1, 'rgba(10,0,40,0.5)'); g.fillStyle = vg; g.fillRect(0, 0, W, H); }
  const dyn = document.createElement('canvas'); dyn.width = W; dyn.height = H;
  const tex = new THREE.CanvasTexture(dyn); tex.colorSpace = THREE.SRGBColorSpace; scene.background = tex;
  scene.add(new THREE.HemisphereLight(0xffffff, 0xc8a0ff, 1.7));
  const l = new THREE.DirectionalLight(0xffffff, 2.0); l.position.set(-300, 500, 900); scene.add(l);
  const mk = (o) => { const v = vexo(o); v.children[0].visible = false; scene.add(v); return v; };
  const poses = { repos: mk({ humeur: 'normal', mainD: V(-0.95, 1.0, 0.35), mainG: V(1.05, 2.4, 0.35), doigtG: true, tete: [-0.05, 0.2, 0.05] }), joie: mk({ humeur: 'content', mainD: V(-1.1, 2.5, 0.25), mainG: V(1.1, 2.5, 0.25), tete: [-0.1, 0.15, 0] }) };
  const cam = new THREE.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, 1, 4000); cam.position.set(0, 0, 2000); cam.lookAt(0, 0, 0);
  // mise en page : vertical (Short) ou horizontal (longue)
  const P = L ? { C: { x: 100, y: 200, w: 960, h: 720 }, bx: [1215, 1490, 1765], by: 590, RB: 96, ny: 722, chr: [1560, 890], t1: [1490, 262, 62], t2: [1490, 346, 74], vexo: [1140, 1050, 56], pill: [100, 92], cpt: [1820, 94], bar: [100, 150, 1720] }
    : { C: { x: 80, y: 500, w: 920, h: 690 }, bx: [250, 540, 830], by: 1420, RB: 104, ny: 1560, chr: [540, 1750], t1: [620, 288, 76], t2: [620, 388, 88], vexo: [150, 498, 60], pill: [60, 120], cpt: [1020, 122], bar: [60, 180, 960] };
  SN.sc = { scene, cam, trame, dyn, tex, poses, P, L, bq: -1, balles: [], bouches: { normal: visageTex('normal'), parle: visageTex('parle') } };
}
function imageSon(t, o = {}) {
  if (!SN.sc) construireSon();
  const S = SN.sc, { scene, cam, trame, dyn, tex, poses, P, L, bouches } = S, { tr, n, SEG } = SN;
  const seg = o.couverture ? SEG.find((s) => s.type === 'q') : (SEG.find((s) => t >= s.t0 && t < s.t1) ?? SEG[SEG.length - 1]);
  const m = seg.m ?? EP.manches[0], ts = t - seg.t0, estQ = seg.type === 'q', rev = estQ && ts >= SON_T.chrono && !o.couverture && !m.muet, dem = estQ && m.muet && ts >= SON_T.chrono, tr2 = ts - SON_T.chrono, fin = seg.type === 'fin';
  const C = P.C, I = { x: C.x + 46, y: C.y + 46, w: C.w - 92, h: C.h - 92 };
  const g = dyn.getContext('2d'); fondVif(g, t); g.drawImage(trame, 0, 0);
  if (estQ || fin) { // carte sombre a bord neon
    g.save(); g.shadowColor = '#00E5FF'; g.shadowBlur = 40; g.fillStyle = '#070818'; g.beginPath(); g.roundRect(C.x, C.y, C.w, C.h, 38); g.fill(); g.restore();
    g.strokeStyle = '#7CF3FF'; g.lineWidth = 5; g.beginPath(); g.roundRect(C.x, C.y, C.w, C.h, 38); g.stroke();
  }
  if (estQ) {
    const T = tr[m.code], prog = o.couverture ? 0.62 : Math.max(0.012, clamp((ts - 0.15) / SON_T.trace)), aT = rev ? 1 - lisse(tr2 / 0.35) : 1;
    if (aT > 0) { // trait lumineux deja dessine + point
      let reste = Math.floor(prog * T.n), dot = null;
      g.save(); g.globalAlpha = aT; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#FFFFFF'; g.shadowColor = '#FFE600'; g.shadowBlur = 22; g.lineWidth = T.polys.length > 40 ? 4 : 7;
      for (const p of T.polys) { if (reste <= 0) break; const k = Math.min(p.length, reste); g.beginPath(); for (let i = 0; i < k; i++) { const x = I.x + p[i][0] * I.w, y = I.y + p[i][1] * I.h; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); dot = p[k - 1]; reste -= k; }
      if (dot && prog < 1) { const x = I.x + dot[0] * I.w, y = I.y + dot[1] * I.h, rg = g.createRadialGradient(x, y, 0, x, y, 48); rg.addColorStop(0, 'rgba(255,255,255,1)'); rg.addColorStop(0.25, 'rgba(255,240,120,0.9)'); rg.addColorStop(1, 'rgba(255,230,0,0)'); g.shadowBlur = 0; g.fillStyle = rg; g.beginPath(); g.arc(x, y, 48, 0, 7); g.fill(); }
      g.restore();
    }
    if (rev) { // le vrai drapeau apparait
      g.save(); g.globalAlpha = lisse(tr2 / 0.4); const liste = m.montre ?? [m.code];
      liste.forEach((c, k) => { const w = liste.length > 1 ? I.w * 0.47 : I.w, h = w * 0.75, x = I.x + (liste.length > 1 ? k * (I.w - w) : 0), y = I.y + (I.h - h) / 2; g.drawImage(tr[c].img, x, y, w, h); g.strokeStyle = 'rgba(255,255,255,0.6)'; g.lineWidth = 3; g.strokeRect(x, y, w, h); });
      g.restore();
    }
  }
  tex.needsUpdate = true;
  // balles des 3 choix (creees a la demande, une question a la fois)
  const qi = estQ && !o.couverture ? seg.i : -1;
  if (qi !== S.bq) { for (const b of S.balles) scene.remove(b); S.balles = qi < 0 ? [] : EP.manches[qi].choix.map((c, k) => { const b = ball(c, { r: P.RB, regard: [(1 - k) * 0.4, 0.5] }); scene.add(b); return b; }); S.bq = qi; }
  S.balles.forEach((b, k) => {
    const bon = m.bon.includes(m.choix[k]);
    let sc = P.RB * (seg.i === 0 && !EP.intro && ts < 0.6 ? 1 : rebond((ts - 0.1 - k * 0.08) / 0.3)), dy = 5 * Math.sin(t * 3 + k);
    if (rev) { sc = P.RB * (bon ? 1 + 0.14 * lisse(tr2 / 0.3) : 1 - 0.3 * lisse(tr2 / 0.3)); dy = bon ? 34 * Math.abs(Math.sin(tr2 * 8)) : 0; }
    b.position.set(P.bx[k] - W / 2, H / 2 - P.by + dy, 0); b.scale.setScalar(Math.max(0.001, sc));
  });
  const pa = PAROLES.find((p) => t >= p.t && t < p.fin), joie = rev || (fin && t < RETOUR), grand = seg.type === 'intro' || seg.type === 'carte';
  const vx = grand ? (L ? 430 : 540) : P.vexo[0], vy = grand ? (L ? 900 : 1560) : P.vexo[1], vs = grand ? (L ? 175 : 150) : P.vexo[2];
  for (const [nm, p] of Object.entries(poses)) { p.visible = !o.couverture && nm === (joie ? 'joie' : 'repos'); p.scale.setScalar(vs); p.rotation.y = grand ? 0.25 : 0.3; p.position.set(vx - W / 2, H / 2 - vy + 6 * Math.sin(t * 3.1), 300); if (nm === 'repos') p.userData.vis.material.map = pa && Math.floor(t * 9) % 2 ? bouches.parle : bouches.normal; }
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  const JAUNE = '#FFE600', cx = L ? W * 0.66 : W / 2;
  if (o.couverture) {
    if (L) { txt('GUESS THE FLAG', P.t1[0], 330, 82); txt('BY ITS SOUND', P.t1[0], 450, 100, { c: JAUNE }); puce(EP.sousTitre ?? 'CAN YOU HEAR IT?', P.t1[0], 640, 46, '#070818'); puce('CAN YOU HEAR IT?', P.t1[0], 800, 64, '#FF2A5C'); }
    else { txt('GUESS THE FLAG', 540, 215, 88); txt('BY ITS SOUND', 540, 345, 104, { c: JAUNE }); puce('CAN YOU HEAR IT?', 540, 1400, 80, '#FF2A5C'); }
    return sortie.toDataURL('image/jpeg', o.q ?? 0.93);
  }
  if (seg.type === 'intro') {
    const k = rebond(ts / 0.01 > 1 ? 1 : 1), y0 = L ? 330 : 420;
    txt('GUESS THE FLAG', cx, y0, L ? 110 : 92, { s: k }); txt('BY ITS SOUND', cx, y0 + (L ? 140 : 130), L ? 136 : 112, { c: JAUNE });
    if (EP.sousTitre && ts > 0.5) puce(EP.sousTitre, cx, y0 + (L ? 300 : 290), L ? 50 : 40, '#070818', { s: rebond((ts - 0.5) / 0.3) });
    if (ts > 1.3) puce('LISTEN · 3 COUNTRIES · 5 SECONDS', cx, y0 + (L ? 420 : 400), L ? 44 : 34, '#FF2A5C', { s: rebond((ts - 1.3) / 0.3) });
    return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
  }
  if (seg.type === 'carte') {
    const y0 = L ? 360 : 560, q0 = seg.i + 1, q1 = Math.min(n, seg.i + EP.manches.filter((x, j) => j >= seg.i && (j === seg.i || !x.carte) && EP.manches.slice(seg.i + 1, j + 1).every((z) => !z.carte)).length);
    txt(`LEVEL ${m.carte.n}`, cx, y0, L ? 92 : 80, { s: rebond(ts / 0.2) });
    txt(m.niveau, cx, y0 + (L ? 170 : 160), m.niveau.length > 7 ? (L ? 170 : 124) : (L ? 230 : 190), { c: m.couleur, s: rebond((ts - 0.1) / 0.3) });
    txt(`QUESTIONS ${q0}–${q1}`, cx, y0 + (L ? 340 : 320), L ? 62 : 54, { s: rebond((ts - 0.3) / 0.25) });
    return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
  }
  // haut : niveau, compteur, barre
  const qn = estQ ? seg.i + 1 : n;
  g2.font = '44px ArchivoBlack'; const lw = g2.measureText(fin ? 'DONE' : m.niveau).width;
  puce(fin ? 'DONE' : m.niveau, P.pill[0] + lw / 2 + 22, P.pill[1], 44, fin ? '#19D36B' : m.couleur);
  txt(L ? `${qn} / ${n}` : `SOUND ${qn}/${n}`, P.cpt[0], P.cpt[1], 50, { align: 'right' });
  g2.fillStyle = 'rgba(7,8,24,0.45)'; g2.beginPath(); g2.roundRect(P.bar[0], P.bar[1], P.bar[2], 12, 6); g2.fill();
  g2.fillStyle = fin ? '#19D36B' : m.couleur; g2.beginPath(); g2.roundRect(P.bar[0], P.bar[1], P.bar[2] * clamp((qn - (estQ ? 1 - ts / (SON_T.chrono + SON_T.rev) : 0)) / n), 12, 6); g2.fill();
  if (estQ) {
    txt(L ? 'LISTEN TO THE FLAG:' : dem ? 'NO ANSWER THIS TIME!' : 'GUESS THE FLAG', P.t1[0], P.t1[1], dem ? 58 : P.t1[2]); txt(L ? 'WHICH COUNTRY?' : dem ? 'WHICH ONE IS IT?' : 'BY ITS SOUND', P.t2[0], P.t2[1], dem ? 70 : P.t2[2], { c: JAUNE });
    m.choix.forEach((c, k) => { const nom = EP.pays.find((p) => p[0] === c)[1], bon = m.bon.includes(c), x = P.bx[k];
      g2.globalAlpha = rev && !bon ? 0.5 : 1; txt(nom, x, P.ny, nom.length > 11 ? 26 : nom.length > 8 ? 32 : 40, { c: rev && bon ? '#8CFFB5' : '#fff' }); g2.globalAlpha = 1;
      if (rev && tr2 > 0.2) txt(bon ? '✓' : '✕', x + P.RB * 0.78, P.by - P.RB * 0.85, 70, { c: bon ? '#3DDC84' : '#FF4D4D', s: rebond((tr2 - 0.2) / 0.25) }); });
    if (dem) { const k = rebond(tr2 / 0.3); txt('COMMENT YOUR ANSWER!', 540, P.chr[1] - 45, 62, { c: JAUNE, s: k * (1 + 0.02 * Math.sin(t * 9)) }); puce(EP.facebook ? 'FOLLOW FOR THE NEXT SOUND' : 'SUBSCRIBE FOR THE NEXT SOUND', 540, P.chr[1] + 62, 42, EP.facebook ? '#7B3DFF' : '#FF0000', { s: rebond((tr2 - 0.5) / 0.3) }); }
    else if (!rev) { const nn = Math.max(1, Math.ceil(SON_T.chrono - ts)), s = 1 + 0.2 * Math.exp(-9 * (ts % 1));
      g2.save(); g2.translate(P.chr[0], P.chr[1]); g2.scale(s, s);
      g2.fillStyle = '#070818'; g2.beginPath(); g2.arc(0, 8, 84, 0, 7); g2.fill(); g2.beginPath(); g2.arc(0, 0, 84, 0, 7); g2.fill();
      g2.strokeStyle = JAUNE; g2.lineWidth = 13; g2.lineCap = 'round'; g2.beginPath(); g2.arc(0, 0, 68, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * (1 - ts / SON_T.chrono)); g2.stroke(); g2.restore();
      txt(String(nn), P.chr[0], P.chr[1] + 3, 84, { s });
    } else txt(m.rep, P.chr[0], P.chr[1], m.rep.length > 14 ? (L ? 44 : 64) : m.rep.length > 10 ? (L ? 60 : 74) : (L ? 84 : 100), { c: JAUNE, s: rebond(tr2 / 0.25) });
    for (const q of (EP.relances ?? [])) if (t >= q.t && t < q.t + q.d) puce(q.texte, 540, 1205, 62, q.fond, { s: rebond((t - q.t) / 0.25) * clamp((q.t + q.d - t) / 0.15) });
  } else if (fin) {
    const to = t - OUT, a = 1 - lisse((t - RETOUR - 0.2) / 0.5); g2.globalAlpha = a;
    txt("WHAT'S YOUR", P.t1[0], P.t1[1], P.t1[2] + 4, { s: rebond(to / 0.25) }); txt(`SCORE /${n}?`, P.t2[0], P.t2[1] + 14, P.t2[2] + 20, { c: JAUNE, s: rebond((to - 0.1) / 0.25) });
    if (to > 0.4) { const s = rebond((to - 0.4) / 0.35) * (1 + 0.05 * Math.sin(to * 9));
      g2.save(); g2.translate(C.x + C.w / 2, C.y + C.h * 0.42); g2.scale(s, s);
      g2.fillStyle = '#070818'; g2.beginPath(); g2.roundRect(-342, -92, 684, 204, 60); g2.fill();
      g2.fillStyle = '#fff'; g2.beginPath(); g2.roundRect(-330, -80, 660, 160, 50); g2.fill();
      g2.fillStyle = '#FF0000'; g2.beginPath(); g2.roundRect(-318, -68, 636, 136, 40); g2.fill();
      g2.fillStyle = '#fff'; g2.font = '100px ArchivoBlack'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText('SUBSCRIBE', 0, 8); g2.restore();
      if (to > 1) txt('COMMENT YOUR SCORE', C.x + C.w / 2, C.y + C.h * 0.72, 54, { s: rebond((to - 1) / 0.3) }); }
    g2.globalAlpha = 1;
  }
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}
// ---------- miniature 16:9 des longues, gabarit fixe : bandeau titre en haut, un visuel a gauche, 2e ligne du titre a droite, pastille du nombre, VEXO en bas a droite ----------
window.couvertureLongue = (o = {}) => {
  const scene = new THREE.Scene(), fond = document.createElement('canvas'); fond.width = W; fond.height = H;
  { const g = fond.getContext('2d'); g.fillStyle = '#6A1BFF'; g.fillRect(0, 0, W, H);
    g.save(); g.translate(960, 640); for (let i = 0; i < 14; i++) { g.rotate(Math.PI / 7); g.fillStyle = '#8D45FF'; g.beginPath(); g.moveTo(0, 0); g.lineTo(2400, -270); g.lineTo(2400, 270); g.fill(); } g.restore();
    const vg = g.createRadialGradient(960, 640, 500, 960, 640, 1300); vg.addColorStop(0, 'rgba(20,0,80,0)'); vg.addColorStop(1, 'rgba(20,0,80,0.55)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    g.fillStyle = '#0B0B2E'; g.fillRect(0, 0, W, 210); g.fillStyle = '#FFE600'; g.fillRect(0, 210, W, 14); // bandeau
    g.save(); g.translate(490, 655); g.rotate(-0.035); g.scale(0.9, 0.9); // carte sombre : le drapeau se trace en neon
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 50; g.shadowOffsetY = 22; g.fillStyle = '#FFFFFF'; g.beginPath(); g.roundRect(-452, -322, 904, 644, 44); g.fill(); g.shadowColor = 'transparent';
    g.fillStyle = '#0A0A22'; g.beginPath(); g.roundRect(-432, -302, 864, 604, 30); g.fill();
    g.lineJoin = 'round'; g.lineCap = 'round';
    const neon = (trace) => { for (const [lw, c, b] of [[30, 'rgba(61,245,255,0.35)', 40], [12, '#3DF5FF', 18], [5, '#FFFFFF', 0]]) { g.strokeStyle = c; g.lineWidth = lw; g.shadowColor = '#3DF5FF'; g.shadowBlur = b; g.beginPath(); trace(); g.stroke(); } g.shadowBlur = 0; };
    neon(() => g.roundRect(-330, -220, 660, 440, 10));
    neon(() => { const a = 52, b = 150; g.moveTo(-a, -b); g.lineTo(a, -b); g.lineTo(a, -a); g.lineTo(b, -a); g.lineTo(b, a); g.lineTo(a, a); g.lineTo(a, b); g.lineTo(-a, b); g.lineTo(-a, a); g.lineTo(-b, a); g.lineTo(-b, -a); g.lineTo(-a, -a); g.closePath(); });
    const pt = g.createRadialGradient(52, -150, 0, 52, -150, 60); pt.addColorStop(0, '#FFFFFF'); pt.addColorStop(0.3, '#FFE600'); pt.addColorStop(1, 'rgba(255,230,0,0)'); g.fillStyle = pt; g.fillRect(-10, -212, 124, 124);
    g.restore();
    g.lineCap = 'round'; [[70, 22], [132, 18], [194, 14]].forEach(([R, lw]) => { for (const [c, e] of [['#0B0B2E', 14], ['#FFE600', 0]]) { g.strokeStyle = c; g.lineWidth = lw + e; g.beginPath(); g.arc(925, 640, R, -0.55, 0.55); g.stroke(); } }); }
  const tx = new THREE.CanvasTexture(fond); tx.colorSpace = THREE.SRGBColorSpace; scene.background = tx;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a5cff, 1.7));
  const cle = new THREE.DirectionalLight(0xffffff, 2.4); cle.position.set(-3, 6, 9); scene.add(cle);
  const v = vexo({ humeur: 'wow', mainD: V(-1.25, 2.55, 0.3), mainG: V(1.05, 1.0, 0.35), tete: [-0.05, -0.1, 0.04] });
  v.children[0].visible = false; v.position.set(6.95, -4.8, 0); v.scale.setScalar(0.8); v.rotation.y = -0.2; scene.add(v);
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 100); cam.position.set(0, 0, 14.5); cam.lookAt(0, 0, 0);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  g2.font = '132px ArchivoBlack'; const l1 = o.l1 ?? 'GUESS THE ', l1b = o.l1b ?? 'FLAG', w1 = g2.measureText(l1).width, w2 = g2.measureText(l1b).width, x0 = 960 - (w1 + w2) / 2;
  txt(l1, x0, 108, 132, { align: 'left' }); txt(l1b, x0 + w1, 108, 132, { align: 'left', c: '#FFE600' });
  txt(o.l2 ?? 'BY ITS', 1170, 420, 120, { align: 'left' }); txt(o.l3 ?? 'SOUND', 1164, 590, 166, { align: 'left', c: '#FFE600' });
  puce(o.tag ?? '32 FLAGS', 1400, 810, 84, '#E01E37', { rot: -0.03 });
  return sortie.toDataURL('image/jpeg', 0.94);
};
// ---------- miniature 9:16 des Shorts, meme gabarit que les longues : bandeau titre, gros mot, un visuel, pastille, VEXO ----------
window.couvertureShort = async (o = {}) => {
  const codes = o.codes ?? ['jp', 'br', 'fr'];
  await Promise.all(codes.map(loadFlag));
  const im = {}; if (o.hero === 'grille') await Promise.all(codes.map((c) => new Promise((ok) => { const i = new Image(); i.onload = () => { im[c] = i; ok(); }; i.onerror = ok; i.src = `node_modules/flag-icons/flags/4x3/${c}.svg`; })));
  const scene = new THREE.Scene(), fond = document.createElement('canvas'); fond.width = W; fond.height = H;
  const g = fond.getContext('2d'), A = o.fond ?? ['#6A1BFF', '#8D45FF'];
  g.fillStyle = A[0]; g.fillRect(0, 0, W, H);
  g.save(); g.translate(540, 1090); for (let i = 0; i < 14; i++) { g.rotate(Math.PI / 7); g.fillStyle = A[1]; g.beginPath(); g.moveTo(0, 0); g.lineTo(2600, -290); g.lineTo(2600, 290); g.fill(); } g.restore();
  { const vg = g.createRadialGradient(540, 1090, 420, 540, 1090, 1300); vg.addColorStop(0, 'rgba(10,0,60,0)'); vg.addColorStop(1, 'rgba(10,0,60,0.55)'); g.fillStyle = vg; g.fillRect(0, 0, W, H); }
  g.fillStyle = '#0B0B2E'; g.fillRect(0, 0, W, 250); g.fillStyle = '#FFE600'; g.fillRect(0, 250, W, 14);
  const carte = (w, h, coul) => { g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 50; g.shadowOffsetY = 22; g.fillStyle = '#FFFFFF'; g.beginPath(); g.roundRect(-w / 2 - 20, -h / 2 - 20, w + 40, h + 40, 44); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = coul; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 30); g.fill(); };
  if (o.hero === 'neon') { g.save(); g.translate(540, 1120); g.rotate(-0.035); carte(860, 600, '#0A0A22'); g.lineJoin = 'round'; g.lineCap = 'round';
    const neon = (trace) => { for (const [lw, c, b] of [[30, 'rgba(61,245,255,0.35)', 40], [12, '#3DF5FF', 18], [5, '#FFFFFF', 0]]) { g.strokeStyle = c; g.lineWidth = lw; g.shadowColor = '#3DF5FF'; g.shadowBlur = b; g.beginPath(); trace(); g.stroke(); } g.shadowBlur = 0; };
    neon(() => g.roundRect(-330, -220, 660, 440, 10));
    neon(() => { const a = 52, b = 150; g.moveTo(-a, -b); g.lineTo(a, -b); g.lineTo(a, -a); g.lineTo(b, -a); g.lineTo(b, a); g.lineTo(a, a); g.lineTo(a, b); g.lineTo(-a, b); g.lineTo(-a, a); g.lineTo(-b, a); g.lineTo(-b, -a); g.lineTo(-a, -a); g.closePath(); });
    const pt = g.createRadialGradient(52, -150, 0, 52, -150, 60); pt.addColorStop(0, '#FFFFFF'); pt.addColorStop(0.3, '#FFE600'); pt.addColorStop(1, 'rgba(255,230,0,0)'); g.fillStyle = pt; g.fillRect(-10, -212, 124, 124); g.restore(); }
  if (o.hero === 'grille') { g.save(); g.translate(540, 1120); g.rotate(-0.03); carte(840, 660, '#FFF6D6'); codes.slice(0, 9).forEach((c, i) => { const x = -390 + (i % 3) * 270, y = -305 + Math.floor(i / 3) * 207; g.fillStyle = '#0B0B2E'; g.beginPath(); g.roundRect(x - 5, y - 5, 250, 190, 14); g.fill(); if (im[c]) { g.save(); g.beginPath(); g.roundRect(x, y, 240, 180, 10); g.clip(); g.drawImage(im[c], x, y, 240, 180); g.restore(); }
      if ((o.croix ?? []).includes(i)) { g.fillStyle = 'rgba(10,6,40,0.6)'; g.beginPath(); g.roundRect(x, y, 240, 180, 10); g.fill(); g.lineCap = 'round'; for (const [c2, lw] of [['#0B0B2E', 34], ['#FF2A3C', 20]]) { g.strokeStyle = c2; g.lineWidth = lw; g.beginPath(); g.moveTo(x + 65, y + 35); g.lineTo(x + 175, y + 145); g.moveTo(x + 175, y + 35); g.lineTo(x + 65, y + 145); g.stroke(); } } }); g.restore(); }
  const tx = new THREE.CanvasTexture(fond); tx.colorSpace = THREE.SRGBColorSpace; scene.background = tx;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a5cff, 1.7));
  const cle = new THREE.DirectionalLight(0xffffff, 2.4); cle.position.set(-3, 6, 9); scene.add(cle);
  if (!o.hero || o.hero === 'balles') [[codes[0], 0, -0.25, -0.8, 1.2, 0, 'peur', [0, 0.5]], [codes[1], -1.22, -1.85, 0.4, 0.98, 0.1, 'peur', [0.4, 0.5]], [codes[2], 1.22, -1.85, 0.4, 0.98, -0.1, 'fonce', [-0.4, 0.5]]].forEach(([c, x, y, z, r, rz, humeur, regard]) => { const b = ball(c, { r, humeur, regard }); b.position.set(x, y, z); b.rotation.set(0.05, 0, rz); scene.add(b); });
  const v = vexo({ humeur: 'wow', mainD: V(-1.25, 2.55, 0.3), mainG: V(1.05, 1.0, 0.35), tete: [-0.05, -0.1, 0.04] });
  v.children[0].visible = false; v.position.set(1.7, -4.25, 1); v.scale.setScalar(0.42); v.rotation.y = -0.2; scene.add(v);
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 100); cam.position.set(0, 0, 14.5); cam.lookAt(0, 0, 0);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  const taille = (t, px, max) => { g2.font = `${px}px ArchivoBlack`; const w = g2.measureText(t).width * 1.04; return w > max ? px * max / w : px; };
  { const a = o.l1 ?? 'IF YOUR FLAG ', b = o.l1b ?? 'HAS', px = taille(a + b, 110, 1000); g2.font = `${px}px ArchivoBlack`; const w1 = g2.measureText(a).width, w2 = g2.measureText(b).width, x0 = 540 - (w1 + w2) / 2; txt(a, x0, 128, px, { align: 'left' }); txt(b, x0 + w1, 128, px, { align: 'left', c: '#FFE600' }); }
  if (o.l2) puce(o.l2, 540, 410, taille(o.l2, 170, 820), o.c2 ?? '#E01E37', { rot: -0.03 });
  if (o.l3) txt(o.l3, 540, 630, taille(o.l3, 150, 980), { c: '#FFE600' });
  if (o.tag) puce(o.tag, 380, 1700, taille(o.tag, 78, 520), o.ctag ?? '#12B76A', { rot: -0.03 });
  return sortie.toDataURL('image/jpeg', 0.94);
};
// ---------- jeu « carte du monde » : si ton drapeau a telle couleur, ton pays s'eteint sur la carte ----------
let CA = null;
function decoderCarte(topo) { // TopoJSON -> pays avec leurs polygones [lon, lat] (code maison, pas de dependance)
  const { scale: [sx, sy], translate: [tx, ty] } = topo.transform;
  const arcs = topo.arcs.map((a) => { let x = 0, y = 0; return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; }); });
  const anneau = (ids) => { const r = []; for (const i of ids) { const a = i >= 0 ? arcs[i] : arcs[~i].slice().reverse(); r.push(...(r.length ? a.slice(1) : a)); }
    let dec = 0; return r.map((p, i) => { if (i) { const d = p[0] - r[i - 1][0]; if (d > 180) dec -= 360; else if (d < -180) dec += 360; } return [p[0] + dec, p[1]]; }); }; // deroule les anneaux qui traversent l'antimeridien
  return topo.objects.countries.geometries.filter((gm) => gm.id !== '010').map((gm) => ({ id: gm.id, polys: (gm.type === 'MultiPolygon' ? gm.arcs : [gm.arcs]).map((pl) => pl.map(anneau)) }));
}
const aireAnneau = (r) => { let a = 0; for (let i = 0; i < r.length; i++) { const p = r[i], q = r[(i + 1) % r.length]; a += p[0] * q[1] - q[0] * p[1]; } return Math.abs(a / 2); };
const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + clamp(lat, -84, 84) * Math.PI / 360));
async function initCarte(ep) {
  EP = ep;
  const J = (u) => fetch(u).then((r) => r.json());
  const [topo, codes, coul] = await Promise.all([J('node_modules/world-atlas/countries-110m.json'), J('node_modules/i18n-iso-countries/codes.json'), J('couleurs_drapeaux.json')]);
  const n2a = {}; for (const c of codes) n2a[c[2]] = c[0].toLowerCase();
  const excl = new Set(ep.exclus), img = {}, ras = {};
  const charge = async (c) => { if (ras[c]) return; const im = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = `node_modules/flag-icons/flags/4x3/${c}.svg`; }); if (!im) return; img[c] = im; const k = document.createElement('canvas'); k.width = 240; k.height = 180; k.getContext('2d').drawImage(im, 0, 0, 240, 180); ras[c] = k; };
  const pays = [];
  for (const f of decoderCarte(topo)) {
    const code = n2a[f.id]; let etat = 'neutre';
    if (code && !excl.has(code) && coul[code]) { await charge(code); etat = (ep.surs ?? []).includes(code) ? 'sauf' : (coul[code][ep.couleur] >= ep.seuil || ep.forces.includes(code)) ? 'out' : 'sauf'; }
    const parts = f.polys.slice().sort((a, b) => aireAnneau(b[0]) - aireAnneau(a[0])).slice(0, 4), r0 = parts[0][0];
    pays.push({ code, etat, c: [r0.reduce((x, p) => x + p[0], 0) / r0.length, r0.reduce((x, p) => x + p[1], 0) / r0.length], parts });
  }
  for (const c of [ep.accroche, ...ep.saufs, ...ep.grille]) await charge(c);
  // debut de chaque segment
  const ST = []; let t = 0; for (const s of ep.segs) { ST.push(t); t += s.d; } DUREE = Math.round(t * 30) / 30; OUT = ST[9]; RETOUR = DUREE - 0.6;
  // heure ou chaque pays « out » s'allume : Europe + Afrique, puis Asie, puis Ameriques ; le pays piege attend son moment
  const out = pays.filter((p) => p.etat === 'out' && p.code !== ep.piege);
  const g = [out.filter((p) => p.c[0] >= -25 && p.c[0] < 60), out.filter((p) => p.c[0] >= 60), out.filter((p) => p.c[0] < -25)];
  const fen = [[ST[1] + 0.35, ST[3] - 0.25], [ST[3] + 0.3, ST[4] - 0.2], [ST[4] + 0.3, ST[5] - 0.3]];
  g.forEach((gr, i) => { gr.sort((a, b) => b.c[1] - a.c[1]); gr.forEach((p, k) => { p.tr = fen[i][0] + (fen[i][1] - fen[i][0]) * k / Math.max(1, gr.length - 1); }); });
  const piege = pays.find((p) => p.code === ep.piege); if (piege) piege.tr = ST[5] + 3.3;
  const nOut = pays.filter((p) => p.etat === 'out').length, nSauf = pays.filter((p) => p.etat === 'sauf').length;
  PAROLES = []; EVTS = [{ t: 0, nom: 'apparition' }];
  ST.forEach((s, i) => { if (i) EVTS.push({ t: s, nom: 'transition', gain: 0.6 }); });
  for (let k = 0; k < 14; k++) EVTS.push({ t: ST[1] + 0.4 + k * (ST[5] - ST[1] - 0.8) / 13, nom: 'tic', gain: 0.35 });
  EVTS.push({ t: ST[5] + 3.3, nom: 'elimination' }, { t: ST[6] + 0.2, nom: 'victoire', gain: 0.6 }, { t: ST[7] + 1.6, nom: 'bonne_reponse' }, { t: ST[8], nom: 'niveau_suivant' }, { t: ST[9] + 1.2, nom: 'cta' });
  (ep.voix ?? []).forEach((d, i) => PAROLES.push({ t: ST[i] + 0.05, ligne: i, fin: ST[i] + 0.05 + d }));
  for (const [i, s] of ep.segs.entries()) { const mots = s.txt.split(' '), w = mots.map((x) => x.length + 2 + (/[.!?]$/.test(x) ? 3 : 0)), tot = w.reduce((a, b) => a + b, 0); let c = ST[i] + 0.05; s.mots = mots.map((x, k) => { const a = c; c += (s.d - 0.25) * w[k] / tot; return { a, m: x.replace(/[.,]/g, '').toUpperCase() }; }); }
  window.jeuInfo = { nom: ep.nom, duree: DUREE, evenements: EVTS, paroles: PAROLES, tempo: ep.tempo ?? 1.08, compte: { out: nOut, sauf: nSauf, saufs: pays.filter((p) => p.etat === 'sauf').map((p) => p.code) } };
  const gros = document.createElement('canvas'); gros.width = 1280; gros.height = 960; if (img[ep.piege]) gros.getContext('2d').drawImage(img[ep.piege], 0, 0, 1280, 960);
  const cible = ep.cible ?? [640, 480, 62]; // ou se cache la couleur dans le drapeau piege (x, y, demi-cote sur 1280 x 960)
  CA = { pays, img, ras, ST, nOut, nSauf, gros, cible };
}
function construireCarte() {
  const scene = new THREE.Scene();
  const dyn = document.createElement('canvas'); dyn.width = W; dyn.height = H;
  const tex = new THREE.CanvasTexture(dyn); tex.colorSpace = THREE.SRGBColorSpace; scene.background = tex;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x9aa8ff, 1.7));
  const l = new THREE.DirectionalLight(0xffffff, 2.0); l.position.set(-300, 500, 900); scene.add(l);
  const mk = (o) => { const v = vexo(o); v.children[0].visible = false; v.scale.setScalar(92); v.rotation.y = 0.3; scene.add(v); return v; };
  const poses = { repos: mk({ humeur: 'normal', mainD: V(-0.95, 1.0, 0.35), mainG: V(1.05, 2.4, 0.35), doigtG: true, tete: [-0.05, 0.2, 0.05] }), joie: mk({ humeur: 'wow', mainD: V(-1.1, 2.5, 0.25), mainG: V(1.1, 2.5, 0.25), tete: [-0.1, 0.15, 0] }) };
  const cam = new THREE.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, 1, 4000); cam.position.set(0, 0, 2000); cam.lookAt(0, 0, 0);
  CA.sc = { scene, cam, dyn, tex, poses, bouches: { normal: visageTex('normal'), parle: visageTex('parle') }, };
}
const VUES = [null, [15, 24, 205], [18, 24, 430], [96, 26, 400], [-82, 6, 330], [-90.3, 15.7, 3000], [15, 24, 205], [15, 24, 205], [15, 24, 205], [15, 24, 205]];
function carteDrapeau(g, c, x, y, w, rot = 0, a = 1) { // un drapeau en carte (bord blanc, ombre)
  const h = w * 0.75; g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot);
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 30; g.shadowOffsetY = 12; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-w / 2 - 10, -h / 2 - 10, w + 20, h + 20, 18); g.fill();
  g.shadowColor = 'transparent'; g.drawImage(CA.img[c] ?? CA.ras[c], -w / 2, -h / 2, w, h); g.restore();
}
function tampon(g, s, x, y, px, col, rot, k = 1) { // tampon OUT / SAFE
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(k, k); g.font = `${px}px ArchivoBlack`; const w = g.measureText(s).width + px * 0.7, h = px * 1.35;
  g.fillStyle = 'rgba(8,6,30,0.88)'; g.strokeStyle = col; g.lineWidth = px * 0.12; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, px * 0.2); g.fill(); g.stroke();
  g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, px * 0.06); g.restore();
}
function imageCarte(t, o = {}) {
  if (!CA.sc) construireCarte();
  const { scene, cam, dyn, tex, poses, bouches } = CA.sc, { pays, ras, img, ST, nOut, nSauf } = CA;
  if (o.couverture) t = ST[4] + 1.6;
  const si = Math.max(0, ST.findLastIndex((s) => t >= s)), ts = t - ST[si], seg = EP.segs[si];
  const g = dyn.getContext('2d');
  { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#070B2E'); gr.addColorStop(0.5, '#0E1A5C'); gr.addColorStop(1, '#070B2E'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const rg = g.createRadialGradient(W / 2, H * 0.47, 60, W / 2, H * 0.47, 900); rg.addColorStop(0, 'rgba(70,110,255,0.35)'); rg.addColorStop(1, 'rgba(70,110,255,0)'); g.fillStyle = rg; g.fillRect(0, 0, W, H); }
  if (si >= 1) { // la carte
    const a = VUES[si], b = VUES[Math.max(1, si - 1)], k = si === 1 ? 1 : lisse(ts / 0.65);
    const lon = b[0] + (a[0] - b[0]) * k, lat = b[1] + (a[1] - b[1]) * k, sc = Math.exp(Math.log(b[2]) + (Math.log(a[2]) - Math.log(b[2])) * k);
    const m0 = merc(lat), P = (p) => [W / 2 + sc * (p[0] - lon) * Math.PI / 180, H * 0.47 - sc * (merc(p[1]) - m0)];
    const survie = si >= 6, sombre = si >= 8 ? 0.62 : 0;
    g.lineJoin = 'round';
    for (const p of pays) {
      const age = p.tr === undefined ? -1 : t - p.tr, allume = p.etat === 'out' && age >= 0, vert = p.etat === 'sauf' && survie;
      for (const part of p.parts) {
        const pr = part.map((r) => r.map(P)), bb = [[1e9, 1e9], [-1e9, -1e9]]; for (const q of pr[0]) { bb[0][0] = Math.min(bb[0][0], q[0]); bb[0][1] = Math.min(bb[0][1], q[1]); bb[1][0] = Math.max(bb[1][0], q[0]); bb[1][1] = Math.max(bb[1][1], q[1]); }
        if (bb[1][0] < -50 || bb[0][0] > W + 50 || bb[1][1] < -50 || bb[0][1] > H + 50) continue;
        const trace = () => { g.beginPath(); for (const r of pr) { r.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); } };
        trace();
        if ((allume || vert) && ras[p.code]) {
          g.save(); g.clip(); const w = bb[1][0] - bb[0][0], h = bb[1][1] - bb[0][1], e = Math.max(w / 240, h / 180);
          g.drawImage(ras[p.code], (bb[0][0] + bb[1][0]) / 2 - 120 * e, (bb[0][1] + bb[1][1]) / 2 - 90 * e, 240 * e, 180 * e);
          if (allume && age > 0.8) { g.fillStyle = `rgba(6,4,26,${Math.min(0.86, (age - 0.8) * 2.2)})`; g.fillRect(bb[0][0], bb[0][1], w, h); }
          g.restore(); trace();
          g.strokeStyle = vert ? '#3DFF8A' : age < 0.8 ? '#FFFFFF' : 'rgba(255,60,80,0.55)'; g.lineWidth = vert ? 3 : age < 0.8 ? 3 : 1.2; g.stroke();
        } else { g.fillStyle = '#26307C'; g.fill(); g.strokeStyle = '#6C7CF2'; g.lineWidth = 1.1; g.stroke(); }
      }
    }
    if (sombre) { g.fillStyle = `rgba(5,6,28,${sombre * lisse(ts / 0.4 + (si > 8 ? 1 : 0))})`; g.fillRect(0, 0, W, H); }
  }
  // elements poses sur le decor
  if (si === 0 || o.accroche) { // accroche : un drapeau connu, la couleur coule dessus
    carteDrapeau(g, EP.accroche, W / 2, 900, 860);
    g.save(); g.beginPath(); g.rect(W / 2 - 430, 900 - 322, 860, 645); g.clip(); g.fillStyle = EP.teinte;
    for (let i = 0; i < 15; i++) { const x = W / 2 - 430 + 28 + i * 57.4, L = (0.25 + 0.75 * ((i * 73) % 11) / 10) * 645 * clamp((ts - 0.1 - (i % 4) * 0.08) / 1.5), w = 30 + (i % 3) * 9; g.beginPath(); g.roundRect(x - w / 2, 900 - 322 - 40, w, L + 40, w / 2); g.fill(); g.beginPath(); g.arc(x, 900 - 322 + L, w * 0.72, 0, 7); g.fill(); }
    g.restore();
  }
  if (si === 5) { // le piege : on regarde le drapeau de pres
    if (ts > 0.9) carteDrapeau(g, EP.piege, 540, 1010, 620, -0.03, lisse((ts - 0.9) / 0.3));
    if (ts > 1.9) { const k = rebond((ts - 1.9) / 0.35), R = 215 * k, cx = 700, cy = 1120; // loupe sur l'embleme
      g.save(); g.beginPath(); g.arc(cx, cy, R, 0, 7); g.clip(); g.fillStyle = '#fff'; g.fillRect(cx - R, cy - R, 2 * R, 2 * R); g.drawImage(CA.gros, CA.cible[0] - CA.cible[2], CA.cible[1] - CA.cible[2], 2 * CA.cible[2], 2 * CA.cible[2], cx - R, cy - R, 2 * R, 2 * R); g.restore();
      g.strokeStyle = '#FFE600'; g.lineWidth = 16; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke(); g.lineCap = 'round'; g.beginPath(); g.moveTo(cx + R * 0.72, cy + R * 0.72); g.lineTo(cx + R * 1.25, cy + R * 1.25); g.stroke(); }
    if (ts > 3.3) tampon(g, 'OUT!', 420, 830, 130, '#FF3B4E', -0.2, rebond((ts - 3.3) / 0.25));
  }
  if (si === 7) EP.saufs.forEach((c, i) => { const a = ts - 0.2 - i * 0.35; if (a > 0) { carteDrapeau(g, c, 540 + (i ? 60 : -60), 760 + i * 430, 520, i ? 0.04 : -0.04, lisse(a / 0.3)); if (ts > 1.6) tampon(g, 'SAFE', 540 + (i ? 280 : -260), 880 + i * 430, 84, '#3DFF8A', i ? 0.16 : -0.16, rebond((ts - 1.6 - i * 0.15) / 0.25)); } });
  if (si >= 8) EP.grille.forEach((c, i) => { // grille des survivants, un seul cache
    const x = 80 + (i % 3) * 320, y = 470 + Math.floor(i / 3) * 196, a = (si > 8 ? 9 : ts) - 0.15 - i * 0.05; if (a <= 0) return; const k = rebond(a / 0.25);
    g.save(); g.translate(x + 140, y + 88); g.scale(k, k); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-146, -94, 292, 188, 14); g.fill();
    if (c === EP.enigme) { g.fillStyle = '#070818'; g.beginPath(); g.roundRect(-140, -88, 280, 176, 10); g.fill(); g.strokeStyle = '#FFE600'; g.lineWidth = 6; g.stroke(); g.fillStyle = '#FFE600'; g.font = '130px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('?', 0, 10); }
    else g.drawImage(ras[c], -140, -88, 280, 176);
    g.restore(); });
  tex.needsUpdate = true;
  const pa = PAROLES.find((p) => t >= p.t && t < p.fin) ?? (EP.voix ? null : ts < seg.d - 0.3), joie = si === 5 && ts > 3.3 || si === 6 || (si === 7 && ts > 1.6);
  const vp = si >= 8 ? [130, 1840] : [190, 1800];
  for (const [nm, p] of Object.entries(poses)) { p.visible = !o.couverture && nm === (joie ? 'joie' : 'repos'); p.position.set(vp[0] - W / 2, H / 2 - vp[1] + 6 * Math.sin(t * 3.1), 300); if (nm === 'repos') p.userData.vis.material.map = pa && Math.floor(t * 9) % 2 ? bouches.parle : bouches.normal; }
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  const JAUNE = '#FFE600', R2 = EP.teinte;
  if (o.couverture) { txt('IF YOUR FLAG HAS', 540, 200, 84); txt(`${EP.mot}…`, 540, 350, 200, { c: R2 }); puce("IT'S OUT!", 540, 1480, 110, '#FF2A3C', { rot: -0.03 }); return sortie.toDataURL('image/jpeg', o.q ?? 0.93); }
  const T2 = (a, b, cb = JAUNE, pa2 = 84, pb = 120) => { txt(a, 540, 215, pa2, { s: rebond(ts / 0.2) }); if (b) txt(b, 540, 215 + pa2 * 0.6 + pb * 0.62, pb, { c: cb, s: rebond((ts - 0.12) / 0.25) }); };
  if (si === 0) { txt('IF YOUR FLAG HAS', 540, 215, 88); txt(`${EP.mot}…`, 540, 375, 210, { c: R2 }); if (ts > 1.3) puce("IT'S OUT!", 540, 1335, 96, '#E01E37', { s: rebond((ts - 1.3) / 0.25), rot: -0.03 }); }
  else if (si === 1) T2('AND IT IS…', 'ALMOST EVERYWHERE', JAUNE, 84, 84);
  else if (si === 2) T2('EUROPE · AFRICA', 'GONE', R2, 76, 150);
  else if (si === 3) T2('ASIA', 'GONE', R2, 110, 150);
  else if (si === 4) T2('THE AMERICAS', 'GONE', R2, 84, 150);
  else if (si === 5) { if (ts < 1.9) T2('GUATEMALA?', 'LOOKS SAFE…', '#7FE3FF', 110, 84); else T2('LOOK AT THE BIRD', ts > 3.3 ? 'RED CHEST: OUT!' : 'RED CHEST…', R2, 78, 96); }
  else if (si === 6) T2('ONLY A FEW', 'SURVIVE', '#3DFF8A', 96, 160);
  else if (si === 7) T2("THAT'S ORANGE", 'NOT RED: SAFE!', '#3DFF8A', 90, 96);
  else if (si === 8) T2('ONLY ONE SURVIVOR', 'HAS A HAT ON ITS FLAG', JAUNE, 76, 74);
  else T2('LOOK CLOSELY!', 'WHICH ONE?', JAUNE, 84, 130);
  if (si >= 1 && si <= 5) { const n = pays.filter((p) => p.etat === 'out' && p.tr !== undefined && t >= p.tr).length; puce(`OUT: ${n}`, 540, 90, 54, '#E01E37'); }
  if (si === 6 || si === 7) puce(`SAFE: ${nSauf}`, 540, 90, 54, '#12B76A');
  // sous-titres mot par mot
  if (si < 9 || ts < 2.2) { const k = seg.mots.filter((q) => q.a <= t).length - 1; if (k >= 0) { const q = seg.mots[k], prev = k > 0 && !/[!?]$/.test(seg.mots[k - 1].m) ? seg.mots[k - 1].m : '';
      g2.font = '72px ArchivoBlack'; const w1 = prev ? g2.measureText(prev + ' ').width : 0, w2 = g2.measureText(q.m).width, x0 = (si >= 8 ? 640 : 540) - (w1 + w2) / 2, y = si >= 8 ? 1530 : si === 0 ? 1470 : 1400;
      if (prev) txt(prev, x0, y, 72, { align: 'left' }); txt(q.m, x0 + w1, y, 72, { align: 'left', c: JAUNE }); } }
  if (si === 9 && ts > 1.2) { puce('COMMENT', 600, 1620, 84, '#12B76A', { s: rebond((ts - 1.2) / 0.3) * (1 + 0.04 * Math.sin(ts * 9)) }); if (ts > 1.7) puce('SUBSCRIBE', 600, 1770, 54, '#FF0000', { s: rebond((ts - 1.7) / 0.3) }); }
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}
// ---------- style « globe » : vrai globe 3D derriere (ocean bleu nuit, terres grises), grande carte-drapeau 3D inclinee, barre et pastilles ----------
let GLOBE_TEX = null;
async function globeTex() {
  if (GLOBE_TEX) return GLOBE_TEX;
  const topo = await (await fetch('node_modules/world-atlas/countries-110m.json')).json();
  const c = document.createElement('canvas'); c.width = 4096; c.height = 2048; const g = c.getContext('2d');
  const oc = g.createLinearGradient(0, 0, 0, 2048); oc.addColorStop(0, '#1B3FA8'); oc.addColorStop(0.5, '#16338F'); oc.addColorStop(1, '#0E2570'); g.fillStyle = oc; g.fillRect(0, 0, 4096, 2048);
  g.fillStyle = '#C2C6CF'; g.strokeStyle = '#8D93A3'; g.lineWidth = 2; g.lineJoin = 'round';
  for (const p of decoderCarte(topo)) for (const pl of p.polys) for (const dx of [0, -4096, 4096]) { g.beginPath(); for (const r of pl) { r.forEach((q, i) => { const x = (q[0] + 180) / 360 * 4096 + dx, y = (90 - q[1]) / 180 * 2048; i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); } g.fill('evenodd'); g.stroke(); }
  GLOBE_TEX = new THREE.CanvasTexture(c); GLOBE_TEX.colorSpace = THREE.SRGBColorSpace; GLOBE_TEX.anisotropy = 8; return GLOBE_TEX;
}
window.couvertureGlobe = async (o = {}) => {
  const code = o.code ?? 'jp', vue = o.vue ?? [-100, 48];
  const img = await new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = `node_modules/flag-icons/flags/4x3/${code}.svg`; });
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x040818);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x1a2a6a, 1.15));
  const cle = new THREE.DirectionalLight(0xffffff, 2.2); cle.position.set(-5, 7, 10); scene.add(cle);
  const pivot = new THREE.Group(), terre = new THREE.Mesh(new THREE.SphereGeometry(10.5, 128, 96), new THREE.MeshStandardMaterial({ map: await globeTex(), roughness: 0.85 }));
  terre.rotation.y = -(vue[0] + 90) * Math.PI / 180; pivot.rotation.x = vue[1] * Math.PI / 180; pivot.add(terre); pivot.position.set(1.2, -1.2, -13.5); scene.add(pivot);
  const fc = document.createElement('canvas'); fc.width = 1280; fc.height = 960; { const g = fc.getContext('2d'); g.drawImage(img, 0, 0, 1280, 960);
    if (o.neon) { g.fillStyle = '#0A0A22'; g.fillRect(0, 0, 1280, 960); g.lineJoin = 'round'; g.lineCap = 'round'; g.translate(640, 480); const neon = (trace) => { for (const [lw, c, b] of [[44, 'rgba(61,245,255,0.35)', 60], [18, '#3DF5FF', 26], [7, '#FFFFFF', 0]]) { g.strokeStyle = c; g.lineWidth = lw; g.shadowColor = '#3DF5FF'; g.shadowBlur = b; g.beginPath(); trace(); g.stroke(); } g.shadowBlur = 0; };
      neon(() => g.roundRect(-500, -340, 1000, 680, 14)); neon(() => { const a = 80, b = 230; g.moveTo(-a, -b); g.lineTo(a, -b); g.lineTo(a, -a); g.lineTo(b, -a); g.lineTo(b, a); g.lineTo(a, a); g.lineTo(a, b); g.lineTo(-a, b); g.lineTo(-a, a); g.lineTo(-b, a); g.lineTo(-b, -a); g.lineTo(-a, -a); g.closePath(); });
      const pt = g.createRadialGradient(80, -230, 0, 80, -230, 90); pt.addColorStop(0, '#FFFFFF'); pt.addColorStop(0.3, '#FFE600'); pt.addColorStop(1, 'rgba(255,230,0,0)'); g.fillStyle = pt; g.fillRect(-10, -320, 180, 180); g.setTransform(1, 0, 0, 1, 0, 0); }
    const br = g.createLinearGradient(0, 0, 1280, 960); br.addColorStop(0, 'rgba(255,255,255,0.22)'); br.addColorStop(0.45, 'rgba(255,255,255,0)'); br.addColorStop(1, 'rgba(0,0,30,0.16)'); g.fillStyle = br; g.fillRect(0, 0, 1280, 960); }
  const ft = new THREE.CanvasTexture(fc); ft.colorSpace = THREE.SRGBColorSpace; ft.anisotropy = 8;
  const carte = new THREE.Group(); carte.add(new THREE.Mesh(new RoundedBoxGeometry(3.86, 2.96, 0.16, 6, 0.09), toy(0xffffff, { roughness: 0.35 })));
  const face = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.7), new THREE.MeshBasicMaterial({ map: ft, toneMapped: false })); face.position.z = 0.085; carte.add(face);
  carte.position.set(-0.05, 0.35, 0); carte.rotation.set(-0.04, 0.2, 0.03);
  if (F169) { carte.position.set(-3.75, -0.75, 0); carte.scale.setScalar(1.55); pivot.position.set(0, -3.0, -11.6); } scene.add(carte);
  const v = vexo({ humeur: 'wow', mainD: V(-1.25, 2.55, 0.3), mainG: V(1.05, 1.0, 0.35), tete: [-0.05, -0.1, 0.04] });
  v.children[0].visible = false; v.position.set(1.75, -4.2, 0); v.scale.setScalar(0.44); v.rotation.y = -0.2; scene.add(v);
  if (F169) { v.position.set(6.9, -4.8, 0); v.scale.setScalar(0.8); }
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 200); cam.position.set(0, 0, 14.5); cam.lookAt(0, 0, 0);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  { const vg = g2.createRadialGradient(W / 2, H * 0.47, H * 0.26, W / 2, H * 0.47, H * 0.66); vg.addColorStop(0, 'rgba(2,4,20,0)'); vg.addColorStop(1, F169 ? 'rgba(2,4,20,0.35)' : 'rgba(2,4,20,0.7)'); g2.fillStyle = vg; g2.fillRect(0, 0, W, H);
    if (!F169) { const hb = g2.createLinearGradient(0, 0, 0, 520); hb.addColorStop(0, 'rgba(2,4,20,0.85)'); hb.addColorStop(1, 'rgba(2,4,20,0)'); g2.fillStyle = hb; g2.fillRect(0, 0, W, 520); }
    else { const hb = g2.createLinearGradient(900, 0, W, 0); hb.addColorStop(0, 'rgba(2,4,20,0)'); hb.addColorStop(0.4, 'rgba(2,4,20,0.42)'); hb.addColorStop(1, 'rgba(2,4,20,0.42)'); g2.fillStyle = hb; g2.fillRect(0, 0, W, H); } }
  const taille = (t, px, max) => { g2.font = `${px}px ArchivoBlack`; const w = g2.measureText(t).width * 1.04; return w > max ? px * max / w : px; };
  const l1 = o.l1 ?? 'IF YOUR FLAG HAS', l2 = o.l2 ?? 'RED…';
  if (F169) { txt(l1, 1390, 250, taille(l1, 110, 860)); txt(l2, 1390, 440, taille(l2, 200, 880), { c: o.c2 ?? '#FFE600' }); if (o.l3) puce(o.l3, 1330, 690, taille(o.l3, 96, 640), o.c3 ?? '#E01E37', { rot: -0.03 }); }
  else {
    txt(l1, 540, 170, taille(l1, 96, 980)); txt(l2, 540, 350, taille(l2, 220, 980), { c: o.c2 ?? '#FF2A3C' });
    { const x = 150, y = 1230, w = 780, k = o.barre ?? 0.6; g2.fillStyle = '#0B0B1E'; g2.beginPath(); g2.roundRect(x - 8, y - 8, w + 16, 52, 26); g2.fill(); g2.fillStyle = '#2A2D3A'; g2.beginPath(); g2.roundRect(x, y, w, 36, 18); g2.fill(); g2.fillStyle = '#FFE600'; g2.beginPath(); g2.roundRect(x, y, w * k, 36, 18); g2.fill(); }
    if (o.l3) puce(o.l3, 540, 1420, taille(o.l3, 120, 760), o.c3 ?? '#E01E37', { rot: -0.03 });
    if (o.tag) puce(o.tag, 400, 1640, taille(o.tag, 70, 560), '#12B76A', { rot: 0.02 });
  }
  return sortie.toDataURL('image/jpeg', 0.94);
};
// ---------- jeu « vrai ou faux drapeau » : globe 3D derriere, carte-drapeau 3D qui se retourne, barre de temps, grille des niveaux ----------
let VF = null;
async function initVF(ep) {
  EP = ep;
  const charge = (src) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = src; });
  const toile = (im, f = {}) => { const c = document.createElement('canvas'); c.width = 1280; c.height = 960; const g = c.getContext('2d'); if (f.miroir) { g.translate(1280, 0); g.scale(-1, 1); } if (f.renverse) { g.translate(0, 960); g.scale(1, -1); } g.drawImage(im, 0, 0, 1280, 960); g.setTransform(1, 0, 0, 1, 0, 0);
    const br = g.createLinearGradient(0, 0, 1280, 960); br.addColorStop(0, 'rgba(255,255,255,0.2)'); br.addColorStop(0.45, 'rgba(255,255,255,0)'); br.addColorStop(1, 'rgba(0,0,30,0.14)'); g.fillStyle = br; g.fillRect(0, 0, 1280, 960);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return { c, t }; };
  let t = ep.intro; const T = ep.tempo ?? 1;
  PAROLES = [{ t: 0.05, ligne: 0, fin: 0.05 + ep.dvoix[0] / T }]; EVTS = [{ t: 0, nom: 'apparition' }];
  for (const [k, it] of ep.items.entries()) {
    const url = `node_modules/flag-icons/flags/4x3/${it.code}.svg`, vrai = await charge(url); it.vrai = toile(vrai); it.montre = it.vrai;
    if (it.faux) { let im = vrai; if (it.faux.recolor) { const txt0 = await (await fetch(url)).text(); im = await charge(URL.createObjectURL(new Blob([txt0.split(it.faux.recolor[0]).join(it.faux.recolor[1])], { type: 'image/svg+xml' }))); } it.montre = toile(im, it.faux); }
    it.t0 = t; it.pense = it.final ? ep.dvoix[it.q] / T + 0.9 + (ep.finPlus ?? 0) : (ep.pense ?? 2.1); it.rev = it.final ? 0 : it.faux ? Math.max(1.9, ep.dvoix[it.v] / T + 0.25) : 1.25; it.t1 = t + it.pense; t += it.pense + it.rev; it.fin = t;
    EVTS.push({ t: it.t0, nom: 'transition', gain: 0.6 }); PAROLES.push({ t: it.t0 + 0.12, ligne: it.q, fin: it.t0 + 0.12 + ep.dvoix[it.q] / T });
    if (!it.final) { { const n = Math.max(3, Math.round(it.pense) - 1), pas = (it.pense - 1.1) / n; for (let i = 0; i < n; i++) EVTS.push({ t: it.t0 + 1.0 + i * pas, nom: i === n - 1 ? 'tic_final' : 'tic', gain: 0.4 }); } EVTS.push({ t: it.t1, nom: it.faux ? 'elimination' : 'bonne_reponse' }); PAROLES.push({ t: it.t1 + 0.05, ligne: it.v, fin: it.t1 + 0.05 + ep.dvoix[it.v] / T }); }
    else EVTS.push({ t: it.t0 + 2.4, nom: 'cta' });
    if (k === (ep.milieu ?? 5)) EVTS.push({ t: it.t0 + 0.4, nom: 'cta', gain: 0.7 });
  }
  DUREE = Math.round(t * 30) / 30; OUT = ep.items.at(-1).t0; RETOUR = DUREE - 0.6;
  window.jeuInfo = { nom: ep.nom, duree: DUREE, evenements: EVTS, paroles: PAROLES, tempo: ep.tempo };
  VF = { tex: await globeTex() };
}
function construireVF() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x040818);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x1a2a6a, 1.15));
  const cle = new THREE.DirectionalLight(0xffffff, 2.2); cle.position.set(-5, 7, 10); scene.add(cle);
  const pivot = new THREE.Group(), terre = new THREE.Mesh(new THREE.SphereGeometry(10.5, 128, 96), new THREE.MeshStandardMaterial({ map: VF.tex, roughness: 0.85 })); pivot.add(terre); pivot.position.set(1.2, -1.2, -13.5); scene.add(pivot);
  const carte = new THREE.Group(); carte.add(new THREE.Mesh(new RoundedBoxGeometry(3.86, 2.96, 0.16, 6, 0.09), toy(0xffffff, { roughness: 0.35 })));
  const mk = (z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.7), new THREE.MeshBasicMaterial({ toneMapped: false })); m.position.z = z; m.rotation.y = ry; carte.add(m); return m; };
  const devant = mk(0.085, 0), dos = mk(-0.085, Math.PI); carte.position.set(-0.05, 1.15, 0); scene.add(carte);
  const mkV = (o) => { const v = vexo(o); v.children[0].visible = false; v.position.set(1.85, -4.3, 0); v.scale.setScalar(0.4); v.rotation.y = -0.2; scene.add(v); return v; };
  const poses = { repos: mkV({ humeur: 'normal', mainD: V(-0.95, 1.0, 0.35), mainG: V(1.05, 2.4, 0.35), doigtG: true, tete: [-0.05, 0.25, 0.05] }), joie: mkV({ humeur: 'content', mainD: V(-1.1, 2.5, 0.25), mainG: V(1.1, 2.5, 0.25), tete: [-0.1, 0.15, 0] }), wow: mkV({ humeur: 'wow', mainD: V(-1.25, 2.55, 0.3), mainG: V(1.05, 1.0, 0.35), tete: [-0.05, -0.1, 0.04] }) };
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 200); cam.position.set(0, 0, 14.5); cam.lookAt(0, 0, 0);
  Object.assign(VF, { scene, cam, pivot, terre, carte, devant, dos, poses, bouches: { normal: visageTex('normal'), parle: visageTex('parle') } });
}
function imageVF(t, o = {}) {
  if (!VF.scene) construireVF();
  const { scene, cam, pivot, terre, carte, devant, dos, poses, bouches } = VF, items = EP.items;
  if (o.couverture) t = items[0].t0 + 1.3;
  const k = t < EP.intro ? -1 : Math.min(items.length - 1, items.findLastIndex((it) => t >= it.t0)), it = items[Math.max(0, k)], ts = t - it.t0, rev = k >= 0 && !it.final && t >= it.t1, tr = t - it.t1;
  { const a = it.vue, b = k > 0 ? items[k - 1].vue : [a[0] - 40, a[1]], e = k < 0 ? 1 : lisse(ts / 0.7), lon = b[0] + (a[0] - b[0]) * e + (k < 0 ? (t - EP.intro) * 10 : 0), lat = b[1] + (a[1] - b[1]) * e; terre.rotation.y = -(lon + 90) * Math.PI / 180; pivot.rotation.x = lat * Math.PI / 180; }
  const entree = k < 0 ? rebond(t / 0.4) : rebond(ts / 0.3), tour = rev && it.faux ? lisse(tr / 0.55) : 0;
  devant.material.map = it.montre.t; dos.material.map = it.vrai.t; devant.material.needsUpdate = dos.material.needsUpdate = true;
  carte.rotation.set(-0.04, 0.2 + Math.PI * tour + (k >= 0 && !rev ? 0.05 * Math.sin(ts * 3) : 0), 0.03 * (1 - tour)); carte.scale.setScalar(entree * (rev && !it.faux ? 1 + 0.06 * Math.sin(Math.min(1, tr / 0.3) * Math.PI) : 1));
  const pa = PAROLES.find((p) => t >= p.t && t < p.fin), pose = rev ? (it.faux ? 'wow' : 'joie') : 'repos';
  for (const [nm, p] of Object.entries(poses)) { p.visible = nm === pose; p.position.y = -4.3 + 0.05 * Math.sin(t * 3.1); if (nm === 'repos') p.userData.vis.material.map = pa && Math.floor(t * 9) % 2 ? bouches.parle : bouches.normal; }
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = '';
  g2.drawImage(canvas, 0, 0);
  { const vg = g2.createRadialGradient(540, 900, 520, 540, 900, 1250); vg.addColorStop(0, 'rgba(2,4,20,0)'); vg.addColorStop(1, 'rgba(2,4,20,0.7)'); g2.fillStyle = vg; g2.fillRect(0, 0, W, H); const hb = g2.createLinearGradient(0, 0, 0, 480); hb.addColorStop(0, 'rgba(2,4,20,0.85)'); hb.addColorStop(1, 'rgba(2,4,20,0)'); g2.fillStyle = hb; g2.fillRect(0, 0, W, 480); }
  const taille = (s, px, max) => { g2.font = `${px}px ArchivoBlack`; const w = g2.measureText(s).width * 1.04; return w > max ? px * max / w : px; };
  g2.font = '104px ArchivoBlack'; { const a = 'REAL OR ', b = 'FAKE?', w1 = g2.measureText(a).width, w2 = g2.measureText(b).width, x0 = 540 - (w1 + w2) / 2; txt(a, x0, 175, 104, { align: 'left' }); txt(b, x0 + w1, 175, 104, { align: 'left', c: '#FFE600' }); }
  if (k < 0) puce('SOME FLAGS ARE LYING…', 540, 330, 62, '#E01E37', { s: rebond((t - 0.5) / 0.3), rot: -0.02 });
  else puce(it.nom, 540, 330, taille(it.nom, 80, 760), '#0B0B2E', { s: rebond(ts / 0.25) });
  { const x = 150, y = 1058, w = 780, f = k < 0 ? 0 : it.final ? 1 : clamp(ts / it.pense); g2.fillStyle = '#0B0B1E'; g2.beginPath(); g2.roundRect(x - 8, y - 8, w + 16, 52, 26); g2.fill(); g2.fillStyle = '#2A2D3A'; g2.beginPath(); g2.roundRect(x, y, w, 36, 18); g2.fill(); if (f > 0.02) { g2.fillStyle = rev ? (it.faux ? '#FF2A3C' : '#3DFF8A') : '#FFE600'; g2.beginPath(); g2.roundRect(x, y, w * f, 36, 18); g2.fill(); } }
  if (rev) { const s = rebond(tr / 0.25); // verdict
    puce(it.faux ? 'FAKE!' : 'REAL!', 300, 520, 120, it.faux ? '#E01E37' : '#12B76A', { s, rot: -0.12 });
    if (it.faux && tr > 0.5) puce(it.raison, 540, 1175, taille(it.raison, 70, 820), '#0B0B2E', { s: rebond((tr - 0.5) / 0.25) }); }
  if (it.final && k >= 0 && ts > 2.4) puce('COMMENT THE LAST ONE!', 540, 1180, 66, '#12B76A', { s: rebond((ts - 2.4) / 0.3) * (1 + 0.04 * Math.sin(ts * 9)) });
  // grille des niveaux : EASY 1-3, MEDIUM 4-6, HARD 7-9, IMPOSSIBLE 10
  const NIV = (EP.niveaux ?? [['EASY', 0, 3], ['MEDIUM', 3, 3], ['HARD', 6, 3], ['IMPOSSIBLE', 9, 1]]).map(([nm, d, n], i) => [nm, d, i % 2 ? 500 : 60, i < 2 ? 1290 : 1500, n]), cur = Math.max(0, NIV.findLastIndex((v) => Math.max(0, k) >= v[1]));
  g2.textBaseline = 'middle';
  NIV.forEach(([nom, d, x0, y0, nb], n) => { g2.font = '40px ArchivoBlack'; g2.textAlign = 'left'; g2.lineWidth = 9; g2.strokeStyle = '#0B0B1E'; g2.strokeText(nom, x0, y0); g2.fillStyle = n === cur ? '#FFE600' : '#AEB4C6'; g2.fillText(nom, x0, y0);
    for (let i = d; i < Math.min(d + nb, items.length); i++) { const x = x0 + (i - d) * 138, y = y0 + 36, q = items[i], fait = i < k || (i === k && rev), ici = i === k && !fait;
      g2.fillStyle = fait ? (q.faux ? '#FF2A3C' : '#3DFF8A') : ici ? '#FFE600' : '#E9ECF5'; g2.beginPath(); g2.roundRect(x - 6, y - 6, 132, 102, 16); g2.fill();
      g2.fillStyle = '#0B0F2C'; g2.beginPath(); g2.roundRect(x, y, 120, 90, 11); g2.fill();
      if (fait) { g2.save(); g2.beginPath(); g2.roundRect(x, y, 120, 90, 11); g2.clip(); g2.drawImage(q.vrai.c, x, y, 120, 90); g2.restore(); }
      else { g2.font = '54px ArchivoBlack'; g2.textAlign = 'center'; g2.fillStyle = ici ? '#FFE600' : '#7E86A6'; g2.fillText(ici ? '?' : String(i + 1), x + 60, y + 49); } } });
  g2.textBaseline = 'alphabetic';
  if (k === (EP.milieu ?? 5) && !rev && ts > 0.4 && ts < 4.6) { // au milieu : gros bouton SUBSCRIBE par-dessus la grille
    const a = clamp((ts - 0.4) / 0.2) * clamp((4.6 - ts) / 0.2), n = EP.milieu ?? 5; g2.save(); g2.globalAlpha = a;
    g2.fillStyle = 'rgba(4,6,30,0.93)'; g2.beginPath(); g2.roundRect(40, 1120, 1000, 560, 40); g2.fill(); g2.strokeStyle = '#FFE600'; g2.lineWidth = 8; g2.stroke();
    txt(`IF YOU GOT ${n}/${n}…`, 540, 1235, 84, { c: '#FFE600' });
    const p = 1 + 0.05 * Math.sin(ts * 9), bw = 820 * p, bh = 210 * p; g2.fillStyle = '#0B0B1E'; g2.beginPath(); g2.roundRect(540 - bw / 2 - 12, 1450 - bh / 2 - 12, bw + 24, bh + 36, 60); g2.fill();
    g2.fillStyle = '#FF0000'; g2.beginPath(); g2.roundRect(540 - bw / 2, 1450 - bh / 2, bw, bh, 50); g2.fill();
    g2.font = `${132 * p}px ArchivoBlack`; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillStyle = '#FFFFFF'; g2.fillText('SUBSCRIBE', 540, 1458); g2.textBaseline = 'alphabetic'; g2.restore(); }
  if (it.final && k >= 0 && ts > 3.6) { puce('SHARE YOUR RESULT', 430, 1705, 60, '#1447D4', { s: rebond((ts - 3.6) / 0.3) }); puce('WITH YOUR FRIENDS!', 430, 1805, 60, '#1447D4', { s: rebond((ts - 3.8) / 0.3) }); }
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}
const QS = new URLSearchParams(location.search);
(async () => {
  const ep = await (await fetch(`episodes/${QS.get('ep') || 'ep01'}.json`)).json();
  await initEpisode(ep);
  const codes = [...new Set(['ma', 'ng', 'br', 'eg', 'jp', 'fr', ...ep.pays.map((p) => p[0])])];
  await Promise.all([...codes.map(loadFlag), document.fonts.load('100px ArchivoBlack')]);
  window.pret = true;
})();

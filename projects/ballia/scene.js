// VEXO Ballia (page Facebook) : monde 3D dans le ciel, countryballs + VEXO 3D dessin anime.
// Identite propre a la page : ciel turquoise, violet et turquoise, pas de rouge dans le decor ni l'habillage.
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
const VIOLET = 0x7B3DFF, NUIT = 0x24155C, TURQ = 0x19D8E6, JAUNE = 0xFFD93B, BLANC = 0xF5F6FC, ROSE = 0xFF6FB5, ECRAN = 0x07060F;
const CYAN = '#3DF5FF';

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
  color, roughness: 0.4, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.28, ...o });

// ---------- drapeaux (flag-icons, MIT, jamais modifies) ----------
const IMG = {};
function loadFlag(code) {
  return new Promise((ok, ko) => {
    const im = new Image();
    im.onload = () => { IMG[code] = im; ok(); };
    im.onerror = ko;
    im.src = `../vexo3d/node_modules/flag-icons/flags/1x1/${code}.svg`;
  });
}
// faux drapeaux du jeu « Find the Real Flag » : bandes simples dessinees a part (le vrai fichier n'est jamais touche)
const FAUX = {
  'de-inverse': ['h', '#ffce00', '#dd0000', '#000001'], 'de-melange': ['h', '#000001', '#ffce00', '#dd0000'],
  'fr-inverse': ['v', '#ce1126', '#ffffff', '#002654'], 'fr-melange': ['v', '#002654', '#ce1126', '#ffffff'],
  'it-inverse': ['v', '#ce2b37', '#ffffff', '#009246'], 'it-melange': ['v', '#009246', '#ce2b37', '#ffffff'],
  'be-inverse': ['v', '#f31830', '#ffd90c', '#000001'], 'be-melange': ['v', '#000001', '#f31830', '#ffd90c'],
  'nl-melange': ['h', '#21468b', '#ae1c28', '#ffffff'], 'nl-decale': ['h', '#ffffff', '#ae1c28', '#21468b'],
  'ng-inverse': ['v', '#ffffff', '#008753', '#ffffff'], 'ng-couche': ['h', '#008753', '#ffffff', '#008753'], 'id-debout': ['v', '#e70011', '#ffffff'],
  'ro-inverse': ['v', '#ce1126', '#fcd116', '#002b7f'], 'ro-melange': ['v', '#fcd116', '#002b7f', '#ce1126'], 'td-inverse': ['v', '#c60c30', '#fecb00', '#002664'],
  'ga-inverse': ['h', '#3a75c4', '#fcd116', '#009e60'], 'ga-melange': ['h', '#009e60', '#3a75c4', '#fcd116'], 'lu-melange': ['h', '#00a1de', '#ffffff', '#ed2939'],
  'ie-melange': ['v', '#169b62', '#ff883e', '#ffffff'],
};
function flagTex(code) {
  return canvasTex(768, 768, (g, w, h) => {
    if (FAUX[code]) FAUX[code].slice(1).forEach((c, i, L) => { const q = L.length; g.fillStyle = c; if (FAUX[code][0] === 'h') g.fillRect(0, i * h / q, w, h / q + 1); else g.fillRect(i * w / q, 0, w / q + 1, h); });
    else g.drawImage(IMG[code], 0, 0, w, h);
  });
}

// ---------- countryball ----------
function oeil(sx, o) {
  const e = new THREE.Group();
  const dir = V(sx * 0.33, 0.4, 0.86).normalize();
  e.position.copy(dir).multiplyScalar(0.955);
  e.lookAt(dir.clone().multiplyScalar(4));
  const S = new THREE.SphereGeometry(1, 32, 24);
  const k = (o.humeur === 'peur' ? 1.2 : 1) * 0.9;
  const bord = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x14102A }));
  bord.scale.set(0.275 * k, 0.335 * k, 0.085);
  const blanc = new THREE.Mesh(S, toy(0xffffff, { roughness: 0.2 }));
  blanc.scale.set(0.235 * k, 0.295 * k, 0.115); blanc.position.z = 0.012;
  const pk = o.humeur === 'peur' ? 0.58 : 1;
  const pup = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0x0B0D12 }));
  pup.scale.set(0.105 * pk, 0.128 * pk, 0.05);
  pup.position.set(o.regard[0] * 0.07, o.regard[1] * 0.085, 0.098);
  const refl = new THREE.Mesh(S, new THREE.MeshBasicMaterial({ color: 0xffffff }));
  refl.scale.set(0.04, 0.047, 0.02);
  refl.position.set(pup.position.x + 0.04, pup.position.y + 0.055, 0.14);
  e.add(bord, blanc, pup, refl);
  if (o.humeur === 'fonce' || o.humeur === 'joie') {
    const s = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.1, 0.08, 3, 0.04), new THREE.MeshBasicMaterial({ color: 0x14102A }));
    s.position.set(0, o.humeur === 'joie' ? 0.36 : 0.3, 0.1); s.rotation.z = (o.humeur === 'joie' ? 1 : -1) * sx * 0.3;
    e.add(s);
  }
  return e;
}
function ball(code, o = {}) {
  o = { r: 0.9, humeur: 'normal', regard: [0, 0], ...o };
  const g = new THREE.Group();
  const geo = new THREE.SphereGeometry(1, o.seg ?? 72, (o.seg ?? 72) * 2 / 3);
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) * 0.5 + 0.5, p.getY(i) * 0.5 + 0.5);
  g.add(new THREE.Mesh(geo, toy(0xffffff, { map: flagTex(code), roughness: 0.34, clearcoat: 0.8 })));
  g.add(oeil(-1, o), oeil(1, o));
  g.scale.setScalar(o.r);
  g.userData.r = o.r;
  return g;
}
function poser(b, x, z, saut = 0, ecrase = 0, rz = 0, ry = 0, rx = 0, y0 = 0) {
  const r = b.userData.r;
  b.position.set(x, y0 + r * (1 - ecrase * 0.5) + saut, z);
  b.scale.set(r * (1 + ecrase * 0.35), r * (1 - ecrase), r * (1 + ecrase * 0.35));
  b.rotation.set(rx, ry, rz);
  return b;
}
function bouffees(scene, x, y, z, n = 4, s = 1, dz = -0.28) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 });
  for (let i = 0; i < n; i++) {
    const q = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), m);
    const k = (0.17 + 0.1 * ((i * 37) % 5) / 5) * s;
    q.scale.setScalar(k);
    q.position.set(x + (i - n / 2) * 0.32 * s, y + k * 0.9 + i * 0.07, z - 0.5 + i * dz);
    q.userData.noShadow = true;
    scene.add(q);
  }
}

// ---------- VEXO 3D (dessin anime : coque blanche, dos violet nuit, ecran, oreilles violettes, disque qui flotte) ----------
function membre(a, b, r, mat) {
  const d = b.clone().sub(a);
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, d.length(), 6, 16), mat);
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(V(0, 1, 0), d.clone().normalize());
  return m;
}
function visageTex(humeur) {
  return canvasTex(640, 448, (g) => {
    g.shadowColor = CYAN; g.shadowBlur = 30; g.fillStyle = CYAN; g.strokeStyle = CYAN; g.lineCap = 'round'; g.lineJoin = 'round';
    const rond = (x, y, r, px = 0, py = 0) => { // oeil rond avec pupille
      g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
      g.save(); g.shadowBlur = 0; g.fillStyle = '#07060F'; g.beginPath(); g.arc(x + px, y + py, r * 0.42, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x + px + r * 0.2, y + py - r * 0.2, r * 0.13, 0, 7); g.fill(); g.restore();
    };
    const langue = (x, y) => { g.save(); g.shadowBlur = 0; g.fillStyle = '#FF5FA8'; g.beginPath(); g.ellipse(x, y, 26, 34, 0, 0, 7); g.fill(); g.restore(); };
    g.lineWidth = 26;
    if (humeur === 'clin') { // clin d'oeil + langue (la photo de profil)
      g.beginPath(); g.moveTo(140, 130); g.lineTo(240, 185); g.lineTo(140, 240); g.stroke();
      rond(440, 185, 78, -8, 6);
      g.beginPath(); g.arc(320, 250, 120, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke();
      langue(330, 392);
    } else if (humeur === 'wow') {
      rond(200, 170, 84, 0, -10); rond(440, 170, 84, 0, -10);
      g.beginPath(); g.ellipse(320, 356, 44, 50, 0, 0, 7); g.fill();
    } else if (humeur === 'cherche') { // regarde de cote, petite bouche
      rond(200, 180, 80, 30, 4); rond(440, 180, 80, 30, 4);
      g.beginPath(); g.moveTo(262, 350); g.quadraticCurveTo(330, 404, 398, 342); g.stroke();
    } else { // content : yeux en arc, grand sourire ouvert
      for (const x of [200, 440]) { g.beginPath(); g.arc(x, 210, 64, Math.PI + 0.25, 2 * Math.PI - 0.25); g.stroke(); }
      g.beginPath(); g.moveTo(215, 300); g.quadraticCurveTo(320, 440, 425, 300); g.closePath(); g.fill();
      langue(320, 372);
    }
  });
}
function vexo(o = {}) {
  o = { humeur: 'content', mainD: V(-1.05, 1.2, 0.3), mainG: V(1.05, 1.2, 0.3), tete: [0, 0, 0], penche: 0, lacet: 0, ...o };
  const g = new THREE.Group();
  const blanc = toy(BLANC, { roughness: 0.26, clearcoat: 1 }), nuit = toy(NUIT, { roughness: 0.35 }), violet = toy(VIOLET, { roughness: 0.3, emissive: 0x3A12A8, emissiveIntensity: 0.35 });
  // halo au sol
  const halo = new THREE.Mesh(new THREE.CircleGeometry(1.05, 40), new THREE.MeshBasicMaterial({
    map: canvasTex(128, 128, (k) => { const r = k.createRadialGradient(64, 64, 4, 64, 64, 64); r.addColorStop(0, 'rgba(150,80,255,0.9)'); r.addColorStop(1, 'rgba(150,80,255,0)'); k.fillStyle = r; k.fillRect(0, 0, 128, 128); }),
    transparent: true, depthWrite: false }));
  halo.rotation.x = -Math.PI / 2; halo.position.y = 0.04; halo.userData.noShadow = true;
  g.add(halo);
  const haut = new THREE.Group(); // tout ce qui flotte et se penche
  haut.position.y = 0.3; haut.rotation.set(o.penche, 0, o.lacet);
  g.add(haut);
  // disque qui flotte
  const disque = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.14, 48), nuit); disque.position.y = 0.12;
  const coeur = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.15, 40), new THREE.MeshBasicMaterial({ color: 0xB07BFF })); coeur.position.y = 0.13;
  haut.add(disque, coeur);
  // bassin + corps
  const bassinN = new THREE.Mesh(new RoundedBoxGeometry(0.98, 0.5, 0.78, 6, 0.2), nuit); bassinN.position.set(0, 0.78, -0.05);
  const bassin = new THREE.Mesh(new RoundedBoxGeometry(0.86, 0.3, 0.6, 6, 0.14), blanc); bassin.position.set(0, 0.72, 0.12);
  const fente = new THREE.Mesh(new RoundedBoxGeometry(0.44, 0.07, 0.06, 4, 0.03), violet); fente.position.set(0, 0.72, 0.43);
  const corpsN = new THREE.Mesh(new RoundedBoxGeometry(1.26, 1.26, 0.98, 8, 0.44), nuit); corpsN.position.set(0, 1.52, -0.1);
  const corps = new THREE.Mesh(new RoundedBoxGeometry(1.16, 1.18, 0.9, 8, 0.42), blanc); corps.position.set(0, 1.52, 0.04);
  const globe = new THREE.Mesh(new THREE.CircleGeometry(0.27, 40), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(256, 256, (k) => {
    k.fillStyle = '#7B3DFF'; k.beginPath(); k.arc(128, 128, 122, 0, 7); k.fill();
    k.strokeStyle = '#fff'; k.lineWidth = 14;
    k.beginPath(); k.arc(128, 128, 82, 0, 7); k.stroke();
    k.beginPath(); k.ellipse(128, 128, 36, 82, 0, 0, 7); k.stroke();
    k.beginPath(); k.moveTo(46, 128); k.lineTo(210, 128); k.stroke();
  }) }));
  globe.position.set(0, 1.5, 0.496); globe.userData.noShadow = true;
  const cou = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.24, 0.3, 24), toy(0xD9DCEB)); cou.position.y = 2.2;
  haut.add(bassinN, bassin, fente, corpsN, corps, globe, cou);
  // tete (grosse, facon mascotte)
  const tete = new THREE.Group(); tete.position.y = 3.14; tete.rotation.set(...o.tete);
  const dos = new THREE.Mesh(new RoundedBoxGeometry(2.3, 1.84, 1.2, 8, 0.5), nuit); dos.position.z = -0.12;
  const face = new THREE.Mesh(new RoundedBoxGeometry(2.12, 1.66, 1.14, 8, 0.46), blanc); face.position.z = 0.05;
  const ecr = new THREE.Mesh(new RoundedBoxGeometry(1.72, 1.24, 0.2, 6, 0.2), toy(ECRAN, { roughness: 0.1, clearcoat: 1 })); ecr.position.z = 0.55;
  const vis = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.05), new THREE.MeshBasicMaterial({ map: visageTex(o.humeur), transparent: true, toneMapped: false }));
  vis.position.z = 0.66; vis.userData.noShadow = true;
  tete.add(dos, face, ecr, vis);
  for (const sx of [-1, 1]) { // oreilles
    const fondO = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.42, 6, 16), nuit); fondO.position.set(sx * 1.14, 0, -0.05);
    const or = new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.4, 6, 16), violet); or.position.set(sx * 1.2, 0, 0.08);
    tete.add(fondO, or);
  }
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.62, 10), nuit); ant.position.set(0.2, 1.16, 0);
  const bout = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), blanc); bout.position.set(0.2, 1.5, 0);
  const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.56, -0.17); sh.lineTo(0, -0.36); sh.closePath();
  const fan = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.05, bevelEnabled: false }), violet); fan.position.set(0.24, 1.44, -0.025);
  tete.add(ant, bout, fan);
  haut.add(tete);
  // bras : segments blancs, articulations violettes, moufles blanches
  for (const [sx, main] of [[-1, o.mainD], [1, o.mainG]]) {
    const ep = V(sx * 0.66, 1.84, 0.02);
    const coude = ep.clone().lerp(main, 0.5).add(V(sx * 0.18, -0.16, -0.14));
    haut.add(membre(ep, coude, 0.12, blanc), membre(coude, main, 0.12, blanc));
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), nuit); e.position.copy(ep);
    const c = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 12), violet); c.position.copy(coude);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.25, 24, 18), blanc); m.position.copy(main); m.scale.set(1, 1.12, 0.9);
    const pouce = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10), blanc); pouce.position.copy(main).add(V(-sx * 0.2, 0.12, 0.08));
    haut.add(e, c, m, pouce);
  }
  return g;
}

// ---------- decor : le ciel de Ballia ----------
function ciel(scene, o = {}) {
  scene.background = canvasTex(16, 1024, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#0AA6E8'); gr.addColorStop(0.42, '#22D3EE'); gr.addColorStop(0.78, '#8DF3F7'); gr.addColorStop(1, '#E4FEFF');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
  scene.fog = new THREE.Fog(0x9BEFF6, o.fog?.[0] ?? 40, o.fog?.[1] ?? 150);
  scene.add(new THREE.HemisphereLight(0xE8FBFF, 0x8E6BFF, 1.55));
  const sol = new THREE.DirectionalLight(0xFFF6E0, 2.5);
  sol.position.set(...(o.soleil ?? [7, 16, 10])); sol.castShadow = true;
  sol.shadow.mapSize.set(o.ombre ?? 4096, o.ombre ?? 4096);
  Object.assign(sol.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 70 });
  sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.03; sol.shadow.radius = 4;
  scene.add(sol);
  const rim = new THREE.DirectionalLight(0xA070FF, 0.9); rim.position.set(-8, 6, -10); scene.add(rim);
}
function nuages(scene, liste) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0xAEEFF5, emissiveIntensity: 0.4 });
  for (const [x, y, z, s] of liste) {
    const n = new THREE.Group();
    for (const [dx, dy, r] of [[0, 0, 1], [1.1, 0.15, 0.8], [-1.1, 0.05, 0.75], [0.4, 0.55, 0.7], [2.0, -0.05, 0.55], [-2.0, -0.1, 0.5]]) {
      const q = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), m); q.position.set(dx, dy, 0); q.scale.y = 0.8; q.userData.noShadow = true; n.add(q);
    }
    n.position.set(x, y, z); n.scale.setScalar(s);
    scene.add(n);
  }
}
function soleil(scene, x, y, z, r = 5) {
  const s = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({ fog: false, transparent: true, depthWrite: false, toneMapped: false,
    map: canvasTex(256, 256, (k) => { const gr = k.createRadialGradient(128, 128, 10, 128, 128, 128); gr.addColorStop(0, 'rgba(255,255,235,1)'); gr.addColorStop(0.28, 'rgba(255,246,170,0.95)'); gr.addColorStop(1, 'rgba(255,240,150,0)'); k.fillStyle = gr; k.fillRect(0, 0, 256, 256); }) }));
  s.position.set(x, y, z); s.userData.noShadow = true; scene.add(s);
}
function blocs(scene, liste) { // cubes jouets qui flottent
  for (const [x, y, z, s, c, ry] of liste) {
    const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.18), toy(c)); q.position.set(x, y, z); q.scale.setScalar(s); q.rotation.set(0.3 + ry, ry, 0.2); scene.add(q);
  }
}
function ile(scene, x, y, z, r, c = 0x8A5BFF) { // ile qui flotte : dessus rond, dessous en cone
  const dessus = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.94, r * 0.22, 40), toy(c)); dessus.position.set(x, y, z);
  const dessous = new THREE.Mesh(new THREE.ConeGeometry(r * 0.9, r * 1.1, 40), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); dessous.rotation.x = Math.PI; dessous.position.set(x, y - r * 0.66, z);
  scene.add(dessus, dessous);
}
function etiquette(cam, pos, texte, cls = '') {
  const v = pos.clone().project(cam);
  return `<div class="nom ${cls}" style="left:${Math.round((v.x + 1) / 2 * W)}px;top:${Math.round((1 - v.y) / 2 * H)}px">${texte}</div>`;
}
function camera(fov, pos, vise, roulis = 0) {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.1, 500);
  cam.position.set(...pos); cam.lookAt(...vise); cam.rotateZ(roulis);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
}

// ---------- scene 1 : la course (FLAG RACE) ----------
function sceneCourse(scene, t) {
  ciel(scene);
  const tex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#6A2FF0'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#5B22DE'; g.fillRect(w * 0.2, 0, w * 0.2, h); g.fillRect(w * 0.6, 0, w * 0.2, h);
    for (let i = 0; i < 4; i++) { // bordures turquoise / blanc
      g.fillStyle = i % 2 ? '#fff' : '#19D8E6';
      g.fillRect(0, i * h / 4, 40, h / 4); g.fillRect(w - 40, i * h / 4, 40, h / 4);
    }
    g.fillStyle = 'rgba(255,255,255,0.9)';
    for (const x of [0.2, 0.4, 0.6, 0.8]) g.fillRect(w * x - 5, 30, 10, h * 0.36);
    g.fillStyle = 'rgba(43,240,228,0.55)'; // chevrons de vitesse
    g.beginPath(); g.moveTo(w / 2 - 46, h * 0.86); g.lineTo(w / 2, h * 0.7); g.lineTo(w / 2 + 46, h * 0.86); g.lineTo(w / 2 + 46, h * 0.95); g.lineTo(w / 2, h * 0.79); g.lineTo(w / 2 - 46, h * 0.95); g.fill();
  });
  tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(1, 24); tex.offset.y = (t * 1.7) % 1;
  const piste = new THREE.Mesh(new THREE.BoxGeometry(8.8, 0.7, 180), [toy(NUIT), toy(NUIT), toy(0xffffff, { map: tex, roughness: 0.55, clearcoat: 0.3 }), toy(NUIT), toy(NUIT), toy(NUIT)]);
  piste.position.set(0, -0.35, -68); scene.add(piste);
  // arche d'arrivee
  for (const sx of [-1, 1]) {
    const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 4.4, 24), toy(sx < 0 ? TURQ : JAUNE)); pil.position.set(sx * 5.0, 1.8, -25); scene.add(pil);
    const boule = new THREE.Mesh(new THREE.SphereGeometry(0.8, 24, 18), toy(BLANC)); boule.position.set(sx * 5.0, 4.4, -25); scene.add(boule);
  }
  const ban = new THREE.Mesh(new RoundedBoxGeometry(11.4, 2.3, 0.5, 4, 0.2), [0, 1, 2, 3, 4, 5].map((i) => i === 4
    ? new THREE.MeshBasicMaterial({ map: canvasTex(1024, 206, (g, w, h) => { g.fillStyle = '#FFD93B'; g.fillRect(0, 0, w, h); g.fillStyle = '#1B0F4A'; g.font = '150px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('FLAG RACE', w / 2, h / 2 + 8); }) })
    : toy(JAUNE)));
  ban.position.set(0, 3.2, -25); scene.add(ban);
  soleil(scene, -14, 30, -90, 15);
  nuages(scene, [[-13, 12, -55, 2.6], [12, 16, -70, 3.2], [-4, 21, -95, 3.6], [17, 8, -46, 2.0], [-11, -5, -20, 2.6], [11, -6, -30, 3.0], [-8, -7, 2, 2.2], [9, -8, -6, 2.4], [0, -12, -50, 4.5]]);
  blocs(scene, [[-6.4, 0.8, 3, 1.3, TURQ, 0.4], [6.5, 1.6, -2, 1.5, JAUNE, 1.1], [-7.0, 2.6, -10, 1.7, ROSE, 0.7], [6.8, 0.6, -15, 1.4, BLANC, 0.2], [-6.6, 1.2, -22, 1.6, JAUNE, 1.5], [7.2, 3.0, -26, 1.9, TURQ, 0.9]]);
  ile(scene, -13, -1, -30, 4.2); ile(scene, 14, 2, -44, 5.2, 0x19C6D8); ile(scene, -17, 5, -62, 5.6, 0xFF8FCB);

  const h = (ph) => Math.abs(Math.sin(t * 7 + ph));
  const pack = [
    ['us', -1.95, 1.2, 0.0, 'fonce', [0.3, -0.2], 'USA'], ['br', 0.35, -1.9, 1.3, 'joie', [-0.2, 0.2], 'BRAZIL'],
    ['in', -3.05, -5.6, 2.2, 'fonce', [0.1, -0.3], 'INDIA'], ['ng', 3.15, -5.4, 0.7, 'normal', [-0.5, 0], 'NIGERIA'],
    ['de', 0.2, -9.2, 2.9, 'peur', [0.3, 0.4], 'GERMANY'], ['au', -2.9, -13.4, 1.8, 'normal', [0, 0.2], 'AUSTRALIA'],
    ['fr', 3.0, -12.6, 0.4, 'normal', [0.1, 0.1], 'FRANCE'], ['ca', 0.3, -16.4, 2.5, 'fonce', [-0.2, 0], 'CANADA'],
  ];
  const cam = camera(50, [0.1, 9.2, 14.4], [0.1, 1.5, -4.6], 0.03);
  let hud = '';
  for (const [code, x, z, ph, humeur, regard, nom] of pack) {
    const s = h(ph), b = ball(code, { humeur, regard, r: 1.0 });
    poser(b, x, z, s * 0.9, s < 0.12 ? 0.16 : -0.05 * s, (x > 0 ? -1 : 1) * 0.1, -x * 0.05, 0.26);
    scene.add(b);
    if (s < 0.55) bouffees(scene, x, 0, z, 4);
  }
  const v = vexo({ humeur: 'content', penche: 0.24, lacet: -0.05, mainD: V(-1.15, 2.5, 0.5), mainG: V(1.05, 1.0, -0.4), tete: [-0.3, -0.22, 0.06] });
  v.position.set(1.85, 0.25, 4.6); v.scale.setScalar(0.84); v.rotation.y = -0.2; scene.add(v);
  bouffees(scene, 1.85, 0, 4.2, 6, 1.3);
  return { cam, hud: hud + `<div class="titre">WHICH FLAG<br>WINS <i>THE RACE?</i></div><div class="chrono"><b>5</b></div>` };
}

// ---------- scene 2 : le vrai drapeau (FIND THE REAL FLAG) ----------
function sceneVrai(scene, t) {
  ciel(scene, { fog: [50, 170], soleil: [5, 16, 12] });
  const dessus = canvasTex(1024, 1024, (g, w) => {
    g.fillStyle = '#6A2FF0'; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#5B22DE' : '#7B3DFF'; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 512, i * Math.PI / 8, (i + 1) * Math.PI / 8); g.fill(); }
    g.strokeStyle = '#2BF0E4'; g.lineWidth = 34; g.beginPath(); g.arc(512, 512, 490, 0, 7); g.stroke();
    g.strokeStyle = '#fff'; g.lineWidth = 12; g.beginPath(); g.arc(512, 512, 440, 0, 7); g.stroke();
  });
  const R = 9.4;
  const plat = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.92, 1.0, 96), [toy(NUIT), toy(0xffffff, { map: dessus, roughness: 0.5 }), toy(NUIT)]);
  plat.position.y = -0.5; scene.add(plat);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(R * 0.86, 7, 64), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); cone.rotation.x = Math.PI; cone.position.y = -4.5; scene.add(cone);
  // trois socles A, B, C
  const socles = [['A', -2.9, 'de-inverse', 'normal', [0.5, 0.1]], ['B', 0, 'de', 'joie', [0, -0.2]], ['C', 2.9, 'de-melange', 'normal', [-0.5, 0.1]]];
  const cam = camera(44, [0.2, 5.6, 20.5], [0, 3.9, 0], -0.02);
  let hud = '';
  socles.forEach(([lettre, x, code, humeur, regard], i) => {
    const z = -0.6 - Math.abs(x) * 0.12, hs = 1.5 + (i === 1 ? 0.5 : 0);
    const lt = canvasTex(1536, 256, (g) => { g.fillStyle = '#19D8E6'; g.fillRect(0, 0, 1536, 256); g.fillStyle = '#fff'; g.fillRect(0, 0, 1536, 26); g.fillStyle = '#1B0F4A'; g.font = '200px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(lettre, 0, 150); g.fillText(lettre, 1536, 150); });
    const socle = new THREE.Mesh(new THREE.CylinderGeometry(1.22, 1.32, hs, 48), [toy(0xffffff, { map: lt, roughness: 0.4 }), toy(JAUNE), toy(TURQ)]);
    socle.position.set(x, hs / 2, z); scene.add(socle);
    const s = Math.abs(Math.sin(t * 5 + i * 1.3)) * 0.22;
    scene.add(poser(ball(code, { humeur, regard, r: 1.12 }), x, z, s, 0, 0, -x * 0.06, 0.12, hs));
  });
  // VEXO en animateur : il flotte derriere les socles, les bras ouverts
  const v = vexo({ humeur: 'cherche', penche: 0.1, mainD: V(-1.5, 2.3, 0.5), mainG: V(1.5, 2.3, 0.5), tete: [0.08, 0, 0.05] });
  v.position.set(0, 4.3, -4.2); v.scale.setScalar(1.3); scene.add(v);
  // guirlande de fanions + ballons
  const cols = [TURQ, JAUNE, 0xffffff, ROSE, VIOLET];
  for (let i = 0; i < 15; i++) {
    const k = (i + 0.5) / 15, p = V(-9, 3.6, -7).lerp(V(9, 3.6, -7), k); p.y -= Math.sin(k * Math.PI) * 1.1;
    const sh = new THREE.Shape(); sh.moveTo(-0.34, 0); sh.lineTo(0.34, 0); sh.lineTo(0, -0.76); sh.closePath();
    const f = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshLambertMaterial({ color: cols[i % cols.length], side: THREE.DoubleSide })); f.position.copy(p); scene.add(f);
  }
  for (const sx of [-1, 1]) { const mat = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 4.4, 16), toy(BLANC)); mat.position.set(sx * 9, 1.8, -7); scene.add(mat); const b = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 16), toy(JAUNE)); b.position.set(sx * 9, 4.1, -7); scene.add(b); }
  soleil(scene, 16, 34, -90, 15);
  nuages(scene, [[-15, 12, -40, 2.8], [14, 15, -55, 3.4], [-2, 20, -80, 3.6], [-12, -6, -8, 3.0], [13, -7, -14, 3.2], [0, -11, -40, 4.6], [-20, 2, -30, 2.4]]);
  blocs(scene, [[-9.6, 2.2, -1, 1.6, TURQ, 0.5], [9.8, 3.4, -4, 1.8, ROSE, 1.2], [-10.5, 6.0, -12, 2.0, JAUNE, 0.8], [10.6, 7.2, -14, 1.7, BLANC, 0.3]]);
  ile(scene, -16, 0, -34, 4.6, 0x19C6D8); ile(scene, 17, 3, -46, 5.4, 0xFF8FCB);
  hud += etiquette(cam, V(0, 0.0, 4.6), 'WHICH ONE IS GERMANY?', 'g');
  return { cam, hud: hud + `<div class="titre">ONLY ONE<br>IS <i>REAL!</i></div><div class="chrono"><b>5</b></div>` };
}

// ---------- scene 3 : le dernier debout (LAST FLAG STANDING) ----------
function sceneDernier(scene, t) {
  ciel(scene, { fog: [55, 170], soleil: [6, 18, 9] });
  const R = 6.6, N = 8, ouverte = 1; // la trappe de devant vient de s'ouvrir
  const moyeu = new THREE.Mesh(new THREE.CylinderGeometry(2.3, 2.3, 1.0, 64), [toy(NUIT), toy(TURQ), toy(NUIT)]); moyeu.position.y = -0.5; scene.add(moyeu);
  const anneau = new THREE.Mesh(new THREE.TorusGeometry(R + 0.12, 0.3, 16, 96), toy(BLANC)); anneau.rotation.x = Math.PI / 2; anneau.position.y = -0.1; scene.add(anneau);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(2.6, 8, 48), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); cone.rotation.x = Math.PI; cone.position.y = -5; scene.add(cone);
  const pays = [['us', 'fonce'], ['au', 'peur'], ['br', 'joie'], ['in', 'normal'], ['ng', 'fonce'], ['de', 'normal'], ['fr', 'normal'], ['ca', 'joie']];
  const cam = camera(46, [0.3, 10.6, 20.8], [0.1, 1.2, -0.4], 0.03);
  for (let i = 0; i < N; i++) {
    const a0 = (i / N) * Math.PI * 2 + 0.03, a1 = ((i + 1) / N) * Math.PI * 2 - 0.03, am = (a0 + a1) / 2;
    const sh = new THREE.Shape();
    sh.absarc(0, 0, R, a0, a1, false); sh.absarc(0, 0, 2.42, a1, a0, true); sh.closePath();
    const dalle = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.6, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 2, curveSegments: 24 }),
      toy(i === ouverte ? JAUNE : (i % 2 ? VIOLET : 0x9A6BFF)));
    const pivot = new THREE.Group(); pivot.rotation.x = Math.PI / 2; // la forme est dans le plan XY : on la couche a plat
    pivot.add(dalle);
    if (i === ouverte) { // la dalle bascule vers le bas autour du moyeu
      const g2 = new THREE.Group(); g2.position.set(Math.cos(am) * 2.42, 0, Math.sin(am) * 2.42);
      const axe = V(-Math.sin(am), 0, Math.cos(am));
      pivot.position.set(-Math.cos(am) * 2.42, 0, -Math.sin(am) * 2.42);
      g2.add(pivot); g2.quaternion.setFromAxisAngle(axe, -1.15); scene.add(g2);
    } else scene.add(pivot);
    const [code, humeur] = pays[i];
    const x = Math.cos(am) * 4.5, z = Math.sin(am) * 4.5;
    if (i === ouverte) { // la balle tombe
      const b = ball(code, { humeur: 'peur', regard: [0, 0.7], r: 0.98 });
      b.position.set(x * 1.12, -2.9, z * 1.12); b.rotation.set(-0.35, -x * 0.05, 0.3); scene.add(b);
      const tm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6 });
      for (let k = 1; k <= 5; k++) { const q = new THREE.Mesh(new THREE.SphereGeometry(0.32 - k * 0.04, 12, 10), tm); q.position.set(x * 1.12, -2.9 + 0.9 + k * 0.5, z * 1.12); q.userData.noShadow = true; scene.add(q); }
    } else {
      const s = Math.abs(Math.sin(t * 6 + i * 0.9)) * 0.35;
      scene.add(poser(ball(code, { humeur, regard: [-x * 0.09, 0.15], r: 0.98 }), x, z, s, s < 0.05 ? 0.1 : 0, 0, Math.atan2(x, 20 - z) * 0.8, 0.22));
    }
  }
  // VEXO au centre, il montre la trappe
  const v = vexo({ humeur: 'wow', penche: 0.02, mainD: V(-1.3, 2.3, 0.5), mainG: V(1.2, 1.0, 1.0), tete: [0.3, 0.2, 0] });
  v.position.set(0, 2.3, -0.4); v.scale.setScalar(0.9); v.rotation.y = 0.12;
  const ombre = new THREE.Mesh(new THREE.CircleGeometry(1.0, 32), new THREE.MeshBasicMaterial({ color: 0x1B0F4A, transparent: true, opacity: 0.28, depthWrite: false })); ombre.rotation.x = -Math.PI / 2; ombre.position.set(0, 0.03, -0.4); ombre.userData.noShadow = true; scene.add(ombre); scene.add(v);
  soleil(scene, -15, 20, -60, 13);
  nuages(scene, [[-13, -7, -8, 3.0], [14, -8, -4, 3.2], [-2, -12, -28, 5.0], [10, -9, 8, 2.6], [-12, -10, 9, 2.6], [-20, -2, -34, 3.0], [20, 0, -40, 3.4], [0, -14, 6, 4.2]]);
  blocs(scene, [[-10.5, 0.5, -6, 1.7, TURQ, 0.5], [10.8, 1.6, -9, 1.9, ROSE, 1.2], [-11.5, 3.0, -16, 2.0, JAUNE, 0.8], [11.5, -1.5, 2, 1.5, BLANC, 0.3]]);
  ile(scene, -15, -4, -26, 4.6, 0x19C6D8); ile(scene, 16, -2, -32, 5.2, 0xFF8FCB);
  return { cam, hud: `<div class="titre">8 FLAGS.<br><i>1 SURVIVOR.</i></div><div class="chrono"><b>3</b></div><div class="puce">7 LEFT</div>` };
}

const SCENES = { course: sceneCourse, vrai: sceneVrai, dernier: sceneDernier };
window.renderScene = (nom, t = 0) => {
  const scene = new THREE.Scene();
  const { cam, hud } = SCENES[nom](scene, t);
  ombres(scene);
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = hud;
  return true;
};
function ombres(scene) {
  scene.traverse((o) => { if (o.isMesh && !o.userData.noShadow && (Array.isArray(o.material) || !o.material.transparent)) { o.castShadow = true; o.receiveShadow = true; } });
}

// =====================================================================
// JEU 1 : FLAG RACE « LAST PLACE FALLS » (la piste s'ecroule derriere le peloton, le dernier tombe toutes les 5 s)
// =====================================================================
const QS = new URLSearchParams(location.search);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lisse = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
const rebond = (x) => { x = clamp(x); const c = 1.70158; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const HOOK = 3.0, MANCHE = 5.0, COUPE = 1.1, VSOL = 9, PAS = 1.35, RB = 0.8, NR = 44, ZN = 16;
const PAT = [-2.2, 0.4, -0.9, 1.7];
const sortie = document.createElement('canvas'); sortie.width = W; sortie.height = H;
const G = sortie.getContext('2d');
let C = null;

function initCourse(ep) {
  const codes = ep.pays.map((p) => p[0]);
  const noms = Object.fromEntries(ep.pays);
  const cles = ep.ordres.map(([t, o]) => ({ t, o: o.split(' ') }));
  const elims = ep.elims.map((c, i) => ({ c, t: HOOK + MANCHE * (i + 1) }));
  const tFinale = HOOK + MANCHE * elims.length, tLigne = tFinale + 5.85, tVict = tFinale + 6.0, duree = tFinale + 11.5;
  // temps ralenti (photo-finish) : TAU pour l'animation, S pour le defilement du sol
  const DT = 1 / 240, n = Math.ceil((duree + 1) / DT), TAU = new Float32Array(n + 1), S = new Float32Array(n + 1);
  for (let i = 0; i < n; i++) {
    const t = i * DT;
    const wa = t < tLigne - 0.85 ? 1 : t < tLigne - 0.65 ? lerp(1, 0.28, (t - (tLigne - 0.85)) / 0.2) : t < tVict ? 0.28 : 1;
    const ws = t < tVict ? wa : lerp(0.28, 0, clamp((t - tVict) / 1.0));
    TAU[i + 1] = TAU[i] + wa * DT; S[i + 1] = S[i] + ws * VSOL * DT;
  }
  const table = (T, t) => { const x = clamp(t / DT, 0, n - 1), i = Math.floor(x); return lerp(T[i], T[i + 1], x - i); };
  const evts = [{ t: 0, nom: 'apparition' }];
  for (let k = 0; k < elims.length; k++) {
    for (let j = 0; j < 5; j++) evts.push({ t: HOOK + MANCHE * k + j, nom: j === 4 ? 'tic_final' : 'tic', gain: 0.7 });
    evts.push({ t: elims[k].t, nom: 'elimination' });
  }
  evts.push({ t: tLigne - 0.9, nom: 'roulement' }, { t: tVict, nom: 'victoire' }, { t: tVict + 1.4, nom: 'cta' });
  const paroles = ep.voix.map((v, i) => ({ t: v.t, ligne: i + 1 }));
  C = { ep, codes, noms, cles, elims, tFinale, tLigne, tVict, duree, tau: (t) => table(TAU, t), sol: (t) => table(S, t) };
  window.jeuInfo = { nom: ep.nom, duree, evenements: evts, paroles, tempo: ep.tempo ?? 1.1, musique: ep.musique ?? 0.34 };
}

// rang continu d'une balle (0 = en tete). Le changement se fait dans la derniere seconde avant chaque cle.
function rang(c, t) {
  const K = C.cles.filter((k) => k.o.includes(c));
  let i = 0; while (i < K.length - 1 && K[i + 1].t <= t) i++;
  const r0 = K[i].o.indexOf(c);
  if (i === K.length - 1) return { r: r0, r0, r1: r0, f: 1 };
  const r1 = K[i + 1].o.indexOf(c), fen = Math.min(1.0, K[i + 1].t - K[i].t);
  const f = lisse((t - (K[i + 1].t - fen)) / fen);
  return { r: lerp(r0, r1, f), r0, r1, f };
}
const place = (r) => ({ x: PAT[((r % 4) + 4) % 4], z: -PAS * r });
function nRestant(t) { let n = C.codes.length; for (const e of C.elims) if (t >= e.t) n--; return n; }

function construireCourse() {
  const scene = new THREE.Scene();
  ciel(scene, { fog: [38, 120], soleil: [6, 17, 9], ombre: 2048 });
  soleil(scene, -16, 26, -80, 15);
  // rangees de la piste
  const mats = [toy(0x6226E8, { roughness: 0.5 }), toy(0x8450FF, { roughness: 0.5 })], rail = [toy(TURQ), toy(BLANC)];
  const chev = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(256, 128, (g) => {
    g.fillStyle = 'rgba(43,240,228,0.85)';
    for (const x of [64, 128, 192]) { g.beginPath(); g.moveTo(x - 40, 30); g.lineTo(x, 66); g.lineTo(x + 40, 30); g.lineTo(x + 40, 62); g.lineTo(x, 98); g.lineTo(x - 40, 62); g.fill(); }
  }) });
  const rangees = [];
  for (let i = 0; i < NR; i++) {
    const r = new THREE.Group();
    const dalle = new THREE.Mesh(new THREE.BoxGeometry(10.2, 0.5, PAS - 0.07), mats[i % 2]); dalle.position.y = -0.25; r.add(dalle);
    for (const sx of [-1, 1]) { const b = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.66, PAS - 0.07, 3, 0.12), rail[(i + (sx > 0 ? 1 : 0)) % 2]); b.position.set(sx * 5.3, -0.17, 0); r.add(b); }
    for (const x of [-2.55, 0, 2.55]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.12, PAS * 0.55), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55 })); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.012, 0); l.userData.noShadow = true; r.add(l); }
    if (i % 6 === 2) { const c = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 1.15), chev); c.rotation.x = -Math.PI / 2; c.position.set((i % 12 === 2 ? -2.6 : 2.6), 0.014, 0); c.userData.noShadow = true; r.add(c); }
    scene.add(r); rangees.push(r);
  }
  // balles : une version normale et une version qui a peur
  const balles = {};
  C.codes.forEach((c, i) => {
    const g = new THREE.Group();
    const norm = ball(c, { r: RB, seg: 48, humeur: ['fonce', 'joie', 'normal', 'fonce', 'normal', 'joie', 'normal', 'fonce'][i % 8], regard: [0, 0.1] });
    const peur = ball(c, { r: RB, seg: 48, humeur: 'peur', regard: [0, 0.5] });
    g.add(norm, peur); scene.add(g);
    const pm = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 });
    const pf = [0, 1, 2].map(() => { const q = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 10), pm); q.userData.noShadow = true; scene.add(q); return q; });
    balles[c] = { g, norm, peur, pf, ph: i * 1.37 };
  });
  // couronne du gagnant
  const cour = new THREE.Group();
  const cm = toy(JAUNE, { roughness: 0.25, clearcoat: 1, emissive: 0x6B4A00, emissiveIntensity: 0.4 });
  const bande = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.46, 0.3, 28, 1, true), cm); bande.material.side = THREE.DoubleSide; cour.add(bande);
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2, p = new THREE.Mesh(new THREE.ConeGeometry(0.15, 0.42, 12), cm); p.position.set(Math.cos(a) * 0.46, 0.33, Math.sin(a) * 0.46); cour.add(p); const j = new THREE.Mesh(new THREE.SphereGeometry(0.075, 10, 8), toy(TURQ)); j.position.set(Math.cos(a) * 0.46, 0.58, Math.sin(a) * 0.46); cour.add(j); }
  scene.add(cour);
  // VEXO : trois poses
  const vx = {
    content: vexo({ humeur: 'content', penche: 0.22, lacet: -0.05, mainD: V(-1.15, 2.5, 0.5), mainG: V(1.05, 1.0, -0.4), tete: [-0.12, -0.2, 0.05] }),
    wow: vexo({ humeur: 'wow', penche: 0.1, mainD: V(-1.25, 2.7, 0.4), mainG: V(1.25, 2.7, 0.4), tete: [0.05, -0.25, 0] }),
    clin: vexo({ humeur: 'clin', penche: 0.06, mainD: V(-1.3, 2.9, 0.4), mainG: V(1.15, 1.0, 0.3), tete: [-0.05, -0.15, 0.08] }),
  };
  Object.values(vx).forEach((v) => scene.add(v));
  // arche d'arrivee + ligne a damier
  const arche = new THREE.Group();
  for (const sx of [-1, 1]) { const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 6.6, 24), toy(sx < 0 ? TURQ : JAUNE)); pil.position.set(sx * 5.9, 3.0, 0); const bo = new THREE.Mesh(new THREE.SphereGeometry(0.7, 24, 18), toy(BLANC)); bo.position.set(sx * 5.9, 6.6, 0); arche.add(pil, bo); }
  const dam = new THREE.Mesh(new THREE.PlaneGeometry(10.2, 1.1), new THREE.MeshBasicMaterial({ map: canvasTex(640, 64, (g) => { for (let i = 0; i < 20; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? '#fff' : '#1B0F4A'; g.fillRect(i * 32, j * 32, 32, 32); } }) }));
  dam.rotation.x = -Math.PI / 2; dam.position.y = 0.02; dam.userData.noShadow = true; arche.add(dam);
  scene.add(arche);
  // decor qui defile : blocs, iles, nuages
  const decor = [];
  const B = [[-8.2, 1.2, 1.5, TURQ], [8.4, 2.4, 1.7, JAUNE], [-9.0, 3.6, 1.9, ROSE], [8.8, 0.6, 1.5, BLANC], [-8.4, 0.4, 1.6, JAUNE], [9.4, 4.0, 2.0, TURQ], [-10.5, 5.2, 1.6, BLANC], [10.2, 1.6, 1.8, ROSE]];
  B.forEach(([x, y, s, c], i) => { const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.18), toy(c)); q.scale.setScalar(s); q.rotation.set(0.3 + i, i * 0.7, 0.2); scene.add(q); decor.push({ o: q, x, y, z0: -i * 9.5, k: 1, tourne: 0.6 + (i % 3) * 0.3 }); });
  [[-15, -2, 4.4, 0x8A5BFF], [16, 1, 5.2, 0x19C6D8], [-19, 4, 5.4, 0xFF8FCB], [18, -4, 4.6, 0x8A5BFF]].forEach(([x, y, r, c], i) => {
    const g = new THREE.Group();
    const d1 = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.94, r * 0.22, 40), toy(c));
    const d2 = new THREE.Mesh(new THREE.ConeGeometry(r * 0.9, r * 1.1, 40), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); d2.rotation.x = Math.PI; d2.position.y = -r * 0.66;
    g.add(d1, d2); scene.add(g); decor.push({ o: g, x, y, z0: -8 - i * 19, k: 0.7 });
  });
  const nm = new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0xAEEFF5, emissiveIntensity: 0.4 });
  [[-12, -6, 2.8], [12, -7, 3.0], [-3, -11, 4.6], [6, -9, 3.4], [-17, 2, 2.6], [17, 5, 2.8], [0, -13, 5.0], [-9, -8, 3.0], [-13, 12, 2.6], [12, 15, 3.0], [-3, 20, 3.4], [20, 10, 2.4]].forEach(([x, y, s], i) => {
    const n = new THREE.Group();
    for (const [dx, dy, r] of [[0, 0, 1], [1.1, 0.15, 0.8], [-1.1, 0.05, 0.75], [0.4, 0.55, 0.7], [2.0, -0.05, 0.55], [-2.0, -0.1, 0.5]]) { const q = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), nm); q.position.set(dx, dy, 0); q.scale.y = 0.8; q.userData.noShadow = true; n.add(q); }
    n.scale.setScalar(s); scene.add(n); decor.push({ o: n, x, y, z0: -i * 7.3, k: y > 8 ? 0.25 : 0.55 });
  });
  // confettis de la victoire
  const conf = [];
  const cc = [TURQ, JAUNE, ROSE, 0xffffff, VIOLET];
  for (let i = 0; i < 90; i++) { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.4), new THREE.MeshBasicMaterial({ color: cc[i % 5], side: THREE.DoubleSide })); q.userData.noShadow = true; q.visible = false; scene.add(q); conf.push({ q, x: ((i * 37) % 100) / 100 * 11 - 5.5, z: ((i * 53) % 100) / 100 * 9 - 3, v: 2.4 + ((i * 17) % 10) / 10 * 2.2, y0: 8 + ((i * 29) % 10), ph: i }); }
  ombres(scene);
  const cam = new THREE.PerspectiveCamera(50, W / H, 0.1, 400);
  Object.assign(C, { scene, rangees, balles, vx, arche, decor, conf, cour, cam });
}

// reglages de camera par manche : [x, hauteur en plus, recul en plus], et la place de VEXO [x, z]
const VUES = [[0.3, 0, 0], [-1.9, -1.3, -0.6], [0.4, 1.5, -0.3], [1.9, -1.3, -0.6], [-0.7, -0.6, -0.2], [1.1, -1.0, -0.4]];

function majCourse(t, o = {}) {
  const { scene, rangees, balles, vx, arche, decor, conf, cour, cam } = C;
  const tau = C.tau(t), s = C.sol(t), nb = nRestant(t);
  const k = clamp(Math.floor((t - HOOK) / MANCHE), 0, C.elims.length - 1); // manche en cours
  const finale = t >= C.tFinale, vict = t >= C.tVict;
  const der = [...C.elims].reverse().find((e) => t >= e.t); // derniere elimination
  const coupe = null;
  // bord de la piste qui s'ecroule
  let nc = C.codes.length;
  for (const e of C.elims) nc -= lisse((t - (e.t - 0.1)) / 0.45);
  const zBord = -PAS * (nc - 1) - 1.2;
  rangees.forEach((r, i) => {
    const z = ZN - (((i * PAS + s) % (NR * PAS)) + NR * PAS) % (NR * PAS);
    const d = zBord - z;
    r.visible = d < 6.5;
    if (d > 0) { r.position.set(Math.sin(i * 2.1) * d * 0.2, 1.25 * d - 0.42 * d * d, z - d * 0.3); r.rotation.set(-d * 0.42 * (i % 2 ? 1 : 0.7), 0, Math.sin(i * 1.7) * d * 0.1); }
    else { r.position.set(0, 0, z); r.rotation.set(0, 0, 0); }
  });
  // camera
  const zc = -PAS * (nc - 1) / 2, h0 = 6.6 + 0.3 * nc, d0 = 9.6 + 0.85 * nc;
  const vue = (i) => VUES[clamp(i, 0, VUES.length - 1)];
  const u = t < HOOK ? 1 : lisse((t - (HOOK + MANCHE * k) - COUPE) / 0.9 + 1); // apres la coupe, on est deja sur la nouvelle vue
  const va = vue(t < HOOK ? 0 : k), vb = va;
  let cx = va[0] + 0.45 * Math.sin(t * 0.9), cy = h0 + va[1] + 0.2 * Math.sin(t * 1.3), cz = zc + d0 + va[2];
  let vise = V(-0.25, 2.0, zc - 2.4);
  if (t < HOOK) { const a = lisse(t / HOOK); cz += lerp(-1.0, 0, a); cy += lerp(-0.8, 0, a); }
  let pv = [0.5, zBord - 2.9], humeurV = 'content', echV = 0.9, hV = 0.35, zoom = 0;
  const pos = {};
  // balles
  const ordre = [];
  for (const c of C.codes) {
    const b = balles[c], e = C.elims.find((x) => x.c === c);
    const tombe = e && t >= e.t;
    let x, y, z, saut = 0, ecr = 0, rx = 0.2, ry, rz = 0, peur = false, ech = 1;
    if (tombe) {
      const dt = t - e.t, p0 = place(rang(c, e.t).r);
      x = p0.x + (p0.x > -0.3 ? 1 : -1) * 1.6 * dt; z = p0.z - 3.4 * dt; y = RB + 8.6 * dt - 9.5 * dt * dt; peur = true;
      b.g.visible = dt < 1.6;
      rz = Math.sin(dt * 9) * 0.3; rx = -dt * 7.5;
    } else {
      const q = rang(c, t), p0 = place(q.r0), p1 = place(q.r1);
      x = lerp(p0.x, p1.x, q.f); z = lerp(p0.z, p1.z, q.f);
      if (q.r1 < q.r0) saut = 1.9 * Math.sin(Math.PI * q.f) * Math.min(1, q.r0 - q.r1); // il saute par-dessus celui qu'il depasse
      const bo = Math.abs(Math.sin(tau * 7.5 + b.ph));
      y = RB + bo * 0.5 + saut; ecr = bo < 0.14 && saut < 0.05 ? 0.15 : -0.04 * bo;
      rz = (x > 0 ? -1 : 1) * 0.08 + Math.sin(tau * 7.5 + b.ph) * 0.05;
      peur = !!e && t > e.t - 0.7 && q.r >= nb - 1.2;
      b.g.visible = true; ordre.push([c, q.r]);
      b.bo = bo; b.saut = saut;
    }
    pos[c] = { x, y, z, ecr, rx, rz, peur, tombe, ech };
  }
  ordre.sort((a, b2) => a[1] - b2[1]);
  // finale : deux balles au coude a coude, puis la ligne
  let zLigne = 0;
  if (finale) {
    const [a, b2] = [C.ep.finale.perdant, C.ep.gagnant];
    const cl = C.ep.finale.ecart, tf = t - C.tFinale;
    let i = 0; while (i < cl.length - 2 && cl[i + 1][0] <= tf) i++;
    const ec = lerp(cl[i][1], cl[i + 1][1], lisse((tf - cl[i][0]) / (cl[i + 1][0] - cl[i][0]))); // > 0 : le gagnant est devant
    const m = lisse(tf / 1.2);
    const pa = pos[a], pb = pos[b2];
    pa.x = lerp(pa.x, -1.75, m); pb.x = lerp(pb.x, 0.55, m);
    pa.z = -0.4 - ec / 2; pb.z = -0.4 + ec / 2;
    const zFin = -0.4 + cl[cl.length - 1][1] / 2 + RB * 0.9;
    zLigne = zFin + (C.sol(C.tLigne) - s);
    arche.visible = zLigne < cz - 1.5; arche.position.set(0, 0, zLigne);
    cx = 0.2 + 0.3 * Math.sin(t * 0.9); cy = 6.0; cz = 12.8; vise = V(-0.5, 2.2, -3.0);
        if (vict) {
      const w = lisse((t - C.tVict) / 0.9), bo = Math.abs(Math.sin(tau * 6.2));
      pb.x = lerp(pb.x, -0.85, w); pb.z = lerp(pb.z, 1.3, w); pb.y = RB * lerp(1, 1.35, w) + bo * lerp(0.5, 1.5, w); pb.ech = lerp(1, 1.35, w); pb.rz = Math.sin(tau * 6.2) * 0.12; pb.ecr = bo < 0.1 ? 0.12 : -0.05 * bo;
      pa.x = lerp(pa.x, -2.7, w); pa.z = lerp(pa.z, -2.4, w); pa.peur = true;
      cy = lerp(6.0, 4.4, w); cz = lerp(12.8, 11.2, w); vise = V(lerp(-0.5, 0.1, w), lerp(2.2, 1.0, w), lerp(-3.0, 0.4, w));
      pv = [lerp(pv[0], 1.75, w), lerp(pv[1], 1.3, w)]; echV = lerp(0.9, 0.62, w); hV = lerp(0.35, 0.3, w); humeurV = 'clin';
      cour.visible = true; const cs = rebond((t - C.tVict - 0.15) / 0.4);
      cour.position.set(pb.x, pb.y + RB * pb.ech * 0.93, pb.z); cour.scale.setScalar(Math.max(0.001, cs) * pb.ech); cour.rotation.set(0.1, tau * 1.5, pb.rz);
    } else { cour.visible = false; if (t > C.tLigne - 0.85) humeurV = 'wow'; }
  } else { arche.visible = false; cour.visible = false; }
  if (der && t - der.t < 1.0 && !vict) { // petit coup de zoom vers la balle catapultee
    const dt = t - der.t, p = pos[der.c], w = Math.sin(Math.PI * clamp(dt / 1.0)) ;
    vise.lerp(V(p.x, Math.max(0.5, p.y), p.z), 0.45 * w); zoom = w;
  }
  if (der && t < der.t + 0.9 && !vict) humeurV = 'wow';
  if (o.couverture) { cx = 0.3; cy = 7.4; cz = zc + 15.4; vise = V(-0.25, 4.4, zc - 3.2); echV = 1.5; hV = 0.5; humeurV = 'clin'; }
  const tremble = der && t - der.t < 0.35 ? (0.35 - (t - der.t)) * 0.5 : 0;
  cam.position.set(cx + Math.sin(t * 91) * tremble, cy + Math.sin(t * 77) * tremble, cz);
  cam.lookAt(vise); cam.rotateZ(0.025 * Math.sin(t * 0.7)); cam.fov = 50 - 7 * zoom; cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  for (const c of C.codes) {
    const b = balles[c], p = pos[c];
    b.norm.visible = !p.peur; b.peur.visible = p.peur;
    const ry = p.ry ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z) * 0.55;
    const r = RB * p.ech;
    b.g.position.set(p.x, p.y - r * p.ecr * 0.5, p.z);
    b.g.scale.set(p.ech * (1 + p.ecr * 0.35), p.ech * (1 - p.ecr), p.ech * (1 + p.ecr * 0.35));
    b.g.rotation.set(p.tombe ? p.rx : p.rx + (cam.position.y - 6) * 0.04, ry, p.rz);
    b.pf.forEach((q, i) => {
      const a = p.tombe || vict || (b.saut ?? 0) > 0.1 ? 0 : clamp(1 - (b.bo ?? 1) * 1.6) * (0.2 - i * 0.045);
      q.visible = a > 0.01; q.scale.setScalar(Math.max(0.001, a)); q.position.set(p.x + (i - 1) * 0.3, a * 0.8 + 0.02, p.z - 0.6 - i * 0.32);
    });
  }
  // VEXO
  const bob = Math.sin(tau * 3.1) * 0.14;
  for (const [nom, v] of Object.entries(vx)) {
    v.visible = nom === humeurV;
    v.position.set(pv[0] + Math.sin(tau * 1.7) * (vict ? 0 : 0.5), hV + bob, pv[1]); v.scale.setScalar(echV);
    v.rotation.set(0, Math.atan2(cam.position.x - pv[0], cam.position.z - pv[1]) * 0.8, Math.sin(tau * 2.3) * 0.06);
  }
  // decor
  for (const d of decor) {
    const L = d.k === 1 ? 76 : d.k > 0.6 ? 76 : 88;
    const z = 14 - ((((-d.z0 + s * d.k) % L) + L) % L);
    d.o.position.set(d.x, d.y, z);
    if (d.tourne) d.o.rotation.y = t * d.tourne;
  }
  for (const f of conf) {
    f.q.visible = vict;
    if (vict) { const dt = t - C.tVict, y = ((f.y0 - dt * f.v) % 14 + 14) % 14 - 1; f.q.position.set(f.x + Math.sin(dt * 2 + f.ph) * 0.5, y, f.z); f.q.rotation.set(dt * 3 + f.ph, dt * 2.2 + f.ph * 2, f.ph); }
  }
  return { ordre, pos, nb, k, finale, vict, coupe, der, zLigne };
}

// ---------- habillage dessine sur l'image (canvas 2D) ----------
function txt(s, x, y, px, o = {}) {
  o = { c: '#fff', bord: Math.max(10, px * 0.22), a: 1, align: 'center', ...o };
  G.save(); G.globalAlpha = o.a; G.translate(x, y); if (o.rot) G.rotate(o.rot); if (o.s !== undefined) G.scale(o.s, o.s);
  G.font = `${px}px ArchivoBlack`; G.textAlign = o.align; G.textBaseline = 'middle'; G.lineJoin = 'round';
  G.strokeStyle = '#1B0F4A'; G.lineWidth = o.bord; G.strokeText(s, 0, px * 0.11); G.strokeText(s, 0, 0);
  G.fillStyle = o.c; G.fillText(s, 0, 0); G.restore();
}
function mesure(s, px) { G.font = `${px}px ArchivoBlack`; return G.measureText(s).width; }
function puce(s, x, y, px, fond, o = {}) {
  o = { c: '#1B0F4A', a: 1, s: 1, ...o };
  const w = mesure(s, px) + px * 1.1, h = px * 1.55;
  G.save(); G.globalAlpha = o.a; G.translate(x, y); if (o.rot) G.rotate(o.rot); G.scale(o.s, o.s);
  G.fillStyle = '#1B0F4A'; G.beginPath(); G.roundRect(-w / 2 - 9, -h / 2 - 9 + px * 0.14, w + 18, h + 18, h / 2 + 9); G.fill();
  G.beginPath(); G.roundRect(-w / 2 - 9, -h / 2 - 9, w + 18, h + 18, h / 2 + 9); G.fill();
  G.fillStyle = fond; G.beginPath(); G.roundRect(-w / 2, -h / 2, w, h, h / 2); G.fill();
  G.fillStyle = o.c; G.font = `${px}px ArchivoBlack`; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(s, 0, px * 0.06);
  G.restore();
}
function rond(code, x, y, r, o = {}) {
  G.save(); G.globalAlpha = o.a ?? 1;
  G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(x, y + r * 0.12, r + 9, 0, 7); G.fill();
  G.fillStyle = o.bord ?? '#fff'; G.beginPath(); G.arc(x, y, r + 7, 0, 7); G.fill();
  G.beginPath(); G.arc(x, y, r, 0, 7); G.clip(); G.drawImage(IMG[code], x - r, y - r, r * 2, r * 2); G.restore();
}
function ecran(p) { const v = p.clone().project(C.cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; }

function hudCourse(t, e, o = {}) {
  const { ordre, pos, nb, k, finale, vict, coupe, der } = e, noms = C.noms;
  if (o.couverture) {
    txt('WHICH FLAG', W / 2, 235, 132); txt('SURVIVES?', W / 2, 385, 150, { c: '#FFE14A' });
    puce('LAST PLACE FALLS!', W / 2, 535, 62, '#2BF0E4', { rot: -0.03 });
    return;
  }
  if (t < HOOK) { // accroche, complete des la premiere image
    const s = 1 + 0.04 * Math.sin(t * 9);
    txt('LAST PLACE', W / 2, 300, 132); txt('FALLS!', W / 2, 450, 176, { c: '#FFE14A', s });
    puce('EVERY 5 SECONDS', W / 2, 610, 64, '#2BF0E4', { rot: -0.03 });
    if (t > 1.3) puce('PICK YOUR FLAG!', W / 2, 1470, 72, '#FFE14A', { s: rebond((t - 1.3) / 0.35) * (1 + 0.05 * Math.sin(t * 10)) });
    return;
  }
  if (!vict) {
    // titre + classement
    if (!finale) { const a = 'LAST PLACE ', b = 'FALLS!', px = 74, wa = mesure(a, px), wb = mesure(b, px), x0 = W / 2 - (wa + wb) / 2; txt(a, x0, 250, px, { align: 'left' }); txt(b, x0 + wa, 250, px, { align: 'left', c: '#FFE14A' }); }
    else txt('FINAL RACE!', W / 2, 255, 112, { c: '#FFE14A', s: 1 + 0.03 * Math.sin(t * 9) });
    const n = ordre.length, pas = Math.min(112, 860 / n), r = n > 4 ? 44 : 54, x0 = W / 2 - pas * (n - 1) / 2;
    ordre.forEach(([c, rg], i) => {
      const dernier = !finale && i === n - 1, pul = dernier ? 1 + 0.08 * Math.sin(t * 12) : 1;
      rond(c, x0 + pas * rg, 392, r * pul, { bord: rg < 0.5 ? '#FFE14A' : dernier ? '#FF4FA3' : '#fff' });
    });
    txt('1st', x0 - 2, 392 + r + 34, 34, { c: '#FFE14A', bord: 10 });
    if (!finale) txt('LAST', x0 + pas * (n - 1), 392 + r + 34, 34, { c: '#FF8CC4', bord: 10 });
  }
  if (!finale) {
    // chrono 5..1 + restants
    const um = t - (HOOK + MANCHE * k), sec = clamp(5 - Math.floor(um), 1, 5), fr = um - Math.floor(um), x = 128, y = 548, R = 62;
    const pop = 1 + 0.16 * Math.max(0, 1 - fr * 5); void 0;
    G.save(); G.translate(x, y); G.scale(pop, pop);
    G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(0, 10, R + 20, 0, 7); G.fill(); G.beginPath(); G.arc(0, 0, R + 20, 0, 7); G.fill();
    G.fillStyle = '#fff'; G.beginPath(); G.arc(0, 0, R + 10, 0, 7); G.fill();
    G.fillStyle = sec === 1 ? '#FF4FA3' : '#7B3DFF'; G.beginPath(); G.arc(0, 0, R - 2, 0, 7); G.fill();
    G.strokeStyle = '#2BF0E4'; G.lineWidth = 11; G.lineCap = 'round'; G.beginPath(); G.arc(0, 0, R + 4, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * clamp(1 - um / 5, 0.001, 1)); G.stroke();
    G.fillStyle = '#fff'; G.font = '88px ArchivoBlack'; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(String(sec), 0, 6);
    G.restore();
    puce(`ROUND ${k + 1}/${C.elims.length}`, 128, 678, 28, '#fff');
    puce(`${nb} LEFT`, 940, 548, 44, '#2BF0E4', { s: der && t - der.t < 0.4 ? 1 + 0.3 * (1 - (t - der.t) / 0.4) : 1 });
    // etiquette au-dessus du dernier (et du premier)
    if (!coupe && ordre.length > 1) {
      const [cd] = ordre[ordre.length - 1];
      if (um > 1.6 && !(der && t - der.t < 1.5)) puce(`${noms[cd]} IS LAST!`, W / 2 + 12, 548, 40, '#FF8CC4', { s: rebond((um - 1.6) / 0.3) * (um > 4 ? 1.1 : 1) * (1 + 0.05 * Math.sin(t * 12)) });
    }
  } else if (!vict) {
    const [a, b] = [C.ep.finale.perdant, C.ep.gagnant];
    if (t > C.tFinale + 1.5 && t < C.tLigne - 0.85) puce(`${noms[a]} vs ${noms[b]}`, W / 2, 560, 62, '#2BF0E4', { s: rebond((t - C.tFinale - 1.5) / 0.35) });
    if (t > C.tLigne - 0.85) txt('PHOTO FINISH!', W / 2, 570, 96, { s: rebond((t - (C.tLigne - 0.85)) / 0.3), rot: -0.04 });
    for (const c of [a, b]) { const p = pos[c], [x1, y1] = ecran(V(p.x, p.y + RB + 0.7, p.z)); if (!coupe) puce(noms[c], x1, y1, 40, '#fff'); }
  }
  // tampon OUT : en haut, a la place de « IS LAST »
  if (der && t - der.t < 1.5 && !vict) {
    const dt = t - der.t, sc = rebond(dt / 0.3), tx = `${noms[der.c]} IS OUT!`, w = mesure(tx, 40) + 44, yy = finale ? 690 : 548;
    puce(tx, W / 2 + 46, yy, 40, '#FF4FA3', { c: '#fff', s: sc, rot: -0.02 });
    rond(der.c, W / 2 + 46 - (w / 2 + 48) * sc, yy, 44 * sc);
  }
  if (vict) {
    const dt = t - C.tVict, g = C.ep.gagnant;
    if (dt < 2.9) { txt(noms[g], W / 2, 290, 150, { c: '#FFE14A', s: rebond(dt / 0.35) }); txt('WINS!', W / 2, 450, 150, { s: rebond((dt - 0.12) / 0.35) }); }
    else { txt('WHO FELL', W / 2, 290, 128, { s: rebond((dt - 2.9) / 0.35) }); txt('FIRST?', W / 2, 440, 150, { c: '#FFE14A', s: rebond((dt - 3.0) / 0.35) }); puce('COMMENT!', W / 2, 590, 60, '#2BF0E4', { s: rebond((dt - 3.3) / 0.35) * (1 + 0.04 * Math.sin(t * 9)), rot: -0.03 }); }
    if (dt > 1.4) {
      const sc = rebond((dt - 1.4) / 0.35) * (1 + 0.045 * Math.sin(t * 8));
      G.save(); G.translate(W / 2, 1300); G.scale(sc, sc);
      G.fillStyle = '#1B0F4A'; G.beginPath(); G.roundRect(-330, -84, 660, 190, 95); G.fill();
      G.fillStyle = '#7B3DFF'; G.beginPath(); G.roundRect(-318, -84, 636, 156, 78); G.fill();
      G.fillStyle = '#fff'; G.font = '104px ArchivoBlack'; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText('FOLLOW', 0, 2);
      G.restore();
      puce('FOR RACE 2!', W / 2, 1462, 56, '#FFE14A', { s: rebond((dt - 1.6) / 0.35) });
    }
  }
}
function imageCourse(t, o = {}) {
  const tt = o.couverture ? HOOK + 3.4 : t;
  const e = majCourse(tt, o);
  renderer.render(C.scene, C.cam);
  G.drawImage(canvas, 0, 0);
  hudCourse(tt, e, o);
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}


// =====================================================================
// JEU 2 : FIND THE REAL FLAG (3 balles sur 3 socles, une seule a le vrai drapeau, 5 s pour trouver)
// =====================================================================
let ACC = 2.5; const PER = 6.2, PENSE = 5.0, RV = 1.12, XS = [-2.9, 0, 2.9], HS = [1.5, 2.0, 1.5];
let R = null;
function initVrai(ep) {
  ACC = ep.acc ?? 2.5; const n = ep.manches.length, muet = ep.manches[n - 1].bon === -1, tFin = muet ? 1e9 : ACC + PER * n, duree = muet ? ACC + PER * (n - 1) + PENSE + 4.4 : tFin + 5.4;
  const evts = [{ t: 0, nom: 'apparition' }];
  (ep.messages ?? []).forEach((mm) => { if (mm.son) evts.push({ t: mm.t, nom: mm.son }); });
  ep.manches.forEach((m, r) => {
    const t0 = ACC + PER * r;
    if (r) evts.push({ t: t0, nom: 'transition', gain: 0.7 });
    for (let j = 0; j < 5; j++) evts.push({ t: t0 + j, nom: j === 4 ? 'tic_final' : 'tic', gain: 0.7 });
    if (m.bon === -1) evts.push({ t: t0 + PENSE, nom: 'suspense', gain: 0.7 }, { t: t0 + PENSE + 2.4, nom: 'cta' });
    else evts.push({ t: t0 + PENSE, nom: 'bonne_reponse' }, { t: t0 + PENSE + 0.05, nom: 'elimination', gain: 0.6 });
  });
  if (!muet) evts.push({ t: tFin + 0.1, nom: 'victoire', gain: 0.8 }, { t: tFin + 1.5, nom: 'cta' });
  R = { ep, n, tFin, duree };
  window.jeuInfo = { nom: ep.nom, duree, evenements: evts, paroles: ep.voix.map((v, i) => ({ t: v.t, ligne: i + 1 })), tempo: ep.tempo ?? 1.1, musique: ep.musique ?? 0.34 };
}
function construireVrai() {
  const scene = new THREE.Scene();
  ciel(scene, { fog: [50, 170], soleil: [5, 16, 12], ombre: 2048 });
  const dessus = canvasTex(1024, 1024, (g, w) => {
    for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#5B22DE' : '#7B3DFF'; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 512, i * Math.PI / 8, (i + 1) * Math.PI / 8); g.fill(); }
    g.strokeStyle = '#2BF0E4'; g.lineWidth = 34; g.beginPath(); g.arc(512, 512, 490, 0, 7); g.stroke();
    g.strokeStyle = '#fff'; g.lineWidth = 12; g.beginPath(); g.arc(512, 512, 440, 0, 7); g.stroke();
  });
  const RP = 9.4;
  const plat = new THREE.Mesh(new THREE.CylinderGeometry(RP, RP * 0.92, 1.0, 96), [toy(NUIT), toy(0xffffff, { map: dessus, roughness: 0.5 }), toy(NUIT)]); plat.position.y = -0.5; scene.add(plat);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(RP * 0.86, 7, 64), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); cone.rotation.x = Math.PI; cone.position.y = -4.5; scene.add(cone);
  const socles = ['A', 'B', 'C'].map((lettre, j) => {
    const lt = canvasTex(1536, 256, (g) => { g.fillStyle = '#19D8E6'; g.fillRect(0, 0, 1536, 256); g.fillStyle = '#fff'; g.fillRect(0, 0, 1536, 26); g.fillStyle = '#1B0F4A'; g.font = '200px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(lettre, 0, 150); g.fillText(lettre, 1536, 150); });
    const so = new THREE.Mesh(new THREE.CylinderGeometry(1.22, 1.32, HS[j], 48), [toy(0xffffff, { map: lt, roughness: 0.4 }), toy(JAUNE), toy(TURQ)]);
    scene.add(so); return so;
  });
  const trous = XS.map((x, j) => { const q = new THREE.Mesh(new THREE.CircleGeometry(1.34, 40), new THREE.MeshBasicMaterial({ color: 0x120A33 })); q.rotation.x = -Math.PI / 2; q.position.set(x, 0.012, -0.6 - Math.abs(x) * 0.12); q.userData.noShadow = true; scene.add(q); return q; });
  const balles = R.ep.manches.map((m) => m.options.map((code, j) => {
    const g = new THREE.Group();
    const norm = ball(code, { r: RV, seg: 56, humeur: 'normal', regard: [(1 - j) * 0.45, 0.05] }); // jamais de sourire avant la reponse : ca la donnait
    const peur = ball(code, { r: RV, seg: 56, humeur: 'peur', regard: [0, 0.6] });
    g.add(norm, peur); g.visible = false; scene.add(g); return { g, norm, peur };
  }));
  const vx = {
    cherche: vexo({ humeur: 'cherche', penche: 0.1, mainD: V(-1.5, 2.3, 0.5), mainG: V(1.5, 2.3, 0.5), tete: [0.08, 0, 0.05] }),
    content: vexo({ humeur: 'content', penche: 0.08, mainD: V(-1.3, 3.2, 0.4), mainG: V(1.3, 3.2, 0.4), tete: [0.05, 0, 0] }),
    clin: vexo({ humeur: 'clin', penche: 0.08, mainD: V(-1.35, 3.3, 0.4), mainG: V(1.3, 1.6, 0.6), tete: [0.06, 0, 0.08] }),
  };
  Object.values(vx).forEach((v) => scene.add(v));
  const cols = [TURQ, JAUNE, 0xffffff, ROSE, VIOLET];
  for (let i = 0; i < 15; i++) {
    const k = (i + 0.5) / 15, p = V(-9, 3.6, -7).lerp(V(9, 3.6, -7), k); p.y -= Math.sin(k * Math.PI) * 1.1;
    const sh = new THREE.Shape(); sh.moveTo(-0.34, 0); sh.lineTo(0.34, 0); sh.lineTo(0, -0.76); sh.closePath();
    const f = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshLambertMaterial({ color: cols[i % cols.length], side: THREE.DoubleSide })); f.position.copy(p); scene.add(f);
  }
  for (const sx of [-1, 1]) { const mat = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 4.4, 16), toy(BLANC)); mat.position.set(sx * 9, 1.8, -7); scene.add(mat); const b = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 16), toy(JAUNE)); b.position.set(sx * 9, 4.1, -7); scene.add(b); }
  soleil(scene, 16, 34, -90, 15);
  nuages(scene, [[-15, 12, -40, 2.8], [14, 15, -55, 3.4], [-2, 20, -80, 3.6], [-12, -6, -8, 3.0], [13, -7, -14, 3.2], [0, -11, -40, 4.6], [-20, 2, -30, 2.4]]);
  const bl = [[-9.6, 2.2, -1, 1.6, TURQ], [9.8, 3.4, -4, 1.8, ROSE], [-10.5, 6.0, -12, 2.0, JAUNE], [10.6, 7.2, -14, 1.7, BLANC], [-7.5, 9.5, -16, 1.4, ROSE], [7.8, 10.5, -18, 1.5, TURQ]].map(([x, y, z, sc, c], i) => { const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.18), toy(c)); q.position.set(x, y, z); q.scale.setScalar(sc); scene.add(q); return { q, y, i }; });
  ile(scene, -16, 0, -34, 4.6, 0x19C6D8); ile(scene, 17, 3, -46, 5.4, 0xFF8FCB);
  ombres(scene);
  const cam = new THREE.PerspectiveCamera(44, W / H, 0.1, 400);
  Object.assign(R, { scene, socles, trous, balles, vx, bl, cam });
  C = { cam }; // pour ecran()
}
function majVrai(t, o = {}) {
  const { scene, socles, trous, balles, vx, bl, cam, ep, n } = R;
  const fin = t >= R.tFin;
  const r = clamp(Math.floor((t - ACC) / PER), 0, n - 1), u = fin ? PER : t - (ACC + PER * r), m = ep.manches[r];
  const rev = u >= PENSE && m.bon !== -1, dr = u - PENSE, dem = u >= PENSE && m.bon === -1;
  const zs = (j) => -0.6 - Math.abs(XS[j]) * 0.12;
  const P = [];
  balles.forEach((mb, i) => mb.forEach((b, j) => {
    b.g.visible = i === r;
    if (i !== r) return;
    const bon = j === m.bon;
    let chute = !bon && rev ? Math.min(0, -0.2 * 0 - 15 * Math.max(0, dr - 0.12 - j * 0.05) ** 2) : 0;
    let y = HS[j] + RV + chute, ecr = 0, rz = 0, ech = 1;
    const entre = r > 0 && u < 0.7 ? 1 - rebond(clamp(u / 0.7 - j * 0.08)) : 0;
    y += entre * 9;
    if (!rev) y += Math.abs(Math.sin(t * 5 + j * 1.3)) * 0.18;
    else if (bon) { const s = Math.abs(Math.sin(dr * 6.5)); y += s * 1.1 * Math.max(0.35, 1 - dr * 0.5); ech = 1 + 0.14 * rebond(dr / 0.3); rz = Math.sin(dr * 6.5) * 0.12; }
    else rz = Math.sin(dr * 14) * 0.25;
    b.norm.visible = !( !bon && rev); b.peur.visible = !bon && rev;
    b.g.position.set(XS[j], y, zs(j)); b.g.scale.setScalar(ech); b.g.rotation.set(0.12, -XS[j] * 0.06, rz);
    if (y < -8) b.g.visible = false;
    socles[j].position.set(XS[j], HS[j] / 2 + chute, zs(j)); socles[j].visible = chute > -8;
    trous[j].visible = chute < -0.3;
    P[j] = { x: XS[j], y, z: zs(j), bon, chute };
  }));
  // VEXO
  const hum = fin || dem ? 'clin' : rev ? 'content' : 'cherche', bob = Math.sin(t * 2.6) * 0.18;
  for (const [nom, v] of Object.entries(vx)) {
    v.visible = nom === hum;
    v.position.set(Math.sin(t * 0.9) * 0.9, 3.5 + bob + (rev && !fin ? 0.5 * Math.abs(Math.sin(dr * 6)) : 0), -4.4); v.scale.setScalar(o.couverture ? 1.25 : 1.1);
    v.rotation.set(0, rev ? 0 : Math.sin(t * 1.6) * 0.38, Math.sin(t * 2.1) * 0.05);
    if (fin) v.position.x = lerp(v.position.x, XS[m.bon], lisse((t - R.tFin) / 0.8));
  }
  bl.forEach(({ q, y, i }) => { q.position.y = y + Math.sin(t * 1.2 + i) * 0.5; q.rotation.set(t * 0.4 + i, t * 0.6 + i * 2, 0.2); });
  // camera : avance pendant la reflexion, saute sur la bonne balle a la reponse
  const av = fin ? 1 : clamp(u / PENSE);
  let cx = 0.2 + 1.3 * Math.sin(t * 0.55), cy = 5.6 + 0.3 * Math.sin(t * 0.8), cz = 21.2 - 1.6 * av, vise = V(0, 6.0, 0), fov = 44;
  if (t < ACC) { const a = lisse(t / ACC); cz = lerp(18.6, 21.2, a); cy = lerp(4.8, 5.6, a); }
  if (rev && !fin) { const w = Math.sin(Math.PI * clamp(dr / (PER - PENSE))) ; vise.lerp(V(XS[m.bon], 5.6, 0), 0.5 * w); fov = 44 - 5 * w; }
  if (fin) { const w = lisse((t - R.tFin) / 0.8); vise = V(lerp(XS[m.bon] * 0.5, XS[m.bon], w), lerp(6.0, 4.9, w), 0); cz = lerp(19.6, 24.5, w); cx = lerp(cx, XS[m.bon], w); }
  if (o.couverture) { cx = 0.3; cy = 5.2; cz = 19.4; vise = V(0, 5.9, 0); fov = 44; }
  const tr = rev && dr < 0.3 ? (0.3 - dr) * 0.4 : 0;
  cam.position.set(cx + Math.sin(t * 90) * tr, cy + Math.sin(t * 71) * tr, cz); cam.fov = fov; cam.lookAt(vise); cam.rotateZ(0.02 * Math.sin(t * 0.7)); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return { r, u, m, rev, dr, fin, dem, P };
}
function hudVrai(t, e, o = {}) {
  const { r, u, m, rev, dr, fin, dem, P } = e, n = R.n;
  if (o.couverture) {
    txt('ONLY ONE', W / 2, 240, 150); txt('IS REAL!', W / 2, 400, 170, { c: '#FFE14A' });
    puce(`WHICH ONE IS ${m.nom}?`, W / 2, 560, 58, '#2BF0E4', { rot: -0.02 });
    return;
  }
  if (t < ACC) { // accroche, complete des la premiere image
    txt('2 FAKES.', W / 2, 290, 150); txt('1 REAL.', W / 2, 450, 176, { c: '#FFE14A', s: 1 + 0.04 * Math.sin(t * 9) });
    puce('CAN YOU GET 6/6?', W / 2, 615, 64, '#2BF0E4', { rot: -0.03 });
    return;
  }
  for (const mm of (R.ep.messages ?? [])) if (t >= mm.t && t < mm.t + mm.d) { const dm = t - mm.t; puce(mm.texte, W / 2, 1735, 52, mm.fond, { c: mm.c, s: rebond(dm / 0.3) * clamp((mm.d - dm) / 0.2) * (1 + 0.04 * Math.sin(t * 10)), rot: -0.025 }); }
  if (dem) { txt('NO ANSWER!', W / 2, 235, 118, { s: rebond(dr / 0.3) }); txt('A, B OR C?', W / 2, 375, 134, { c: '#FFE14A', s: rebond((dr - 0.1) / 0.3) * (1 + 0.03 * Math.sin(t * 9)) }); puce('TELL ME IN THE COMMENTS!', W / 2, 505, 52, '#2BF0E4', { s: rebond((dr - 1.4) / 0.3), rot: -0.02 }); puce(R.ep.youtube ? 'SUBSCRIBE FOR MORE!' : 'FOLLOW FOR MORE!', W / 2, 1735, 56, '#7B3DFF', { c: '#fff', s: rebond((dr - 2.4) / 0.3) * (1 + 0.04 * Math.sin(t * 9)) }); return; }
  if (!fin) {
    const a = 'ONLY ONE IS ', b = 'REAL!', px = 74, wa = mesure(a, px), wb = mesure(b, px), x0 = W / 2 - (wa + wb) / 2;
    if (R.ep.acc === 0 && t < 2.6) txt('2 FAKES. 1 REAL.', W / 2, 235, 100, { c: '#FFE14A', s: 1 + 0.03 * Math.sin(t * 11) });
    else { txt(a, x0, 250, px, { align: 'left' }); txt(b, x0 + wa, 250, px, { align: 'left', c: '#FFE14A' }); }
    for (let i = 0; i < n; i++) { // avancement
      const x = W / 2 + (i - (n - 1) / 2) * 62, fait = i < r || (i === r && rev);
      G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(x, 348, 23, 0, 7); G.fill();
      G.fillStyle = fait ? '#2BF0E4' : i === r ? '#FFE14A' : '#fff'; G.beginPath(); G.arc(x, 345, i === r ? 17 + 2 * Math.sin(t * 8) : 15, 0, 7); G.fill();
    }
    // chrono
    const sec = clamp(5 - Math.floor(u), 1, 5), fr = u - Math.floor(u), Rc = 66, pop = rev ? 1 : 1 + 0.16 * Math.max(0, 1 - fr * 5);
    G.save(); G.translate(132, 490); G.scale(pop, pop);
    G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(0, 10, Rc + 20, 0, 7); G.fill(); G.beginPath(); G.arc(0, 0, Rc + 20, 0, 7); G.fill();
    G.fillStyle = '#fff'; G.beginPath(); G.arc(0, 0, Rc + 10, 0, 7); G.fill();
    G.fillStyle = rev ? '#2BF0E4' : sec === 1 ? '#FF4FA3' : '#7B3DFF'; G.beginPath(); G.arc(0, 0, Rc - 2, 0, 7); G.fill();
    if (!rev) { G.strokeStyle = '#2BF0E4'; G.lineWidth = 11; G.lineCap = 'round'; G.beginPath(); G.arc(0, 0, Rc + 4, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * clamp(1 - u / 5, 0.001, 1)); G.stroke(); }
    G.fillStyle = rev ? '#1B0F4A' : '#fff'; G.font = '92px ArchivoBlack'; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(rev ? 'ABC'[m.bon] : String(sec), 0, 6);
    G.restore();
    puce(`FLAG ${r + 1}/${n}`, 940, 490, 40, '#fff');
    if (!rev) { txt('WHICH ONE IS', W / 2 + 10, 440, 44, { bord: 12 }); puce(`${m.nom}?`, W / 2 + 10, 520, 62, '#FFE14A', { s: rebond(u / 0.3) }); }
    else { txt('THE REAL ONE IS', W / 2 + 10, 440, 44, { bord: 12 }); puce(`${'ABC'[m.bon]}!`, W / 2 + 10, 520, 70, '#2BF0E4', { s: rebond(dr / 0.25) }); }
    if (rev) P.forEach((p) => {
      if (p.bon) { const [x, y] = ecran(V(p.x, p.y + RV * 1.15 + 0.55, p.z)); puce('REAL!', x, y, 54, '#FFE14A', { s: rebond(dr / 0.25), rot: -0.05 }); }
      else if (p.chute > -5) { const [x, y] = ecran(V(p.x, p.y + RV + 0.5, p.z)); puce('FAKE', clamp(x, 110, W - 110), y, 44, '#FF4FA3', { c: '#fff', s: rebond(dr / 0.25), rot: 0.06 }); }
    });
  } else {
    const dt = t - R.tFin;
    if (dt < 1.7) { txt('DID YOU GET', W / 2, 290, 112, { s: rebond(dt / 0.3) }); txt(`${n}/${n}?`, W / 2, 450, 180, { c: '#FFE14A', s: rebond((dt - 0.1) / 0.3) }); }
    else { txt('ONE FAKE IS A', W / 2, 270, 96, { s: rebond((dt - 1.7) / 0.3) }); txt('REAL COUNTRY!', W / 2, 395, 104, { c: '#FFE14A', s: rebond((dt - 1.8) / 0.3) }); puce('WHICH ONE? COMMENT!', W / 2, 535, 54, '#2BF0E4', { s: rebond((dt - 2.1) / 0.3) * (1 + 0.04 * Math.sin(t * 9)), rot: -0.02 }); }
    if (dt > 1.2) {
      const sc = rebond((dt - 1.2) / 0.35) * (1 + 0.045 * Math.sin(t * 8));
      G.save(); G.translate(W / 2, 1330); G.scale(sc, sc);
      G.fillStyle = '#1B0F4A'; G.beginPath(); G.roundRect(-330, -84, 660, 190, 95); G.fill();
      G.fillStyle = '#7B3DFF'; G.beginPath(); G.roundRect(-318, -84, 636, 156, 78); G.fill();
      G.fillStyle = '#fff'; G.font = '104px ArchivoBlack'; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText('FOLLOW', 0, 2);
      G.restore();
      puce('FOR MORE FLAG GAMES', W / 2, 1480, 46, '#FFE14A', { s: rebond((dt - 1.4) / 0.35) });
    }
  }
}
function imageVrai(t, o = {}) {
  const tt = o.couverture ? ACC + 2.0 : t;
  const e = majVrai(tt, o);
  renderer.render(R.scene, R.cam);
  G.drawImage(canvas, 0, 0);
  hudVrai(tt, e, o);
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}

// =====================================================================
// JEU 3 : FLAG CUBE (un cube 3 x 3 melange se resout tout seul en drapeau : devine avant le dernier coup)
// Regle VEXO : la DERNIERE manche n'a jamais de reponse, VEXO demande de repondre en commentaire.
// =====================================================================
const KPER = 6.2, KPENSE = 5.0, KDEB = 0.6, KCOUP = 0.5, KN = 8;
let K = null;
const DEB = (r) => (r === 0 ? K.ep.debut ?? KDEB : KDEB), COUP = (r) => (r === 0 ? K.ep.coup ?? KCOUP : KCOUP); // manche 1 : le cube peut deja tourner a la 1re image
function melange(bandes, graine) { // renvoie les etats du cube, du melange (0) au drapeau (KN), et les coups
  let a = graine >>> 0;
  const rnd = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let x = Math.imul(a ^ a >>> 15, 1 | a); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  const resolu = [0, 1, 2].map((r) => [0, 1, 2].map((c) => (bandes[0] === 'h' ? r : c)));
  const jouer = (g, m) => { const n = g.map((l) => l.slice()); for (let j = 0; j < 3; j++) { const k = ((j - m.dir) % 3 + 3) % 3; if (m.type === 'l') n[m.i][j] = g[m.i][k]; else n[j][m.i] = g[k][m.i]; } return n; };
  const egal = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  for (let essai = 0; essai < 200; essai++) {
    let g = resolu, coups = [], etats = [resolu], ok = true;
    for (let i = 0; i < KN && ok; i++) {
      let fait = false;
      for (let k = 0; k < 30 && !fait; k++) {
        const m = { type: rnd() < 0.5 ? 'l' : 'c', i: Math.floor(rnd() * 3), dir: rnd() < 0.5 ? 1 : -1 }, n = jouer(g, m), d = coups[coups.length - 1];
        if (egal(n, g) || etats.some((e) => egal(e, n)) || (d && d.type === m.type && d.i === m.i)) continue;
        g = n; coups.push(m); etats.push(n); fait = true;
      }
      ok = fait;
    }
    const faux = g.flat().filter((v, i) => v !== resolu.flat()[i]).length;
    if (ok && faux >= 5) return { etats: etats.reverse(), coups: coups.reverse().map((m) => ({ ...m, dir: -m.dir })) };
  }
  throw new Error('melange impossible');
}
function initCube(ep) {
  const n = ep.manches.length, tFin = KPER * (n - 1) + KPENSE, duree = tFin + (ep.fin ?? 5.2);
  const evts = [{ t: 0, nom: 'apparition' }];
  ep.manches.forEach((m, r) => {
    const t0 = KPER * r;
    if (r) evts.push({ t: t0, nom: 'transition', gain: 0.7 });
    for (let j = 0; j < KN; j++) { const tt = t0 + (r ? KDEB : ep.debut ?? KDEB) + (r ? KCOUP : ep.coup ?? KCOUP) * j; if (tt >= 0) evts.push({ t: tt, nom: j === KN - 1 ? 'tic_final' : 'tic', gain: 0.75 }); }
    if (r < n - 1) evts.push({ t: t0 + KPENSE, nom: 'bonne_reponse' }, { t: t0 + KPENSE + 0.05, nom: 'elimination', gain: 0.6 });
    m.jeu = melange(m.bandes, (ep.graine ?? 7) * 1000 + r * 97 + 13);
  });
  evts.push({ t: tFin, nom: 'suspense' }, { t: tFin + 1.2, nom: 'cta' });
  (ep.messages ?? []).forEach((mm) => { if (mm.son) evts.push({ t: mm.t, nom: mm.son }); });
  K = { ep, n, tFin, duree };
  window.jeuInfo = { nom: ep.nom, duree, evenements: evts, paroles: ep.voix.map((v, i) => ({ t: v.t, ligne: i + 1 })), tempo: ep.tempo ?? 1.1, musique: ep.musique ?? 0.34 };
}
function construireCube() {
  const scene = new THREE.Scene();
  ciel(scene, { fog: [50, 170], soleil: [5, 16, 12], ombre: 2048 });
  const dessus = canvasTex(1024, 1024, (g) => {
    for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#5B22DE' : '#7B3DFF'; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 512, i * Math.PI / 8, (i + 1) * Math.PI / 8); g.fill(); }
    g.strokeStyle = '#2BF0E4'; g.lineWidth = 34; g.beginPath(); g.arc(512, 512, 490, 0, 7); g.stroke();
  });
  const RP = 9.4;
  const plat = new THREE.Mesh(new THREE.CylinderGeometry(RP, RP * 0.92, 1.0, 96), [toy(NUIT), toy(0xffffff, { map: dessus, roughness: 0.5 }), toy(NUIT)]); plat.position.y = -0.5; scene.add(plat);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(RP * 0.86, 7, 64), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); cone.rotation.x = Math.PI; cone.position.y = -4.5; scene.add(cone);
  const zs = (j) => -0.6 - Math.abs(XS[j]) * 0.12;
  const socles = ['A', 'B', 'C'].map((lettre, j) => {
    const lt = canvasTex(1536, 256, (g) => { g.fillStyle = '#19D8E6'; g.fillRect(0, 0, 1536, 256); g.fillStyle = '#fff'; g.fillRect(0, 0, 1536, 26); g.fillStyle = '#1B0F4A'; g.font = '200px ArchivoBlack'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(lettre, 0, 150); g.fillText(lettre, 1536, 150); });
    const so = new THREE.Mesh(new THREE.CylinderGeometry(1.22, 1.32, HS[j], 48), [toy(0xffffff, { map: lt, roughness: 0.4 }), toy(JAUNE), toy(TURQ)]); scene.add(so); return so;
  });
  const trous = XS.map((x, j) => { const q = new THREE.Mesh(new THREE.CircleGeometry(1.34, 40), new THREE.MeshBasicMaterial({ color: 0x120A33 })); q.rotation.x = -Math.PI / 2; q.position.set(x, 0.012, zs(j)); q.userData.noShadow = true; scene.add(q); return q; });
  const balles = K.ep.manches.map((m) => m.options.map(([code], j) => {
    const g = new THREE.Group();
    const norm = ball(code, { r: RV, seg: 56, humeur: 'normal', regard: [(1 - j) * 0.3, 0.45] });
    const peur = ball(code, { r: RV, seg: 56, humeur: 'peur', regard: [0, 0.6] });
    g.add(norm, peur); g.visible = false; scene.add(g); return { g, norm, peur };
  }));
  // le cube : corps violet nuit, 9 tuiles devant (+ 1 pour la tuile qui fait le tour), tuiles claires sur les autres faces
  const cube = new THREE.Group(); scene.add(cube);
  cube.add(new THREE.Mesh(new RoundedBoxGeometry(3.7, 3.7, 3.7, 6, 0.32), toy(NUIT, { roughness: 0.35 })));
  const tg = new RoundedBoxGeometry(1.06, 1.06, 0.2, 4, 0.09);
  const tuiles = Array.from({ length: 10 }, () => { const q = new THREE.Mesh(tg, toy(0xffffff, { roughness: 0.22, clearcoat: 1 })); q.position.z = 1.86; cube.add(q); return q; });
  const cote = toy(0xC9B8FF, { roughness: 0.3 });
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
    const h = new THREE.Mesh(tg, cote); h.rotation.x = Math.PI / 2; h.position.set((c - 1) * 1.16, 1.86, (r - 1) * 1.16); cube.add(h);
    for (const sx of [-1, 1]) { const d = new THREE.Mesh(tg, cote); d.rotation.y = Math.PI / 2; d.position.set(sx * 1.86, (1 - r) * 1.16, (c - 1) * 1.16); cube.add(d); }
  }
  const vx = {
    cherche: vexo({ humeur: 'cherche', penche: 0.1, mainD: V(-1.5, 2.6, 0.5), mainG: V(1.2, 1.2, 0.5), tete: [0.05, 0.35, 0.05] }),
    content: vexo({ humeur: 'content', penche: 0.08, mainD: V(-1.3, 3.2, 0.4), mainG: V(1.3, 3.2, 0.4), tete: [0.05, 0.2, 0] }),
    clin: vexo({ humeur: 'clin', penche: 0.08, mainD: V(-1.35, 3.3, 0.4), mainG: V(1.3, 1.6, 0.6), tete: [0.06, 0.1, 0.08] }),
  };
  Object.values(vx).forEach((v) => scene.add(v));
  soleil(scene, 16, 34, -90, 15);
  nuages(scene, [[-15, 12, -40, 2.8], [14, 15, -55, 3.4], [-2, 20, -80, 3.6], [-12, -6, -8, 3.0], [13, -7, -14, 3.2], [0, -11, -40, 4.6], [-20, 2, -30, 2.4]]);
  const bl = [[-9.6, 2.2, -1, 1.6, TURQ], [9.8, 3.4, -4, 1.8, ROSE], [-10.5, 6.0, -12, 2.0, JAUNE], [10.6, 7.2, -14, 1.7, BLANC], [-8.5, 11.5, -16, 1.4, ROSE], [8.8, 12.5, -18, 1.5, TURQ]].map(([x, y, z, sc, c], i) => { const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.18), toy(c)); q.position.set(x, y, z); q.scale.setScalar(sc); scene.add(q); return { q, y, i }; });
  ile(scene, -16, 0, -34, 4.6, 0x19C6D8); ile(scene, 17, 3, -46, 5.4, 0xFF8FCB);
  ombres(scene);
  const cam = new THREE.PerspectiveCamera(44, W / H, 0.1, 400);
  Object.assign(K, { scene, socles, trous, balles, cube, tuiles, vx, bl, cam, zs });
  C = { cam };
}
function majCube(t, o = {}) {
  const { scene, socles, trous, balles, cube, tuiles, vx, bl, cam, ep, n, zs } = K;
  const fin = t >= K.tFin;
  const r = fin ? n - 1 : clamp(Math.floor(t / KPER), 0, n - 1), u = t - KPER * r, m = ep.manches[r], der = r === n - 1;
  const rev = !der && u >= KPENSE, dr = u - KPENSE;
  // etat du cube : coup en cours et avancement
  const x = clamp((u - DEB(r)) / COUP(r), 0, KN), ic = Math.min(KN - 1, Math.floor(x)), f = x >= KN ? 1 : lisse((x - ic) / 0.82), restants = KN - Math.floor(x + 0.0001);
  const g = m.jeu.etats[f >= 1 ? ic + 1 : ic], mv = m.jeu.coups[ic], col = (v) => m.bandes[1 + v];
  const P0 = 1.16; let k = 0;
  for (let rr = 0; rr < 3; rr++) for (let cc = 0; cc < 3; cc++) {
    const q = tuiles[k++]; q.material.color.set(col(g[rr][cc])); q.scale.set(1, 1, 1);
    let px = cc - 1, py = 1 - rr;
    const dansLigne = f < 1 && (mv.type === 'l' ? rr === mv.i : cc === mv.i), pos = mv.type === 'l' ? cc : rr;
    if (dansLigne) {
      const sort = pos === (mv.dir > 0 ? 2 : 0);
      const d = sort ? mv.dir * f / 2 : mv.dir * f;
      if (mv.type === 'l') { px += d; if (sort) q.scale.x = Math.max(0.001, 1 - f); } else { py -= d; if (sort) q.scale.y = Math.max(0.001, 1 - f); }
    }
    q.position.set(px * P0, py * P0, 1.86);
  }
  const extra = tuiles[9]; extra.visible = f < 1;
  if (f < 1) { // la tuile qui sort d'un cote rentre de l'autre
    const bout = mv.dir > 0 ? 2 : 0, entre = mv.dir > 0 ? 0 : 2, v = mv.type === 'l' ? g[mv.i][bout] : g[bout][mv.i];
    extra.material.color.set(col(v)); extra.scale.set(1, 1, 1);
    const d = (entre - 1) - mv.dir * (1 - f) / 2;
    if (mv.type === 'l') { extra.scale.x = Math.max(0.001, f); extra.position.set(d * P0, (1 - mv.i) * P0, 1.86); }
    else { extra.scale.y = Math.max(0.001, f); extra.position.set((mv.i - 1) * P0, -d * P0, 1.86); }
  }
  const coupF = x - Math.floor(x), tape = x > 0 && x < KN ? Math.max(0, 1 - coupF * 4) : 0, resolu = x >= KN;
  const fete = resolu ? Math.max(0, 1 - (u - (DEB(r) + COUP(r) * KN)) * 2.2) : 0;
  cube.position.set(0.05, 8.55 + Math.sin(t * 1.7) * 0.16, -2.2); cube.scale.setScalar(0.88 * (1 + 0.035 * tape + 0.1 * fete));
  cube.rotation.set(0.1 + Math.sin(t * 1.1) * 0.03, -0.16 + Math.sin(t * 0.8) * 0.09, Math.sin(t * 1.3) * 0.025 + (resolu ? 0 : 0.02 * Math.sin(x * Math.PI)));
  // balles
  const P = [];
  balles.forEach((mb, i) => mb.forEach((b, j) => {
    b.g.visible = i === r;
    if (i !== r) return;
    const bon = j === m.bon;
    const chute = !bon && rev ? Math.min(0, -15 * Math.max(0, dr - 0.12 - j * 0.05) ** 2) : 0;
    let y = HS[j] + RV + chute, rz = 0, ech = 1;
    y += (r > 0 && u < 0.7 ? 1 - rebond(clamp(u / 0.7 - j * 0.08)) : 0) * 9;
    if (!rev) y += Math.abs(Math.sin(t * (fin ? 7 : 5) + j * 1.3)) * (fin ? 0.4 : 0.18);
    else if (bon) { const sa = Math.abs(Math.sin(dr * 6.5)); y += sa * 1.1 * Math.max(0.35, 1 - dr * 0.5); ech = 1 + 0.14 * rebond(dr / 0.3); rz = Math.sin(dr * 6.5) * 0.12; }
    else rz = Math.sin(dr * 14) * 0.25;
    b.norm.visible = !(!bon && rev); b.peur.visible = !bon && rev;
    b.g.position.set(XS[j], y, zs(j)); b.g.scale.setScalar(ech); b.g.rotation.set(0.02, -XS[j] * 0.06, rz);
    if (y < -8) b.g.visible = false;
    socles[j].position.set(XS[j], HS[j] / 2 + chute, zs(j)); socles[j].visible = chute > -8; trous[j].visible = chute < -0.3;
    P[j] = { x: XS[j], y, z: zs(j), bon, chute };
  }));
  const hum = fin ? 'clin' : rev ? 'content' : 'cherche';
  for (const [nom, v] of Object.entries(vx)) {
    v.visible = nom === hum;
    v.position.set(3.75, 6.3 + Math.sin(t * 2.6) * 0.2 + (rev ? 0.4 * Math.abs(Math.sin(dr * 6)) : 0), -2.6); v.scale.setScalar(0.72);
    v.rotation.set(0, -0.3, Math.sin(t * 2.1) * 0.05);
  }
  bl.forEach(({ q, y, i }) => { q.position.y = y + Math.sin(t * 1.2 + i) * 0.5; q.rotation.set(t * 0.4 + i, t * 0.6 + i * 2, 0.2); });
  let cx = 0.2 + 1.1 * Math.sin(t * 0.55), cy = 5.8 + 0.3 * Math.sin(t * 0.8), cz = 21.6 - 1.0 * clamp(u / KPENSE), vise = V(0, 6.2, 0);
  if (t < 0.9) cz -= (1 - lisse(t / 0.9)) * 3.2; // on part serre sur le cube, puis on recule
  if (o.couverture) { cx = 0.3; cy = 5.6; cz = 21.0; vise = V(0, 6.9, 0); }
  const tr = (rev && dr < 0.3 ? (0.3 - dr) * 0.4 : 0) + tape * 0.03;
  cam.position.set(cx + Math.sin(t * 90) * tr, cy + Math.sin(t * 71) * tr, cz); cam.lookAt(vise); cam.rotateZ(0.02 * Math.sin(t * 0.7)); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return { r, u, m, rev, dr, fin, der, P, restants: Math.max(0, restants), resolu, tape };
}
function hudCube(t, e, o = {}) {
  const { r, u, m, rev, dr, fin, der, P, restants, resolu, tape } = e, n = K.n, T1 = K.ep.titre?.[0] ?? 'GUESS THE FLAG', T2 = K.ep.titre?.[1] ?? 'BEFORE THE CUBE!';
  if (o.couverture) { txt(T1, W / 2, 200, 98); txt(T2, W / 2, 318, K.ep.titre ? 118 : 90, { c: '#FFE14A' }); }
  else if (fin) {
    const dt = t - K.tFin;
    txt('WHICH FLAG IS IT?', W / 2, 205, 86, { c: '#FFE14A', s: rebond(dt / 0.3) * (1 + 0.03 * Math.sin(t * 9)) });
    puce('TELL ME IN THE COMMENTS!', W / 2, 322, 50, '#2BF0E4', { s: rebond((dt - 0.25) / 0.3), rot: -0.02 });
  } else if (t < 2.4) { // accroche : le jeu tourne deja, le titre est complet des la premiere image
    const s = 1 + 0.05 * Math.sin(t * 11);
    txt(T1, W / 2, 200, 98); txt(T2, W / 2, 318, K.ep.titre ? 118 : 90, { c: '#FFE14A', s });
  } else {
    const a = 'GUESS BEFORE ', b = 'THE CUBE!', px = 62, wa = mesure(a, px), wb = mesure(b, px), x0 = W / 2 - (wa + wb) / 2;
    txt(a, x0, 235, px, { align: 'left' }); txt(b, x0 + wa, 235, px, { align: 'left', c: '#FFE14A' });
    for (let i = 0; i < n; i++) {
      const x = W / 2 + (i - (n - 1) / 2) * 62, fait = i < r || (i === r && rev);
      G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(x, 333, 23, 0, 7); G.fill();
      G.fillStyle = fait ? '#2BF0E4' : i === r ? '#FFE14A' : '#fff'; G.beginPath(); G.arc(x, 330, i === r ? 17 + 2 * Math.sin(t * 8) : 15, 0, 7); G.fill();
    }
  }
  if (!o.couverture) { // compteur de coups, a gauche du cube
    const Rc = 80, x = 132, y = 660, pop = 1 + 0.22 * tape;
    if (fin) {
      const sc = rebond((t - K.tFin - 0.9) / 0.35) * (1 + 0.05 * Math.sin(t * 8));
      if (t - K.tFin > 0.9) { puce(K.ep.youtube ? 'SUBSCRIBE' : 'FOLLOW', 168, 650, K.ep.youtube ? 38 : 54, '#7B3DFF', { c: '#fff', s: sc }); txt(K.ep.youtube || K.ep.plus ? 'FOR MORE' : 'FOR THE', 168, 740, 34, { bord: 10 }); txt(K.ep.youtube || K.ep.plus ? 'CUBES!' : 'ANSWER', 168, 782, 34, { bord: 10 }); }
    } else {
      G.save(); G.translate(x, y); G.scale(pop, pop);
      G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(0, 12, Rc + 22, 0, 7); G.fill(); G.beginPath(); G.arc(0, 0, Rc + 22, 0, 7); G.fill();
      G.fillStyle = '#fff'; G.beginPath(); G.arc(0, 0, Rc + 10, 0, 7); G.fill();
      G.fillStyle = resolu ? '#2BF0E4' : restants <= 2 ? '#FF4FA3' : '#7B3DFF'; G.beginPath(); G.arc(0, 0, Rc - 2, 0, 7); G.fill();
      G.fillStyle = resolu ? '#1B0F4A' : '#fff'; G.font = '112px ArchivoBlack'; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(String(restants), 0, 8);
      G.restore();
      txt('MOVES', x + 2, y + 140, 40, { c: '#FFE14A', bord: 12 }); txt('LEFT', x + 2, y + 186, 40, { c: '#FFE14A', bord: 12 });
    }
  }
  // relances au milieu de la video (ex. « LIKE + FOLLOW » juste apres la premiere reponse)
  if (!o.couverture) for (const mm of (K.ep.messages ?? [])) if (t >= mm.t && t < mm.t + mm.d) { const dm = t - mm.t, sc = rebond(dm / 0.3) * clamp((mm.d - dm) / 0.2) * (1 + 0.05 * Math.sin(t * 10)); puce(mm.texte, W / 2, 945, 50, mm.fond, { c: mm.c, s: sc, rot: -0.025 }); }
  // noms au-dessus des trois balles
  P.forEach((p, j) => {
    if (!p || p.chute < -0.2) return;
    const [x, y] = ecran(V(p.x, p.y + RV * (p.bon && rev ? 1.2 : 1) + 0.42, p.z)), nom = m.options[j][1];
    if (rev && p.bon) puce(`${nom}!`, clamp(x, mesure(`${nom}!`, 58) / 2 + 55, W - mesure(`${nom}!`, 58) / 2 - 55), y, 58, '#FFE14A', { s: rebond(dr / 0.25), rot: -0.04 });
    else puce(nom, clamp(x, 30 + mesure(nom, 32) / 2 + 30, W - 60 - mesure(nom, 32) / 2), y, 32, '#fff');
  });
  if (rev) P.forEach((p) => { if (p && !p.bon && p.chute > -5 && p.chute <= -0.2) { const [x, y] = ecran(V(p.x, p.y + RV + 0.5, p.z)); puce('NOPE', clamp(x, 110, W - 110), y, 40, '#FF4FA3', { c: '#fff', rot: 0.06 }); } });
}
function imageCube(t, o = {}) {
  const tt = o.couverture ? DEB(0) + COUP(0) * 5.0 : t;
  const e = majCube(tt, o);
  renderer.render(K.scene, K.cam);
  G.drawImage(canvas, 0, 0);
  hudCube(tt, e, o);
  return sortie.toDataURL('image/jpeg', o.q ?? 0.9);
}

// ================= jeu « le cube grossit » (Name It Before It Grows) =================
// manche = { code, nom, faux, paliers: [[n, duree, points], ...], phrase } ; bon:-1 = jamais de reponse. Points 0 = revelation.
let Q = null;
const TAILLE = { 3: 1.22, 9: 1.42, 17: 1.6, 33: 1.82, 75: 2.3 };
const IMG43 = {};
function loadFlag43(code) { return new Promise((ok, ko) => { const im = new Image(); im.onload = () => { IMG43[code] = im; ok(); }; im.onerror = ko; im.src = `../vexo3d/node_modules/flag-icons/flags/4x3/${code}.svg`; }); }
function grilleDrap(code, n) { // couleur dominante de chaque case (jamais de melange de couleurs)
  const p = 20, c = document.createElement('canvas'); c.width = c.height = n * p; const g = c.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingQuality = 'high'; g.drawImage(IMG43[code], 0, 0, n * p, n * p); const d = g.getImageData(0, 0, n * p, n * p).data, out = [];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const m = new Map();
    for (let j = 0; j < p; j++) for (let i = 0; i < p; i++) { const k = ((y * p + j) * n * p + x * p + i) * 4, cle = (d[k] / 40 | 0) * 100 + (d[k + 1] / 40 | 0) * 10 + (d[k + 2] / 40 | 0); let e = m.get(cle); if (!e) m.set(cle, e = [0, 0, 0, 0]); e[0]++; e[1] += d[k]; e[2] += d[k + 1]; e[3] += d[k + 2]; }
    const b = [...m.values()].sort((a, z) => z[0] - a[0])[0]; out.push(`rgb(${b.slice(1).map((v) => Math.round(v / b[0])).join(',')})`);
  }
  return out;
}
function faceTex(n, couleurs) {
  const T = 1500, p = T / n, j = n === 3 ? 16 : n === 9 ? 7 : n === 17 ? 4 : n === 33 ? 2.6 : 1.4;
  return canvasTex(T, T, (g) => {
    g.fillStyle = '#140B38'; g.fillRect(0, 0, T, T);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const X = x * p + j, Y = y * p + j, L = p - 2 * j; g.fillStyle = typeof couleurs === 'string' ? couleurs : couleurs[y * n + x];
      g.beginPath(); g.roundRect(X, Y, L, L, L * 0.13); g.fill();
      if (n <= 17) { g.fillStyle = 'rgba(255,255,255,0.20)'; g.beginPath(); g.roundRect(X + L * 0.08, Y + L * 0.06, L * 0.84, L * 0.13, L * 0.06); g.fill(); g.fillStyle = 'rgba(10,0,50,0.13)'; g.beginPath(); g.roundRect(X, Y + L * 0.9, L, L * 0.1, L * 0.05); g.fill(); }
    }
  });
}
function initGrandit(ep) {
  const evts = [], plan = []; let t = 0;
  ep.manches.forEach((m, r) => m.paliers.forEach(([n, d, pts], k) => {
    plan.push({ a: t, b: t + d, r, k, n, pts });
    evts.push({ t, nom: k === 0 ? 'transition' : pts || k < m.paliers.length - 1 ? 'niveau_suivant' : 'bonne_reponse', gain: k === 0 ? 0.7 : 0.9 });
    if (pts && !(m.bon === -1)) for (let j = Math.ceil(d) - 1; j >= 1; j--) evts.push({ t: t + d - j, nom: j === 1 ? 'tic_final' : 'tic', gain: 0.8 });
    if (k === 0 && m.faux) evts.push({ t: t + m.faux[1], nom: 'apparition' });
    if (n === 75) evts.push({ t: t + 0.15, nom: 'elimination' });
    t += d;
  }));
  const der = plan[plan.length - 1]; for (let j = 5; j >= 1; j--) evts.push({ t: der.a + 5.5 - j, nom: j === 1 ? 'tic_final' : 'tic', gain: 0.8 });
  evts.push({ t: der.a + 5.5, nom: 'suspense', gain: 0.6 });
  (ep.messages ?? []).forEach((mm) => { if (mm.son) evts.push({ t: mm.t, nom: mm.son }); });
  Q = { ep, plan, duree: t, der };
  window.jeuInfo = { nom: ep.nom, duree: t, evenements: evts, paroles: (ep.voix ?? []).map((v, i) => ({ t: v.t, ligne: i + 1 })), tempo: ep.tempo ?? 1.1, musique: ep.musique ?? 0.36, plan };
}
function construireGrandit() {
  const scene = new THREE.Scene();
  ciel(scene, { fog: [50, 170], soleil: [5, 16, 12], ombre: 2048 });
  const dessus = canvasTex(1024, 1024, (g) => { for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? '#5B22DE' : '#7B3DFF'; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 512, i * Math.PI / 8, (i + 1) * Math.PI / 8); g.fill(); } g.strokeStyle = '#2BF0E4'; g.lineWidth = 34; g.beginPath(); g.arc(512, 512, 490, 0, 7); g.stroke(); });
  const plat = new THREE.Mesh(new THREE.CylinderGeometry(8.4, 7.8, 1.0, 96), [toy(NUIT), toy(0xffffff, { map: dessus, roughness: 0.5 }), toy(NUIT)]); plat.position.y = -0.5; scene.add(plat);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(7.2, 7, 64), toy(NUIT, { roughness: 0.7, clearcoat: 0 })); cone.rotation.x = Math.PI; cone.position.y = -4.5; scene.add(cone);
  const cube = new THREE.Group(); scene.add(cube);
  cube.add(new THREE.Mesh(new RoundedBoxGeometry(3.7, 3.7, 3.7, 6, 0.2), toy(0x140B38, { roughness: 0.35 })));
  const pg = new THREE.PlaneGeometry(3.42, 3.42), mk = (tex, e = 0.42) => new THREE.MeshPhysicalMaterial({ map: tex, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: e, roughness: 0.3, clearcoat: 0.7, clearcoatRoughness: 0.25 });
  const face = new THREE.Mesh(pg, new THREE.MeshBasicMaterial()); face.position.z = 1.856; cube.add(face);
  const autres = [[0, Math.PI / 2, 1.856, 0, 0], [0, -Math.PI / 2, -1.856, 0, 0], [-Math.PI / 2, 0, 0, 1.856, 0], [0, Math.PI, 0, 0, -1.856]].map(([rx, ry, x, y, z]) => { const q = new THREE.Mesh(pg, face.material); q.rotation.set(rx, ry, 0); q.position.set(x, y, z); cube.add(q); return q; });
  const mats = {}, cotes = {};
  Q.plan.forEach((p) => { const c = Q.ep.manches[p.r].code; mats[`${c}${p.n}`] = mk(faceTex(p.n, grilleDrap(c, p.n))); cotes[p.n] ??= mk(faceTex(p.n, '#C9B8FF'), 0.15); });
  const vx = {
    cherche: vexo({ humeur: 'cherche', penche: 0.05, mainD: V(-1.5, 2.6, 0.5), mainG: V(1.2, 1.2, 0.5), tete: [0.02, 0.3, 0.05] }),
    crie: vexo({ humeur: 'content', penche: 0.05, mainD: V(-1.4, 1.4, 0.6), mainG: V(1.6, 3.3, 0.3), tete: [-0.05, 0.15, -0.05] }),
    wow: vexo({ humeur: 'wow', penche: 0.02, mainD: V(-1.4, 3.0, 0.4), mainG: V(1.4, 3.0, 0.4), tete: [-0.12, 0.3, 0] }),
    content: vexo({ humeur: 'content', penche: 0.05, mainD: V(-1.3, 3.2, 0.4), mainG: V(1.3, 3.2, 0.4), tete: [0, 0.2, 0] }),
    clin: vexo({ humeur: 'clin', penche: 0.05, mainD: V(-1.35, 3.3, 0.4), mainG: V(1.3, 1.6, 0.6), tete: [0.04, 0.1, 0.08] }),
  };
  Object.values(vx).forEach((v) => scene.add(v));
  const balles = Q.ep.manches.map((m) => { if (m.bon === -1) return null; const b = ball(m.code, { r: 1.25, seg: 64, humeur: 'normal', regard: [-0.2, 0.25] }); b.visible = false; scene.add(b); return b; });
  const eclats = Array.from({ length: 26 }, (_, i) => { const q = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.34, 0.34, 3, 0.07), toy([TURQ, JAUNE, ROSE, BLANC, VIOLET][i % 5])); scene.add(q); return q; });
  soleil(scene, 16, 34, -90, 15);
  nuages(scene, [[-15, 12, -40, 2.8], [14, 15, -55, 3.4], [-2, 20, -80, 3.6], [-12, -6, -8, 3.0], [13, -7, -14, 3.2], [0, -11, -40, 4.6], [-20, 2, -30, 2.4]]);
  const bl = [[-10.5, 6.0, -12, 2.0, JAUNE], [10.6, 7.2, -14, 1.7, BLANC], [-8.5, 11.5, -16, 1.4, ROSE], [8.8, 12.5, -18, 1.5, TURQ]].map(([x, y, z, sc, c], i) => { const q = new THREE.Mesh(new RoundedBoxGeometry(1, 1, 1, 4, 0.18), toy(c)); q.position.set(x, y, z); q.scale.setScalar(sc); scene.add(q); return { q, y, i }; });
  ile(scene, -16, 0, -34, 4.6, 0x19C6D8); ile(scene, 17, 3, -46, 5.4, 0xFF8FCB);
  ombres(scene);
  const cam = new THREE.PerspectiveCamera(44, W / H, 0.1, 400);
  Object.assign(Q, { scene, cube, face, autres, mats, cotes, vx, balles, eclats, bl, cam }); C = { cam };
}
function majGrandit(t, o = {}) {
  const { plan, ep, cube, face, autres, mats, cotes, vx, balles, eclats, bl, cam } = Q;
  let i = plan.findIndex((p) => t < p.b); if (i < 0) i = plan.length - 1;
  const p = plan[i], av = i ? plan[i - 1] : null, u = t - p.a, m = ep.manches[p.r], der = m.bon === -1, rev = p.pts === 0 && !(plan[i + 1] && plan[i + 1].r === p.r), encore = p.pts === 0 && !rev;
  const D = 0.55, x = i ? clamp(u / D) : 1, demi = x < 0.5 && av, q = demi ? av : p; // tour complet : l'image change quand la face est de dos
  face.material = mats[`${ep.manches[q.r].code}${q.n}`]; autres.forEach((a) => { a.material = cotes[q.n]; });
  const s0 = av ? TAILLE[av.n] : TAILLE[p.n], s1 = TAILLE[p.n], gros = p.n === 75;
  let s = lerp(s0, s1, x < 1 ? rebond(x) : 1); s *= 1 + (u < 0.9 && i ? 0.05 * Math.sin((u - D) * 22) * Math.max(0, 1 - u / 0.9) * (u > D ? 1 : 0) : 0);
  if (!rev && !der && p.b - t < 0.5) s *= 1 + 0.025 * Math.sin(t * 60) * (1 - (p.b - t) / 0.5); // il tremble avant de grossir
  cube.scale.setScalar(s); cube.position.set(0, 6.55 + Math.sin(t * 1.7) * 0.12, -1.5);
  cube.rotation.set(0.07 + Math.sin(t * 1.1) * 0.03, -0.17 + Math.sin(t * 0.8) * 0.08 + (i ? lisse(x) * Math.PI * 2 : 0), Math.sin(t * 1.3) * 0.02);
  const dc = m.faux ? u - m.faux[1] : -1, crie = p.k === 0 && dc > 0, faute = p.k === 1 && m.faux && u < 1.9;
  const hum = o.couverture ? 'wow' : encore ? 'cherche' : rev ? (gros ? 'wow' : 'content') : faute ? 'wow' : crie ? 'crie' : der && u > 5.5 ? 'clin' : 'cherche';
  for (const [nom, v] of Object.entries(vx)) { v.visible = nom === hum; v.position.set(-2.65, 1.0 + Math.sin(t * 2.6) * 0.12 + (crie && dc < 0.5 ? 0.8 * Math.sin(dc / 0.5 * Math.PI) : 0) + (rev ? 0.35 * Math.abs(Math.sin(u * 6)) : 0), 3.4); v.scale.setScalar(0.74); v.rotation.set(0, 0.25, Math.sin(t * 2.1) * 0.05); }
  balles.forEach((b, r) => { if (!b) return; b.visible = rev && r === p.r; if (!b.visible) return; const dr = t - plan.find((z) => z.r === r && z.pts === 0 && !(plan[plan.indexOf(z) + 1]?.r === r)).a - 0.35, e = rebond(dr / 0.4), sa = Math.abs(Math.sin(Math.max(0, dr) * 5)); b.visible = dr > 0; b.position.set(2.15, 1.3 + sa * 0.7, 3.6); b.scale.setScalar(Math.max(0.01, e)); b.rotation.set(0, -0.15, Math.sin(dr * 5) * 0.1); });
  eclats.forEach((q2, k) => { const v = i ? u - 0.18 : -1; q2.visible = v > 0 && v < 1.1; if (!q2.visible) return; const a = k * 2.399, vit = 5.5 + (k % 5) * 1.3; q2.position.set(Math.cos(a) * vit * v * 1.1 + Math.cos(a) * 1.8, 6.5 + Math.sin(a) * (vit * v + 1.8) - 7 * v * v, 1.6 + (k % 3) * 0.6); q2.rotation.set(v * 7 + k, v * 5, k); q2.scale.setScalar((gros ? 1.6 : 1) * (1 - v / 1.1) + 0.01); });
  bl.forEach(({ q: z, y, i: k }) => { z.position.y = y + Math.sin(t * 1.2 + k) * 0.5; z.rotation.set(t * 0.4 + k, t * 0.6 + k * 2, 0.2); });
  let cx = 0.9 * Math.sin(t * 0.55), cz = 21.4 - 0.9 * clamp(u / 5); const tr = i && u > 0.3 && u < 0.7 ? (0.7 - u) * (gros ? 0.7 : 0.25) : 0;
  if (gros) cz = lerp(20.5, 22.2, lisse(u / 0.8)); if (o.couverture) { cx = 0.2; cz = 21; }
  cam.position.set(cx + Math.sin(t * 90) * tr, 6.0 + 0.25 * Math.sin(t * 0.8) + Math.sin(t * 71) * tr, cz); cam.lookAt(0, 6.2, 0); cam.rotateZ(0.015 * Math.sin(t * 0.7)); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return { p, u, m, der, rev, encore, i, dc, crie, faute, gros };
}
function bulleG(s, x, y, px, k, c = '#7B3DFF') {
  if (k <= 0) return; G.save(); G.translate(x, y); G.scale(k, k); G.rotate(-0.03); const w = mesure(s, px) + 70, h = px * 1.75;
  for (const passe of [0, 1]) { G.beginPath(); G.roundRect(0, -h, w, h, 40); G.moveTo(50, -12); G.lineTo(20, 62); G.lineTo(130, -12); G.closePath(); if (!passe) { G.strokeStyle = '#1B0F4A'; G.lineWidth = 20; G.lineJoin = 'round'; G.stroke(); } else { G.fillStyle = '#fff'; G.fill(); } }
  G.fillStyle = c; G.font = `${px}px ArchivoBlack`; G.textAlign = 'left'; G.textBaseline = 'middle'; G.fillText(s, 35, -h / 2 + 4); G.restore();
}
function hudGrandit(t, e, o = {}) {
  const { p, u, m, der, rev, encore, dc, crie, faute, gros } = e, n = Q.ep.manches.length, [T1, T2] = Q.ep.titre;
  if (o.couverture) { txt(Q.ep.couverture[0], W / 2, 210, 150, { c: '#FFE14A' }); txt(Q.ep.couverture[1], W / 2, 350, 92); return; }
  const fin = der && u > 5.5;
  if (fin) { const k = rebond((u - 5.5) / 0.3); txt('COMMENT THE FLAG', W / 2, 205, 88, { c: '#FFE14A', s: k * (1 + 0.02 * Math.sin(t * 9)) }); puce('+ YOUR SCORE OUT OF 12', W / 2, 322, 54, '#2BF0E4', { s: rebond((u - 5.8) / 0.3), rot: -0.02 }); }
  else if (rev) { const k = rebond(u / 0.3); txt(`${m.nom}!`, W / 2, 215, Math.min(140, 140 * 900 / mesure(`${m.nom}!`, 140)), { c: '#FFE14A', s: gros || p.k > 3 ? 1 : k }); if (gros) txt('75 x 75', W / 2, 352, 104, { s: rebond((u - 0.3) / 0.35) * (1 + 0.03 * Math.sin(t * 12)) }); else puce(`${p.n} x ${p.n}`, W / 2, 345, 50, '#2BF0E4', {}); }
  else if (encore) { txt(m.doute ?? 'STILL YEMEN?', W / 2, 215, 104, { c: '#FFE14A' }); puce('33 x 33... BIGGER!', W / 2, 345, 56, '#2BF0E4', { s: 1 + 0.04 * Math.sin(t * 14) }); }
  else if (t < 3) { txt(T1, W / 2, 200, 96); txt(T2, W / 2, 325, Math.min(124, 124 * 950 / mesure(T2, 124)), { c: '#FFE14A', s: 1 + 0.04 * Math.sin(t * 11) }); }
  else { // etapes : 3x3 = 3 points...
    txt(der ? 'LAST ONE: NO ANSWER!' : `FLAG ${p.r + 1} OF ${n}`, W / 2, 190, 66, der ? { c: '#FFE14A' } : {});
    [[3, 3], [9, 2], [17, 1]].forEach(([a, pts], k) => { const on = a === p.n, x = W / 2 + (k - 1) * 300; puce(`${a}x${a} = ${pts}`, x, 310, 44, on ? '#FFE14A' : k < p.k ? '#7C6BB8' : '#fff', { s: on ? 1.12 + 0.03 * Math.sin(t * 8) : 0.92, c: '#1B0F4A' }); });
  }
  if (!rev && !fin && !encore) {
    const reste = der ? clamp(5.5 - u, 0.001, 5.5) : p.b - t, tot = der ? 5.5 : p.b - p.a, y = 560, c = { 3: '#2BF0E4', 2: '#FFE14A', 1: '#FF6FB5' }[p.pts];
    const roue = (x, fond, col, gt, px, sous, k) => { G.save(); G.translate(x, y); G.scale(k, k); G.fillStyle = '#1B0F4A'; G.beginPath(); G.arc(0, 10, 100, 0, 7); G.fill(); G.fillStyle = '#fff'; G.beginPath(); G.arc(0, 0, 92, 0, 7); G.fill(); if (sous === null) { G.strokeStyle = '#19D8E6'; G.lineWidth = 17; G.lineCap = 'round'; G.beginPath(); G.arc(0, 0, 81, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * clamp(reste / tot) + 0.001); G.stroke(); } G.fillStyle = fond; G.beginPath(); G.arc(0, 0, 69, 0, 7); G.fill(); G.restore(); txt(gt, x, y, px, { c: col, s: k, bord: 14 }); if (sous) txt(sous, x, y + 142, 40, { c: '#FFE14A', bord: 12 }); };
    roue(130, c, '#fff', `+${p.pts}`, 84, p.pts > 1 ? 'POINTS' : 'POINT', 1 + 0.25 * Math.max(0, 1 - u / 0.4));
    const nb = Math.min(5, Math.ceil(reste - 1e-6)); roue(950, '#7B3DFF', '#fff', String(nb), 96, null, 1 + 0.12 * Math.max(0, 1 - (nb - reste) / 0.25));
  }
  if (crie) bulleG(m.faux[0], 345, 1345, 66, rebond(dc / 0.25) * (1 + 0.03 * Math.sin(t * 20)));
  if (faute && p.k === 1) bulleG(m.oups, 345, 1345, 58, rebond(u / 0.25), '#FF4FA3');
  if (rev && m.phrase && p === [...Q.plan].reverse().find((z) => z.r === p.r) && u > 0.6) bulleG(m.phrase, 345, 1345, 56, rebond((u - 0.6) / 0.25));
  for (const mm of (Q.ep.messages ?? [])) if (t >= mm.t && t < mm.t + mm.d) { const dm = t - mm.t; puce(mm.texte, W / 2, 462, 52, mm.fond, { c: mm.c, s: rebond(dm / 0.3) * clamp((mm.d - dm) / 0.2) * (1 + 0.04 * Math.sin(t * 10)), rot: -0.025 }); }
}
function imageGrandit(t, o = {}) { const tt = o.couverture ? Q.ep.tCouv ?? 1 : t, e = majGrandit(tt, o); renderer.render(Q.scene, Q.cam); G.drawImage(canvas, 0, 0); hudGrandit(tt, e, o); return sortie.toDataURL('image/jpeg', o.q ?? 0.9); }
window.imageJeu = (t, o = {}) => (Q ? imageGrandit(t, o) : K ? imageCube(t, o) : R ? imageVrai(t, o) : imageCourse(t, o));

(async () => {
  const codes = new Set(['us', 'br', 'in', 'ng', 'de', 'au', 'fr', 'ca']);
  let ep = null;
  if (QS.get('ep')) { ep = await (await fetch(`episodes/${QS.get('ep')}.json`)).json(); (ep.pays ?? []).forEach((p) => codes.add(p[0])); (ep.manches ?? []).forEach((m) => (m.options ?? [[m.code]]).forEach((c) => { c = Array.isArray(c) ? c[0] : c; if (!FAUX[c]) codes.add(c); })); }
  await Promise.all([...[...codes].map(loadFlag), document.fonts.load('100px ArchivoBlack')]);
  if (ep && ep.jeu === 'grandit') { await Promise.all(ep.manches.map((m) => loadFlag43(m.code))); initGrandit(ep); construireGrandit(); } else if (ep && ep.jeu === 'cube') { initCube(ep); construireCube(); } else if (ep && ep.jeu === 'vrai') { initVrai(ep); construireVrai(); } else if (ep) { initCourse(ep); construireCourse(); }
  window.pret = true;
})();

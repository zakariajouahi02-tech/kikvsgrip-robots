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
  'de-inverse': ['#FFCE00', '#DD0000', '#000000'],
  'de-melange': ['#000000', '#FFCE00', '#DD0000'],
};
function flagTex(code) {
  return canvasTex(768, 768, (g, w, h) => {
    if (FAUX[code]) FAUX[code].forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * h / 3, w, h / 3 + 1); });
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
  const geo = new THREE.SphereGeometry(1, 72, 48);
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
  sol.shadow.mapSize.set(4096, 4096);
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
  scene.traverse((o) => { if (o.isMesh && !o.userData.noShadow && !o.material.transparent && !Array.isArray(o.material) || (o.isMesh && Array.isArray(o.material))) { o.castShadow = true; o.receiveShadow = true; } });
  renderer.render(scene, cam);
  document.getElementById('hud').innerHTML = hud;
  return true;
};
(async () => {
  await Promise.all([...['us', 'br', 'in', 'ng', 'de', 'au', 'fr', 'ca'].map(loadFlag), document.fonts.load('100px ArchivoBlack')]);
  window.pret = true;
})();

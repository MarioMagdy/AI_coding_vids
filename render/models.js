// Hamada, the cars and the street. Everything is in simulation coordinates:
// x = across the road, y = along the road, z = up.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const mats = {};
export const mat = (c, o = {}) => mats[c + JSON.stringify(o)] ??= new THREE.MeshStandardMaterial({ color: c, roughness: .75, ...o });
const mesh = (g, m, x = 0, y = 0, z = 0) => { const k = new THREE.Mesh(g, typeof m === 'string' || typeof m === 'number' ? mat(m) : m); k.position.set(x, y, z); k.castShadow = k.receiveShadow = true; return k; };
const box = (w, l, h, x, y, z, c, r = .08) => mesh(new RoundedBoxGeometry(w, l, h, 3, Math.min(r, w / 2.01, l / 2.01, h / 2.01)), c, x, y, z);
const capsule = (a, b, r, c) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A); const k = mesh(new THREE.CapsuleGeometry(r, d.length(), 6, 14), c); k.position.copy(A).add(B).multiplyScalar(.5); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return k; };

export function label(text, { w = 512, h = 128, font = '90px Lalezar', fg = '#fff', bg = null, checker = false, dir = 'rtl' } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  if (checker) for (let i = 0; i * h / 2 < w; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? '#111' : '#fff'; g.fillRect(i * h / 2, j * h / 2, h / 2, h / 2); }
  if (text) { g.font = font; g.direction = dir; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg; g.fillText(text, w / 2, h / 2 + 4); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.MeshStandardMaterial({ map: t, roughness: .8, transparent: !bg && !checker });
}
// a flat sign standing upright; it faces along `face` ('x','-x','y','-y')
export function sign(m, w, h, x, y, z, face) {
  const k = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); const n = { x: [1, 0], '-x': [-1, 0], y: [0, 1], '-y': [0, -1] }[face];
  const up = new THREE.Vector3(0, 0, 1), nv = new THREE.Vector3(n[0], n[1], 0), right = up.clone().cross(nv);
  k.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(right, up, nv)); k.position.set(x, y, z); k.receiveShadow = true; return k;
}

const SKIN = '#25c2b3', DARK = '#17120f';
export function hamada(tint) {
  const skin = tint ?? SKIN, parts = {};
  const G = n => (parts[n] = new THREE.Group());
  const t = G('torso');
  const belly = mesh(new THREE.SphereGeometry(1, 40, 28), skin, 0, 0, .02); belly.scale.set(.21, .23, .29); t.add(belly);
  const sc = document.createElement('canvas'); sc.width = 256; sc.height = 64; const g = sc.getContext('2d'); g.fillStyle = '#ff5a3c'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#ffd23c';
  for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) { g.beginPath(); g.arc(i * 30 + (j % 2) * 15, 10 + j * 22, 6, 0, 7); g.fill(); }
  const st = new THREE.CanvasTexture(sc); st.colorSpace = THREE.SRGBColorSpace;
  const sg = new THREE.SphereGeometry(1, 40, 20, 0, 6.2832, 1.85, 1.3); sg.rotateX(Math.PI / 2);
  const shorts = mesh(sg, new THREE.MeshStandardMaterial({ map: st, roughness: .9, side: THREE.DoubleSide }), 0, 0, .02); shorts.scale.set(.219, .239, .299); t.add(shorts);
  const eyes = [];
  for (const s of [1, -1]) {
    const e = new THREE.Group(); e.position.set(.165, s * .088, .135); const w = mesh(new THREE.SphereGeometry(.088, 24, 18), mat('#ffffff', { roughness: .3 })); e.add(w);
    const p = mesh(new THREE.SphereGeometry(.041, 18, 12), mat('#0c0c0c', { roughness: .15 })); e.add(p); t.add(e);
    const b = capsule([0, -.055, 0], [0, .055, 0], .017, DARK); const bg = new THREE.Group(); bg.add(b); bg.position.set(.215, s * .088, .25); t.add(bg); eyes.push({ e, p, brow: bg, s });
  }
  for (const s of [1, -1]) { t.add(capsule([.225, s * .012, .030], [.205, s * .085, .012], .023, DARK)); t.add(capsule([.205, s * .085, .012], [.178, s * .125, .034], .015, DARK)); }
  const mouth = mesh(new THREE.SphereGeometry(1, 16, 12), mat('#5a1420'), .196, 0, -.035); mouth.scale.set(.02, .035, .012); t.add(mouth);
  for (const [x, y, a] of [[0, 0, 0], [.02, .03, .4], [.0, -.035, -.5]]) t.add(capsule([x, y, .30], [x + .02, y + a * .1, .385], .010, DARK));
  for (const s of ['l', 'r']) {
    const y = s === 'l' ? 1 : -1;
    const th = G('thigh_' + s); th.add(capsule([0, 0, 0], [0, 0, -.27], .043, skin)); th.add(capsule([0, 0, .04], [0, 0, -.07], .072, mat('#ff5a3c')));
    const f = G('foot_' + s); const toe = mesh(new THREE.SphereGeometry(1, 18, 12), skin, .055, 0, -.03); toe.scale.set(.115, .058, .032); f.add(toe); f.add(capsule([0, 0, 0], [0, 0, -.03], .038, skin));
    const fl = flop(); fl.position.set(.045, 0, -.055); f.add(fl); parts['flop_' + s] = fl;
    const ar = G('arm_' + s); ar.add(capsule([0, 0, 0], [0, .07 * y, -.15], .030, skin));
    const fo = G('fore_' + s); fo.add(capsule([0, 0, 0], [.02, .02 * y, -.13], .027, skin)); fo.add(mesh(new THREE.SphereGeometry(.045, 14, 10), skin, .02, .02 * y, -.15));
  }
  const root = new THREE.Group(); for (const n of ['torso', 'thigh_l', 'foot_l', 'thigh_r', 'foot_r', 'arm_l', 'fore_l', 'arm_r', 'fore_r']) root.add(parts[n]);
  return { root, parts, eyes, mouth };
}
export function flop() {
  const g = new THREE.Group(); const s = box(.27, .145, .03, 0, 0, -.004, '#f4f7ff', .03); g.add(s); g.add(box(.272, .147, .012, 0, 0, -.014, '#2a62ff', .006));
  for (const y of [1, -1]) g.add(capsule([.085, 0, .035], [-.01, y * .062, .012], .011, '#2a62ff')); return g;
}

const wheel = (x, y, r, w = .2) => { const g = new THREE.Group(); const a = mesh(new THREE.CylinderGeometry(r, r, w, 18), '#1c1c1e'); a.rotation.z = Math.PI / 2; const b = mesh(new THREE.CylinderGeometry(r * .5, r * .5, w + .02, 10), '#b9bcc2'); b.rotation.z = Math.PI / 2; g.add(a, b); g.position.set(x, y, r); g.userData.wheel = r; return g; };
const GLASS = mat('#22384a', { roughness: .15, metalness: .2 }), LAMP = mat('#fff6cf', { emissive: '#ffe9a0', emissiveIntensity: .6 }), RED = mat('#c3221c', { emissive: '#b01010', emissiveIntensity: .4 });
const COLORS = ['#c8432f', '#2f6fb0', '#e3b341', '#7d8a5a', '#8d3b72', '#d9d4c7', '#3f7f77'];
export function vehicle(kind, i) {
  const g = new THREE.Group(); const lamps = (w, y, z, r = .12) => { for (const s of [1, -1]) { const m = mesh(new THREE.SphereGeometry(r, 14, 10), LAMP, s * w, y, z); m.scale.y = .5; g.add(m); g.add(box(.22, .05, .14, s * w, -y, z, RED, .02)); } };
  if (kind <= 1) {
    const c = kind === 1 ? '#f6f4ee' : COLORS[i % COLORS.length];
    g.add(box(1.7, 4.15, .58, 0, 0, .58, c, .2), box(1.46, 2.15, .62, 0, -.2, 1.08, GLASS, .22), box(1.34, 1.5, .1, 0, -.25, 1.4, c, .05), box(1.72, .12, .16, 0, 2.05, .42, '#8b8d92', .05), box(1.72, .12, .16, 0, -2.05, .42, '#8b8d92', .05));
    lamps(.62, 2.06, .68); for (const x of [.8, -.8]) for (const y of [1.3, -1.3]) g.add(wheel(x, y, .33));
    if (kind === 1) { const ch = label('', { w: 1024, h: 64, checker: true }); g.add(sign(ch, 3.6, .2, .862, 0, .66, 'x'), sign(ch, 3.6, .2, -.862, 0, .66, '-x')); g.add(box(.6, .22, .2, 0, -.2, 1.54, '#ffd23c', .04)); const tx = label('تاكسي', { fg: '#111' }); g.add(sign(tx, .56, .17, 0, -.08, 1.545, 'y'), sign(tx, .56, .17, 0, -.32, 1.545, '-y')); }
  } else if (kind === 2) {              // the villain
    g.add(box(1.86, 4.7, 1.5, 0, 0, 1.18, '#f3f1ea', .22), box(1.89, 4.72, .22, 0, 0, .92, '#1f64c8', .05));
    g.add(box(1.6, .1, .66, 0, 2.31, 1.5, GLASS, .04)); g.add(box(1.88, 3.2, .5, 0, -.3, 1.52, GLASS, .05)); g.add(box(1.3, .08, .2, 0, 2.35, .72, '#2a2a2a', .03));
    lamps(.7, 2.34, .82, .15); for (const s of [1, -1]) { const b = box(.52, .1, .11, s * .62, 2.42, 1.06, '#141414', .04); b.rotation.y = s * -.42; g.add(b); }
    g.add(sign(label('مستعجل', { bg: '#c3221c', font: '92px Lalezar' }), 1.35, .26, 0, 2.385, 1.86, 'y')); g.add(sign(label('ماتزعلش', { bg: '#1f64c8', font: '92px Lalezar' }), 1.35, .3, 0, -2.37, 1.6, '-y'));
    for (const x of [.86, -.86]) for (const y of [1.45, -1.45]) g.add(wheel(x, y, .36));
    for (const [x, y, c] of [[.3, .4, '#8a5a2b'], [-.35, -.6, '#3c6e47'], [.1, -1.3, '#7a2f2f']]) { const b = box(.55, .8, .32, x, y, 2.08, c, .06); b.rotation.z = x; g.add(b); }
    const man = new THREE.Group(); man.add(capsule([0, 0, 0], [0, 0, .5], .15, '#e07b39'), mesh(new THREE.SphereGeometry(.14, 14, 10), '#b9764a', 0, 0, .78), capsule([0, 0, .42], [.42, .05, .7], .05, '#b9764a')); man.position.set(-1.0, .75, .95); man.scale.x = -1; man.rotation.y = -.18; g.add(man); g.userData.man = man;
  } else if (kind === 3) {
    g.add(box(1.1, 1.5, .5, 0, -.35, .5, '#17181b', .12), box(.62, .9, .72, 0, .75, .62, '#17181b', .2), box(1.2, 1.9, .1, 0, -.15, 1.62, '#f2b61e', .05), box(1.12, .08, .75, 0, -1.05, 1.18, '#f2b61e', .04), box(.8, .05, .5, 0, .82, 1.25, GLASS, .02));
    for (const [x, y] of [[.5, .72], [-.5, .72], [.5, -1.0], [-.5, -1.0]]) g.add(capsule([x, y, .7], [x, y, 1.58], .03, '#333')); g.add(capsule([0, 0, .8], [0, 0, 1.15], .16, '#a83232'), mesh(new THREE.SphereGeometry(.15, 14, 10), '#a9693f', 0, 0, 1.42));
    const l = mesh(new THREE.SphereGeometry(.13, 14, 10), LAMP, 0, 1.2, .72); g.add(l); g.add(wheel(0, .95, .24, .12), wheel(.52, -.7, .24, .14), wheel(-.52, -.7, .24, .14)); g.add(sign(label('الملك', { fg: '#ffd23c', bg: '#17181b' }), .95, .24, 0, -1.11, .72, '-y'));
  } else if (kind === 4) {
    g.add(box(2.35, 9.1, 2.3, 0, 0, 1.65, '#d8d3c4', .18), box(2.38, 9.13, .7, 0, 0, .95, '#b3262b', .1), box(2.39, 7.8, .72, 0, -.3, 2.05, GLASS, .05), box(2.1, .1, 1.0, 0, 4.53, 1.95, GLASS, .05)); lamps(.85, 4.56, .8, .15);
    g.add(sign(label('٣٥٧  رمسيس', { bg: '#111', fg: '#ffb52e' }), 1.6, .32, 0, 4.6, 2.62, 'y')); for (const x of [1.08, -1.08]) for (const y of [2.9, -2.7]) g.add(wheel(x, y, .46, .26));
  } else {
    g.add(box(.26, 1.2, .3, 0, 0, .62, '#c3221c', .1), box(.24, .7, .1, 0, -.25, .84, '#1a1a1a', .04), box(.56, .52, .52, 0, -.75, 1.08, '#ff7a1a', .05)); g.add(wheel(0, .68, .3, .12), wheel(0, -.62, .3, .12));
    g.add(capsule([0, -.2, .95], [0, -.05, 1.35], .15, '#2b3a67'), mesh(new THREE.SphereGeometry(.16, 14, 10), '#e8e8e8', 0, 0, 1.66), capsule([.16, -.05, 1.3], [.26, .42, 1.08], .045, '#2b3a67'), capsule([-.16, -.05, 1.3], [-.26, .42, 1.08], .045, '#2b3a67')); g.add(mesh(new THREE.SphereGeometry(.09, 10, 8), LAMP, 0, .82, .9));
  }
  return g;
}

// an open cafe front on the near pavement, y = -11 .. 7. Hamada can walk straight in.
function cafe() {
  const g = new THREE.Group(), wall = '#d9b988';
  g.add(box(8, 17.9, 11, -7.6, -2, 8.7, wall, .05));                                   // the flats above
  g.add(box(.2, 17.9, 3.3, -11.4, -2, 1.6, '#8a7a66', .02), box(8, .3, 3.3, -7.6, -10.85, 1.6, '#9c8a72', .02), box(8, .3, 3.3, -7.6, 6.85, 1.6, '#9c8a72', .02)); const fl = box(8, 17.9, .02, -7.6, -2, .0, '#8f7a5e', .005); g.add(fl);
  for (const y of [-5, 1]) g.add(box(.35, .35, 3.2, -3.85, y, 1.6, '#6b4226', .04));
  g.add(sign(label('قهوة المعلم', { w: 1536, h: 160, bg: '#0c5a3a', fg: '#ffd23c', font: '130px Lalezar' }), 11, 1.1, -3.5, -2, 3.75, 'x'));
  for (let y = -9.6; y < 6; y += 2.1) for (const z of [6.2, 9, 11.8]) { g.add(box(.08, 1.05, 1.4, -3.58, y, z, '#3a4a4f', .02)); if ((y * 10 + z * 7) % 3 < 1) g.add(box(.42, .72, .5, -3.35, y + .2, z - 1.05, '#e6e4dc', .04)); }
  for (const y of [-8, -3.4, 2.4]) { g.add(box(.7, 1.9, .12, -3.2, y, 5.3, '#b8a88c', .02)); ['#e8503a', '#f2f2f2', '#3b7dd8', '#f0c23c', '#58b368'].forEach((c, k) => g.add(box(.03, .3, .5, -2.83, y - .75 + k * .37, 5.05, c, .01))); }
  const bulb = mat('#ffe7a8', { emissive: '#ffd070', emissiveIntensity: 1.6 }); for (const y of [-8, -2, 4]) { g.add(mesh(new THREE.SphereGeometry(.12, 12, 10), bulb, -6, y, 2.7)); const l = new THREE.PointLight('#ffd9a0', 6, 9, 1.8); l.position.set(-6, y, 2.4); g.add(l); }
  const chair = (x, y, a, man) => { const c = new THREE.Group(); c.add(box(.42, .42, .05, 0, 0, .42, '#a9743f', .02), box(.05, .42, .5, -.2, 0, .68, '#a9743f', .02)); for (const p of [.17, -.17]) for (const q of [.17, -.17]) c.add(box(.04, .04, .42, p, q, .2, '#6b4226', .01));
    if (man) { c.add(capsule([0, 0, .55], [-.02, 0, 1.0], .19, man), mesh(new THREE.SphereGeometry(.17, 16, 12), '#b9764a', 0, 0, 1.32), capsule([.16, -.06, 1.27], [.16, .06, 1.27], .022, DARK), capsule([0, .12, .5], [.42, .12, .46], .07, '#4b4f58'), capsule([0, -.12, .5], [.42, -.12, .46], .07, '#4b4f58'), capsule([.42, .12, .46], [.44, .12, .06], .06, '#4b4f58'), capsule([.42, -.12, .46], [.44, -.12, .06], .06, '#4b4f58')); } c.position.set(x, y, 0); c.rotation.z = a; g.add(c); };
  const table = (x, y) => { g.add(mesh(new THREE.CylinderGeometry(.34, .34, .04, 20), '#c9ccd1', x, y, .72).rotateX(Math.PI / 2), capsule([x, y, .05], [x, y, .7], .03, '#5a5d63')); for (const q of [.12, -.12]) g.add(mesh(new THREE.CylinderGeometry(.04, .03, .1, 10), '#a8431c', x + q, y + q * .6, .79).rotateX(Math.PI / 2)); };
  table(-3.0, -9.4); chair(-3.0, -10.15, 1.2, '#f2efe6'); chair(-3.1, -8.6, -1.1, '#5b7f95'); table(-3.0, 5.9); chair(-3.05, 5.1, .9, '#7a8f5a'); chair(-3.0, 6.6, -1.0, null); table(-8.6, -7); table(-8.4, 3.2); chair(-9.4, -7, 0, '#a83232'); chair(-9.2, 3.2, 0, '#e9e4d4'); chair(-8.4, 2.4, 1.2, null);
  return g;
}

export function street(W, lanes, seed = 7) {
  const g = new THREE.Group(); let s = seed; const R = (a = 1, b = 0) => { s = (s * 16807) % 2147483647; return b + (a - b) * (s / 2147483647); }; const pick = a => a[Math.floor(R() * a.length)];
  const flat = (w, l, x, y, z, c) => { const k = mesh(new THREE.PlaneGeometry(w, l), c, x, y, z); k.castShadow = false; g.add(k); return k; };
  flat(400, 400, 0, 0, -.03, '#d2bd93');
  const c = document.createElement('canvas'); c.width = c.height = 512; const q = c.getContext('2d'); q.fillStyle = '#55524f'; q.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { q.fillStyle = `rgba(${R() < .5 ? '20,20,20' : '190,180,160'},${R(.13)})`; q.fillRect(R(512), R(512), R(4, 1), R(4, 1)); } for (let i = 0; i < 9; i++) { q.fillStyle = `rgba(34,32,30,${R(.28, .1)})`; q.beginPath(); q.ellipse(R(512), R(512), R(16, 5), R(9, 3), R(3), 0, 7); q.fill(); }
  const at = new THREE.CanvasTexture(c); at.wrapS = at.wrapT = THREE.RepeatWrapping; at.repeat.set(W / 7, 140 / 7); at.colorSpace = THREE.SRGBColorSpace; flat(W, 140, W / 2, 0, -.004, new THREE.MeshStandardMaterial({ map: at, roughness: .95 }));
  for (let L = 1; L < lanes; L++) for (let y = -68; y < 68; y += 5) if (R() < .72) flat(.11, 2.2, L * 2.6 + R(.05, -.05), y, .002, '#cfcabd');
  for (const [x0, d] of [[0, -1], [W, 1]]) {
    flat(3.6, 140, x0 + d * 1.8, 0, .0, '#c9bda3'); for (let y = -69; y < 69; y += 1) { const k = box(.2, .98, .07, x0 + d * .1, y, .015, Math.round(y) % 2 ? '#1d1d1d' : '#f2efe6', .02); g.add(k); }
    for (let y = -68; y < 68; y += 1.2) flat(3.4, .02, x0 + d * 1.9, y, .003, '#a99d85');
    let shopN = d > 0 ? 3 : 0; const shops = ['فول وطعمية', 'صيدلية الأمل', 'عصير قصب', 'موبايلات', 'حلاق', 'مخبز', 'قهوة المعلم', 'بقالة'];
    for (let y = -66, i = 0; y < 66; i++) {
      const w = R(11, 7), h = R(17, 9), col = pick(['#cfae82', '#c49a72', '#d9c4a0', '#b98d68', '#cbb692', '#c2a58a']); const bx = x0 + d * (3.6 + 4); const hero = d > 0 && y < 0 && y + w > 0; if (d < 0 && y + w > -11 && y < 7) { if (y < -11) { y = -11 - 1e-6; } if (!g.userData.cafe) { g.add(cafe()); g.userData.cafe = 1; } y = Math.max(y, -11) + 18; continue; }
      g.add(box(8, w - .15, h, bx, y + w / 2, h / 2, col, .05)); const fx = x0 + d * 3.58, face = d > 0 ? '-x' : 'x';
      for (let z = hero ? 7.3 : 4.6; z < h - 1.2; z += 2.7) for (let yy = y + 1.2; yy < y + w - .9; yy += 2.1) { g.add(box(.08, 1.0, 1.35, fx, yy, z, R() < .25 ? '#6d8f86' : '#3a3f45', .02)); if (R() < .33) g.add(box(.42, .72, .5, fx - d * .2, yy + .1, z - 1.0, '#e6e4dc', .04)); if (R() < .28) { g.add(box(.7, 1.7, .12, fx - d * .35, yy, z - .85, '#b8a88c', .02)); for (let k = 0; k < 4; k++) g.add(box(.03, .32, R(.6, .35), fx - d * .72, yy - .6 + k * .4, z - 1.05, pick(['#e8503a', '#f2f2f2', '#3b7dd8', '#f0c23c', '#58b368']), .01)); } }
      if (!hero) { const m = Math.floor(w / 3.6); for (let k = 0; k < m; k++) { const yy = y + (k + .5) * w / m; g.add(box(.12, w / m - .5, 2.5, fx, yy, 1.25, pick(['#8c7a66', '#7f949b', '#6f8a74', '#a08a5c']), .03)); for (let zz = .3; zz < 2.45; zz += .24) g.add(box(.16, w / m - .55, .03, fx, yy, zz, '#5a5248', .01)); g.add(sign(label(shops[shopN++ % shops.length], { bg: pick(['#0c7a4d', '#b3262b', '#1f4f9c', '#d08a14', '#5b2a86']), font: '84px Lalezar' }), w / m - .5, .72, fx - d * .1, yy, 3.05, face)); if (R() < .6) { const a = box(1.3, w / m - .6, .06, fx - d * .65, yy, 2.5, pick(['#c94f3d', '#3f8f6b', '#e0c14b', '#4a78b5']), .02); a.rotation.y = d * .22; g.add(a); } } }
      for (let k = 0; k < 4; k++) { const dish = mesh(new THREE.SphereGeometry(.5, 14, 8, 0, 6.3, 0, .9), mat('#e2e0da', { side: THREE.DoubleSide }), bx - d * R(3, 1), y + R(w - 1, 1), h + .6); dish.rotation.set(R(1.4, .6), R(.6), 0); g.add(dish); }
      y += w;
    }
  }
  g.traverse(o => { if (o.isMesh && o.position.x > W + 3) o.castShadow = false; });
  const K = new THREE.Group(); const X = W + 3.0;                       // the goal: koshary
  K.add(box(.2, 5.2, 3.0, .75, 0, 1.5, '#7c1f1a', .05), sign(label('كشري', { w: 1024, h: 256, bg: '#ffcf24', fg: '#b3161a', font: '230px Lalezar' }), 5.0, 1.25, .38, 0, 3.75, '-x'), box(.9, 3.4, 1.0, 0, 0, .5, '#f4ead2', .06), box(1.0, 3.5, .08, 0, 0, 1.03, '#b3161a', .03));
  for (const [y, c1] of [[-1.1, '#b5651d'], [0, '#d9a441'], [1.1, '#8a4b20']]) { const b = mesh(new THREE.SphereGeometry(.4, 22, 12, 0, 6.3, 0, 1.57), c1, 0, y, 1.08); b.rotation.x = Math.PI / 2; b.scale.set(1, .7, 1); K.add(b); K.add(mesh(new THREE.CylinderGeometry(.42, .3, .2, 22), '#d6d8dc', 0, y, 1.1).rotateX(Math.PI / 2)); }
  K.add(capsule([.45, .55, 1.0], [.45, .55, 1.5], .22, '#ffffff'), mesh(new THREE.SphereGeometry(.2, 16, 12), '#b9764a', .42, .55, 1.92), mesh(new THREE.CylinderGeometry(.2, .18, .22, 16), '#ffffff', .42, .55, 2.14).rotateX(Math.PI / 2));
  for (const q of [.07, -.07]) { K.add(mesh(new THREE.SphereGeometry(.045, 12, 10), '#ffffff', .245, .55 + q, 1.96), mesh(new THREE.SphereGeometry(.022, 10, 8), '#111111', .205, .55 + q, 1.96)); } K.add(capsule([.225, .47, 1.86], [.225, .63, 1.86], .026, DARK), capsule([.4, .36, 1.4], [.0, .2, 1.25], .05, '#b9764a'), capsule([.4, .74, 1.4], [.0, .9, 1.25], .05, '#b9764a'));
  K.position.set(X, 0, 0); K.name = 'shop'; g.add(K);
  for (const [x, y, r, h] of [[-14, -180, 30, 34], [22, -200, 25, 28], [50, -215, 17, 19]]) { const p = mesh(new THREE.ConeGeometry(r, h, 4), new THREE.MeshStandardMaterial({ color: '#cfa96c', roughness: 1, fog: false }), x, y, h / 2 - 1); p.rotation.set(Math.PI / 2, Math.PI / 4, 0); p.castShadow = false; g.add(p); }
  for (let y = -68; y < 72; y += 15) { if (y > -10 && y < 14) continue; for (const [x, d] of [[-.55, 1], [W + .55, -1]]) { g.add(capsule([x, y, 0], [x, y, 6.2], .055, '#4b4f52'), capsule([x, y, 6.2], [x + d * 1.4, y, 6.5], .04, '#4b4f52')); } }
  return g;
}

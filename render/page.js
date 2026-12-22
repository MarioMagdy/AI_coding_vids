import * as THREE from 'three';
import { hamada, flop, vehicle, street } from './models.js';

const Wd = 1280, Ht = 720; const T3 = (x, y, z) => new THREE.Vector3(x, z, -y);
let camAt = null, R, scene, cam, root, sun, D, H = [], C = [], FL = [], shot, over, og, smooth = null, burst = [];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t);

window.setup = async (data, s) => {
  await Promise.all(['90px Lalezar', '60px "Lilita One"'].map(f => document.fonts.load(f, 'كشريAa1')));
  D = data; shot = s; const cv = document.createElement('canvas'); R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); R.setSize(Wd, Ht, false);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.2;
  scene = new THREE.Scene(); scene.background = new THREE.Color('#f3dfb6'); scene.fog = new THREE.Fog('#f0dcb4', 45, 260);
  scene.add(new THREE.HemisphereLight('#fff3d9', '#c9ab7c', 2.3)); sun = new THREE.DirectionalLight('#ffe2ad', 3.1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const q = sun.shadow.camera; q.left = q.bottom = -17; q.right = q.top = 17; q.far = 90; sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; scene.add(sun, sun.target);
  root = new THREE.Group(); root.rotation.x = -Math.PI / 2; scene.add(root); root.add(street(D.W, D.lanes));
  if (shot.noshop) root.getObjectByName('shop').visible = false;
  cam = new THREE.PerspectiveCamera(shot.fov ?? 38, Wd / Ht, .05, 600);
  D.ham.forEach((h, i) => { const only = shot.only; if (only && !only.includes(i)) return; const m = hamada(); root.add(m.root); H[i] = m; FL[i] = [flop(), flop()]; FL[i].forEach(f => { f.visible = false; root.add(f); }); });
  D.cars.kind.forEach((k, j) => { const v = vehicle(k, D.cars.id[j]); root.add(v); C[j] = v; });
  over = document.getElementById('o'); over.width = Wd; over.height = Ht; og = over.getContext('2d');
  return true;
};

const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
function place(o, A, B, k, u) { o.position.set(A[k] + (B[k] - A[k]) * u, A[k + 1] + (B[k + 1] - A[k + 1]) * u, A[k + 2] + (B[k + 2] - A[k + 2]) * u); qa.set(A[k + 4], A[k + 5], A[k + 6], A[k + 3]); qb.set(B[k + 4], B[k + 5], B[k + 6], B[k + 3]); o.quaternion.slerpQuaternions(qa, qb, u); }

window.simTime = tv => { let t = shot.t0, left = tv; for (const [d, sp] of shot.speed ?? [[1e9, 1]]) { const k = Math.min(left, d); t += k * sp; left -= k; if (left <= 0) break; } return t; };

window.draw = tv => {
  const t = window.simTime(tv), fr = t * D.fps, last = D.cars.xy.length - 1, a = Math.min(Math.floor(fr), last), b = Math.min(a + 1, last), u = clamp(fr - a);
  const CA = D.cars.xy[a], CB = D.cars.xy[b], carp = [];
  C.forEach((c, j) => { const x0 = CA[2 * j], y0 = CA[2 * j + 1]; let x1 = CB[2 * j], y1 = CB[2 * j + 1]; if (Math.abs(y1 - y0) > 5) { x1 = x0; y1 = y0; } const x = x0 + (x1 - x0) * u, y = y0 + (y1 - y0) * u, vy = (y1 - y0) * D.fps, dir = D.cars.dir[j];
    c.visible = !camAt || Math.hypot(x - camAt[0], y - camAt[1]) > (shot.clear ?? 4.2);
    c.position.set(x, y, Math.abs(vy) > .1 ? Math.sin(t * 23 + j) * .008 : Math.sin(t * 60) * .006); c.rotation.z = (dir < 0 ? Math.PI : 0) - (x1 - x0) * D.fps / Math.max(Math.abs(vy), 1.5) * dir; c.children.forEach(w => { if (w.userData.wheel) w.rotation.x = -y * dir / w.userData.wheel; }); if (c.userData.man) c.userData.man.rotation.z = Math.sin(t * 9) * .12; carp[j] = [x, y, vy]; });
  H.forEach((m, i) => {
    const h = D.ham[i], n = h.f.length - 1, A = h.f[Math.min(a, n)], B = h.f[Math.min(b, n)]; D.bodies.forEach((nm, k) => place(m.parts[nm], A, B, k * 7, u));
    const dead = h.hit !== null && fr > h.hit; m.parts.flop_l.visible = m.parts.flop_r.visible = !dead; FL[i].forEach((f, k) => { f.visible = dead; if (dead) { const z = h.fl.length - 1, p = Math.min(Math.max(a - h.hit - 1, 0), z); place(f, h.fl[p], h.fl[Math.min(p + 1, z)], k * 7, u); } });
    // his eyes follow the most dangerous car
    const P = m.parts.torso.position; let best = null, danger = 0; carp.forEach(([x, y, v]) => { const d = Math.hypot(x - P.x, (y - P.y) * .8), s = clamp(1 - d / 9) * ((P.y - y) * v > 0 ? 1 : .55); if (s > danger) { danger = s; best = [x, y, .9]; } });
    if (h.goal !== null && fr > h.goal || !best) best = [D.W + 3, 0, 1.2]; const L = m.parts.torso.worldToLocal(root.localToWorld(new THREE.Vector3(...best))); if (h.goal !== null && fr > h.goal) danger = 0;
    if (shot.dread !== undefined && tv > shot.dread) { danger = 1; L.set(.5, Math.sin(tv * 11) * .9, .22); }
    m.eyes.forEach(({ e, p, brow, s }) => { const v = L.clone().sub(e.position).normalize(); if (v.x < .45) { v.x = .45; v.normalize(); } if (dead) { const w = t * 9 + s; v.set(.75, Math.cos(w) * .5, Math.sin(w) * .5).normalize(); } p.position.copy(v.multiplyScalar(.058)); const k = 1 + (dead ? .3 : danger * .32); e.scale.setScalar(k); brow.position.z = .25 + (k - 1) * .16; brow.rotation.x = -s * (dead ? .5 : danger * .45 + .1); });
    m.mouth.scale.set(.02, .035 + danger * .012, dead ? .05 : .010 + danger * .036); m.mouth.position.z = -.035 - m.mouth.scale.z * .5;
  });
  // camera
  const f = shot.cam, tp = clamp(tv / shot.dur), e2 = ease(tp); let pos = f.pos, at = f.at; if (f.pos2) { pos = pos.map((v, i) => v + (f.pos2[i] - v) * e2); at = at.map((v, i) => v + ((f.at2 ?? f.at)[i] - v) * e2); }
  if (f.follow !== undefined) { const p = H[f.follow].parts.torso.position, w = f.lock ?? [1, 1, .35]; const g = [p.x * w[0], p.y * w[1], p.z * w[2]]; smooth = smooth ? smooth.map((v, i) => v + (g[i] - v) * .12) : g; pos = pos.map((v, i) => v + smooth[i]); at = at.map((v, i) => v + smooth[i]); }
  let sh = 0; D.ham.forEach((h, i) => { if (H[i] && h.hit !== null) { const k = (fr - h.hit) / D.fps; if (k > 0 && k < .35) sh = Math.max(sh, (.35 - k) * (f.shake ?? .25)); } });
  camAt = pos; cam.position.copy(T3(...pos)); cam.position.x += Math.sin(tv * 91) * sh; cam.position.y += Math.cos(tv * 113) * sh; cam.lookAt(T3(...at)); const c0 = T3(at[0], at[1], 0); sun.target.position.copy(c0); sun.position.copy(c0).add(new THREE.Vector3(13, 27, 17));
  R.render(scene, cam); og.drawImage(R.domElement, 0, 0);
  // words
  let lastBonk = -1e9; D.ham.map((h, i) => [h, i]).filter(([h]) => h.hit !== null).sort((a, b) => a[0].hit - b[0].hit).forEach(([h, i]) => { if (!H[i] || shot.nobonk || h.hit - lastBonk < (shot.bonkgap ?? 14)) return; lastBonk = h.hit; const k = (fr - h.hit) / D.fps; if (k < 0 || k > .55) return; const p0 = h.f[h.hit], v = T3(p0[0], p0[1], 1.1).project(cam); if (v.z > 1) return; const X = (v.x + 1) * Wd / 2, Y = (1 - v.y) * Ht / 2, s = Math.min(1, k * 14) * (1 + Math.max(0, k - .4) * 2) * (shot.bonk ?? 1); og.save(); og.translate(X, Y); og.rotate(-.12); og.scale(s, s); og.beginPath(); for (let q = 0; q < 22; q++) { const r = q % 2 ? 62 : 104, w = q / 22 * 6.283; og.lineTo(Math.cos(w) * r * 1.35, Math.sin(w) * r * .85); } og.closePath(); og.fillStyle = '#ffd12b'; og.strokeStyle = '#1b1310'; og.lineWidth = 7; og.fill(); og.stroke(); text(['BONK!', 'BEEP!', 'SORRY!'][i % 3], 0, 0, 52, '#e5281e'); og.restore(); });
  for (const w of shot.text ?? []) { const k = tv - w.t; if (k < 0 || tv > (w.end ?? 1e9)) continue; const s = 1 + Math.max(0, .14 - k) * 2.4; og.save(); og.globalAlpha = clamp(k * 9); og.translate(w.x ?? Wd / 2, w.y ?? Ht - 74); og.scale(s, s); if (w.pill) { og.font = `${w.size}px "Lilita One"`; const q = og.measureText(w.s).width / 2 + 26; og.fillStyle = 'rgba(20,14,10,.82)'; rr(-q, -w.size * .72, q * 2, w.size * 1.4, 16); } text(w.s, 0, 0, w.size ?? 50, w.c ?? '#fff', w.align); og.restore(); }
  if (shot.count) { const [k0, k1, s0 = 0, s1 = shot.dur] = shot.count, v = Math.round(k0 + (k1 - k0) * clamp((tv - s0) / (s1 - s0))).toLocaleString('en'); og.save(); og.font = '30px "Lilita One"'; const l = shot.label ?? 'ATTEMPT', w1 = og.measureText(l).width + 28; og.font = '38px "Lilita One"'; const w2 = og.measureText(v).width + 34; og.fillStyle = '#1f64c8'; rr(28, 26, w1, 54, [12, 0, 0, 12]); og.fillStyle = '#fff'; rr(28 + w1, 26, w2, 54, [0, 12, 12, 0]); og.textBaseline = 'middle'; og.fillStyle = '#fff'; og.font = '30px "Lilita One"'; og.fillText(l, 42, 54); og.fillStyle = '#1b1310'; og.font = '38px "Lilita One"'; og.fillText(v, 28 + w1 + 17, 55); og.restore(); }
  if (shot.fadein && tv < shot.fadein) { og.fillStyle = `rgba(0,0,0,${1 - tv / shot.fadein})`; og.fillRect(0, 0, Wd, Ht); }
  return over.toDataURL('image/jpeg', .93);
};
function rr(x, y, w, h, r) { og.beginPath(); og.roundRect(x, y, w, h, r); og.fill(); }
function text(s, x, y, z, c, al = 'center') { og.font = `${z}px "Lilita One", Lalezar`; og.textAlign = al; og.textBaseline = 'middle'; og.lineJoin = 'round'; og.lineWidth = z * .22; og.strokeStyle = '#1b1310'; s.split('\n').forEach((l, i, q) => { const Y = y + (i - (q.length - 1) / 2) * z * 1.12; og.strokeText(l, x, Y); og.fillStyle = c; og.fillText(l, x, Y); }); }

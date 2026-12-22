// Draws a filmed Roblox place (roblox/tools/film.luau) outside Roblox: the same parts in the same positions, lit by three.js.
// This is a preview. Roblox's own lighting and materials look different.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, ease = t => t * t * (3 - 2 * t), K = 5;
const at = (x, y, z) => new THREE.Vector3(x * K, z * K, -y * K);
let R, scene, cam, sun, shot, P, F, over, og, Wd, Ht, VW, VH, U, inst = [], G, headPos = [];
const V = new THREE.Vector3(), M = new THREE.Matrix4();
const cf = (c, m = new THREE.Matrix4()) => m.set(c[3], c[4], c[5], c[0], c[6], c[7], c[8], c[1], c[9], c[10], c[11], c[2], 0, 0, 0, 1);          // x y z then the rotation, the way Roblox lists them

const base = {};
function shape(p) {
  const [x, y, z] = p.s; let g;
  if (p.shape === 'Cylinder') { g = (base.c ??= new THREE.CylinderGeometry(.5, .5, 1, 20).rotateZ(Math.PI / 2)).clone().scale(x, Math.min(y, z), Math.min(y, z)); }
  else if (p.shape === 'Ball') { const d = Math.min(x, y, z); g = (base.b ??= new THREE.SphereGeometry(.5, 16, 12)).clone().scale(d, d, d); }
  else if (p.shape === 'Wedge') { if (!base.w) { const s = new THREE.Shape([[-.5, -.5], [.5, -.5], [.5, .5]].map(q => new THREE.Vector2(...q))); base.w = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }).translate(0, 0, -.5).rotateY(-Math.PI / 2); } g = base.w.clone().scale(x, y, z); }
  else g = (base.x ??= new THREE.BoxGeometry(1, 1, 1)).clone().scale(x, y, z);
  if (g.index) g = g.toNonIndexed(); g.deleteAttribute('uv');
  const col = new THREE.Color('#' + p.col), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) col.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g;
}
const mats = {
  SmoothPlastic: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55 }), Glass: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .12, metalness: .35 }), Neon: () => new THREE.MeshBasicMaterial({ vertexColors: true }),
  rough: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }), clear: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, transparent: true, opacity: .5 })
}, made = {};
const matOf = p => { const k = p.clear > 0 ? 'clear' : mats[p.mat] ? p.mat : 'rough'; return [k, made[k] ??= mats[k]()]; };
const FACE = { Front: [0, 0, -1, Math.PI], Back: [0, 0, 1, 0], Right: [1, 0, 0, Math.PI / 2], Left: [-1, 0, 0, -Math.PI / 2] };
function writing(p, t, dynamic) {
  const [nx, , nz, turn] = FACE[t.face], w = nx ? p.s[2] : p.s[0], h = p.s[1], c = document.createElement('canvas'), k = Math.min(160, 1400 / w); c.width = Math.max(32, w * k); c.height = Math.max(16, h * k); const q = c.getContext('2d');
  const draw = (s, fg = t.fg, bg = t.bg) => { q.clearRect(0, 0, c.width, c.height); if (bg) { q.fillStyle = '#' + bg; q.fillRect(0, 0, c.width, c.height); } let z = c.height * .92; q.font = `${z}px "Lilita One", Lalezar`; const m = q.measureText(s).width; if (m > c.width * .92) z *= c.width * .92 / m; q.font = `${z}px "Lilita One", Lalezar`; q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillStyle = '#' + fg; q.fillText(s, c.width / 2, c.height * .54); }; draw(t.text);
  const x = new THREE.CanvasTexture(c); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w * .985, h * .96), new THREE.MeshStandardMaterial({ map: x, roughness: .6, transparent: !t.bg })); m.position.set(nx * (p.s[0] / 2 + .03), 0, nz * (p.s[2] / 2 + .03)); m.rotation.y = turn; m.userData = { draw, x }; return m;
}

window.setup = async s => {
  shot = s; [Wd, Ht] = s.size ?? [1920, 1080]; VW = Wd > Ht ? 1280 : 720; VH = VW === 1280 ? 720 : 1280; U = Wd / VW; await Promise.all(['90px Lalezar', '60px "Lilita One"', '700 20px Montserrat', '600 20px Montserrat'].map(f => document.fonts.load(f, 'كشريAa1')));
  P = await (await fetch('/data/' + s.film + '.json')).json(); F = new Float32Array(await (await fetch('/data/' + s.film + '.bin')).arrayBuffer()); G = P.groups.length; if (s.onlyextra) P.events = []; for (const e of s.extra ?? []) P.events.push({ ...e, t: e.t + (s.t0 ?? 0) }); P.events.sort((a, b) => a.t - b.t);
  R = new THREE.WebGLRenderer({ canvas: document.createElement('canvas'), antialias: true, preserveDrawingBuffer: true }); R.setSize(Wd, Ht, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.0;
  scene = new THREE.Scene(); const sk = document.createElement('canvas'); sk.width = 1024; sk.height = 512; const q = sk.getContext('2d'), gr = q.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#3f8fe0'); gr.addColorStop(.3, '#7db9ee'); gr.addColorStop(.5, '#cfe6f5'); gr.addColorStop(1, '#cfe6f5'); q.fillStyle = gr; q.fillRect(0, 0, 1024, 512);
  let r = 7; const rnd = () => (r = r * 16807 % 2147483647) / 2147483647; q.fillStyle = 'rgba(255,255,255,.55)'; q.filter = 'blur(5px)'; for (let i = 0; i < 15; i++) { const x = rnd() * 1024, y = 60 + rnd() * 140, k = .5 + rnd(); for (let j = 0; j < 7; j++) { q.beginPath(); q.ellipse(x + (rnd() - .5) * 90 * k, y + (rnd() - .5) * 12 * k, 26 * k, 9 * k, 0, 0, 7); q.fill(); } } const sky = new THREE.CanvasTexture(sk); sky.mapping = THREE.EquirectangularReflectionMapping; sky.colorSpace = THREE.SRGBColorSpace; scene.background = sky; scene.fog = new THREE.Fog('#cfe6f5', 260, 900);
  scene.add(new THREE.HemisphereLight('#f4f8ff', '#d8c9ad', 2.9)); sun = new THREE.DirectionalLight('#fff3dc', 3.0); sun.castShadow = true; const e = s.shadow ?? 75; sun.shadow.mapSize.set(3072, 3072); Object.assign(sun.shadow.camera, { left: -e, right: e, top: e, bottom: -e, near: 1, far: 700 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .12; scene.add(sun, sun.target);
  cam = new THREE.PerspectiveCamera(s.fov ?? 38, Wd / Ht, .2, 3000);
  // still parts are glued together in blocks along the street; moving groups that look the same are drawn together
  const moving = new Map(); P.groups.forEach((g, i) => g.forEach(([k, o]) => moving.set(k, [i, o]))); const bins = {};
  P.parts.forEach((p, i) => { if (p.clear >= 1) return; if (moving.has(i)) return; const g = shape(p).applyMatrix4(cf(p.c, M)), [k, m] = matOf(p), id = k + '|' + Math.round(p.c[2] / 60) + '|' + p.shadow; (bins[id] ??= { m, sh: p.shadow, g: [] }).g.push(g); });
  for (const b of Object.values(bins)) { const m = new THREE.Mesh(mergeGeometries(b.g), b.m); m.castShadow = b.sh; m.receiveShadow = true; scene.add(m); }
  P.parts.forEach((p, i) => { if (!p.text || moving.has(i)) return; for (const t of p.text) { const m = writing(p, t), o = new THREE.Group(); o.matrixAutoUpdate = false; cf(p.c, o.matrix); o.add(m); m.castShadow = false; m.receiveShadow = true; scene.add(o); if (p.name === 'Card') { (scene.userData.cards ??= []).push({ o, m }); o.visible = false; } } });
  scene.userData.cards?.sort((a, b) => b.o.matrix.elements[14] - a.o.matrix.elements[14]);
  const kinds = {}; P.groups.forEach((g, i) => { const key = JSON.stringify(g.map(([k, o]) => [P.parts[k].s, P.parts[k].col, P.parts[k].mat, P.parts[k].shape, o.map(x => +x.toFixed(3))])); (kinds[key] ??= []).push(i); });
  for (const list of Object.values(kinds)) { const by = {}; const texts = []; for (const [k, o] of P.groups[list[0]]) { const p = P.parts[k], [id, m] = matOf(p); (by[id] ??= { m, g: [] }).g.push(shape(p).applyMatrix4(cf(o, M))); for (const t of p.text ?? []) texts.push([p, t, o]); }
    for (const b of Object.values(by)) { const im = new THREE.InstancedMesh(mergeGeometries(b.g), b.m, list.length); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; scene.add(im); inst.push({ im, list }); }
    if (texts.length) for (const i of list) { const h = new THREE.Group(); h.matrixAutoUpdate = false; for (const [p, t, o] of texts) { const w = new THREE.Group(); w.matrixAutoUpdate = false; cf(o, w.matrix); w.add(writing(p, t)); h.add(w); } scene.add(h); inst.push({ h, list: [i] }); } }
  over = document.getElementById('o'); over.width = Wd; over.height = Ht; og = over.getContext('2d'); return P.frames;
};

window.draw = tv => {
  const fr = clamp(Math.round(((shot.t0 ?? 0) + tv) * 30), 0, P.frames - 1), now = fr / 30, c = [];
  const read = g => { const o = (fr * G + g) * 12; for (let i = 0; i < 12; i++) c[i] = F[o + i]; return c; };
    const k = shot.cam; let pos, look; if (k.keys) { let i = 0; while (i < k.keys.length - 2 && tv > k.keys[i + 1][0]) i++; const [a, b] = [k.keys[i], k.keys[Math.min(i + 1, k.keys.length - 1)]], u = ease(clamp((tv - a[0]) / Math.max(1e-6, b[0] - a[0]))); pos = a[1].map((v, j) => lerp(v, b[1][j], u)); look = a[2].map((v, j) => lerp(v, b[2][j], u)); } else { pos = k.pos; look = k.at; }
  if (k.follow != null) { const o = (Math.round((shot.t0 ?? 0) * 30) * G + P.people[k.follow].head) * 12, d = [F[o] / K, -F[o + 2] / K, 0]; pos = pos.map((v, i) => v + d[i]); look = look.map((v, i) => v + d[i]); }          // framed around where he stands when the shot starts
  cam.position.copy(at(...pos)); cam.lookAt(at(...look)); let shake = 0; for (const e of P.events) if (e.kind === 'oof' && now >= e.t && now - e.t < .3) shake = Math.max(shake, .3 - (now - e.t)); cam.position.x += Math.sin(tv * 91) * shake * (k.shake ?? 1.2); cam.position.y += Math.cos(tv * 113) * shake * (k.shake ?? 1.2); cam.updateMatrixWorld();
  // the cars are the first groups of a film; one that would drive through the camera shrinks out of the way
  const place = (g, m) => { cf(read(g), m); if (g < P.cars && shot.clear) { const d = Math.hypot(m.elements[12] - cam.position.x, m.elements[14] - cam.position.z) / K, s = ease(clamp((d - shot.clear) / 1.3)); m.scale(V.set(s || 1e-4, s || 1e-4, s || 1e-4)); } return m; };
  for (const { im, h, list } of inst) { if (h) { place(list[0], h.matrix); h.updateMatrixWorld(true); continue; } list.forEach((g, i) => im.setMatrixAt(i, place(g, M))); im.instanceMatrix.needsUpdate = true; }
  sun.target.position.copy(at(look[0], look[1], 0)); sun.position.copy(sun.target.position).add(new THREE.Vector3(120, 250, 150)); sun.target.updateMatrixWorld();
  (scene.userData.cards ?? []).forEach(({ o, m }, i) => { const j = Math.floor(i / 2), v = shot.scores?.[j], t = shot.cards?.[j] ?? 0; o.visible = v != null && tv >= t; if (o.visible && m.userData.now !== v) { m.userData.now = v; m.userData.draw(String(v), 'c81e1e', 'f5f3ee'); m.userData.x.needsUpdate = true; } });
  R.render(scene, cam); og.setTransform(1, 0, 0, 1, 0, 0); og.drawImage(R.domElement, 0, 0); og.setTransform(U, 0, 0, U, 0, 0); hud(tv, now, fr); return over.toDataURL('image/jpeg', .92);
};

// ---- the screen: name tags, chat, player list, captions
const sans = (z, w = 700) => `${w} ${z}px Montserrat, "Lilita One"`;
function outlined(s, x, y, z, c = '#fff', al = 'center', font) { og.font = font ?? `${z}px "Lilita One", Lalezar`; og.textAlign = al; og.textBaseline = 'middle'; og.lineJoin = 'round'; og.lineWidth = z * .22; og.strokeStyle = '#141414'; s.split('\n').forEach((l, i, q) => { const Y = y + (i - (q.length - 1) / 2) * z * 1.12; og.strokeText(l, x, Y); og.fillStyle = c; og.fillText(l, x, Y); }); }
function rr(x, y, w, h, r) { og.beginPath(); og.roundRect(x, y, w, h, r); og.fill(); }
const hue = s => ['#ff6b5e', '#6fc3ff', '#7be07b', '#ffcf4a', '#d59bff', '#ff9f4a', '#6fe0d0', '#ff9bcb'][[...s].reduce((a, c) => a + c.charCodeAt(0), 0) % 8];
function hud(tv, now, fr) {
  const tall = VW === 720;
  if (shot.tags !== false) for (const p of P.people) { if (p.fixed) V.set(...p.fixed); else { const o = (fr * G + p.head) * 12; V.set(F[o], F[o + 1] + 2.6, F[o + 2]); } if (V.y < -50) continue; const d = V.distanceTo(cam.position); V.project(cam); if (V.z > 1 || d > (shot.tagdist ?? 95)) continue; const z = clamp(620 / d, 9, 24); og.save(); og.globalAlpha = clamp((95 - d) / 20, .0, .95); outlined(p.name, (V.x + 1) * VW / 2, (1 - V.y) * VH / 2, z, '#fff', 'center', sans(z)); og.restore(); }
  if (shot.chat !== false) { // the chat keeps the last lines; many oofs at once become one line
    const lines = []; for (const e of P.events) { if (e.t > now || e.t < (shot.t0 ?? 0) - .01) continue; const l = lines[lines.length - 1]; if (e.kind === 'oof' && l?.kind === 'oof' && e.t - l.t < .5) { l.n++; l.text = `${l.name} and ${l.n - 1} other${l.n > 2 ? 's' : ''} met ${e.text.split(' met ')[1]}`; continue; } lines.push({ ...e, n: 1 }); }
    const rows = shot.chatrows ?? 7, show = lines.slice(-rows), z = tall ? 24 : 17, h = z * 1.62, x = 20, y = tall ? 170 : 22, w = tall ? 560 : 420; og.fillStyle = 'rgba(18,18,22,.55)'; rr(x, y, w, rows * h + 16, 10); og.textAlign = 'left'; og.textBaseline = 'middle';
    show.forEach((l, i) => { const Y = y + 8 + h * (i + .5); og.font = sans(z); if (l.kind === 'chat') { og.fillStyle = hue(l.name); og.fillText(l.name + ':', x + 14, Y); const m = og.measureText(l.name + ': ').width; og.fillStyle = '#fff'; og.font = sans(z, 600); og.fillText(l.text, x + 14 + m, Y); } else { og.font = sans(z, 600); og.fillStyle = l.kind === 'oof' ? '#ff9b90' : l.kind === 'won' ? '#8df09a' : '#c9c9d2'; og.fillText(l.text, x + 14, Y, w - 24); } });
  }
  if (shot.board !== false && !tall) { const rows = 7, z = 16, h = 27, w = 330, x = VW - w - 20, y = 22, ev = P.events.filter(e => e.t <= now), n = P.people.map(p => ({ name: p.name, won: ev.filter(e => e.kind === 'won' && e.name === p.name).length, oof: ev.filter(e => e.kind === 'oof' && e.name === p.name).length })).sort((a, b) => b.won - a.won || b.oof - a.oof).slice(0, rows - 1); og.fillStyle = 'rgba(18,18,22,.55)'; rr(x, y, w, rows * h + 12, 10); const row = (a, b, c, i, col) => { const Y = y + 6 + h * (i + .5); og.fillStyle = col; og.font = sans(z, i ? 600 : 700); og.textAlign = 'left'; og.textBaseline = 'middle'; og.fillText(a, x + 14, Y); og.textAlign = 'right'; og.fillText(b, x + w - 84, Y); og.fillText(c, x + w - 16, Y); }; row('People', 'Koshary', 'Oofs', 0, '#c9c9d2'); n.forEach((p, i) => row(p.name, p.won, p.oof, i + 1, '#fff')); }
  if (shot.count != null) { const a = shot.label ?? 'BATCH', v = String(shot.count), y = tall ? 96 : 20; og.font = '34px "Lilita One"'; const w1 = og.measureText(a).width + 30, w2 = og.measureText(v).width + 34, x = VW / 2 - (w1 + w2) / 2; og.fillStyle = '#1f64c8'; rr(x, y, w1, 54, [12, 0, 0, 12]); og.fillStyle = '#fff'; rr(x + w1, y, w2, 54, [0, 12, 12, 0]); og.textBaseline = 'middle'; og.textAlign = 'center'; og.fillText(a, x + w1 / 2, y + 29); og.fillStyle = '#141414'; og.fillText(v, x + w1 + w2 / 2, y + 29); }
  for (const w of shot.text ?? []) { const q = tv - w.t; if (q < 0 || tv > (w.end ?? 1e9)) continue; const s = 1 + Math.max(0, .13 - q) * 2.6; og.save(); og.globalAlpha = clamp(q * 10); og.translate(w.x ?? VW / 2, w.y ?? VH - 80); og.scale(s, s); outlined(w.s, 0, 0, w.size ?? 50, w.c ?? '#fff'); og.restore(); }
  for (const c of shot.subs ?? []) if (tv >= c.t && tv < c.end) subtitle(c, tv);
  if (shot.black != null && tv > shot.black) { og.fillStyle = '#000'; og.fillRect(0, 0, VW, VH); }
}

function subtitle(c, tv) { // a few words at a time, the one being spoken is yellow
  const z = c.size ?? 62, y = shot.suby ?? 930; og.font = `${z}px "Lilita One"`; og.textAlign = 'left'; og.textBaseline = 'middle'; og.lineJoin = 'round'; og.lineWidth = z * .24; og.strokeStyle = '#1b1310'; const sp = og.measureText(' ').width, lines = [[]]; let w = 0;
  for (const q of c.words) { const m = og.measureText(q.s).width; if (w && w + m > 610) { lines.push([]); w = 0; } lines[lines.length - 1].push([q, m]); w += m + sp; }
  lines.forEach((l, i) => { let x = VW / 2 - (l.reduce((a, b) => a + b[1] + sp, 0) - sp) / 2; const Y = y + (i - (lines.length - 1) / 2) * z * 1.14; for (const [q, m] of l) { const on = tv >= q.t && tv < q.e; og.strokeText(q.s, x, Y); og.fillStyle = on ? '#ffd12b' : '#fff'; og.fillText(q.s, x, Y); x += m + sp; } });
}

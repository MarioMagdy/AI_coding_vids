// Hamada, drawn as a crowd: any number of him costs the same handful of draw calls.
import * as THREE from 'three';
import { box, capsule, ball, group, bakeGeometry, paint } from './kit.js';
const TEAL = '#25c2b3', DARK = '#17120f', TRUNK = '#ff5a3c', DOT = '#ffd23c', FLOP = '#2a62ff';

function parts(lod, SKIN) {
  const n = lod ? 10 : 22, c = lod ? 6 : 12, P = {};
  const torso = group(ball(1, SKIN, 0, 0, .02, [.21, .23, .29], lod ? 14 : 34));
  const sg = new THREE.SphereGeometry(1, lod ? 14 : 34, lod ? 5 : 14, 0, 6.2832, 1.85, 1.3); sg.rotateX(Math.PI / 2); const sh = ball(1, TRUNK, 0, 0, .02); sh.geometry = sg; sh.scale.set(.219, .239, .299); torso.add(sh);
  if (!lod) for (let k = 0; k < 15; k++) { const a = k * 2.4, z = -.42 - .30 * ((k * .618) % 1), r = Math.sqrt(1 - z * z); const d = ball(.026, DOT, Math.cos(a) * r * .221, Math.sin(a) * r * .241, .02 + z * .301, [1, 1, 1], 8); d.lookAt(d.position.clone().multiplyScalar(2)); d.scale.set(1, 1, .22); torso.add(d); }
  for (const s of [1, -1]) torso.add(capsule([.225, s * .012, .030], [.205, s * .085, .012], .023, DARK, c), capsule([.205, s * .085, .012], [.178, s * .125, .034], .015, DARK, c));
  for (const [x, y, a] of [[0, 0, 0], [.02, .03, .4], [0, -.035, -.5]]) torso.add(capsule([x, y, .30], [x + .02, y + a * .1, .385], .010, DARK, 5));
  P.torso = torso; P.thigh = group(capsule([0, 0, 0], [0, 0, -.27], .043, SKIN, c), capsule([0, 0, .04], [0, 0, -.07], .072, TRUNK, c));
  P.foot = group(ball(1, SKIN, .055, 0, -.03, [.115, .058, .032], n), capsule([0, 0, 0], [0, 0, -.03], .038, SKIN, c)); if (!lod) for (let k = 0; k < 4; k++) P.foot.add(ball(.016, SKIN, .155 - Math.abs(k - 1.2) * .006, -.036 + k * .024, -.026, [1, 1, 1], 8));
  P.flop = group(box(.27, .145, .03, 0, 0, -.004, '#f4f7ff', lod ? 0 : .03), box(.272, .147, .012, 0, 0, -.014, FLOP), capsule([.085, 0, .035], [-.01, .062, .012], .011, FLOP, 6), capsule([.085, 0, .035], [-.01, -.062, .012], .011, FLOP, 6));
  for (const [k, y] of [['l', 1], ['r', -1]]) { P['arm_' + k] = group(capsule([0, 0, 0], [0, .07 * y, -.15], .030, SKIN, c)); P['fore_' + k] = group(capsule([0, 0, 0], [.02, .02 * y, -.13], .027, SKIN, c), ball(.045, SKIN, .02, .02 * y, -.15, [1, 1, 1], lod ? 7 : 12)); }
  P.eye = group(ball(.088, '#ffffff', 0, 0, 0, [1, 1, 1], lod ? 10 : 22)); P.pupil = group(ball(.041, '#0c0c0c', 0, 0, 0, [1, 1, 1], lod ? 7 : 14)); P.brow = group(capsule([0, -.055, 0], [0, .055, 0], .017, DARK, c)); P.mouth = group(ball(1, '#5a1420', 0, 0, 0, [1, 1, 1], lod ? 7 : 14));
  P.bowl = group(ball(.11, '#e9edf2', 0, 0, 0, [1, 1, .62], 14), ball(.098, '#b5651d', 0, 0, .035, [1, 1, .5], 14), ball(.05, '#c3221c', .02, .01, .075, [1, 1, .5], 10));
  P.phone = group(box(.016, .125, .235, 0, 0, 0, '#ff7ac0', .008), box(.006, .05, .05, .011, .028, .08, '#2a2c33', .002), box(.004, .018, .018, .0155, .038, .088, '#9fd8ff'), box(.004, .018, .018, .0155, .018, .07, '#9fd8ff'), box(.004, .05, .012, .009, 0, -.02, '#ffd12b'), box(.004, .012, .05, .009, 0, -.02, '#ffd12b'), box(.004, .108, .2, -.010, 0, .004, '#bfe6ff'), box(.005, .07, .022, -.0115, .012, .062, '#ffffff'), box(.005, .07, .022, -.0115, -.012, .028, '#58c46b'), box(.005, .055, .022, -.0115, .02, -.006, '#ffffff'));
  for (const k in P) P[k] = bakeGeometry(P[k]); return P;
}
const USE = { torso: 1, thigh: 2, foot: 2, flop: 2, arm_l: 1, arm_r: 1, fore_l: 1, fore_r: 1, eye: 2, pupil: 2, brow: 2, mouth: 1, bowl: 1, phone: 1 };
const V = (x, y, z) => new THREE.Vector3(x, y, z), Q0 = new THREE.Quaternion(), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const FLOPAT = new THREE.Matrix4().makeTranslation(.045, 0, -.055);

export class Crowd {
  constructor(root, max, lod = false, skin = TEAL) { this.max = max; this.m = {}; const P = parts(lod, skin); for (const k in USE) { const im = new THREE.InstancedMesh(P[k], paint, max * USE[k]); im.castShadow = !(lod && ['pupil', 'brow', 'mouth', 'eye'].includes(k)); im.receiveShadow = !lod; im.frustumCulled = false; im.count = 0; root.add(im); this.m[k] = im; } this.n = 0; }
  begin() { this.n = 0; this.c = Object.fromEntries(Object.keys(USE).map(k => [k, 0])); }
  put(k, M) { this.m[k].setMatrixAt(this.c[k]++, M); }
  // f: 63 numbers (9 parts x position + quaternion wxyz). o: { look:[x,y,z], danger, dead, size, flops, bowl }
  add(f, o = {}) {
    if (this.n >= this.max) return; this.n++; const M = [], s = o.size ?? 1, px = f[0], py = f[1], S = s === 1 ? null : new THREE.Matrix4().makeTranslation(px, py, o.dead ? f[2] : 0).multiply(new THREE.Matrix4().makeScale(s, s, s)).multiply(new THREE.Matrix4().makeTranslation(-px, -py, o.dead ? -f[2] : 0));
    for (let p = 0; p < 9; p++) { const k = p * 7, m = new THREE.Matrix4().compose(V(f[k], f[k + 1], f[k + 2]), new THREE.Quaternion(f[k + 4], f[k + 5], f[k + 6], f[k + 3]).normalize(), V(1, 1, 1)); if (S) m.premultiply(S); M.push(m); }
    const [T, tl, fl, tr, fr, al, ol, ar, or] = M; this.put('torso', T); this.put('thigh', tl); this.put('thigh', tr); this.put('foot', fl); this.put('foot', fr); this.put('arm_l', al); this.put('fore_l', ol); this.put('arm_r', ar); this.put('fore_r', or);
    if (o.flops) for (const h of [0, 7]) { const g = o.flops, m = new THREE.Matrix4().compose(V(g[h], g[h + 1], g[h + 2]), new THREE.Quaternion(g[h + 4], g[h + 5], g[h + 6], g[h + 3]).normalize(), V(1, 1, 1)); this.put('flop', m); } else { this.put('flop', fl.clone().multiply(FLOPAT)); this.put('flop', fr.clone().multiply(FLOPAT)); }
    const d = o.danger ?? 0, inv = T.clone().invert(), L = V(...(o.look ?? [px + 3, py, 1])).applyMatrix4(inv), k = 1 + (o.dead ? .3 : d * .32), blink = o.blink ? .12 : 1;
    for (const e of [1, -1]) {
      const c = V(.165, e * .088, .135), v = L.clone().sub(c).normalize(); if (v.x < .45) { v.x = .45; v.normalize(); } if (o.dead) { const w = o.dead * 9 + e; v.set(.75, Math.cos(w) * .5, Math.sin(w) * .5).normalize(); }
      this.put('eye', T.clone().multiply(new THREE.Matrix4().compose(c, Q0, V(k, k, k * blink)))); this.put('pupil', T.clone().multiply(new THREE.Matrix4().compose(c.clone().add(v.multiplyScalar(.058 * k)), Q0, V(k, k, k * blink))));
      const mood = o.happy ? -.1 : (o.dead ? .5 : d * .45 + .1); this.put('brow', T.clone().multiply(new THREE.Matrix4().compose(V(.215, e * .088, .25 + (k - 1) * .16 + (o.happy ? .03 : 0)), new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -e * mood), V(1, 1, 1)))); }
    const mz = o.dead ? .05 : o.happy ? .034 : .010 + d * .036; this.put('mouth', T.clone().multiply(new THREE.Matrix4().compose(V(.196, 0, -.035 - mz * .5), Q0, V(.02, o.happy ? .055 : .035 + d * .012, mz))));
    if (o.phone) this.put('phone', T.clone().multiply(new THREE.Matrix4().compose(V(.36, -.02, .045 + .008 * Math.sin(o.phone * 7)), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), .38), V(1.15, 1.15, 1.15))));
    if (o.bowl) this.put('bowl', T.clone().multiply(new THREE.Matrix4().makeTranslation(.30, 0, -.07)));
  }
  end() { for (const k in this.m) { this.m[k].count = this.c[k]; this.m[k].instanceMatrix.needsUpdate = true; } }
}

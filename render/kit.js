// Building blocks: coloured shapes that can be merged into one mesh, so a whole street draws fast.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const mats = {};
export const mat = (c, o = {}) => mats[c + JSON.stringify(o)] ??= new THREE.MeshStandardMaterial({ color: c, roughness: .75, ...o });
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const k = new THREE.Mesh(g, typeof m === 'string' ? mat(m) : m); k.position.set(x, y, z); k.castShadow = k.receiveShadow = true; return k; };
export const box = (w, l, h, x, y, z, c, r = 0) => mesh(r > .025 ? new RoundedBoxGeometry(w, l, h, 2, Math.min(r, w / 2.01, l / 2.01, h / 2.01)) : new THREE.BoxGeometry(w, l, h), c, x, y, z);
export const capsule = (a, b, r, c, n = 10) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A); const k = mesh(new THREE.CapsuleGeometry(r, d.length(), Math.max(2, n >> 2), n), c); k.position.copy(A).add(B).multiplyScalar(.5); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return k; };
export const ball = (r, c, x, y, z, s = [1, 1, 1], n = 16) => { const k = mesh(new THREE.SphereGeometry(r, n, Math.max(6, n * .7 | 0)), c, x, y, z); k.scale.set(...s); return k; };
export const cyl = (r0, r1, h, c, x, y, z, n = 16) => { const k = mesh(new THREE.CylinderGeometry(r0, r1, h, n), c, x, y, z); k.rotation.x = Math.PI / 2; return k; };      // upright cylinder
export const group = (...a) => { const g = new THREE.Group(); a.forEach(m => m && g.add(m)); return g; };
export const at = (o, x, y, z, rz = 0) => { o.position.set(x, y, z); o.rotation.z = rz; return o; };

const canvasTex = c => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export function label(text, { w = 512, h = 128, font = '90px Lalezar', fg = '#fff', bg = null, checker = false, draw = null, dy = 4 } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  if (checker) for (let i = 0; i * h / 2 < w; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? '#111' : '#fff'; g.fillRect(i * h / 2, j * h / 2, h / 2, h / 2); }
  if (draw) draw(g, w, h); if (text) { g.font = font; g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fg; g.fillText(text, w / 2, h / 2 + dy); }
  return new THREE.MeshStandardMaterial({ map: canvasTex(c), roughness: .8, transparent: !bg && !checker && !draw });
}
const FACE = { x: [1, 0], '-x': [-1, 0], y: [0, 1], '-y': [0, -1] };
export function sign(m, w, h, x, y, z, face) {
  const k = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m), n = FACE[face], up = new THREE.Vector3(0, 0, 1), nv = new THREE.Vector3(n[0], n[1], 0); k.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(up.clone().cross(nv), up, nv)); k.position.set(x, y, z); k.receiveShadow = true; return k;
}

const VC = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .78 }), VC2 = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .8, side: THREE.DoubleSide });
export const paint = VC;
// merge every plain-coloured mesh under `o` into one geometry with vertex colours
export function bakeGeometry(o, want = () => true) {
  o.updateMatrixWorld(true); const inv = o.matrixWorld.clone().invert(), gs = [];
  o.traverse(m => { if (!m.isMesh || !want(m) || m.material.map || m.material.emissiveIntensity > 1.2) return; let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone(); g.applyMatrix4(inv.clone().multiply(m.matrixWorld)); for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k);
    const c = m.material.color, n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[3 * i] = c.r; a[3 * i + 1] = c.g; a[3 * i + 2] = c.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); gs.push(g); });
  return gs.length ? mergeGeometries(gs) : null;
}
export function bake(o, cell = 0) {                                                                 // returns a light copy: merged colours + the textured/glowing leftovers
  const out = new THREE.Group(), p = new THREE.Vector3(), key = new Map(), keys = new Set(); o.updateMatrixWorld(true); const back = o.matrixWorld.clone().invert();
  o.traverse(m => { if (!m.isMesh) return; m.geometry.boundingBox ?? m.geometry.computeBoundingBox(); m.geometry.boundingBox.getCenter(p).applyMatrix4(m.matrixWorld).applyMatrix4(back); const k = (cell ? Math.floor(p.x / cell) + ',' + Math.floor(p.y / cell) + ',' + Math.floor(p.z / cell) : '') + m.castShadow; key.set(m, k); keys.add(k); });   // blocks, so whatever is out of sight can be skipped
  for (const q of keys) { const g = bakeGeometry(o, m => key.get(m) === q); if (g) { const k = new THREE.Mesh(g, VC2); k.castShadow = q.endsWith('true'); k.receiveShadow = true; out.add(k); } }
  o.updateMatrixWorld(true); const inv = o.matrixWorld.clone().invert(); o.traverse(m => { if (m.isMesh && (m.material.map || m.material.emissiveIntensity > 1.2)) { const k = new THREE.Mesh(m.geometry, m.material); k.applyMatrix4(inv.clone().multiply(m.matrixWorld)); k.receiveShadow = true; out.add(k); } if (m.isLight) { const l = m.clone(); l.position.setFromMatrixPosition(inv.clone().multiply(m.matrixWorld)); out.add(l); } }); return out;
}

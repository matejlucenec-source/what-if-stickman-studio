import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export function rng(seed) { // mulberry32, deterministic
  let a = seed >>> 0;
  return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
const matCache = new Map();
export function mat(color, rough = 0.75, metal = 0, extra = {}) {
  const key = color + '|' + rough + '|' + metal + '|' + JSON.stringify(extra);
  if (matCache.has(key)) return matCache.get(key);
  const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra });
  matCache.set(key, m); return m;
}
const geoCache = new Map();
export function rboxGeo(w, h, d, r = 0.04, seg = 3) {
  r = Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3);
  const key = [w, h, d, r, seg].map(v => v.toFixed(3)).join(',');
  if (!geoCache.has(key)) geoCache.set(key, new RoundedBoxGeometry(w, h, d, seg, r));
  return geoCache.get(key);
}
export function shadowed(o) { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; }
export function rbox(w, h, d, material, r = 0.04, seg = 3) {
  const m = new THREE.Mesh(rboxGeo(w, h, d, r, seg), material); m.castShadow = true; m.receiveShadow = true; return m;
}
export function cyl(rt, rb, h, material, seg = 20) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), material); m.castShadow = true; m.receiveShadow = true; return m;
}
export function sphere(r, material, seg = 24) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75)), material); m.castShadow = true; m.receiveShadow = true; return m;
}
export function capsule(r, len, material) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 16), material); m.castShadow = true; m.receiveShadow = true; return m;
}
export function at(o, x, y, z, ry = 0) { o.position.set(x, y, z); o.rotation.y = ry; return o; }
// a beam (rounded box) from point a to point b
export function beam(a, b, w, h, material, r = 0.02) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  const len = A.distanceTo(B);
  const m = rbox(w, h, len, material, r, 2);
  m.position.copy(A).add(B).multiplyScalar(0.5);
  m.lookAt(B);
  return m;
}
export function rod(a, b, r, material, seg = 10) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  const len = A.distanceTo(B);
  const m = cyl(r, r, len, material, seg);
  m.position.copy(A).add(B).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  return m;
}
// noisy displaced sphere for foliage / piles
export function blob(r, material, seed, amp = 0.12, detail = 4) {
  const g = new THREE.IcosahedronGeometry(r, detail);
  const R = rng(seed); const p = g.attributes.position; const v = new THREE.Vector3();
  const f = [R() * 6, R() * 6, R() * 6];
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const n = v.clone().normalize();
    const d = 1 + amp * (Math.sin(n.x * 3.1 + f[0]) * Math.sin(n.y * 2.7 + f[1]) * Math.sin(n.z * 3.3 + f[2]) + 0.4 * Math.sin(n.x * 7 + n.z * 5 + f[1]));
    v.copy(n).multiplyScalar(r * d); p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, material); m.castShadow = true; m.receiveShadow = true; return m;
}
export function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);

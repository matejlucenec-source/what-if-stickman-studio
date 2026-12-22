import * as THREE from 'three';
import { mat, rbox, rboxGeo, blob, rng, canvasTex, shadowed } from './util.js';
import { tree } from './props.js';

// Diorama base: rounded slab with layered soil sides and a painted top (grass / dirt / gravel areas)
// areas: [{type:'dirt'|'gravel'|'concrete', x0,z0,x1,z1, soft}]
export function diorama({ size = 24, areas = [], grassA = '#7fb04f', grassB = '#6a9d42', seed = 1, tufts = 900 } = {}) {
  const g = new THREE.Group(); const S = size, half = S / 2;
  const soil1 = rbox(S, 0.5, S, mat('#7a5a3c', 0.95), 0.25, 4); soil1.position.y = -0.45; g.add(soil1);
  const soil2 = rbox(S - 0.06, 0.9, S - 0.06, mat('#5e432c', 1), 0.3, 4); soil2.position.y = -1.05; g.add(soil2);
  const top = rbox(S + 0.04, 0.26, S + 0.04, mat(grassB, 0.9), 0.12, 4); top.position.y = -0.13; g.add(top);
  const R = rng(seed);
  const N = 2048; const toPx = v => (v + half) / S * N;
  const tex = canvasTex(N, N, (x, w, h) => {
    x.fillStyle = grassA; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const r = 8 + R() * 60; x.fillStyle = `rgba(${R() < 0.5 ? '60,110,40' : '150,190,90'},${0.04 + R() * 0.07})`; x.beginPath(); x.arc(R() * w, R() * h, r, 0, 7); x.fill(); }
    for (const a of areas) {
      const col = a.type === 'dirt' ? ['#a57b52', '#8c6441', '#b88d61'] : a.type === 'gravel' ? ['#b9b2a6', '#9e978b', '#cfc8bb'] : ['#b8b5ae', '#a9a69f', '#c4c1ba'];
      const X0 = toPx(a.x0), Z0 = toPx(a.z0), X1 = toPx(a.x1), Z1 = toPx(a.z1); const soft = (a.soft ?? 0.5) / S * N;
      x.save(); x.filter = `blur(${soft * 0.5}px)`; x.fillStyle = col[0]; roundRect(x, X0, Z0, X1 - X0, Z1 - Z0, soft * 1.5); x.fill(); x.restore();
      const n = (X1 - X0) * (Z1 - Z0) / (a.type === 'gravel' ? 40 : 120);
      for (let i = 0; i < n; i++) { const px = X0 + R() * (X1 - X0), pz = Z0 + R() * (Z1 - Z0); x.fillStyle = col[1 + (R() < 0.5 ? 0 : 1)] + (a.type === 'gravel' ? 'cc' : '26');
        x.beginPath(); x.arc(px, pz, a.type === 'gravel' ? 1.5 + R() * 3 : 2 + R() * 8, 0, 7); x.fill(); }
    }
  });
  const plane = new THREE.Mesh(new THREE.PlaneGeometry(S - 0.24, S - 0.24), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }));
  plane.rotation.x = -Math.PI / 2; plane.position.y = 0.002; plane.receiveShadow = true; g.add(plane);
  // grass tufts (instanced cones), skipping the areas
  const inArea = (x, z) => areas.some(a => x > a.x0 - 0.2 && x < a.x1 + 0.2 && z > a.z0 - 0.2 && z < a.z1 + 0.2);
  const cone = new THREE.ConeGeometry(0.05, 0.22, 5); cone.translate(0, 0.11, 0);
  const im = new THREE.InstancedMesh(cone, mat('#ffffff', 0.9), tufts * 5); let k = 0; const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), C = new THREE.Color();
  for (let i = 0; i < tufts; i++) {
    const cx = (R() - 0.5) * (S - 1), cz = (R() - 0.5) * (S - 1); if (inArea(cx, cz)) continue;
    for (let j = 0; j < 5; j++) { E.set((R() - 0.5) * 0.6, R() * 6, (R() - 0.5) * 0.6); Q.setFromEuler(E); const s = 0.6 + R() * 0.8;
      M.compose(new THREE.Vector3(cx + (R() - 0.5) * 0.15, 0, cz + (R() - 0.5) * 0.15), Q, new THREE.Vector3(s, s, s)); im.setMatrixAt(k, M);
      C.set(R() < 0.5 ? '#6fa548' : '#8cbf55').offsetHSL(0, 0, (R() - 0.5) * 0.08); im.setColorAt(k++, C); }
  }
  im.count = k; im.castShadow = false; im.receiveShadow = true; g.add(im);
  // pebbles on gravel areas
  const peb = new THREE.IcosahedronGeometry(0.06, 1); const pm = new THREE.InstancedMesh(peb, mat('#ffffff', 0.85), 2500); k = 0;
  for (const a of areas.filter(a => a.type === 'gravel')) { const n = Math.min(2500 - k, Math.floor((a.x1 - a.x0) * (a.z1 - a.z0) * 25));
    for (let i = 0; i < n; i++) { const s = 0.5 + R(); M.compose(new THREE.Vector3(a.x0 + R() * (a.x1 - a.x0), 0.01, a.z0 + R() * (a.z1 - a.z0)), Q.setFromEuler(E.set(R(), R() * 6, R())), new THREE.Vector3(s, s * 0.5, s)); pm.setMatrixAt(k, M); C.set('#a9a296').offsetHSL(0, 0, (R() - 0.5) * 0.15); pm.setColorAt(k++, C); } }
  pm.count = k; pm.receiveShadow = true; pm.castShadow = true; g.add(pm);
  return g;
}
function roundRect(x, X, Y, W, H, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + W, Y, X + W, Y + H, r); x.arcTo(X + W, Y + H, X, Y + H, r); x.arcTo(X, Y + H, X, Y, r); x.arcTo(X, Y, X + W, Y, r); x.closePath(); }

export function gradientBg(top, bottom) {
  const t = canvasTex(16, 512, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, top); g.addColorStop(1, bottom); x.fillStyle = g; x.fillRect(0, 0, w, h); });
  return t;
}
export function treesAround(g, spots, seed = 1, tint = 0) {
  spots.forEach(([x, z, h, kind], i) => { const t = tree(seed + i, h || 2.6, kind || 'round', tint); t.position.set(x, 0, z); t.rotation.y = i * 1.7; g.add(shadowed(t)); });
}

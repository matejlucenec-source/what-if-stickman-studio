import * as THREE from 'three';
import { mat, rbox, rboxGeo, cyl, sphere, capsule, at, beam, rod, blob, rng, canvasTex, shadowed } from './util.js';

const SKIN = ['#f1c7a3', '#e0a982', '#c98d63', '#f5d2b5'];
// ---------- worker: cute rounded figure, ~1.55 tall --------------------------------------------
export function worker({ shirt = '#3f6fb5', pants = '#2f3d5c', vest = null, hat = '#ffd23f', skin = 0, seed = 1 } = {}) {
  const g = new THREE.Group();
  const mSkin = mat(SKIN[skin % SKIN.length], 0.6), mPants = mat(pants, 0.85), mShirt = mat(shirt, 0.8);
  const hips = new THREE.Group(); hips.position.y = 0.62; g.add(hips);
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(0.1 * s, 0, 0); hips.add(hip);
    const leg = capsule(0.085, 0.38, mPants); leg.position.y = -0.27; hip.add(leg);
    const boot = rbox(0.17, 0.1, 0.25, mat('#3a2a20', 0.7), 0.045); boot.position.set(0, -0.56, 0.04); hip.add(boot);
    legs.push(hip);
  }
  const torso = new THREE.Group(); hips.add(torso);
  const body = rbox(0.4, 0.5, 0.27, mShirt, 0.12); body.position.y = 0.27; torso.add(body);
  const belt = rbox(0.41, 0.06, 0.28, mat('#2a2320', 0.6), 0.03); belt.position.y = 0.04; torso.add(belt);
  if (vest) {
    const v = rbox(0.43, 0.36, 0.3, mat(vest, 0.55, 0, { emissive: vest, emissiveIntensity: 0.08 }), 0.11); v.position.y = 0.32; torso.add(v);
    for (const y of [0.24, 0.38]) { const s = rbox(0.44, 0.035, 0.31, mat('#e8eef2', 0.25, 0.4), 0.015); s.position.y = y; torso.add(s); }
  }
  const head = new THREE.Group(); head.position.y = 0.72; torso.add(head);
  const skull = sphere(0.2, mSkin, 28); head.add(skull);
  const nose = sphere(0.04, mSkin, 12); nose.position.set(0, -0.02, 0.2); head.add(nose);
  for (const s of [-1, 1]) { const e = sphere(0.027, mat('#1d1a19', 0.3), 10); e.position.set(0.075 * s, 0.03, 0.178); head.add(e);
    const c = sphere(0.03, mat('#f09a8a', 0.8), 10); c.position.set(0.12 * s, -0.04, 0.155); c.scale.z = 0.4; head.add(c); }
  const hatM = mat(hat, 0.35, 0.05);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.215, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), hatM); dome.castShadow = true;
  dome.position.y = 0.05; head.add(dome);
  const brim = cyl(0.25, 0.25, 0.025, hatM, 28); brim.position.set(0, 0.055, 0.03); brim.scale.set(1, 1, 1.08); head.add(brim);
  const ridge = rbox(0.05, 0.05, 0.4, hatM, 0.02); ridge.position.set(0, 0.24, 0); head.add(ridge);
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.24 * s, 0.44, 0); torso.add(sh);
    const up = capsule(0.07, 0.3, vest && false ? mat(vest) : mShirt); up.position.y = -0.18; sh.add(up);
    const hand = sphere(0.075, mSkin, 14); hand.position.y = -0.4; sh.add(hand);
    arms.push(sh);
  }
  g.userData = { hips, torso, head, legs, arms };
  g.pose = (p = {}) => {
    const { armL = [0, 0.15], armR = [0, -0.15], legL = 0, legR = 0, bend = 0, turn = 0, look = 0, crouch = 0 } = p;
    arms[0].rotation.set(armL[0], 0, -Math.abs(armL[1]) * -1 * -1 * (armL[1] < 0 ? -1 : 1) * 1);
    arms[0].rotation.set(armL[0], 0, -armL[1]);
    arms[1].rotation.set(armR[0], 0, -armR[1]);
    legs[0].rotation.x = legL; legs[1].rotation.x = legR;
    torso.rotation.set(bend, turn, 0); head.rotation.set(-bend * 0.5 + look, 0, 0);
    hips.position.y = 0.62 - crouch;
    return g;
  };
  g.pose();
  g.scale.setScalar(1.22);
  shadowed(g);
  return g;
}
// ---------- materials palette ------------------------------------------------------------------
export const WOOD = () => mat('#c8955c', 0.8);
export const WOOD_DARK = () => mat('#9c6a3c', 0.85);
// ---------- wheelbarrow -----------------------------------------------------------------------
export function wheelbarrow(fill = '#a9a39a', tub = '#4f7d4a') {
  const g = new THREE.Group(); g.scale.setScalar(1.35);
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.25, 0.32, 4, 1, true), mat(tub, 0.45, 0.4, { side: THREE.DoubleSide }));
  t.rotation.y = Math.PI / 4; t.scale.set(1.25, 1, 0.8); t.position.y = 0.5; g.add(t);
  const bottom = rbox(0.45, 0.04, 0.3, mat(tub, 0.45, 0.4)); bottom.position.y = 0.34; g.add(bottom);
  const f = blob(0.3, mat(fill, 0.95), 7, 0.1, 3); f.scale.set(1.25, 0.28, 0.85); f.position.y = 0.55; g.add(f);
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.06, 10, 24), mat('#222', 0.8)); wheel.position.set(0.62, 0.21, 0); g.add(wheel);
  for (const s of [-1, 1]) {
    g.add(rod([0.62, 0.21, 0.04 * s], [-0.75, 0.62, 0.24 * s], 0.025, mat('#555', 0.4, 0.6)));
    g.add(rod([-0.1, 0.36, 0.2 * s], [-0.18, 0.05, 0.22 * s], 0.022, mat('#555', 0.4, 0.6)));
  }
  return shadowed(g);
}
// ---------- cement mixer (drum, tilted) -------------------------------------------------------
export function mixer(color = '#e8742a') {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 16; i++) { const y = i / 16; const r = 0.22 + 0.36 * Math.sin(Math.PI * Math.min(1, y * 1.15)) ** 0.7; pts.push(new THREE.Vector2(y > 0.97 ? 0.2 : r, y * 1.0)); }
  const drum = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), mat(color, 0.4, 0.2, { side: THREE.DoubleSide }));
  const drumG = new THREE.Group(); drumG.add(drum); drum.position.y = -0.5;
  for (let i = 0; i < 3; i++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.5 - i * 0.05, 0.025, 8, 40), mat('#b65318', 0.5, 0.3)); ring.rotation.x = Math.PI / 2; ring.position.y = -0.2 + i * 0.12; drumG.add(ring); }
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(0.19, 24), mat('#5a554e', 0.95)); mouth.rotation.x = -Math.PI / 2; mouth.position.y = 0.49; drumG.add(mouth);
  drumG.rotation.z = -0.75; drumG.position.set(0, 1.15, 0); g.add(drumG);
  const frameM = mat('#3d4a52', 0.45, 0.6);
  for (const s of [-1, 1]) { g.add(rod([0.15, 0.25, 0.35 * s], [0.0, 1.0, 0.2 * s], 0.04, frameM)); g.add(rod([-0.55, 0.25, 0.35 * s], [0.0, 1.0, 0.2 * s], 0.04, frameM)); }
  const axle = rod([-0.2, 0.25, -0.5], [-0.2, 0.25, 0.5], 0.03, frameM); g.add(axle);
  for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.07, 10, 24), mat('#1f1f1f', 0.85)); w.position.set(-0.2, 0.24, 0.5 * s); g.add(w);
    const hub = cyl(0.09, 0.09, 0.08, mat('#bbb', 0.3, 0.7)); hub.rotation.x = Math.PI / 2; hub.position.copy(w.position); g.add(hub); }
  const motor = rbox(0.35, 0.3, 0.3, mat('#3d4a52', 0.5, 0.5), 0.05); motor.position.set(-0.55, 0.55, 0); g.add(motor);
  g.userData.drum = drumG;
  return shadowed(g);
}
// ---------- sand / dirt pile ------------------------------------------------------------------
export function pile(r, h, color, seed = 3) {
  const g = new THREE.Group(); const R = rng(seed); const f = Array.from({ length: 8 }, () => R() * 6.28);
  const geo = new THREE.RingGeometry(0.001, 1, 120, 40); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const x = v.x, z = v.z; const rr = Math.min(1, Math.hypot(x, z));
    const bump = 0.07 * Math.sin(x * 3.1 + f[0]) * Math.cos(z * 2.7 + f[1]) + 0.04 * Math.sin(x * 6.3 + z * 4.1 + f[2]);
    const y = Math.max(0, Math.pow(1 - rr * rr, 1.15) * (1 + bump));
    const n = 1 + 0.05 * Math.sin(Math.atan2(z, x) * 3 + f[3]);
    p.setXYZ(i, x * r * n, y * h, z * r * n); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, mat(color, 1.0, 0, { side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; g.add(m);
  for (let i = 0; i < 18; i++) { const a = R() * 6.28, d = r * (0.95 + R() * 0.25); const s = blob(0.04 + R() * 0.05, mat(color, 1), seed + i, 0.2, 1); s.position.set(Math.cos(a) * d, 0.02, Math.sin(a) * d); s.scale.y = 0.6; g.add(s); }
  return g;
}
// ---------- pallet with stacked bricks --------------------------------------------------------
export function pallet(fill = 'bricks', brickColor = '#b5562f', seed = 2) {
  const g = new THREE.Group(); const w = WOOD();
  for (let i = 0; i < 5; i++) { const b = rbox(1.1, 0.04, 0.16, w, 0.015); b.position.set(0, 0.16, -0.44 + i * 0.22); g.add(b); }
  for (const z of [-0.45, 0, 0.45]) { const b = rbox(1.1, 0.1, 0.12, WOOD_DARK(), 0.02); b.position.set(0, 0.07, z); g.add(b); }
  for (const x of [-0.45, 0, 0.45]) { const b = rbox(0.12, 0.08, 1.0, w, 0.02); b.position.set(x, 0.03, 0); g.add(b); }
  const R = rng(seed);
  if (fill === 'bricks') {
    const geo = rboxGeo(0.25, 0.1, 0.12, 0.018, 2); const n = 4 * 8 * 6;
    const im = new THREE.InstancedMesh(geo, mat('#ffffff', 0.9), n); let k = 0; const M = new THREE.Matrix4(); const C = new THREE.Color();
    for (let y = 0; y < 6; y++) for (let i = 0; i < 4; i++) for (let j = 0; j < 8; j++) {
      const rot = y % 2; const px = rot ? -0.39 + j * 0.112 : -0.39 + i * 0.26, pz = rot ? -0.39 + i * 0.26 : -0.39 + j * 0.112;
      M.makeRotationY(rot ? Math.PI / 2 : 0).setPosition(px, 0.24 + y * 0.105, pz); im.setMatrixAt(k, M);
      C.set(brickColor).offsetHSL((R() - 0.5) * 0.02, (R() - 0.5) * 0.1, (R() - 0.5) * 0.08); im.setColorAt(k++, C);
    }
    im.castShadow = im.receiveShadow = true; g.add(im);
  } else if (fill === 'blocks') {
    for (let y = 0; y < 3; y++) for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) {
      const b = rbox(0.48, 0.24, 0.3, mat('#d9d2c3', 0.95), 0.025); b.position.set(-0.25 + i * 0.5, 0.31 + y * 0.25, -0.32 + j * 0.32); g.add(b); }
    const wrap = rbox(1.02, 0.78, 1.0, mat('#ffffff', 0.15, 0, { transparent: true, opacity: 0.18 }), 0.04); wrap.position.y = 0.56; g.add(wrap);
  }
  return shadowed(g);
}
// ---------- ladder ----------------------------------------------------------------------------
export function ladder(h = 3, w = 0.45) {
  const g = new THREE.Group(); const m = WOOD();
  for (const s of [-1, 1]) g.add(beam([w / 2 * s, 0, 0], [w / 2 * s, h, 0], 0.06, 0.08, m, 0.015));
  for (let y = 0.3; y < h; y += 0.3) g.add(rod([-w / 2, y, 0], [w / 2, y, 0], 0.025, m, 8));
  return g;
}
// ---------- tree ------------------------------------------------------------------------------
export function tree(seed = 1, h = 2.6, kind = 'round', tint = 0) {
  const g = new THREE.Group(); const R = rng(seed * 13 + 1);
  const trunk = cyl(0.08, 0.14, h * 0.55, mat('#7a5233', 0.9), 10); trunk.position.y = h * 0.27; g.add(trunk);
  const greens = ['#5f9e46', '#6fae4f', '#4f8c3d', '#7cb956', '#88b04b'];
  if (kind === 'pine') {
    for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.9 - i * 0.22, 1.0, 14), mat('#3f7a45', 0.85)); c.position.y = h * 0.45 + i * 0.5; c.castShadow = c.receiveShadow = true; g.add(c); }
  } else {
    const n = 3 + Math.floor(R() * 2);
    for (let i = 0; i < n; i++) {
      const col = new THREE.Color(greens[Math.floor(R() * greens.length)]).offsetHSL(tint, 0, 0);
      const b = blob(0.55 + R() * 0.3, mat('#' + col.getHexString(), 0.85), seed * 7 + i, 0.14, 3);
      b.position.set((R() - 0.5) * 0.7, h * 0.65 + R() * 0.5, (R() - 0.5) * 0.7); g.add(b);
    }
  }
  return g;
}
// ---------- picket fence along a line ---------------------------------------------------------
export function fence(a, b, color = '#e9dcc6', step = 0.32) {
  const g = new THREE.Group(); const m = mat(color, 0.8);
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const L = A.distanceTo(B); const n = Math.floor(L / step);
  const dir = B.clone().sub(A).normalize(); const ang = Math.atan2(dir.x, dir.z);
  for (let i = 0; i <= n; i++) { const p = A.clone().addScaledVector(dir, i * L / n); const pk = rbox(0.12, 0.7, 0.04, m, 0.02); pk.position.set(p.x, 0.35, p.z); pk.rotation.y = ang + Math.PI / 2; g.add(pk);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.075, 0.1, 4), m); tip.position.set(p.x, 0.74, p.z); tip.rotation.y = ang + Math.PI / 4; tip.castShadow = true; g.add(tip); }
  for (const y of [0.2, 0.52]) { const r = beam([A.x, y, A.z], [B.x, y, B.z], 0.04, 0.08, m, 0.015); g.add(r); }
  return g;
}
// ---------- construction mesh fence (modern) -------------------------------------------------
export function meshFence(a, b) {
  const g = new THREE.Group(); const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const L = A.distanceTo(B);
  const dir = B.clone().sub(A).normalize(); const ang = Math.atan2(dir.x, dir.z);
  const n = Math.max(1, Math.round(L / 2.2)); const steel = mat('#c9cfd4', 0.35, 0.7);
  for (let i = 0; i < n; i++) {
    const p0 = A.clone().addScaledVector(dir, i * L / n), p1 = A.clone().addScaledVector(dir, (i + 1) * L / n);
    const foot = rbox(0.5, 0.12, 0.2, mat('#d64b3a', 0.6), 0.04); foot.position.set(p0.x, 0.06, p0.z); foot.rotation.y = ang + Math.PI / 2; g.add(foot);
    for (const y of [0.1, 1.1]) g.add(rod([p0.x, y, p0.z], [p1.x, y, p1.z], 0.02, steel, 6));
    g.add(rod([p0.x, 0.05, p0.z], [p0.x, 1.12, p0.z], 0.025, steel, 6));
    const c = canvasTex(256, 128, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = '#dfe4e8'; x.lineWidth = 5; for (let i = 0; i <= w; i += 16) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, h); x.stroke(); } for (let j = 0; j <= h; j += 16) { x.beginPath(); x.moveTo(0, j); x.lineTo(w, j); x.stroke(); } });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(p0.distanceTo(p1), 1.0), new THREE.MeshStandardMaterial({ map: c, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, metalness: 0.6, roughness: 0.4 }));
    pl.position.set((p0.x + p1.x) / 2, 0.6, (p0.z + p1.z) / 2); pl.rotation.y = ang - Math.PI / 2; pl.castShadow = true; g.add(pl);
  }
  return g;
}
// ---------- wooden roof truss (spans X = span, at height 0, in XY plane) ----------------------
export function truss(span = 6.4, rise = 2.4, m = WOOD()) {
  const g = new THREE.Group(); const hw = span / 2;
  g.add(beam([-hw - 0.25, -0.1, 0], [0, rise, 0], 0.1, 0.16, m));
  g.add(beam([hw + 0.25, -0.1, 0], [0, rise, 0], 0.1, 0.16, m));
  g.add(beam([-hw, 0.05, 0], [hw, 0.05, 0], 0.1, 0.16, m));
  g.add(beam([0, 0.05, 0], [0, rise - 0.1, 0], 0.09, 0.12, m));
  for (const s of [-1, 1]) g.add(beam([0, 0.1, 0], [s * hw * 0.5, rise * 0.5 - 0.02, 0], 0.08, 0.1, m));
  g.add(beam([-hw * 0.55, rise * 0.45, 0], [hw * 0.55, rise * 0.45, 0], 0.08, 0.1, m));
  return shadowed(g);
}
// ---------- solar panel (w x d) ---------------------------------------------------------------
let solarTex = null;
export function solarPanel(w = 1.0, d = 1.6) {
  if (!solarTex) solarTex = canvasTex(256, 410, (x, W, H) => {
    const gr = x.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#1c3a6b'); gr.addColorStop(1, '#0f2448'); x.fillStyle = gr; x.fillRect(0, 0, W, H);
    x.strokeStyle = 'rgba(190,210,240,0.55)'; x.lineWidth = 3; for (let i = 0; i <= 6; i++) { x.beginPath(); x.moveTo(i * W / 6, 0); x.lineTo(i * W / 6, H); x.stroke(); }
    for (let j = 0; j <= 10; j++) { x.beginPath(); x.moveTo(0, j * H / 10); x.lineTo(W, j * H / 10); x.stroke(); }
    x.strokeStyle = 'rgba(160,180,210,0.25)'; x.lineWidth = 1; for (let i = 0; i < 6; i++) for (let k = 1; k < 3; k++) { x.beginPath(); x.moveTo(i * W / 6 + k * W / 18, 0); x.lineTo(i * W / 6 + k * W / 18, H); x.stroke(); }
  });
  const g = new THREE.Group();
  const fr = rbox(w, 0.05, d, mat('#c8ccd2', 0.3, 0.8), 0.015); g.add(fr);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.94, d * 0.96), new THREE.MeshPhysicalMaterial({ map: solarTex, roughness: 0.18, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08 }));
  top.rotation.x = -Math.PI / 2; top.position.y = 0.027; top.receiveShadow = true; g.add(top);
  return shadowed(g);
}
// ---------- excavator -------------------------------------------------------------------------
export function excavator(yellow = '#f2b41b') {
  const g = new THREE.Group(); const Y = mat(yellow, 0.4, 0.15), D = mat('#2b2d31', 0.7, 0.3), S = mat('#4a4d52', 0.5, 0.6);
  for (const s of [-1, 1]) {
    const tr = rbox(2.3, 0.5, 0.5, D, 0.22); tr.position.set(0, 0.25, 0.65 * s); g.add(tr);
    for (let i = 0; i < 9; i++) { const c = rbox(0.08, 0.52, 0.52, mat('#3a3c40', 0.8, 0.2), 0.02); c.position.set(-1.0 + i * 0.25, 0.25, 0.65 * s); g.add(c); }
    for (const x of [-0.85, 0.85]) { const w = cyl(0.2, 0.2, 0.52, S, 20); w.rotation.x = Math.PI / 2; w.position.set(x, 0.25, 0.65 * s); g.add(w); }
  }
  const up = new THREE.Group(); up.position.y = 0.55; g.add(up);
  const ring = cyl(0.6, 0.6, 0.12, D, 24); ring.position.y = 0.03; up.add(ring);
  const body = rbox(2.0, 0.7, 1.5, Y, 0.18); body.position.set(-0.3, 0.45, 0); up.add(body);
  const cw = rbox(0.5, 0.6, 1.5, mat('#2e3034', 0.55, 0.3), 0.2); cw.position.set(-1.25, 0.5, 0); up.add(cw);
  const cab = rbox(0.95, 1.0, 0.8, Y, 0.14); cab.position.set(0.35, 1.25, 0.32); up.add(cab);
  const glass = new THREE.MeshPhysicalMaterial({ color: '#203440', roughness: 0.05, metalness: 0.2, clearcoat: 1 });
  const gl1 = rbox(0.97, 0.62, 0.7, glass, 0.08); gl1.position.set(0.37, 1.38, 0.32); up.add(gl1);
  const gl2 = rbox(0.84, 0.62, 0.82, glass, 0.08); gl2.position.set(0.33, 1.38, 0.32); up.add(gl2);
  const stripe = rbox(2.02, 0.08, 1.52, mat('#2b2d31', 0.5), 0.03); stripe.position.set(-0.3, 0.2, 0); up.add(stripe);
  const exh = cyl(0.05, 0.05, 0.45, S); exh.position.set(-0.75, 1.0, -0.45); up.add(exh);
  // boom - arm - bucket chain
  const boomP = new THREE.Group(); boomP.position.set(0.5, 0.6, -0.25); up.add(boomP);
  const boom = rbox(2.4, 0.32, 0.3, Y, 0.1); boom.position.x = 1.2; boomP.add(boom);
  const armP = new THREE.Group(); armP.position.x = 2.35; boomP.add(armP);
  const arm = rbox(1.7, 0.24, 0.24, Y, 0.08); arm.position.x = 0.85; armP.add(arm);
  const cylH = rod([0.6, 0.0, 0], [1.8, 0.25, 0], 0.06, mat('#d9dde0', 0.2, 0.9)); boomP.add(cylH);
  const bucketP = new THREE.Group(); bucketP.position.x = 1.7; armP.add(bucketP);
  const bucket = rbox(0.5, 0.55, 0.62, D, 0.12); bucket.position.set(0.15, -0.22, 0); bucketP.add(bucket);
  for (let i = 0; i < 4; i++) { const tooth = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.16, 6), S); tooth.position.set(0.32, -0.5, -0.22 + i * 0.15); tooth.rotation.z = Math.PI; bucketP.add(tooth); }
  const dirt = blob(0.27, mat('#8a6440', 1), 11, 0.18, 2); dirt.position.set(0.15, -0.05, 0); dirt.scale.y = 0.6; bucketP.add(dirt);
  g.userData = { up, boomP, armP, bucketP };
  g.pose = (swing, boomA, armA, bucketA) => { up.rotation.y = swing; boomP.rotation.z = boomA; armP.rotation.z = armA; bucketP.rotation.z = bucketA; };
  g.pose(0, 0.55, -1.6, -0.9);
  return shadowed(g);
}
// ---------- mobile crane: truck + telescopic boom ---------------------------------------------
export function crane(color = '#f2c41b') {
  const g = new THREE.Group(); const Y = mat(color, 0.38, 0.15), D = mat('#2b2d31', 0.7, 0.3), S = mat('#8e959c', 0.35, 0.8), R = mat('#d8362b', 0.45, 0.1);
  const chassis = rbox(4.6, 0.5, 1.6, D, 0.12); chassis.position.y = 0.85; g.add(chassis);
  const deck = rbox(4.4, 0.35, 1.7, Y, 0.12); deck.position.set(-0.2, 1.2, 0); g.add(deck);
  const cab = rbox(1.0, 1.0, 1.65, Y, 0.18); cab.position.set(2.0, 1.55, 0); g.add(cab);
  const glass = new THREE.MeshPhysicalMaterial({ color: '#203440', roughness: 0.05, metalness: 0.2, clearcoat: 1 });
  const ws = rbox(0.6, 0.5, 1.67, glass, 0.08); ws.position.set(2.2, 1.75, 0); g.add(ws);
  for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const w = cyl(0.38, 0.38, 0.32, mat('#1f1f22', 0.85), 24); w.rotation.x = Math.PI / 2; w.position.set(-1.7 + i * 1.05 + (i > 2 ? 0.4 : 0), 0.4, 0.78 * s); g.add(w);
    const hub = cyl(0.17, 0.17, 0.34, S, 16); hub.rotation.x = Math.PI / 2; hub.position.copy(w.position); g.add(hub); }
  for (const x of [-1.8, 1.3]) for (const s of [-1, 1]) { g.add(beam([x, 0.95, 0.7 * s], [x, 0.95, 1.9 * s], 0.18, 0.18, Y, 0.04)); const f = cyl(0.08, 0.08, 0.9, S); f.position.set(x, 0.5, 1.9 * s); g.add(f);
    const pad = rbox(0.5, 0.08, 0.5, D, 0.03); pad.position.set(x, 0.04, 1.9 * s); g.add(pad); }
  for (let i = 0; i < 8; i++) { const st = rbox(0.25, 0.05, 1.72, i % 2 ? R : mat('#f4f4f2', 0.5), 0.01); st.position.set(-2.35 + 0.0, 1.0, 0); st.scale.x = 0.1; }
  const turret = new THREE.Group(); turret.position.set(-1.0, 1.4, 0); g.add(turret);
  const tb = rbox(1.6, 0.7, 1.4, Y, 0.15); tb.position.set(-0.3, 0.35, 0); turret.add(tb);
  const tcab = rbox(0.7, 0.8, 0.6, Y, 0.12); tcab.position.set(0.3, 0.55, -0.55); turret.add(tcab);
  const cw = rbox(0.5, 0.6, 1.3, D, 0.12); cw.position.set(-1.1, 0.4, 0); turret.add(cw);
  const boomP = new THREE.Group(); boomP.position.set(0.0, 0.85, 0.15); turret.add(boomP);
  const secs = []; const lens = [3.4, 3.2, 3.0, 2.8];
  for (let i = 0; i < 4; i++) { const s = rbox(lens[i], 0.5 - i * 0.07, 0.46 - i * 0.07, Y, 0.08); boomP.add(s); secs.push(s);
    if (i < 3) { const band = rbox(0.12, 0.52 - i * 0.07, 0.48 - i * 0.07, D, 0.03); s.add(band); band.position.x = lens[i] / 2 - 0.06; } }
  const tip = cyl(0.18, 0.18, 0.4, S, 16); tip.rotation.x = Math.PI / 2; boomP.add(tip);
  const setExt = (e) => { let x = 0; for (let i = 0; i < 4; i++) { secs[i].position.x = x + lens[i] / 2; x += i < 3 ? 0.6 + (lens[i] - 0.85) * e : lens[i]; } tip.position.x = x - 0.1; };
  setExt(1); const tipX = 0;
  const lift = rod([0.6, -0.35, 0], [2.6, 0.0, 0], 0.11, mat('#d9dde0', 0.2, 0.9)); boomP.add(lift);
  g.userData = { turret, boomP, tipX };
  // returns world position of boom tip after posing
  g.pose = (swing, elev, ext = 1) => { setExt(ext); turret.rotation.y = swing; boomP.rotation.z = elev; g.updateMatrixWorld(true); return tip.getWorldPosition(new THREE.Vector3()); };
  return shadowed(g);
}
// ---------- cable + hook block between two world points (in a parent with identity transform) ----
export function hookLine(top, bottom) {
  const g = new THREE.Group(); const S = mat('#2a2a2a', 0.5, 0.6);
  g.add(rod(top, [bottom[0], bottom[1] + 0.35, bottom[2]], 0.018, S, 6));
  const blk = rbox(0.3, 0.4, 0.18, mat('#f2c41b', 0.4), 0.06); blk.position.set(bottom[0], bottom[1] + 0.2, bottom[2]); g.add(blk);
  const hook = new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.025, 8, 16, Math.PI * 1.4), mat('#555', 0.3, 0.8)); hook.position.set(...bottom); g.add(hook);
  return shadowed(g);
}
// ---------- truck: 'retro' (1975 flatbed with side boards) or 'modern' (flatbed with panels) ---------
export function truck(kind = 'retro') {
  const g = new THREE.Group(); const retro = kind === 'retro';
  const body = mat(retro ? '#e0672b' : '#f4f5f6', 0.45, 0.15), D = mat('#26282c', 0.75, 0.2), chrome = mat('#d8dde2', 0.2, 0.9);
  const glass = new THREE.MeshPhysicalMaterial({ color: '#2a3c48', roughness: 0.05, metalness: 0.2, clearcoat: 1 });
  g.add(at(rbox(5.4, 0.35, 1.5, D, 0.08), 0, 0.75, 0));
  // cab at +x
  const cab = rbox(1.5, 1.4, 2.0, body, retro ? 0.35 : 0.15); cab.position.set(1.95, 1.55, 0); g.add(cab);
  if (retro) { const hood = rbox(0.9, 0.8, 1.8, body, 0.3); hood.position.set(2.85, 1.15, 0); g.add(hood);
    for (const s of [-1, 1]) { const hl = cyl(0.14, 0.14, 0.08, mat('#fff6d8', 0.2, 0, { emissive: '#fff1c4', emissiveIntensity: 0.3 }), 16); hl.rotation.z = Math.PI / 2; hl.position.set(3.31, 1.2, 0.62 * s); g.add(hl); }
    g.add(at(rbox(0.06, 0.4, 1.0, chrome, 0.03), 3.31, 1.05, 0));
  } else { g.add(at(rbox(0.1, 0.5, 1.9, mat('#2c3137', 0.4, 0.4), 0.04), 2.72, 1.1, 0)); g.add(at(rbox(1.52, 0.25, 2.02, mat('#1e6fd9', 0.4, 0.2), 0.08), 1.95, 0.95, 0)); }
  g.add(at(rbox(0.12, 0.62, 1.86, glass, 0.06), retro ? 2.66 : 2.68, 1.85, 0));
  for (const s of [-1, 1]) g.add(at(rbox(0.8, 0.5, 0.06, glass, 0.03), 2.0, 1.85, 1.0 * s));
  // bed
  g.add(at(rbox(3.4, 0.16, 2.0, retro ? mat('#b98a55', 0.8) : mat('#4c535b', 0.5, 0.5), 0.04), -0.75, 1.0, 0));
  if (retro) for (const s of [-1, 1]) { g.add(at(rbox(3.4, 0.4, 0.08, mat('#c79a62', 0.8), 0.03), -0.75, 1.28, 0.98 * s)); }
  if (retro) g.add(at(rbox(0.08, 0.4, 2.0, mat('#c79a62', 0.8), 0.03), -2.43, 1.28, 0));
  for (const x of [-1.6, -0.6, 2.0]) for (const s of [-1, 1]) { const w = cyl(0.42, 0.42, 0.34, mat('#1d1d20', 0.85), 24); w.rotation.x = Math.PI / 2; w.position.set(x, 0.42, 0.85 * s); g.add(w);
    const hub = cyl(0.2, 0.2, 0.36, retro ? mat('#c9c3b5', 0.4, 0.5) : chrome, 16); hub.rotation.x = Math.PI / 2; hub.position.copy(w.position); g.add(hub); }
  for (const s of [-1, 1]) g.add(at(rbox(1.0, 0.08, 0.5, body, 0.03), 2.0, 0.92, 0.85 * s));
  return shadowed(g);
}

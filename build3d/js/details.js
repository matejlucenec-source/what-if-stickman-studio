// Close-up "detail" scenes (real metric scale, macro camera + depth of field)
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, rbox, cyl, sphere, capsule, at, rod, blob, shadowed } from './util.js';
import { brickMaps, mortarMaps, woodMaps, concreteMaps, flakeMaps, beadMaps, woolMaps, fabricMaps, rulerMap } from './tex.js';
import { tree } from './props.js';

const M = (o) => new THREE.MeshStandardMaterial(o);
const texMat = (maps, o = {}, bumpScale = 1) => M({ map: maps.map, bumpMap: maps.bump, bumpScale, roughness: 0.85, ...o });
const steel = (r = 0.28) => M({ color: '#c9ced4', metalness: 1, roughness: r });
const box = (w, h, d, m, r = 0.002, seg = 2) => { const g = new RoundedBoxGeometry(w, h, d, seg, Math.min(r, w / 2.1, h / 2.1, d / 2.1)); const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; };
const tube = (pts, r, m, seg = 64) => { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))); const o = new THREE.Mesh(new THREE.TubeGeometry(c, seg, r, 12), m); o.castShadow = o.receiveShadow = true; return o; };

// ---------- hands & tools --------------------------------------------------------------------------
// fist gripping a handle that runs along local x through the origin; forearm along armDir
export function glove(col = '#7b8088', cuffCol = '#e0672b', sleeve = null, armDir = [0, 0.6, -0.8]) {
  const g = new THREE.Group(); const fab = texMat(fabricMaps(col, [3, 3]), { roughness: 0.95 }, 0.6); const cuffM = texMat(fabricMaps(cuffCol, [6, 2]), { roughness: 0.95 }, 0.8);
  const fist = box(0.095, 0.072, 0.08, fab, 0.03, 5); fist.position.set(0, 0.0, -0.006); g.add(fist);
  for (let i = 0; i < 4; i++) { const k = capsule(0.0125, 0.03 - Math.abs(i - 1.5) * 0.004, fab); k.rotation.z = 0; k.position.set(-0.034 + i * 0.0225, -0.012, 0.034); g.add(k);
    const t = capsule(0.0115, 0.012, fab); t.position.set(-0.034 + i * 0.0225, -0.036, 0.018); t.rotation.x = 1.2; g.add(t); }
  const th = capsule(0.013, 0.045, fab); th.rotation.z = Math.PI / 2; th.position.set(0.012, 0.033, 0.026); g.add(th);
  const d = new THREE.Vector3(...armDir).normalize(); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
  const cuff = cyl(0.043, 0.046, 0.07, cuffM, 24); cuff.quaternion.copy(q); cuff.position.copy(d.clone().multiplyScalar(0.06)); g.add(cuff);
  if (sleeve) { const s = cyl(0.05, 0.058, 0.8, texMat(fabricMaps(sleeve, [4, 4]), { roughness: 0.9 }, 0.5), 24); s.quaternion.copy(q); s.position.copy(d.clone().multiplyScalar(0.49)); g.add(s);
    const st = cyl(0.0515, 0.0525, 0.03, M({ color: '#d9dee3', metalness: 0.6, roughness: 0.3 }), 24); st.quaternion.copy(q); st.position.copy(d.clone().multiplyScalar(0.2)); g.add(st); }
  return shadowed(g);
}
export function trowel() {
  const g = new THREE.Group();
  const s = new THREE.Shape(); s.moveTo(0, -0.058); s.lineTo(0.15, -0.05); s.quadraticCurveTo(0.22, -0.03, 0.26, 0); s.quadraticCurveTo(0.22, 0.03, 0.15, 0.05); s.lineTo(0, 0.058); s.quadraticCurveTo(-0.012, 0, 0, -0.058);
  const blade = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.0022, bevelEnabled: true, bevelThickness: 0.0006, bevelSize: 0.0008, bevelSegments: 2 }), M({ color: '#b9bec4', metalness: 1, roughness: 0.32 }));
  blade.rotation.x = -Math.PI / 2; blade.castShadow = blade.receiveShadow = true; g.add(blade);
  const smear = blob(0.03, texMat(mortarMaps([180, 172, 158]), { roughness: 0.95 }, 0.8), 4, 0.3, 3); smear.scale.set(1.6, 0.18, 1.1); smear.position.set(0.12, 0.003, 0.01); g.add(smear);
  g.add(tube([[0.05, 0.002, 0], [0.045, 0.035, 0], [0.02, 0.065, 0], [-0.01, 0.07, 0]], 0.0045, steel(0.35), 16));
  const ferrule = cyl(0.011, 0.011, 0.02, steel(0.2), 20); ferrule.rotation.z = Math.PI / 2; ferrule.position.set(-0.015, 0.07, 0); g.add(ferrule);
  const handle = cyl(0.014, 0.012, 0.12, texMat(woodMaps([150, 95, 50], [1, 1], 7), { roughness: 0.55 }, 0.5), 20); handle.rotation.z = Math.PI / 2; handle.position.set(-0.085, 0.07, 0); g.add(handle);
  return shadowed(g);
}
export function spiritLevel(len = 0.8, wooden = true) {
  const g = new THREE.Group();
  const bodyM = wooden ? texMat(woodMaps([200, 150, 90], [3, 0.3], 9), { roughness: 0.6 }, 0.6) : M({ color: '#d5d9de', metalness: 0.9, roughness: 0.35 });
  g.add(box(len, 0.055, 0.028, bodyM, 0.004));
  if (wooden) for (const s of [-1, 1]) g.add(at(box(0.05, 0.057, 0.03, steel(0.4), 0.003), s * (len / 2 - 0.025), 0, 0));
  const win = box(0.09, 0.03, 0.03, M({ color: '#1a1a1a', roughness: 0.6 }), 0.004); g.add(win);
  const vial = cyl(0.009, 0.009, 0.075, new THREE.MeshPhysicalMaterial({ color: '#b8ff4a', emissive: '#4a7a00', emissiveIntensity: 0.4, roughness: 0.05, transmission: 0.3, transparent: true, opacity: 0.9, clearcoat: 1 }), 16); vial.rotation.z = Math.PI / 2; vial.position.z = 0.012; g.add(vial);
  const bub = sphere(0.006, M({ color: '#ffffff', roughness: 0.1 }), 12); bub.position.set(0.004, 0.002, 0.017); bub.scale.x = 1.8; g.add(bub);
  for (const s of [-1, 1]) g.add(at(box(0.002, 0.022, 0.002, M({ color: '#111' })), s * 0.012, 0, 0.0215));
  return shadowed(g);
}
export function plumbBob() {
  const g = new THREE.Group(); const brass = M({ color: '#c89b3c', metalness: 1, roughness: 0.25 });
  const pts = [[0, -0.07], [0.006, -0.06], [0.02, -0.02], [0.022, 0.0], [0.02, 0.012], [0.008, 0.018], [0.006, 0.026], [0, 0.026]].map(([x, y]) => new THREE.Vector2(x, y));
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), brass); b.castShadow = true; g.add(b); return g;
}
export function hammer() {
  const g = new THREE.Group(); g.add(at(cyl(0.014, 0.017, 0.32, texMat(woodMaps([190, 140, 85], [1, 1], 4), { roughness: 0.55 }, 0.5), 20), 0, 0, 0));
  g.children[0].rotation.z = Math.PI / 2;
  const head = box(0.03, 0.11, 0.028, M({ color: '#3d4247', metalness: 0.9, roughness: 0.45 }), 0.004); head.position.set(0.16, 0.02, 0); g.add(head);
  const face = cyl(0.016, 0.016, 0.02, steel(0.2), 20); face.position.set(0.16, 0.08, 0); g.add(face);
  const claw = box(0.022, 0.05, 0.026, M({ color: '#3d4247', metalness: 0.9, roughness: 0.45 }), 0.004); claw.position.set(0.17, -0.055, 0); claw.rotation.z = 0.4; g.add(claw);
  g.rotation.x = Math.PI / 2; return shadowed(g);
}
export function foldingRule(n = 6, seg = 0.2) {
  const g = new THREE.Group(); const tex = rulerMap(); let x = 0, z = 0, a = 0.75;
  for (let i = 0; i < n; i++) { const t = tex.clone(); t.needsUpdate = true; t.repeat.set(0.1, 1); t.offset.set(i * 0.1, 0);
    const m = M({ map: t, roughness: 0.5 }); const s = box(seg, 0.004, 0.016, [m, m, m, m, m, m][0], 0.001); const ang = i % 2 ? -a : a;
    s.position.set(x + Math.cos(ang) * seg / 2, 0.002 + (i % 2) * 0.0042, z + Math.sin(ang) * seg / 2); s.rotation.y = -ang; g.add(s);
    const j = cyl(0.004, 0.004, 0.012, steel(0.3), 12); j.position.set(x, 0.004, z); g.add(j); x += Math.cos(ang) * seg; z += Math.sin(ang) * seg; }
  return shadowed(g);
}
export function bucket(zinc = true) {
  const g = new THREE.Group(); const m = zinc ? M({ color: '#b5bcc2', metalness: 0.95, roughness: 0.45, side: THREE.DoubleSide }) : M({ color: '#222', roughness: 0.6, side: THREE.DoubleSide });
  const pts = []; for (let i = 0; i <= 10; i++) pts.push(new THREE.Vector2(0.1 + i * 0.004 + (i === 10 ? 0.004 : 0), i * 0.025)); pts.unshift(new THREE.Vector2(0, 0));
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), m); b.castShadow = b.receiveShadow = true; g.add(b);
  for (let i = 1; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.1 + i * 0.01 * 0.9 + 0.003, 0.0025, 6, 48), m); r.rotation.x = Math.PI / 2; r.position.y = i * 0.062; g.add(r); }
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.003, 6, 40, Math.PI), steel(0.3)); h.position.y = 0.25; h.rotation.y = 0.3; g.add(h);
  return shadowed(g);
}
export function lineReel() {
  const g = new THREE.Group(); const w = texMat(woodMaps([170, 120, 70], [1, 1], 12), { roughness: 0.6 }, 0.4);
  g.add(at(box(0.16, 0.02, 0.04, w, 0.006), 0, 0.01, 0)); g.add(at(box(0.16, 0.02, 0.04, w, 0.006), 0, 0.01, 0.09));
  const core = cyl(0.03, 0.03, 0.07, M({ color: '#f0eadb', roughness: 0.9 }), 24); core.rotation.x = Math.PI / 2; core.position.set(0, 0.03, 0.045); g.add(core);
  for (let i = 0; i < 18; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.03 + (i % 3) * 0.0015, 0.0012, 4, 30), M({ color: '#f4efe0', roughness: 1 })); r.position.set(0, 0.03, 0.015 + i * 0.0035); g.add(r); }
  return shadowed(g);
}
export function laserLevel() {
  const g = new THREE.Group(); const legM = M({ color: '#2c2f33', metalness: 0.5, roughness: 0.4 });
  for (let i = 0; i < 3; i++) { const a = i * 2.094; g.add(rod([0, 0.2, 0], [Math.cos(a) * 0.12, 0, Math.sin(a) * 0.12], 0.007, legM, 10)); }
  g.add(at(cyl(0.012, 0.012, 0.06, legM, 12), 0, 0.22, 0)); g.add(at(cyl(0.03, 0.03, 0.015, legM, 20), 0, 0.255, 0));
  const body = box(0.08, 0.1, 0.08, M({ color: '#1f9d55', roughness: 0.45 }), 0.012); body.position.y = 0.315; g.add(body);
  const top = box(0.082, 0.02, 0.082, M({ color: '#1a1c1e', roughness: 0.5 }), 0.008); top.position.y = 0.37; g.add(top);
  const glass = new THREE.MeshPhysicalMaterial({ color: '#203030', roughness: 0.02, metalness: 0.3, clearcoat: 1 });
  g.add(at(box(0.05, 0.05, 0.004, glass, 0.003), 0, 0.32, 0.041)); g.add(at(box(0.004, 0.05, 0.05, glass, 0.003), 0.041, 0.32, 0));
  return shadowed(g);
}
export function drill(col = '#e8672a') {
  const g = new THREE.Group(); const c = M({ color: col, roughness: 0.45 }), k = M({ color: '#1e2124', roughness: 0.7 });
  g.add(at(box(0.2, 0.07, 0.065, c, 0.025), 0, 0.17, 0)); g.add(at(box(0.05, 0.13, 0.055, k, 0.02), -0.04, 0.08, 0));
  g.add(at(box(0.11, 0.06, 0.085, c, 0.015), -0.035, 0.0, 0)); g.add(at(box(0.11, 0.025, 0.087, k, 0.008), -0.035, 0.035, 0));
  const ch = cyl(0.022, 0.018, 0.05, k, 20); ch.rotation.z = Math.PI / 2; ch.position.set(0.125, 0.17, 0); g.add(ch);
  const bit = cyl(0.004, 0.004, 0.08, steel(0.25), 10); bit.rotation.z = Math.PI / 2; bit.position.set(0.19, 0.17, 0); g.add(bit);
  g.add(at(box(0.015, 0.03, 0.02, k, 0.005), 0.0, 0.115, 0));
  return shadowed(g);
}
export function nailGun() {
  const g = new THREE.Group(); const c = M({ color: '#2b6fd6', roughness: 0.45 }), k = M({ color: '#1e2124', roughness: 0.7 }), s = M({ color: '#9aa1a8', metalness: 0.9, roughness: 0.35 });
  g.add(at(box(0.24, 0.09, 0.06, c, 0.025), 0, 0.2, 0)); g.add(at(box(0.05, 0.14, 0.045, k, 0.018), -0.06, 0.1, 0));
  g.add(at(box(0.13, 0.06, 0.08, c, 0.015), -0.07, 0.01, 0)); const nose = box(0.03, 0.14, 0.03, s, 0.006); nose.position.set(0.11, 0.12, 0); g.add(nose);
  const mag = box(0.03, 0.03, 0.3, s, 0.005); mag.position.set(0.09, 0.05, -0.13); mag.rotation.x = 0.5; g.add(mag);
  return shadowed(g);
}
export function distanceMeter() {
  const g = new THREE.Group(); g.add(box(0.05, 0.026, 0.12, M({ color: '#f2c318', roughness: 0.45 }), 0.008));
  g.add(at(box(0.04, 0.004, 0.045, new THREE.MeshPhysicalMaterial({ color: '#9fd0c0', emissive: '#4fa080', emissiveIntensity: 0.6, roughness: 0.1, clearcoat: 1 }), 0.002), 0, 0.013, -0.025));
  for (let i = 0; i < 4; i++) g.add(at(box(0.01, 0.004, 0.008, M({ color: '#222' }), 0.002), -0.012 + (i % 2) * 0.024, 0.013, 0.015 + Math.floor(i / 2) * 0.015));
  g.add(at(box(0.052, 0.027, 0.03, M({ color: '#1e2124', roughness: 0.6 }), 0.008), 0, 0, 0.05));
  return shadowed(g);
}
function background(root, R, opts = {}) { // far blurry site background
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), M({ color: opts.ground || '#8aa05a', roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.y = opts.gy ?? -0.02; ground.receiveShadow = true; root.add(ground);
  for (let i = 0; i < 9; i++) { const t = tree(i + 3, 3 + R() * 2); t.position.set((-8 + i * 2.2 + R()) * (opts.far ? 2 : 1), opts.gy ?? 0, (-7 - R() * 4) * (opts.far ? 2.2 : 1)); t.scale.setScalar(1.4); root.add(shadowed(t)); }
}
const brickW = 0.29, brickH = 0.065, brickD = 0.14, J = 0.012;

// ---------- 1: brick masonry close-up ---------------------------------------------------------------
export function detailBrick() {
  const root = new THREE.Group(); const R = rng(19);
  const mats = Array.from({ length: 10 }, (_, i) => texMat(brickMaps(100 + i, [150, 66, 42]), { roughness: 0.9 }, 1.6));
  const mortarM = texMat(mortarMaps([190, 182, 166], [2, 2]), { roughness: 1 }, 2.2);
  const brickGeo = new RoundedBoxGeometry(brickW - J, brickH - J, brickD, 3, 0.004);
  const x0 = -1.2, x1 = 1.4, nC = 10; const mod = brickH;
  const topOf = k => (k + 1) * mod;
  for (let k = -16; k < nC + 1; k++) {
    const off = ((k + 16) % 2) * (brickW / 2); const xEnd = k < nC ? x1 : -0.02;
    let minX = 1e9, maxX = -1e9;
    for (let x = x0 - off; x < xEnd; x += brickW) { const lo = Math.max(x, x0), hi = Math.min(x + brickW, xEnd); if (hi - lo < 0.06) continue;
      minX = Math.min(minX, lo); maxX = Math.max(maxX, hi);
      const b = new THREE.Mesh(brickGeo, mats[Math.floor(R() * mats.length)]); b.castShadow = b.receiveShadow = true;
      b.scale.x = (hi - lo - J) / (brickW - J); b.position.set((lo + hi) / 2 + (R() - 0.5) * 0.002, k * mod + J + (mod - J) / 2 + (R() - 0.5) * 0.0015, (R() - 0.5) * 0.003); b.rotation.y = (R() - 0.5) * 0.006; root.add(b);
      if (R() < 0.2) { const sq = blob(0.007 + R() * 0.005, mortarM, Math.floor(R() * 99), 0.4, 2); sq.scale.set(2.2, 0.45, 0.7); sq.position.set(lo + R() * (hi - lo), k * mod + J / 2, brickD / 2 - 0.001); root.add(sq); } }
    const len = maxX - minX - J; const core = new THREE.Mesh(new THREE.BoxGeometry(len, mod - 0.002, brickD - 0.009), mortarM); core.castShadow = core.receiveShadow = true; core.position.set((minX + maxX - J) / 2, k * mod + mod / 2, 0); root.add(core);
  }
  // fresh mortar bed with trowel furrow on course 10 (right of the laid bricks)
  const bed = new THREE.PlaneGeometry(0.62, brickD + 0.03, 180, 40); bed.rotateX(-Math.PI / 2); const p = bed.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); const u = (x + 0.31) / 0.62; const edge = Math.max(0, 1 - Math.pow(Math.abs(z) / ((brickD + 0.03) / 2), 6));
    const thick = 0.022 * edge * (1 - Math.pow(u, 8)) * (0.85 + 0.15 * Math.sin(x * 60 + z * 40)) - 0.012 * Math.exp(-Math.pow(z / 0.018, 2)) * edge + 0.004 * Math.sin(x * 140) * edge; p.setY(i, Math.max(0, thick)); }
  bed.computeVertexNormals(); const bedM = texMat(mortarMaps([176, 168, 152], [3, 1]), { roughness: 0.75, color: '#ddd8cc' }, 1.5);
  const bedMesh = new THREE.Mesh(bed, bedM); bedMesh.position.set(0.29, topOf(nC - 1) + 0.0, 0); bedMesh.castShadow = bedMesh.receiveShadow = true; root.add(bedMesh);
  // trowel in gloved hand, spreading
  const tr = trowel(); const hand = glove('#8a6a4a', '#6b4f36', '#3b4b63', [-0.35, 0.7, -0.6]); 
  const tg = new THREE.Group(); tg.add(tr); tg.add(hand); hand.position.set(-0.085, 0.07, 0.0);
  tg.position.set(0.17, topOf(nC - 1) + 0.03, 0.012); tg.rotation.set(-0.1, Math.PI + 0.3, 0.12); root.add(tg);
  // spirit level lying on the laid part
  const lv = spiritLevel(0.6); lv.position.set(-0.36, topOf(nC) + 0.028, 0.01); lv.rotation.y = 0.04; root.add(lv);
  // plumb bob on a string at the corner
  const pivot = new THREE.Group(); pivot.position.set(-0.2, 2.5, 0.13); root.add(pivot);
  const pb = plumbBob(); pb.position.set(0, -2.07, 0); pivot.add(pb); pivot.add(rod([0, -2.044, 0], [0, 0, 0], 0.0008, M({ color: '#f2eee2', roughness: 1 }), 6));
  // mason's line along the next course, between two line blocks
  const lineY = (nC + 1) * mod + 0.002, lineZ = brickD / 2 + 0.004;
  root.add(rod([-1.15, lineY, lineZ], [1.35, lineY, lineZ], 0.0009, M({ color: '#ffd23a', roughness: 0.6, emissive: '#4a3a00', emissiveIntensity: 0.3 }), 6));
  for (const x of [-1.15, 1.35]) root.add(at(box(0.05, 0.04, 0.03, texMat(woodMaps([190, 140, 85], [1, 1], 6)), 0.005), x, lineY, lineZ + 0.012));
  // brick held by a gloved hand (for the 'set' action) + mortar squeezing out under it
  const brickHand = new THREE.Group(); const hb = new THREE.Mesh(brickGeo, mats[3]); hb.castShadow = hb.receiveShadow = true; brickHand.add(hb);
  const bh = glove('#8a6a4a', '#6b4f36', '#3b4b63', [-0.3, 0.75, 0.55]); bh.position.set(0.0, 0.05, 0.03); brickHand.add(bh); root.add(brickHand);
  const setX = 0.125, setY = nC * mod + J + (mod - J) / 2;
  const squeeze = []; for (let i = 0; i < 7; i++) { const sq = blob(0.012, bedM, 40 + i, 0.35, 2); sq.position.set(setX - 0.12 + i * 0.04, nC * mod + 0.006, brickD / 2 + 0.004); root.add(sq); squeeze.push(sq); }
  // behind: plank with mortar tub + brick stack (out of focus)
  const plank = box(2.6, 0.04, 0.3, texMat(woodMaps([200, 160, 110], [4, 1], 2, true)), 0.005); plank.position.set(0.2, 0.62, -0.45); root.add(plank);
  const tub = new THREE.Group(); tub.add(box(0.6, 0.22, 0.4, M({ color: '#26292d', roughness: 0.55 }), 0.03)); const ms = box(0.54, 0.02, 0.34, texMat(mortarMaps([170, 162, 148], [2, 2]), { roughness: 0.8 }, 2), 0.01); ms.position.y = 0.1; tub.add(ms);
  tub.position.set(0.75, 0.75, -0.48); root.add(shadowed(tub));
  for (let i = 0; i < 12; i++) { const b = new THREE.Mesh(brickGeo, mats[i % 10]); b.castShadow = b.receiveShadow = true; b.position.set(-0.4 + (i % 3) * 0.3, 0.675 + Math.floor(i / 3) * 0.066, -0.45); root.add(b); }
  for (const x of [-1.0, 1.1]) root.add(at(cyl(0.05, 0.05, 3.2, texMat(woodMaps([175, 130, 80], [1, 4], 5, true))), x, 1.0, -0.65));
  background(root, R, { gy: -1.25, ground: '#6f7d4a' });
  return { root, cam: { pos: [0.5, 1.12, 1.08], look: [0.0, 0.6, 0.0], fov: 50 }, focusAt: [0.12, 0.7, 0.02], aperture: 0.06, maxblur: 0.03,
    sun: ['#ffd2a0', 3.4, [-1.5, 2.6, 1.6]], shadow: 1.6, hemi: ['#ffe8cc', '#6d5a46', 0.8], env: 0.6, bg: ['#f3caa0', '#cfa27c'], ao: [0.06, 2.0],
    h: { tg, brickHand, squeeze, pivot, setX, setY, topY: topOf(nC - 1) },
    title: 'MURIVO 1975', sub: 'tehla po tehle, malta lyžicou', acc: '#ffb347',
    labels: [{ text: 'murárska lyžica', pos: [0.1, 0.71, 0.03], dx: 160, dy: -250 }, { text: 'čerstvá malta', pos: [0.05, 0.665, 0.06], dx: 60, dy: 260 }, { text: 'vodováha', pos: [-0.3, 0.745, 0.03], dx: -60, dy: -200 }, { text: 'olovnica', pos: [-0.2, 0.42, 0.16], dx: -150, dy: 160 }],
    update() {} };
}

// ---------- 2: foundation slab pour (today) ----------------------------------------------------------
export function detailFoundation() {
  const root = new THREE.Group(); const R = rng(23);
  const gravel = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), texMat(concreteMaps([128, 120, 108], [6, 6]), { roughness: 1 }, 3)); gravel.rotation.x = -Math.PI / 2; gravel.receiveShadow = true; root.add(gravel);
  const xps = beadMaps([1, 1], '#9fc9e6'); const xpsM = texMat(xps, { roughness: 0.8, color: '#ffffff' }, 0.8);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 6; j++) { const b = box(1.2, 0.1, 0.6, xpsM, 0.004); b.position.set(-1.8 + i * 1.205 + (j % 2) * 0.3, 0.05, -1.9 + j * 0.605); root.add(b); }
  const H = 0.35; const fx = 1.25, fz = 1.25; // formwork inner faces
  const woodM = texMat(woodMaps([205, 170, 120], [3, 1], 8, true), { roughness: 0.9 }, 1.2);
  for (const [len, x, z, ry] of [[3.6, fx + 0.0125, -0.55, Math.PI / 2], [3.6, -0.55, fz + 0.0125, 0]]) for (let k = 0; k < 2; k++) { const b = box(len, 0.18, 0.025, woodM, 0.003); b.position.set(x, 0.1 + 0.09 + k * 0.182, z); b.rotation.y = ry; root.add(b); }
  for (let i = 0; i < 5; i++) { const s = box(0.05, 0.6, 0.05, woodM, 0.004); s.position.set(fx + 0.05, 0.25, -1.9 + i * 0.8); root.add(s); const s2 = s.clone(); s2.position.set(-1.9 + i * 0.8, 0.25, fz + 0.05); root.add(s2);
    root.add(at(box(0.04, 0.5, 0.04, woodM, 0.004), fx + 0.25, 0.18, -1.9 + i * 0.8)); }
  // rebar mesh, two layers, on plastic spacers
  const rebarM = M({ color: '#5d4a3e', metalness: 0.7, roughness: 0.55, bumpMap: concreteMaps([120, 120, 120], [1, 30], false).bump, bumpScale: 2 });
  const sp = 0.15; const rebar = [];
  for (const y of [0.15, 0.29]) for (let a = -2.0; a <= fx - 0.05; a += sp) { rebar.push(rod([a, y, -2.2], [a, y, fz - 0.05], 0.006, rebarM, 8)); rebar.push(rod([-2.2, y + 0.012, a], [fx - 0.05, y + 0.012, a], 0.006, rebarM, 8)); }
  rebar.forEach(r => root.add(r));
  const spM = M({ color: '#4b4f55', roughness: 0.6 });
  for (let a = -1.8; a < fx; a += 0.45) for (let b = -1.8; b < fz; b += 0.45) { const s = new THREE.Group(); s.add(at(cyl(0.012, 0.025, 0.045, spM, 8), 0, 0.12, 0)); s.add(at(cyl(0.03, 0.03, 0.006, spM, 12), 0, 0.103, 0)); root.add(shadowed(s)); s.position.set(a, 0, b); }
  for (let a = -1.6; a < fx; a += 0.6) for (let b = -1.6; b < fz; b += 0.6) { const c = new THREE.Group(); for (const s of [-1, 1]) c.add(rod([s * 0.08, 0.16, 0], [s * 0.04, 0.29, 0], 0.005, rebarM, 6)); c.position.set(a + 0.07, 0, b + 0.07); root.add(c); }
  // poured concrete heightfield: full height on the left, front flowing to the right
  const geo = new THREE.PlaneGeometry(fx + 2.3, fz + 2.3, 260, 260); geo.rotateX(-Math.PI / 2); geo.translate((fx - 2.3) / 2, 0, (fz - 2.3) / 2); const p = geo.attributes.position;
  const X0 = new Float32Array(p.count), Z0 = new Float32Array(p.count); for (let i = 0; i < p.count; i++) { X0[i] = p.getX(i); Z0[i] = p.getZ(i); }
  const setFront = (off = 0, heap = 1) => { const front = z => -0.05 + off + 0.12 * Math.sin(z * 2.7 + 1) + 0.05 * Math.sin(z * 7.3);
    for (let i = 0; i < p.count; i++) { const x = X0[i], z = Z0[i]; const d = x - front(z); const s = 1 / (1 + Math.exp(d / 0.07));
      let y = 0.06 + (H - 0.06) * s - 0.003 + 0.004 * Math.sin(x * 23 + z * 17) * s;
      const hx = 0.32, hz = 0.18; const hd = Math.hypot(x - hx, z - hz); y = Math.max(y, 0.06 + 0.2 * heap * Math.exp(-Math.pow(hd / 0.32, 2)) * (0.95 + 0.05 * Math.sin(x * 19 + z * 13)));
      p.setY(i, y); }
    p.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere(); };
  setFront(0, 1);
  const wet = new THREE.MeshPhysicalMaterial({ color: '#7e7c77', roughness: 0.4, clearcoat: 0.65, clearcoatRoughness: 0.18, bumpMap: concreteMaps([140, 140, 140], [8, 8], false).bump, bumpScale: 0.3, map: concreteMaps([150, 148, 142], [3, 3], false).map });
  const conc = new THREE.Mesh(geo, wet); conc.receiveShadow = true; conc.castShadow = true; root.add(conc);
  // pump hose + concrete stream
  const rubber = M({ color: '#1c1d1f', roughness: 0.55 });
  root.add(tube([[-1.6, 3.4, -1.6], [-0.6, 2.4, -0.9], [0.15, 1.5, -0.1], [0.3, 0.95, 0.15], [0.32, 0.7, 0.18]], 0.065, rubber));
  for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.066, 0.005, 6, 24), M({ color: '#2a2b2e', roughness: 0.5 })); }
  const coup = cyl(0.08, 0.08, 0.06, steel(0.4), 24); coup.position.set(0.32, 0.69, 0.18); root.add(coup);
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 0.28, 24, 12), wet); const sp2 = stream.geometry.attributes.position;
  for (let i = 0; i < sp2.count; i++) { const y = sp2.getY(i); sp2.setX(i, sp2.getX(i) * (1 + 0.15 * Math.sin(y * 40 + sp2.getZ(i) * 30))); } stream.geometry.computeVertexNormals();
  stream.position.set(0.32, 0.52, 0.18); root.add(stream);
  // vibrator poker + its hose, held by a gloved hand
  const pk = cyl(0.024, 0.024, 0.42, steel(0.3), 20); pk.position.set(-0.55, 0.4, 0.45); pk.rotation.set(0.0, 0, 0.35); root.add(pk);
  const rings = []; for (let i = 1; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.004, 6, 48), wet); r.rotation.x = Math.PI / 2; r.position.set(-0.53, H + 0.0, 0.45); r.scale.setScalar(i); root.add(r); rings.push(r); }
  root.add(tube([[-0.63, 0.6, 0.45], [-0.75, 0.9, 0.6], [-0.7, 1.2, 0.85], [-0.4, 1.35, 1.25], [0.2, 1.3, 1.9]], 0.022, rubber));
  const gh = glove('#ff8a1e', '#2a2d31', '#3d4b5c', [0.3, 0.5, 0.8]); gh.position.set(-0.71, 1.17, 0.83); gh.rotation.set(0, 0.6, 1.1); root.add(gh);
  return { root, cam: { pos: [2.5, 2.1, 2.55], look: [0.1, 0.1, 0.25], fov: 44 }, focusAt: [0.3, 0.3, 0.3], aperture: 0.01, maxblur: 0.01,
    sun: ['#fff4e6', 3.4, [-2, 5, 3]], shadow: 3.0, nb: 0.03, hemi: ['#dceaff', '#7d7466', 0.9], env: 0.7, bg: ['#bfe1fb', '#e8f4fc'], ao: [0.15, 2.0],
    h: { setFront, rings, stream },
    title: 'ZÁKLADOVÁ DOSKA', sub: 'dnes: doska na izolácii XPS', acc: '#5fd3ff',
    note: 'v roku 1975: pásy kopané ručne, betón z miešačky',
    labels: [{ text: 'hadica čerpadla', pos: [0.2, 1.3, -0.05], dx: 120, dy: -90 }, { text: 'čerstvý betón', pos: [-0.7, 0.35, -0.1], dx: 120, dy: 130 }, { text: 'ponorný vibrátor', pos: [-0.6, 0.48, 0.45], dx: -150, dy: 140 },
      { text: 'výstuž (kari sieť)', pos: [0.8, 0.3, 0.75], dx: -150, dy: 160 }, { text: 'XPS izolácia', pos: [fx + 0.3, 0.1, 1.0], dx: -60, dy: 150 }, { text: 'debnenie', pos: [-0.5, 0.3, fz + 0.03], dx: -60, dy: 260 }],
    update() {} };
}

// ---------- 3: tool table ---------------------------------------------------------------------------
export function detailTools() {
  const root = new THREE.Group(); const R = rng(31);
  const table = box(1.5, 0.05, 2.3, texMat(woodMaps([186, 140, 92], [2, 2], 14), { roughness: 0.7 }, 0.8), 0.01); table.position.set(0, -0.025, 0.3); root.add(table);
  const left = box(0.72, 0.006, 2.1, texMat(woodMaps([214, 178, 128], [1, 2], 15, true), { roughness: 0.85 }, 1.2), 0.002); left.position.set(-0.37, 0.003, 0.25); root.add(left);
  const matTex = document.createElement('canvas'); matTex.width = matTex.height = 512; const cx = matTex.getContext('2d'); cx.fillStyle = '#2d3238'; cx.fillRect(0, 0, 512, 512); cx.strokeStyle = 'rgba(140,200,230,.22)'; cx.lineWidth = 1; for (let i = 0; i <= 512; i += 21) { cx.beginPath(); cx.moveTo(i, 0); cx.lineTo(i, 512); cx.stroke(); cx.beginPath(); cx.moveTo(0, i); cx.lineTo(512, i); cx.stroke(); }
  const mt = new THREE.CanvasTexture(matTex); mt.colorSpace = THREE.SRGBColorSpace; mt.wrapS = mt.wrapT = THREE.RepeatWrapping; mt.repeat.set(1, 2.2);
  const right = box(0.72, 0.006, 2.1, M({ map: mt, roughness: 0.75 }), 0.002); right.position.set(0.37, 0.003, 0.25); root.add(right);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 3), M({ color: '#3a3f46', roughness: 0.9 })); wall.position.set(0, 1.2, -0.95); wall.receiveShadow = true; root.add(wall);
  const Y = 0.006;
  // 1975
  const tr = trowel(); tr.position.set(-0.26, Y + 0.002, -0.3); tr.rotation.y = 0.6; root.add(tr);
  const lv = spiritLevel(0.6); lv.rotation.set(Math.PI / 2, 0, Math.PI / 2); lv.position.set(-0.47, Y + 0.014, 0.05); root.add(lv);
  const pb = plumbBob(); pb.scale.setScalar(1.5); pb.rotation.z = Math.PI / 2; pb.position.set(-0.2, Y + 0.033, -0.12); root.add(pb);
  root.add(tube([[-0.25, Y + 0.002, -0.15], [-0.32, Y + 0.002, -0.08], [-0.25, Y + 0.002, 0.0], [-0.33, Y + 0.002, 0.08]], 0.0012, M({ color: '#f2eee2', roughness: 1 }), 30));
  const lr = lineReel(); lr.position.set(-0.43, Y, 0.12); lr.rotation.y = 0.3; root.add(lr);
  const hm = hammer(); hm.position.set(-0.32, Y + 0.017, 0.38); hm.rotation.z = -0.4; root.add(hm);
  const fr = foldingRule(5, 0.12); fr.position.set(-0.6, Y, 0.62); root.add(fr);
  const bk = bucket(true); bk.position.set(-0.42, Y, -0.62); bk.scale.setScalar(0.85); root.add(bk);
  // 2025
  const ll = laserLevel(); ll.position.set(0.42, Y, -0.6); root.add(ll);
  const green = M({ color: '#4dff6a', emissive: '#3dff5a', emissiveIntensity: 6, toneMapped: false });
  const lines = [at(new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.001, 1.35), green), 0.42, Y + 0.0015, 0.1), at(new THREE.Mesh(new THREE.BoxGeometry(6, 0.004, 0.001), green), 0, 0.32, -0.948), at(new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.32, 0.001), green), 0.42, 0.16, -0.948)];
  lines.forEach(l => root.add(l));
  const dr = drill(); dr.scale.setScalar(0.8); dr.rotation.x = -Math.PI / 2; dr.position.set(0.28, Y + 0.03, -0.15); dr.rotation.z = 0.3; root.add(dr);
  const ng = nailGun(); ng.scale.setScalar(0.8); ng.rotation.x = Math.PI / 2; ng.position.set(0.3, Y + 0.03, 0.28); ng.rotation.z = 0.35; root.add(ng);
  const dm = distanceMeter(); dm.position.set(0.22, Y + 0.013, 0.62); dm.rotation.y = 0.4; root.add(dm);
  const red = M({ color: '#ff3030', emissive: '#ff2020', emissiveIntensity: 4, toneMapped: false });
  return { root, cam: { pos: [0, 2.05, 1.25], look: [0, 0.0, -0.08], fov: 46 }, focusAt: [0, 0.02, 0.0], aperture: 0.004, maxblur: 0.006, bloom: true,
    sun: ['#fff2e0', 2.2, [-1.2, 2.5, 1.2]], shadow: 1.2, hemi: ['#f0f0ff', '#5a5048', 0.6], env: 0.6, bg: ['#2b3036', '#1d2126'], ao: [0.05, 1.8],
    h: { lines }, title: '', sub: '', heads: [['1975', '#ffb347', 270], ['2025', '#5fd3ff', 810]],
    labels: [{ text: 'lyžica', pos: [-0.18, 0.01, -0.3], dx: 60, dy: -120 }, { text: 'vodováha', pos: [-0.47, 0.03, -0.1], dx: 40, dy: -70 }, { text: 'olovnica', pos: [-0.2, 0.02, -0.15], dx: 40, dy: 70 },
      { text: 'šnúra', pos: [-0.43, 0.05, 0.15], dx: 70, dy: 60 }, { text: 'kladivo', pos: [-0.3, 0.03, 0.4], dx: 40, dy: 90 }, { text: 'skladací meter', pos: [-0.45, 0.01, 0.72], dx: 60, dy: 110 },
      { text: 'krížový laser', pos: [0.42, 0.33, -0.6], dx: -220, dy: 60 }, { text: 'aku vŕtačka', pos: [0.3, 0.06, -0.1], dx: 60, dy: 80 }, { text: 'klincovačka', pos: [0.3, 0.06, 0.28], dx: 40, dy: 120 }, { text: 'laserový diaľkomer', pos: [0.22, 0.03, 0.62], dx: 20, dy: 120 }],
    update() {} };
}

// ---------- 4: prefab panel cross-section being lowered ----------------------------------------------
export function detailPanel() {
  const root = new THREE.Group(); const R = rng(41);
  const slab = box(4, 0.25, 3, texMat(concreteMaps([170, 170, 166], [3, 3]), { roughness: 0.85 }, 1.2), 0.01); slab.position.set(-1.3, -0.125, -0.8); root.add(slab);
  const xpsE = box(0.1, 0.25, 3, texMat(beadMaps([2, 2], '#9fc9e6'), { roughness: 0.8 }, 0.8), 0.004); xpsE.position.set(0.75, -0.125, -0.8); root.add(xpsE);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), texMat(concreteMaps([150, 140, 125], [12, 12]), { roughness: 1 }, 3)); ground.rotation.x = -Math.PI / 2; ground.position.y = -0.25; ground.receiveShadow = true; root.add(ground);
  const timber = texMat(woodMaps([214, 180, 125], [1, 3], 17), { roughness: 0.75 }, 0.8);
  const sill = box(0.16, 0.06, 3, timber, 0.004); sill.position.set(0.16, 0.03 + 0.004, -0.8); root.add(sill);
  root.add(at(box(0.18, 0.004, 3, M({ color: '#1b1c1e', roughness: 0.6 }), 0.001), 0.16, 0.002, -0.8));
  for (const z of [-1.6, 0.0]) { root.add(at(cyl(0.008, 0.008, 0.1, steel(0.3), 12), 0.16, 0.08, z)); const n = cyl(0.016, 0.016, 0.012, steel(0.3), 6); n.position.set(0.16, 0.07, z); root.add(n); }
  // panel: inner face x=0 ... outer x=0.4025, z from -1.6 to 0.6, bottom y0
  const y0 = 0.16, Hh = 2.5, z0 = -1.6, z1 = 0.6, L = z1 - z0, zc = (z0 + z1) / 2;
  const lift = new THREE.Group(); root.add(lift); const P = new THREE.Group(); lift.add(P); const HL = {}; const reg = (k, m) => { (HL[k] = HL[k] || []).push(m); return m; };
  const layer = (x0, th, m, inset = 0, key = null) => { const b = box(th, Hh, L - inset, m.clone(), 0.0015, 1); if (key) reg(key, b); b.geometry = new THREE.BoxGeometry(th, Hh, L - inset); b.position.set(x0 + th / 2, y0 + Hh / 2, zc - inset / 2); b.castShadow = b.receiveShadow = true; P.add(b); return b; };
  const gyp = M({ color: '#e9e7e2', roughness: 0.9 }); const osbM = texMat(flakeMaps([2, 6]), { roughness: 0.8 }, 0.6);
  let x = 0; layer(x, 0.0125, gyp, 0, 'gyp'); x += 0.0125;
  const instX = x; x += 0.05;                     // installation gap with battens
  for (let y = y0 + 0.05; y < y0 + Hh; y += 0.4) { const b = box(0.05, 0.05, L, timber.clone(), 0.002); b.position.set(instX + 0.025, y, zc); P.add(b); reg('inst', b); }
  layer(x, 0.015, osbM, 0, 'osb2'); x += 0.015;
  const studX = x; layer(x, 0.16, texMat(woolMaps([2, 6]), { roughness: 1 }, 0.4), 0.0, 'wool'); x += 0.16;
  for (const yy of [y0 + 0.03, y0 + Hh - 0.03]) { const b = box(0.16, 0.06, L + 0.002, timber.clone(), 0.002); b.position.set(studX + 0.08, yy, zc); P.add(b); reg('wool', b); }
  for (let z = z1 - 0.15; z > z0; z -= 0.625) { const b = box(0.162, Hh - 0.12, 0.06, timber, 0.002); b.position.set(studX + 0.08, y0 + Hh / 2, z); P.add(b); }
  layer(x, 0.015, osbM, 0, 'osb1'); x += 0.015;
  layer(x, 0.14, texMat(beadMaps([3, 8], '#a3a8ad'), { roughness: 0.85 }, 0.8), 0, 'eps'); x += 0.14;
  layer(x, 0.01, M({ color: '#fbfaf6', roughness: 0.7, bumpMap: mortarMaps([200, 200, 200], [4, 8]).bump, bumpScale: 0.5 }), 0, 'render'); x += 0.01;
  P.position.set(0, 0, 0); P.traverse(c => { if (c.isMesh) c.castShadow = c.receiveShadow = true; });
  // lifting loops + slings + hook
  const strapM = M({ color: '#ff8a1e', roughness: 0.8 }); const top = y0 + Hh; const hook = [0.2, 3.4, -0.2];
  for (const z of [-0.6, 0.25]) { lift.add(tube([[0.2, top, z], [0.2, top + 0.08, z], hook], 0.012, strapM, 20)); lift.add(at(box(0.06, 0.03, 0.05, steel(0.3), 0.005), 0.2, top + 0.01, z)); }
  const hk = new THREE.Group(); hk.add(at(box(0.18, 0.28, 0.1, M({ color: '#f2c41b', roughness: 0.4 }), 0.03), 0, 0.2, 0)); const h = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.018, 10, 24, Math.PI * 1.5), steel(0.35)); h.rotation.z = Math.PI * 0.75; hk.add(h);
  hk.add(at(cyl(0.012, 0.012, 3, M({ color: '#2a2a2a', metalness: 0.6, roughness: 0.4 }), 8), 0, 1.8, 0)); hk.position.set(...hook); lift.add(shadowed(hk));
  // gloved hand + sleeve guiding the panel edge
  const gl = glove('#5c6168', '#ff7a1a', '#ff7a1a', [0.55, -0.55, 0.65]); gl.position.set(0.45, 1.75, 0.5); gl.rotation.set(0, 0, 0); lift.add(gl);
  background(root, R, { gy: -0.25, ground: '#9aa86a', far: true });
  const lx = (a, b) => (a + b) / 2;
  const lab = [['sadrokartón', 0.006], ['inštalačná medzera', instX + 0.025], ['OSB doska', studX - 0.007], ['rám + minerálna vata', studX + 0.08], ['OSB doska', studX + 0.167], ['polystyrén EPS', studX + 0.245], ['omietka', 0.3975]];
  const labels = lab.map(([t, xx], i) => ({ text: t, pos: [xx, 0.95, z1 + 0.001], dx: (i < 3 ? -1 : 1) * 1, dy: 0, stack: i }));
  return { root, cam: { pos: [0.9, 1.1, 3.6], look: [0.2, 1.8, 0.3], fov: 66 }, focusAt: [0.2, 1.0, 0.6], aperture: 0.012, maxblur: 0.02,
    sun: ['#fff4e6', 3.4, [2.5, 5, 3]], shadow: 3.5, hemi: ['#dceaff', '#7d7466', 0.9], env: 0.6, bg: ['#a9d4f5', '#e6f2fb'], ao: [0.08, 1.8],
    h: { lift, HL, order: ['render', 'eps', 'osb1', 'wool', 'osb2', 'inst', 'gyp'], gl },
    title: 'PANEL V REZE', sub: '', acc: '#5fd3ff', labels, stackLabels: true,
    update() {} };
}
export const DETAILS = { detail_brick: detailBrick, detail_foundation: detailFoundation, detail_tools: detailTools, detail_panel: detailPanel };

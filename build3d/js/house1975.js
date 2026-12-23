import * as THREE from 'three';
import { mat, rbox, rboxGeo, cyl, beam, rod, rng, shadowed, at, blob, ease } from './util.js';
import { worker, wheelbarrow, mixer, pile, pallet, ladder, fence, truss, truck, WOOD, WOOD_DARK } from './props.js';
import { diorama, treesAround } from './env.js';

const BL = 0.46, BH = 0.2, D = 0.3, JOINT = 0.035; // brick module (with joint), wall thickness
const HW = 3.2, HL = 4.0, FLOOR = 0.16;           // half width (x), half length (z)

// Collect bricks + mortar for walls. wall: {axis:'x'|'z', fixed, from, to, courses(k)->[from,to] extent, built(k, s)->bool, openings:[{a,b,k0,k1}]}
function buildWalls(walls, seed) {
  const R = rng(seed); const bricks = [], mortar = [];
  for (const w of walls) {
    for (let k = 0; k < w.n; k++) {
      let [a0, a1] = w.ext(k); if (a1 - a0 < 0.1) continue;
      // allowed intervals
      let iv = [[a0, a1]];
      for (const o of w.openings || []) if (k >= o.k0 && k < o.k1) iv = iv.flatMap(([p, q]) => { const r = []; if (o.a > p) r.push([p, Math.min(q, o.a)]); if (o.b < q) r.push([Math.max(p, o.b), q]); return r.filter(([p, q]) => q - p > 0.05); });
      const off = (k % 2) * BL / 2 + (w.shift || 0);
      for (const [p, q] of iv) {
        let built = [];
        for (let s = a0 - off - BL * 2; s < q; s += BL) {
          const lo = Math.max(s, p), hi = Math.min(s + BL, q); if (hi - lo < 0.09) continue;
          const c = (lo + hi) / 2; if (!w.built(k, c)) continue;
          built.push([lo, hi]); bricks.push({ w, k, lo, hi });
        }
        // mortar core: merge contiguous built pieces
        let cur = null; for (const [lo, hi] of built) { if (cur && Math.abs(lo - cur[1]) < 1e-3) cur[1] = hi; else { if (cur) mortar.push({ w, k, lo: cur[0], hi: cur[1] }); cur = [lo, hi]; } }
        if (cur) mortar.push({ w, k, lo: cur[0], hi: cur[1] });
      }
    }
  }
  const g = new THREE.Group();
  const geo = rboxGeo(BL - JOINT, BH - JOINT, D - 0.02, 0.028, 2);
  const im = new THREE.InstancedMesh(geo, mat('#ffffff', 0.88), bricks.length); const M = new THREE.Matrix4(), C = new THREE.Color(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), Sc = new THREE.Vector3();
  const base = ['#b4532e', '#a84b2a', '#bf5f35', '#9e4426', '#c46a3e'];
  bricks.forEach((b, i) => {
    const len = b.hi - b.lo - JOINT; const c = (b.lo + b.hi) / 2; const y = FLOOR + b.k * BH + BH / 2;
    const jitter = (R() - 0.5) * 0.012;
    if (b.w.axis === 'x') { V.set(c, y, b.w.fixed + jitter); Q.identity(); } else { V.set(b.w.fixed + jitter, y, c); Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2); }
    Sc.set(len / (BL - JOINT), 1, 1); M.compose(V, Q, Sc); im.setMatrixAt(i, M);
    C.set(base[Math.floor(R() * base.length)]).offsetHSL((R() - 0.5) * 0.015, (R() - 0.5) * 0.08, (R() - 0.5) * 0.06); im.setColorAt(i, C);
  });
  im.castShadow = im.receiveShadow = true; g.add(im);
  const box = new THREE.BoxGeometry(1, 1, 1);
  const mm = new THREE.InstancedMesh(box, mat('#cfc6b4', 1.0), mortar.length);
  mortar.forEach((m, i) => { const c = (m.lo + m.hi) / 2, L = m.hi - m.lo - 0.012, y = FLOOR + m.k * BH + BH / 2;
    if (m.w.axis === 'x') { V.set(c, y, m.w.fixed); Sc.set(L, BH, D - 0.07); } else { V.set(m.w.fixed, y, c); Sc.set(D - 0.07, BH, L); }
    M.compose(V, Q.identity(), Sc); mm.setMatrixAt(i, M); });
  mm.castShadow = mm.receiveShadow = true; g.add(mm);
  g.userData.count = bricks.length;
  return g;
}

export function build1975() {
  const root = new THREE.Group(); const R = rng(75);
  root.add(diorama({ size: 24, seed: 3, areas: [
    { type: 'dirt', x0: -9.0, z0: -6.0, x1: 7.4, z1: 7.9, soft: 1.4 },
    { type: 'gravel', x0: -1.0, z0: 8.2, x1: 1.0, z1: 12, soft: 0.2 } ] }));
  // concrete floor slab
  const slab = rbox(2 * HW + 0.3, 0.32, 2 * HL + 0.3, mat('#a9a49b', 0.95), 0.05); slab.position.y = 0; root.add(slab);
  const nFull = 14; const TOP = FLOOR + nFull * BH; // 2.96
  const rackFront = (k, s) => k < Math.round(Math.max(4, Math.min(10, 10.5 - (s + 1.6) * 1.6)));
  const walls = [
    // side walls along z (full height), alternate corner overlap
    { axis: 'z', fixed: -HW + D / 2, n: nFull, ext: k => k % 2 ? [-HL + D, HL - D] : [-HL, HL], built: () => true,
      openings: [{ a: -2.0, b: -0.6, k0: 4, k1: 11 }, { a: 1.2, b: 2.6, k0: 4, k1: 11 }] },
    { axis: 'z', fixed: HW - D / 2, n: nFull, ext: k => k % 2 ? [-HL + D, HL - D] : [-HL, HL], built: () => true,
      openings: [{ a: -0.4, b: 1.0, k0: 4, k1: 11 }] },
    // back wall + brick gable
    { axis: 'x', fixed: -HL + D / 2, n: nFull + 11, ext: k => { if (k < nFull) return k % 2 ? [-HW, HW] : [-HW + D, HW - D]; const f = 1 - (k - nFull + 1) / 12.2; return [-HW * f, HW * f]; }, built: () => true },
    // front wall, racked back (being built)
    { axis: 'x', fixed: HL - D / 2, n: nFull, ext: k => k % 2 ? [-HW, HW] : [-HW + D, HW - D], built: rackFront,
      openings: [{ a: -0.55, b: 0.45, k0: 0, k1: 11 }, { a: -2.5, b: -1.4, k0: 4, k1: 11 }, { a: 1.3, b: 2.4, k0: 4, k1: 11 }] },
  ];
  // interior partition (being built) with a doorway
  walls.push({ axis: 'z', fixed: 0.9, n: 9, ext: () => [-HL + D, 1.2], built: (k, s) => k < (s < -1.5 ? 9 : 6), openings: [{ a: -0.9, b: 0.0, k0: 0, k1: 11 }] });
  walls.push({ axis: 'x', fixed: -0.6, n: 5, ext: () => [-HW + D, 0.75], built: () => true, openings: [{ a: -1.6, b: -0.8, k0: 0, k1: 11 }] });
  root.add(buildWalls(walls, 7));
  // window frames in the side wall + door frame in front
  const frameM = mat('#f3efe6', 0.55);
  const winFrame = (w, h) => { const g = new THREE.Group(); for (const s of [-1, 1]) { g.add(at(rbox(0.07, h, 0.12, frameM, 0.02), s * (w / 2 - 0.035), h / 2, 0)); g.add(at(rbox(w, 0.07, 0.12, frameM, 0.02), 0, s > 0 ? h - 0.035 : 0.035, 0)); }
    g.add(at(rbox(0.05, h, 0.1, frameM, 0.02), 0, h / 2, 0)); const gl = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.1, h - 0.1), new THREE.MeshPhysicalMaterial({ color: '#9fc3d6', roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.45 })); gl.position.set(0, h / 2, 0); g.add(gl); return shadowed(g); };
  for (const z of [-1.3, 1.9]) { const f = winFrame(1.36, 1.36); f.position.set(-HW + D / 2, FLOOR + 4 * BH + 0.02, z); f.rotation.y = Math.PI / 2; root.add(f); }
  const door = winFrame(0.96, 2.1); door.position.set(-0.05, FLOOR, HL - D / 2); root.add(door);
  const wf = winFrame(1.06, 1.36); wf.position.set(-1.95, FLOOR + 4 * BH + 0.02, HL - D / 2); root.add(wf);
  // concrete lintel over side windows
  for (const z of [-1.3, 1.9]) root.add(at(rbox(D, 0.2, 1.9, mat('#bdb8ae', 0.9), 0.02), -HW + D / 2, FLOOR + 11 * BH + 0.1 - 0.2 + 0.2, z));
  // wall plates on top of side walls
  for (const s of [-1, 1]) root.add(at(rbox(0.22, 0.14, 2 * HL, WOOD_DARK(), 0.02), s * (HW - D / 2), TOP + 0.07, 0));
  // placed trusses with ridge + battens on the back part
  const zs = [-3.85, -3.0, -2.15, -1.3, -0.45]; const rise = 2.5;
  for (const z of zs) { const t = truss(2 * HW, rise); t.position.set(0, TOP + 0.2, z); t.rotation.y = 0; root.add(t); }
  root.add(beam([0, TOP + 0.2 + rise - 0.05, -4.1], [0, TOP + 0.2 + rise - 0.05, -0.3], 0.12, 0.14, WOOD_DARK()));
  for (const s of [-1, 1]) for (let i = 0; i < 7; i++) { const f = (i + 0.5) / 7; const x = s * (HW + 0.25) * (1 - f), y = TOP + 0.1 + (rise + 0.1) * f + 0.12;
    root.add(beam([x, y, -4.15], [x, y, -0.3 + (i % 3 === 0 ? 0 : -0.85 * ((i % 3)))], 0.07, 0.04, WOOD(), 0.01)); }
  // truss being lifted
  const lifting = truss(2 * HW, rise); root.add(lifting);
  // scaffolding (wooden poles + planks) along the front wall and the left wall
  const pole = mat('#b07e4c', 0.85), plank = mat('#d9ae73', 0.8);
  const scaf = new THREE.Group(); root.add(scaf);
  const fz1 = HL + 0.45, fz2 = HL + 1.35, lvl = 1.25;
  for (let x = -HW - 0.3; x <= HW + 0.4; x += 1.75) for (const z of [fz1, fz2]) { const p = cyl(0.06, 0.07, 3.6, pole, 8); p.position.set(x, 1.8, z); scaf.add(p); }
  for (const z of [fz1, fz2]) for (const y of [lvl - 0.05, lvl + 1.0]) scaf.add(rod([-HW - 0.45, y, z], [HW + 0.55, y, z], 0.045, pole, 8));
  for (let x = -HW - 0.3; x <= HW + 0.4; x += 1.75) scaf.add(rod([x, lvl - 0.02, fz1 - 0.15], [x, lvl - 0.02, fz2 + 0.15], 0.04, pole, 8));
  for (let i = 0; i < 4; i++) { const p = rbox(2 * HW + 0.9, 0.06, 0.22, plank, 0.02); p.position.set(0.05, lvl + 0.05, fz1 + 0.12 + i * 0.235); p.rotation.y = (R() - 0.5) * 0.01; scaf.add(p); }
  scaf.add(rod([-HW - 0.3, 0.1, fz2], [-HW + 1.45, lvl + 1.0, fz2], 0.04, pole, 8));
  scaf.add(rod([HW - 0.15, 0.1, fz2], [HW + 1.45 - 1.75, lvl + 1.0, fz2], 0.04, pole, 8));
  // left wall scaffold (higher, at the top for the roof work)
  const lx1 = -HW - 0.45, lx2 = -HW - 1.3, lvl2 = 2.45;
  for (let z = -HL + 0.2; z <= HL; z += 1.9) for (const x of [lx1, lx2]) { const p = cyl(0.06, 0.07, 4.2, pole, 8); p.position.set(x, 2.1, z); scaf.add(p); }
  for (const x of [lx1, lx2]) for (const y of [lvl2 - 0.05, lvl2 + 1.0, 1.2]) scaf.add(rod([x, y, -HL], [x, y, HL + 0.3], 0.045, pole, 8));
  for (let i = 0; i < 4; i++) { const p = rbox(0.22, 0.06, 2 * HL + 0.4, plank, 0.02); p.position.set(lx1 - 0.12 - i * 0.235, lvl2 + 0.05, 0.1); scaf.add(p); }
  for (let z = -HL + 0.2; z <= HL; z += 1.9) scaf.add(rod([lx1 + 0.15, lvl2 - 0.02, z], [lx2 - 0.15, lvl2 - 0.02, z], 0.04, pole, 8));
  scaf.add(rod([lx2, 0.1, -HL + 0.2], [lx2, lvl2 + 1.0, -HL + 2.1], 0.04, pole, 8));
  shadowed(scaf);
  const lad = ladder(2.0); lad.position.set(HW + 0.9, 0, fz2 + 0.35); lad.rotation.x = -0.3; lad.rotation.y = 0; root.add(shadowed(lad));
  // materials on the platform: mortar tubs + small brick stacks
  const tub = (x, y, z) => { const g = new THREE.Group(); g.add(rbox(0.6, 0.22, 0.4, mat('#4b4f55', 0.5, 0.4), 0.05)); const m = rbox(0.52, 0.05, 0.32, mat('#bdb6a6', 1), 0.02); m.position.y = 0.1; g.add(m); g.position.set(x, y, z); return shadowed(g); };
  root.add(tub(-1.0, lvl + 0.19, fz1 + 0.6)); root.add(tub(1.9, lvl + 0.19, fz1 + 0.6));
  const bgeo = rboxGeo(BL - JOINT, BH - JOINT, D - 0.02, 0.028, 2);
  for (const [bx, n] of [[0.4, 10], [-2.4, 8], [2.9, 6]]) for (let i = 0; i < n; i++) { const b = new THREE.Mesh(bgeo, mat('#b4532e', 0.88)); b.castShadow = b.receiveShadow = true; b.position.set(bx + (i % 2) * 0.45, lvl + 0.18 + Math.floor(i / 2) * 0.18, fz1 + 0.95); b.rotation.y = (R() - 0.5) * 0.15; root.add(b); }
  for (let i = 0; i < 12; i++) { const b = new THREE.Mesh(bgeo, mat('#b4532e', 0.88)); b.castShadow = b.receiveShadow = true; b.position.set(-1.8 + (i % 3) * 0.45, FLOOR + 0.1 + Math.floor(i / 3) * 0.18, 2.3); root.add(b); }
  root.add(tub(-0.4, FLOOR + 0.12, 2.6));
  // ground props
  const mx = mixer(); mx.position.set(-5.9, 0, 4.4); mx.rotation.y = 0.5; root.add(mx);
  root.add(at(pile(1.5, 1.0, '#d8b880', 4), -7.6, 0, 1.6));
  root.add(at(pile(0.9, 0.55, '#8d8a83', 9), -7.4, 0, 4.7));
  const wb = wheelbarrow('#9b958a', '#3f6e8c'); wb.position.set(-2.6, 0, 6.9); wb.rotation.y = -2.26; root.add(wb);
  const pals = []; for (const [x, z, ry] of [[4.9, 5.6, 0.1], [6.3, 5.4, -0.15], [5.4, 3.9, 0.05], [6.6, 2.2, 0.3]]) { const p = pallet('bricks', '#b4532e', Math.floor(x * 10)); p.position.set(x, 0, z); p.rotation.y = ry; root.add(p); pals.push(p); }
  const tk = truck('retro'); tk.position.set(-0.2, 0, 9.0); tk.rotation.y = -2.75; root.add(tk);
  for (const x of [-1.6, 0.1]) { const p = pallet('bricks', '#b4532e', 99 + x); p.position.set(x, 0.92, 0); p.scale.setScalar(0.9); tk.add(p); }
  // timber stack
  const ts = new THREE.Group(); for (let y = 0; y < 4; y++) for (let i = 0; i < 6 - y; i++) ts.add(at(rbox(0.16, 0.16, 3.4, i % 2 ? WOOD() : WOOD_DARK(), 0.03), i * 0.19 + y * 0.09, 0.1 + y * 0.17, 0));
  ts.position.set(4.8, 0, -3.5); ts.rotation.y = 0.1; root.add(shadowed(ts));
  // plot fence + trees
  for (const [a, b] of [[[-11, 0, 11], [-1.4, 0, 11]], [[1.4, 0, 11], [11, 0, 11]], [[-11, 0, -11], [-11, 0, 11]], [[11, 0, -11], [11, 0, 11]]]) root.add(shadowed(fence(a, b)));
  treesAround(root, [[-9.8, -9.2, 3.0], [-6.5, -9.8, 2.5], [9.2, -9.0, 3.2], [9.8, 8.8, 2.6], [-10, 8.0, 2.2, 'pine'], [6.2, -9.6, 2.4], [-1.5, -9.9, 2.8, 'pine'], [8.9, -1.8, 2.3]], 11, 0.01);
  // workers
  const W = []; const mk = (o, x, y, z, ry) => { const w = worker(o); w.position.set(x, y, z); w.rotation.y = ry; root.add(w); W.push(w); return w; };
  const blue = { shirt: '#3d68ad', pants: '#2f3e63', hat: '#ff8f2a' };
  const brickInHand = () => { const b = new THREE.Mesh(bgeo, mat('#b4532e', 0.88)); b.castShadow = true; b.scale.setScalar(0.85); return b; };
  const w1 = mk({ ...blue, skin: 0 }, -1.9, lvl + 0.08, fz1 + 0.5, Math.PI);        // bricklayer
  const w2 = mk({ ...blue, shirt: '#5a7fa8', skin: 2, hat: '#f4f1ea' }, 1.3, lvl + 0.08, fz1 + 0.45, Math.PI); // mortar spreader
  const w3 = mk({ ...blue, shirt: '#b9493a', skin: 1, hat: '#ffd23f' }, -2.6 + 0.64 * 1.5, 0, 6.9 - 0.77 * 1.5, -0.69); // wheelbarrow
  const w4 = mk({ ...blue, shirt: '#e2b23b', pants: '#4a4a4a', skin: 3 }, -6.6, 0, 2.9, -0.2); // shovel at mixer
  const w5 = mk({ ...blue, skin: 1, hat: '#e8463a' }, lx1 - 0.45, lvl2 + 0.08, 0.95, Math.PI / 2);     // truss helper left scaffold
  const w6 = mk({ ...blue, shirt: '#6b8f4e', skin: 0, hat: '#ffd23f' }, HW - 0.15, TOP + 0.14, 1.25, -Math.PI / 2 - 0.3); // on the right wall
  const hb = brickInHand(); hb.position.set(0, -0.48, 0.05); w1.userData.arms[1].add(hb);
  const shovel = new THREE.Group(); shovel.add(rod([0, 0, 0], [0, -1.1, 0], 0.025, WOOD())); const blade = rbox(0.22, 0.28, 0.03, mat('#6d7277', 0.4, 0.7), 0.02); blade.position.y = -1.2; shovel.add(blade); shovel.position.set(0, -0.42, 0.05); shovel.rotation.x = 0.5; w4.userData.arms[1].add(shadowed(shovel));
  const trowel = rbox(0.14, 0.02, 0.22, mat('#9aa0a6', 0.3, 0.8), 0.01); trowel.position.set(0, -0.5, 0.08); w2.userData.arms[1].add(trowel);
  const rope = new THREE.Group(); root.add(rope);
  return {
    root, bricks: 0, pals, workers: () => [w1, w2, w3, w4, w5, w6],
    update(t, o = {}) {
      const idle = o.mode === 'idle';
      for (const p of pals) p.traverse(c => { if (c.isInstancedMesh) c.visible = !idle; });
      for (const tk2 of [tk]) tk2.visible = !idle;
      if (idle) {
        const b = 0.02 * Math.sin(t * 1.3);
        w1.pose({ armL: [0.1, 0.1], armR: [0.1, -0.1], look: 0.25 + b, turn: 0.4 }); w2.pose({ armL: [-0.4, 0.6], armR: [-0.4, -0.6], crouch: 0.0, look: 0.2 });
        w3.pose({ armL: [-0.2, 0.5], armR: [-0.2, -0.5], look: 0.2 + b }); w4.pose({ armL: [0.05, 0.1], armR: [-0.3, -0.2], bend: 0.05, look: 0.3 });
        w5.pose({ armL: [0, 0.1], armR: [0, -0.1], look: 0.2 }); w6.pose({ armL: [-0.5, 0.7], armR: [-0.5, -0.7], look: 0.15 + b });
        lifting.position.set(0, TOP + 0.45, 0.85); lifting.rotation.set(-0.14, 0, 0.03);
        return;
      }
      const s = Math.sin(t * 2.2), c = Math.cos(t * 1.7);
      w1.pose({ armR: [-1.1 + 0.25 * s, 0.1], armL: [-0.7, -0.2], bend: 0.25 + 0.05 * s, look: -0.1 });
      w2.pose({ armR: [-1.2 + 0.2 * c, -0.1], armL: [-0.3, 0.3], bend: 0.45, crouch: 0.05, legL: 0.15, legR: -0.1 });
      w3.pose({ armL: [-0.45, 0.05], armR: [-0.45, -0.05], bend: 0.2, legL: 0.4 * Math.sin(t * 5), legR: -0.4 * Math.sin(t * 5) });
      w4.pose({ armR: [-0.9 + 0.3 * s, 0.25], armL: [-1.1 + 0.3 * s, -0.25], bend: 0.35 + 0.1 * s, legL: 0.3, legR: -0.2 });
      w5.pose({ armL: [-2.6, 0.2], armR: [-2.6, -0.2], look: 0.3, legL: 0.2, legR: -0.15 });
      w6.pose({ armL: [-2.5, 0.3], armR: [-2.7, -0.1], look: 0.25 });
      mx.userData.drum.rotation.y = t * 2.0;
      // truss rising: from tilted at the eaves to upright
      const u = ease((Math.sin(t * 0.35) + 1) / 2);
      lifting.position.set(0, TOP + 0.45 + 0.1 * u, 0.85 - 0.25 * u);
      lifting.rotation.set(-0.14 + 0.08 * u, 0, 0.03);
    }
  };
}

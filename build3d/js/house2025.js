import * as THREE from 'three';
import { mat, rbox, cyl, beam, rod, rng, shadowed, at, blob, ease, canvasTex } from './util.js';
import { worker, pile, pallet, meshFence, solarPanel, excavator, crane, hookLine, truck, WOOD } from './props.js';
import { diorama, treesAround } from './env.js';

const HW = 3.2, HL = 4.0, FLOOR = 0.3, WH = 2.8, T = 0.34;
const LAYERS = [ // inner -> outer : [thickness, material]
  [0.12, () => mat('#e2c79a', 0.8)],     // timber frame / OSB
  [0.18, () => mat('#ecebe6', 0.95)],    // EPS insulation
  [0.04, () => mat('#fbfaf7', 0.6)],     // white render
];
// panel: width w along local x (0..w), height h, thickness along +z, openings [{x0,x1,y0,y1}] -> Group
export function panel(w, h, openings = [], gable = 0) {
  const g = new THREE.Group();
  const rects = []; // [x0,x1,y0,y1]
  const ops = [...openings].sort((a, b) => a.x0 - b.x0); let x = 0;
  for (const o of ops) { if (o.x0 > x) rects.push([x, o.x0, 0, h]); if (o.y0 > 0) rects.push([o.x0, o.x1, 0, o.y0]); if (o.y1 < h) rects.push([o.x0, o.x1, o.y1, h]); x = o.x1; }
  if (x < w) rects.push([x, w, 0, h]);
  let z = 0; LAYERS.forEach(([th, m], li) => {
    const inset = li === 2 ? 0 : 0.0;
    for (const [a, b, c, d] of rects) { const r = rbox(b - a - inset, d - c, th, m(), li === 2 ? 0.03 : 0.012, 2); r.position.set((a + b) / 2, (c + d) / 2, z + th / 2); g.add(r); }
    z += th;
  });
  for (const o of ops) g.add(windowUnit(o.x1 - o.x0, o.y1 - o.y0, (o.x0 + o.x1) / 2, o.y0, 0.2));
  return shadowed(g);
}
const glassM = () => new THREE.MeshPhysicalMaterial({ color: '#7fa6c4', roughness: 0.03, metalness: 0.25, clearcoat: 1, transparent: true, opacity: 0.75 });
function windowUnit(w, h, cx, y0, z) {
  const g = new THREE.Group(); const fm = mat('#3a3f45', 0.45, 0.3);
  for (const s of [-1, 1]) { g.add(at(rbox(0.08, h, 0.14, fm, 0.02), cx + s * (w / 2 - 0.04), y0 + h / 2, z)); g.add(at(rbox(w, 0.08, 0.14, fm, 0.02), cx, y0 + (s > 0 ? h - 0.04 : 0.04), z)); }
  const gl = rbox(w - 0.12, h - 0.12, 0.03, glassM(), 0.01); gl.position.set(cx, y0 + h / 2, z); g.add(gl);
  const sill = rbox(w + 0.1, 0.04, 0.2, mat('#c7cbd0', 0.3, 0.7), 0.01); sill.position.set(cx, y0 - 0.01, T + 0.05); g.add(sill);
  return g;
}
// standing panel at the house edge. side: 'L','R' (along z), 'B','F' (along x)
function placePanel(root, side, a0, a1, openings = []) {
  const p = panel(a1 - a0, WH, openings);
  if (side === 'L') { p.rotation.y = -Math.PI / 2; p.position.set(-HW + T, FLOOR, a0); }
  if (side === 'R') { p.rotation.y = Math.PI / 2; p.position.set(HW - T, FLOOR, a1); }
  if (side === 'B') { p.rotation.y = Math.PI; p.position.set(a1, FLOOR, -HL + T); }
  if (side === 'F') { p.position.set(a0, FLOOR, HL - T); }
  root.add(p); return p;
}

function clearDispose(g) { for (const c of [...g.children]) { c.traverse(o => { if (o.geometry) o.geometry.dispose(); }); g.remove(c); } }
export function build2025(opts = {}) {
  const TL = !!opts.timelapse; const pieces = [];
  const root = new THREE.Group(); const R = rng(2025);
  const place = (side, a0, a1, ops) => { const p = placePanel(root, side, a0, a1, ops); pieces.push(p); return p; };
  root.add(diorama({ size: 24, seed: 9, grassA: '#86b852', grassB: '#6fa046', areas: [
    { type: 'gravel', x0: -9.0, z0: -6.8, x1: 9.6, z1: 8.4, soft: 0.6 },
    { type: 'dirt', x0: 4.6, z0: -8.5, x1: 9.5, z1: -2.0, soft: 0.8 },
    { type: 'gravel', x0: -1.2, z0: 9.5, x1: 1.2, z1: 12, soft: 0.2 } ] }));
  // foundation slab with insulation edge
  root.add(at(rbox(2 * HW + 0.5, 0.18, 2 * HL + 0.5, mat('#cfd3d6', 0.9), 0.03), 0, 0.06, 0));
  root.add(at(rbox(2 * HW + 0.3, 0.16, 2 * HL + 0.3, mat('#a7aaab', 0.85), 0.04), 0, 0.22, 0));
  // back half: finished walls
  place('L', -HL, -2.0, [{ x0: 0.5, x1: 1.5, y0: 0.9, y1: 2.2 }]);
  place('L', -2.0, 0.0);
  place('R', -HL, -2.0); place('R', -2.0, 0.0, [{ x0: 0.4, x1: 1.6, y0: 0.9, y1: 2.2 }]);
  place('B', -HW + T, HW - T, [{ x0: 2.1, x1: 3.7, y0: 0.0, y1: 2.3 }]);
  // front half: right side done, left side one panel standing, one on the hook
  place('R', 0.0, 2.0);
  place('L', 0.0, 2.0, [{ x0: 0.5, x1: 1.5, y0: 0.9, y1: 2.2 }]); place('L', 2.0, HL, [{ x0: 0.6, x1: 1.4, y0: 0.9, y1: 2.2 }]);
  if (TL) { place('R', 2.0, HL, [{ x0: 0.5, x1: 1.5, y0: 0.9, y1: 2.2 }]);
    place('F', -HW + T, 0.0, [{ x0: 0.9, x1: 1.9, y0: 0.0, y1: 2.2 }]); place('F', 0.0, HW - T, [{ x0: 0.8, x1: 2.2, y0: 0.9, y1: 2.2 }]); }
  // temporary props bracing the standing panel
  if (!TL) for (const z of [0.6, 1.5]) root.add(shadowed(rod([HW - T - 0.05, FLOOR + 1.6, z], [HW - T - 1.0, FLOOR + 0.05, z], 0.03, mat('#5a6068', 0.4, 0.6), 8)));
  // gable at the back
  const top = FLOOR + WH; const rise = 2.3;
  const gshape = new THREE.Shape(); gshape.moveTo(-HW, 0); gshape.lineTo(HW, 0); gshape.lineTo(0, rise); gshape.closePath();
  const gable = new THREE.Mesh(new THREE.ExtrudeGeometry(gshape, { depth: T, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }), mat('#fbfaf7', 0.6));
  gable.position.set(0, top, -HL); root.add(shadowed(gable)); pieces.push(gable);
  if (TL) { const g2 = gable.clone(); g2.position.set(0, top, HL - T); root.add(g2); pieces.push(g2); }
  // roof over back half: layered (timber deck, yellow insulation, membrane, anthracite metal with seams)
  const slopeL = Math.hypot(HW + 0.45, rise + 0.3), ang = Math.atan2(rise + 0.3, HW + 0.45);
  const z0 = -HL - 0.35, z1 = TL ? HL + 0.35 : 0.25, len = z1 - z0;
  const roofLayers = [[0.06, '#d9b98a', 0.8, 0], [0.2, '#efc94c', 0.95, 0], [0.03, '#2d3136', 0.6, 0], [0.05, '#56606b', 0.42, 0.45]];
  for (const s of [-1, 1]) {
    const slope = new THREE.Group(); slope.position.set(0, top + rise + 0.05, (z0 + z1) / 2); slope.rotation.z = s * ang; root.add(slope);
    let off = 0; roofLayers.forEach(([th, col, ro, me], i) => { const r = rbox(slopeL, th, len - i * 0.06 * 0, mat(col, ro, me), 0.015, 2); r.position.set(-s * slopeL / 2, off + th / 2, 0); slope.add(r); off += th; });
    for (let i = 0; i < 16; i++) { const rib = rbox(slopeL, 0.04, 0.035, mat('#6a747f', 0.35, 0.5), 0.012); rib.position.set(-s * slopeL / 2, off + 0.02, -len / 2 + 0.15 + i * (len - 0.3) / 15); slope.add(rib); }
    if (s === 1) { // camera-facing slope (+x? no: s=1 slope goes down to -x) : solar panels
      for (let r = 0; r < 2; r++) for (let c = 0; c < Math.min(7, Math.floor((len - 0.6) / 1.02)); c++) { const p = solarPanel(1.3, 0.95); p.position.set(-0.9 - r * 1.4, off + 0.12, -len / 2 + 0.55 + c * 1.02); slope.add(p); }
    }
    shadowed(slope); pieces.push(slope);
  }
  // ridge cap
  const ridge = at(rbox(0.3, 0.12, len, mat('#2f343a', 0.4, 0.5), 0.04), 0, top + rise + 0.4, (z0 + z1) / 2); root.add(ridge); pieces.push(ridge);
  const studM = mat('#d9b27c', 0.8); const part = new THREE.Group();
  for (let z = -2.6; z <= 0.01; z += 0.43) part.add(at(rbox(0.1, WH, 0.06, studM, 0.015), 0, WH / 2, z));
  part.add(at(rbox(0.12, 0.08, 2.75, studM, 0.02), 0, 0.04, -1.3)); part.add(at(rbox(0.12, 0.08, 2.75, studM, 0.02), 0, WH - 0.04, -1.3));
  part.add(at(rbox(0.04, WH - 0.1, 1.2, mat('#f2efe8', 0.9), 0.01), 0.07, WH / 2, -2.0));
  part.position.set(0.7, FLOOR, -HL + T); part.position.z = -0.2 - 0.0; root.add(shadowed(part));
  const drum = new THREE.Group(); const d1 = cyl(0.45, 0.45, 0.06, WOOD(), 24); d1.rotation.z = Math.PI / 2; d1.position.x = -0.25; drum.add(d1); const d2 = d1.clone(); d2.position.x = 0.25; drum.add(d2);
  const core = cyl(0.3, 0.3, 0.46, mat('#2b6fd6', 0.6), 24); core.rotation.z = Math.PI / 2; drum.add(core); drum.position.set(1.8, FLOOR + 0.45, 2.6); root.add(shadowed(drum));
  const ins = new THREE.Group(); for (let i = 0; i < 4; i++) ins.add(at(rbox(1.2, 0.3, 0.6, mat('#efc94c', 0.95), 0.08), 0, 0.15 + i * 0.3, 0)); ins.add(at(rbox(1.22, 1.22, 0.62, mat('#ffffff', 0.2, 0, { transparent: true, opacity: 0.2 }), 0.1), 0, 0.6, 0));
  ins.position.set(1.6, FLOOR, -2.8); ins.rotation.y = 0.3; root.add(shadowed(ins));
  // crane (front-right), lifts the next left panel
  const cr = crane(); cr.position.set(5.4, 0, 5.6); cr.rotation.y = 0.88; root.add(cr);
  const hanging = panel(2.0, WH, [{ x0: 0.5, x1: 1.5, y0: 0.9, y1: 2.2 }]); root.add(hanging); hanging.visible = !TL;
  const slings = new THREE.Group(); root.add(slings);
  // excavator digging at back-right + dirt pile + trench
  const ex = excavator(); ex.position.set(6.6, 0, -6.4); ex.rotation.y = 2.0; root.add(ex);
  root.add(at(pile(1.8, 0.8, '#8a6440', 21), 8.4, 0, -2.4)); root.add(at(pile(0.9, 0.45, '#7d5a3a', 23), 9.3, 0, -4.4));
  const trench = rbox(0.8, 0.06, 4.0, mat('#4e3a28', 1), 0.03); trench.position.set(5.2, 0.0, -5.6); trench.rotation.y = 1.2; root.add(trench);
  // stacked panels waiting on timber sleepers, pallets of blocks, toilet, container
  const stack = new THREE.Group(); for (let i = 0; i < 3; i++) { const p = panel(2.4, 1.0); p.rotation.x = -Math.PI / 2; p.position.set(0, 0.18 + i * 0.36, 0.5); stack.add(p); }
  for (const x of [0.3, 2.1]) stack.add(at(rbox(0.16, 0.14, 1.3, WOOD(), 0.03), x, 0.07, 0));
  stack.position.set(-7.6, 0, 6.2); stack.rotation.y = 0.35; root.add(shadowed(stack));
  for (const [x, z] of [[-7.4, 2.0], [-8.6, 3.6]]) root.add(at(pallet('blocks', '', 7), x, 0, z, 0.2));
  const wc = new THREE.Group(); wc.add(at(rbox(1.0, 2.1, 1.0, mat('#2f78c4', 0.45), 0.08), 0, 1.05, 0)); wc.add(at(rbox(1.08, 0.12, 1.08, mat('#e9eef2', 0.5), 0.05), 0, 2.15, 0)); wc.add(at(rbox(0.7, 1.6, 0.04, mat('#2a68ad', 0.45), 0.02), 0, 0.95, 0.51));
  wc.position.set(-8.6, 0, -6.2); wc.rotation.y = 0.6; root.add(shadowed(wc));
  const cont = new THREE.Group(); cont.add(at(rbox(4.2, 2.3, 2.2, mat('#e7e9ea', 0.5, 0.1), 0.08), 0, 1.15, 0));
  for (let i = 0; i < 11; i++) cont.add(at(rbox(0.06, 2.2, 2.24, mat('#d4d7d9', 0.5), 0.02), -1.9 + i * 0.38, 1.15, 0));
  const cw = rbox(1.0, 0.7, 0.05, glassM(), 0.02); cw.position.set(0.6, 1.4, 1.11); cont.add(cw);
  cont.position.set(-4.4, 0, -8.2); cont.rotation.y = 0.05; root.add(shadowed(cont));
  const tk = truck('modern'); tk.position.set(-2.2, 0, 9.3); tk.rotation.y = -2.75; root.add(tk);
  for (let i = 0; i < 3; i++) { const p = panel(3.0, 1.8); p.rotation.x = -Math.PI / 2; p.position.set(-2.3, 1.1 + i * 0.36, 0.9); tk.add(p); }
  // fence + trees
  for (const [a, b] of [[[-11, 0, 11], [-1.6, 0, 11]], [[1.6, 0, 11], [11, 0, 11]], [[-11, 0, -11], [-11, 0, 11]], [[11, 0, -11], [11, 0, 11]]]) root.add(shadowed(meshFence(a, b)));
  treesAround(root, [[-9.8, -9.6, 2.8], [9.6, 9.4, 2.4], [-10.1, 9.2, 2.4, 'pine'], [2.2, -9.8, 2.6], [-1.8, -10.1, 2.4, 'pine'], [9.5, -9.7, 3.0]], 31, 0.02);
  // workers (hi-vis)
  const vest = { shirt: '#3d4b5c', pants: '#2c3440', vest: '#ff7a1a', hat: '#ffffff' };
  const W = []; const mk = (o, x, y, z, ry) => { const w = worker(o); w.position.set(x, y, z); w.rotation.y = ry; root.add(w); W.push(w); return w; };
  const v1 = mk({ ...vest, skin: 0 }, 1.6, FLOOR, 2.0, 1.3);                       // guiding panel inside
  const v2 = mk({ ...vest, hat: '#ffd23f', vest: '#c8f02a', skin: 2 }, TL ? -4.6 : 1.4, TL ? 0 : FLOOR, TL ? 5.2 : 4.6, 0.6); // tag line outside
  const v3 = mk({ ...vest, skin: 1, hat: '#ffd23f' }, 2.6, 0, 7.6, -0.7);                 // signaller near crane
  const v4 = mk({ ...vest, skin: 3, vest: '#c8f02a' }, -0.2, FLOOR, 0.2, 1.9);         // inside, screwing
  const tag = new THREE.Group(); root.add(tag);
  const finals = pieces.map(p => p.position.clone());
  const box3 = new THREE.Box3();
  return {
    pieces,
    root,
    update(t, o = {}) {
      const s = Math.sin(t * 2.0);
      if (TL) return this.updateTL(t, o.progress ?? 1, s);
      // crane: aim at the left front panel spot, hang the panel 1.4 m above it, slowly swinging
      const target = new THREE.Vector3(HW - T / 2, 0, 3.0);
      cr.updateMatrixWorld(true); const piv = cr.userData.turret.getWorldPosition(new THREE.Vector3());
      const swing = Math.atan2(-(target.z - piv.z), target.x - piv.x) - cr.rotation.y + 0.02 * Math.sin(t * 0.6);
      const dist = Math.hypot(target.x - piv.x, target.z - piv.z); let best = 0.6, bd = 1e9;
      for (let e = 0.3; e < 1.3; e += 0.004) { const tp = cr.pose(swing, e, 0.45); const d = Math.abs(Math.hypot(tp.x - piv.x, tp.z - piv.z) - dist); if (d < bd) { bd = d; best = e; } }
      const tip = cr.pose(swing, best, 0.45);
      const lower = 0.9 + 0.3 * Math.sin(t * 0.5);
      const pBottom = FLOOR + lower; const sway = 0.04 * Math.sin(t * 1.3);
      hanging.rotation.set(0, Math.PI / 2 + 0.12 * Math.sin(t * 0.7), sway);
      hanging.position.set(tip.x - 0.17, pBottom, tip.z + 1.0);
      hanging.updateMatrixWorld(true);
      const top1 = new THREE.Vector3(0.3, WH, 0.17).applyMatrix4(hanging.matrixWorld), top2 = new THREE.Vector3(1.7, WH, 0.17).applyMatrix4(hanging.matrixWorld);
      const hookP = new THREE.Vector3((top1.x + top2.x) / 2, top1.y + 1.2, (top1.z + top2.z) / 2);
      clearDispose(slings);
      slings.add(hookLine([tip.x, tip.y - 0.2, tip.z], [hookP.x, hookP.y, hookP.z]));
      slings.add(shadowed(rod(hookP.toArray(), top1.toArray(), 0.018, mat('#ff8a1e', 0.6), 6)));
      slings.add(shadowed(rod(hookP.toArray(), top2.toArray(), 0.018, mat('#ff8a1e', 0.6), 6)));
      const low = new THREE.Vector3(2.0, 0.3, 0.17).applyMatrix4(hanging.matrixWorld);
      clearDispose(tag); tag.add(shadowed(rod(low.toArray(), [v2.position.x, v2.position.y + 1.45, v2.position.z], 0.012, mat('#f4e04d', 0.7), 6)));
      v1.pose({ armL: [-2.4, 0.25], armR: [-2.2, -0.35], look: 0.45 });
      v2.pose({ armR: [-1.3, -0.1], armL: [-1.1, 0.2], bend: -0.1, look: 0.4, legL: 0.3, legR: -0.25 });
      v3.pose({ armR: [-2.9, -0.2], armL: [-0.2, 0.25], look: 0.35 + 0.05 * s });
      v4.pose({ armR: [-1.4 + 0.15 * s, -0.1], armL: [-1.2, 0.2], look: 0.1 });
      ex.pose(0.25 * Math.sin(t * 0.5), 0.45 + 0.1 * Math.sin(t * 0.8), -1.6 + 0.2 * Math.sin(t * 0.8 + 1), -0.9 + 0.3 * Math.sin(t * 0.8 + 2));
    },
    updateTL(t, prog, s) {
      const n = pieces.length; let cur = null;
      pieces.forEach((p, i) => { const u = prog * n - i; const f = finals[i];
        if (u <= 0) { p.visible = false; return; }
        p.visible = true; const e = u >= 1 ? 1 : 1 - Math.pow(1 - u, 3);
        p.position.set(f.x, f.y + 3.2 * (1 - e), f.z); if (u < 1) cur = p; });
      clearDispose(slings); clearDispose(tag);
      cr.updateMatrixWorld(true); const piv = cr.userData.turret.getWorldPosition(new THREE.Vector3());
      let target = new THREE.Vector3(0, 6, 0);
      if (cur) { root.updateMatrixWorld(true); box3.setFromObject(cur); target = box3.getCenter(new THREE.Vector3()); target.y = box3.max.y; }
      const swing = Math.atan2(-(target.z - piv.z), target.x - piv.x) - cr.rotation.y;
      const dist = Math.hypot(target.x - piv.x, target.z - piv.z); let best = 0.6, bd = 1e9;
      for (let e = 0.3; e < 1.3; e += 0.01) { const tp = cr.pose(swing, e, 0.6); const d = Math.abs(Math.hypot(tp.x - piv.x, tp.z - piv.z) - dist); if (d < bd) { bd = d; best = e; } }
      const tip = cr.pose(swing, best, 0.6);
      if (cur && tip.y > target.y + 0.6) slings.add(hookLine([tip.x, tip.y - 0.2, tip.z], [target.x, target.y + 0.35, target.z]));
      v1.pose({ armL: [-2.4, 0.25], armR: [-2.2, -0.35], look: 0.45 }); v2.pose({ armR: [-2.6, -0.1], armL: [-0.4, 0.2], look: 0.4 });
      v3.pose({ armR: [-2.9, -0.2], armL: [-0.2, 0.25], look: 0.35 + 0.05 * s }); v4.pose({ armR: [-1.4 + 0.15 * s, -0.1], armL: [-1.2, 0.2], look: 0.1 });
      ex.pose(0.25 * Math.sin(t * 0.5), 0.45 + 0.1 * Math.sin(t * 0.8), -1.6 + 0.2 * Math.sin(t * 0.8 + 1), -0.9 + 0.3 * Math.sin(t * 0.8 + 2));
    }
  };
}

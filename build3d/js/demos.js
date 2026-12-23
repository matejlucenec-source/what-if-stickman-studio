// Demo shots for the house video: radon, "what goes wrong" ghosts, thermal camera, vapour in the roof, the window joint,
// leopard spots, a good vs bad wall corner, and tool close-ups. Each builder returns
// { root, cam, cams?, anchors, labels, update(t, o) }; o.mode picks the variant, o.lt is the time since the shot started.
// Red X / green check marks are drawn by episode.js (shot.marks), so the 3D stays language-neutral.
import * as THREE from 'three';
import { mats, box, D } from './sections.js';
import { rng, cyl } from './util.js';
import { clayBlockGeo } from './sections.js';
import { concreteMaps, woolMaps, brickMaps } from './tex.js';

const S = (o) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });
const glow = (r, g, b) => new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), toneMapped: false });
const clamp01 = x => Math.max(0, Math.min(1, x)); const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * x);
const ghostify = (g, op = 0.35) => g.traverse(c => { if (c.isMesh) { c.material = c.material.clone(); c.material.transparent = true; c.material.opacity = op; c.material.depthWrite = false; c.castShadow = false; } });
function particles(n, r, mat) { const im = new THREE.InstancedMesh(new THREE.SphereGeometry(r, 8, 6), mat, n); im.frustumCulled = false; return im; }
const M4 = new THREE.Matrix4(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), SC = new THREE.Vector3();
function setP(im, i, x, y, z, s) { M4.compose(V.set(x, y, z), Q.identity(), SC.set(s, s, s)); im.setMatrixAt(i, M4); }
function arrow(color, len = 0.5) { const g = new THREE.Group(); const m = glow(...color);
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, len, 8), m); sh.position.y = len / 2; g.add(sh);
  const hd = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.14, 12), m); hd.position.y = len + 0.07; g.add(hd); return g; }

// ---------------------------------------------------------------- radon under the slab
// modes: 'blocked' (particles stop at the membrane), 'leak' (through a crack and the gap around a pipe into the room),
// 'collar' (sealed pipe), 'suction' (perforated pipe in the gravel + vent pipe up through the house), 'probe' (soil-gas probe 0.8 m)
export function radonDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(5);
  const W = 4.2, Zd = 1.2;
  box(W, 0.45, Zd, S({ color: '#6c6862', roughness: 1 }), 0, -1.85, 0, root);                    // bedrock
  box(W, 1.15, Zd, M.clay, 0, -1.05, 0, root);                                                       // soil
  box(W, 0.3, Zd, M.gravel, 0, -0.33, 0, root);                                                      // gravel  -0.48..-0.18
  const slab = box(W, 0.15, Zd, M.concrete, 0, -0.105, 0, root);                                     // slab -0.18..-0.03
  const memb = box(W + 0.02, 0.008, Zd + 0.02, M.membrane, 0, -0.026, 0, root);
  box(W, 0.12, Zd, M.epsFloor, 0, 0.04, 0, root); box(W, 0.065, Zd, M.screed, 0, 0.13, 0, root); box(W, 0.01, Zd, M.tile, 0, 0.168, 0, root);
  box(W, 2.0, 0.05, M.plasterIn, 0, 1.17, -Zd / 2 - 0.025, root);                                    // room wall behind
  const crack = box(0.025, 0.4, Zd + 0.01, S({ color: '#141414' }), -0.9, -0.02, 0, root);            // crack through slab + floor (leak mode)
  const pipe = cyl(0.055, 0.055, 1.7, M.membrane, 20); pipe.material = S({ color: '#d0702e', roughness: 0.5 }); pipe.position.set(0.9, 0.2, Zd / 2 - 0.06); root.add(pipe);
  const gap = new THREE.Mesh(new THREE.TorusGeometry(0.068, 0.012, 8, 24), S({ color: '#101010' })); gap.rotation.x = Math.PI / 2; gap.position.set(0.9, -0.02, Zd / 2 - 0.06); root.add(gap);
  const collar = new THREE.Group(); const fl = cyl(0.17, 0.17, 0.008, M.membrane, 32); fl.position.y = -0.02; collar.add(fl); const sl = cyl(0.064, 0.064, 0.14, M.membrane, 20); sl.position.y = 0.04; collar.add(sl);
  collar.position.set(0.9, 0, Zd / 2 - 0.06); root.add(collar);
  // sub-slab suction: perforated pipe in the gravel + vent pipe up through the room
  const suct = new THREE.Group(); root.add(suct);
  const pp = cyl(0.05, 0.05, 3.2, S({ color: '#8f969d', roughness: 0.5 }), 20); pp.rotation.z = Math.PI / 2; pp.position.set(-0.3, -0.33, Zd / 2 + 0.06); suct.add(pp);
  for (let x = -1.8; x < 1.2; x += 0.12) { const h = new THREE.Mesh(new THREE.CircleGeometry(0.012, 8), S({ color: '#222' })); h.position.set(x, -0.33, Zd / 2 + 0.111); suct.add(h); }
  const vent = cyl(0.05, 0.05, 2.6, S({ color: '#8f969d', roughness: 0.5 }), 20); vent.position.set(1.3, 0.97, Zd / 2 + 0.06); suct.add(vent);
  const elbow = cyl(0.05, 0.05, 0.1, S({ color: '#8f969d' }), 20); elbow.position.set(1.3, -0.33, Zd / 2 + 0.06); suct.add(elbow);
  // probe: steel rod 0.8 m down + depth marker
  const probe = new THREE.Group(); root.add(probe);
  const rod = cyl(0.012, 0.012, 1.25, S({ color: '#c9ced4', metalness: 0.9, roughness: 0.3 }), 10); rod.position.set(-1.4, -0.18, 0.3); probe.add(rod);
  const mk = box(0.01, 0.8, 0.01, glow(1.0, 0.85, 0.2), -1.2, -0.4, 0.62, probe); box(0.12, 0.01, 0.01, glow(1.0, 0.85, 0.2), -1.2, 0.0, 0.62, probe); box(0.12, 0.01, 0.01, glow(1.0, 0.85, 0.2), -1.2, -0.8, 0.62, probe);
  const N = 320; const pm = glow(1.6, 2.6, 0.9); const im = particles(N, 0.024, pm); root.add(im);
  const P = Array.from({ length: N }, () => ({ x: (R() - 0.5) * (W - 0.3), z: Zd / 2 + 0.03 + R() * 0.08, v: 0.18 + R() * 0.14, ph: R() * 20, leak: R() }));
  const anchors = { membrane: new THREE.Vector3(1.6, -0.026, Zd / 2), gravel: new THREE.Vector3(1.6, -0.33, Zd / 2), slab: new THREE.Vector3(-1.6, -0.1, Zd / 2),
    crack: new THREE.Vector3(-0.9, 0.0, Zd / 2), pipe: new THREE.Vector3(0.96, 0.05, Zd / 2), vent: new THREE.Vector3(1.35, 1.2, Zd / 2 + 0.1), soil: new THREE.Vector3(-1.6, -1.0, Zd / 2), probe: new THREE.Vector3(-1.2, -0.4, 0.62) };
  return { root, cam: { pos: [0.3, 0.1, 3.9], look: [0.0, -0.5, 0.0], fov: 42 }, focusAt: [0, -0.4, 0.65], bloom: true, anchors,
    labels: [{ id: 'membrane', text: D('MEMBRANE', 'MEMBRÁNA') }, { id: 'crack', text: D('CRACK', 'TRHLINA') }, { id: 'pipe', text: D('GAP AROUND THE PIPE', 'ŠKÁRA OKOLO RÚRY') },
      { id: 'vent', text: D('VENT PIPE', 'ODVETRÁVACIA RÚRA') }, { id: 'gravel', text: D('GRAVEL', 'ŠTRK') }, { id: 'soil', text: D('SOIL', 'ZEMINA') }, { id: 'probe', text: D('0.8 m', '0,8 m') }],
    update(t, o = {}) {
      const mode = o.mode || 'blocked'; crack.visible = mode === 'leak'; gap.visible = mode === 'leak'; collar.visible = mode === 'collar'; suct.visible = mode === 'suction'; probe.visible = mode === 'probe';
      const yB = -2.0, yStop = -0.19, yRoom = 1.6;
      P.forEach((p, i) => {
        const span = (mode === 'leak' ? yRoom : yStop + 0.25) - yB; const u = ((t * p.v + p.ph) % (span + 0.6)); let y = yB + u, x = p.x, z = p.z, s = 1;
        if (mode === 'leak' && p.leak < 0.45 && y > -0.9) {           // these find the crack or the pipe gap and get into the room
          const tx = p.leak < 0.22 ? -0.9 : 0.9 + 0.07 * Math.cos(i), k = clamp01((y + 0.9) / 0.7); x = p.x + (tx - p.x) * k; if (y > 0.25) { x = tx + (y - 0.25) * 0.6 * Math.sin(i * 1.7); }
          s = y > yRoom - 0.3 ? clamp01((yRoom - y) / 0.3) : 1;
        } else if (mode === 'suction' && y > -0.75) {                // drawn into the perforated pipe, then up the vent
          const k = clamp01((y + 0.75) / 0.35); const yy = -0.75 + 0.42 * k; const along = clamp01((y + 0.33) / 1.0);
          if (y < -0.33) { y = yy; } else { x = p.x + (1.3 - p.x) * along; y = -0.33; if (along >= 1) { x = 1.3; y = -0.33 + (u - (-0.33 - yB) - 1.0) * 1.2; } }
          if (y > 2.1) s = 0;
        } else if (y > yStop) {                                       // blocked: spread under the membrane, fade
          const e = y - yStop; y = yStop - 0.01 * Math.sin(i); x = p.x + e * 1.2 * Math.sign(Math.sin(i * 3.1)); s = clamp01(1 - e / 0.25);
        }
        if (mode === 'probe') s *= 0.6;
        setP(im, i, x, y, z, s);
      });
      im.instanceMatrix.needsUpdate = true;
    } };
}

// ---------------------------------------------------------------- frost: a shallow ghost footing is lifted by ice and the wall cracks; the deep one stays
export function frostDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(9);
  box(6.4, 2.2, 1.2, M.clay, 0, -1.1, 0, root); box(6.4, 0.03, 1.2, M.grass, 0, 0.015, 0, root);
  const band = box(6.42, 0.8, 1.21, S({ color: '#9fd8ff', transparent: true, opacity: 0.28, depthWrite: false }), 0, -0.4, 0, root); band.castShadow = false;
  for (let x = -3.1; x < 3.2; x += 0.2) box(0.1, 0.012, 0.012, glow(0.6, 1.4, 2.4), x, -0.8, 0.61, root);
  // left: shallow footing (ghost) + wall
  const ghost = new THREE.Group(); root.add(ghost);
  box(0.7, 0.35, 1.0, M.concrete, -1.6, -0.175, 0, ghost); box(0.38, 2.0, 1.0, M.block, -1.6, 1.0, 0, ghost); ghostify(ghost, 0.55);
  const crackLine = new THREE.Group(); root.add(crackLine); const cm = glow(2.4, 0.2, 0.2);
  let px = -1.62, py = 0.3; for (let k = 0; k < 9; k++) { const nx = px + (k % 2 ? 0.05 : -0.05), ny = py + 0.17; const seg = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, Math.hypot(nx - px, ny - py), 6), cm);
    seg.position.set((px + nx) / 2, (py + ny) / 2, 0.51); seg.rotation.z = -Math.atan2(nx - px, ny - py); crackLine.add(seg); px = nx; py = ny; }
  // ice lenses under the shallow footing
  const ice = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.05), S({ color: '#e8f7ff', roughness: 0.15, metalness: 0.1, emissive: '#6ab8ff', emissiveIntensity: 0.4 }), 70); root.add(ice);
  const icep = Array.from({ length: 70 }, () => [-1.6 + (R() - 0.5) * 0.9, -0.38 - R() * 0.35, 0.62 + R() * 0.05, R()]);
  // right: deep footing (correct) + wall
  box(0.7, 0.45, 1.0, M.concrete, 1.6, -1.0 + 0.225, 0, root); box(0.3, 0.6, 1.0, M.shutter, 1.6, -0.25, 0, root); box(0.38, 2.0, 1.0, M.block, 1.6, 1.05, 0, root);
  const anchors = { frost: new THREE.Vector3(2.8, -0.8, 0.61), shallow: new THREE.Vector3(-1.6, -0.2, 0.5), deep: new THREE.Vector3(1.6, -0.8, 0.5), crack: new THREE.Vector3(-1.6, 1.0, 0.51) };
  return { root, cam: { pos: [0.0, 0.5, 7.2], look: [0.0, 0.25, 0.0], fov: 42 }, focusAt: [0, -0.2, 0.5], bloom: true, anchors,
    labels: [{ id: 'frost', text: D('FROST LINE · 0.8 m', 'HRANICA ZAMŔZANIA · 0,8 m') }, { id: 'shallow', text: D('TOO SHALLOW', 'PRÍLIŠ PLYTKO') },
      { id: 'deep', text: D('BELOW THE FROST LINE', 'POD HRANICOU ZAMŔZANIA') }, { id: 'crack', text: D('CRACK', 'TRHLINA') }],
    update(t, o = {}) {
      const lt = o.lt ?? 0; const grow = clamp01((lt - 0.4) / 1.6), drop = clamp01((lt - 2.6) / 0.6);
      icep.forEach((p, i) => setP(ice, i, p[0], p[1], p[2], 1.4 * clamp01(grow * 1.3 - p[3] * 0.3) * (1 - drop)));
      ice.instanceMatrix.needsUpdate = true;
      const lift = 0.12 * grow * (1 - drop); ghost.position.y = lift; ghost.rotation.z = 0.025 * grow * (1 - drop);
      crackLine.visible = lt > 3.0; crackLine.position.y = lift;
    } };
}

// ---------------------------------------------------------------- tilted first course: the wall leans more with every row
export function tiltDemo() {
  const M = mats(); const root = new THREE.Group(); const rows = []; const geo = new THREE.BoxGeometry(0.245, 0.245, 0.38);
  box(3.4, 0.15, 1.0, M.concrete, 0, -0.075, 0, root); box(3.4, 0.008, 1.0, M.membrane, 0, 0.004, 0, root);
  const ghost = new THREE.Group(); root.add(ghost);
  for (let r = 0; r < 9; r++) { const g = new THREE.Group(); ghost.add(g); rows.push(g);
    for (let c = 0; c < 10; c++) { const b = new THREE.Mesh(geo, M.block); b.position.set(-1.1 + c * 0.249 + (r % 2) * 0.124, 0.125, 0); b.castShadow = b.receiveShadow = true; g.add(b); } }
  const arc = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.012, 6, 40, 0.12), glow(2.4, 0.3, 0.3)); arc.position.set(-1.25, 0.02, 0.22); root.add(arc);
  const ref = box(0.01, 2.4, 0.01, glow(0.4, 2.0, 0.6), -1.25, 1.2, 0.22, root);
  return { root, cam: { pos: [0.2, 1.3, 4.6], look: [0.0, 1.1, 0.0], fov: 42 }, focusAt: [0, 1, 0.2], bloom: true, anchors: { first: new THREE.Vector3(1.0, 0.12, 0.2) },
    labels: [{ id: 'first', text: D('FIRST ROW', 'PRVÝ RAD') }],
    update(t, o = {}) { const lt = o.lt ?? 0; const a = 0.06 * ease((lt - 0.4) / 1.4) * (1 - ease((lt - 4.2) / 0.8));
      let y = 0.015, x = 0; rows.forEach((g, r) => { g.position.set(x, y, 0); g.rotation.z = a; y += 0.249 * Math.cos(a); x -= 0.249 * Math.sin(a); });
      arc.rotation.z = Math.PI / 2 - 0.0; arc.visible = a > 0.005; arc.scale.setScalar(1); ref.visible = a > 0.005; } };
}

// ---------------------------------------------------------------- vapour in the roof: no foil -> droplets -> ice; with foil it stops; diffusion lets it out
export function vapourDemo() {
  const M = mats(); const root = new THREE.Group(); const tilt = new THREE.Group(); tilt.rotation.z = 0.32; root.add(tilt); const R = rng(3);
  const W = 3.0, Zd = 1.0; const L = (h, th, m, id) => { const b = box(W, th, Zd, m, 0, h + th / 2, 0, tilt); b.userData.id = id; return b; };
  L(0, 0.0125, M.plasterboard, 'plasterboard'); const foil = L(0.0125, 0.004, M.vapour, 'vapour');
  const wool = L(0.017, 0.26, S({ map: woolMaps([3, 3]).map, roughness: 1, transparent: true, opacity: 0.82 }), 'wool'); wool.castShadow = false;
  for (const x of [-1.2, 0, 1.2]) box(0.08, 0.2, Zd, M.timber, x, 0.077 + 0.1, 0, tilt);
  L(0.277, 0.004, M.diffusion, 'diffusion'); for (const x of [-1.2, 0, 1.2]) box(0.05, 0.05, Zd, M.timber, x, 0.306, 0, tilt);
  for (let z = -0.45; z < 0.5; z += 0.33) box(W, 0.03, 0.05, M.timber, 0, 0.346, z, tilt); box(W, 0.02, Zd, M.tiles, 0, 0.375, 0, tilt);
  const stains = new THREE.Group(); tilt.add(stains); for (let i = 0; i < 9; i++) { const d = new THREE.Mesh(new THREE.CircleGeometry(0.05 + R() * 0.08, 20), S({ color: '#2f3a22', transparent: true, opacity: 0.7 })); d.rotation.x = Math.PI / 2; d.position.set((R() - 0.5) * 2.6, -0.002, (R() - 0.2) * 0.7); stains.add(d); }
  const N = 160; const vm = glow(1.5, 1.9, 2.6); const im = particles(N, 0.016, vm); tilt.add(im);
  const drops = particles(N, 0.022, S({ color: '#3a9cff', roughness: 0.05, metalness: 0.1 })); tilt.add(drops);
  const ice = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.03), S({ color: '#ffffff', roughness: 0.1, emissive: '#bfe6ff', emissiveIntensity: 0.4 }), N); tilt.add(ice);
  const airA = []; for (let k = 0; k < 4; k++) { const a = arrow([2.4, 1.6, 0.3], 0.35); a.rotation.z = -Math.PI / 2; tilt.add(a); airA.push(a); }
  const P = Array.from({ length: N }, () => ({ x: (R() - 0.5) * (W - 0.2), z: Zd / 2 + 0.02 + R() * 0.05, v: 0.12 + R() * 0.1, ph: R() * 10, k: R() }));
  const anchors = { plasterboard: new THREE.Vector3(1.3, 0.0, Zd / 2), vapour: new THREE.Vector3(1.0, 0.014, Zd / 2), wool: new THREE.Vector3(0.8, 0.15, Zd / 2), diffusion: new THREE.Vector3(0.6, 0.28, Zd / 2), gap: new THREE.Vector3(0.4, 0.31, Zd / 2) };
  const r = { root, cam: { pos: [0.1, 0.35, 2.3], look: [0.0, 0.12, 0.0], fov: 40 }, focusAt: [0, 0.15, 0.5], bloom: true, anchors: {},
    labels: [{ id: 'plasterboard', text: D('PLASTERBOARD', 'SADROKARTÓN') }, { id: 'vapour', text: D('VAPOUR BARRIER', 'PAROZÁBRANA') }, { id: 'wool', text: D('INSULATION', 'IZOLÁCIA') },
      { id: 'diffusion', text: D('DIFFUSION MEMBRANE', 'DIFÚZNA FÓLIA') }, { id: 'gap', text: D('AIR GAP', 'VZDUCHOVÁ MEDZERA') }],
    update(t, o = {}) {
      const mode = o.mode || 'nofoil', lt = o.lt ?? 0; foil.visible = mode === 'foil' || mode === 'diffusion' || mode === 'airgap'; stains.visible = mode === 'damage';
      stains.children.forEach((d, i) => d.scale.setScalar(clamp01(lt / 2 - i * 0.05)));
      airA.forEach((a, k) => { a.visible = mode === 'airgap'; a.position.set(-1.4 + ((t * 0.8 + k * 0.75) % 3), 0.306, Zd / 2 + 0.03); });
      P.forEach((p, i) => {
        const u = (t * p.v + p.ph) % 1.4; let y = -0.6 + u, s = 1, dS = 0, iS = 0;
        if (mode === 'room') { y = -0.9 + u * 0.8; }
        else if (mode === 'foil') { if (y > 0.0) { s = clamp01(1 - y / 0.15); y = 0.0; } }
        else if (mode === 'diffusion' || mode === 'airgap') { if (y > 0.017) { y = 0.017 + (y - 0.017) * 0.35; } if (y > 0.34) s = 0; }
        else { // nofoil / damage: vapour goes into the wool, cools: droplets in the outer part, ice near the cold side
          if (y > 0.02) { const k = y - 0.02; y = 0.02 + Math.min(0.24, k * 0.5); const c = (y - 0.02) / 0.24; if (c > 0.55) { s = 0; dS = 1; if (c > 0.85 || mode === 'damage') { dS = 0; iS = 1.2; } } } }
        setP(im, i, p.x, y, p.z, s); setP(drops, i, p.x, y, p.z, dS); setP(ice, i, p.x, y, p.z, iS);
      });
      for (const x of [im, drops, ice]) x.instanceMatrix.needsUpdate = true;
    } };
  tilt.updateMatrixWorld(true); for (const k in anchors) r.anchors[k] = anchors[k].clone().applyMatrix4(tilt.matrixWorld);
  return r;
}

// ---------------------------------------------------------------- window joint (plan section seen from above): foam + inside tape + outside tape
export function windowDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(4);
  // x: inside (-) -> outside (+); masonry, frame, ETICS; the section is seen from above
  box(0.38, 0.4, 1.2, M.block, -0.19, 0, -0.3, root);                    // masonry jamb
  box(0.15, 0.4, 1.6, M.eps, 0.075, 0, -0.1, root);                       // facade insulation over the frame edge
  box(0.015, 0.4, 1.2, M.plasterIn, -0.3875, 0, -0.3, root);
  const frame = box(0.09, 0.4, 0.07, S({ color: '#3b4046', roughness: 0.45 }), -0.03, 0, 0.36, root);
  box(0.03, 0.4, 0.5, new THREE.MeshPhysicalMaterial({ color: '#8fb3c8', roughness: 0.05, transparent: true, opacity: 0.5 }), -0.03, 0, 0.65, root);
  const foam = box(0.09, 0.4, 0.04, S({ color: '#f2d36b', roughness: 0.9 }), -0.03, 0, 0.305, root);
  const tapeIn = box(0.01, 0.4, 0.12, S({ color: '#2a2c30', roughness: 0.6 }), -0.08, 0, 0.32, root);
  const tapeOut = box(0.01, 0.4, 0.12, S({ color: '#c9ccc4', roughness: 0.8 }), 0.02, 0, 0.32, root);
  const damp = new THREE.Mesh(new THREE.CircleGeometry(0.05, 24), S({ color: '#4a4f3a', transparent: true, opacity: 0.7 })); damp.rotation.x = -Math.PI / 2; damp.position.set(-0.25, 0.202, 0.22); root.add(damp);
  const N = 90; const im = particles(N, 0.009, glow(1.5, 1.9, 2.6)); root.add(im); const dr = particles(N, 0.012, S({ color: '#3a9cff', roughness: 0.05 })); root.add(dr);
  const P = Array.from({ length: N }, () => ({ y: (R() - 0.5) * 0.35, v: 0.15 + R() * 0.1, ph: R() * 5 }));
  return { root, cam: { pos: [-0.05, 0.95, 0.62], look: [-0.06, 0.0, 0.34], fov: 38 }, focusAt: [-0.03, 0.2, 0.33], bloom: true,
    anchors: { foam: new THREE.Vector3(-0.03, 0.2, 0.305), tapeIn: new THREE.Vector3(-0.08, 0.2, 0.36), tapeOut: new THREE.Vector3(0.02, 0.2, 0.36), frame: new THREE.Vector3(-0.03, 0.2, 0.4) },
    labels: [{ id: 'tapeIn', text: D('INSIDE TAPE · VAPOUR-TIGHT', 'VNÚTORNÁ PÁSKA · PAROTESNÁ') }, { id: 'foam', text: D('FOAM', 'PENA') }, { id: 'tapeOut', text: D('OUTSIDE TAPE · BREATHABLE', 'VONKAJŠIA PÁSKA · DIFÚZNE OTVORENÁ') }, { id: 'frame', text: D('WINDOW FRAME', 'RÁM OKNA') }],
    update(t, o = {}) {
      const mode = o.mode || 'tape', lt = o.lt ?? 0; const g = mode === 'build' ? clamp01(lt / 1.5) : 1;
      foam.scale.set(0.09, 0.4, 0.04 * Math.max(0.05, g)); tapeIn.visible = mode !== 'notape' && (mode !== 'build' || lt > 1.8); tapeOut.visible = mode !== 'build' || lt > 2.6;
      damp.visible = mode === 'notape'; damp.scale.setScalar(Math.max(0.01, clamp01((lt - 1.2) / 2)));
      P.forEach((p, i) => { const u = (t * p.v + p.ph) % 1; let x = -0.75 + u * 0.75, s = mode === 'notape' || mode === 'tape' ? 1 : 0, d = 0;
        if (mode === 'tape' && x > -0.09) { s = 0; } if (mode === 'notape' && x > -0.06) { s = 0; d = 1; x = -0.06 + (x + 0.06) * 0.1; }
        setP(im, i, x, 0.21, 0.31 + p.y * 0.06, s); setP(dr, i, x, 0.21, 0.31 + p.y * 0.06, d); });
      im.instanceMatrix.needsUpdate = dr.instanceMatrix.needsUpdate = true;
    } };
}

// ---------------------------------------------------------------- facade: leopard spots at badly set dowels; thermal camera views
const thermalMat = () => new THREE.ShaderMaterial({ uniforms: { ring: { value: 0 }, plinth: { value: 0 }, edge: { value: 0 }, t: { value: 0 } },
  vertexShader: `varying vec3 vP; void main(){ vP = (modelMatrix * vec4(position,1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vP,1.); }`,
  fragmentShader: `uniform float ring, plinth, edge, t; varying vec3 vP;
    vec3 ramp(float v){ v = clamp(v,0.,1.); return v < .25 ? mix(vec3(.05,.05,.35), vec3(.1,.35,.9), v/.25) : v < .5 ? mix(vec3(.1,.35,.9), vec3(.1,.8,.6), (v-.25)/.25)
      : v < .75 ? mix(vec3(.1,.8,.6), vec3(1.,.8,.1), (v-.5)/.25) : mix(vec3(1.,.8,.1), vec3(1.,.15,.1), (v-.75)/.25); }
    float n(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
    void main(){ float v = .22 + .03 * sin(vP.x * 3.1 + vP.y * 2.3);
      v += ring * .65 * exp(-pow((vP.y - 3.08) / .16, 2.));
      v += plinth * .6 * exp(-pow((vP.y - .1) / .22, 2.));
      float wx = abs(vP.x - 0.0) - 0.75, wy = abs(vP.y - 1.6) - 0.75; float d = max(wx, wy);
      v -= edge * .2 * exp(-pow(d / .06, 2.));
      if (d < 0.) v = .15;
      v += (n(floor(vP.xy * 40.)) - .5) * .02;
      gl_FragColor = vec4(ramp(v), 1.); }` });
export function facadeDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(8);
  const wall = box(5, 3.6, 0.3, M.render, 0, 1.8, 0, root); const tm = thermalMat();
  const win = box(1.5, 1.5, 0.05, new THREE.MeshPhysicalMaterial({ color: '#7c9db2', roughness: 0.05 }), 0, 1.6, 0.16, root);
  box(6, 0.04, 3, M.grass, 0, 0.0, 1.0, root);
  const spots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.075, 24), S({ color: '#b9b4a6', roughness: 1, transparent: true, opacity: 0.9 }), 60); root.add(spots); let k = 0;
  for (let y = 0.5; y < 3.5; y += 0.5) for (let x = -2.25; x < 2.4; x += 0.5) { if (Math.abs(x) < 0.85 && y > 0.8 && y < 2.4) continue; if (k < 60) { M4.compose(V.set(x + (R() - 0.5) * 0.04, y, 0.152), Q.identity(), SC.set(1, 1, 1)); spots.setMatrixAt(k++, M4); } }
  spots.count = k; const spotM = spots.material;
  const strip = box(5, 0.25, 0.1, M.eps, 0, 3.08, 0.2, root);
  const arrows = []; for (let i = 0; i < 6; i++) { const a = arrow([2.4, 0.4, 0.2], 0.4); a.rotation.x = Math.PI / 2; root.add(a); arrows.push(a); }
  const fcam = { pos: [0.0, 1.8, 6.2], look: [0.0, 1.7, 0.0], fov: 42 };
  const fcams = { 'thermal-ring': { pos: [0.0, 2.75, 5.4], look: [0.0, 2.45, 0.0], fov: 42 }, 'thermal-plinth': { pos: [0.0, 1.05, 5.4], look: [0.0, 0.95, 0.0], fov: 42 } };
  return { root, cam: fcam, camFor: (m) => fcams[m] || fcam, focusAt: [0, 1.7, 0.2], bloom: true,
    anchors: { ring: new THREE.Vector3(2.0, 3.08, 0.16), plinth: new THREE.Vector3(2.0, 0.15, 0.16), dowel: new THREE.Vector3(1.75, 3.0, 0.16), edge: new THREE.Vector3(0.75, 2.35, 0.16) },
    labels: [{ id: 'ring', text: D('RING BEAM', 'VENIEC') }, { id: 'plinth', text: D('WALL BASE', 'PÄTA STENY') }, { id: 'dowel', text: D('DOWELS', 'KOTVY') }, { id: 'edge', text: D('COLD EDGE', 'STUDENÝ OKRAJ') }],
    update(t, o = {}) {
      const mode = o.mode || 'leopard', lt = o.lt ?? 0; const thermal = mode.startsWith('thermal');
      wall.material = thermal ? tm : M.render; win.visible = true; spots.visible = mode === 'leopard'; spotM.opacity = 0.9 * clamp01((lt - 0.5) / 1.5);
      tm.uniforms.ring.value = mode === 'thermal-ring' ? 1 - ease((lt - 2.5) / 1.2) : 0; tm.uniforms.plinth.value = mode === 'thermal-plinth' ? 1 - ease((lt - 3.5) / 1.2) : 0;
      tm.uniforms.edge.value = mode === 'thermal-window' ? 1 - ease((lt - 2.5) / 1.2) : 0;
      strip.visible = mode === 'thermal-ring'; strip.position.x = -5 + 5 * ease((lt - 1.5) / 1.2);
      arrows.forEach((a, i) => { const on = (mode === 'thermal-ring' && lt < 3.2) || (mode === 'thermal-plinth' && lt < 4.0); a.visible = on;
        const y = mode === 'thermal-ring' ? 3.08 : 0.1; a.position.set(-2 + i * 0.8, y, 0.2 + ((t * 0.7 + i * 0.3) % 0.6)); });
    } };
}

// ---------------------------------------------------------------- good vs bad wall corner (split): dry and even vs mould + hairline crack
export function cornerDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(12);
  const corner = (x, bad) => { const g = new THREE.Group(); g.position.x = x; root.add(g);
    box(1.6, 2.4, 0.05, M.plasterIn, 0, 1.2, -0.8, g); box(0.05, 2.4, 1.6, M.plasterIn, -0.8, 1.2, 0, g); box(1.6, 0.04, 1.6, S({ color: '#b89b74', roughness: 0.6 }), 0, 0.02, 0, g);
    if (bad) { for (let i = 0; i < 26; i++) { const r_ = 0.02 + R() * 0.07; const d = new THREE.Mesh(new THREE.CircleGeometry(r_, 16), S({ color: R() < 0.5 ? '#3c4630' : '#2a2f22', transparent: true, opacity: 0.85 }));
        const onBack = R() < 0.5; const a = R() * 0.55, b = 1.6 + R() * 0.75; if (onBack) d.position.set(-0.75 + a, b, -0.774); else { d.position.set(-0.774, b, -0.75 + a); d.rotation.y = Math.PI / 2; } g.add(d); }
      let px = 0.3, py = 2.35; const cm = S({ color: '#3a3a3a' }); for (let k = 0; k < 8; k++) { const nx = px + (k % 2 ? 0.04 : -0.03), ny = py - 0.16; const s = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, Math.hypot(nx - px, ny - py), 5), cm); s.position.set((px + nx) / 2, (py + ny) / 2, -0.774); s.rotation.z = Math.atan2(nx - px, -(ny - py)); g.add(s); px = nx; py = ny; } }
    return g; };
  corner(-1.0, false); corner(1.0, true);
  return { root, cam: { pos: [0.0, 1.6, 3.6], look: [0.0, 1.3, -0.4], fov: 46 }, focusAt: [0, 1.4, -0.6], anchors: {}, labels: [], update() {} };
}

// ---------------------------------------------------------------- tools: each tool at its own station with an animated action; shots pick a station (o.mode)
export function toolsDemo() {
  const M = mats(); const root = new THREE.Group(); const R = rng(14); const st = {}; const metal = S({ color: '#c9ced4', metalness: 0.9, roughness: 0.3 });
  const yellow = S({ color: '#f2c318', roughness: 0.45 }), dark = S({ color: '#1e2124', roughness: 0.6 }), red = S({ color: '#d63a2a', roughness: 0.5 });
  box(40, 0.04, 6, M.grass, 14, -0.02, 0, root);
  const station = (name, x, cam) => { const g = new THREE.Group(); g.position.x = x; root.add(g); st[name] = { g, cam: { pos: [x + cam[0], cam[1], cam[2]], look: [x + cam[3], cam[4], cam[5]], fov: cam[6] || 40 } }; return g; };
  // total station on a tripod + prism pole + peg
  { const g = station('station', 0, [0.55, 1.5, 1.25, 0.0, 1.3, 0.0, 40]);
    for (let i = 0; i < 3; i++) { const a = i * 2.094; const l = cyl(0.016, 0.016, 1.35, yellow, 8); l.position.set(Math.cos(a) * 0.22, 0.62, Math.sin(a) * 0.22); l.rotation.set(Math.sin(a) * 0.33, 0, -Math.cos(a) * 0.33); g.add(l); }
    const head = new THREE.Group(); head.position.y = 1.32; g.add(head); head.add(Object.assign(box(0.2, 0.26, 0.16, yellow, 0, 0.1, 0, head)));
    const tel = cyl(0.045, 0.045, 0.22, dark, 16); tel.rotation.x = Math.PI / 2; tel.position.set(0, 0.16, 0.08); head.add(tel); box(0.08, 0.06, 0.02, S({ color: '#334', roughness: 0.2 }), 0, 0.08, -0.085, head);
    st.station.head = head; const pole = cyl(0.015, 0.015, 1.8, S({ color: '#e8e8e8' }), 8); pole.position.set(0.0, 0.9, -3.0); g.add(pole);
    const prism = new THREE.Mesh(new THREE.SphereGeometry(0.06, 16, 12), S({ color: '#ffffff', metalness: 0.9, roughness: 0.05 })); prism.position.set(0, 1.85, -3.0); g.add(prism);
    const peg = box(0.05, 0.35, 0.05, red, 0.5, 0.1, 0.5, g); }
  // torch-on bitumen: roll + unrolled sheet + gas torch with flame + molten bead
  { const g = station('torch', 6, [0.9, 0.8, 1.4, 0.2, 0.1, 0.0, 38]);
    box(3, 0.15, 2, M.concrete, 0.5, 0.075, 0, g); box(2.2, 0.008, 1.0, M.membrane, 0.3, 0.155, -0.3, g); box(2.0, 0.008, 1.0, M.membrane, 0.7, 0.16, 0.6, g);
    const roll = cyl(0.12, 0.12, 1.0, M.membrane, 24); roll.rotation.x = Math.PI / 2; roll.position.set(1.7, 0.27, 0.6); g.add(roll);
    const bead = cyl(0.012, 0.012, 2.0, S({ color: '#0b0b0b', roughness: 0.1, metalness: 0.2 }), 8); bead.rotation.z = Math.PI / 2; bead.position.set(0.7, 0.165, 0.1); g.add(bead);
    const wand = cyl(0.015, 0.015, 1.1, metal, 8); wand.position.set(0.0, 0.6, 0.45); wand.rotation.z = 1.0; g.add(wand);
    const noz = cyl(0.05, 0.035, 0.15, metal, 16); noz.position.set(0.46, 0.33, 0.45); noz.rotation.z = 1.0; g.add(noz);
    const flame = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.35, 16, 1, true), glow(3.0, 1.4, 0.3)); flame.position.set(0.66, 0.22, 0.45); flame.rotation.z = 2.1; g.add(flame);
    const core = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.2, 12, 1, true), glow(1.0, 1.8, 3.0)); core.position.set(0.6, 0.25, 0.45); core.rotation.z = 2.1; g.add(core);
    st.torch.flame = flame; st.torch.roll = roll; }
  // first course: red laser line + rubber mallet tapping + spirit level
  { const g = station('laser', 12, [0.9, 0.9, 1.6, 0.0, 0.3, 0.0, 38]); box(3, 0.15, 1.5, M.concrete, 0, 0.075, 0, g); box(2.4, 0.015, 0.4, M.mortar, 0, 0.158, 0, g);
    for (let c = 0; c < 6; c++) box(0.245, 0.245, 0.38, M.block, -0.8 + c * 0.25, 0.29, 0, g);
    box(2.6, 0.004, 0.004, glow(3.0, 0.2, 0.2), 0.0, 0.3, 0.195, g);
    const mallet = new THREE.Group(); const hd = cyl(0.05, 0.05, 0.16, S({ color: '#1a1a1a', roughness: 0.8 }), 16); hd.rotation.z = Math.PI / 2; mallet.add(hd);
    const hdl = cyl(0.014, 0.014, 0.35, M.timber, 8); hdl.position.y = 0.18; mallet.add(hdl); mallet.position.set(0.2, 0.5, 0.05); g.add(mallet); st.laser.mallet = mallet; }
  // mortar roller over the ribs of a block row
  { const g = station('roller', 18, [0.8, 1.0, 1.2, 0.0, 0.4, 0.0, 38]); box(3, 0.15, 1.5, M.concrete, 0, 0.075, 0, g);
    for (let c = 0; c < 6; c++) box(0.245, 0.245, 0.38, M.block, -0.8 + c * 0.25, 0.275, 0, g);
    const layer = box(1.5, 0.003, 0.36, M.mortar, -0.05, 0.4, 0, g); st.roller.layer = layer;
    const roller = new THREE.Group(); box(0.3, 0.1, 0.4, S({ color: '#e05a1a', roughness: 0.5 }), 0, 0.05, 0, roller); const rr = cyl(0.04, 0.04, 0.38, M.mortar, 16); rr.rotation.x = Math.PI / 2; rr.position.set(0.1, -0.01, 0); roller.add(rr);
    const h2 = cyl(0.012, 0.012, 0.6, metal, 8); h2.position.set(-0.3, 0.25, 0); h2.rotation.z = 1.0; roller.add(h2); g.add(roller); st.roller.roller = roller; }
  // foam gun laying two beads on a block row
  { const g = station('foam', 24, [0.8, 1.0, 1.2, 0.0, 0.4, 0.0, 38]); box(3, 0.15, 1.5, M.concrete, 0, 0.075, 0, g);
    for (let c = 0; c < 6; c++) box(0.245, 0.245, 0.38, M.block, -0.8 + c * 0.25, 0.275, 0, g);
    const beads = [cyl(0.012, 0.012, 1, S({ color: '#f2d36b', roughness: 0.8 }), 10), cyl(0.012, 0.012, 1, S({ color: '#f2d36b', roughness: 0.8 }), 10)];
    beads.forEach((b, i) => { b.rotation.z = Math.PI / 2; b.position.set(-0.9, 0.41, i ? 0.09 : -0.09); g.add(b); }); st.foam.beads = beads;
    const gun = new THREE.Group(); const can = cyl(0.033, 0.033, 0.25, S({ color: '#2b6fd6', roughness: 0.4 }), 16); can.position.y = 0.3; gun.add(can);
    const barrel = cyl(0.008, 0.008, 0.4, metal, 8); barrel.rotation.z = 1.2; barrel.position.set(-0.18, 0.1, 0); gun.add(barrel); box(0.04, 0.14, 0.03, dark, 0.02, 0.05, 0, gun); g.add(gun); st.foam.gun = gun; }
  // wall chaser cutting a vertical groove in a block wall, dust
  { const g = station('chaser', 30, [0.6, 1.2, 1.5, 0.0, 1.0, 0.0, 40]); for (let r = 0; r < 8; r++) for (let c = 0; c < 6; c++) box(0.245, 0.245, 0.38, M.block, -0.6 + c * 0.25 + (r % 2) * 0.12, 0.125 + r * 0.25, -0.2, g);
    const groove = box(0.035, 1, 0.03, S({ color: '#3a1c10', roughness: 1 }), 0.1, 0.5, -0.005, g); const groove2 = box(0.035, 1, 0.03, S({ color: '#3a1c10', roughness: 1 }), 0.16, 0.5, -0.005, g); st.chaser.grooves = [groove, groove2];
    const tool = new THREE.Group(); box(0.18, 0.28, 0.14, S({ color: '#2a8a3a', roughness: 0.5 }), 0, 0, 0.1, tool); const disc = cyl(0.09, 0.09, 0.012, metal, 24); disc.rotation.x = Math.PI / 2; disc.position.set(0.03, 0, 0.0); tool.add(disc); g.add(tool); st.chaser.tool = tool;
    const dust = particles(60, 0.012, S({ color: '#d9b49a', roughness: 1, transparent: true, opacity: 0.7 })); g.add(dust); st.chaser.dust = dust; }
  // tacker clipping heating pipe onto the foil-covered boards
  { const g = station('tacker', 36, [0.75, 0.75, 0.95, -0.15, 0.12, -0.05, 40]); box(3, 0.12, 2, M.epsFloor, 0, 0.06, 0, g); box(3, 0.003, 2, M.foil, 0, 0.122, 0, g);
    for (let k = -14; k <= 14; k++) box(0.004, 0.001, 2, dark, k * 0.1, 0.1245, 0, g); for (let k = -9; k <= 9; k++) box(3, 0.001, 0.004, dark, 0, 0.1245, k * 0.1, g);
    const pipes = []; for (let k = 0; k < 4; k++) { const p = cyl(0.016, 0.016, 1, M.ufh, 12); p.rotation.z = Math.PI / 2; p.position.set(0, 0.141, -0.45 + k * 0.3); g.add(p); pipes.push(p); } st.tacker.pipes = pipes;
    const tool = new THREE.Group(); const sh = cyl(0.015, 0.015, 0.9, S({ color: '#e05a1a' }), 8); sh.position.y = 0.45; tool.add(sh); box(0.06, 0.08, 0.04, dark, 0, 0.02, 0, tool); g.add(tool); st.tacker.tool = tool; }
  // notched trowel combing adhesive, a tile pressed in
  { const g = station('notched', 42, [0.3, 0.55, 0.75, 0.0, 0.06, 0.0, 40]); box(3, 0.06, 2, M.screed, 0, 0.03, 0, g);
    const ribs = []; for (let k = 0; k < 9; k++) { const r = box(1, 0.012, 0.012, S({ color: '#c8c2b4', roughness: 1 }), 0, 0.066, -0.2 + k * 0.05, g); ribs.push(r); } st.notched.ribs = ribs;
    const trowel = new THREE.Group(); box(0.28, 0.004, 0.12, metal, 0, 0, 0, trowel); const hh = cyl(0.014, 0.014, 0.12, M.timber, 8); hh.rotation.z = Math.PI / 2; hh.position.set(0, 0.06, 0); trowel.add(hh); trowel.rotation.x = 0.0; trowel.rotation.y = Math.PI / 2; g.add(trowel); st.notched.trowel = trowel;
    const tile = box(0.3, 0.01, 0.3, M.tile, 0.6, 0.08, 0.0, g); st.notched.tile = tile; }
  return { root, stations: st, cam: st.station.cam, anchors: {}, labels: [], bloom: true,
    camFor: (mode) => (st[mode] || st.station).cam,
    update(t, o = {}) { const lt = o.lt ?? 0; const s = st;
      s.station.head.rotation.y = 0.6 * Math.sin(t * 0.8);
      s.torch.flame.scale.set(1 + 0.15 * Math.sin(t * 31), 1 + 0.2 * Math.sin(t * 23), 1); s.torch.roll.rotation.y = 0; s.torch.roll.position.x = 1.7 + 0.25 * Math.sin(lt * 0.5);
      s.laser.mallet.rotation.z = 0.5 + 0.5 * Math.max(0, Math.sin(t * 6));
      const ur = Math.min(0.999, 0.25 + lt * 0.12); s.roller.roller.position.set(-0.8 + 1.5 * ur, 0.42, 0); s.roller.layer.scale.x = Math.max(0.01, ur * 1.5); s.roller.layer.position.x = -0.8 + 0.75 * ur;
      const uf = Math.min(0.999, 0.25 + lt * 0.12); s.foam.beads.forEach(b => { b.scale.y = Math.max(0.01, 1.5 * uf); b.position.x = -0.9 + 0.75 * uf; }); s.foam.gun.position.set(-0.9 + 1.5 * uf, 0.45, 0);
      const uc = Math.min(0.999, 0.3 + lt * 0.1); s.chaser.grooves.forEach(g => { g.scale.y = Math.max(0.01, 1.8 * uc); g.position.y = 0.1 + 0.9 * uc; }); s.chaser.tool.position.set(0.13, 0.1 + 1.8 * uc, 0.05);
      for (let i = 0; i < 60; i++) { const a = (t * 2 + i * 0.37) % 1; setP(s.chaser.dust, i, 0.13 + (Math.sin(i * 7) * 0.4) * a, 0.1 + 1.8 * uc - 0.2 * a, 0.08 + 0.3 * a, (1 - a) * 1.4); } s.chaser.dust.instanceMatrix.needsUpdate = true;
      const ut = Math.min(0.999, 0.4 + lt * 0.1); s.tacker.pipes.forEach((p, k) => { const u = clamp01(ut * 4 - k); p.scale.y = Math.max(0.01, 2.4 * u); p.position.x = -1.2 + 1.2 * u; }); s.tacker.tool.position.set(-1.2 + 2.4 * ((ut * 4) % 1), 0.157, -0.45 + 0.3 * Math.min(3, Math.floor(ut * 4)));
      const un = Math.min(0.999, 0.25 + lt * 0.15); s.notched.ribs.forEach(r => { r.scale.x = Math.max(0.01, un); r.position.x = -0.5 + 0.5 * un; }); s.notched.trowel.position.set(-0.5 + un, 0.09, 0.0); s.notched.tile.position.y = 0.08 + 0.15 * (1 - clamp01((lt - 3) / 0.5));
    } };
}
export const DEMOS = { radon: radonDemo, frost: frostDemo, tilt: tiltDemo, vapour: vapourDemo, window: windowDemo, facade: facadeDemo, corner: cornerDemo, tools: toolsDemo };

// Section close-ups ("cutaways") of the house build-up, with real thicknesses (metres), staircase reveal and label anchors.
// Every builder returns { root, layers: [{id, group, at}], anchors: {id: Vector3}, labels: [{id, text:{en,sk}}], cam, focusAt, ... , update(t, o) }
// update(t, {assemble: 0..1, hl: id}) slides the layers in one by one (assemble) and lights one layer up (hl).
import * as THREE from 'three';
import { rng, cyl } from './util.js';
import { brickMaps, mortarMaps, woodMaps, concreteMaps, beadMaps, woolMaps, gravelMaps } from './tex.js';

const S = (o) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });
const T = (maps, o = {}, bs = 1) => S({ map: maps.map, bumpMap: maps.bump, bumpScale: bs, ...o });
let MM = null;
export function mats() {
  if (MM) return MM;
  MM = {
    soil: T(concreteMaps([122, 92, 62], [3, 3], false), { roughness: 1 }, 2), clay: T(concreteMaps([150, 120, 88], [3, 3], false), { roughness: 1 }, 2),
    grass: S({ color: '#76a84a', roughness: 0.95 }), gravel: T(gravelMaps([3, 3]), { roughness: 1 }, 6),
    concrete: T(concreteMaps([168, 166, 160], [2, 2], true), { roughness: 0.9 }, 1.2), shutter: T(concreteMaps([140, 140, 136], [2, 2], true), { roughness: 0.95 }, 1.5),
    rebar: S({ color: '#6a4a38', metalness: 0.6, roughness: 0.5 }), membrane: S({ color: '#1d1e20', roughness: 0.5 }),
    xps: T(beadMaps([2, 2], '#7fc8e8'), { roughness: 0.7 }, 0.3), eps: T(beadMaps([3, 3], '#f1f0ea'), { roughness: 0.85 }, 0.8), epsFloor: T(beadMaps([3, 3], '#e8e6df'), { roughness: 0.85 }, 0.8),
    impact: S({ color: '#c9b99a', roughness: 1 }), foil: S({ color: '#cfd6dc', roughness: 0.35, metalness: 0.3 }), ufh: S({ color: '#d64a3a', roughness: 0.4 }),
    screed: T(concreteMaps([186, 180, 168], [3, 3], false), { roughness: 0.8 }, 0.6), tile: S({ color: '#d8d2c8', roughness: 0.3 }),
    block: T(brickMaps(300, [176, 92, 58]), { roughness: 0.95 }, 1.2), blockCut: S({ color: '#b8603c', roughness: 0.95 }), mortar: T(mortarMaps([190, 184, 172], [3, 3]), { roughness: 1 }, 1.5),
    lintel: T(brickMaps(305, [190, 110, 72]), { roughness: 0.9 }, 1), timber: T(woodMaps([212, 176, 122], [1, 2], 17), { roughness: 0.75 }, 0.8),
    wool: S({ map: woolMaps([3, 3]).map, roughness: 1 }), plasterboard: S({ color: '#efede8', roughness: 0.9 }), vapour: S({ color: '#6aa9d8', roughness: 0.3 }),
    diffusion: S({ color: '#3a76b8', roughness: 0.6 }), tiles: S({ color: '#a8452c', roughness: 0.55 }), plasterIn: S({ color: '#f3f1ec', roughness: 0.95 }),
    adhesive: S({ color: '#bfbab0', roughness: 1 }), dowel: S({ color: '#f7f7f7', roughness: 0.5 }), basecoat: S({ color: '#a9aca4', roughness: 1 }),
    mesh: S({ color: '#d9de5a', roughness: 0.8 }), primer: S({ color: '#e8e2d6', roughness: 0.9 }), render: S({ color: '#f4efe6', roughness: 0.9 }),
    sky: S({ color: '#d6e6f2', roughness: 1 }), frost: S({ color: '#7fd0ff', emissive: '#2a90ff', emissiveIntensity: 0.6 }),
  };
  return MM;
}
export const box = (w, h, d, m, x, y, z, parent) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
export const D = (en, sk) => ({ en, sk });

// a clay block with its honeycomb of chambers (real holes), size l (x) x d (z) x h (y)
export function clayBlockGeo(l = 0.248, d = 0.38, h = 0.249) {
  const s = new THREE.Shape(); s.moveTo(-l / 2, -d / 2); s.lineTo(l / 2, -d / 2); s.lineTo(l / 2, d / 2); s.lineTo(-l / 2, d / 2); s.closePath();
  const nx = 5, nz = 11, rib = 0.008; const cw = (l - rib * (nx + 1)) / nx, cd = (d - rib * (nz + 1)) / nz;
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const off = (j % 2) * cw * 0.3; const x0 = -l / 2 + rib + i * (cw + rib) + (i === 0 ? off : 0), z0 = -d / 2 + rib + j * (cd + rib);
    const w = cw - (i === 0 ? off : 0) - (i === nx - 1 && j % 2 ? cw * 0.3 : 0); if (w < 0.004) continue;
    const hole = new THREE.Path(); hole.moveTo(x0, z0); hole.lineTo(x0, z0 + cd); hole.lineTo(x0 + w, z0 + cd); hole.lineTo(x0 + w, z0); hole.closePath(); s.holes.push(hole); }
  const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false }); g.rotateX(-Math.PI / 2); g.translate(0, -h / 2, 0); return g;
}

// generic staircase stack: layers along +axis ('z' or 'y'), each layer starts 'step' further right, so every layer's face shows
function stack(root, layers, o) {
  const { x0 = -0.6, x1 = 0.6, along = 'z', base = 0, span0 = -0.4, span1 = 0.4, step = 0.12 } = o;
  let p = base; const out = [];
  layers.forEach((L, k) => {
    const g = new THREE.Group(); root.add(g); const lx0 = x0 + k * step; const th = L.th;
    const lo = p, hi = p + th; p = hi;
    if (L.build) L.build(g, { x0: lx0, x1, lo, hi, s0: span0, s1: span1 });
    else if (along === 'z') box(x1 - lx0, span1 - span0, th, L.m, (lx0 + x1) / 2, (span0 + span1) / 2, (lo + hi) / 2, g);
    else box(x1 - lx0, th, span1 - span0, L.m, (lx0 + x1) / 2, (lo + hi) / 2, (span0 + span1) / 2, g);
    const a = o.anchorEnd ? (along === 'z' ? new THREE.Vector3(x1 + 0.002, span0 + (span1 - span0) * 0.3, (lo + hi) / 2) : new THREE.Vector3(x1 + 0.002, (lo + hi) / 2, span0 + (span1 - span0) * 0.75))
      : (along === 'z' ? new THREE.Vector3(lx0 + step * 0.5, span1 - 0.08 - k * (span1 - span0) * 0.11, (lo + hi) / 2 + 0.002) : new THREE.Vector3(lx0 + step * 0.5, (lo + hi) / 2, span1));
    out.push({ id: L.id, group: g, anchor: L.anchor || a, label: L.label, dir: along, lo, hi });
  });
  return out;
}
function assembleUpdate(layers, t, o = {}) {
  const n = layers.length; const asm = o.assemble ?? 1;
  layers.forEach((L, k) => { const u = Math.max(0, Math.min(1, asm * n - k)); const e = 1 - Math.pow(1 - u, 3);
    L.group.visible = u > 0.001; const off = (1 - e) * 0.5; if (L.dir === 'z') L.group.position.set(0, 0, off); else L.group.position.set(0, off, 0);
    const hl = o.hl === L.id ? (o.hlAmt ?? 0.6) : 0;
    L.group.traverse(c => { if (c.isMesh) { if (!c.userData.base) { c.userData.base = c.material; c.userData.hl = c.material.clone(); }
      if (hl > 0) { c.material = c.userData.hl; c.material.emissive = new THREE.Color('#ffb347'); c.material.emissiveIntensity = hl; } else c.material = c.userData.base; } }); });
}
function result(root, layers, extra) {
  const anchors = {}; for (const L of layers) anchors[L.id] = L.anchor;
  return { ...extra, root, layers, anchors: { ...anchors, ...(extra.anchors || {}) }, labels: layers.filter(L => L.label).map(L => ({ id: L.id, text: L.label })).concat(extra.extraLabels || []),
    update(t, o = {}) { assembleUpdate(layers, t, o); if (extra.anim) extra.anim(t, o); } };
}

// ---------------------------------------------------------------- floor (ground floor, from the slab up)
export function floorSection() {
  const M = mats(); const root = new THREE.Group();
  const pipes = (g, b) => { box(b.x1 - b.x0, b.hi - b.lo, b.s1 - b.s0, M.screed, (b.x0 + b.x1) / 2, (b.lo + b.hi) / 2, (b.s0 + b.s1) / 2, g); };
  const layers = stack(root, [
    { id: 'slab', th: 0.15, m: M.concrete, label: D('CONCRETE SLAB · 15 cm', 'BETÓNOVÁ DOSKA · 15 cm') },
    { id: 'membrane', th: 0.006, m: M.membrane, label: D('WATERPROOFING · RADON', 'HYDROIZOLÁCIA · RADÓN') },
    { id: 'insulation', th: 0.12, m: M.epsFloor, label: D('THERMAL INSULATION · 12 cm', 'TEPELNÁ IZOLÁCIA · 12 cm') },
    { id: 'foil', th: 0.003, m: M.foil, label: D('FOIL', 'FÓLIA') },
    { id: 'ufh', th: 0.018, label: D('UNDERFLOOR HEATING', 'PODLAHOVÉ KÚRENIE'), build: (g, b) => { for (let z = b.s0 + 0.08; z < b.s1; z += 0.15) { const p = cyl(0.008, 0.008, b.x1 - b.x0, M.ufh, 14); p.rotation.z = Math.PI / 2; p.position.set((b.x0 + b.x1) / 2, b.lo + 0.009, z); g.add(p); } } },
    { id: 'screed', th: 0.047, m: M.screed, label: D('SCREED · ≥ 45 mm over pipes', 'POTER · ≥ 45 mm nad rúrkami') },
    { id: 'finish', th: 0.012, m: M.tile, label: D('TILES', 'DLAŽBA') },
  ], { x0: -0.7, x1: 0.75, along: 'y', base: 0, span0: -0.5, span1: 0.5, step: 0.19, anchorEnd: true });
  // wall behind with plaster and the foam edge strip
  const wall = new THREE.Group(); root.add(wall);
  box(1.6, 0.9, 0.3, M.block, 0.0, 0.45 + 0.156, -0.65, wall); box(1.6, 0.9, 0.015, M.plasterIn, 0.0, 0.45 + 0.156, -0.4925, wall);
  box(1.6, 0.2, 0.01, M.impact, 0.0, 0.156 + 0.1, -0.48, wall);
  const ground = new THREE.Group(); root.add(ground); box(1.6, 0.3, 1.0, M.gravel, 0.0, -0.15, 0.0, ground);
  return result(root, layers, { cam: { pos: [1.75, 0.6, 1.15], look: [0.1, 0.12, 0.0], fov: 36 }, focusAt: [0.6, 0.2, 0.3], anchors: { edge: new THREE.Vector3(-0.3, 0.33, -0.475) },
    extraLabels: [{ id: 'edge', text: D('EDGE STRIP', 'OKRAJOVÝ PÁS') }], title: D('FLOOR', 'PODLAHA') });
}

// ---------------------------------------------------------------- roof slope (from the inside out), shown on a tilted slab
export function roofSection() {
  const M = mats(); const root = new THREE.Group(); const tilt = new THREE.Group(); tilt.rotation.x = -0.35; root.add(tilt);
  const rafters = (g, b) => { for (let x = -0.55; x < b.x1; x += 0.6) if (x + 0.04 > b.x0) box(Math.min(0.08, b.x1 - Math.max(x - 0.04, b.x0)), b.hi - b.lo, b.s1 - b.s0, M.timber, Math.max(x, b.x0 + 0.04), (b.lo + b.hi) / 2, (b.s0 + b.s1) / 2, g);
    for (let x = -0.55; x < b.x1; x += 0.6) { const a = Math.max(x + 0.04, b.x0), c = Math.min(x + 0.56, b.x1); if (c - a > 0.02) box(c - a, b.hi - b.lo - 0.004, b.s1 - b.s0, M.wool, (a + c) / 2, (b.lo + b.hi) / 2, (b.s0 + b.s1) / 2, g); } };
  const counter = (g, b) => { for (let x = -0.55; x < b.x1; x += 0.6) if (x > b.x0) box(0.05, b.hi - b.lo, b.s1 - b.s0, M.timber, x, (b.lo + b.hi) / 2, (b.s0 + b.s1) / 2, g); };
  const battens = (g, b) => { for (let z = b.s0 + 0.08; z < b.s1; z += 0.33) box(b.x1 - b.x0, b.hi - b.lo, 0.05, M.timber, (b.x0 + b.x1) / 2, (b.lo + b.hi) / 2, z, g); };
  const tiles = (g, b) => { for (let z = b.s0 + 0.12, r = 0; z < b.s1 + 0.1; z += 0.33, r++) { const t = box(b.x1 - b.x0, 0.022, 0.38, r % 2 ? M.tiles : new THREE.MeshStandardMaterial({ color: '#8e3a26', roughness: 0.55 }), (b.x0 + b.x1) / 2, b.lo + 0.02, z, g); t.rotation.x = 0.08; } };
  const layers = stack(tilt, [
    { id: 'plasterboard', th: 0.0125, m: M.plasterboard, label: D('1 · PLASTERBOARD', '1 · SADROKARTÓN') },
    { id: 'vapour', th: 0.003, m: M.vapour, label: D('2 · VAPOUR BARRIER', '2 · PAROZÁBRANA') },
    { id: 'woolUnder', th: 0.06, m: M.wool, label: D('3 · INSULATION UNDER RAFTERS', '3 · IZOLÁCIA POD KROKVAMI') },
    { id: 'rafters', th: 0.2, label: D('3 · BETWEEN RAFTERS · ≈ 20 cm', '3 · MEDZI KROKVAMI · ≈ 20 cm'), build: rafters },
    { id: 'diffusion', th: 0.003, m: M.diffusion, label: D('4 · DIFFUSION MEMBRANE', '4 · DIFÚZNA FÓLIA') },
    { id: 'counter', th: 0.05, label: D('5 · COUNTER-BATTENS · AIR GAP', '5 · KONTRALATY · VZDUCHOVÁ MEDZERA'), build: counter },
    { id: 'battens', th: 0.03, label: D('6 · BATTENS', '6 · LATY'), build: battens },
    { id: 'tiles', th: 0.045, label: D('7 · TILES', '7 · ŠKRIDLY'), build: tiles },
  ], { x0: -0.8, x1: 0.9, along: 'y', base: 0, span0: -0.7, span1: 0.7, step: 0.2, anchorEnd: true });
  // the anchors live inside the tilted group: convert to world when asked
  for (const L of layers) { L.anchor = L.anchor.clone(); L._local = true; }
  const r = result(root, layers, { cam: { pos: [2.0, 0.85, 1.25], look: [0.2, 0.05, 0.0], fov: 38 }, focusAt: [0.8, 0.15, 0.3], title: D('ROOF', 'STRECHA') });
  tilt.updateMatrixWorld(true); for (const k in r.anchors) r.anchors[k] = r.anchors[k].clone().applyMatrix4(tilt.matrixWorld);
  return r;
}

// ---------------------------------------------------------------- ETICS facade (from the masonry outwards), wall seen from outside
export function eticsSection() {
  const M = mats(); const root = new THREE.Group();
  const blocks = (g, b) => { const geo = clayBlockGeo(); const im = new THREE.InstancedMesh(geo, M.blockCut, 40); let k = 0; const m4 = new THREE.Matrix4();
    for (let r = 0; r < 4; r++) for (let c = 0; c < 9; c++) { const x = -0.88 + c * 0.249 - (r % 2) * 0.124; if (x > b.x1 - 0.12 || x < b.x0 + 0.1) continue; m4.makeTranslation(x, -0.5 + r * 0.25 + 0.125, (b.lo + b.hi) / 2); im.setMatrixAt(k++, m4); }
    im.count = k; im.castShadow = im.receiveShadow = true; g.add(im); };
  const dabs = (g, b) => { for (const [x, y] of [[b.x0 + 0.13, 0.22], [b.x0 + 0.13, -0.22], [b.x0 + 0.13, 0.0]]) { const d = cyl(0.06, 0.06, b.hi - b.lo, M.adhesive, 20); d.rotation.x = Math.PI / 2; d.position.set(x, y, (b.lo + b.hi) / 2); g.add(d); }
    box(Math.max(0.01, b.x1 - b.x0), 0.05, b.hi - b.lo, M.adhesive, (b.x0 + b.x1) / 2, 0.47, (b.lo + b.hi) / 2, g); box(Math.max(0.01, b.x1 - b.x0), 0.05, b.hi - b.lo, M.adhesive, (b.x0 + b.x1) / 2, -0.47, (b.lo + b.hi) / 2, g); };
  const boards = (g, b) => { box(b.x1 - b.x0, 1.0, b.hi - b.lo, M.eps, (b.x0 + b.x1) / 2, 0, (b.lo + b.hi) / 2, g); };
  const dowels = (g, b) => { for (const [x, y] of [[b.x0 + 0.13, 0.25], [b.x0 + 0.13, -0.25]]) { const p = cyl(0.03, 0.03, 0.006, M.dowel, 20); p.rotation.x = Math.PI / 2; p.position.set(x, y, b.lo + 0.003); g.add(p); const s = cyl(0.005, 0.005, 0.24, M.dowel, 8); s.rotation.x = Math.PI / 2; s.position.set(x, y, b.lo - 0.12); g.add(s); } };
  const mesh = (g, b) => { box(b.x1 - b.x0, 1.0, b.hi - b.lo, M.basecoat, (b.x0 + b.x1) / 2, 0, (b.lo + b.hi) / 2, g);
    for (let x = b.x0 + 0.02; x < b.x1; x += 0.04) box(0.003, 1.0, 0.002, M.mesh, x, 0, b.hi + 0.001, g); for (let y = -0.48; y < 0.5; y += 0.04) box(b.x1 - b.x0, 0.003, 0.002, M.mesh, (b.x0 + b.x1) / 2, y, b.hi + 0.001, g); };
  const layers = stack(root, [
    { id: 'blocks', th: 0.38, label: D('CLAY BLOCK WALL', 'MURIVO Z TEHÁL'), build: blocks },
    { id: 'adhesive', th: 0.01, label: D('ADHESIVE: EDGE STRIP + DABS', 'LEPIDLO: PÁS PO OBVODE + TERČE'), build: dabs },
    { id: 'boards', th: 0.15, label: D('INSULATION BOARDS · 15–20 cm', 'IZOLAČNÉ DOSKY · 15–20 cm'), build: boards },
    { id: 'dowels', th: 0.0, label: D('DOWELS · 6 PER m²', 'KOTVY · 6 NA m²'), build: dowels },
    { id: 'basecoat', th: 0.008, label: D('BASE COAT + MESH', 'STIERKA + SIEŤKA'), build: mesh },
    { id: 'primer', th: 0.004, m: M.primer, label: D('PRIMER', 'PENETRÁCIA') },
    { id: 'render', th: 0.006, m: M.render, label: D('THIN RENDER', 'TENKOVRSTVOVÁ OMIETKA') },
  ], { x0: -1.0, x1: 1.0, along: 'z', base: 0, span0: -0.5, span1: 0.5, step: 0.27 });
  return result(root, layers, { cam: { pos: [-0.55, 0.75, 2.5], look: [0.15, 0.05, 0.1], fov: 40 }, focusAt: [0.2, 0.0, 0.3], title: D('FACADE INSULATION', 'ZATEPLENIE') });
}

// ---------------------------------------------------------------- foundation, radon membrane and XPS (soil cross-section)
// The cut face is x = +W/2 (camera looks at it from +x). z > 0 outside, z < 0 inside; outer face of the base at z = 0.
export function foundationSection() {
  const M = mats(); const root = new THREE.Group(); const W = 1.2;
  const L = []; const lay = (id, label, build) => { const g = new THREE.Group(); root.add(g); build(g); L.push({ id, group: g, label, dir: 'y' }); return g; };
  const R = (z0, z1, y0, y1, m, g, x0 = -W / 2, x1 = W / 2) => box(x1 - x0, y1 - y0, z1 - z0, m, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, g);
  const bar = (y, z, g, r = 0.008) => { const c = cyl(r, r, W + 0.004, M.rebar, 10); c.rotation.z = Math.PI / 2; c.position.set(0, y, z); g.add(c); };
  lay('soil', D('SOIL', 'ZEMINA'), g => { R(-1.3, 1.6, -1.7, -1.0, M.clay, g); R(-1.3, -0.45, -1.0, -0.25, M.clay, g); R(-0.45, -0.3, -0.55, -0.25, M.clay, g);
    R(0.6, 1.6, -1.0, -0.3, M.clay, g); R(0.6, 1.6, -0.3, -0.03, M.soil, g); R(0.6, 1.6, -0.03, 0, M.grass, g); });
  lay('strip', D('FOUNDATION STRIP · ≥ 0.8 m deep', 'ZÁKLADOVÝ PÁS · hĺbka ≥ 0,8 m'), g => { R(-0.45, 0.15, -1.0, -0.55, M.concrete, g);
    for (const [y, z] of [[-0.93, -0.38], [-0.93, 0.08], [-0.62, -0.38], [-0.62, 0.08]]) bar(y, z, g); });
  lay('base', D('SHUTTERING BLOCKS + CONCRETE', 'DEBNIACE TVÁRNICE + BETÓN'), g => { for (let k = 0; k < 3; k++) { const y0 = -0.55 + k * 0.25; R(-0.3, 0, y0 + 0.002, y0 + 0.248, M.shutter, g); R(-0.26, -0.04, y0 + 0.002, y0 + 0.248, M.concrete, g, W / 2 - 0.002, W / 2 + 0.002); }
    for (const z of [-0.2, -0.1]) { const r = cyl(0.007, 0.007, 0.9, M.rebar, 8); r.position.set(W / 2 - 0.05, -0.2, z); g.add(r); } });
  lay('gravel', D('COMPACTED GRAVEL', 'ZHUTNENÝ ŠTRK'), g => R(-1.3, -0.3, -0.25, 0.05, M.gravel, g));
  lay('slab', D('CONCRETE SLAB', 'BETÓNOVÁ DOSKA'), g => { R(-1.3, -0.3, 0.05, 0.2, M.concrete, g); for (let z = -1.25; z < -0.3; z += 0.15) bar(0.1, z, g, 0.004); });
  lay('membrane', D('WATERPROOFING = RADON BARRIER', 'HYDROIZOLÁCIA = PROTIRADÓNOVÁ'), g => { R(-1.3, 0.006, 0.2, 0.207, M.membrane, g); R(0, 0.006, -0.3, 0.207, M.membrane, g); });
  lay('xps', D('XPS · CLOSED CELLS', 'XPS · UZAVRETÉ BUNKY'), g => R(0.006, 0.156, -0.55, 0.5, M.xps, g));
  lay('backfill', D('BACKFILL', 'ZÁSYP'), g => { R(0.156, 0.6, -1.0, -0.03, M.soil, g); R(0.15, 0.156, -1.0, -0.55, M.soil, g); R(0.156, 0.6, -0.03, 0, M.grass, g); });
  lay('floor', D('FLOOR LAYERS', 'VRSTVY PODLAHY'), g => { R(-1.3, -0.38, 0.207, 0.327, M.epsFloor, g); R(-1.3, -0.38, 0.327, 0.392, M.screed, g); R(-1.3, -0.38, 0.392, 0.402, M.tile, g); });
  lay('wall', D('FIRST ROW · min. 10 mm MORTAR', 'PRVÝ RAD · min. 10 mm MALTY'), g => { R(-0.38, 0, 0.207, 0.222, M.mortar, g); for (let k = 0; k < 3; k++) R(-0.38, 0, 0.224 + k * 0.25, 0.47 + k * 0.25, M.block, g);
    R(-0.395, -0.38, 0.402, 0.972, M.plasterIn, g); R(0, 0.15, 0.5, 0.972, M.eps, g); R(0.15, 0.155, 0.5, 0.972, M.render, g); R(0.156, 0.161, 0.0, 0.5, M.render, g); });
  lay('frost', D('FROST LINE · 0.8 m', 'HRANICA ZAMŔZANIA · 0,8 m'), g => { for (let z = 0.2; z < 1.6; z += 0.12) R(z, z + 0.07, -0.81, -0.79, M.frost, g, W / 2, W / 2 + 0.006); });
  const X = W / 2 + 0.005;
  const anchors = { soil: new THREE.Vector3(X, -1.3, 0.9), strip: new THREE.Vector3(X, -0.78, -0.15), base: new THREE.Vector3(X, -0.3, -0.15), gravel: new THREE.Vector3(X, -0.1, -0.9),
    slab: new THREE.Vector3(X, 0.12, -0.8), membrane: new THREE.Vector3(X, 0.204, -0.6), xps: new THREE.Vector3(X, 0.1, 0.08), backfill: new THREE.Vector3(X, -0.5, 0.4),
    floor: new THREE.Vector3(X, 0.3, -0.9), wall: new THREE.Vector3(X, 0.215, -0.19), frost: new THREE.Vector3(X, -0.8, 1.2) };
  for (const l of L) l.anchor = anchors[l.id];
  return result(root, L, { cam: { pos: [3.4, -0.15, 0.35], look: [0.0, -0.32, 0.12], fov: 46 }, focusAt: [W / 2, -0.3, 0.0], title: D('FOUNDATIONS', 'ZÁKLADY') });
}

// ---------------------------------------------------------------- wall: honeycomb blocks, lintel over a window, ring beam with cage + EPS strip
export function wallSection() {
  const M = mats(); const root = new THREE.Group(); const geo = clayBlockGeo();
  const L = []; const lay = (id, label, build) => { const g = new THREE.Group(); root.add(g); build(g); L.push({ id, group: g, label, dir: 'y' }); return g; };
  const op = [-0.35, 0.65]; const top = 0.015 + 9 * 0.25;
  lay('mortar', D('LEVELLING MORTAR · min. 10 mm', 'VYROVNÁVACIA MALTA · min. 10 mm'), g => box(2.3, 0.015, 0.38, M.mortar, 0, 0.0075, 0, g));
  lay('blocks', D('CLAY BLOCKS · 1 mm JOINTS', 'TEHLY · ŠKÁRY 1 mm'), g => { const im = new THREE.InstancedMesh(geo, M.block, 120); let k = 0; const m4 = new THREE.Matrix4();
    for (let r = 0; r < 9; r++) for (let c = 0; c < 10; c++) { const x = -1.0 + c * 0.249 + (r % 2) * 0.124; if (x > 1.12) continue; const y = 0.015 + r * 0.25 + 0.1245;
      if (r >= 3 && r < 8 && x + 0.124 > op[0] && x - 0.124 < op[1]) continue; if (r === 8 && x > 0.75) continue; m4.makeTranslation(x, y, 0); im.setMatrixAt(k++, m4); }
    im.count = k; im.castShadow = im.receiveShadow = true; g.add(im); });
  lay('lintel', D('LINTEL · bearing ≥ 125 mm', 'PREKLAD · uloženie ≥ 125 mm'), g => { for (let j = 0; j < 4; j++) { box(op[1] - op[0] + 0.25, 0.238, 0.07, M.lintel, (op[0] + op[1]) / 2, 0.015 + 8 * 0.25 - 0.13, -0.14 + j * 0.093, g); } });
  // ring beam only over the left part, so the cage and the honeycomb of the top course stay visible on the right
  lay('ringstrip', D('INSULATION STRIP', 'PÁS IZOLÁCIE'), g => box(0.75, 0.25, 0.1, M.eps, -0.75, top + 0.125, 0.14, g));
  lay('cage', D('REBAR CAGE', 'VÝSTUŽ VENČEKA'), g => { for (const [y, z] of [[0.05, -0.1], [0.05, 0.05], [0.2, -0.1], [0.2, 0.05]]) { const r = cyl(0.007, 0.007, 1.7, M.rebar, 8); r.rotation.z = Math.PI / 2; r.position.set(-0.27, top + y, z); g.add(r); }
    for (let x = -1.05; x < 0.55; x += 0.2) { box(0.01, 0.18, 0.01, M.rebar, x, top + 0.125, -0.1, g); box(0.01, 0.18, 0.01, M.rebar, x, top + 0.125, 0.05, g); box(0.01, 0.01, 0.16, M.rebar, x, top + 0.05, -0.025, g); box(0.01, 0.01, 0.16, M.rebar, x, top + 0.2, -0.025, g); } });
  lay('ring', D('RING BEAM · REINFORCED CONCRETE', 'VENČEK · ŽELEZOBETÓN'), g => box(1.0, 0.25, 0.28, M.concrete, -0.62, top + 0.125, -0.05, g));
  const anchors = { mortar: new THREE.Vector3(1.0, 0.008, 0.19), blocks: new THREE.Vector3(0.95, 1.0, 0.19), lintel: new THREE.Vector3(0.15, 1.9, 0.19), ringstrip: new THREE.Vector3(-0.6, top + 0.2, 0.19),
    cage: new THREE.Vector3(0.35, top + 0.2, 0.05), ring: new THREE.Vector3(-0.25, top + 0.15, 0.09) };
  for (const l of L) l.anchor = anchors[l.id];
  return result(root, L, { cam: { pos: [2.0, 3.0, 2.7], look: [0.05, 1.45, 0.0], fov: 46 }, focusAt: [0.2, 1.6, 0.2], title: D('WALLS', 'STENY') });
}
export const SECTIONS = { floor: floorSection, roof: roofSection, etics: eticsSection, foundation: foundationSection, wall: wallSection };

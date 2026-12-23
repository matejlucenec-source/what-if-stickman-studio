// A modern Central-European masonry family house (1.5 storeys) that builds up stage by stage and can be cut open.
// Everything is made of axis-aligned boxes in x (some rotated about the x axis for the roof), registered as "parts" with
// {stage, order, id}. update(P) shows the parts whose stage progress has passed their order (with a short drop-in),
// setCut(c) clips the whole house at x <= c by shrinking the boxes, so the cut faces are real, solid faces (clean section),
// highlight(id, a) makes all parts of one layer glow, anchor(id) gives a 3D point for a label.
// Levels (m): terrain 0, trench bottom -1.0, strip -1.0..-0.55, shuttering-block base -0.55..0.20, gravel -0.25..0.05,
// slab 0.05..0.20, membrane 0.20, floor layers 0.205..0.40, clay blocks 0.38 m (11 courses) to 2.96, ring beam + ceiling 2.96..3.21,
// knee wall 3 courses, top ring beam to 4.17, wall plate, rafters 40 degrees, ETICS 0.15 m, XPS plinth 0.15 m.
import * as THREE from 'three';
import { rng, mat, sphere, cyl } from './util.js';
import { brickMaps, mortarMaps, woodMaps, concreteMaps, flakeMaps, beadMaps, woolMaps, gravelMaps, chamberMaps } from './tex.js';
import { excavator, tree, worker } from './props.js';

export const DIM = { L: 11.0, B: 8.6, T: 0.38, E: 0.15, PITCH: 40 * Math.PI / 180 };
const { L, B, T, E } = DIM; const HLx = L / 2, HBz = B / 2;
const Y = { trench: -1.0, stripTop: -0.55, baseTop: 0.20, gravel0: -0.25, gravel1: 0.05, slab1: 0.20, course0: 0.22, CH: 0.249, NC: 11 };
Y.wallTop = Y.course0 + Y.NC * Y.CH; Y.ringTop = Y.wallTop + 0.25; Y.knee0 = Y.ringTop + 0.012; Y.kneeTop = Y.knee0 + 3 * Y.CH; Y.ring2Top = Y.kneeTop + 0.2;
Y.plate = Y.ring2Top + 0.14;
const TAN = Math.tan(DIM.PITCH);
Y.ridge = Y.plate + (HBz - T / 2) * TAN;            // rafter underside at the ridge
export { Y };

// ---------------------------------------------------------------- materials
const M = {};
function mats() {
  if (M.done) return M; M.done = 1;
  const S = (o) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });
  const tex = (maps, o = {}, bs = 1) => S({ map: maps.map, bumpMap: maps.bump, bumpScale: bs, ...o });
  M.soil = tex(concreteMaps([122, 92, 62], [1, 1], false), { roughness: 1 }, 2); M.soilDeep = tex(concreteMaps([104, 80, 58], [1, 1], false), { roughness: 1 }, 2);
  M.clay = tex(concreteMaps([150, 120, 88], [1, 1], false), { roughness: 1 }, 2);
  M.grass = S({ color: '#76a84a', roughness: 0.95 });
  M.gravel = tex(gravelMaps([1, 1]), { roughness: 1 }, 6);
  M.concrete = tex(concreteMaps([168, 166, 160], [1, 1], true), { roughness: 0.9 }, 1.2);
  M.concreteFresh = new THREE.MeshPhysicalMaterial({ color: '#8a8883', roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.3 });
  M.shutter = tex(concreteMaps([140, 140, 136], [1, 1], true), { roughness: 0.95 }, 1.5);
  M.rebar = S({ color: '#6a4a38', metalness: 0.6, roughness: 0.55 });
  M.membrane = S({ color: '#1d1e20', roughness: 0.55, metalness: 0.05 });
  M.xps = tex(beadMaps([1, 1], '#7fc8e8'), { roughness: 0.7 }, 0.3);
  M.eps = tex(beadMaps([1, 1], '#f1f0ea'), { roughness: 0.85 }, 0.8);
  M.epsFloor = tex(beadMaps([1, 1], '#e8e6df'), { roughness: 0.85 }, 0.8);
  M.impact = S({ color: '#c9b99a', roughness: 1 });
  M.foil = S({ color: '#cfd6dc', roughness: 0.4, metalness: 0.3 });
  M.screed = tex(concreteMaps([186, 180, 168], [1, 1], false), { roughness: 0.8 }, 0.6);
  M.tile = S({ color: '#d8d2c8', roughness: 0.35 }); M.wood = tex(woodMaps([190, 150, 105], [1, 1], 21), { roughness: 0.55 }, 0.4);
  M.mortar = tex(mortarMaps([190, 184, 172], [1, 1]), { roughness: 1 }, 1.5);
  const blockSide = tex(brickMaps(300, [176, 92, 58]), { roughness: 0.95 }, 1.2);
  const blockTop = S({ map: honeycombTex(), roughness: 0.95 });
  const blockEnd = S({ map: chamberMaps().map, roughness: 0.95 });
  M.block = [blockEnd, blockEnd, blockTop, blockTop, blockSide, blockSide];   // x faces = cut ends (whole-house section shows the chambers)
  M.blockCut = S({ map: honeycombTex(), roughness: 0.95 });
  M.lintel = tex(brickMaps(305, [190, 110, 72]), { roughness: 0.9 }, 1);
  M.timber = tex(woodMaps([212, 176, 122], [1, 1], 17), { roughness: 0.75 }, 0.8);
  M.plate = tex(woodMaps([190, 150, 96], [1, 1], 19), { roughness: 0.8 }, 0.8);
  M.wool = S({ map: woolMaps([1, 1]).map, roughness: 1 });
  M.plasterboard = S({ color: '#efede8', roughness: 0.9 });
  M.vapour = S({ color: '#6aa9d8', roughness: 0.3, transparent: true, opacity: 0.85 });
  M.diffusion = S({ color: '#3a76b8', roughness: 0.6 });
  M.tiles = S({ color: '#a8452c', roughness: 0.55 }); M.tilesDark = S({ color: '#8e3a26', roughness: 0.55 });
  M.gutter = S({ color: '#6b6f74', metalness: 0.8, roughness: 0.35, side: THREE.DoubleSide });
  M.plasterIn = S({ color: '#f3f1ec', roughness: 0.95 });
  M.adhesive = S({ color: '#bfbab0', roughness: 1 });
  M.dowel = S({ color: '#f5f5f5', roughness: 0.6 });
  M.basecoat = S({ color: '#a9aca4', roughness: 1 }); M.mesh = S({ color: '#e0e46a', roughness: 0.8, transparent: true, opacity: 0.85 });
  M.render = S({ color: '#f4efe6', roughness: 0.9 });
  M.frame = S({ color: '#3b4046', roughness: 0.45 }); M.glass = new THREE.MeshPhysicalMaterial({ color: '#8fb3c8', roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.5 });
  M.tapeIn = S({ color: '#2a2c30', roughness: 0.6 }); M.tapeOut = S({ color: '#c9ccc4', roughness: 0.8 }); M.foam = S({ color: '#f2d36b', roughness: 0.9 });
  M.conduit = S({ color: '#8f969d', roughness: 0.5 }); M.box = S({ color: '#e7a63a', roughness: 0.5 });
  M.water = S({ color: '#2f6fd1', roughness: 0.4 }); M.hot = S({ color: '#d1403a', roughness: 0.4 }); M.sewer = S({ color: '#d0702e', roughness: 0.5 });
  M.ufh = S({ color: '#d64a3a', roughness: 0.4 });
  M.string = S({ color: '#ff7a1a', roughness: 0.6, emissive: '#5a2000', emissiveIntensity: 0.4 });
  M.board = tex(woodMaps([210, 172, 118], [1, 1], 23, true), { roughness: 0.85 }, 1);
  return M;
}
function honeycombTex() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#b8603c'; x.fillRect(0, 0, 512, 512);
  x.fillStyle = '#5a2a18'; const nx = 7, ny = 13;
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const w = 512 / nx, h = 512 / ny; const off = (i % 2) * h / 2; x.fillRect(i * w + w * 0.18, (j * h + off) % 512 + h * 0.2, w * 0.64, h * 0.6); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// box geometry whose UVs are in metres / tile, so textures keep their scale on big and small boxes
function boxGeo(w, h, d, tile = 1) {
  const g = new THREE.BoxGeometry(1, 1, 1); const uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / tile, uv.getY(i) * dims[f][1] / tile); }
  return g;
}

export function buildHouseSteps(opts = {}) {
  mats(); const R = rng(7);
  const root = new THREE.Group(); const parts = []; const anchors = {}; const byId = {};
  // part: a box (w x h x d) at centre (x,y,z) inside parent; stage/order decide when it appears
  function part(parent, w, h, d, m, x, y, z, o = {}) {
    const mesh = new THREE.Mesh(o.geo || boxGeo(w, h, d, o.tile || 1), m); mesh.scale.set(w, h, d); mesh.position.set(x, y, z);
    if (o.rx) mesh.rotation.x = o.rx; mesh.castShadow = o.cast !== false; mesh.receiveShadow = true; parent.add(mesh);
    const p = { mesh, w, x, stage: o.stage || 'always', order: o.order ?? 0, id: o.id, drop: o.drop ?? 0.4, y, mat: m };
    parts.push(p); if (o.id) (byId[o.id] = byId[o.id] || []).push(p);
    return p;
  }
  const add = (o) => { root.add(o); return o; };

  // ------------------------------------------------ ground with the excavation (soil volumes, so the cut shows the soil)
  const SO = 15, D = 2.2;                       // ground half size, soil depth
  const tx0 = -HLx - 0.25, tx1 = HLx + 0.25, tz0 = -HBz - 0.25, tz1 = HBz + 0.25;   // outer edge of the trench
  const ix0 = -HLx + 0.55, ix1 = HLx - 0.55, iz0 = -HBz + 0.55, iz1 = HBz - 0.55;   // inner edge of the trench
  const soilBox = (x0, x1, y0, y1, z0, z1, m, o = {}) => part(root, x1 - x0, y1 - y0, z1 - z0, m, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, { tile: 2, ...o });
  // outer soil (4 boxes around the pit) with grass on top
  for (const [x0, x1, z0, z1] of [[-SO, SO, -SO, tz0], [-SO, SO, tz1, SO], [-SO, tx0, tz0, tz1], [tx1, SO, tz0, tz1]]) {
    soilBox(x0, x1, -D, -0.35, z0, z1, M.clay); soilBox(x0, x1, -0.35, -0.03, z0, z1, M.soil); soilBox(x0, x1, -0.03, 0, z0, z1, M.grass, { cast: false });
  }
  // under the trench and the inner island
  soilBox(tx0, tx1, -D, Y.trench, tz0, tz1, M.clay);
  soilBox(ix0, ix1, Y.trench, Y.gravel0, iz0, iz1, M.clay);
  // topsoil that is still there before excavation (hidden by the dig stage)
  const topsoil = [soilBox(tx0, tx1, Y.trench, -0.03, tz0, iz0, M.soil, { stage: 'undig', order: 0.0 }), soilBox(tx0, tx1, Y.trench, -0.03, iz1, tz1, M.soil, { stage: 'undig', order: 0.25 }),
    soilBox(tx0, ix0, Y.trench, -0.03, iz0, iz1, M.soil, { stage: 'undig', order: 0.5 }), soilBox(ix1, tx1, Y.trench, -0.03, iz0, iz1, M.soil, { stage: 'undig', order: 0.75 }),
    soilBox(ix0, ix1, Y.gravel0, -0.03, iz0, iz1, M.soil, { stage: 'undig', order: 0.9 })];
  for (const [x0, x1, z0, z1] of [[tx0, tx1, tz0, tz1]]) soilBox(x0, x1, -0.03, 0, z0, z1, M.grass, { stage: 'undig', order: 0.99, cast: false });
  anchors.frost = new THREE.Vector3(tx1 + 0.8, -0.8, 0);

  // ------------------------------------------------ 1 site: batter boards (lavičky), strings, pegs
  const site = new THREE.Group(); add(site); const off = 1.8;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const cx = sx * (HLx + off), cz = sz * (HBz + off);
    for (const [a, b] of [[[cx, cz], [cx - sx * 1.6, cz]], [[cx, cz], [cx, cz - sz * 1.6]]]) {
      const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, len = Math.hypot(b[0] - a[0], b[1] - a[1]) + 0.1; const alongX = Math.abs(b[0] - a[0]) > 0.1;
      part(site, alongX ? len : 0.05, 0.2, alongX ? 0.05 : len, M.board, mx, 0.75, mz, { stage: 'site', order: 0.1, id: 'boards' });
      for (const p of [a, b]) part(site, 0.1, 1.0, 0.1, M.board, p[0], 0.4, p[1], { stage: 'site', order: 0.05, id: 'boards' });
    }
  }
  const strY = 0.83;
  for (const sz of [-1, 1]) part(site, L + 2 * off, 0.022, 0.022, M.string, 0, strY, sz * HBz, { stage: 'site', order: 0.4, id: 'strings', cast: false });
  for (const sx of [-1, 1]) part(site, 0.022, 0.022, B + 2 * off, M.string, sx * HLx, strY, 0, { stage: 'site', order: 0.45, id: 'strings', cast: false });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) part(site, 0.05, 0.3, 0.05, M.string, sx * HLx, 0.1, sz * HBz, { stage: 'site', order: 0.2, id: 'pegs' });
  anchors.boards = new THREE.Vector3(HLx + off, 0.8, HBz + off); anchors.strings = new THREE.Vector3(HLx - 2, strY, HBz);

  // ------------------------------------------------ 3 foundation strips + rebar + shuttering-block base
  const ring = (fn) => {      // run fn for the four wall lines: (x0,x1,z0,z1 of a strip centred d inside the outer face, w wide)
    fn('S'); fn('N'); fn('W'); fn('E');
  };
  const lineBox = (side, dIn, w, y0, y1, m, o) => {   // a band that runs along one wall line, dIn = centre distance inside outer face
    const c = side === 'S' ? HBz - dIn : side === 'N' ? -HBz + dIn : side === 'E' ? HLx - dIn : -HLx + dIn;
    if (side === 'S' || side === 'N') return part(root, L - 2 * dIn + w, y1 - y0, w, m, 0, (y0 + y1) / 2, c, o);
    return part(root, w, y1 - y0, B - 2 * dIn - w, m, c, (y0 + y1) / 2, 0, o);
  };
  ring(s => lineBox(s, 0.15, 0.6, Y.trench, Y.stripTop, M.concrete, { stage: 'strip', order: 0.3, id: 'strip', tile: 1 }));
  // rebar in the strips (visible before the pour): 4 bars per strip
  ring(s => { for (const [dz, dy] of [[-0.2, -0.9], [0.2, -0.9], [-0.2, -0.65], [0.2, -0.65]]) lineBox(s, 0.15 + dz, 0.016, dy - 0.008, dy + 0.008, M.rebar, { stage: 'strip', order: 0.0, id: 'rebar', cast: false }); });
  for (let k = 0; k < 3; k++) ring(s => lineBox(s, 0.15, 0.3, Y.stripTop + k * 0.25 + 0.004, Y.stripTop + (k + 1) * 0.25, M.shutter, { stage: 'base', order: k / 3, id: 'base' }));
  anchors.strip = new THREE.Vector3(HLx - 0.15, -0.8, 0); anchors.base = new THREE.Vector3(HLx, -0.2, 0.0);

  // ------------------------------------------------ gravel, pipes, slab, membrane, XPS plinth, backfill
  const gx0 = -HLx + 0.3, gx1 = HLx - 0.3, gz0 = -HBz + 0.3, gz1 = HBz - 0.3;
  soilBox(gx0, gx1, Y.gravel0, Y.gravel1, gz0, gz1, M.gravel, { stage: 'gravel', order: 0.0, id: 'gravel' });
  // sewer and ducts poking up (kitchen / bathroom)
  for (const [x, z, m] of [[-2.0, -1.5, M.sewer], [-1.7, -1.5, M.sewer], [2.5, 1.0, M.sewer]]) part(root, 0.11, 0.6, 0.11, m, x, -0.05, z, { stage: 'gravel', order: 0.5, id: 'pipes' });
  part(root, 3.5, 0.11, 0.11, M.sewer, -3.75, -0.2, -1.5, { stage: 'gravel', order: 0.5, id: 'pipes' });
  soilBox(gx0, gx1, Y.gravel1, Y.slab1, gz0, gz1, M.concrete, { stage: 'slab', order: 0.2, id: 'slab' });
  // slab mesh (shown just before the pour)
  for (let a = gx0 + 0.15; a < gx1; a += 0.3) part(root, 0.01, 0.01, gz1 - gz0, M.rebar, a, 0.12, 0, { stage: 'slab', order: 0.0, id: 'mesh', cast: false });
  for (let a = gz0 + 0.15; a < gz1; a += 0.3) part(root, gx1 - gx0, 0.01, 0.01, M.rebar, 0, 0.13, a, { stage: 'slab', order: 0.0, id: 'mesh', cast: false });
  // waterproofing / radon membrane over the slab and the base top, lapped down the outer face
  soilBox(-HLx - 0.004, HLx + 0.004, Y.slab1, Y.slab1 + 0.006, -HBz - 0.004, HBz + 0.004, M.membrane, { stage: 'membrane', order: 0.1, id: 'membrane', drop: 0 });
  for (const [x0, x1, z0, z1] of [[-HLx - 0.006, HLx + 0.006, HBz, HBz + 0.006], [-HLx - 0.006, HLx + 0.006, -HBz - 0.006, -HBz], [HLx, HLx + 0.006, -HBz, HBz], [-HLx - 0.006, -HLx, -HBz, HBz]])
    soilBox(x0, x1, -0.3, Y.slab1, z0, z1, M.membrane, { stage: 'membrane', order: 0.6, id: 'membrane', drop: 0 });
  anchors.membrane = new THREE.Vector3(HLx + 0.006, 0.0, 1.0); anchors.slab = new THREE.Vector3(HLx - 1.0, 0.12, 0); anchors.gravel = new THREE.Vector3(HLx - 1.2, -0.1, 0);
  // XPS plinth boards on the outer face of the base (below ground up to 0.5 m)
  const xpsBand = (y0, y1, ord) => {
    for (const [x0, x1, z0, z1] of [[-HLx - E, HLx + E, HBz + 0.006, HBz + 0.006 + E], [-HLx - E, HLx + E, -HBz - 0.006 - E, -HBz - 0.006], [HLx + 0.006, HLx + 0.006 + E, -HBz, HBz], [-HLx - 0.006 - E, -HLx - 0.006, -HBz, HBz]]) {
      const alongX = x1 - x0 > 1; const n = Math.ceil((alongX ? x1 - x0 : z1 - z0) / 1.25);
      for (let k = 0; k < n; k++) { const a0 = (alongX ? x0 : z0) + k * 1.25, a1 = Math.min(alongX ? x1 : z1, a0 + 1.245);
        if (alongX) soilBox(a0, a1, y0, y1, z0, z1, M.xps, { stage: 'xps', order: ord + 0.4 * k / n, id: 'xps' }); else soilBox(x0, x1, y0, y1, a0, a1, M.xps, { stage: 'xps', order: ord + 0.4 * k / n, id: 'xps' }); }
    }
  };
  xpsBand(-0.8, -0.2, 0.0); xpsBand(-0.2, 0.5, 0.5);
  anchors.xps = new THREE.Vector3(HLx + E + 0.01, 0.1, 2.0);
  // backfill of the trench outside the base
  for (const [x0, x1, z0, z1] of [[tx0, tx1, HBz + 0.006 + E, tz1], [tx0, tx1, tz0, -HBz - 0.006 - E], [HLx + 0.006 + E, tx1, -HBz - 0.16, HBz + 0.16], [tx0, -HLx - 0.006 - E, -HBz - 0.16, HBz + 0.16]]) {
    soilBox(x0, x1, Y.trench, -0.03, z0, z1, M.soil, { stage: 'backfill', order: 0.0, drop: 0 }); soilBox(x0, x1, -0.03, 0, z0, z1, M.grass, { stage: 'backfill', order: 0.6, drop: 0, cast: false });
  }
  // trench void inside: between base and inner island (filled by gravel above -0.25)
  soilBox(ix0, gx0, Y.trench, Y.gravel0, gz0, gz1, M.clay, {}); soilBox(gx1, ix1, Y.trench, Y.gravel0, gz0, gz1, M.clay, {});
  soilBox(gx0, gx1, Y.trench, Y.gravel0, iz0, gz0, M.clay, {}); soilBox(gx0, gx1, Y.trench, Y.gravel0, gz1, iz1, M.clay, {});

  // ------------------------------------------------ 4 masonry: clay blocks (instanced, honeycomb top), levelling mortar, lintels
  const openings = {   // per wall: [a0, a1, y0, y1] along the wall (a measured along +x for S/N, +z for E/W), y absolute
    S: [[-4.2, -2.7, 1.12, 2.62], [-1.2, -0.1, Y.course0, 2.62], [1.4, 2.9, 1.12, 2.62]],
    N: [[-1.6, 1.2, Y.course0, 2.62], [3.0, 4.0, 1.37, 2.62]],
    E: [[-1.0, 0.6, 1.12, 2.62]], W: [[-0.8, 0.4, 1.12, 2.62]],
  };
  const bgeo = new THREE.BoxGeometry(1, 1, 1); const blocks = [];
  const wallLine = (side) => side === 'S' ? { fixed: HBz - T / 2, alongX: true, a0: -HLx, a1: HLx } : side === 'N' ? { fixed: -HBz + T / 2, alongX: true, a0: -HLx, a1: HLx }
    : side === 'E' ? { fixed: HLx - T / 2, alongX: false, a0: -HBz + T, a1: HBz - T } : { fixed: -HLx + T / 2, alongX: false, a0: -HBz + T, a1: HBz - T };
  const BL = 0.25;
  const course = (side, y0, k, stage, ord, ops = [], ext = null) => {
    const wl = wallLine(side); let a0 = wl.a0, a1 = wl.a1; if (ext) { a0 = Math.max(a0, ext[0]); a1 = Math.min(a1, ext[1]); }
    const offk = (k % 2) * BL / 2;
    for (let a = a0 - offk; a < a1 - 0.02; a += BL) {
      const lo = Math.max(a, a0), hi = Math.min(a + BL, a1); if (hi - lo < 0.05) continue; const c = (lo + hi) / 2;
      if (ops.some(o => c > o[0] && c < o[1] && y0 + 0.12 > o[2] && y0 + 0.12 < o[3])) continue;
      blocks.push({ side, lo, hi, y0, wl, stage, order: ord + (wl.alongX ? (c + HLx) / L : (c + HBz) / B) * 0.02 });
    }
  };
  for (let k = 0; k < Y.NC; k++) for (const s of ['S', 'N', 'E', 'W']) course(s, Y.course0 + k * Y.CH, k, 'walls', k / Y.NC, openings[s]);
  for (let k = 0; k < 3; k++) for (const s of ['S', 'N', 'E', 'W']) course(s, Y.knee0 + k * Y.CH, k + 1, 'upper', k / 3 * 0.5, []);
  // gable walls (E, W) stepped up under the roof
  for (let k = 0; ; k++) { const y0 = Y.ring2Top + 0.012 + k * Y.CH; const half = HBz - T - (y0 + Y.CH - Y.plate) / TAN; if (half < 0.3) break;
    for (const s of ['E', 'W']) course(s, y0, k, 'upper', 0.5 + 0.5 * k / 12, [], [-half, half]); }
  const bim = new THREE.InstancedMesh(bgeo, M.block, blocks.length); bim.castShadow = bim.receiveShadow = true; root.add(bim);
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpV = new THREE.Vector3(), tmpS = new THREE.Vector3();
  blocks.forEach(b => { b.len = b.hi - b.lo - 0.004; b.c = (b.lo + b.hi) / 2; });
  // levelling mortar under the first course + thin bed joints are implied by the 4 mm gaps
  for (const s of ['S', 'N', 'E', 'W']) { const wl = wallLine(s); const len = wl.a1 - wl.a0;
    if (wl.alongX) part(root, len, 0.018, T, M.mortar, 0, Y.course0 - 0.009, wl.fixed, { stage: 'walls', order: 0, id: 'mortar' });
    else part(root, T, 0.018, len, M.mortar, wl.fixed, Y.course0 - 0.009, 0, { stage: 'walls', order: 0, id: 'mortar' }); }
  // lintels: 4 slim clay-and-steel beams side by side over each opening, bearing 125 mm (250 mm over the patio door)
  for (const s of ['S', 'N', 'E', 'W']) { const wl = wallLine(s);
    for (const o of openings[s]) { const bear = o[1] - o[0] > 2 ? 0.25 : 0.125; const len = o[1] - o[0] + 2 * bear, c = (o[0] + o[1]) / 2, y = o[3] + 0.119;
      for (let j = 0; j < 4; j++) { const off2 = -T / 2 + 0.05 + j * 0.093;
        if (wl.alongX) part(root, len, 0.238, 0.07, M.lintel, c, y, wl.fixed + off2, { stage: 'walls', order: (o[3] - Y.course0) / (Y.NC * Y.CH) + 0.02, id: 'lintel' });
        else part(root, 0.07, 0.238, len, M.lintel, wl.fixed + off2, y, c, { stage: 'walls', order: (o[3] - Y.course0) / (Y.NC * Y.CH) + 0.02, id: 'lintel' }); } } }
  anchors.blocks = new THREE.Vector3(HLx, 1.6, -2.5); anchors.lintel = new THREE.Vector3(2.15, 2.75, HBz); anchors.firstrow = new THREE.Vector3(HLx, Y.course0, -2.0);

  // ------------------------------------------------ 5 ring beam (rebar cage in formwork -> concrete, EPS strip outside), 6 ceiling slab
  const ringBeam = (y0, h, stage) => {
    ring(s => lineBox(s, 0.05, 0.1, y0, y0 + h, M.eps, { stage, order: 0.0, id: 'ringstrip' }));
    for (const [d, yy] of [[0.15, y0 + 0.05], [0.31, y0 + 0.05], [0.15, y0 + h - 0.05], [0.31, y0 + h - 0.05]]) ring(s => lineBox(s, d, 0.014, yy - 0.007, yy + 0.007, M.rebar, { stage, order: 0.1, id: 'ringrebar', cast: false }));
    ring(s => lineBox(s, 0.24, 0.28, y0, y0 + h, M.concrete, { stage, order: 0.5, id: 'ring' }));
    // stirrups (visible before the pour)
    for (const s of ['S', 'N']) for (let a = -HLx + 0.2; a < HLx; a += 0.25) { const z = s === 'S' ? HBz - 0.23 : -HBz + 0.23; part(root, 0.01, h - 0.06, 0.2, M.rebar, a, y0 + h / 2, z, { stage, order: 0.15, id: 'ringrebar', cast: false }); }
    for (const s of ['E', 'W']) for (let a = -HBz + 0.2; a < HBz; a += 0.25) { const x = s === 'E' ? HLx - 0.23 : -HLx + 0.23; part(root, 0.2, h - 0.06, 0.01, M.rebar, x, y0 + h / 2, a, { stage, order: 0.15, id: 'ringrebar', cast: false }); }
  };
  ringBeam(Y.wallTop, 0.25, 'ring'); ringBeam(Y.kneeTop, 0.2, 'ring2');
  anchors.ring = new THREE.Vector3(HLx, Y.wallTop + 0.12, -1.0);
  // ceiling: filigree panels (6 cm) on props, then topping concrete (14 cm)
  const cx0 = -HLx + T, cx1 = HLx - T, cz0 = -HBz + T, cz1 = HBz - T; const np = 6;
  for (let k = 0; k < np; k++) { const x0 = cx0 + (cx1 - cx0) * k / np, x1 = cx0 + (cx1 - cx0) * (k + 1) / np;
    part(root, x1 - x0 - 0.01, 0.06, cz1 - cz0, M.concrete, (x0 + x1) / 2, Y.wallTop + 0.03, 0, { stage: 'ceiling', order: k / np * 0.5, id: 'filigree', drop: 1.2 });
    for (const z of [-2.5, 0, 2.5]) part(root, 0.05, Y.wallTop - 0.42, 0.05, M.rebar, (x0 + x1) / 2, (Y.wallTop + 0.42) / 2, z, { stage: 'props', order: 0.0, id: 'props' }); }
  part(root, cx1 - cx0, 0.14, cz1 - cz0, M.concrete, 0, Y.wallTop + 0.06 + 0.07, 0, { stage: 'ceiling', order: 0.7, id: 'topping' });
  anchors.ceiling = new THREE.Vector3(cx1 - 1, Y.wallTop + 0.1, 0);

  // ------------------------------------------------ 7 roof: wall plate, rafters, collar ties; layers from the inside out; gutter
  const run = HBz + 0.6, Ls = run / Math.cos(DIM.PITCH);          // slope length from ridge to eave (incl. overhang)
  const rx0 = -HLx - 0.5, rx1 = HLx + 0.5, RW = rx1 - rx0;
  for (const s of [-1, 1]) part(root, L, 0.14, 0.14, M.plate, 0, Y.ring2Top + 0.07, s * (HBz - 0.2), { stage: 'truss', order: 0.0, id: 'plate' });
  const slopes = [];
  for (const s of [-1, 1]) {
    const mir = new THREE.Group(); mir.scale.z = s; root.add(mir);
    const g = new THREE.Group(); g.position.set(0, Y.ridge + 0.0, 0); g.rotation.x = DIM.PITCH; mir.add(g); slopes.push(g);
    // local: z' down the slope from the ridge, y' outward normal; rafter underside at y'=0
    const lay = (y0, th, m, stage, ord, id, o = {}) => part(g, o.w ?? RW, th, o.len ?? Ls, m, o.x ?? 0, y0 + th / 2, o.z ?? Ls / 2, { stage, order: ord, id, ...o });
    for (let x = rx0 + 0.1; x <= rx1; x += 0.9) lay(0, 0.2, M.timber, 'truss', 0.1 + 0.8 * (x - rx0) / RW, 'rafters', { w: 0.08, x });
    for (let x = rx0 + 0.55; x < rx1 - 0.4; x += 0.9) lay(0.0, 0.2, M.wool, 'roof', 0.25, 'woolBetween', { w: 0.82, x, len: Ls - 0.75, z: (Ls - 0.75) / 2 });
    const inner = { w: L - 2 * T, len: (HBz - T) / Math.cos(DIM.PITCH), z: (HBz - T) / Math.cos(DIM.PITCH) / 2 };
    lay(-0.06, 0.06, M.wool, 'roof', 0.4, 'woolUnder', inner);
    lay(-0.062, 0.002, M.vapour, 'roof', 0.1, 'vapour', inner);
    lay(-0.0745, 0.0125, M.plasterboard, 'roof', 0.0, 'plasterboard', inner);
    lay(0.2, 0.003, M.diffusion, 'roof', 0.55, 'diffusion');
    for (let x = rx0 + 0.1; x <= rx1; x += 0.9) lay(0.203, 0.05, M.timber, 'roof', 0.65, 'counter', { w: 0.05, x });
    for (let zz = 0.15; zz < Ls; zz += 0.34) lay(0.253, 0.03, M.timber, 'roof', 0.72 + 0.08 * zz / Ls, 'battens', { len: 0.05, z: zz });
    for (let zz = Ls - 0.17, r = 0; zz > 0.1; zz -= 0.34, r++) part(g, RW, 0.025, 0.4, r % 2 ? M.tiles : M.tilesDark, 0, 0.283 + 0.0125, zz, { stage: 'roof', order: 0.82 + 0.17 * r / (Ls / 0.34), id: 'tiles', rx: -0.06 });
  }
  part(root, RW, 0.14, 0.34, M.tilesDark, 0, Y.ridge + 0.4, 0, { stage: 'roof', order: 0.99, id: 'tiles' });
  for (let x = -HLx + 0.6; x < HLx; x += 0.9) part(root, 0.08, 0.16, 2 * ((Y.ridge - 6.6) / TAN), M.timber, x, 6.6 - 0.0, 0, { stage: 'truss', order: 0.6 + 0.3 * (x + HLx) / L, id: 'collar' });
  for (const s of [-1, 1]) { const gt = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 1, 16, 1, true, 0, Math.PI), M.gutter); gt.rotation.z = Math.PI / 2; gt.rotation.y = 0;
    const p = { mesh: gt, w: RW, x: 0, stage: 'roof', order: 0.98, id: 'gutter', drop: 0, y: Y.ridge - run * TAN + 0.05 }; gt.scale.set(1, RW, 1); gt.rotation.set(Math.PI, 0, Math.PI / 2); gt.position.set(0, p.y, s * (run + 0.05)); root.add(gt); parts.push(p); p.isCyl = true; }
  anchors.roof = new THREE.Vector3(HLx + 0.5, Y.ridge - 1.0, 2.0); anchors.rafters = new THREE.Vector3(HLx, Y.ridge - 1.5, 1.5);

  // ------------------------------------------------ 8 windows in the insulation plane, tapes, foam
  for (const s of ['S', 'N', 'E', 'W']) { const wl = wallLine(s); const sign = (s === 'S' || s === 'E') ? 1 : -1;
    for (const o of openings[s]) { const w = o[1] - o[0], h = o[3] - o[2], c = (o[0] + o[1]) / 2, yc = (o[2] + o[3]) / 2 + (o[2] <= Y.course0 ? 0.2 : 0);
      const hh = o[2] <= Y.course0 ? h - 0.2 : h; const fOut = wl.fixed + sign * (T / 2 + 0.03);   // frame centre: 3 cm proud of the masonry into the insulation
      const fr = (fw, fh, fd, dx, dy, dd, m, id, ord) => wl.alongX ? part(root, fw, fh, fd, m, c + dx, yc + dy, fOut + sign * dd, { stage: 'windows', order: ord, id }) : part(root, fd, fh, fw, m, fOut + sign * dd, yc + dy, c + dx, { stage: 'windows', order: ord, id });
      fr(w - 0.02, 0.08, 0.09, 0, hh / 2 - 0.04, 0, M.frame, 'window', 0.1); fr(w - 0.02, 0.08, 0.09, 0, -hh / 2 + 0.04, 0, M.frame, 'window', 0.1);
      fr(0.08, hh, 0.09, -w / 2 + 0.05, 0, 0, M.frame, 'window', 0.1); fr(0.08, hh, 0.09, w / 2 - 0.05, 0, 0, M.frame, 'window', 0.1);
      fr(w - 0.16, hh - 0.16, 0.02, 0, 0, 0, M.glass, 'window', 0.15);
      fr(w + 0.04, 0.02, 0.012, 0, hh / 2 + 0.005, -0.045, M.tapeIn, 'tapeIn', 0.5); fr(w + 0.04, 0.02, 0.012, 0, hh / 2 + 0.005, 0.045, M.tapeOut, 'tapeOut', 0.7);
      fr(0.02, hh, 0.012, -w / 2 - 0.005, 0, -0.045, M.tapeIn, 'tapeIn', 0.5); fr(0.02, hh, 0.012, w / 2 + 0.005, 0, -0.045, M.tapeIn, 'tapeIn', 0.5);
      fr(0.02, hh, 0.012, -w / 2 - 0.005, 0, 0.045, M.tapeOut, 'tapeOut', 0.7); fr(0.02, hh, 0.012, w / 2 + 0.005, 0, 0.045, M.tapeOut, 'tapeOut', 0.7);
    } }
  anchors.window = new THREE.Vector3(2.15, 1.9, HBz + 0.1);

  // ------------------------------------------------ 9 MEP rough-in: conduits in vertical chases, boxes, water pipes
  const inS = HBz - T, inN = -HBz + T;
  for (const x of [-3.5, -0.6, 2.2, 4.2]) { part(root, 0.025, 1.9, 0.025, M.conduit, x, 1.25, inN + 0.015, { stage: 'mep', order: 0.2, id: 'conduit' }); part(root, 0.07, 0.07, 0.04, M.box, x, 0.5, inN + 0.02, { stage: 'mep', order: 0.3, id: 'box' }); }
  for (const z of [-2.0, 1.5]) { part(root, 0.025, 1.9, 0.025, M.conduit, -HLx + T + 0.015, 1.25, z, { stage: 'mep', order: 0.25, id: 'conduit' }); part(root, 0.04, 0.07, 0.07, M.box, -HLx + T + 0.02, 1.1, z, { stage: 'mep', order: 0.35, id: 'box' }); }
  part(root, 3.0, 0.025, 0.025, M.water, -3.4, 0.32, -1.2, { stage: 'mep', order: 0.6, id: 'water' }); part(root, 3.0, 0.025, 0.025, M.hot, -3.4, 0.32, -1.1, { stage: 'mep', order: 0.65, id: 'water' });
  anchors.mep = new THREE.Vector3(-0.6, 1.4, inN + 0.02);

  // ------------------------------------------------ 10 plaster inside (15 mm on the inner faces)
  for (const [x, z, w, d] of [[0, inS - 0.0075, L - 2 * T, 0.015], [0, inN + 0.0075, L - 2 * T, 0.015], [HLx - T - 0.0075, 0, 0.015, B - 2 * T], [-HLx + T + 0.0075, 0, 0.015, B - 2 * T]])
    part(root, w, Y.wallTop - 0.4, d, M.plasterIn, x, (Y.wallTop + 0.4) / 2, z, { stage: 'plaster', order: 0.2, id: 'plaster', drop: 0 });

  // ------------------------------------------------ 11 floor build-up (ground floor): EPS, foil, edge strip, UFH, screed, tiles
  const fx0 = -HLx + T + 0.015, fx1 = HLx - T - 0.015, fz0 = -HBz + T + 0.015, fz1 = HBz - T - 0.015;
  const fl = (y0, th, m, ord, id, inset = 0.01) => part(root, fx1 - fx0 - 2 * inset, th, fz1 - fz0 - 2 * inset, m, (fx0 + fx1) / 2, y0 + th / 2, 0, { stage: 'floor', order: ord, id, drop: 0.2, tile: 1 });
  fl(Y.slab1 + 0.006, 0.12, M.epsFloor, 0.1, 'floorEps');
  for (const [x, z, w, d] of [[0, fz1 - 0.005, fx1 - fx0, 0.01], [0, fz0 + 0.005, fx1 - fx0, 0.01], [fx1 - 0.005, 0, 0.01, fz1 - fz0], [fx0 + 0.005, 0, 0.01, fz1 - fz0]])
    part(root, w, 0.2, d, M.impact, x, Y.slab1 + 0.006 + 0.1, z, { stage: 'floor', order: 0.25, id: 'edge' });
  fl(0.326, 0.002, M.foil, 0.3, 'foil');
  for (let z = fz0 + 0.25, k = 0; z < fz1 - 0.1; z += 0.2, k++) part(root, fx1 - fx0 - 0.4, 0.016, 0.016, M.ufh, (fx0 + fx1) / 2, 0.336, z, { stage: 'floor', order: 0.35 + 0.2 * k / 30, id: 'ufh', cast: false });
  fl(0.328, 0.065, M.screed, 0.65, 'screed');
  fl(0.393, 0.01, M.tile, 0.85, 'finish');
  anchors.floor = new THREE.Vector3(fx1 - 0.5, 0.35, 0);
  // upper floor: impact-sound boards, foil, screed, wood
  const ul = (y0, th, m, ord, id) => part(root, cx1 - cx0 - 0.04, th, cz1 - cz0 - 0.04, m, 0, y0 + th / 2, 0, { stage: 'floor', order: ord, id, drop: 0.2 });
  ul(Y.ringTop, 0.04, M.impact, 0.2, 'impact'); ul(Y.ringTop + 0.04, 0.002, M.foil, 0.3, 'foil'); ul(Y.ringTop + 0.042, 0.05, M.screed, 0.65, 'screed'); ul(Y.ringTop + 0.092, 0.015, M.wood, 0.9, 'finish');

  // ------------------------------------------------ 12 ETICS: adhesive dabs, insulation boards, dowels, base coat + mesh, render
  const fac = { S: { fixed: HBz, n: 1, ax: true }, N: { fixed: -HBz, n: -1, ax: true }, E: { fixed: HLx, n: 1, ax: false }, W: { fixed: -HLx, n: -1, ax: false } };
  const facTop = Y.ring2Top;
  for (const s of ['S', 'N', 'E', 'W']) { const f = fac[s]; const len = f.ax ? L + 2 * E : B; const a0 = -len / 2; const ops = openings[s];
    const put = (aw, h, th, m, ac, yc, dd, id, ord, o = {}) => f.ax ? part(root, aw, h, th, m, ac, yc, f.fixed + f.n * dd, { stage: 'etics', order: ord, id, ...o }) : part(root, th, h, aw, m, f.fixed + f.n * dd, yc, ac, { stage: 'etics', order: ord, id, ...o });
    const inOpen = (a, y) => ops.some(o => a > o[0] - 0.02 && a < o[1] + 0.02 && y > o[2] - 0.02 && y < o[3] + 0.02);
    // boards 1.0 x 0.5 m, staggered; cut around the openings
    for (let y = 0.5, r = 0; y < facTop - 0.05; y += 0.5, r++) for (let a = a0 - (r % 2) * 0.5; a < a0 + len; a += 1.0) {
      const lo = Math.max(a, a0), hi = Math.min(a + 1.0, a0 + len), y1 = Math.min(y + 0.5, facTop); if (hi - lo < 0.05) continue;
      // split the board where it meets an opening (coarse: 4 sub-pieces)
      for (let q = 0; q < 4; q++) { const sl = lo + (hi - lo) * q / 4, sh = lo + (hi - lo) * (q + 1) / 4; if (inOpen((sl + sh) / 2, (y + y1) / 2)) continue;
        put(sh - sl - 0.003, y1 - y - 0.003, E - 0.006, M.eps, (sl + sh) / 2, (y + y1) / 2, 0.006 + E / 2, 'etics', 0.15 + 0.35 * (y / facTop), { drop: 0.15 }); }
      if (!inOpen((lo + hi) / 2, (y + y1) / 2)) { for (const [da, dy] of [[0.25, 0.25], [0.75, 0.25]]) if (lo + da < hi) put(0.06, 0.06, 0.012, M.dowel, lo + da, y + dy, E + 0.008, 'dowel', 0.55 + 0.1 * (y / facTop), { drop: 0 }); }
    }
    // adhesive dabs and frame (behind the boards)
    for (let y = 0.75; y < facTop; y += 0.5) for (let a = a0 + 0.5; a < a0 + len; a += 1.0) if (!inOpen(a, y)) put(0.18, 0.18, 0.006, M.adhesive, a, y, 0.003, 'adhesive', 0.05 + 0.1 * (y / facTop), { drop: 0 });
    // base coat + mesh, render: thin full layers cut around the openings (as horizontal strips)
    for (let y = 0.5; y < facTop - 0.01; y += 0.25) { const y1 = Math.min(y + 0.25, facTop);
      let segs = [[a0, a0 + len]]; for (const o of ops) if ((y + y1) / 2 > o[2] && (y + y1) / 2 < o[3]) segs = segs.flatMap(([p, q]) => [[p, Math.min(q, o[0])], [Math.max(p, o[1]), q]]).filter(([p, q]) => q - p > 0.02);
      for (const [p, q] of segs) { put(q - p, y1 - y, 0.004, M.basecoat, (p + q) / 2, (y + y1) / 2, E + 0.008, 'basecoat', 0.7 + 0.1 * y / facTop, { drop: 0, cast: false });
        put(q - p, y1 - y, 0.003, M.render, (p + q) / 2, (y + y1) / 2, E + 0.0115, 'render', 0.88 + 0.1 * y / facTop, { drop: 0, cast: false }); } }
  }
  anchors.etics = new THREE.Vector3(HLx + E, 1.4, -2.5);

  // ------------------------------------------------ props: excavator, plate compactor, scaffold-free finish, trees
  const ex = excavator(); ex.position.set(HLx + 3.2, 0, HBz + 2.0); ex.rotation.y = 2.6; root.add(ex);
  const comp = new THREE.Group(); comp.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.6), mat('#3a3d42', 0.5, 0.5)), { castShadow: true }));
  const eng = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.3, 0.35), mat('#e0a21a', 0.45)); eng.position.y = 0.22; eng.castShadow = true; comp.add(eng);
  const hdl = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.1), mat('#333', 0.4, 0.6)); hdl.position.set(0, 0.6, -0.45); hdl.rotation.x = 0.7; comp.add(hdl);
  comp.position.set(1.0, Y.gravel1, 1.0); root.add(comp);
  for (const [x, z, h] of [[-13, -11, 3.2], [-9, -13, 2.8], [12, -12, 3.4], [13.5, 9, 2.6], [-13.5, 10, 3.0], [6, -13.5, 2.6]]) { const t = tree(Math.abs(x * z) | 0, h); t.position.set(x, 0, z); root.add(t); }

  // anchors on the section face (x is replaced by the cut position when the house is cut open)
  const roofAt = (z, yy) => Y.ridge - Math.abs(z) * TAN + yy / Math.cos(DIM.PITCH);
  const anchorsCut = { strip: [-0.8, HBz - 0.15], base: [-0.2, HBz - 0.15], gravel: [-0.1, 0.5], slab: [0.12, 1.2], membrane: [0.203, HBz - 0.6], xps: [-0.3, HBz + 0.08],
    floor: [0.3, 0.0], blocks: [1.6, HBz - 0.19], lintel: [2.75, HBz - 0.19], ring: [Y.wallTop + 0.12, HBz - 0.24], ringstrip: [Y.wallTop + 0.12, HBz - 0.05], ceiling: [Y.wallTop + 0.1, 0.0],
    etics: [1.6, HBz + 0.08], plaster: [1.6, HBz - T - 0.008], roof: [roofAt(2.4, 0.29), 2.4], woolBetween: [roofAt(2.0, 0.1), 2.0], plasterboard: [roofAt(1.6, -0.07), 1.6],
    tiles: [roofAt(3.0, 0.3), 3.0], rafters: [roofAt(2.6, 0.1), 2.6], diffusion: [roofAt(3.4, 0.2), 3.4], upperfloor: [Y.ringTop + 0.06, -1.0], window: [1.9, HBz + 0.03] };
  // ------------------------------------------------ state
  const st = { cut: 99 };
  function applyBlocks(P) {
    blocks.forEach((b, i) => {
      const pv = P[b.stage] ?? 0; let lo = b.lo, hi = b.hi, ok = pv > b.order;
      if (b.wl.alongX) { if (st.cut < 99) { hi = Math.min(hi, st.cut); if (hi - lo < 0.01) ok = false; } }
      else if (b.wl.fixed - T / 2 >= st.cut) ok = false;
      const k = ok ? 1 : 0; const dy = ok ? 0.25 * Math.max(0, 1 - (pv - b.order) / 0.03) : 0;
      const len = Math.max(0.001, hi - lo - 0.004), c = (lo + hi) / 2;
      let wx = T - 0.004; if (!b.wl.alongX && st.cut < 99) { const x0 = b.wl.fixed - T / 2, x1 = Math.min(b.wl.fixed + T / 2, st.cut); wx = Math.max(0.001, x1 - x0); }
      if (b.wl.alongX) { tmpV.set(c, b.y0 + Y.CH / 2 + dy, b.wl.fixed); tmpS.set(len * k || 1e-5, (Y.CH - 0.004) * k || 1e-5, (T - 0.004) * k || 1e-5); }
      else { const x0 = b.wl.fixed - T / 2; tmpV.set(st.cut < 99 ? x0 + wx / 2 : b.wl.fixed, b.y0 + Y.CH / 2 + dy, c); tmpS.set(wx * k || 1e-5, (Y.CH - 0.004) * k || 1e-5, len * k || 1e-5); }
      tmpM.compose(tmpV, tmpQ.identity(), tmpS); bim.setMatrixAt(i, tmpM);
    });
    bim.instanceMatrix.needsUpdate = true; bim.computeBoundingSphere();
  }
  return {
    root, parts, anchors, anchorsCut, byId, blocks, Y, DIM, ex, comp, cut: () => st.cut,
    // P: {stage: progress 0..1}; stages: undig (1 = topsoil still there), site, strip, base, gravel, slab, membrane, xps, backfill,
    // walls, ring, ceiling, props, upper, ring2, truss, roof, windows, mep, plaster, floor, etics
    update(P, t = 0) {
      for (const p of parts) {
        let v = P[p.stage]; if (p.stage === 'always') v = 1;
        let vis = p.stage === 'undig' ? (v ?? 1) > p.order : (v ?? 0) > p.order;
        if (p.stage === 'props' && (P.propsOut ?? 0) > 0.5) vis = false;
        if (p.id === 'rebar' && (P.strip ?? 0) > 0.6) vis = false;                  // inside the concrete now
        if (p.id === 'mesh' && (P.slab ?? 0) > 0.6) vis = false;
        if ((p.id === 'ringrebar') && (P[p.stage] ?? 0) > 0.8) vis = false;
        const m = p.mesh;
        if (vis && st.cut < 99 && !p.isCyl) { const x0 = p.x - p.w / 2, x1 = Math.min(p.x + p.w / 2, st.cut); if (x1 - x0 < 0.003) vis = false; else { m.scale.x = x1 - x0; m.position.x = x0 + (x1 - x0) / 2; } }
        else if (!p.isCyl) { m.scale.x = p.w; m.position.x = p.x; }
        if (p.isCyl) { const x0 = p.x - p.w / 2, x1 = Math.min(p.x + p.w / 2, st.cut); if (x1 - x0 < 0.01) vis = false; else { m.scale.y = x1 - x0; m.position.x = x0 + (x1 - x0) / 2; } }
        m.visible = vis;
        if (vis && p.drop && v !== undefined && p.stage !== 'undig') { const u = Math.min(1, (v - p.order) / 0.06); m.position.y = p.y + p.drop * (1 - u) * (1 - u); } else if (!p.isCyl) m.position.y = p.y;
      }
      site.visible = (P.site ?? 0) > 0 && (P.backfill ?? 0) < 0.5;
      ex.visible = (P.exc ?? 0) > 0; comp.visible = (P.compactor ?? 0) > 0;
      if (ex.visible) ex.pose(0.3 * Math.sin(t * 0.7), 0.4 + 0.15 * Math.sin(t * 1.1), -1.7 + 0.25 * Math.sin(t * 1.1 + 1), -0.8 + 0.4 * Math.sin(t * 1.1 + 2));
      if (comp.visible) { comp.position.x = 1.0 + 2.5 * Math.sin(t * 0.35); comp.position.y = Y.gravel1 + 0.005 * Math.sin(t * 60); }
      applyBlocks(P);
    },
    setCut(c) { st.cut = c; },
    highlight(id, a, color = '#ffb347') {
      for (const p of byId[id] || []) { const m = p.mesh.material; if (!p.hlMat) { p.hlMat = (Array.isArray(m) ? m[0] : m).clone(); p.base = p.mesh.material; }
        if (a > 0.001) { p.mesh.material = p.hlMat; p.hlMat.emissive = new THREE.Color(color); p.hlMat.emissiveIntensity = a; } else p.mesh.material = p.base; }
    },
  };
}
// all stages done (finished house)
export const ALL = { undig: 0, site: 1, strip: 1, base: 1, gravel: 1, slab: 1, membrane: 1, xps: 1, backfill: 1, walls: 1, ring: 1, ceiling: 1, props: 1, propsOut: 1,
  upper: 1, ring2: 1, truss: 1, roof: 1, windows: 1, mep: 1, plaster: 1, floor: 1, etics: 1 };

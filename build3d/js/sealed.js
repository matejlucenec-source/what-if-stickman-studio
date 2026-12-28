// THEY SEALED THE DOOR: 100 people locked in one place. Player with the same window.renderFrame(t) as episode.js; draws HUD + captions itself.
// Who goes down on which day comes from sealed/sim.py (ep.sim), never from here. Shots: {t0,t1,mode,cam0,cam1,day0,day1,light,gas,roof,co2}
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { makePost } from './post.js';
import { rng, rbox, canvasTex } from './util.js';
const Q = new URLSearchParams(location.search), SCALE = +(Q.get('scale') || 1), SS = +(Q.get('ss') || 1), EP = await (await fetch(Q.get('ep'))).json();
const LONG = EP.format === 'long', W = Math.round((LONG ? 1920 : 1080) * SCALE), H = Math.round((LONG ? 1080 : 1920) * SCALE), RW = Math.round(W * SS), RH = Math.round(H * SS);
const canvas = document.getElementById('gl'), out = document.getElementById('out'); out.width = W; out.height = H; const ctx = out.getContext('2d'); ctx.imageSmoothingQuality = 'high';
await document.fonts.load('80px Anton');
const cl = x => Math.max(0, Math.min(1, x)), ease = x => { x = cl(x); return x * x * (3 - 2 * x); }, lerp = (a, b, u) => a + (b - a) * u, V = (a) => new THREE.Vector3(...a);
const S = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.75, ...o });
const ren = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true }); ren.setPixelRatio(1); ren.setSize(RW, RH, false);
ren.toneMapping = THREE.ACESFilmicToneMapping; ren.shadowMap.enabled = true; ren.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color('#141b26'); scene.environment = new THREE.PMREMGenerator(ren).fromScene(new RoomEnvironment(), 0.04).texture;
const hemi = new THREE.HemisphereLight('#eef4ff', '#8a7a68', 1); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff3df', 2.4); sun.position.set(-9, 26, 10); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -19, right: 19, top: 19, bottom: -19, near: 1, far: 60 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3; scene.add(sun);
const add = (w, h, d, m, x, y, z, p = scene, r = 0.03) => { const o = rbox(w, h, d, m, r, 2); o.position.set(x, y, z); p.add(o); return o; };
const R = rng(11);

// ---------------------------------------------------------------- the supermarket: 20 x 30 m, door in the back wall
const tile = canvasTex(1024, 1024, (c, w, h) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const g = 214 + ((i * 7 + j * 13) % 5) * 4; c.fillStyle = `rgb(${g},${g - 3},${g - 10})`; c.fillRect(i * 128, j * 128, 126, 126); } });
tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(2.5, 3.75); tile.anisotropy = 8;
const fl = new THREE.Mesh(new THREE.BoxGeometry(20, 0.3, 30), S('#fff', { map: tile, roughness: 0.38 })); fl.position.y = -0.15; fl.receiveShadow = true; scene.add(fl);
const wallM = S('#e9e2d4', { roughness: 0.95 }), band = S('#1f8a5b'), white = S('#f4f4f2', { roughness: 0.5 }), steel = S('#8d98a4', { metalness: 0.7, roughness: 0.38 }), dark = S('#2a3038', { metalness: 0.4, roughness: 0.5 });
for (const s of [-1, 1]) { add(0.3, 5, 30, wallM, s * 10.15, 2.5, 0); add(0.05, 0.7, 30, band, s * 9.98, 4.2, 0); }
add(7.4, 5, 0.3, wallM, -6.45, 2.5, -15.15); add(7.4, 5, 0.3, wallM, 6.45, 2.5, -15.15); add(5.6, 1.4, 0.3, wallM, 0, 4.3, -15.15);
for (const s of [-1, 1]) add(7.2, 0.7, 0.05, band, s * 6.4, 4.2, -14.97);
const front = add(20.6, 0.8, 0.3, wallM, 0, 0.4, 15.15);
// door: two steel leaves that slide together; behind it daylight
const day = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.3, 1.0), toneMapped: false })); day.position.set(0, 1.9, -15.9); scene.add(day);
const beamL = new THREE.SpotLight('#ffe3b0', 0, 26, 0.62, 0.6, 0.6); beamL.position.set(0, 2.6, -17.5); beamL.target.position.set(0, 0, -4); scene.add(beamL, beamL.target);
const leaf = [-1, 1].map(s => { const g = new THREE.Group(); scene.add(g); add(2.75, 3.55, 0.22, steel, 0, 1.78, 0, g); for (const y of [0.45, 1.35, 2.25, 3.15]) add(2.5, 0.16, 0.1, dark, 0, y, 0.15, g); for (let i = 0; i < 4; i++) for (const x of [-1.2, 1.2]) add(0.09, 0.09, 0.08, dark, x, 0.45 + i * 0.9, 0.22, g);
  const hz = canvasTex(256, 32, (c, w, h) => { c.fillStyle = '#f3b713'; c.fillRect(0, 0, w, h); c.fillStyle = '#15171b'; for (let x = -32; x < w; x += 64) { c.beginPath(); c.moveTo(x, h); c.lineTo(x + 32, h); c.lineTo(x + 64, 0); c.lineTo(x + 32, 0); c.fill(); } });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 0.34), S('#fff', { map: hz })); q.position.set(0, 1.8, 0.21); g.add(q); g.userData.s = s; return g; });
const seam = new THREE.Mesh(new THREE.BoxGeometry(0.07, 3.5, 0.06), new THREE.MeshBasicMaterial({ color: '#000', toneMapped: false })); seam.position.set(0, 1.78, -14.78); scene.add(seam);
const rim = new THREE.PointLight('#ff7a1f', 0, 22, 1.1); rim.position.set(0, 2.2, -13.9); scene.add(rim);
const sparkM = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 6, 5), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 2.4, 0.6), toneMapped: false }), 140); sparkM.frustumCulled = false; scene.add(sparkM);
// shelves with goods
const goods = [[], []], PAL = ['#d7263d', '#f46036', '#ffd23f', '#2e86ab', '#1b998b', '#f7f7f2', '#7b2d8b', '#8cc152', '#e8a33d', '#c8553d', '#3d5a80', '#ee6c9e'];
const shelf = (x, z0, z1, sides) => { const L = z1 - z0, zc = (z0 + z1) / 2; add(0.12, 2.0, L, white, x, 1.0, zc); for (const y of [0.12, 0.62, 1.12, 1.6]) add(sides.length > 1 ? 1.1 : 0.62, 0.05, L, white, x + (sides.length > 1 ? 0 : sides[0] * 0.25), y, zc);
  for (const s of sides) for (const y of [0.15, 0.65, 1.15, 1.63]) { let z = z0 + 0.12; while (z < z1 - 0.3) { const c = PAL[R() * PAL.length | 0], can = R() < 0.35 ? 1 : 0, w = 0.16 + R() * 0.14, h = Math.min(0.42, 0.2 + R() * 0.24), n = 2 + (R() * 5 | 0); for (let k = 0; k < n && z < z1 - 0.2; k++) { if (R() > 0.03) goods[can].push([x + s * 0.32, y + h / 2, z + w / 2, 0.3, h, w * 0.9, c]); z += w; } } } };
for (const x of [-6, -2, 2, 6]) { shelf(x, -6.5, 7.5, [-1, 1]); for (const z of [-6.75, 7.75]) add(1.15, 2.0, 0.4, S(['#d7263d', '#f4a020', '#1b998b', '#2e86ab'][(x + 6) / 4]), x, 1.0, z); }
shelf(-9.9, -11, 12, [1]);
const fr = S('#dff1ff', { emissive: '#bfe4ff', emissiveIntensity: 0.8 }); add(0.9, 2.3, 23, dark, 9.6, 1.15, 0.5); for (let i = 0; i < 15; i++) { add(0.04, 1.8, 1.4, fr, 9.13, 1.2, -10.2 + i * 1.53); }
for (let i = 0; i < 15; i++) for (let y = 0; y < 4; y++) for (let k = 0; k < 6; k++) goods[1].push([9.08, 0.52 + y * 0.45, -10.75 + i * 1.53 + k * 0.21, 0.13, 0.28, 0.14, PAL[(i * 5 + y * 3) % PAL.length]]);
const lab = canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(0,0,0,.28)'; c.fillRect(0, 0, w, 12); c.fillRect(0, h - 12, w, 12); c.fillStyle = '#d0d0d0'; c.beginPath(); c.arc(64, 54, 30, 0, 7); c.fill(); c.fillStyle = 'rgba(20,20,20,.75)'; c.fillRect(24, 92, 80, 9); c.fillRect(40, 45, 48, 18); });
goods.forEach((a, t) => { const m = new THREE.InstancedMesh(t ? new THREE.CylinderGeometry(0.5, 0.5, 1, 10) : new THREE.BoxGeometry(1, 1, 1), S('#fff', { roughness: 0.5, map: lab }), a.length), M = new THREE.Matrix4(), c = new THREE.Color(); m.castShadow = m.receiveShadow = true;
  a.forEach((g, i) => { M.compose(V(g), new THREE.Quaternion(), new THREE.Vector3(t ? g[5] : g[3], g[4], g[5])); m.setMatrixAt(i, M); m.setColorAt(i, c.set(g[6])); }); scene.add(m); });
for (const s of [-1, 1]) for (const x of [4.2, 7.2]) { add(0.8, 0.9, 2.6, S('#3a4652'), s * x, 0.45, -11.4); add(0.6, 0.04, 2.0, S('#14171b', { roughness: 0.4 }), s * x, 0.93, -11.6); add(0.4, 0.35, 0.3, dark, s * x, 1.15, -10.3); add(0.06, 2.1, 0.06, white, s * x + 0.35, 1.05, -10.2); add(0.4, 0.4, 0.12, new THREE.MeshStandardMaterial({ color: '#1f8a5b', emissive: '#1f8a5b', emissiveIntensity: 0.8 }), s * x + 0.35, 2.2, -10.2); }
const fruit = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 10, 8), S('#fff', { roughness: 0.5 }), 560); { let i = 0; const M = new THREE.Matrix4(), c = new THREE.Color(); for (const [x, col] of [[-6.6, '#e23b2e'], [-3.3, '#f39a1d'], [0, '#7bb842'], [3.3, '#f2d13a'], [6.6, '#8b3a78']]) { add(2.4, 0.75, 1.5, S('#9b6b3f'), x, 0.38, 12.3); for (let k = 0; k < 112; k++) { const a = k % 14, b = (k / 14 | 0) % 8; M.makeTranslation(x - 1.05 + a * 0.16, 0.84 + 0.07 * R(), 11.72 + b * 0.165); fruit.setMatrixAt(i, M); fruit.setColorAt(i++, c.set(col).offsetHSL(0, 0, (R() - 0.5) * 0.08)); } } } fruit.castShadow = true; scene.add(fruit);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), S('#39424f', { roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.y = -0.31; ground.receiveShadow = true; scene.add(ground);
// ceiling (only in the shots from inside) with light panels and the hatch
const roof = new THREE.Group(); scene.add(roof); const ceilM = S('#565d66', { roughness: 1, side: THREE.DoubleSide }), panelM = new THREE.MeshBasicMaterial({ toneMapped: false });
const pl = (w, d, x, z) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), ceilM); o.rotation.x = Math.PI / 2; o.position.set(x, 5, z); roof.add(o); }; pl(20, 16.2, 0, -6.9); pl(20, 12, 0, 9); pl(9.2, 1.8, -5.4, 2.1); pl(9.2, 1.8, 5.4, 2.1);
for (const x of [-8, -4, 0, 4, 8]) for (const z of [-12, -8.5, -5, -1.5, 5.5, 9, 12.5]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.06, 2.2), panelM); p.position.set(x, 4.9, z); roof.add(p); }
for (let z = -13; z < 15; z += 3.5) { const b = new THREE.Mesh(new THREE.BoxGeometry(20, 0.3, 0.16), S('#3b4149')); b.position.set(0, 4.75, z + 0.35); if (Math.abs(z + 0.35 - 2.1) > 1.2) roof.add(b); }
const duct = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 29, 20), S('#aab2ba', { metalness: 0.7, roughness: 0.4 })); duct.rotation.x = Math.PI / 2; duct.position.set(-2, 4.35, 0); roof.add(duct);
const hatch = new THREE.Group(); hatch.position.set(0, 5, 2.1); roof.add(hatch); add(1.5, 0.12, 1.5, S('#c23a22', { metalness: 0.2 }), 0, 0.16, 0, hatch); for (const [w, d, x, z] of [[1.7, 0.12, 0, 0.8], [1.7, 0.12, 0, -0.8], [0.12, 1.7, 0.8, 0], [0.12, 1.7, -0.8, 0]]) add(w, 0.2, d, S('#e8b21c'), x, -0.02, z, hatch);
const slitM = new THREE.MeshBasicMaterial({ color: new THREE.Color(7, 6, 4.2), toneMapped: false }); for (const [w, d, x, z] of [[1.5, 0.045, 0, 0.72], [1.5, 0.045, 0, -0.72], [0.045, 1.5, 0.72, 0], [0.045, 1.5, -0.72, 0]]) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, 0.03, d), slitM); o.position.set(x, 0.08, z); hatch.add(o); }
const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.04, 10, 30), steel); wheel.rotation.x = Math.PI / 2; wheel.position.y = 0.02; hatch.add(wheel); for (let i = 0; i < 3; i++) { const b = add(0.56, 0.04, 0.04, steel, 0, 0.02, 0, hatch); b.rotation.y = i * Math.PI / 3; }
const hatchL = new THREE.SpotLight('#ffe9bf', 0, 12, 0.32, 0.8, 0.5); hatchL.position.set(0, 7, 2.1); hatchL.target.position.set(0, 0, 2.1); scene.add(hatchL, hatchL.target);

// ---------------------------------------------------------------- 100 people
const N = 100, SK = ['#f2c9a5', '#e0a97f', '#c58656', '#8d5a3a', '#5f3b28'], TOP = ['#e4572e', '#2e86ab', '#f3a712', '#7a5195', '#3aa17e', '#d1495b', '#edf0f2', '#31486b', '#f08fb0', '#74a33c'], TR = ['#2f3b52', '#3c3c44', '#6b5b4a', '#26303a', '#54688a'], HA = ['#2a1c14', '#4b2e1b', '#8a5a2b', '#d9b26a', '#17171a', '#9a9a9a'];
const G = { body: new THREE.CapsuleGeometry(0.19, 0.4, 6, 14).scale(1, 1, 0.78), head: new THREE.SphereGeometry(0.165, 18, 14), hair: new THREE.SphereGeometry(0.18, 18, 12, 0, 7, 0, 1.75).rotateX(-0.42), leg: new THREE.CapsuleGeometry(0.085, 0.55, 4, 10).translate(0, -0.33, 0), arm: new THREE.CapsuleGeometry(0.06, 0.42, 4, 10).translate(0, -0.24, 0), eye: new THREE.SphereGeometry(0.022, 8, 6), shoe: new THREE.BoxGeometry(0.15, 0.1, 0.27).translate(0, -0.7, 0.05) };
const IM = {}; for (const [k, g, n] of [['body', 'body', 1], ['head', 'head', 1], ['hair', 'hair', 1], ['leg', 'leg', 2], ['shoe', 'shoe', 2], ['arm', 'arm', 2], ['hand', 'eye', 2], ['eye', 'eye', 2]]) { const m = new THREE.InstancedMesh(G[g], S('#fff', { roughness: k === 'eye' ? 0.3 : 0.85 }), N * n); m.castShadow = k !== 'eye'; m.receiveShadow = true; m.frustumCulled = false; scene.add(m); IM[k] = m; }
const AISLE = [-8, -4, 0, 4, 8], PP = Array.from({ length: N }, (_, i) => { const r = rng(100 + i), o = { i, ph: r() * 40, sp: 0.75 + r() * 0.55, lat: (r() - 0.5) * 1.5, h: 0.93 + r() * 0.16, fallDir: r() < 0.5 ? -1 : 1, wob: r() * 6.28, r: r() };
  const pts = []; let a = r() * 5 | 0, top = r() < 0.5; const zT = () => -8.6 + o.lat * 0.7 - r() * 0.6, zB = () => 9.4 + o.lat * 0.7 + r() * 0.5; for (let k = 0; k < 8; k++) { const x = AISLE[a] * 0.97 + o.lat * 0.6; pts.push([x, top ? zT() : zB()], [x, top ? zB() : zT()]); top = !top; let b; do b = r() * 5 | 0; while (b === a); a = b; } pts.push(pts[0].slice());
  o.pts = pts; o.len = [0]; for (let k = 1; k < pts.length; k++) o.len.push(o.len[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1])); o.start = r() * o.len.at(-1);
  // place in the crowd in front of the door
  const ring = Math.floor(Math.sqrt(i * 1.35)), col = i % 11; o.cx = (col - 5) * 0.78 + (Math.floor(i / 11) % 2) * 0.39 + (r() - 0.5) * 0.25; o.cz = -12.3 + Math.floor(i / 11) * 0.95 + (r() - 0.5) * 0.3; o.skin = SK[r() * 5 | 0]; o.top = TOP[r() * 10 | 0]; o.tr = TR[r() * 5 | 0]; o.hair = HA[r() * 6 | 0]; o.down = EP.sim.down[i]; return o; });
{ const c = new THREE.Color(); PP.forEach((p, i) => { IM.body.setColorAt(i, c.set(p.top)); IM.head.setColorAt(i, c.set(p.skin)); IM.hair.setColorAt(i, c.set(p.hair)); for (const s of [0, 1]) { const j = i * 2 + s; IM.leg.setColorAt(j, c.set(p.tr)); IM.shoe.setColorAt(j, c.set('#1d1f24')); IM.arm.setColorAt(j, c.set(p.top)); IM.hand.setColorAt(j, c.set(p.skin)); IM.eye.setColorAt(j, c.set('#101014')); } }); }
const path = (p, d) => { const L = p.len.at(-1); d = ((d % L) + L) % L; let k = 1; while (p.len[k] < d) k++; const a = p.pts[k - 1], b = p.pts[k], s = p.len[k] - p.len[k - 1] || 1, u = (d - p.len[k - 1]) / s; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), Math.atan2(b[0] - a[0], b[1] - a[1])]; };
const walk = (p, t, k) => { const d = p.start + (t + p.ph) * p.sp * k, q = path(p, d), q2 = path(p, d + 0.45), dx = q2[0] - q[0], dz = q2[1] - q[1]; return [(q[0] + q2[0]) / 2, (q[1] + q2[1]) / 2, Math.hypot(dx, dz) > 0.02 ? Math.atan2(dx, dz) : q[2], d]; };
const g0 = new THREE.Matrix4(), g1 = new THREE.Matrix4(), g2 = new THREE.Matrix4(), e = new THREE.Euler(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
const loc = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => g1.compose(new THREE.Vector3(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), one.clone().multiplyScalar(s));
function pose(p, x, z, ry, o) { const i = p.i, f = o.fall || 0, fe = f <= 0 ? 0 : f < 1 ? 1 - Math.cos(f * Math.PI / 2) : 1, sw = o.step ? Math.sin(o.step) : 0, am = o.amp || 0, bob = o.step ? Math.abs(Math.cos(o.step)) * 0.03 * am : 0;
  g0.compose(new THREE.Vector3(x, 0.02 + bob + fe * 0.15, z), q.setFromEuler(e.set(fe * p.fallDir * 1.5 + (o.lean || 0), ry, (o.sway || 0) * (1 - fe), 'YXZ')), one.clone().multiplyScalar(p.h));
  const put = (m, j) => IM[m].setMatrixAt(j, g2.multiplyMatrices(g0, g1)); const hd = o.head || 0;
  loc(0, 1.05, 0); put('body', i); loc(0, 1.56 - hd * 0.02, hd * 0.07, hd * 0.45); put('head', i); put('hair', i);
  for (const s of [0, 1]) { const k = s ? 1 : -1, j = i * 2 + s, L = k * sw * 0.55 * am; loc(k * 0.1, 0.77, 0, L, 0, 0); put('leg', j); put('shoe', j);
    const up = o.arms || 0, rx = lerp(-L * 0.9, -2.35 + (o.bang ? 0.45 * Math.sin(o.bang + k) : 0), up), rz = lerp(k * 0.13, -k * 0.35 * (o.hold || 0) + k * 0.1, up); loc(k * 0.24, 1.28, 0, rx, 0, rz); put('arm', j);
    const hnd = new THREE.Vector3(0, -0.5, 0).applyMatrix4(g1); loc(hnd.x, hnd.y, hnd.z, 0, 0, 0, 3); put('hand', j); loc(k * 0.06, 1.57 - hd * 0.09, 0.155 + hd * 0.04, 0, 0, 0, fe > 0.6 ? 0.001 : 1); put('eye', j); } }
// breath: small red puffs that leave every mouth and fill the hall from the top down
const gas = Array.from({ length: 260 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT(), color: '#ff3b1f', transparent: true, opacity: 0, depthWrite: false })); scene.add(s); s.userData = { x: (R() - 0.5) * 19, z: (R() - 0.5) * 29, y: R(), ph: R(), sz: 2.2 + R() * 2.6 }; return s; });
function SOFT() { return SOFT.t ||= canvasTex(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(.5, 'rgba(255,255,255,.28)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }); }

const cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 120), post = makePost(ren, scene, cam, RW, RH, { fast: true, aoRadius: 0.7, aoIntensity: 2.2, bloom: true, vignette: 0.42, dof: null, blur: 0, band: 2 });
post.tilt.forEach(p => { p.enabled = false; });
const SH = EP.shots, simDay = d => { const a = EP.sim.days, k = Math.max(0, Math.min(a.length - 1e-6, d)); const i = Math.floor(k), u = k - i, c0 = i ? a[i - 1].co2 : 0.04; return lerp(c0, a[Math.min(i, a.length - 1)].co2, u); };
function draw(t) {
  const s = SH.find(x => t < x.t1) || SH.at(-1), lt = t - s.t0, D = s.t1 - s.t0, u = cl(lt / D), day_ = lerp(s.day0, s.day1, cl(lt / (D * (s.dayEnd || 1))) ** (s.pow || 1)), U = s.lin ? u : ease(u);
  const a = V(s.cam0[0]).lerp(V(s.cam1[0]), U), b = V(s.cam0[1]).lerp(V(s.cam1[1]), U); let shut = 1;
  if (s.mode === 'door') { shut = 0.35 + 0.65 * cl((lt - 0.05) / 0.85) ** 3; const k = lt - 1.0; if (k > 0) { const A = 0.16 * Math.exp(-k * 6); a.y += A * Math.sin(k * 60); a.x += A * 0.6 * Math.sin(k * 47); } }
  cam.position.copy(a); cam.lookAt(b); cam.fov = lerp(s.fov || 40, s.fov1 || s.fov || 40, U); cam.updateProjectionMatrix();
  const Lg = Array.isArray(s.light) ? lerp(s.light[0], s.light[1], u) : s.light, gs = Array.isArray(s.gas) ? lerp(s.gas[0], s.gas[1], u) : s.gas || 0, flick = Lg < 0.6 && Math.sin(t * 31) * Math.sin(t * 7.3) > 0.75 ? 0.55 : 1;
  hemi.intensity = 0.12 + 0.85 * Lg * flick; sun.intensity = 0.25 + 2.3 * Lg * flick; sun.color.set('#fff3df').lerp(new THREE.Color('#ff8a6a'), cl(gs * 0.8)); scene.environmentIntensity = 0.06 + 0.3 * Lg; panelM.color.setRGB(2.6 * Lg * flick + 0.1, 2.6 * Lg * flick + 0.1, 2.4 * Lg * flick + 0.1); fr.emissiveIntensity = 0.7 * Lg;
  roof.visible = !!s.roof; sun.castShadow = true; front.visible = !s.roof; hatchL.intensity = s.hatch ? 260 * ease((lt - s.hatch) / 0.8) : 0; slitM.color.setRGB(7, 6, 4.2).multiplyScalar(s.hatch ? 0.15 + 0.85 * ease((lt - s.hatch) / 0.6) : 0.15);
  scene.fog = gs > 0 ? new THREE.Fog(new THREE.Color('#4a120c').multiplyScalar(0.4 + Lg * 0.6), 8, 150 - 40 * gs) : null;
  leaf.forEach(g => g.position.set(g.userData.s * (1.39 + 2.35 * (1 - shut)), 0, -14.95)); beamL.intensity = 20 * (1 - shut); const heat = s.mode === 'door' ? cl((lt - 1.1) / 1.6) : 1, glowS = s.mode === 'door' && lt > 1.1 ? 1 : 0.12; seam.material.color.setRGB(5.5 * glowS, 1.7 * glowS, 0.35 * glowS); seam.scale.y = Math.max(0.01, heat); seam.position.y = 1.78 * heat; seam.visible = shut >= 1;
  rim.intensity = s.rim || (s.mode === 'door' && lt > 1.1 ? 14 + 6 * Math.sin(t * 43) * Math.sin(t * 17) : 0); IM.body.visible = IM.head.visible = IM.hair.visible = IM.leg.visible = IM.shoe.visible = IM.arm.visible = IM.hand.visible = IM.eye.visible = !s.empty;
  { const on = s.mode === 'door' && lt > 1.1 && lt < 3.4, M = new THREE.Matrix4(); for (let i = 0; i < 140; i++) { const r = rng(i + 5), v = [r(), r(), r(), r()], ag = (lt * 1.9 + v[3]) % 1, y0 = 3.5 * heat; M.makeScale(on ? 1 - ag : 0, on ? 1 - ag : 0, on ? 1 - ag : 0); M.setPosition((v[0] - 0.5) * 3.4 * ag, y0 + 1.6 * v[1] * ag - 4 * ag * ag, -14.7 + v[2] * 2.6 * ag); sparkM.setMatrixAt(i, M); } sparkM.instanceMatrix.needsUpdate = true; }
  const sick = s.sick || 0, spd = (s.speed ?? 1) * (1 - 0.6 * sick); let up = 0;
  for (const p of PP) { const isDown = p.down <= day_; if (!isDown) up++; const rate = s.day1 - s.day0; const tf = isDown ? (p.down <= s.day0 || rate <= 0 ? -9 : D * (s.dayEnd || 1) * ((p.down - s.day0) / rate) ** (1 / (s.pow || 1))) : 1e9;
    if (s.mode === 'door') { const c = ease((lt - 0.2 - p.r * 0.4) / 1.8), x = p.cx * (1.1 - 0.08 * c), z = p.cz + (1 - c) * 1.6 , bang = p.cz < -11.5 && lt > 1.4; pose(p, x, z, Math.PI + (p.r - 0.5) * 0.35, { step: c < 1 && c > 0 ? t * 9 + p.wob : 0, amp: c > 0 && c < 1 ? 0.8 : 0, arms: bang ? ease((lt - 1.4) / 0.3) : p.r > 0.72 ? ease((lt - 1.2) / 0.4) * 0.9 : 0, bang: t * 13 + p.wob }); continue; }
    if (p.i === s.hero) { pose(p, 0, 2.6, Math.PI * 0 + 0.1, { head: -1.4, sway: 0.03 * Math.sin(t * 1.7) }); continue; }
    const near = (x, z) => s.roof && Math.hypot(x - a.x, z - a.z) < (s.near ?? 2.4);
    const tt = Math.min(lt, Math.max(tf, -9) === -9 ? 0 : tf), w = walk(p, s.t0 + tt, spd), stop = sick > 0 && p.r < sick * 0.6, base = stop ? walk(p, s.t0, spd) : w; const f = isDown ? cl((lt - tf) / 0.75) : 0;
    if (near(base[0], base[1])) { base[1] = -200; } const fx = ease(f) * (p.lat * 0.75), fz = ease(f) * (p.wob - 3.1) * 0.35;
    pose(p, base[0] + fx, base[1] + fz, base[2] + ease(f) * (p.r - 0.5) * 2.2, { fall: f, step: isDown || stop ? 0 : w[3] * 4.4 + p.wob, amp: 1 - 0.45 * sick, head: sick * (p.r < 0.75 ? 1 : 0.3), arms: sick > 0.3 && (p.r < 0.4 || stop) && !f ? 1 : 0, hold: 1, sway: sick * 0.09 * Math.sin(t * 1.6 + p.wob), lean: sick * 0.12 }); }
  for (const k in IM) IM[k].instanceMatrix.needsUpdate = true;
  gas.forEach((g, i) => { const d = g.userData, ag = (t * 0.22 + d.ph) % 1; if (s.breath && i < 200) { const p = PP[i % N], w = walk(p, s.t0 + lt, spd), k = (t * 0.55 + d.ph) % 1; g.visible = true; g.position.set(w[0] + Math.sin(w[2]) * (0.25 + k * 0.7), 1.5 * p.h + k * 1.3, w[1] + Math.cos(w[2]) * (0.25 + k * 0.7)); g.scale.setScalar(0.18 + k * 0.95); g.material.opacity = 0.62 * Math.sin(Math.PI * Math.min(1, k * 1.02)) * cl(lt * 2); return; }
    const o = cl(gs * 1.3 - d.y * 0.4); g.visible = o > 0.01 && !(s.roof && Math.hypot(d.x - a.x, d.z - a.z) < 7); g.position.set(d.x + Math.sin(t * 0.4 + d.ph * 6) * 0.8, 1 + d.y * 3.2, d.z + Math.cos(t * 0.3 + d.ph * 9) * 0.8); g.scale.setScalar(d.sz * (1 + 0.15 * Math.sin(t + d.ph * 6))); g.material.opacity = 0.17 * o; });
  post.composer.render(); ctx.drawImage(canvas, 0, 0, W, H); hud(t, s, lt, day_, up);
}
function text(x, y, str, size, fill, al = 'center', sw = 0.16) { ctx.font = `${size}px Anton`; ctx.textAlign = al; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'round'; ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = size * 0.18; ctx.strokeStyle = '#0a0b0e'; ctx.lineWidth = size * sw; ctx.strokeText(str, x, y); ctx.shadowBlur = 0; ctx.fillStyle = fill; ctx.fillText(str, x, y); }
function hud(t, s, lt, day_, up) {
  const k = LONG ? H / 1080 * 0.8 : W / 1080, X = LONG ? 60 * k : 64 * k, y0 = LONG ? 130 * k : 330 * k; if (s.hud !== false) {
    const dn = Math.max(1, Math.floor(day_ + 1e-6) + (day_ >= 7 ? 0 : 1)); text(X, y0, `DAY ${dn}`, 120 * k, '#fff', 'left', 0.13); const cx = W - X; ctx.font = `${150 * k}px Anton`; text(cx, y0, String(up), 150 * k, up === 100 ? '#fff' : up > 40 ? '#ffc21a' : '#ff3b26', 'right', 0.12); text(cx, y0 + 58 * k, 'STILL STANDING', 44 * k, '#fff', 'right', 0.16);
    if (s.co2) { const v = simDay(day_), a = cl(lt / 0.3), bx = X, by = y0 + 34 * k, bw = 360 * k, bh = 26 * k; ctx.globalAlpha = a; ctx.fillStyle = 'rgba(8,9,12,.8)'; ctx.fillRect(bx - 6 * k, by - 6 * k, bw + 12 * k, bh + 12 * k); ctx.fillStyle = '#ff3b26'; ctx.fillRect(bx, by, bw * cl(v / 11), bh); text(bx, by + 92 * k, `CO₂  ${v.toFixed(1)}%`, 50 * k, '#ff6a4d', 'left', 0.16); ctx.globalAlpha = 1; } }
  // captions: up to three words, the spoken one is yellow
  const g = EP.caps?.find(c => t >= c.t0 && t < c.t1); if (g) { let size = 118 * k; ctx.font = `${size}px Anton`; const sp = size * 0.24; let ws = g.w.map(x => ctx.measureText(x.s).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1); const mx = W * 0.86; if (tot > mx) { size *= mx / tot; ctx.font = `${size}px Anton`; ws = g.w.map(x => ctx.measureText(x.s).width); tot = ws.reduce((a, b) => a + b, 0) + size * 0.24 * (ws.length - 1); } const pop = 0.9 + 0.1 * ease((t - g.t0) / 0.1); size *= pop; let x = W / 2 - tot * pop / 2; const y = LONG ? H * 0.9 : H * 0.7; g.w.forEach((w, i) => { text(x, y, w.s, size, t >= w.a && (i === g.w.length - 1 || t < g.w[i + 1].a) ? '#ffc21a' : '#fff', 'left', 0.17); x += (ws[i] + sp) * pop; }); }
}
window.renderFrame = (t, type = 'image/jpeg', ql = 0.95) => { draw(t); return out.toDataURL(type, ql); };
draw(0); window.ready = true;

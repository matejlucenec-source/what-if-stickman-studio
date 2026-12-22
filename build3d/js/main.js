import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { build1975 } from './house1975.js';
import { build2025 } from './house2025.js';
import { gradientBg } from './env.js';
import { makePost } from './post.js';
import { DETAILS } from './details.js';

const Q = new URLSearchParams(location.search); const MODE = Q.get('mode') || '1975';
const ERA = {
  1975: { build: build1975, bg: ['#f6c79a', '#e9a77d'], sun: ['#ffc98f', 3.6, [-14, 9.5, 9]], hemi: ['#ffe2c2', '#7a5b3a', 0.9], env: 0.25, exposure: 1.0, tint: [1.04, 1.0, 0.93], focus: [0, 1.8, 0.8] },
  2025: { build: build2025, bg: ['#bfe1fb', '#e8f4fc'], sun: ['#fff6ea', 3.8, [-9, 16, 11]], hemi: ['#d9ecff', '#8a8f70', 0.85], env: 0.3, exposure: 0.95, tint: [0.98, 1.0, 1.03], focus: [0, 2.2, 0.8] },
};
function makeView(canvas, era, w, h, cam) {
  const E = ERA[era];
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(w, h, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = E.exposure;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene(); scene.background = gradientBg(...E.bg);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = E.env;
  const hemi = new THREE.HemisphereLight(E.hemi[0], E.hemi[1], E.hemi[2]); scene.add(hemi);
  const sun = new THREE.DirectionalLight(E.sun[0], E.sun[1]); sun.position.set(...E.sun[2]); sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096); const sc = sun.shadow.camera; sc.left = -16; sc.right = 16; sc.top = 16; sc.bottom = -16; sc.near = 1; sc.far = 60;
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.025; sun.shadow.radius = 4; scene.add(sun); scene.add(sun.target);
  const world = E.build(); scene.add(world.root);
  const camera = new THREE.PerspectiveCamera(cam.fov, w / h, 0.5, 200);
  const tgt = new THREE.Vector3(...cam.target); const az = cam.az * Math.PI / 180, el = cam.el * Math.PI / 180;
  camera.position.set(tgt.x - Math.sin(az) * Math.cos(el) * cam.dist, tgt.y + Math.sin(el) * cam.dist, tgt.z + Math.cos(az) * Math.cos(el) * cam.dist);
  camera.lookAt(tgt);
  if (cam.shiftY || cam.shiftX) camera.setViewOffset(w, h, cam.shiftX || 0, cam.shiftY || 0, w, h);
  const post = makePost(renderer, scene, camera, w, h, { fast: Q.get('fast') === '1', focusY: cam.focusY, band: cam.band, blur: cam.blur, tint: E.tint, vignette: cam.vignette });
  return { renderer, scene, camera, world, post };
}
const views = [];
const CAM = { fov: 26, az: 40, el: 38, dist: 56, target: [1.1, 1.6, 0.8], shiftY: -170, focusY: 0.43, band: 0.14, blur: 7, vignette: 0.38 };
const camOverride = Q.get('cam') ? JSON.parse(Q.get('cam')) : {};
function makeDetailView(canvas, build, w, h) {
  const D = build();
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(w, h, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(); scene.background = gradientBg(...D.bg);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = D.env;
  scene.add(new THREE.HemisphereLight(...D.hemi));
  const sun = new THREE.DirectionalLight(D.sun[0], D.sun[1]); sun.position.set(...D.sun[2]); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
  const sc = sun.shadow.camera; sc.left = sc.bottom = -D.shadow; sc.right = sc.top = D.shadow; sc.near = 0.1; sc.far = 30; sun.shadow.bias = -0.0004; sun.shadow.normalBias = D.nb ?? 0.012; sun.shadow.radius = 6; sun.shadow.blurSamples = 16;
  scene.add(sun); scene.add(D.root);
  const camera = new THREE.PerspectiveCamera(D.cam.fov, w / h, 0.01, 100); camera.position.set(...D.cam.pos); camera.lookAt(new THREE.Vector3(...D.cam.look));
  const focus = camera.position.distanceTo(new THREE.Vector3(...D.focusAt));
  const post = makePost(renderer, scene, camera, w, h, { dof: { focus, aperture: D.aperture, maxblur: D.maxblur }, bloom: D.bloom, aoRadius: D.ao[0], aoIntensity: D.ao[1], vignette: 0.3, tint: [1, 1, 1] });
  return { renderer, scene, camera, world: D, post, detail: D };
}
function drawLabels(v) {
  const D = v.detail; v.camera.updateMatrixWorld(true); const ov = document.getElementById('ov'); const W = 1080, H = 1920; let html = '<div class="topfade"></div>';
  if (D.title) html += `<div class="head shadow" style="top:250px;--acc:${D.acc}"><div class="dtitle">${D.title}</div><div class="bar"></div>${D.sub ? `<div class="sub">${D.sub}</div>` : ''}</div>`;
  for (const [t, c, x] of D.heads || []) html += `<div class="dhead shadow" style="left:${x - 200}px;color:${c}">${t}</div>`;
  if (D.note) html += `<div class="note">${D.note}</div>`;
  const pts = D.labels.map((L, i) => { const p = new THREE.Vector3(...L.pos).project(v.camera); const x = (p.x * 0.5 + 0.5) * W, y = (-p.y * 0.5 + 0.5) * H;
    let lx = x + L.dx, ly = y + L.dy; if (D.stackLabels) { const left = L.stack < 3; lx = left ? 230 : 850; ly = left ? 1260 + L.stack * 95 : 1200 + (L.stack - 3) * 95; } return { x, y, lx, ly, t: L.text }; });
  pts.forEach((q, i) => html += `<div class="lab" id="lab${i}" style="left:${q.lx}px;top:${q.ly}px">${q.t}</div>`);
  ov.innerHTML = html;
  let svg = '';
  pts.forEach((q, i) => { const el = document.getElementById('lab' + i); const hw = el.offsetWidth / 2 + 24; q.lx = Math.min(W - hw, Math.max(hw, q.lx)); el.style.left = q.lx + 'px';
    svg += `<line x1="${q.x}" y1="${q.y}" x2="${q.lx}" y2="${q.ly}" stroke="white" stroke-width="3" opacity=".9"/><circle cx="${q.x}" cy="${q.y}" r="7" fill="white" stroke="rgba(0,0,0,.4)" stroke-width="2"/>`; });
  ov.insertAdjacentHTML('afterbegin', `<svg width="${W}" height="${H}" style="position:absolute;left:0;top:0;filter:drop-shadow(0 2px 4px rgba(0,0,0,.5))">${svg}</svg>`);
}
if (DETAILS[MODE]) {
  views.push(makeDetailView(document.getElementById('c1'), DETAILS[MODE], 1080, 1920));
} else if (MODE === 'compare') {
  const c = { ...CAM, fov: 24, dist: 50, target: [1.2, 1.6, 0.8], shiftX: -110, focusY: 0.5, band: 0.22, blur: 5, vignette: 0.3, ...camOverride };
  views.push(makeView(document.getElementById('c1'), '1975', 1080, 960, { ...c, shiftY: 10, focusY: 0.5 }));
  views.push(makeView(document.getElementById('c2'), '2025', 1080, 960, { ...c, shiftY: -80, focusY: 0.42 }));
} else {
  const per = { 1975: { dist: 58, target: [0.0, 1.6, 0.9] }, 2025: { dist: 60, target: [0.7, 1.8, 0.9] } };
  views.push(makeView(document.getElementById('c1'), MODE, 1080, 1920, { ...CAM, ...per[MODE], ...camOverride }));
}
document.body.dataset.mode = MODE;
if (views[0].detail) drawLabels(views[0]);
window.renderAt = (t) => { const t0 = performance.now(); for (const v of views) { v.world.update(t); v.post.composer.render(); } const gl = views[0].renderer.getContext(); gl.finish(); return performance.now() - t0; };
window.ready = true;
// benchmark: render n frames at 30 fps and read every frame back to CPU (what a video exporter must do)
window.bench = (n = 30, t0 = 0) => {
  const v = views[0]; const gl = v.renderer.getContext(); const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight; const buf = new Uint8Array(W * H * 4);
  window.renderAt(t0); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf); // warm-up (shader compile)
  const s = performance.now();
  for (let i = 1; i <= n; i++) { window.renderAt(t0 + i / 30); for (const vv of views) { const g = vv.renderer.getContext(); g.readPixels(0, 0, g.drawingBufferWidth, g.drawingBufferHeight, g.RGBA, g.UNSIGNED_BYTE, buf); } }
  return (performance.now() - s) / n;
};

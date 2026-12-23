// Episode player: window.renderFrame(t) poses + renders the shot that is on screen at second t (deterministic, no captions).
// Shots come from the episode JSON ("shots"); each shot names a set (site75, site25, brick, found, panel, tools, compare),
// an action and a camera move (cam0 -> cam1). Sets are built lazily, so a time range only builds what it needs.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { build1975 } from './house1975.js';
import { build2025 } from './house2025.js';
import { detailBrick, detailFoundation, detailPanel, detailTools } from './details.js';
import { gradientBg } from './env.js';
import { makePost } from './post.js';
import { rbox, mat, canvasTex, cyl, at } from './util.js';

const Q = new URLSearchParams(location.search);
const SCALE = Number(Q.get('scale') || 1);
const W = Math.round(1080 * SCALE), H = Math.round(1920 * SCALE);
const SS = Number(Q.get('ss') || 1.5);                  // supersampling: render at SS x, downscale into the output canvas
const RW = Math.round(W * SS), RH = Math.round(H * SS);
const EP = await (await fetch(Q.get('ep'))).json();
const SHOTS = EP.shots;

const canvas = document.getElementById('gl'); canvas.width = RW; canvas.height = RH;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(RW, RH, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const out = document.getElementById('out'); out.width = W; out.height = H; const ctx = out.getContext('2d'); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
const pmrem = new THREE.PMREMGenerator(renderer); const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * x);
const lerp = (a, b, u) => a + (b - a) * u;
const lerpA = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const clamp01 = x => Math.max(0, Math.min(1, x));

function lights(scene, sun, hemi, shadow, nb = 0.012) {
  scene.add(new THREE.HemisphereLight(...hemi));
  const L = new THREE.DirectionalLight(sun[0], sun[1]); L.position.set(...sun[2]); L.castShadow = true; L.shadow.mapSize.set(4096, 4096);
  const c = L.shadow.camera; c.left = c.bottom = -shadow; c.right = c.top = shadow; c.near = shadow > 5 ? 1 : 0.1; c.far = shadow > 5 ? 60 : 30;
  L.shadow.bias = shadow > 5 ? -0.0003 : -0.0004; L.shadow.normalBias = nb; L.shadow.radius = 4; scene.add(L); scene.add(L.target);
}

// ---------------------------------------------------------------- calendar prop (pages flip while the site waits)
function calendar() {
  const g = new THREE.Group(); const days = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14];
  g.add(at(cyl(0.06, 0.07, 2.2, mat('#8a6a48', 0.9), 10), 0, 1.1, -0.05));
  g.add(at(rbox(0.95, 1.15, 0.06, mat('#6d5138', 0.8), 0.02), 0, 1.75, 0));
  const pages = days.map((d, i) => {
    const tex = canvasTex(256, 300, (x, w, h) => { x.fillStyle = '#f7f3ea'; x.fillRect(0, 0, w, h); x.fillStyle = '#c9362b'; x.fillRect(0, 0, w, 70);
      x.fillStyle = '#fff'; for (let k = 0; k < 6; k++) { x.beginPath(); x.arc(30 + k * 40, 35, 9, 0, 7); x.fill(); }
      x.fillStyle = '#2a2a2a'; x.font = 'bold 170px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(String(d), w / 2, 190); });
    const piv = new THREE.Group(); piv.position.set(0, 2.25, 0.04 + (days.length - i) * 0.0015);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.95), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide }));
    m.position.y = -0.475; m.castShadow = true; piv.add(m); g.add(piv); return piv; });
  g.userData.pages = pages;
  g.flip = (lt) => { const rate = 3.2; pages.forEach((p, i) => { const u = clamp01((lt * rate - i) / 0.8); p.rotation.x = -Math.PI * 0.95 * ease(u); p.visible = u < 1; }); };
  g.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } });
  return g;
}

// ---------------------------------------------------------------- sets
const SITE = {
  site75: { build: () => build1975(), bg: ['#f6c79a', '#e9a77d'], sun: ['#ffc98f', 3.6, [-14, 9.5, 9]], hemi: ['#ffe2c2', '#7a5b3a', 0.9], env: 0.25, exposure: 1.0, tint: [1.04, 1.0, 0.93] },
  site25: { build: () => build2025({ timelapse: true }), bg: ['#bfe1fb', '#e8f4fc'], sun: ['#fff6ea', 3.8, [-9, 16, 11]], hemi: ['#d9ecff', '#8a8f70', 0.85], env: 0.3, exposure: 0.95, tint: [0.98, 1.0, 1.03] },
};
const DETAIL = { brick: detailBrick, found: detailFoundation, panel: detailPanel, tools: detailTools };
const sets = {};
function getSet(name) {
  if (sets[name]) return sets[name];
  const scene = new THREE.Scene(); scene.environment = envTex;
  const camera = new THREE.PerspectiveCamera(30, W / H, SITE[name] ? 0.5 : 0.02, SITE[name] ? 300 : 120);   // sane near plane: no z-fighting stripes
  let S;
  if (SITE[name]) {
    const C = SITE[name]; const world = C.build(); scene.add(world.root); scene.background = gradientBg(...C.bg); scene.environmentIntensity = C.env;
    lights(scene, C.sun, C.hemi, 18, 0.03);
    let cal = null; if (name === 'site75') { cal = calendar(); cal.position.set(3.4, 0, 7.6); cal.rotation.y = -0.45; world.root.add(cal); }
    const post = makePost(renderer, scene, camera, RW, RH, { tint: C.tint, vignette: 0.28, blur: 7 * SCALE * SS, focusY: 0.5, band: 0.16 });
    S = { kind: 'site', scene, camera, post, world, cal, exposure: C.exposure };
  } else {
    const D = DETAIL[name](); scene.add(D.root); scene.background = gradientBg(...D.bg); scene.environmentIntensity = D.env;
    lights(scene, D.sun, D.hemi, D.shadow, D.nb ?? 0.012);
    const post = makePost(renderer, scene, camera, RW, RH, { dof: { focus: 1, aperture: D.aperture, maxblur: D.maxblur }, bloom: D.bloom, aoRadius: D.ao[0], aoIntensity: D.ao[1], vignette: 0.24, tint: [1, 1, 1] });
    S = { kind: 'detail', scene, camera, post, D, h: D.h || {}, exposure: 1.0 };
  }
  return sets[name] = S;
}

function setCamera(S, shot, t) {
  const u = ease((t - shot.t0) / Math.max(0.01, shot.t1 - shot.t0));
  const c0 = shot.cam0, c1 = shot.cam1 || shot.cam0; const cam = S.camera;
  cam.fov = lerp(c0.fov ?? 30, c1.fov ?? c0.fov ?? 30, u);
  if (c0.target) {          // orbit camera (sites)
    const tg = lerpA(c0.target, c1.target, u), az = lerp(c0.az, c1.az, u) * Math.PI / 180, el = lerp(c0.el, c1.el, u) * Math.PI / 180, d = lerp(c0.dist, c1.dist, u);
    cam.position.set(tg[0] - Math.sin(az) * Math.cos(el) * d, tg[1] + Math.sin(el) * d, tg[2] + Math.cos(az) * Math.cos(el) * d); cam.lookAt(...tg);
    const sy = lerp(c0.shiftY || 0, c1.shiftY || 0, u) * SCALE * SS; if (sy) cam.setViewOffset(RW, RH, 0, sy, RW, RH); else cam.clearViewOffset();
  } else { cam.position.set(...lerpA(c0.pos, c1.pos, u)); cam.lookAt(...lerpA(c0.look, c1.look, u)); cam.clearViewOffset(); }
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
  if (S.kind === 'detail') {
    const f = shot.focus || S.D.focusAt; const bp = S.post.composer.passes.find(p => p.uniforms && p.uniforms.focus);
    if (bp) { bp.uniforms.focus.value = cam.position.distanceTo(new THREE.Vector3(...f)); if (shot.aperture) bp.uniforms.aperture.value = shot.aperture; }
  }
}

// ---------------------------------------------------------------- actions (what moves inside each set)
function act(name, S, shot, t) {
  const lt = t - shot.t0, a = shot.action || '';
  if (name === 'site75') { S.world.update(t, { mode: a === 'idle' ? 'idle' : 'work' }); if (S.cal) S.cal.flip(a === 'idle' ? lt : 0); }
  if (name === 'site25') S.world.update(t, { progress: a === 'timelapse' ? clamp01((t - shot.t0 - 0.2) / ((shot.t1 - shot.t0) - 0.7)) : 1 });
  if (name === 'brick') {
    const h = S.h; const B = SHOTS.find(s => s.set === 'brick' && s.action === 'set');
    // trowel: spreads mortar along the bed (right to left), then rests on the wall at the right
    if (a === 'spread') { const u = ease(lt / (shot.t1 - shot.t0)); h.tg.position.set(lerp(0.52, 0.14, u), h.topY + 0.03 + 0.006 * Math.sin(lt * 9), 0.012 + 0.008 * Math.sin(lt * 5)); h.tg.rotation.set(-0.1 + 0.05 * Math.sin(lt * 6), Math.PI + 0.3, 0.12); }
    else { h.tg.position.set(0.58, h.topY + 0.035, 0.02); h.tg.rotation.set(-0.05, Math.PI + 0.55, 0.1); }
    // brick: lowered by hand onto the bed, mortar squeezes out, the hand lets go
    const bt = B ? t - B.t0 : 99; const land = a === 'spread' ? 0 : ease(bt / 1.3); const bh = h.brickHand.children[1];
    h.brickHand.visible = a !== 'spread';
    h.brickHand.position.set(h.setX + 0.03 * (1 - land), h.setY + 0.22 * (1 - land) - 0.004 * ease((bt - 1.2) / 0.3), 0.004);
    h.brickHand.rotation.set(0, 0, 0.06 * (1 - land));
    bh.visible = bt < 2.6; bh.position.set(0, 0.05 + 0.35 * ease((bt - 1.6) / 0.9), 0.03 + 0.2 * ease((bt - 1.6) / 0.9));
    const sq = a === 'spread' ? 0 : ease((bt - 1.0) / 0.5); h.squeeze.forEach((m, i) => { m.visible = sq > 0.01; m.scale.set(1.6 * sq, 0.55 * sq, 0.9 * sq); });
    // plumb bob: swings, then settles
    const P = SHOTS.find(s => s.set === 'brick' && s.action === 'plumb'); const pt = P ? t - P.t0 : 0;
    const amp = a === 'plumb' ? 0.035 * Math.exp(-0.75 * pt) : (t > (P ? P.t0 : 0) ? 0.0 : 0.0);
    h.pivot.rotation.set(amp * 0.6 * Math.cos(2.2 * pt), 0, amp * Math.sin(2.2 * pt));
  }
  if (name === 'found') {
    const h = S.h; const F = SHOTS.filter(s => s.set === 'found'); const f0 = F[0].t0, f1 = F[F.length - 1].t1;
    const u = clamp01((t - f0) / (f1 - f0)); h.setFront(-0.45 + 0.6 * u, 0.55 + 0.45 * u);
    h.rings.forEach((r, i) => { const k = ((t * 1.4 + i / 3) % 1); r.scale.setScalar(0.6 + 3.2 * k); });
    h.stream.scale.set(1 + 0.06 * Math.sin(t * 13), 1, 1 + 0.06 * Math.cos(t * 11));
  }
  if (name === 'panel') {
    const h = S.h;
    if (a === 'lower') { const u = ease(lt / 2.3); h.lift.position.y = lerp(0.9, -0.096, u); h.lift.position.x = 0.03 * Math.sin(lt * 1.7) * (1 - u); }
    else { h.lift.position.set(0, 0, 0); }
    h.order.forEach((k, i) => { const on = a === 'layers' ? (t - (shot.layersFrom ?? shot.t0)) - 0.25 - i * 0.6 : -1; const g = on < 0 ? 0 : 0.12 + 0.7 * Math.exp(-on / 0.45);
      for (const m of h.HL[k] || []) { m.material.emissive = m.material.emissive || new THREE.Color(); m.material.emissive.set('#3fc8ff'); m.material.emissiveIntensity = 1.6 * g * (on < 0.6 && on >= 0 ? 1 : 0.3); } });
    if (h.gl) h.gl.visible = false;
  }
  if (name === 'tools') { const u = ease(lt / 0.5); S.h.lines[0].scale.set(1, 1, Math.max(0.001, u)); S.h.lines[1].scale.set(Math.max(0.001, u), 1, 1); S.h.lines[2].scale.set(1, Math.max(0.001, u), 1); }
}

function renderSet(name, shot, t) {
  const S = getSet(name); renderer.toneMappingExposure = S.exposure;
  act(name, S, shot, t); setCamera(S, shot, t); S.post.composer.render();
}

window.renderFrame = (t, fmt = 'image/jpeg', q = 0.93) => {
  const shot = SHOTS.find(s => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];
  if (shot.set === 'compare') {
    const half = Math.round(H / 2), q4 = Math.round(RH / 4), rh = Math.round(RH / 2);
    for (const [k, nm] of [[0, 'site75'], [1, 'site25']]) {
      renderSet(nm, { ...shot, action: nm === 'site75' ? 'work' : 'done' }, t);
      ctx.drawImage(canvas, 0, q4, RW, rh, 0, k * half, W, half);
    }
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, half - Math.round(4 * SCALE), W, Math.round(8 * SCALE));
  } else { renderSet(shot.set, shot, t); ctx.drawImage(canvas, 0, 0, RW, RH, 0, 0, W, H); }
  return out.toDataURL(fmt, q);
};
window.ready = true;

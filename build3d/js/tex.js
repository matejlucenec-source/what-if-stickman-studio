// procedural canvas textures (color + bump) for close-up shots
import * as THREE from 'three';
import { rng } from './util.js';
function mk(w, h, draw, srgb, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t;
}
function noise(x, w, h, R, n, rMin, rMax, cols) { for (let i = 0; i < n; i++) { x.fillStyle = cols[Math.floor(R() * cols.length)]; x.beginPath(); x.arc(R() * w, R() * h, rMin + R() * (rMax - rMin), 0, 7); x.fill(); } }
const cache = {};
// brick: returns {map,bump,rough}
export function brickMaps(seed, base = [178, 82, 46]) {
  const key = 'b' + seed + base; if (cache[key]) return cache[key];
  const R = rng(seed); const sh = (R() - 0.5) * 34; const [r0, g0, b0] = [base[0] + sh + (R() - 0.5) * 10, base[1] + sh * 0.5 + (R() - 0.5) * 8, base[2] + sh * 0.35];
  const chips = Array.from({ length: 1 + Math.floor(R() * 3) }, () => [R() < 0.5 ? R() * 25 : 487 + R() * 25, R() < 0.5 ? R() * 30 : 226 + R() * 30, 4 + R() * 9]);
  const map = mk(512, 256, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, `rgb(${r0 + 8},${g0 + 4},${b0})`); g.addColorStop(1, `rgb(${r0 - 12},${g0 - 6},${b0 - 4})`); x.fillStyle = g; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(${R() < 0.5 ? '60,25,10' : '220,140,100'},${0.03 + R() * 0.05})`; x.beginPath(); x.arc(R() * w, R() * h, 8 + R() * 40, 0, 7); x.fill(); }
    noise(x, w, h, R, 2500, 0.5, 1.8, ['rgba(40,18,8,.35)', 'rgba(250,200,160,.25)', 'rgba(20,10,5,.25)']);
    if (R() < 0.3) { const g2 = x.createRadialGradient(R() * w, h / 2, 0, w / 2, h / 2, w * 0.6); g2.addColorStop(0, 'rgba(40,20,10,.25)'); g2.addColorStop(1, 'rgba(40,20,10,0)'); x.fillStyle = g2; x.fillRect(0, 0, w, h); } // flash
    for (const [cx, cy, cr] of chips) { x.fillStyle = `rgba(${r0 + 25},${g0 + 30},${b0 + 30},.6)`; x.beginPath(); x.arc(cx, cy, cr, 0, 7); x.fill(); }
  }, true);
  const bump = mk(512, 256, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); noise(x, w, h, R, 4000, 0.6, 2.2, ['#5a5a5a', '#a0a0a0', '#707070', '#909090']);
    for (const [cx, cy, cr] of chips) { const g = x.createRadialGradient(cx, cy, 0, cx, cy, cr); g.addColorStop(0, '#202020'); g.addColorStop(1, '#808080'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, cr, 0, 7); x.fill(); } }, false);
  return cache[key] = { map, bump };
}
export function mortarMaps(col = [196, 188, 172], rep = [1, 1]) {
  const key = 'm' + col + rep; if (cache[key]) return cache[key]; const R = rng(5);
  const map = mk(512, 512, (x, w, h) => { x.fillStyle = `rgb(${col})`; x.fillRect(0, 0, w, h); noise(x, w, h, R, 9000, 0.5, 1.6, ['rgba(90,85,75,.45)', 'rgba(255,250,240,.4)', 'rgba(140,120,90,.4)', 'rgba(60,60,60,.3)']); }, true, rep);
  const bump = mk(512, 512, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); noise(x, w, h, R, 12000, 0.5, 2.0, ['#3c3c3c', '#c8c8c8', '#606060', '#a8a8a8']); }, false, rep);
  return cache[key] = { map, bump };
}
export function woodMaps(col = [196, 150, 98], rep = [1, 1], seed = 3, rough = false) {
  const key = 'w' + col + rep + seed + rough; if (cache[key]) return cache[key]; const R = rng(seed);
  const lines = Array.from({ length: 70 }, () => [R() * 512, 0.3 + R() * 1.6, R() * 6, 0.05 + R() * 0.2]);
  const knots = Array.from({ length: rough ? 3 : 1 }, () => [R() * 512, R() * 128, 6 + R() * 12]);
  const draw = (x, w, h, bump) => { x.fillStyle = bump ? '#808080' : `rgb(${col})`; x.fillRect(0, 0, w, h);
    for (const [y0, lw, ph, a] of lines) { x.strokeStyle = bump ? `rgba(40,40,40,${a * 2})` : `rgba(90,50,20,${a})`; x.lineWidth = lw; x.beginPath();
      for (let X = 0; X <= w; X += 8) { let y = y0 + Math.sin(X / 90 + ph) * 4 + Math.sin(X / 23 + ph * 2) * 1.2; for (const [kx, ky, kr] of knots) { const d = Math.hypot(X - kx, y - ky * 4); if (d < kr * 4) y += (y > ky * 4 ? 1 : -1) * (kr * 4 - d) * 0.4; } X ? x.lineTo(X, y) : x.moveTo(X, y); } x.stroke(); }
    for (const [kx, ky, kr] of knots) { x.fillStyle = bump ? '#404040' : 'rgba(80,40,15,.6)'; x.beginPath(); x.ellipse(kx, ky * 4, kr, kr * 0.6, 0, 0, 7); x.fill(); }
    if (rough) noise(x, w, h, R, 3000, 0.4, 1.2, bump ? ['#606060', '#a0a0a0'] : ['rgba(60,40,20,.2)', 'rgba(255,230,190,.15)']); };
  const map = mk(512, 512, (x, w, h) => draw(x, w, h, false), true, rep); const bump = mk(512, 512, (x, w, h) => draw(x, w, h, true), false, rep);
  return cache[key] = { map, bump };
}
export function concreteMaps(col = [150, 150, 146], rep = [1, 1], pores = true) {
  const key = 'c' + col + rep + pores; if (cache[key]) return cache[key]; const R = rng(11);
  const map = mk(1024, 1024, (x, w, h) => { x.fillStyle = `rgb(${col})`; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 300; i++) { x.fillStyle = `rgba(${R() < 0.5 ? '70,70,68' : '210,210,205'},${0.03 + R() * 0.06})`; x.beginPath(); x.arc(R() * w, R() * h, 20 + R() * 90, 0, 7); x.fill(); }
    noise(x, w, h, R, 20000, 0.5, 1.5, ['rgba(60,60,60,.3)', 'rgba(230,230,225,.3)']); if (pores) noise(x, w, h, R, 600, 1, 3, ['rgba(40,40,40,.7)']); }, true, rep);
  const bump = mk(1024, 1024, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); noise(x, w, h, R, 30000, 0.5, 1.8, ['#606060', '#a0a0a0']); if (pores) noise(x, w, h, R, 600, 1, 3, ['#202020']); }, false, rep);
  return cache[key] = { map, bump };
}
export function flakeMaps(rep = [1, 1]) { // OSB
  const key = 'osb' + rep; if (cache[key]) return cache[key]; const R = rng(21);
  const map = mk(512, 512, (x, w, h) => { x.fillStyle = '#c9a46a'; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { const c = [[214, 178, 120], [180, 140, 85], [232, 200, 140], [160, 120, 70]][Math.floor(R() * 4)]; x.fillStyle = `rgba(${c},.85)`; x.save(); x.translate(R() * w, R() * h); x.rotate((R() - 0.5) * 0.8); x.fillRect(-20 - R() * 25, -4 - R() * 5, 40 + R() * 50, 8 + R() * 10); x.restore(); } }, true, rep);
  return cache[key] = { map, bump: map };
}
export function beadMaps(rep = [1, 1], col = '#f1f0ea') { // EPS / XPS
  const key = 'eps' + rep + col; if (cache[key]) return cache[key]; const R = rng(31);
  const map = mk(512, 512, (x, w, h) => { x.fillStyle = col; x.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) { x.strokeStyle = 'rgba(150,150,140,.28)'; x.lineWidth = 1; x.beginPath(); x.arc(R() * w, R() * h, 5 + R() * 6, 0, 7); x.stroke(); } }, true, rep);
  const bump = mk(512, 512, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) { const cx = R() * w, cy = R() * h, r = 5 + R() * 6; const g = x.createRadialGradient(cx, cy, 0, cx, cy, r); g.addColorStop(0, '#b0b0b0'); g.addColorStop(1, '#606060'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill(); } }, false, rep);
  return cache[key] = { map, bump };
}
export function woolMaps(rep = [1, 1]) {
  const key = 'wool' + rep; if (cache[key]) return cache[key]; const R = rng(41);
  const map = mk(512, 512, (x, w, h) => { x.fillStyle = '#e2b84a'; x.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { x.strokeStyle = `rgba(${R() < 0.5 ? '150,110,30' : '255,230,140'},.35)`; x.lineWidth = 0.8; x.beginPath(); const a = R() * 6, l = 6 + R() * 18, X = R() * w, Y = R() * h; x.moveTo(X, Y); x.quadraticCurveTo(X + Math.cos(a) * l, Y + Math.sin(a + 1) * l, X + Math.cos(a) * l * 1.6, Y + Math.sin(a) * l); x.stroke(); } }, true, rep);
  return cache[key] = { map, bump: map };
}
export function fabricMaps(col = '#8a8f96', rep = [1, 1]) {
  const key = 'fab' + col + rep; if (cache[key]) return cache[key];
  const map = mk(256, 256, (x, w, h) => { x.fillStyle = col; x.fillRect(0, 0, w, h); for (let i = 0; i < w; i += 4) { x.fillStyle = 'rgba(0,0,0,.12)'; x.fillRect(i, 0, 2, h); x.fillStyle = 'rgba(255,255,255,.06)'; x.fillRect(0, i, w, 2); } }, true, rep);
  const bump = mk(256, 256, (x, w, h) => { x.fillStyle = '#808080'; x.fillRect(0, 0, w, h); for (let i = 0; i < w; i += 4) { x.fillStyle = '#505050'; x.fillRect(i, 0, 2, h); x.fillStyle = 'rgba(200,200,200,.5)'; x.fillRect(0, i, w, 2); } }, false, rep);
  return cache[key] = { map, bump };
}
export function rulerMap() { // yellow folding rule with cm marks
  if (cache.ruler) return cache.ruler;
  return cache.ruler = mk(1024, 64, (x, w, h) => { x.fillStyle = '#f0c419'; x.fillRect(0, 0, w, h); x.fillStyle = '#1a1a1a';
    for (let i = 0; i <= 200; i++) { const X = i / 200 * w; const L = i % 10 === 0 ? 26 : i % 5 === 0 ? 18 : 10; x.fillRect(X, 0, 2, L); x.fillRect(X, h - L, 2, L); if (i % 10 === 0 && i < 200) { x.font = 'bold 18px sans-serif'; x.fillText(String(i / 10 + 1), X + 3, 44); } }
    x.fillStyle = '#c0392b'; x.font = 'bold 18px sans-serif'; }, true);
}
export function gravelMaps(rep = [1, 1]) {   // loose stones: rounded grey pebbles with dark gaps (owner: gravel must not look like concrete)
  const key = 'grav' + rep; if (cache[key]) return cache[key]; const R = rng(61);
  const stones = Array.from({ length: 1400 }, () => [R() * 1024, R() * 1024, 9 + R() * 16, 0.6 + R() * 0.5, R() * 3, 120 + R() * 90 | 0, R()]);
  const map = mk(1024, 1024, (x, w, h) => { x.fillStyle = '#3e3b37'; x.fillRect(0, 0, w, h);
    for (const [cx, cy, r, e, a, g, t] of stones) { const c = t < 0.2 ? [g + 20, g + 8, g - 10] : [g, g, g - 6]; const gr = x.createRadialGradient(cx - r * 0.3, cy - r * 0.3, 1, cx, cy, r);
      gr.addColorStop(0, `rgb(${c.map(v => Math.min(255, v + 45))})`); gr.addColorStop(1, `rgb(${c.map(v => v - 35)})`); x.fillStyle = gr; x.beginPath(); x.ellipse(cx, cy, r, r * e, a, 0, 7); x.fill(); } }, true, rep);
  const bump = mk(1024, 1024, (x, w, h) => { x.fillStyle = '#202020'; x.fillRect(0, 0, w, h);
    for (const [cx, cy, r, e, a] of stones) { const gr = x.createRadialGradient(cx, cy, 1, cx, cy, r); gr.addColorStop(0, '#f0f0f0'); gr.addColorStop(1, '#505050'); x.fillStyle = gr; x.beginPath(); x.ellipse(cx, cy, r, r * e, a, 0, 7); x.fill(); } }, false, rep);
  return cache[key] = { map, bump };
}
export function chamberMaps() {   // a clay block cut across: thin vertical clay ribs and air chambers
  if (cache.chamber) return cache.chamber;
  const map = mk(256, 256, (x, w, h) => { x.fillStyle = '#b8603c'; x.fillRect(0, 0, w, h); x.fillStyle = '#4a2416';
    const n = 11; for (let i = 0; i < n; i++) x.fillRect(i * w / n + w / n * 0.2, 0, w / n * 0.6, h); }, true);
  return cache.chamber = { map, bump: map };
}

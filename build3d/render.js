// Render the 3D frames of an episode (no captions): node render.js <episode.json> <framesdir> [--fps 30] [--from s] [--to s] [--scale 0.5] [--ss 1.5] [--png] [--times 1,2] [--labels sk (preview: draw labels)]
// Frame k shows second k/fps and is written as <framesdir>/f_<k 5 digits>.jpg (or .png). Ranges can run in parallel on several machines.
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = __dirname; const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf' };
const args = process.argv.slice(2); const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
(async () => {
  const [epFile, dir] = args; if (!epFile || !dir) { console.log('usage: node render.js <episode.json> <framesdir> [--fps 30] [--from s] [--to s] [--scale 1] [--png]'); process.exit(2); }
  const ep = JSON.parse(fs.readFileSync(epFile, 'utf8')); const fps = Number(opt('fps', 30)), scale = Number(opt('scale', 1));
  const from = Number(opt('from', 0)), to = Number(opt('to', ep.video_seconds || 44)); const png = args.includes('--png');
  fs.mkdirSync(dir, { recursive: true });
  const epAbs = path.resolve(epFile);
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const p = u === '/__episode.json' ? epAbs : path.join(ROOT, u);
    if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const long = ep.format === 'long'; const page = await browser.newPage({ viewport: { width: Math.round((long ? 1920 : 1080) * scale), height: Math.round((long ? 1080 : 1920) * scale) } });
  page.on('pageerror', e => console.log('[pageerror]', e.message)); page.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  await page.goto(`http://127.0.0.1:${srv.address().port}/${opt('page', 'episode')}.html?ep=/__episode.json&scale=${scale}&ss=${opt('ss', 1.5)}&labels=${opt('labels', '')}`);
  await page.waitForFunction('window.ready === true', null, { timeout: 300000 }); await page.evaluate(() => document.fonts.ready);
  if (opt('times')) {                                  // stills: --times 1.0,7.9 -> t_1.0.jpg ...
    for (const ts of opt('times').split(',')) { const t1 = Date.now(); const url = await page.evaluate(([t, f]) => window.renderFrame(t, f), [Number(ts), 'image/png']);
      fs.writeFileSync(path.join(dir, `t_${ts}.png`), Buffer.from(url.split(',')[1], 'base64')); console.log(`t=${ts} ${((Date.now() - t1) / 1000).toFixed(2)} s`); }
    await browser.close(); srv.close(); return;
  }
  const k0 = Math.round(from * fps), k1 = Math.min(Math.round(to * fps), Math.round((ep.video_seconds || 44) * fps));
  const t0 = Date.now(); let n = 0;
  for (let k = k0; k < k1; k++) {
    const file = path.join(dir, `f_${String(k).padStart(5, '0')}.${png ? 'png' : 'jpg'}`);
    if (fs.existsSync(file) && fs.statSync(file).size > 1000) continue;            // resume after a crash
    const url = await page.evaluate(([t, f]) => window.renderFrame(t, f, 0.98), [k / fps, png ? 'image/png' : 'image/jpeg']);
    fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); n++;
    const labs = await page.evaluate(() => window.frameLabels ? window.frameLabels() : []);
    if (labs.length) fs.writeFileSync(file.replace(/\.(jpg|png)$/, '.json'), JSON.stringify(labs));   // label anchors (0..1) for make.py
    if (n % 25 === 0) console.log(`frame ${k}/${k1} (${((Date.now() - t0) / n / 1000).toFixed(2)} s/frame)`);
  }
  console.log(`done: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s (${n ? ((Date.now() - t0) / n / 1000).toFixed(2) : 0} s/frame)`);
  await browser.close(); srv.close();
})();

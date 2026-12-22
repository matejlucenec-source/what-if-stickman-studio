// usage: node still.js <mode 1975|2025|compare> <out.png> [t=2.0] [camJSON]
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = __dirname; const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };
(async () => {
  const [mode = '1975', out = `sample_${mode}.png`, tStr = '2.0', cam = ''] = process.argv.slice(2);
  const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
  const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text()); }); page.on('pageerror', e => console.log('[pageerror]', e.message));
  const t0 = Date.now();
  await page.goto(`http://127.0.0.1:${port}/scene.html?mode=${mode}${cam ? '&cam=' + encodeURIComponent(cam) : ''}`);
  await page.waitForFunction('window.ready === true', null, { timeout: 180000 });
  await page.evaluate(() => document.fonts.ready);
  console.log('setup s', ((Date.now() - t0) / 1000).toFixed(1));
  const times = tStr.split(',').map(Number); const ms = [];
  for (const [i, t] of times.entries()) {
    const dt = await page.evaluate(t => window.renderAt(t), t); ms.push(dt);
    const file = times.length > 1 ? out.replace('.png', `_${i}.png`) : out;
    const t1 = Date.now(); await page.screenshot({ path: file }); console.log(`t=${t} render ${(dt / 1000).toFixed(2)} s, screenshot ${((Date.now() - t1) / 1000).toFixed(2)} s -> ${file}`);
  }
  await browser.close(); srv.close();
})();

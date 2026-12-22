// usage: node bench.js <mode> [frames]
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = __dirname;
(async () => {
  const [mode = '1975', n = '20'] = process.argv.slice(2);
  const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'text/html' }); fs.createReadStream(p).pipe(r); }).listen(0);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto(`http://127.0.0.1:${srv.address().port}/scene.html?mode=${mode}&fast=${process.env.FAST||0}`); await page.waitForFunction('window.ready === true');
  const ms = await page.evaluate(n => window.bench(n), Number(n));
  console.log(`${mode}: ${(ms / 1000).toFixed(2)} s per frame (render + readback, avg of ${n})`);
  await b.close(); srv.close();
})();

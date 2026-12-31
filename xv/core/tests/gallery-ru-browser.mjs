import { chromium } from 'playwright-core';
import fs from 'node:fs/promises'; import path from 'node:path'; import http from 'node:http'; import assert from 'node:assert/strict'; import vm from 'node:vm';
import { RU_STYLES, RU_RECIPES } from '../scripts/gallery-ru.mjs';
import { fileURLToPath } from 'node:url';
// Run after npm ci and npm run build:gallery. Uses installed Chrome or CHROME_PATH.
const root=fileURLToPath(new URL('../../docs/',import.meta.url)), catalog=await fs.readFile(root+'/styles-data.js','utf8');
const sandbox={window:{}};vm.runInNewContext(catalog,sandbox);const data=sandbox.window.EXPLAINER_GALLERY_DATA;
assert.equal(data.styles.length,133); assert.deepEqual(Object.keys(RU_STYLES).sort(),Array.from(data.styles,s=>s.id).sort()); assert.equal(Object.keys(RU_RECIPES).length,22);
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.css':'text/css','.json':'application/json','.png':'image/png','.webp':'image/webp','.jpg':'image/jpeg','.svg':'image/svg+xml','.mp4':'video/mp4','.wasm':'application/wasm','.glb':'model/gltf-binary'};
let server=http.createServer(async(req,res)=>{try {const name=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname); const full=path.resolve(root,'.'+name); if(!full.startsWith(path.resolve(root)+path.sep) && full!==path.resolve(root)){res.writeHead(403).end();return} const p=(await fs.stat(full)).isDirectory()?path.join(full,'index.html'):full; const b=await fs.readFile(p);res.writeHead(200,{'Content-Type':types[path.extname(p)]||'application/octet-stream'}).end(b);}catch{res.writeHead(404).end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port;
let browser;
try { browser=await chromium.launch({ ...(process.env.CHROME_PATH ? { executablePath:process.env.CHROME_PATH } : { channel:'chrome' }), headless:true, chromiumSandbox:true, args:['--disable-background-networking'] }); }
catch(error) { await new Promise(r=>server.close(r)); throw error; }
let external=0,errors=[];const ctx=await browser.newContext({locale:'ru-RU',viewport:{width:1440,height:1000}});
await ctx.route('**/*',r=>{if(r.request().url().startsWith(origin+'/'))return r.continue();external++;return r.abort()});
// Exercise the real copy handlers without overwriting the user's OS clipboard.
await ctx.addInitScript(() => { let copied=''; Object.defineProperty(navigator,'clipboard',{value:{writeText: async value=>{copied=value;},readText: async()=>copied}}); });
const page=await ctx.newPage();page.on('pageerror',e=>errors.push(String(e)));
const v=async(sel)=>page.locator(sel).inputValue();
try {
 await page.goto(origin+'/',{waitUntil:'domcontentloaded'});await page.locator('.bezel-card').first().waitFor();
 assert.equal(await page.locator('html').getAttribute('lang'),'ru');assert.equal(await page.locator('#grid .bezel-card').count(),133);assert.equal(await page.locator('#lang-select option').count(),10);assert.equal(await page.locator('#search').getAttribute('placeholder'),'Поиск по стилям, темам и YouTube-каналам');
 assert.equal(await page.locator('#go-guides span').innerText(),'Руководства');assert.equal(await page.locator('#go-guides').getAttribute('href'),'guides/');assert.equal(await page.locator('#resources').innerText(),'Ресурсы');assert.equal(await page.locator('#resources').getAttribute('href'),'resources/');assert.equal(await page.locator('#x-guide').innerText(),'Руководство в X ↗');
 const id='algorithm-manim-canvas', trans=RU_STYLES[id];
 await page.locator('#search').fill(trans.title); assert.equal(await page.locator('#grid .bezel-card').count(),1);
 assert.equal(await page.locator('.card-name').innerText(),trans.title);await page.locator('.bezel-card').click();assert.equal(await page.locator('#m-title').innerText(),trans.title);
 let p=await v('#m-prompt');assert.match(p,/^Using explainer-video/);assert.match(p,/16:9/);assert.ok(p.includes(id));
 await page.locator('#prompt-lang [data-lang=ru]').click();p=await v('#m-prompt');assert.match(p,/^Используй/);assert.ok(p.includes(id));
 await page.locator('#m-9').click();assert.match(await v('#m-prompt'),/9:16/);
 assert.match(await page.locator('#m-frame').getAttribute('src'),/aspect=9%3A16/);
 await page.locator('#m-copy').click();await page.waitForTimeout(100);assert.equal(await page.evaluate(()=>navigator.clipboard.readText()),await v('#m-prompt'));
 await page.locator('#m-spec').click();assert.equal(await page.locator('#m-spec-view').textContent(),data.styles.find(s=>s.id===id).styleMd);await page.locator('#prompt-lang [data-lang=en]').click();assert.match(await v('#m-prompt'),/9:16/);
 await page.locator('#m-close').click();
 await page.setViewportSize({width:390,height:844});
 await page.locator('#search').fill('glb-3d-showcase');await page.locator('.bezel-card').click();
 assert.match(await v('#model-prompt'),/^Use the Explainer Video glb-3d-showcase/);await page.locator('#prompt-lang [data-lang=ru]').click();assert.match(await v('#model-prompt'),/^Используй шаблон Explainer Video glb-3d-showcase/);
 await page.locator('#m-9').click();assert.match(await v('#model-prompt'),/9:16/);
 assert.equal(await page.evaluate(()=>{const dialog=document.querySelector('.dialog').getBoundingClientRect(), toggle=document.querySelector('#prompt-lang').getBoundingClientRect();return toggle.left>=dialog.left-1&&toggle.right<=dialog.right+1}),true);
 await page.locator('#m-close').click();await page.setViewportSize({width:1440,height:1000});await page.locator('#search').fill('');await page.locator('#go-thumb').click();
 assert.equal(await page.locator('.cover-tile').count(),133);await page.locator('.cover-tile').first().click();await page.locator('#cover-use').click();
 let cp=await v('#cover-text');assert.match(cp,/^Use the explainer-video Skill/);assert.equal(await page.locator('#cover-prompt-lang').isVisible(),true);await page.locator('#cover-prompt-lang [data-lang=ru]').click();assert.match(await v('#cover-text'),/^Используй Explainer Video Skill/);assert.ok((await v('#cover-text')).includes('docs/thumbnails/'));
 await page.locator('.cover-size button').nth(1).click();assert.match(await v('#cover-text'),/9:16/);await page.locator('#cover-copy').click();await page.waitForTimeout(100);assert.equal((await page.evaluate(()=>navigator.clipboard.readText())).replace(/\r\n/g,'\n'),await v('#cover-text'));
 await page.locator('#cover-close').click();await page.locator('#lang-select').selectOption('en');assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.match(page.url(),/lang=en/);assert.equal(await page.locator('#go-thumb span').innerText(),'Thumbnails');await page.locator('.cover-tile').first().click();await page.locator('#cover-use').click();assert.equal(await page.locator('#cover-prompt-lang').isVisible(),false);assert.match(await v('#cover-text'),/^Use the explainer-video Skill/);
 await page.locator('#cover-close').click();await page.reload({waitUntil:'domcontentloaded'});assert.equal(await page.locator('html').getAttribute('lang'),'en');
 const languages=['en','zh-CN','ja','ko','fr','pt-BR','tr','id','es'];
 for(const lang of languages){await page.goto(origin+'/?lang='+lang,{waitUntil:'domcontentloaded'});await page.locator('.bezel-card').first().waitFor();await page.locator('#search').fill(id);await page.locator('.bezel-card').click();assert.equal(await page.locator('#prompt-lang').isVisible(),false);let value=await v('#m-prompt');assert.ok(value.includes(id));if(lang==='en'){assert.match(value,/^Using explainer-video/);assert.equal(await page.locator('#go-guides span').innerText(),'Guides');assert.equal(await page.locator('#resources').innerText(),'Resources');assert.equal(await page.locator('#resources').getAttribute('href'),'resources/');} if(lang==='zh-CN'){assert.match(value,/^用 explainer-video/);assert.equal(await page.locator('#go-guides span').innerText(),'指南');assert.equal(await page.locator('#go-guides').getAttribute('href'),'zh/guides/');assert.equal(await page.locator('#resources').innerText(),'资源库');assert.equal(await page.locator('#resources').getAttribute('href'),'zh/resources/');} if(lang==='ja') assert.match(value,/^explainer-video の/);console.log('locale',lang,'PASS');}
 assert.deepEqual(errors,[]);console.log('PASS 133 IDs + RU/EN/default + Russian search + both aspect modes + clipboard + spec + mobile GLB prompt and layout + cover recipe toggle and clipboard + 9 original locales; external requests blocked',external);
}finally{await ctx.close();await browser.close();await new Promise(r=>server.close(r));}

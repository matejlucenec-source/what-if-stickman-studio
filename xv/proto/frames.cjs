// node frames.js <film dir url path> <k> <fps> <seconds> <outdir>   page time = film time / k
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{const [url,k,fps,sec,out]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto(url+'?aspect=9:16&capture=1&hud=0',{waitUntil:'load',timeout:60000});
await p.waitForFunction(()=>typeof window.seekTo==='function',null,{timeout:60000});
const meta=await p.evaluate(()=>({duration:window.DUR,events:window.EV,bgm:(window.EXPLAINER_META||{}).bgm}));
fs.writeFileSync(out+'/../meta.json',JSON.stringify(meta));
const n=Math.ceil(+sec*+fps);
for(let i=0;i<n;i++){const f=`${out}/f_${String(i).padStart(5,'0')}.jpg`; if(fs.existsSync(f))continue;
 await p.evaluate(t=>window.seekTo(t),Math.min(meta.duration-0.001,i/ +fps/ +k));
 await p.screenshot({path:f,type:'jpeg',quality:92});}
await b.close(); console.log('frames',n)})();

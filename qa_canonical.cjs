/* Real browser test from the permanent URL, with a deliberately old bare
   response and a deployment switch; nothing outside loopback is contacted. */
const {chromium}=require('playwright-core'),http=require('node:http'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const base='/ZeroCapEx/',dir=path.join(__dirname,'dist'),first=JSON.parse(fs.readFileSync(path.join(dir,'current-release.json'))).build,next='0123456789abcdef0123';
 let live=first, markerAvailable=true, requests=[],holdNew=false;
 const local=http.createServer((req,res)=>{
   const u=new URL(req.url,'http://localhost');requests.push(u);
   if(u.pathname==='/Sibling/')return res.setHeader('Content-Type','text/html'),res.end('<h1>Sibling remains uncontrolled</h1>');
   if(!u.pathname.startsWith(base))return res.writeHead(404).end();
   let rel=u.pathname.slice(base.length);
   if(rel==='current-release.json'){
     if(!markerAvailable)return res.writeHead(503).end();
     res.setHeader('Content-Type','application/json');return res.end(JSON.stringify({build:live}));
   }
   if(rel==='' && !u.search){res.setHeader('Content-Type','text/html');res.setHeader('Cache-Control','public,max-age=86400');return res.end('<h1>Legacy cached 1.1</h1>');}
   if(rel.endsWith('/')||rel==='')rel+='index.html';
   const file=path.resolve(dir,rel);if(!file.startsWith(dir+path.sep)||!fs.existsSync(file))return res.writeHead(404).end();
   res.setHeader('Content-Type',({'.js':'text/javascript','.html':'text/html','.json':'application/json','.css':'text/css','.svg':'image/svg+xml'})[path.extname(rel)]||'text/plain');let body=fs.readFileSync(file);
   if(rel.endsWith('.html'))body=body.toString().replace('name="zc-build" content="'+first+'"','name="zc-build" content="'+(holdNew?first:live)+'"');
   res.end(body);
 });
 await new Promise(r=>local.listen(0,'127.0.0.1',r));
 let browser;
 try{
   const origin='http://127.0.0.1:'+local.address().port,home=origin+base;
   browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium'});
   const ctx=await browser.newContext(),p=await ctx.newPage();
   await p.goto(home);assert.match(await p.locator('h1').innerText(),/Legacy cached/);
   await p.goto(home+'?v=4.1.2');await p.waitForFunction(()=>!!navigator.serviceWorker.controller);
   assert.equal(p.url(),home);assert.equal(new URL(await p.evaluate(async()=>(await navigator.serviceWorker.ready).scope)).pathname,base);
   await p.goto('about:blank');await p.goto(home);assert.equal(p.url(),home);assert.equal(await p.locator('meta[name=zc-build]').getAttribute('content'),first);
   let k=requests.length;await p.goto(home+'workspace/?practice=air-leaks#fit');assert.equal(new URL(p.url()).search,'?practice=air-leaks');assert.equal(new URL(p.url()).hash,'#fit');
   assert(requests.slice(k).some(u=>u.pathname===base+'workspace/'&&u.searchParams.has('__zc_html')));assert(requests.slice(k).filter(u=>u.searchParams.has('__zc_html')).every(u=>!u.searchParams.has('practice')));
   await p.evaluate(()=>localStorage.setItem('zc-fixture','keep'));await p.locator('#zc-measure-title').evaluate(e=>{e.value='local-only-xyz';e.dispatchEvent(new Event('input',{bubbles:true}));});
   live=next;await p.evaluate(()=>{const ev=new Event('pageshow');Object.defineProperty(ev,'persisted',{value:true});dispatchEvent(ev);});await p.locator('#zc-update').waitFor();
   assert.equal(await p.locator('#zc-measure-title').inputValue(),'local-only-xyz');assert(!requests.some(u=>u.href.includes('local-only-xyz')));
   await p.goto(home);assert.equal(p.url(),home);assert.equal(await p.locator('meta[name=zc-build]').getAttribute('content'),next);assert.equal(await p.evaluate(()=>localStorage.getItem('zc-fixture')),'keep');
   holdNew=true;assert.equal((await p.goto(home)).status(),503);assert.match(await p.locator('h1').innerText(),/Cannot confirm/);holdNew=false;
   markerAvailable=false;await p.goto(home);assert.equal(await p.locator('meta[name=zc-build]').getAttribute('content'),next);
   markerAvailable=true;await p.goto(origin+'/Sibling/');assert.match(await p.locator('h1').innerText(),/Sibling/);assert.equal(await p.evaluate(()=>!!navigator.serviceWorker.controller),false);
   assert.equal(await p.evaluate(async()=>(await caches.keys()).length),0);
   await ctx.close();console.log('PASS: stale 1.1 -> recovered permanent clean URL, second release, marker failure, dirty forms, unrelated sibling and storage intact');
 }finally{if(browser)await browser.close();local.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

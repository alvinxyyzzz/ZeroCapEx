/* Optional browser regression: node qa_motion.cjs after python3 rebuild.py.
   Requires Playwright and a local Chromium. Does not contact external sites. */
const {chromium}=(()=>{try{return require('playwright-core')}catch{return require('playwright')}})(), http=require('node:http'),path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const dir=path.resolve(__dirname,'dist'),base='/ZeroCapEx/';
 const srv=http.createServer((r,s)=>{
   const u=new URL(r.url,'http://localhost'), rel=decodeURIComponent(u.pathname).slice(base.length);
   const f=path.resolve(dir,rel+(u.pathname.endsWith('/')?'index.html':''));
   if(!u.pathname.startsWith(base)||!f.startsWith(dir+path.sep)||!fs.existsSync(f))return s.writeHead(404).end();
   const type={'.css':'text/css','.html':'text/html','.js':'text/javascript','.json':'application/json','.svg':'image/svg+xml'};
   s.setHeader('Content-Type',(type[path.extname(f)]||'application/octet-stream')+'; charset=utf-8'); fs.createReadStream(f).pipe(s);
 });
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));
 let browser;
 try{
  const exec=process.env.CHROMIUM_PATH || (fs.existsSync('/usr/bin/google-chrome')?'/usr/bin/google-chrome':undefined);
  browser=await chromium.launch({headless:true,executablePath:exec});
  const host='http://127.0.0.1:'+srv.address().port;
  for(const [name,w,h,reduce] of [['desktop',1440,850,false],['phone',390,844,false],['reduced',1280,800,true]]){
   const page=await browser.newPage({viewport:{width:w,height:h},reducedMotion:reduce?'reduce':'no-preference'}),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   await page.goto(host+base+'?v=3.2');
   await page.waitForFunction(()=>document.querySelector('#count')?.textContent?.includes('3,008'));
   assert.equal(await page.locator('.header-release').innerText(),'Open library · v3.2');
   // Use keyboard activation without Playwright scrolling the CTA into view first.
   const a=page.getByRole('link',{name:'Explore action plans'}), before=await page.evaluate(()=>scrollY);
   await a.evaluate(n=>n.click()); const snapshot=()=>page.evaluate(()=>({y:scrollY,focus:document.activeElement.id,hash:location.hash}));
   let early=await snapshot(); await page.waitForTimeout(130); let mid=await snapshot(); await page.waitForTimeout(160); let mid2=await snapshot();
   await page.waitForFunction(()=>document.activeElement?.id==='main' && location.hash==='#main',{},{timeout:2200});
   const end=await snapshot(), off=await page.locator('main').evaluate(n=>n.getBoundingClientRect().top);
   if(reduce) assert(Math.abs(end.y-early.y)<=2&&early.focus==='main'); else assert(mid.y>before && mid2.y>=mid.y && mid.y<end.y,JSON.stringify({name,before,early,mid,mid2,end}));
   assert(off>=7 && off<115,{name,off}); assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   console.log(name,'scroll',JSON.stringify([before,early.y,mid.y,mid2.y,end.y]),'target offset',off,'focus',end.focus);
   await page.goBack();await page.waitForTimeout(240);assert(Math.abs(await page.evaluate(()=>scrollY)-before)<3,'anchor back position');
   if(!reduce){
    await a.evaluate(n=>n.click());await page.waitForTimeout(125);
    await page.mouse.wheel(0,-30);await page.waitForTimeout(940);
    assert.notEqual((await snapshot()).hash,'#main','manual gesture interrupted in-page motion');
   }
   await page.goto(host+base+'?v=3.2'); await page.getByRole('link',{name:'Browse best practices'}).click(); assert.equal(new URL(page.url()).searchParams.get('v'),'3.2');
   const q=page.locator('#practice-query'); await q.fill('leak');
   assert(await page.locator('.practice-card:visible').count()>0&&await page.locator('.practice-card:visible').count()<16);
   await page.locator('#practice-category').selectOption('air');
   let chosen=page.locator('.practice-card:visible').first();const chosenId=await chosen.getAttribute('id');
   await chosen.getByRole('link').click(); await page.locator('#practice-back').waitFor();
   assert(new URL(page.url()).searchParams.get('fromCategory')==='air');
   await page.locator('#practice-back').click(); await page.locator('#practice-query').waitFor();
   assert.equal(await q.inputValue(),'leak'); assert.equal(await page.locator('#practice-category').inputValue(),'air'); assert.equal(new URL(page.url()).hash,'#'+chosenId); assert.equal(new URL(page.url()).searchParams.get('v'),'3.2');
   assert.equal(await page.evaluate(()=>document.activeElement.id),chosenId);
   await q.fill('no such practice zzz');assert(await page.locator('#practice-empty').isVisible());await page.locator('#practice-clear').click();
   assert.equal(await page.locator('.practice-card:visible').count(),16);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)); assert.deepEqual(errors,[]);
   console.log(name,'practice gallery, filters, return-to-card focus, clear, width, errors: pass');
   await page.close();
  }
  const p=await browser.newPage({javaScriptEnabled:false});await p.goto(host+base+'practices/');assert.equal(await p.locator('.practice-card:visible').count(),16); assert(!await p.locator('#practice-discover').isVisible());
  console.log('no-JS: 16 linked guides remain available'); await p.close();
 }finally{if(browser)await browser.close();srv.close();}
})().catch(e=>{console.error(e);process.exitCode=1});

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
   await page.goto(host+base+'?v=4.1.1');
   await page.waitForFunction(()=>document.querySelector('#count')?.textContent?.includes('3,008'));
   assert.equal(await page.locator('.header-release').innerText(),'Open library · v4.1.1');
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
   await page.goto(host+base+'?v=4.1.1'); await page.getByRole('link',{name:'Browse best practices'}).click(); assert.equal(new URL(page.url()).searchParams.get('v'),'4.1.1');
   const q=page.locator('#practice-query'); await q.fill('leak');
   assert(await page.locator('.practice-card:visible').count()>0&&await page.locator('.practice-card:visible').count()<16);
   await page.locator('#practice-category').selectOption('air');
   let chosen=page.locator('.practice-card:visible').first();const chosenId=await chosen.getAttribute('id');
   await chosen.getByRole('link').click(); await page.locator('#practice-back').waitFor();
   assert(new URL(page.url()).searchParams.get('fromCategory')==='air');
   await page.locator('#practice-back').click(); await page.locator('#practice-query').waitFor();
   assert.equal(await q.inputValue(),'leak'); assert.equal(await page.locator('#practice-category').inputValue(),'air'); assert.equal(new URL(page.url()).hash,'#'+chosenId); assert.equal(new URL(page.url()).searchParams.get('v'),'4.1.1');
   assert.equal(await page.evaluate(()=>document.activeElement.id),chosenId);
   await q.fill('no such practice zzz');assert(await page.locator('#practice-empty').isVisible());await page.locator('#practice-clear').click();
   assert.equal(await page.locator('.practice-card:visible').count(),16);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)); assert.deepEqual(errors,[]);
   console.log(name,'practice gallery, filters, return-to-card focus, clear, width, errors: pass');
   await page.goto(host+base+'cases/in-cond-ca01/?v=4.1.1');
   await page.getByRole('link',{name:'Compare similar cases'}).click();
   assert.equal(new URL(page.url()).pathname,base+'workspace/');
   const go=async id=>{const link=page.locator('.dw-step[href="#'+id+'"]');if(await link.isVisible())await link.press('Enter');else await page.locator('#dw-task-select').selectOption(id);
     await page.waitForFunction(id=>location.hash==='#'+id&&document.getElementById(id)&&!document.getElementById(id).hidden,id);
     assert.equal(await page.locator('.dw-body>section:visible').count(),1);assert.equal(await page.locator('.dw-step[aria-current=step]').getAttribute('href'),'#'+id);assert(await page.locator('#'+id).isVisible());
   };
   assert.equal(await page.locator('.dw-body>section:visible').count(),1);
   assert(await page.locator('#discover').isVisible());
   assert((await page.locator('#dw-snap-energy').innerText()).includes('Not established'));

   assert.equal(await page.locator('#zc-match-system').inputValue(),'Compressed air');
   await page.locator('#zc-match-practice').selectOption('air-leaks');
   await page.locator('#zc-case-form button[type=submit]').click();
   await page.waitForFunction(()=>document.querySelector('#zc-case-status').textContent.includes('24,404 searched'),null,{timeout:15000});
   assert(await page.locator('.zc-match-card').count()>0);
   await page.locator('.zc-match-card').first().getByRole('button',{name:'Add research lead'}).click();
   assert.equal(await page.locator('.zp-row').count(),1);
   await go('plan');assert.equal(await page.locator('.zp-row:visible').count(),1);
   assert.equal(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')),null);
   await page.locator('.zp-row').first().getByRole('button',{name:'Remove'}).click();
   await go('discover');assert.equal(await page.locator('#zc-match-practice').inputValue(),'air-leaks');
   assert(await page.locator('.zc-match-card').count()>0);
   await page.goBack();await page.waitForFunction(()=>location.hash==='#plan'&&!document.getElementById('plan').hidden);
   await go('fit');assert.equal(await page.evaluate(()=>document.activeElement.id),'zc-fit-heading');
   await page.locator('#zc-fit-measure').selectOption('AIR_LEAK');await page.locator('#zc-fit-check').click();
   assert((await page.locator('#zc-fit-result').innerText()).includes('before proceeding'));
   for(const k of ['present','signal','constraints','data','owner'])await page.locator('[name="zc-fit-'+k+'"][value="yes"]').check();
   await page.locator('#zc-fit-check').click();assert((await page.locator('#zc-fit-result').innerText()).toLowerCase().includes('does not establish feasibility'));
   await go('calculate');await page.locator('#zc-method').selectOption('lighting');
   await page.locator('#zc-currency').selectOption('TWD');
   for(const [k,v] of Object.entries({'measure-title':'Lighting fixture QA','power':'5','base-hours':'1000','after-hours':'600','tariff':'4','factor':'.5'}))await page.locator('#zc-'+k).fill(v);
   assert((await page.locator('#zc-eng-result').innerText()).includes('Not established'));await page.locator('#zc-matched').check();
   const eng=await page.locator('#zc-eng-result').innerText();assert(eng.includes('2,000 kWh/year')&&eng.includes('1 tCO₂e/year'),eng);
   await page.waitForFunction(()=>document.querySelector('#dw-snap-energy').textContent.includes('2,000'));
   await go('finance');assert((await page.locator('#zc-fin-result').innerText()).includes('Not established'));
   for(const [k,v] of Object.entries({'equipment':'2000','other':'0','benefits':'0','recurring':'1000','life':'5'}))await page.locator('#zc-'+k).fill(v);
   const fin=await page.locator('#zc-fin-result').innerText();
   assert(eng.includes('2,000 kWh/year')&&eng.includes('1 tCO₂e/year'),eng);assert(fin.includes('7,000 TWD/year')&&fin.includes('0.2857143 years'),fin);
   await go('calculate');assert.equal(await page.locator('#zc-measure-title').inputValue(),'Lighting fixture QA');await go('finance');
   if(name==='desktop'){await page.locator('#zc-recurring').fill('9000');assert((await page.locator('#zc-calc-message').innerText()).includes('not meaningful'));await page.locator('#zc-recurring').fill('1000');}
   await page.locator('#zc-add-scenario').click();assert.equal(await page.locator('.zp-row').count(),1);await go('plan');

   await go('scenario');await page.locator('#zp-scenario-currency').fill('TWD');assert((await page.locator('#zp-held').innerText()).includes('Non-overlap review required'));await go('plan');
   await page.locator('.zp-row').first().getByRole('button',{name:'Edit'}).click();await page.locator('#zp-overlapReview').check();await page.locator('#zp-save-row').click();
   await go('scenario');assert.equal(await page.locator('.zp-macc-svg:visible').count(),1);assert((await page.locator('#zp-macc').innerText()).includes('-6,600'));await go('plan');
   await page.locator('#zp-local-save').click();assert(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')));await page.reload();assert.equal(await page.locator('.zp-row').count(),1);
   assert(await page.locator('#plan').isVisible());page.once('dialog',d=>d.accept());await page.locator('#zp-clear').click();assert.equal(await page.locator('.zp-row').count(),0);
   assert.equal(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')),null);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'workspace horizontal scroll');assert.deepEqual(errors,[]);
   console.log(name,'v4.1.1 focused steps, history, state, snapshot, case search, screening, scenario, MACC, local save/clear PASS');
   await page.close();
  }
  for(const w of [320,768]){
   const p=await browser.newPage({viewport:{width:w,height:820}});
   await p.goto(host+base+'workspace/?v=4.1.1#calculate');
   await p.waitForFunction(()=>document.documentElement.classList.contains('dw-focused'));
   assert.equal(await p.locator('.dw-body>section:visible').count(),1);assert(await p.locator('#calculate').isVisible());
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'workspace reflow '+w);
   await p.goto(host+base+'workspace/?v=4.1.1&practice=air-leaks#fit');await p.waitForFunction(()=>document.documentElement.classList.contains('dw-focused'));
   assert.equal(await p.locator('#zc-fit-measure').inputValue(),'AIR_LEAK');
   assert(await p.locator('#zc-fit-questions').isVisible());
   await p.goto(host+base+'workspace/?v=4.1.1&practice=planned-maintenance#fit');
   assert((await p.locator('#zc-fit-form').innerText()).includes('outside the two initial fit-screening paths'));
   console.log('Workspace reflow '+w+'px and practice context: PASS');await p.close();
  }
  const p=await browser.newPage({javaScriptEnabled:false});await p.goto(host+base+'practices/');assert.equal(await p.locator('.practice-card:visible').count(),16); assert(!await p.locator('#practice-discover').isVisible());
  console.log('no-JS: 16 linked guides remain available');
  await p.goto(host+base+'workspace/?v=4.1.1');const forms=p.locator('main form');
  assert.equal(await forms.count(),5);
  for(const f of await forms.all()){assert.equal(await f.getAttribute('method'),'dialog');assert(await f.locator('fieldset[data-zc-gate]').evaluate(n=>n.disabled===true&&n.matches(':disabled')));assert(await f.locator('input,select,textarea,button').evaluateAll(nodes=>nodes.every(n=>n.matches(':disabled'))));}
  assert(await p.locator('#zp-title').isDisabled()); assert(await p.locator('#zc-measure-title').isDisabled()); assert(await p.locator('#zc-fit-measure').isDisabled()); assert(await p.locator('#zc-match-system').isDisabled());
  const unexpected=[];p.on('request',r=>unexpected.push(r.url()));await p.evaluate(()=>document.querySelectorAll('main form').forEach(f=>f.requestSubmit()));await p.waitForTimeout(200);assert.deepEqual(unexpected,[]);assert.equal(new URL(p.url()).search,'?v=4.1.1');console.log('No-JS fail-closed: all five interactive forms disabled, no network submission.'); await p.close();
 }finally{if(browser)await browser.close();srv.close();}
})().catch(e=>{console.error(e);process.exitCode=1});

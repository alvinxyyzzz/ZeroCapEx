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
  const stats=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'))).counts,fmt=n=>n.toLocaleString('en-US');
  for(const [name,w,h,reduce] of [['desktop',1440,850,false],['phone',390,844,false],['reduced',1280,800,true]]){
   const page=await browser.newPage({viewport:{width:w,height:h},hasTouch:name==='phone',reducedMotion:reduce?'reduce':'no-preference'}),errors=[];const showFilters=async()=>{const t=page.locator('#filter-toggle');if(await t.isVisible()&&await t.getAttribute('aria-expanded')==='false')await t.click();};
   page.on('pageerror',e=>errors.push(e.message));
   const homeIndexReads=[];page.on('request',r=>{if(/(?:search-index|extra-search|catalog)\./.test(r.url()))homeIndexReads.push(r.url())});
   await page.goto(host+base);
   assert.equal(await page.locator('.header-release').innerText(),'Open library · v9.3.1');
   assert.equal(await page.locator('#filters').count(),0);
   assert.equal(await page.locator('.decision-thread li').count(),3);
   assert.equal(await page.locator('.hero-instrument svg').count(),1);
   assert.equal(await page.locator('.station-links button').count(),3);
   assert.equal(await page.locator('.decision-thread .pixel-icon').count(),3);
   assert.equal(await page.locator('.decision-thread a').count(),3);
   assert.equal(await page.locator('.home-signal strong').first().innerText(),fmt(stats.fullActions));
   assert.equal(await page.locator('.home-hero').evaluate(e=>getComputedStyle(e).backgroundColor),'rgb(244, 242, 238)');
   if(reduce){assert.equal(await page.locator('.signal-line').evaluate(e=>getComputedStyle(e).animationName),'none');assert.equal(await page.locator('.pulse-pixel').first().evaluate(e=>getComputedStyle(e).animationName),'none');}
   const before=await page.locator('#home-title').boundingBox();
   if(reduce)assert(!await page.locator('#opening-skip').isVisible());
   else if(await page.locator('#opening-skip').isVisible())await page.locator('#opening-skip').click();
   await page.waitForFunction(()=>!document.documentElement.classList.contains('opening-active'));
   const after=await page.locator('#home-title').boundingBox();
   assert.deepEqual(before,after,'Intro shifts layout');
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert.deepEqual(homeIndexReads,[],'Homepage does not load data indexes');
   // The hero is an actual local toy: all switches, the visible graphics and Pip
   // change without fetching evidence, navigating or creating a history entry.
   const scene=page.locator('.pixel-console'),dialogue=scene.locator('.pip-dialogue'), historyBefore=await page.evaluate(()=>history.length);
   const trigger=async el=>{if(name==='phone')await el.tap();else if(reduce)await el.press('Space');else await el.click();};
   const actors={air:['open','sealed','Sealed','.air-puff','.air-patch',-46],heat:['idle','lit','Firing',null,'.boiler-flame',8],light:['on','off','Off','.lamp-cone',null,65]};
   for(const [key,[first,next,word,hidden,shown,x]] of Object.entries(actors)){
    const btn=scene.locator('button[data-station="'+key+'"]');
    assert.equal(await scene.getAttribute('data-'+key),first);
    assert((await btn.boundingBox()).height>=44);
    await trigger(btn);
    assert.equal(await scene.getAttribute('data-'+key),next);assert.equal(await scene.getAttribute('data-selected'),key);
    assert.equal(await btn.getAttribute('aria-pressed'),String(key!=='light'));assert.equal(await btn.locator('.station-state').innerText(),word);
    assert(await dialogue.innerText());if(hidden)assert(!await scene.locator(hidden).isVisible());if(shown)assert(await scene.locator(shown).isVisible());
    await page.waitForFunction(expected=>Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('.pip-travel')).transform).m41-expected)<1,x);
    if(key==='air')assert(await scene.locator('.pip-wrench').isVisible());
    if(key==='heat')assert(await scene.locator('.pip-fire').isVisible());
    if(key==='light')assert(await scene.locator('.pip-bulb').isVisible());
    if(reduce){assert.equal(await scene.locator('.pip-action').evaluate(e=>getComputedStyle(e).animationName),'none');assert.equal(await scene.locator('.pip-travel').evaluate(e=>getComputedStyle(e).transitionDuration),'0s');}
   }
   assert.equal(await scene.getAttribute('data-air'),'sealed');assert.equal(await scene.getAttribute('data-heat'),'lit');
   for(const [key,[first]] of Object.entries(actors)){
    const btn=scene.locator('button[data-station="'+key+'"]');await trigger(btn);assert.equal(await scene.getAttribute('data-'+key),first);
   }
   const bay=scene.locator('.station-air > rect').first();
   if(name==='phone')await bay.tap({position:{x:4,y:3}});else await bay.click({position:{x:4,y:3}});
   assert.equal(await scene.getAttribute('data-air'),'sealed');assert.equal(await scene.locator('.station-state').first().innerText(),'Sealed');
   assert.equal(page.url(),host+base);assert.equal(await page.evaluate(()=>history.length),historyBefore);
   assert.deepEqual(homeIndexReads,[]);assert.deepEqual(errors,[]);
   console.log(name,'local pixel-factory: all station states, artwork hotspot, Pip movement, history and accessibility PASS');
   assert.equal(await page.locator('#opening-replay').count(),0);if(!reduce){await page.locator('header .brand').click();assert(await page.locator('#opening-skip').isVisible());await page.keyboard.press('Escape');assert(!await page.locator('#opening-skip').isVisible());await page.reload();await page.waitForFunction(()=>document.documentElement.classList.contains('opening-active'));await page.locator('#opening-skip').click();}else{await page.locator('header .brand').click();assert(!await page.locator('#opening-skip').isVisible());}
   const cta=page.getByRole('link',{name:'Explore action plans'});
   await cta.click();
   assert.equal(new URL(page.url()).pathname,base+'actions/');
   assert.equal(await page.locator('.coverage-desk,.scopeChoice,.budget6,#scopeToggle,#budget-limit').count(),0);
   await page.waitForFunction(n=>document.querySelector('#filters')?.dataset.libraryReady===String(n),stats.fullActions);
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.includes(n),fmt(stats.fullActions));
   assert.equal(await page.locator('#opening-skip').count(),0);assert.equal(await page.locator('.dashboard').count(),0);if(w>900)assert((await page.locator('#count').boundingBox()).y<h);else assert.equal(await page.locator('#filter-toggle').getAttribute('aria-expanded'),'false');
   await page.locator('#q').fill('compressed air');await page.locator('#filters button[type=submit]').click();
   assert.equal(new URL(page.url()).searchParams.get('q'),'compressed air');
   await page.goBack();assert.equal(new URL(page.url()).pathname,base);
   if(await page.locator('#opening-skip').isVisible())await page.locator('#opening-skip').click();
   await page.goForward();await page.waitForFunction(()=>document.querySelector('#q')?.value==='compressed air');
   await page.goto(host+base+'?q=compressed+air&library=full#main');
   await page.waitForURL(u=>u.origin===host&&u.pathname===base+'actions/');
   assert.equal(new URL(page.url()).searchParams.get('q'),'compressed air');
   assert.equal(new URL(page.url()).hash,'#main');
   await page.waitForFunction(n=>document.querySelector('#filters')?.dataset.libraryReady===String(n),stats.fullActions);
   assert.equal(new URL(page.url()).searchParams.get('library'),null);
   await page.goto(host+base+'actions/?library=featured&country=United+States');
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(24382));
   assert.equal(new URL(page.url()).searchParams.get('library'),null);
   if(name==='desktop'){
    const target='**/extra-search.*.json';await page.route(target,route=>route.abort());
    await page.goto(host+base+'actions/');
    await page.locator('#retry-library').waitFor();
    assert.match(await page.locator('#count').innerText(),/No partial results/);
    assert.equal(await page.locator('#cards .card').count(),0);
    await page.unroute(target);
    await page.locator('#retry-library').click();
    await page.waitForFunction(n=>document.querySelector('#filters')?.dataset.libraryReady===String(n),stats.fullActions);
   }
   console.log(name,'home layout, motion, real route, Back/Forward, legacy link, full index PASS');
   const manifest=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'))),catalog=JSON.parse(fs.readFileSync(path.join(dir,manifest.assets['search-index.json'].filename))),cn=catalog.cases.filter(r=>r.country==='China'),hunan=cn.filter(r=>r.province==='Hunan');
   assert(cn.length>109&&hunan.length>0,'Expanded China and Hunan evidence exists');
   await page.goto(host+base+'actions/?country=China&province=Hunan');
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(cn.length));
   assert.equal(await page.locator('#province,#geography').count(),0);
   assert.equal(await page.locator('#country').inputValue(),'China');
   assert.equal(new URL(page.url()).searchParams.get('province'),null);
   await showFilters();await page.locator('#country').selectOption('India');
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(manifest.fullCoverage.India));
   await page.locator('#clear').click();
   await page.goto(host+base+'?province=Hunan');
   await page.waitForURL(u=>u.pathname===base+'actions/');
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(cn.length));
   assert.equal(new URL(page.url()).searchParams.get('province'),null);
   await page.goto(host+base+'sources/#china-provinces');
   assert.equal(await page.locator('#china-provinces>details').count(),31);
   assert.equal(await page.locator('.source-country-grid a').count(),Object.keys(manifest.fullCoverage).length);
   const detail=page.locator('#china-provinces>details').filter({has:page.locator('summary b',{hasText:/^Hunan$/})});
   await detail.locator('summary').click();
   await detail.getByRole('link',{name:'Browse China cases'}).click();
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(cn.length));
   const reported=cn.filter(r=>{const i=typeof r.investment==='number'?r.investment:r.investment?.value;return typeof i==='number'&&(r.investment?.currency||r.currency||'USD')==='CNY'&&i>5000&&i<=50000;});
   await showFilters();await page.locator('#cap-currency').selectOption('CNY');await page.locator('#cap').selectOption('mid');
   await page.waitForFunction(n=>document.querySelector('#count')?.textContent?.startsWith(n+' matching'),fmt(reported.length));
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));assert.deepEqual(errors,[]);
   console.log(name,'Country-level filters, preserved provenance, migrated legacy links & native investment range PASS');
   if(name==='desktop'){
    await page.goto(host+base+'actions/?country=India');
    await page.locator('.lead-button').first().waitFor();await page.locator('.lead-button').first().click();const selectedId=await page.locator('.lead-button').first().getAttribute('data-lead');await page.locator('#cards h3 a').first().click();await page.goto(host+base+'actions/?country=India');await page.waitForFunction(()=>document.querySelector('#filters')?.dataset.libraryReady);assert.equal(await page.locator('[data-lead="'+selectedId+'"]').getAttribute('aria-pressed'),'true');
    await page.getByRole('button',{name:'Add to Action Plan'}).click();
    await page.waitForFunction(()=>document.querySelectorAll('.zp-row').length===1);
    assert.equal(new URL(page.url()).pathname,base+'workspace/');
    assert.equal(new URL(page.url()).search,'');
    assert.equal(await page.evaluate(()=>sessionStorage.getItem('zc.transfer.public-evidence.v1')),null);
    assert.equal(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')),null);
    await page.locator('.zp-row').first().getByRole('button',{name:'Edit'}).click();
    assert.equal(await page.locator('#zp-equipmentCapex').inputValue(),'');
    assert.equal(await page.locator('#zp-emissionT').inputValue(),'');
    await page.locator('#zp-cancel').click();await page.locator('.zp-row').first().getByRole('button',{name:'Remove'}).click();
   }

   await page.goto(host+base+'actions/?library=full');
   await page.waitForFunction(n=>document.querySelector('#filters')?.dataset.libraryReady===String(n),stats.fullActions);
   assert.equal(await page.locator('#sector,#system,#energy,#stage').count(),0);
   await showFilters();await page.locator('#industryGroup').selectOption('Electronics & electrical equipment');
   await page.locator('#systemFamily').selectOption('Cooling & refrigeration');
   await page.locator('#equipmentTag').selectOption('Chiller');
   await page.locator('#pay').selectOption('5to10');
   assert.equal(new URL(page.url()).searchParams.get('equipmentTag'),'Chiller');
   assert((await page.locator('#count').innerText()).match(/^[1-9]/));
   const cards=await page.locator('#cards h3').allTextContents();assert(cards.every(t=>!/[\u3400-\u9fff]/.test(t)));
   await page.locator('#clear').click();assert.equal(await page.locator('#equipmentTag').inputValue(),'');
   await page.locator('#country').selectOption('Taiwan');
   await page.locator('#systemFamily').selectOption('Cooling & refrigeration');
   await page.locator('#equipmentTag').selectOption('Chiller');
   assert((await page.locator('#count').innerText()).match(/^[1-9]/));
   assert((await page.locator('#cards h3').allTextContents()).every(t=>!/[\u3400-\u9fff]/.test(t)));
   await page.goto(host+base+'actions/');await page.waitForFunction(()=>document.querySelector('#filters')?.dataset.libraryReady);await showFilters();await page.locator('#advanced summary').click();await page.locator('#lens').selectOption('operational');assert(new URL(page.url()).searchParams.get('lens')==='operational');await page.locator('#country').selectOption('Taiwan');await page.locator('#systemFamily').selectOption('Compressed air, gas & vacuum');assert.equal(new URL(page.url()).searchParams.get('systemFamily'),'Compressed air, gas & vacuum');await page.getByRole('link',{name:'Field guides',exact:true}).click();assert.equal(new URL(page.url()).searchParams.get('v'),null);
   const q=page.locator('#practice-query'); await q.fill('leak');
   assert(await page.locator('.practice-card:visible').count()>0&&await page.locator('.practice-card:visible').count()<stats.practiceBriefs);
   await page.locator('#practice-category').selectOption('air');
   let chosen=page.locator('.practice-card:visible').first();const chosenId=await chosen.getAttribute('id');
   await chosen.getByRole('link').click(); await page.locator('#practice-back').waitFor();
   assert(new URL(page.url()).searchParams.get('fromCategory')==='air');
   await page.locator('#practice-back').click(); await page.locator('#practice-query').waitFor();
   assert.equal(await q.inputValue(),'leak'); assert.equal(await page.locator('#practice-category').inputValue(),'air'); assert.equal(new URL(page.url()).hash,'#'+chosenId); assert.equal(new URL(page.url()).searchParams.get('v'),null);
   assert.equal(await page.evaluate(()=>document.activeElement.id),chosenId);
   await q.fill('no such practice zzz');assert(await page.locator('#practice-empty').isVisible());await page.locator('#practice-clear').click();
   assert.equal(await page.locator('.practice-card:visible').count(),stats.practiceBriefs);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)); assert.deepEqual(errors,[]);
   console.log(name,'practice gallery, filters, return-to-card focus, clear, width, errors: pass');
   await page.goto(host+base+'cases/in-cond-ca01/');
   await page.getByRole('link',{name:'Find related actions'}).click();
   await page.waitForFunction(()=>document.querySelector('#filters')?.dataset.libraryReady);
   assert.equal(new URL(page.url()).pathname,base+'actions/');
   assert.equal(await page.locator('#systemFamily').inputValue(),'Compressed air, gas & vacuum');
   await page.goto(host+base+'cases/in-cond-ca01/');
   await page.getByRole('link',{name:'Add to Action Plan'}).click();
   await page.locator('.zp-row:visible').first().waitFor();
   assert.equal(new URL(page.url()).pathname,base+'workspace/');assert.equal(new URL(page.url()).hash,'#plan');
   assert.equal(await page.locator('.zp-row:visible').count(),1);
   // Leave the workspace to consult evidence and return in the same tab; committed row survives.
   await page.goto(host+base+'actions/');
   await page.goto(host+base+'workspace/#plan');await page.locator('.zp-row:visible').first().waitFor();
   assert.equal(await page.locator('.zp-row:visible').count(),1);
   await page.locator('.zp-row').first().getByRole('button',{name:'Remove'}).click();
   // Old research bookmarks remain operational, but aren't competing navigation destinations.
   await page.goto(host+base+'workspace/?system=Compressed+air&country=India#discover');
   const go=async id=>{
     const sub=page.locator('.studio-subnav:visible a[href="#'+id+'"]');
     if(await sub.count()&&await sub.first().isVisible())await sub.first().click();
     else if(id==='discover'||id==='fit')await page.evaluate(i=>{location.hash=i},id);
     else if(id==='finance'){const calc=page.locator('.dw-step[href="#calculate"]');if(await calc.isVisible())await calc.click();else await page.locator('#dw-task-select').selectOption('calculate');await page.locator('#calculator-tabs a[href="#finance"]').click();}
     else {const link=page.locator('.dw-step[href="#'+id+'"]');if(await link.isVisible())await link.press('Enter');else await page.locator('#dw-task-select').selectOption(id);}
     await page.waitForFunction(id=>location.hash==='#'+id&&document.getElementById(id)&&!document.getElementById(id).hidden,id);
     assert.equal(await page.locator('.dw-body>section:visible').count(),1);if(id!=='discover'&&id!=='fit')assert.equal(await page.locator('.dw-step[aria-current=step]').getAttribute('href'),'#'+(id==='finance'?'calculate':id));assert(await page.locator('#'+id).isVisible());
   };
   assert.equal(await page.locator('.dw-step').count(),4);
   assert.equal(await page.locator('.dw-body>section:visible').count(),1);
   assert(await page.locator('#discover').isVisible());
   assert((await page.locator('#dw-snap-plan').innerText()).includes('0 actions'));

   assert.equal(await page.locator('#zc-match-system').inputValue(),'Compressed air');
   await page.locator('#zc-match-practice').selectOption('air-leaks');
   await page.locator('#zc-case-form button[type=submit]').click();
   await page.waitForFunction(n=>document.querySelector('#zc-case-status').textContent.includes(n+' searched'),fmt(stats.fullActions),{timeout:15000});
   assert(await page.locator('.zc-match-card').count()>0);
   await page.locator('.zc-match-card').first().getByRole('button',{name:'Add research lead'}).click();
   assert.equal(await page.locator('.zp-row').count(),1);
   await go('plan');assert.equal(await page.locator('.zp-row:visible').count(),1);
   assert.equal(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')),null);
   await page.locator('.zp-row').first().getByRole('button',{name:'Remove'}).click();
   await go('discover');assert.equal(await page.locator('#zc-match-practice').inputValue(),'air-leaks');
   assert(await page.locator('.zc-match-card').count()>0);
   await page.goBack();await page.waitForFunction(()=>location.hash==='#plan'&&!document.getElementById('plan').hidden);
   await go('fit');await page.waitForFunction(()=>document.activeElement.id==='zc-fit-heading');
   await page.locator('#zc-fit-measure').selectOption('AIR_LEAK');await page.locator('#zc-fit-check').click();
   assert((await page.locator('#zc-fit-result').innerText()).includes('before proceeding'));
   for(const k of ['present','signal','constraints','data','owner'])await page.locator('[name="zc-fit-'+k+'"][value="yes"]').check();
   await page.locator('#zc-fit-check').click();assert((await page.locator('#zc-fit-result').innerText()).toLowerCase().includes('does not establish feasibility'));
   await go('calculate');await page.locator('#zc-method').selectOption('lighting');
   await page.locator('#zc-currency').selectOption('TWD');
   for(const [k,v] of Object.entries({'measure-title':'Lighting fixture QA','power':'5','base-hours':'1000','after-hours':'600','tariff':'4','factor':'.5'}))await page.locator('#zc-'+k).fill(v);
   assert((await page.locator('#zc-eng-result').innerText()).includes('Not established'));await page.locator('#zc-matched').check();
   const eng=await page.locator('#zc-eng-result').innerText();assert(eng.includes('2,000 kWh/year')&&eng.includes('1 tCO₂e/year'),eng);
   assert.equal(await page.locator('#dw-snap-energy').count(),0);
   await go('finance');assert((await page.locator('#zc-fin-result').innerText()).includes('Not established'));
   for(const [k,v] of Object.entries({'equipment':'2000','other':'0','benefits':'0','recurring':'1000','life':'5'}))await page.locator('#zc-'+k).fill(v);
   const fin=await page.locator('#zc-fin-result').innerText();
   assert(eng.includes('2,000 kWh/year')&&eng.includes('1 tCO₂e/year'),eng);assert(fin.includes('7,000 TWD/year')&&fin.includes('0.2857143 years'),fin);
   await go('calculate');assert.equal(await page.locator('#zc-measure-title').inputValue(),'Lighting fixture QA');await go('finance');
   if(name==='desktop'){await page.locator('#zc-recurring').fill('9000');assert((await page.locator('#zc-calc-message').innerText()).includes('not meaningful'));await page.locator('#zc-recurring').fill('1000');}
   await page.locator('#zc-add-scenario').click();assert.equal(await page.locator('.zp-row').count(),1);await page.locator('#zc-recurring').fill('1100');await page.locator('#zc-add-scenario').click();assert.equal(await page.locator('.zp-row').count(),1,'linked calculator updates rather than duplicates');await page.locator('#zc-recurring').fill('1000');await page.locator('#zc-add-scenario').click();await go('plan');

   await go('scenario');await page.locator('#zp-scenario-currency').fill('TWD');assert((await page.locator('#zp-held').innerText()).includes('Non-overlap review required'));await go('plan');
   await page.locator('.zp-row').first().getByRole('button',{name:'Edit'}).click();await page.locator('#zp-overlapReview').check();await page.locator('#zp-save-row').click();
   await go('scenario');assert.equal(await page.locator('.zp-macc-svg:visible').count(),1);assert((await page.locator('#zp-macc').innerText()).includes('-6,600'));assert((await page.locator('#zp-macc').innerText()).includes('Lifetime kgCO₂e/TWD'));await page.locator('#zp-cap-budget').fill('1000');assert((await page.locator('#zp-budget-status').innerText()).includes('exceeded by TWD 1,000'));await go('plan');
   await page.locator('#zp-local-save').click();assert(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')));await page.reload();assert.equal(await page.locator('.zp-row').count(),1);
   assert(await page.locator('#plan').isVisible());page.once('dialog',d=>d.accept());await page.locator('#zp-clear').click();assert.equal(await page.locator('.zp-row').count(),0);
   assert.equal(await page.evaluate(()=>localStorage.getItem('zerocapex.actionPlan.v1')),null);
   if(name==='desktop'){await go('calculate');await page.locator('#zc-method').selectOption('thermal');await page.locator('#zc-thermal-basis').selectOption('quantity');for(const [k,v] of Object.entries({'measure-title':'QA boiler','carrier':'Test gas','quantity-unit':'Nm3','conversion':'10','base':'1000','after':'800','tariff':'.1','factor':'.2'}))await page.locator('#zc-'+k).fill(v);await page.locator('#zc-matched').check();const thermal=await page.locator('#zc-eng-result').innerText();assert(thermal.includes('2,000 kWh/year')&&thermal.includes('0.4 tCO₂e/year'),thermal);}
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'workspace horizontal scroll');assert.deepEqual(errors,[]);
   console.log(name,'v9.3.1 focused steps, history, state, snapshot, case search, screening, scenario, MACC, local save/clear PASS');
   await page.close();
  }
  for(const w of [320,768]){
   const p=await browser.newPage({viewport:{width:w,height:820}});
   await p.goto(host+base+'workspace/#calculate');
   await p.waitForFunction(()=>document.documentElement.classList.contains('dw-focused'));
   assert.equal(await p.locator('.dw-body>section:visible').count(),1);assert(await p.locator('#calculate').isVisible());
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'workspace reflow '+w);
   await p.goto(host+base+'workspace/?practice=air-leaks#fit');await p.waitForFunction(()=>document.documentElement.classList.contains('dw-focused'));
   assert.equal(await p.locator('#zc-fit-measure').inputValue(),'AIR_LEAK');
   assert(await p.locator('#zc-fit-questions').isVisible());
   await p.goto(host+base+'workspace/?practice=planned-maintenance#fit');
   assert((await p.locator('#zc-fit-form').innerText()).includes('outside the two initial fit-screening paths'));
   console.log('Workspace reflow '+w+'px and practice context: PASS');await p.close();
  }
  const p=await browser.newPage({javaScriptEnabled:false});await p.goto(host+base);assert(!await p.locator('.station-board').isVisible());assert(await p.locator('.factory-art').isVisible());assert.equal(await p.locator('.decision-thread li:visible').count(),3);assert(!await p.locator('#opening-skip').isVisible());await p.getByRole('link',{name:'Explore action plans'}).click();assert.equal(new URL(p.url()).pathname,base+'actions/');await p.goto(host+base+'practices/');assert.equal(await p.locator('.practice-card:visible').count(),stats.practiceBriefs); assert(!await p.locator('#practice-discover').isVisible());
  console.log('no-JS: all linked guides remain available');
  await p.goto(host+base+'workspace/');const forms=p.locator('main form');
  assert((await forms.count())>=5);
  for(const f of await forms.all()){assert.equal(await f.getAttribute('method'),'dialog');assert(await f.locator('fieldset[data-zc-gate]').evaluate(n=>n.disabled===true&&n.matches(':disabled')));assert(await f.locator('input,select,textarea,button').evaluateAll(nodes=>nodes.every(n=>n.matches(':disabled'))));}
  assert(await p.locator('#zp-title').isDisabled()); assert(await p.locator('#zc-measure-title').isDisabled()); assert(await p.locator('#zc-fit-measure').isDisabled()); assert(await p.locator('#zc-match-system').isDisabled());
  const unexpected=[];p.on('request',r=>unexpected.push(r.url()));await p.evaluate(()=>document.querySelectorAll('main form').forEach(f=>f.requestSubmit()));await p.waitForTimeout(200);assert.deepEqual(unexpected,[]);assert.equal(new URL(p.url()).search,'');console.log('No-JS fail-closed: all five interactive forms disabled, no network submission.'); await p.close();
 }finally{if(browser)await browser.close();srv.close();}
})().catch(e=>{console.error(e);process.exitCode=1});

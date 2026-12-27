'use strict';
const assert=require('node:assert/strict');
module.exports=async function checkStudio(browser,home){
 for(const [width,reducedMotion] of [[320,'reduce'],[390,'no-preference'],[1366,'no-preference']]){
  const ctx=await browser.newContext({viewport:{width,height:840},hasTouch:width<400,reducedMotion});const pg=await ctx.newPage(),errors=[],requests=[];
  ctx.on('page',p=>p.on('pageerror',err=>errors.push(err.message)));pg.on('pageerror',err=>errors.push(err.message));
  ctx.on('request',r=>{if(r.method()!=='GET'||r.url().includes('private-site-94'))requests.push(r.url());});
  await pg.goto(home+'workspace/#scenario');await pg.locator('#scenario:visible').waitFor();
  assert.equal(await pg.locator('#zp-list .zp-row').count(),0);assert.equal(await pg.locator('#zp-macc svg').count(),0);
  const go=async(p,id)=>{await p.evaluate(i=>{location.hash=i},id);await p.locator('#'+id+':visible').waitFor();};
  const key='zerocapex.actionPlan.v1',rKey='zerocapex.roadmap.v1',tab='zerocapex.actionPlan.tab.v1',rtab='zerocapex.roadmap.tab.v1',queue='zc.transfer.public-evidence.v1';
  const saved=JSON.stringify({rows:[{planId:'private-site-94',title:'private-site-94'}],currency:'TWD'}),rm=JSON.stringify({v:1,p:{base:'2024',end:'2031',metric:'absolute',co2:'600'},schedule:{},over:{}});
  await pg.evaluate(({key,rKey,tab,rtab,saved,rm})=>{localStorage.setItem(key,saved);localStorage.setItem(rKey,rm);sessionStorage.setItem(tab,saved);sessionStorage.setItem(rtab,rm)}, {key,rKey,tab,rtab,saved,rm});
  const pop=ctx.waitForEvent('page');await pg.getByRole('link',{name:'Open worked example'}).click();const demo=await pop;await demo.waitForLoadState('domcontentloaded');
  await demo.locator('#zc94-macc:visible').waitFor();assert.equal(await demo.locator('#zc94-macc option').count(),3);assert.equal(await demo.locator('#zp-list .zp-row').count(),3);
  await demo.evaluate(({tab,rtab,queue,saved,rm})=>{sessionStorage.setItem(tab,saved);sessionStorage.setItem(rtab,rm);sessionStorage.setItem(queue,'["private-site-94"]');},{tab,rtab,queue,saved,rm});
  await demo.reload();await demo.locator('#zc94-macc:visible').waitFor();
  assert((await demo.locator('#zp-summary').innerText()).includes('18,000'));assert((await demo.locator('#zp-summary').innerText()).includes('4,900'));
  const read=demo.locator('#zp-macc output');assert.match(await read.innerText(),/10 tCO₂e\/year · USD -160/);
  await demo.locator('#zc94-macc').focus();await demo.keyboard.press('ArrowDown');assert.match(await read.innerText(),/5 tCO₂e\/year · USD 0.*Break-even/);assert(await demo.locator('.zc94-zero-marker').count());
  const positive=demo.locator('#zp-macc [data-zc-index="2"] .zc94-hit');if(width<400)await positive.tap();else await positive.click();assert.match(await read.innerText(),/15 tCO₂e\/year · USD 20/);
  const chartCheck=async svg=>{await demo.waitForFunction(s=>{const el=document.querySelector(s);return el&&Math.abs(el.viewBox.baseVal.width-el.getBoundingClientRect().width)<5},svg);
   const pixels=await demo.locator(svg+' .zc94-tick').first().evaluate(el=>parseFloat(getComputedStyle(el).fontSize)*el.getScreenCTM().a);assert(pixels>=11.5,'axis type too small: '+pixels);assert(await demo.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));};
  await chartCheck('.zp-macc-svg');await go(demo,'calculate');
  assert((await demo.locator('#zc-eng-result').innerText()).includes('20,000 kWh/year'));assert((await demo.locator('#zc-eng-result').innerText()).includes('10 tCO₂e/year'));await go(demo,'finance');
  assert((await demo.locator('#zc-fin-result').innerText()).includes('1,800 USD/year'));assert((await demo.locator('#zc-fin-result').innerText()).includes('0.5555556 years'));
  await go(demo,'roadmap');await demo.locator('#zc94-roadmap').waitFor();await chartCheck('.zr-chart');
  const yr=demo.locator('#zc94-roadmap'),out=demo.locator('#zr-results output');assert.equal(await yr.locator('option:checked').textContent(),'2030');assert.match(await out.innerText(),/Modeled 170 · Target 160 · BAU 200/);
  await yr.selectOption({label:'2028'});assert.match(await out.innerText(),/Modeled 185 · Target 180/);
  await demo.getByRole('button',{name:'Move Lighting schedule controls one year later'}).click();assert.match(await out.innerText(),/Modeled 190 · Target 180/);
  await demo.getByRole('button',{name:'Capture current scenario'}).click();assert.equal(await demo.locator('.studio-compare-card').count(),2);
  await go(demo,'finance');await demo.locator('#zc-add-scenario').click();assert.equal(await demo.locator('#zp-list .zp-row').count(),3);
  await go(demo,'plan');assert.equal(await demo.locator('#zp-local-save').isVisible(),false);
  demo.once('dialog',d=>d.accept());await demo.locator('#zp-clear').click();assert.equal(await demo.locator('#zp-list .zp-row').count(),0);
  const unchanged=await demo.evaluate(({key,rKey,tab,rtab,queue})=>[localStorage.getItem(key),localStorage.getItem(rKey),sessionStorage.getItem(tab),sessionStorage.getItem(rtab),sessionStorage.getItem(queue)],{key,rKey,tab,rtab,queue});
  assert.deepEqual(unchanged,[saved,rm,saved,rm,'["private-site-94"]']);await pg.reload();await pg.waitForSelector('#scenario:visible');assert((await pg.locator('#zp-list').innerText()).includes('private-site-94'));assert.equal(await pg.locator('#zp-list .zp-row').count(),1);
  assert.deepEqual(errors,[]);assert.deepEqual(requests,[]);await ctx.close();console.log(width+'px '+reducedMotion+': fictional example, deterministic portfolio/curve/pathway, keyboard/touch, safe updates, pixels and unchanged real plan PASS');
 }
};

'use strict';
const assert=require('node:assert/strict');
module.exports=async function(browser,home){
 for(const [width,reducedMotion] of [[320,'reduce'],[390,'no-preference'],[1366,'no-preference']]){
 const ctx=await browser.newContext({viewport:{width,height:840},reducedMotion,hasTouch:width<400}),pg=await ctx.newPage(),err=[],leak=[];
 pg.on('pageerror',e=>err.push(e.message));pg.on('request',r=>{if(r.method()!=='GET'||r.url().includes('private-z95'))leak.push(r.url());});
 const url=home+'workspace/#roadmap';await pg.goto(url);await pg.locator('#roadmap:visible').waitFor();
 const read=pg.locator('#zr-results output'),form=pg.locator('.zr95-editor'),row=pg.locator('.zr-schedule-line'),local='zerocapex.actionPlan.v1';
 for(const [k,x] of Object.entries({base:'2026',end:'2030',co2:'240',reduction:'25'}))await pg.locator('#zr-'+k).fill(x);
 await pg.locator('#zr-boundaries').check();await read.waitFor();assert.match(await read.innerText(),/Modeled 240 · Target 180 · BAU 240/);
 await pg.getByRole('button',{name:'Find a library action'}).click();await pg.locator('.zr95-finder input').fill('IN-COND-CA01');
 await pg.getByRole('button',{name:'Use reference',exact:true}).first().click();
 await form.waitFor();assert.match(await pg.locator('#zr95-source').inputValue(),/cases\/in-cond-ca01\//);assert.equal(await pg.locator('#zr95-emissionT').inputValue(),'');
 await form.getByRole('button',{name:'Cancel',exact:true}).click();assert.equal(await row.count(),0);
 await pg.getByRole('button',{name:'+ Create site action',exact:true}).click();
 for(const [k,v] of Object.entries({title:'private-z95 pump',emissionT:'40',energyKwh:'80000',life:'5',start:'2027',finish:'2028',share:'50'}))await pg.locator('#zr95-'+k).fill(v);
 await form.getByText('Investment & operating assumptions',{exact:true}).click();
 for(const [k,v] of Object.entries({currency:'USD',equipmentCapex:'1000',otherCapex:'0',annualBenefit:'300',recurringCost:'100'}))await pg.locator('#zr95-'+k).fill(v);
 await pg.locator('#zr95-overlapReview').check();await form.getByRole('button',{name:'Add to roadmap'}).click();
 assert.equal(pg.url(),url);assert.equal(await row.count(),1);assert.match(await read.innerText(),/Modeled 200 · Target 180 · BAU 240/);
 const sel=pg.locator('#zc94-roadmap');await sel.selectOption({label:'2028'});assert.match(await read.innerText(),/Modeled 220 · Target 210 · BAU 240/);
 const id=await row.first().getAttribute('data-row-id');
 await pg.getByRole('button',{name:'Move private-z95 pump one year later'}).click();assert.match(await read.innerText(),/Modeled 240 · Target 210/);
 await pg.getByRole('button',{name:'Edit private-z95 pump',exact:true}).click();await pg.locator('#zr95-emissionT').fill('48');assert.equal(await pg.locator('#zr95-overlapReview').isChecked(),false);await pg.locator('#zr95-overlapReview').check();await form.getByRole('button',{name:'Update action'}).click();
 await sel.selectOption({label:'2029'});assert.match(await read.innerText(),/Modeled 216 · Target 195 · BAU 240/);
 const include=pg.getByRole('checkbox',{name:'Include private-z95 pump in shared scenario'});await include.uncheck();assert.match(await read.innerText(),/Modeled 240/);
 await include.check();assert.match(await pg.locator('#zr-results').innerText(),/unresolved overlap/);await pg.getByRole('checkbox',{name:'Confirm non-overlap for private-z95 pump'}).check();assert.match(await read.innerText(),/Modeled 216/);
 assert.equal(await row.first().getAttribute('data-row-id'),id);await pg.evaluate(()=>{location.hash='scenario'});await pg.locator('#scenario:visible').waitFor();assert.match(await pg.locator('#zp-macc output').innerText(),/USD 0.*Break-even/);
 await pg.evaluate(()=>{location.hash='plan'});await pg.locator('#plan:visible').waitFor();assert.equal(await pg.locator('#zp-list .zp-row').count(),1);await pg.getByRole('button',{name:'Edit',exact:true}).click();assert.equal(await pg.locator('#zp-emissionT').inputValue(),'48');await pg.locator('#zp-cancel').click();
 await pg.goto(url);assert.equal(await row.count(),1);assert.equal(await row.first().getAttribute('data-row-id'),id);assert.equal(await row.locator('input[type=number]').first().inputValue(),'2028');
 assert.equal(await pg.evaluate(k=>localStorage.getItem(k),local),null);assert(await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));assert.deepEqual(err,[]);assert.deepEqual(leak,[]);await ctx.close();
 console.log(width+'px: inline evidence search, cancel, custom action creation/edit, dates, annual math, shared selection/overlap, MACC and tab restore PASS.');
 }
};

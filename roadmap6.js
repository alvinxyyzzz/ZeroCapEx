/* Local scenario engine. No network, telemetry, or implicit write to local storage. */
(function(){
'use strict';
const n=v=>v==null||typeof v==='boolean'||typeof v==='object'||String(v).trim()===''?null:(Number.isFinite(Number(v))&&(Number(v)===0||Math.abs(Number(v))>=1e-12)&&Math.abs(Number(v))<=1e15?Number(v):null);
const pos=v=>n(v)!==null&&n(v)>0,nonneg=v=>n(v)!==null&&n(v)>=0,yr=v=>Number.isInteger(n(v))&&n(v)>=1900&&n(v)<=2200;
const sumKnown=a=>a.every(x=>x!==null&&Number.isFinite(x))?a.reduce((s,v)=>s+v,0):null;
const asYears=(b,e)=>yr(b)&&yr(e)&&+e>+b&&+e-+b<=50?Array.from({length:+e-+b+1},(_,i)=>+b+i):[];
function model(p,all,schedules={},override={}) {
 const err=[], held=[],rows=[],years=asYears(p.base,p.end), mode=p.metric,
   energy=mode==='electricity', market=mode==='market',intense=mode==='intensity',money=p.currency||'',
   useRE=market||p.useRE===true, matchedPhysical=p.boundaries===true, c0=market||energy?null:n(p.co2),k0=useRE||energy?n(p.mwh):null,base=n(p.base),end=n(p.end),pct=n(p.reduction);
 if(!years.length)err.push('Enter base and target years, 1–50 years apart.');
 if(!['absolute','intensity','electricity','market'].includes(mode))err.push('Choose a target metric.');
 if(!nonneg(p.reduction)||pct>100)err.push('Target reduction must be 0–100%.');
 if(!energy&&!market&&!pos(p.co2))err.push('Enter positive base-year emissions.');
 if((energy||useRE)&&!pos(p.mwh))err.push('Enter positive base electricity purchases (MWh).');
 if(intense&&(!pos(p.vol0)||!pos(p.vol1)||!String(p.unit||'').trim()))err.push('Set base and target output (or constant-price spend) and a common unit.');
 if(!/^[A-Z]{3}$/.test(money))err.push('Enter a three-letter scenario currency; no exchange rates are assumed.');
 if(err.length)return {err,held,rows,years:[],mode};
 const selected=all.filter(x=>x.include!==false), conflicts=new Map();
 for(const r of selected){const k=String(r.overlap||'').trim().toLowerCase();if(k)conflicts.set(k,1+(conflicts.get(k)||0));}
 const valid=[];
 for(const r of selected){
  const s=schedules[r.planId]||{}, reason=[];
  if(!matchedPhysical)reason.push('confirm matching site boundary');
  if(!r.overlapReview||conflicts.get(String(r.overlap||'').trim().toLowerCase())>1)reason.push('unresolved overlap');
  if(!yr(s.start)||!yr(s.finish)||+s.start<=base||+s.finish<+s.start||+s.finish>end)reason.push('set start/completion inside horizon');
  if(!nonneg(s.share)||+s.share>100)reason.push('set completion-year savings share');
  if(!pos(r.life))reason.push('set useful life in shortlist');
  if((market||energy)&&n(r.energyKwh)===null)reason.push('missing annual purchased-electricity change');
  if(!market&&!energy&&n(r.emissionT)===null)reason.push('missing annual emissions change');
  if(reason.length){held.push(r.title+': '+reason.join(', '));continue;}
  valid.push({r,s,cap:nonneg(r.equipmentCapex)&&nonneg(r.otherCapex)&&r.currency===money?+r.equipmentCapex+ +r.otherCapex:null});
 }
 const reWarn=[],exceptions=[],rf=n(p.unmatched),cf=n(p.contract),premium=n(p.premium);
 const reOK=!useRE||(p.proof===true&&String(p.market||'').trim()&&String(p.instrument||'').trim()&&String(p.factorRef||'').trim()&&nonneg(p.unmatched)&&nonneg(p.contract));
 if(useRE&&!reOK)reWarn.push('To model procurement, choose a market and instrument, document comparable factors, and check the scenario conditions. No contract attribute has been credited.');
 const baseline=market?(reOK?k0*rf:null):energy?k0:intense?c0/n(p.vol0):c0;
 let cumT=0,cumCap=0,capKnown=true,tKnown=true;
 for(let j=0;j<years.length;j++){
   const y=years[j],t=j/(end-base),volume=intense?n(p.vol0)+(n(p.vol1)-n(p.vol0))*t:null,scale=intense?volume/n(p.vol0):1,
         noActC=c0===null?null:c0*scale,noActE=k0===null?null:k0*scale;
   const spend=[],physical=[],elec=[];
   for(const {r,s,cap} of valid){
    const sy=+s.start,fy=+s.finish,duration=fy-sy+1,share=+s.share/100;
    const serviceStart=fy+1-share,
     fraction=Math.max(0,Math.min(y+1,serviceStart+ +r.life)-Math.max(y,serviceStart));
    if(y>=sy&&y<=fy)spend.push(cap===null?null:cap/duration);
    if(fraction>0){physical.push(n(r.emissionT)===null?null:+r.emissionT*fraction);elec.push(n(r.energyKwh)===null?null:+r.energyKwh*fraction/1000);}
   }
   const cost=sumKnown(spend),ops=sumKnown(physical),savMWh=sumKnown(elec),
     remaining=noActE===null||savMWh===null?null:noActE-savMWh;
   const realC=noActC===null||ops===null?null:noActC-ops,invalidC=realC!==null&&realC< -1e-8,
         invalidE=remaining!==null&&remaining< -1e-8;
   if(invalidC||invalidE)exceptions.push(y+': modeled action savings exceed their baseline; check boundaries or overlaps.');
   if(ops===null||invalidC)tKnown=false;else cumT+=ops;
   if(cost===null)capKnown=false;else cumCap+=cost;
   const req=!useRE?null:j===0?0:n(override[y]!==undefined&&String(override[y]).trim()!==''?override[y]:p.annualMWh);
   let mb=null,contractDelta=null,prem=null,matched=null;
   if(useRE&&reOK&&remaining!==null&&!invalidE){
     if(req===null||req<0)reWarn.push(y+': annual procurement MWh is missing or negative; enter zero if none.');
     else if(req>remaining+1e-8)reWarn.push(y+': planned procurement exceeds remaining purchased electricity; no credit calculated.');
     else {matched=req;mb=(Math.max(0,remaining)-req)*rf+req*cf;contractDelta=req*(rf-cf);prem=req===0?0:premium===null?null:req*premium;}
   } else if(useRE&&reOK&&remaining===null)reWarn.push(y+': physical electricity savings are unknown; matching cannot be calculated.');
   const value=market?mb:energy?(invalidE?null:remaining):invalidC||realC===null?null:intense?realC/volume:realC;
   const target=baseline===null?null:baseline*(1-pct/100*t);
   const physT=invalidC?null:ops;
   rows.push({y,value,target,volume,ops:physT,savMWh,remaining:invalidE?null:remaining,cost,cumCap:capKnown?cumCap:null,cumT:tKnown?cumT:null,
     productivity:cost!==null&&cost>0&&physT!==null?1000*physT/cost:null,cumProductivity:capKnown&&tKnown&&cumCap>0?1000*cumT/cumCap:null,
     req,matched,mb,contractDelta,prem,budgetGap:nonneg(p.budget)&&cost!==null?+p.budget-cost:null,gap:target!==null&&value!==null?value-target:null});
 }
 return {err,held,reWarn:[...new Set(reWarn)],exceptions,rows,years,mode,selected:selected.length,included:valid.length,
    partial:held.length>0,unit:market||mode==='absolute'?'tCO₂e':energy?'MWh':'tCO₂e / '+String(p.unit||'unit')};
}
if(typeof module!=='undefined'&&module.exports){module.exports={model};return;}
const by=x=>document.getElementById(x),host=by('zr-app'),out=by('zr-results'),gate=by('zr-controls');if(!host||!out||!gate)return;
const E=(t,txt,cl)=>{const a=document.createElement(t);if(txt!=null)a.textContent=txt;if(cl)a.className=cl;return a;};
const A=(lbl,url)=>{const a=E('a',lbl);a.href=url;return a;};
const fmt=(v,d=2)=>v===null||v===undefined||!Number.isFinite(v)?'—':new Intl.NumberFormat('en-US',v!==0&&Math.abs(v)<0.001?{notation:'scientific',maximumSignificantDigits:3}:{maximumFractionDigits:d}).format(v);
const ref={
 'Taiwan':[['T-REC contract or certificate','https://www.trec.org.tw/en/regulations/en-implementation-regulations-governing-renewable-energy-certificates']],
 'China':[['GEC / green electricity contract','https://www.nea.gov.cn/20250321/03fd118e38fe4c6990c2eeb6a238ae25/c.html']],
 'Japan':[['Renewable-designated non-fossil certificate','https://www.jepx.jp/nonfossil/market-data/']],
 'Thailand':[['I-REC(E) / issuer review','https://irecissuer.egat.co.th/']],
 'Vietnam':[['Direct power purchase / eligibility review','https://en.evn.com.vn/d/en-US/news/Decree-No-572025ND-CP-stipulating-mechanism-for-direct-electricity-purchase-and-sale-between-renewable-energy-generators-and-large-electricity-users-60-163-500575']],
 'Other':[['Document local instrument','https://ghgprotocol.org/scope-2-guidance']]};
const DEF={base:'',end:'',reduction:'',metric:'absolute',currency:'USD',co2:'',mwh:'',vol0:'',vol1:'',unit:'',budget:'',useRE:false,market:'',instrument:'',factorRef:'',unmatched:'',contract:'',annualMWh:'',proof:false,premium:'',boundaries:false};
const storage='zerocapex.roadmap.v1';let p={...DEF},schedule={},over={},all=[],ready=false;
try{const s=JSON.parse(localStorage.getItem(storage)||'null');if(s?.v===1&&typeof s.p==='object'&&s.p){
 for(const k of Object.keys(DEF))if(typeof s.p[k]===typeof DEF[k])p[k]=typeof s.p[k]==='string'?s.p[k].slice(0,240):s.p[k];
 for(const [id,v] of Object.entries(s.schedule||{}).slice(0,500))if(/^[a-zA-Z0-9_-]{8,80}$/.test(id)&&v&&typeof v==='object')schedule[id]={start:String(v.start??'').slice(0,4),finish:String(v.finish??'').slice(0,4),share:String(v.share??'').slice(0,6)};
 for(const [y,v] of Object.entries(s.over||{}).slice(0,51))if(yr(y)&&n(v)!==null)over[y]=String(v).slice(0,20);
}}catch{}
const section=(t,sub)=>{const el=E('div',null,'zr-card');el.append(E('h3',t),E('p',sub,'zr-caption'));host.append(el);return el;};
const grid=parent=>{const x=E('div',null,'zr-grid');parent.append(x);return x;};
const button=(t,f)=>{const b=E('button',t,'btn light');b.type='button';b.addEventListener('click',f);return b;};
function field(parent,k,label,type='number',options=null,{step='any',min=null,max=null,placeholder=''}={}){
 const l=E('label',label,'zr-field'),i=E(options?'select':'input');i.id='zr-'+k;
 if(options)for(const [v,t] of options){const o=E('option',t);o.value=v;i.append(o);}else{i.type=type;if(type==='number'){i.step=step;if(min!==null)i.min=min;if(max!==null)i.max=max;}else if(type==='text')i.maxLength=240;i.placeholder=placeholder;}
 if(type==='checkbox'){i.checked=p[k]===true;l.classList.add('zr-check');l.prepend(i);}else{i.value=p[k]??'';l.append(i);}
 i.addEventListener(options||type==='checkbox'?'change':'input',()=>{p[k]=type==='checkbox'?i.checked:i.value;if(k==='currency')p[k]=i.value.trim().toUpperCase();if(k==='market'){p.instrument='';p.proof=false;by('zr-proof').checked=false;marketOptions();}if(['instrument','factorRef','unmatched','contract'].includes(k)&&p.proof){p.proof=false;by('zr-proof').checked=false;}
 if(['metric','base','end','useRE'].includes(k))layout();draw();dirty();});parent.append(l);return i;
}
const a=section('1. Define a target','Choose one consistent boundary and currency. Monetary intensity should use a comparable, constant-price denominator.'),g=grid(a);
field(g,'base','Base year','number',null,{step:'1',placeholder:'e.g. 2025'});
field(g,'end','Target year','number',null,{step:'1',placeholder:'e.g. 2030'});
field(g,'metric','Target metric','select',[['absolute','Absolute site GHG'],['intensity','GHG intensity'],['electricity','Purchased electricity use'],['market','Contract-adjusted electricity GHG']]);
field(g,'reduction','Target reduction (%)','number',null,{min:0,max:100});
field(g,'co2','Base emissions (tCO₂e)','number',null,{min:0});field(g,'mwh','Base purchased electricity (MWh)','number',null,{min:0});
field(g,'currency','Investment currency','text',null,{placeholder:'USD'});field(g,'budget','Annual upfront budget (optional)','number',null,{min:0});
field(g,'vol0','Base-year output / spend','number',null,{min:0});field(g,'vol1','Target-year output / spend','number',null,{min:0});field(g,'unit','Denominator unit','text',null,{placeholder:'e.g. tonnes of product or 2025 USD'});
const b=section('2. Schedule selected actions','Select actions in your shortlist, set their years, then change the dates to compare timing. Several actions can start together. Life, energy and cost assumptions are editable in the shortlist.');
// Load only fixed public indices on explicit search. Search terms and site inputs never leave the tab.
const picker=E('details',null,'zr-batch');picker.append(E('summary','Add cases from the action library'));
const pl=E('label','Search by case ID, country, equipment or words in the title','zr-field'),pq=E('input');pq.type='search';pq.maxLength=120;pq.id='zr-case-query';pl.append(pq);picker.append(pl);
const pr=E('div',null,'zr-case-results');pr.setAttribute('aria-live','polite');let hits=[],catalogPromise=null,seq=0;
const cfg=window.ZCDecision||{},baseURL=new URL(cfg.base||'./',location.href);
function publicFile(key){const u=new URL(cfg[key]||'',location.href);if(!cfg[key]||u.origin!==location.origin||!u.pathname.startsWith(baseURL.pathname))return Promise.reject(Error('Unknown public index'));return fetch(u.href).then(r=>{if(!r.ok)throw Error('Index unavailable');return r.json();});}
function publicCases(){return catalogPromise||(catalogPromise=Promise.all([publicFile('casesIndex'),publicFile('extraIndex')]).then(([a,b])=>{
 if(!Array.isArray(a.cases)||!Array.isArray(b.rows)||!Array.isArray(b.columns)||!b.dictionary)throw Error('Invalid index');
 return a.cases.concat(b.rows.map(row=>Object.fromEntries(b.columns.map((k,j)=>[k,Object.hasOwn(b.dictionary,k)?b.dictionary[k][row[j]]:row[j]]))));
}).catch(e=>{catalogPromise=null;throw e;}));}
function urlOf(r){const slug=String(r.id).toLowerCase().replace(/[^a-z0-9-]+/g,'-').replace(/^-+|-+$/g,'').slice(0,140);
 return new URL(r.bucket?'archive/'+encodeURIComponent(r.bucket)+'/#'+encodeURIComponent(slug):'cases/'+encodeURIComponent(r.slug||slug)+'/',baseURL).href;}
function showHits(){pr.replaceChildren();if(!hits.length){pr.append(E('p','No match; try a shorter phrase or a published ID.','zr-caption'));return;}
 for(const r of hits){const h=E('div',null,'zr-case-hit'),meta=E('div');meta.append(E('b',r.title||r.id),E('small',[r.id,r.country,r.system,r.stage].filter(Boolean).join(' · ')));const src=urlOf(r),exists=all.some(x=>x.source===src),u=button(exists?'Shortlisted':'Add research lead',()=>{
 if(all.some(x=>x.source===src)){showHits();return;}
 document.dispatchEvent(new CustomEvent('zc:add-measure',{detail:{title:r.title||r.id,system:r.system||'',source:src,notes:'Published research lead: '+r.id+'. Historical results are not this site’s estimates; enter your own inputs before modeling.'}}));showHits();});u.disabled=exists;h.append(meta,u);pr.append(h);}}
async function search(){const id=++seq,q=pq.value.trim().toLowerCase();if(q.length<2){hits=[];pr.replaceChildren(E('p','Enter at least two characters.'));return;}pr.replaceChildren(E('p','Loading public case titles…'));
 try{const rows=await publicCases();if(id!==seq)return;const exact=rows.find(r=>String(r.id).toLowerCase()===q);
 const terms=q.split(/\s+/).filter(Boolean);hits=exact?[exact]:rows.filter(r=>{const v=[r.id,r.title,r.country,r.system].join(' ').toLowerCase();return terms.every(t=>v.includes(t));}).slice(0,12);showHits();}catch{if(id===seq)pr.replaceChildren(E('p','The public index could not load. Retry, or add a measure manually.'));}}
picker.append(button('Search public cases',search),E('p','Only the title, reference and equipment are added. Historical savings and costs are never treated as your plant’s assumptions. Up to 12 hits per search.','zr-caption'),pr);pq.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();search();}});
const requested=new URLSearchParams(location.search).get('reference');
if(requested&&/^[a-z0-9_-]{1,120}$/i.test(requested)&&location.hash==='#roadmap'){picker.open=true;pq.value=requested;search();}
b.append(picker);
b.append(A('Edit action shortlist →','#plan'));field(b,'boundaries','I checked site, baseline and overlap. All entered kWh reductions are purchased electricity only (zero for a fuel-only action, blank if unknown). Entered tCO₂e changes are physical, not contractual.','checkbox');
const batch=E('details',null,'zr-batch');batch.append(E('summary','Schedule several actions together'));b.append(batch);
const batchGrid=grid(batch),groupFields={};
for(const [key,label] of [['start','Start year'],['finish','Completion year'],['share','Completion-year savings (%)']]){
 const l=E('label',label,'zr-field'),i=E('input');i.type='number';i.step=key==='share'?'any':'1';i.id='zr-batch-'+key;l.append(i);batchGrid.append(l);groupFields[key]=i;
}
const batchStatus=E('span','','zr-caption');batch.append(button('Apply to unscheduled actions',()=>{
 const v=Object.fromEntries(Object.entries(groupFields).map(([k,i])=>[k,i.value]));
 if(!asYears(p.base,p.end).length||!yr(v.start)||!yr(v.finish)||+v.start<=+p.base||+v.finish<+v.start||+v.finish>+p.end||!nonneg(v.share)||+v.share>100){batchStatus.textContent='Set the target years above and a valid schedule within that horizon.';return;}
 let fixed=0;for(const r of all.filter(x=>x.include!==false)){const old=schedule[r.planId];if(!old||(!old.start&&!old.finish&&!old.share)){schedule[r.planId]={...v};fixed++;}}
 batchStatus.textContent=fixed+' unscheduled actions updated; existing schedules kept.';scheduleUI();draw();dirty();
}),batchStatus);
const scheduler=E('div',null,'zr-schedule');b.append(scheduler);
const c=section('3. Renewable electricity','Optional. Set annual procurement AFTER efficiency measures. It changes only the contractual electricity scenario, never physical consumption or location-based emissions.');
field(c,'useRE','Model renewable electricity procurement','checkbox');
const reg=E('div');c.append(reg);const cg=grid(reg);
field(cg,'market','Procurement market','select',[['','Choose a market'],...Object.keys(ref).map(k=>[k,k])]);
const instrument=field(cg,'instrument','Instrument to assess','select',[['','Choose an instrument']]);
const guide=E('p',null,'zr-caption');reg.append(guide);
field(cg,'unmatched','Unmatched-load factor (tCO₂e/MWh)','number',null,{min:0});field(cg,'contract','Instrument factor (tCO₂e/MWh)','number',null,{min:0});
field(cg,'factorRef','Factor source, year and boundary','text');field(cg,'annualMWh','Default annual procurement (MWh)','number',null,{min:0});field(cg,'premium','Incremental price per MWh (optional)','number');
field(reg,'proof','For this scenario, I checked instrument eligibility, geography, vintage, retirement, factor basis and no duplicate claims. No baseline instruments are already allocated.','checkbox');
const od=E('details');od.append(E('summary','Set a different MWh amount for a specific year'));const og=grid(od);reg.append(od);
function marketOptions(){instrument.replaceChildren();const o=E('option','Choose an instrument');o.value='';instrument.append(o);const opts=ref[p.market]||[];
 for(const [v] of opts){const x=E('option',v);x.value=v;instrument.append(x);}instrument.value=p.instrument||'';guide.replaceChildren();
 if(opts.length)guide.append(A('Market / issuer reference ↗',opts[0][1]),document.createTextNode(' · Illustrative route, not a statement of eligibility. Verify current rules for your site and reporting year.'));}
function scheduleUI(){
 scheduler.replaceChildren();const sel=all.filter(r=>r.include!==false);
 if(!sel.length){scheduler.append(E('p','No actions selected yet. Add a library case or a site scenario to the shortlist.','zr-note'));return;}
 const header=E('div',null,'zr-schedule-head');for(const v of ['Selected action','Start year','Complete year','First-year share (%)'])header.append(E('b',v));scheduler.append(header);
 for(const r of sel){const v=schedule[r.planId]||(schedule[r.planId]={start:'',finish:'',share:''}),line=E('div',null,'zr-schedule-line');
 const nm=E('div');nm.append(E('strong',r.title),E('small',(r.overlapReview?'Overlap reviewed':'Review overlap in shortlist')+' · Life: '+fmt(r.life)+' years'));line.append(nm);
 for(const [k,lab,ph] of [['start','Start year','YYYY'],['finish','Complete year','YYYY'],['share','First-year savings share (%)','0–100']]){
 const l=E('label',lab),i=E('input');i.type='number';i.step=k==='share'?'any':'1';i.setAttribute('aria-label',lab+' · '+r.title);i.placeholder=ph;i.value=v[k];i.addEventListener('input',()=>{v[k]=i.value;draw();dirty();});l.append(i);line.append(l);}
 scheduler.append(line);}
}
function annualOverrides(){og.replaceChildren();for(const y of asYears(p.base,p.end).slice(1)){
 const l=E('label',y+' · MWh','zr-field'),i=E('input');i.type='number';i.min=0;i.step='any';i.placeholder='Use default';i.value=over[y]??'';i.addEventListener('input',()=>{over[y]=i.value;draw();dirty();});l.append(i);og.append(l);}}
function layout(){const intensity=p.metric==='intensity',use=p.useRE||p.metric==='market';
 for(const key of ['unit','vol0','vol1'])by('zr-'+key).parentElement.hidden=!intensity;
 by('zr-co2').parentElement.hidden=!['absolute','intensity'].includes(p.metric);
 by('zr-mwh').parentElement.hidden=!(use||p.metric==='electricity');by('zr-useRE').parentElement.hidden=p.metric==='market';reg.hidden=!use;annualOverrides();}
const saveBar=E('div',null,'zr-actions');host.append(saveBar);const state=E('span','Changes stay in this tab until saved.','zr-caption');
function dirty(){if(ready)state.textContent='Unsaved roadmap changes.';}
saveBar.append(button('Save roadmap on this device',()=>{by('zp-local-save')?.click();
 if(!/Plan saved only in this browser/.test(by('zp-status')?.textContent||'')){state.textContent='Shortlist could not be saved. Roadmap was not saved.';return;}
 try{const ids=new Set(all.map(r=>r.planId));const s=Object.fromEntries(Object.entries(schedule).filter(([id])=>ids.has(id)));
 localStorage.setItem(storage,JSON.stringify({v:1,p,schedule:s,over}));state.textContent='Roadmap and shortlist saved on this device.';}catch{state.textContent='Shortlist saved; roadmap could not be saved.';}}),
 button('Clear roadmap',()=>{if(!confirm('Clear this roadmap, remove its saved copy and keep your action shortlist?'))return;try{localStorage.removeItem(storage);}catch{state.textContent='Saved roadmap could not be cleared.';return;}p={...DEF};schedule={};over={};for(const k of Object.keys(p)){const inp=by('zr-'+k);if(!inp)continue;if(inp.type==='checkbox')inp.checked=p[k];else inp.value=p[k];}marketOptions();layout();scheduleUI();draw();state.textContent='Roadmap cleared. Your shortlist is unchanged.';}),state);
function svgGraph(rows,unit){const ns='http://www.w3.org/2000/svg';const S=(t,a,txt)=>{const x=document.createElementNS(ns,t);for(const [k,v] of Object.entries(a))x.setAttribute(k,String(v));if(txt!=null)x.textContent=txt;return x;};
 const sv=S('svg',{viewBox:'0 0 690 210',role:'img','aria-label':'Modeled pathway and straight-line target, '+unit+'. Exact values follow in the data table.',class:'zr-chart'});
 const values=rows.flatMap(r=>[r.value,r.target]).filter(v=>v!==null&&Number.isFinite(v));if(!values.length)return null;
 const max=Math.max(...values,1e-9),X=i=>76+588*i/(rows.length-1),Y=v=>162-129*v/max;
 for(const f of [0,0.5,1]){const yv=f*max;sv.append(S('line',{x1:76,y1:Y(yv),x2:664,y2:Y(yv),stroke:'#c9d9d4'}),S('text',{x:70,y:Y(yv)+4,'text-anchor':'end','font-size':12,fill:'#445f56'},(yv!==0&&Math.abs(yv)<0.001?fmt(yv):new Intl.NumberFormat('en-US',{notation:'compact',maximumFractionDigits:2}).format(yv))));}
 for(const [key,color,dash] of [['target','#995019','6 4'],['value','#0c6656','none']]){
 let path='',cont=false;for(let i=0;i<rows.length;i++){const v=rows[i][key];if(v===null||!Number.isFinite(v)){cont=false;continue;}path+=(cont?' L':' M')+X(i)+' '+Y(v);cont=true;}sv.append(S('path',{d:path,fill:'none',stroke:color,'stroke-width':3,'stroke-dasharray':dash}));}
 sv.append(S('text',{x:76,y:188,'font-size':13,fill:'#34594d'},rows[0].y),S('text',{x:664,y:188,'text-anchor':'end','font-size':13,fill:'#34594d'},rows.at(-1).y));return sv;
}
function draw(){const res=model(p,all,schedule,over);out.replaceChildren();out.append(E('h3','Target pathway'));
 if(res.err.length){out.dataset.state='Needs inputs';out.append(E('p',res.err.join(' '),'zr-note'));return;}
 const last=res.rows.at(-1),partial=res.partial;
 out.dataset.state=partial?'Partial portfolio':'Modeled';out.append(E('p',res.included+' of '+res.selected+' selected actions scheduled. '+(res.selected===0?'Baseline-only scenario. ':partial?'Partial portfolio: held actions are excluded. ':'')+'Scenarios are not verified performance.','zr-caption'));
 for(const list of [res.held,res.exceptions,res.reWarn])if(list.length){const d=E('details',null,'zr-warning');d.open=true;d.append(E('summary',list===res.held?'Review excluded actions':list===res.exceptions?'Check the baseline':'Check procurement inputs'));const ul=E('ul');for(const v of list)ul.append(E('li',v));d.append(ul);out.append(d);}
 const metrics=E('div',null,'zr-metrics');out.append(metrics);for(const [k,v] of [[last.y+' modeled',fmt(last.value,4)+' '+res.unit],['Target',fmt(last.target,4)+' '+res.unit],['Gap vs target',last.gap===null?'Not established':fmt(last.gap,4)+' '+res.unit+(last.gap>0?' above':' at / below')],['Cumulative physical yield',fmt(last.cumProductivity)+' kgCO₂e/'+p.currency]]){const d=E('div');d.append(E('small',k),E('b',v));metrics.append(d);}
 const graph=svgGraph(res.rows,res.unit);if(graph)out.append(E('p','Solid teal: modeled pathway · Dashed orange: target · '+res.unit,'zr-caption'),graph);
 const wrap=E('div',null,'zr-scroll');wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Annual results, scroll horizontally');const tb=E('table');tb.append(E('caption','Annual results · amounts in '+p.currency+' unless noted; — means unknown / not applicable'));const head=E('tr'),hdr=[['y','Year'],['value','Modeled ('+res.unit+')'],['target','Target'],['ops','Physical tCO₂e saved'],['cumT','Cumulative physical tCO₂e'],['savMWh','MWh saved'],['cost','Upfront investment'],['budgetGap','Budget remaining'],['productivity','Annual kgCO₂e / upfront '+p.currency],['cumProductivity','Cumulative kgCO₂e / upfront '+p.currency]];
 if(res.mode==='intensity')hdr.push(['volume','Output / spend ('+p.unit+')']);
 if(p.useRE||p.metric==='market')hdr.push(['remaining','Post-efficiency MWh'],['matched','RE MWh matched'],['mb','Contract scenario tCO₂e'],['contractDelta','Contract-only Δ tCO₂e'],['prem','Incremental RE spend']);
 for(const [,h] of hdr){const th=E('th',h);th.scope='col';head.append(th);}const thead=E('thead');thead.append(head);tb.append(thead);const tbody=E('tbody');for(const r of res.rows){const tr=E('tr');for(const [k] of hdr){const el=E(k==='y'?'th':'td',k==='y'?r[k]:fmt(r[k],4));if(k==='y')el.scope='row';tr.append(el);}tbody.append(tr);}tb.append(tbody);wrap.append(tb);out.append(wrap);
}
document.addEventListener('zc:roadmap-rows',e=>{all=Array.isArray(e.detail)?e.detail:[];scheduleUI();if(hits.length)showHits();draw();});
marketOptions();layout();scheduleUI();draw();gate.disabled=false;ready=true;document.dispatchEvent(new Event('zc:roadmap-request'));
})();

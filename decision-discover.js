'use strict';
(() => {
const WEIGHTS={practice:50,system:35,sector:10,country:5},keys=Object.keys(WEIGHTS);
const measures={
 AIR_LEAK:{practice:'air-leaks',system:'Compressed air',title:'Compressed-air leak management',
 labels:{present:'Does the site have an identified compressed-air system and boundary?',signal:'Is there an existing leak observation or leak register for that boundary?',constraints:'Has qualified site engineering confirmed site-specific safety and production constraints?',data:'Are comparable compressor operating, load and hours records available?',owner:'Are responsible maintenance and energy teams engaged?'},
 request:'Ask maintenance and energy teams for existing leak-register and survey records, compressor load and operating hours, production/service boundaries and any prior repair/retest evidence.',
 warning:'Do not change system pressure, isolate equipment or arrange repairs based on these examples. Air use varies with pressure, production and service.'},
 LIGHT_HOURS:{practice:'lighting',system:'Lighting',title:'Review avoidable lighting operating hours',
 labels:{present:'Are lighting zones and existing operating schedules identified?',signal:'Is there a documented difference between current operating hours and actual occupancy or service needs?',constraints:'Has qualified facilities/EHS confirmed lighting requirements and ruled out life-safety, egress and other essential lighting?',data:'Are comparable zone schedules, fixture inventory, occupancy and metered-load records available?',owner:'Are the responsible facilities and EHS teams engaged?'},
 request:'Request zone schedules, fixture inventory, occupancy or service schedules, existing controls, lighting requirements and comparable metered load from facilities and EHS.',
 warning:'Never assume changes are allowed for life-safety, egress, security or process-critical lighting. Qualified facilities/EHS must confirm boundaries and requirements.'}
};
function evaluateFit(m,s){
 if(!Object.hasOwn(measures,m))return {state:'unselected',message:'Select a screening path.'};
 if(s.present==='no')return {state:'stop',message:'Not applicable for the identified boundary. Explore another practice.'};
 if(s.present!=='yes')return {state:'request',message:'Confirm the relevant equipment and operating boundary before proceeding.'};
 if(s.constraints!=='yes'||s.owner!=='yes')return {state:'refer',message:'Refer to responsible engineering, facilities and safety teams before evaluating any changes.'};
 if(s.signal==='no')return {state:'stop',message:'No documented avoidable loss identified. Do not infer an opportunity from similar cases alone.'};
 if(s.signal!=='yes'||s.data!=='yes')return {state:'request',message:'Gather site-specific loss evidence and comparable baseline records before evaluation.'};
 return {state:'review',message:'Evidence handoff candidate for qualified site review. This does not establish feasibility, savings, payback, cost or approval to act.'};
}
function unpack(p){if(!p||!Array.isArray(p.rows)||!Array.isArray(p.columns)||!p.dictionary)throw Error('Invalid archive');return p.rows.map(r=>Object.fromEntries(p.columns.map((k,i)=>[k,Object.hasOwn(p.dictionary,k)?p.dictionary[k][r[i]]:r[i]])));}
const numeric=x=>typeof x==='number'&&Number.isFinite(x)?x:typeof x?.value==='number'&&Number.isFinite(x.value)?x.value:null;
function capMatch(r,v){if(!v)return true;if(v==='nocapital')return numeric(r.capitalComponent)===0&&r.zeroCapitalEvidence===true;const n=numeric(r.investment);if(n===null||n<0)return false;if(v==='zero')return n===0;return v==='low'&&n<=5000&&(r.investment?.currency||r.currency)==='USD';}
function score(r,q){if(!capMatch(r,q.cap))return null;const matched=[],unmatched=[];for(const k of keys){if(!q[k])continue;const hit=k==='practice'?Array.isArray(r.practices)&&r.practices.includes(q[k]):r[k]===q[k];(hit?matched:unmatched).push(k);}if(!matched.some(k=>k==='practice'||k==='system'))return null;return {points:matched.reduce((n,k)=>n+WEIGHTS[k],0),total:matched.concat(unmatched).reduce((n,k)=>n+WEIGHTS[k],0),matched,unmatched};}
function rank(a,b,q){return a.concat(b).map(r=>{const s=score(r,q);return s?{r,...s}:null}).filter(Boolean).sort((a,b)=>b.points-a.points||Number(!!a.r.bucket)-Number(!!b.r.bucket)||(Number(b.r.year)||0)-(Number(a.r.year)||0)||String(a.r.id).localeCompare(String(b.r.id)));}
if(typeof module==='object'&&module.exports){module.exports={score,rank,unpack,evaluateFit,measures,capMatch};return;}
const cf=document.getElementById('zc-case-form'),ff=document.getElementById('zc-fit-form');if(!cf||!ff)return;
const e=id=>document.getElementById(id),cfg=window.ZCDecision||{},root=String(cfg.base||'/ZeroCapEx/');
const base=new URL(root.endsWith('/')?root:root+'/',location.href);
function json(key){const u=new URL(cfg[key]||'',base);if(!cfg[key]||u.origin!==location.origin||!u.pathname.startsWith(base.pathname))return Promise.reject(Error('Invalid public configuration'));return fetch(u).then(r=>{if(!r.ok)throw Error('Index unavailable');return r.json()});}
let featuredPromise,extraPromise,catalogPromise,epoch=0,fitEpoch=0;
const featured=()=>featuredPromise||(featuredPromise=json('casesIndex').then(x=>{if(!Array.isArray(x.cases))throw Error();return x.cases}).catch(err=>{featuredPromise=null;throw err}));
const extra=()=>extraPromise||(extraPromise=json('extraIndex').then(unpack).catch(err=>{extraPromise=null;throw err}));
const catalog=()=>catalogPromise||(catalogPromise=json('catalogUrl').then(x=>new Map(x.practices.map(r=>[r.id,r]))).catch(err=>{catalogPromise=null;throw err}));
const node=(tag,t,cls)=>{const n=document.createElement(tag);if(t!==undefined)n.textContent=t;if(cls)n.className=cls;return n};
const link=(t,h,cls)=>{const n=node('a',t,cls);n.href=new URL(h,base);return n};
const btn=(t,fn)=>{const n=node('button',t,'btn light');n.type='button';n.onclick=fn;return n};
const slug=x=>String(x).toLowerCase().replace(/[^a-z0-9-]+/g,'-').replace(/^-+|-+$/g,'').slice(0,140);
const href=r=>r.bucket?'archive/'+encodeURIComponent(r.bucket)+'/#'+encodeURIComponent(slug(r.id)):'cases/'+encodeURIComponent(r.slug||slug(r.id))+'/';
// On-demand, local search over the same public indexes as evidence discovery.
window.ZCRoadmapEvidence=async function find(q){
 const terms=q.toLowerCase().trim().split(/\s+/).filter(Boolean);if(!terms.length)return {count:0,rows:[]};
 const sets=await Promise.all([featured(),extra()]);let count=0;const top=[];
 for(const set of sets)for(const r of set){const t=String(r.title||r.id).toLowerCase(),id=String(r.id).toLowerCase(),words=[t,id,r.country,r.system,r.sector].join(' ').toLowerCase();
   if(!terms.every(k=>words.includes(k)))continue;count++;const weight=id===terms.join(' ')?9:t.includes(terms.join(' '))?4:terms.every(k=>t.includes(k))?3:1;
   top.push({r,weight});top.sort((a,b)=>b.weight-a.weight);if(top.length>8)top.pop();}
 return {count,rows:top.map(({r})=>({title:r.title||r.id,system:r.system||'',id:r.id,country:r.country||'',source:new URL(href(r),base).href}))};
};
const fmt=x=>numeric(x)===null?'Not reported':numeric(x).toLocaleString('en-US',{maximumFractionDigits:4});
const money=r=>numeric(r.investment)===null?'Not reported':(r.investment?.currency||r.currency||'Currency unspecified')+' '+fmt(r.investment);
const pay=r=>r.paybackUpperBoundYearsExclusive===1?'<1 yr (source bound)':numeric(r.paybackYears)===null?'Not reported':fmt(r.paybackYears)+' yr';
const labels={practice:'Practice',system:'Equipment',sector:'Industry',country:'Country'};
const query=()=>Object.fromEntries(keys.concat('cap').map(k=>[k,e('zc-match-'+k).value]));
function emit(action,detail){
 if(action==='research-lead'){document.dispatchEvent(new CustomEvent('zc:add-measure',{detail:{title:detail.title||detail.reference,system:detail.record.system||'',source:detail.href,notes:'Research lead only: '+detail.reference+'. Metadata match '+detail.points+'/'+detail.total+'; source-reported economics are not site assumptions.'}}));}
 if(action==='evidence-task'){document.dispatchEvent(new CustomEvent('zc:add-measure',{detail:{title:'Evidence task: '+detail.title,system:measures[detail.measure].system,source:new URL('practices/'+detail.practice+'/',base).href,notes:detail.request+' '+detail.warning}}));}
 if(action==='calculator'){document.dispatchEvent(new CustomEvent('zc:choose-method',{detail:detail.measure}));document.querySelector('.dw-step[href="#calculate"]')?.click();}
}
function render(x){const {r,points,total,matched,unmatched}=x,card=node('article',undefined,'zc-match-card'),head=node('div',undefined,'zc-match-head');head.append(node('span','Published record','zc-match-kind'),node('span',points+'/'+total+' matched points','zc-score'));card.append(head);const title=node('h3');title.append(link(r.title||r.id,href(r)));card.append(title,node('p',[r.country,r.sector,r.system,r.year].filter(Boolean).join(' · '),'zc-muted'));const chips=node('div',undefined,'zc-match-chips');for(const k of matched)chips.append(node('span',labels[k]+' matches','zc-hit'));for(const k of unmatched)chips.append(node('span',labels[k]+' differs / not reported','zc-miss'));card.append(chips,node('p',[r.stage,r.status].filter(Boolean).join(' · '),'zc-muted'));const dl=node('dl',undefined,'zc-match-metrics');for(const [k,v] of [['Investment',money(r)],['Reported payback',pay(r)]])dl.append(node('dt',k),node('dd',v));dl.append(node('dt','Reported resources'));const dd=node('dd');for(const en of r.energy||[])if(numeric(en.value)!==null&&en.unit)dd.append(node('div',en.type+': '+fmt(en.value)+' '+en.unit));if(!dd.childNodes.length)dd.textContent='Not reported';dl.append(dd);card.append(dl);const actions=node('div',undefined,'zc-form-actions');actions.append(link('View original evidence →',href(r),'zc-record-link'),btn('Add research lead',()=>emit('research-lead',{record:r,reference:r.id,title:r.title,href:new URL(href(r),base).href,points,total,matched,unmatched})));card.append(actions);return card;}
function resetCases(){epoch++;cf.reset();cf.querySelector('button[type=submit]').disabled=false;e('zc-case-status').textContent='';e('zc-case-results').replaceChildren();}
cf.addEventListener('submit',async ev=>{ev.preventDefault();const q=query(),id=++epoch,status=e('zc-case-status'),out=e('zc-case-results'),button=cf.querySelector('button[type=submit]');out.replaceChildren();if(!q.practice&&!q.system){status.textContent='Select a practice or equipment system.';button.disabled=false;e('zc-match-practice').focus();return;}button.disabled=true;status.textContent='Loading public index and checking specified fields…';try{const [a,b]=await Promise.all([featured(),extra()]);if(id!==epoch)return;const rows=rank(a,b,q);status.textContent=rows.length.toLocaleString('en-US')+' eligible records out of '+(a.length+b.length).toLocaleString('en-US')+' searched. '+(rows.length>12?'Showing top 12. ':'')+'Matched points describe metadata only.';if(!rows.length){out.append(node('p','No matching record. Try another relevant field; absence from this library does not show that an action cannot work.','zc-empty'));return;}out.append(...rows.slice(0,12).map(render));}catch(_){if(id===epoch)status.textContent='The public index could not load. Retry, or browse the Action Library.';}finally{if(id===epoch)button.disabled=false;}});
e('zc-case-reset').onclick=resetCases;
const answer=k=>ff.querySelector('[name="zc-fit-'+k+'"]:checked')?.value||'unknown';
function updateMeasure(){fitEpoch++;e('zc-fit-result').replaceChildren();const m=measures[e('zc-fit-measure').value];e('zc-fit-questions').hidden=!m;if(m)for(const k of Object.keys(m.labels)){e('zc-fit-'+k+'-label').textContent=m.labels[k];ff.querySelector('[name="zc-fit-'+k+'"][value=unknown]').checked=true;}}
e('zc-fit-measure').onchange=updateMeasure;e('zc-fit-questions').onchange=()=>{fitEpoch++;e('zc-fit-result').replaceChildren()};e('zc-fit-reset').onclick=()=>{ff.reset();updateMeasure()};
ff.addEventListener('submit',async ev=>{ev.preventDefault();const id=++fitEpoch,key=e('zc-fit-measure').value,m=measures[key],out=e('zc-fit-result');out.replaceChildren();if(!m){out.append(node('p','Choose a screening path.'));return;}const state=Object.fromEntries(Object.keys(m.labels).map(k=>[k,answer(k)])),res=evaluateFit(key,state),panel=node('article',undefined,'zc-fit-output zc-fit-'+res.state);panel.append(node('span',{review:'Qualified review',request:'Gather evidence',refer:'Refer before proceeding',stop:'Stop / not established'}[res.state],'zc-fit-badge'),node('h3',res.message));const list=node('ul',undefined,'zc-gap-list');for(const[k,v]of Object.entries(state))if(v!=='yes')list.append(node('li',m.labels[k]+' — '+(v==='unknown'?'Unknown':'No')));if(list.childNodes.length)panel.append(node('h4','Open questions'),list);if(res.state!=='stop')panel.append(node('h4','Evidence to request'),node('p',m.request));panel.append(node('p',m.warning,'zc-fit-warning'));const actions=node('div',undefined,'zc-form-actions');actions.append(link('Read screening brief','practices/'+m.practice+'/'),link('Find related actions →','actions/?'+new URLSearchParams({practice:m.practice})));if(res.state!=='stop')actions.append(btn('Add evidence task',()=>emit('evidence-task',{measure:key,title:m.title,practice:m.practice,state,status:res.state,request:m.request,warning:m.warning})));if(res.state==='review')actions.append(btn('Open scenario calculator',()=>emit('calculator',{measure:key,title:m.title,practice:m.practice,state,status:res.state})));panel.append(actions);out.append(panel);try{const p=(await catalog()).get(m.practice);if(id===fitEpoch&&p){const note=node('details',undefined,'zc-explanation');note.append(node('summary','Catalog practice and limitations'),node('p',p.principle),node('p',p.applicability),node('p',p.minimumData),node('p',p.limitation));panel.append(note);}}catch(_){}});
const initial=new URLSearchParams(location.search);for(const k of keys.concat('cap')){const sel=e('zc-match-'+k),v=initial.get(k);if(v&&[...sel.options].some(o=>o.value===v))sel.value=v;}
const ref=initial.get('reference');if(ref&&/^[A-Z0-9-]{1,80}$/i.test(ref)){cf.prepend(node('p','Starting reference: '+ref+' (context only; no points awarded)','zc-muted'));}
if(location.hash==='#fit'&&initial.get('practice')){
 const practice=initial.get('practice'),matched=Object.entries(measures).find(([k,m])=>m.practice===practice);
 if(matched)e('zc-fit-measure').value=matched[0];
 else if([...e('zc-match-practice').options].some(o=>o.value===practice)){
   const note=node('p','This practice is outside the two initial fit-screening paths. Compare published cases and use your own engineering inputs instead. ','zc-muted');
   const next=node('a','Find related actions →');next.href=new URL('actions/?'+new URLSearchParams({practice}),base);note.append(next);ff.prepend(note);
 }
}
updateMeasure();

 document.querySelectorAll('#zc-case-form,#zc-fit-form').forEach(form=>{const gate=form.querySelector('[data-zc-gate]');if(gate)gate.disabled=false});
// One explicit transfer from the evidence library. Read IDs from this tab,
// resolve only against the public catalog, and never inherit source economics.
async function receiveSelected(){
 if(window.ZCExample)return;
 let list=[];const key='zc.transfer.public-evidence.v1',direct=['#plan','#roadmap'].includes(location.hash)&&initial.get('reference');
 try{const raw=sessionStorage.getItem(key);if(raw){const queued=JSON.parse(raw);if(Array.isArray(queued))list=queued;}}catch{}
 if(direct)list.push(direct);
 const wanted=new Set(list.filter(id=>typeof id==='string'&&/^[A-Za-z0-9_.-]{1,140}$/.test(id)).slice(0,50));if(!wanted.size)return;
 const note=e('zp-notice')||document.querySelector('#plan [role=status]');if(note)note.textContent='Loading selected public evidence…';let seen=[];
 const read=ev=>{seen=Array.isArray(ev.detail)?ev.detail:[]};document.addEventListener('zc:roadmap-rows',read);document.dispatchEvent(new Event('zc:roadmap-request'));
 try{let recs=(await featured()).filter(r=>wanted.has(r.id));if(recs.length<wanted.size)recs=recs.concat((await extra()).filter(r=>wanted.has(r.id)));
 let added=0;for(const r of recs){const h=new URL(href(r),base).href;if(seen.length>=500||seen.some(row=>row.source===h))continue;document.dispatchEvent(new CustomEvent('zc:add-measure',{detail:{title:r.title,system:r.system||'',source:h,notes:'Published reference '+r.id+'. Enter your own site assumptions; source estimates were not transferred.'}}));added++;}
 try{sessionStorage.removeItem(key)}catch{}
 if(direct){const cleaned=new URL(location.href);cleaned.searchParams.delete('reference');history.replaceState(history.state,'',cleaned.pathname+cleaned.search+cleaned.hash);}
 if(note)note.textContent=added?added+' public evidence '+(added===1?'reference':'references')+' added. Existing entries are kept; site values are not filled in.':recs.length?'Matching references are already in the plan or the plan limit was reached.':'This public reference was not found in the current library.';
 }catch{if(note)note.textContent='The selected public references could not load. Reload to retry; any prior shortlist was preserved.';}finally{document.removeEventListener('zc:roadmap-rows',read);}
}
receiveSelected();
})();

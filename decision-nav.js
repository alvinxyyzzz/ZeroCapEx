(() => {
 'use strict';
 const body=document.querySelector('.dw-body'),rail=document.querySelector('.dw-steps');
 if(!body||!rail)return;
 const ids=['discover','fit','calculate','finance','plan','scenario','roadmap'], by=id=>document.getElementById(id);
 const panes=ids.map(by), links=[...rail.querySelectorAll('[data-step]')];
 if(panes.some(x=>!x)||links.length!==4)return;
 const labels={discover:'Similar cases',fit:'Applicability',calculate:'Energy & carbon',finance:'Economics & OPEX',plan:'Action Plan',scenario:'MACC',roadmap:'Roadmap & scenarios'}, select=by('dw-task-select');
 const mobile=document.querySelector('.dw-mobile-nav'),mainFor=id=>id==='finance'?'calculate':id;
 const states=Object.create(null);let current=0,loading=false;
 const snap=(id,val)=>{const n=by(id);if(n&&n.textContent!==val)n.textContent=val;};
 const value=(id,label)=>{const items=[...by(id)?.querySelectorAll('.metric')||[]];const row=items.find(x=>x.querySelector('small')?.textContent.startsWith(label));return row?.querySelector('b')?.textContent||'Not established';};
 function info(){
   const energy=by('zc-method')?.value==='thermal'?value('zc-eng-result','Thermal reduction'):value('zc-eng-result','Electricity reduction'), carbon=value('zc-eng-result','Estimated emissions reduction'), pay=value('zc-fin-result','Simple payback');
   snap('dw-snap-energy',energy);snap('dw-snap-carbon',carbon);snap('dw-snap-pay',pay);
   const planCount=document.querySelectorAll('#zp-list .zp-row').length; snap('dw-snap-plan',planCount+' '+(planCount===1?'action':'actions'));
   const planStatus=by('zp-status')?.textContent||'';
   snap('dw-save-status',window.ZCExample?'Fictional example · temporary, never saved.':/saved local|saved only|plan saved/i.test(planStatus)?'Saved on this device.':/Tab storage unavailable/i.test(planStatus)?'Save on this device before leaving.':'Committed actions stay in this tab. Save on this device for later.');
   const caseCount=document.querySelectorAll('#zc-case-results .zc-match-card').length, caseStatus=by('zc-case-status')?.textContent||'';
   states.discover=caseCount?'Results available':/eligible records/.test(caseStatus)?'No matching cases':'Not started';
   const fit=by('zc-fit-result')?.querySelector('.zc-fit-output');
   states.fit=fit?.classList.contains('zc-fit-review')?'Qualified review':fit?.classList.contains('zc-fit-refer')?'Refer to site team':fit?.classList.contains('zc-fit-request')?'Evidence needed':fit?'Not established':'Not started';
   states.calculate=energy==='Not established'?'Needs inputs':'Scenario calculated';
   states.finance=pay==='Not established'?'Needs assumptions':'Scenario calculated';
   states.plan=planCount?planCount+' '+(planCount===1?'draft':'drafts'):'Empty';
   states.roadmap=by('zr-results')?.dataset.state||'Needs inputs';
   states.scenario=by('zp-macc')?.querySelector('svg')?'Curve available':'Awaiting review';
   for(const link of links){const n=link.querySelector('[data-state]');if(n)n.textContent=states[link.dataset.step]||'';}
   snap('dw-task-state',states[ids[current]]);
 }
 function offset(){
   const h=document.querySelector('header'),sticky=h&&['sticky','fixed'].includes(getComputedStyle(h).position);
   const compact=mobile&&getComputedStyle(mobile).display!=='none';return (sticky?h.getBoundingClientRect().height:0)+(compact?mobile.getBoundingClientRect().height:0)+12;
 }
 function position(){
   const task=by('dw-work-area');const top=Math.max(0,scrollY+task.getBoundingClientRect().top-offset());
   window.scrollTo({top,behavior:'instant'});
 }
 function show(index,opts={}){
   if(index<0||index>=ids.length)return;
   current=index;loading=true;document.documentElement.dataset.studioMode=index<2?'research':'planning';
   panes.forEach((p,i)=>{p.hidden=i!==index;});
   const id=ids[index],main=mainFor(id),research=index<2,calculator=id==='calculate'||id==='finance';
   links.forEach(a=>{if(a.dataset.step===main)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current');});
   select.value=research?'':main;mobile.hidden=research;
   for(const [nav,shown] of [[by('calculator-tabs'),calculator],[by('research-tabs'),research]]){if(!nav)continue;nav.hidden=!shown;for(const a of nav.querySelectorAll('a')){if(a.getAttribute('href')==='#'+id)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');}}
   const demo=Boolean(window.ZCExample),hint=by('zc94-hint'),bar=by('zc94-example'),open=by('zc94-open'),jump=by('zc94-jump');
   bar.hidden=research;const tips={plan:'Start with three separate measures at one fictional factory.',calculate:'Adjust the factory’s compressor use and see the effect on energy and emissions.',finance:'See how USD 1,000 upfront and USD 1,800 in annual net benefit determine payback.',scenario:'Compare three measures that save money, break even or cost money per tonne.',roadmap:'Move a project one year later and see when the factory misses its target.'};
   hint.replaceChildren();const lead=document.createElement('strong');lead.textContent=demo?'FICTIONAL EXAMPLE · ':'Worked example · ';hint.append(lead,document.createTextNode((tips[id]||'')+' '+(demo?'Changes are temporary. Close this tab to return to your plan.':'Opens separately; your plan stays untouched.')));
   if(!demo){open.href='?example=factory#'+id;open.textContent='Open worked example ↗';open.hidden=false;}else{open.hidden=true;open.style.display='none';}
   jump.hidden=!['scenario','roadmap'].includes(id);jump.onclick=()=>{const dest=by(id==='scenario'?'zp-macc':'zr-results');const target=id==='scenario'&&!dest.childElementCount?by('zp41-curve-empty'):dest;target.tabIndex=-1;target.focus({preventScroll:true});document.dispatchEvent(new CustomEvent('zc:go-to',{detail:target}));};
   const title=by('dw-title');if(title)title.textContent=research?'Action Library research.':'Decarbonization planning.';
   snap('dw-phase-label',research?'ACTION LIBRARY':'PLANNING STUDIO');
   snap('dw-phase-description',research?'Find comparable cases and screen evidence gaps. Add public research references into your action plan without copying historical savings.':'Build a portfolio, calculate savings, compare investments and model your pathway. All tools use the same action plan and your own facility assumptions.');
   const nav=document.querySelector('header nav[aria-label=Primary]');if(nav)for(const link of nav.querySelectorAll('a')){if(link.href.endsWith(research?'/actions/':'/workspace/'))link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');}
   snap('dw-task-index',({discover:'LIBRARY',fit:'LIBRARY',calculate:'02 / CALCULATORS',finance:'02 / CALCULATORS',plan:'01 / PLAN',scenario:'03 / MACC',roadmap:'04 / ROADMAP'})[id]);
   snap('dw-task-name',labels[id]);snap('dw-task-state',states[id]||'Not started');
   if(opts.focus){const h=panes[index].querySelector('h2');if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true});if(opts.deferFocus)requestAnimationFrame(()=>{if(current===index)h.focus({preventScroll:true});});}}
   if(typeof opts.restore==='number')window.scrollTo({top:opts.restore,behavior:'instant'});
   else if(opts.scroll)position();
   loading=false;info();
 }
 function fromHash(){const n=ids.indexOf(location.hash.slice(1));return n<0?ids.indexOf('plan'):n;}
 function go(index){
   if(index<0||loading)return;
   if(index!==current||location.hash!=='#'+ids[index]){
      history.replaceState({...history.state,dwY:scrollY},'');history.pushState({dwStep:ids[index]},'','#'+ids[index]);
   }
   show(index,{focus:true,scroll:true});
 }
 document.documentElement.classList.add('dw-focused');
 mobile.hidden=false;document.querySelector('.dw-taskbar').hidden=false;
 document.addEventListener('click',e=>{
   if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   const a=e.target.closest?.('a[href]');if(!a||a.hasAttribute('download')||(a.target&&a.target!=='_self'))return;
   const u=new URL(a.href,location.href);if(u.origin!==location.origin||u.pathname!==location.pathname||u.search!==location.search)return;
   const i=ids.indexOf(u.hash.slice(1));if(i===-1)return;e.preventDefault();go(i);
 },true);
 select.addEventListener('change',()=>go(ids.indexOf(select.value)));
 history.scrollRestoration='manual';
 window.addEventListener('popstate',e=>show(fromHash(),{focus:true,deferFocus:true,scroll:true,restore:e.state?.dwY}));
 window.addEventListener('hashchange',()=>{if(fromHash()!==current)show(fromHash(),{focus:true,deferFocus:true,scroll:true});});
 let pending=false;
 const obs=new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;info()});}});
 for(const id of ['zc-case-results','zc-case-status','zc-fit-result','zc-eng-result','zc-fin-result','zp-list','zp-macc','zp-status','zr-results']){
   const n=by(id);if(n)obs.observe(n,{subtree:true,childList:true,characterData:true});
 }
 document.addEventListener('zc:add-measure',()=>{
   const f=by('dw-feedback');f.hidden=false;f.textContent='Added to your Action Plan. Review its assumptions before modeling.';
   requestAnimationFrame(info);
 });
 document.addEventListener('zc:upsert-measure',()=>{const f=by('dw-feedback');f.hidden=false;f.textContent='Action Plan updated. MACC and Roadmap use the same row. Review overlaps before interpreting the portfolio.';requestAnimationFrame(info);});
 show(fromHash(),{scroll:false});
 // A direct bookmarked stage shouldn’t land on the previous, now hidden, stage.
 if(location.hash&&ids.includes(location.hash.slice(1)))requestAnimationFrame(()=>position());
})();

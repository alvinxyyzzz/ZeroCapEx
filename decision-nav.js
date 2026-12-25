(() => {
 'use strict';
 const body=document.querySelector('.dw-body'),rail=document.querySelector('.dw-steps');
 if(!body||!rail)return;
 const ids=['discover','fit','calculate','finance','plan','scenario','roadmap'], by=id=>document.getElementById(id);
 const panes=ids.map(by), links=ids.map(id=>rail.querySelector('[data-step="'+id+'"]'));
 if(panes.some(x=>!x)||links.some(x=>!x))return;
 const labels=links.map(x=>x.querySelector('strong').textContent), select=by('dw-task-select');
 const prev=by('dw-prev'),next=by('dw-next'),mobile=document.querySelector('.dw-mobile-nav');
 const states=Object.create(null);let current=0,loading=false;
 const snap=(id,val)=>{const n=by(id);if(n&&n.textContent!==val)n.textContent=val;};
 const value=(id,label)=>{const items=[...by(id)?.querySelectorAll('.metric')||[]];const row=items.find(x=>x.querySelector('small')?.textContent.startsWith(label));return row?.querySelector('b')?.textContent||'Not established';};
 function info(){
   const energy=value('zc-eng-result','Electricity reduction'), carbon=value('zc-eng-result','Estimated emissions reduction'), pay=value('zc-fin-result','Simple payback');
   snap('dw-snap-energy',energy);snap('dw-snap-carbon',carbon);snap('dw-snap-pay',pay);
   const planCount=document.querySelectorAll('#zp-list .zp-row').length; snap('dw-snap-plan',planCount+' '+(planCount===1?'action':'actions'));
   const planStatus=by('zp-status')?.textContent||'';
   snap('dw-save-status',/saved local|saved only|plan saved/i.test(planStatus)?'Saved on this device.':'Unsaved drafts will be lost on leaving or reloading.');
   const caseCount=document.querySelectorAll('#zc-case-results .zc-match-card').length, caseStatus=by('zc-case-status')?.textContent||'';
   states.discover=caseCount?'Results available':/eligible records/.test(caseStatus)?'No matching cases':'Not started';
   const fit=by('zc-fit-result')?.querySelector('.zc-fit-output');
   states.fit=fit?.classList.contains('zc-fit-review')?'Qualified review':fit?.classList.contains('zc-fit-refer')?'Refer to site team':fit?.classList.contains('zc-fit-request')?'Evidence needed':fit?'Not established':'Not started';
   states.calculate=energy==='Not established'?'Needs inputs':'Scenario calculated';
   states.finance=pay==='Not established'?'Needs assumptions':'Scenario calculated';
   states.plan=planCount?planCount+' '+(planCount===1?'draft':'drafts'):'Empty';
   states.roadmap=by('zr-results')?.dataset.state||'Needs inputs';
   states.scenario=by('zp-macc')?.querySelector('svg')?'Curve available':'Awaiting review';
   for(let i=0;i<ids.length;i++){const n=links[i].querySelector('[data-state]'); n.textContent=states[ids[i]];}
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
   current=index;loading=true;
   panes.forEach((p,i)=>{p.hidden=i!==index;});
   links.forEach((a,i)=>{if(i===index)a.setAttribute('aria-current','step');else a.removeAttribute('aria-current');});
   select.value=ids[index];snap('dw-task-index',String(index+1).padStart(2,'0')+' / '+String(ids.length).padStart(2,'0'));snap('dw-task-name',labels[index]);snap('dw-task-state',states[ids[index]]||'Not started');
   prev.hidden=index===0;next.hidden=index===ids.length-1;
   if(index>0){prev.href='#'+ids[index-1];prev.textContent='← '+labels[index-1];}
   if(index<ids.length-1){next.href='#'+ids[index+1];next.textContent='Next · '+labels[index+1]+' →';}
   if(opts.focus){const h=panes[index].querySelector('h2');if(h){h.setAttribute('tabindex','-1');h.focus({preventScroll:true});}}
   if(typeof opts.restore==='number')window.scrollTo({top:opts.restore,behavior:'instant'});
   else if(opts.scroll)position();
   loading=false;info();
 }
 function fromHash(){const n=ids.indexOf(location.hash.slice(1));return n<0?0:n;}
 function go(index){
   if(index<0||loading)return;
   if(index!==current||location.hash!=='#'+ids[index]){
      history.replaceState({...history.state,dwY:scrollY},'');history.pushState({dwStep:ids[index]},'','#'+ids[index]);
   }
   show(index,{focus:true,scroll:true});
 }
 document.documentElement.classList.add('dw-focused');
 mobile.hidden=false;document.querySelector('.dw-taskbar').hidden=false;document.querySelector('.dw-next').hidden=false;
 document.addEventListener('click',e=>{
   if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   const a=e.target.closest?.('a[href]');if(!a||a.hasAttribute('download')||(a.target&&a.target!=='_self'))return;
   const u=new URL(a.href,location.href);if(u.origin!==location.origin||u.pathname!==location.pathname||u.search!==location.search)return;
   const i=ids.indexOf(u.hash.slice(1));if(i===-1)return;e.preventDefault();go(i);
 },true);
 select.addEventListener('change',()=>go(ids.indexOf(select.value)));
 history.scrollRestoration='manual';
 window.addEventListener('popstate',e=>show(fromHash(),{focus:true,scroll:true,restore:e.state?.dwY}));
 window.addEventListener('hashchange',()=>{if(fromHash()!==current)show(fromHash(),{focus:true,scroll:true});});
 let pending=false;
 const obs=new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;info()});}});
 for(const id of ['zc-case-results','zc-case-status','zc-fit-result','zc-eng-result','zc-fin-result','zp-list','zp-macc','zp-status','zr-results']){
   const n=by(id);if(n)obs.observe(n,{subtree:true,childList:true,characterData:true});
 }
 document.addEventListener('zc:add-measure',()=>{
   const f=by('dw-feedback');f.hidden=false;f.textContent='Added to your action shortlist. Review its assumptions in Action shortlist.';
   requestAnimationFrame(info);
 });
 show(fromHash(),{scroll:false});
 // A direct bookmarked stage shouldn’t land on the previous, now hidden, stage.
 if(location.hash&&ids.includes(location.hash.slice(1)))requestAnimationFrame(()=>position());
})();

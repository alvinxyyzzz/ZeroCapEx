/* In-place portfolio editor, intentionally scoped to the Roadmap. The Action Plan store owns every row. */
(() => {
'use strict';
window.ZCRoadmapActions=({parent,rows,params,schedule,afterSchedule,E,button})=>{
 const store=window.ZCPortfolio,bar=E('div',null,'zr95-actions'),status=E('p','','zr95-status'),finder=E('div',null,'zr95-finder'),editor=E('form',null,'zr95-editor');
 status.setAttribute('role','status');finder.hidden=editor.hidden=true;editor.method='dialog';
 const add=button('+ Create site action',()=>open(null)),find=button('Find a library action',()=>{finder.hidden=!finder.hidden;find.setAttribute('aria-expanded',String(!finder.hidden));if(!finder.hidden)search.focus();});find.setAttribute('aria-expanded','false');
 bar.append(add,find);parent.append(bar,finder,editor,status);
 const label=E('label','Find an action by equipment, country, title or case ID','zr-field'),search=E('input'),hits=E('div',null,'zr95-hits'),msg=E('p','Enter two or more characters. Only the public reference is copied, never another factory’s savings.','zr-caption');search.type='search';search.maxLength=120;search.placeholder='e.g. chiller Taiwan';label.append(search);finder.append(label,msg,hits);msg.setAttribute('role','status');let epoch=0,timer;
 search.addEventListener('input',()=>{const seq=++epoch,q=search.value.trim();clearTimeout(timer);hits.replaceChildren();if(q.length<2){msg.textContent='Enter at least two characters.';return;}msg.textContent='Searching public evidence…';timer=setTimeout(async()=>{try{const res=await window.ZCRoadmapEvidence(q);if(seq!==epoch)return;msg.textContent=res.count?res.count.toLocaleString('en-US')+' matching records · showing '+res.rows.length+'. Use your own site values.':'No matching records. Try an equipment name or create a site action.';for(const r of res.rows){const box=E('div',null,'zr95-hit'),text=E('div');text.append(E('b',r.title),E('small',[r.id,r.country,r.system].filter(Boolean).join(' · ')));const prior=rows().find(x=>x.source===r.source);const pick=button(prior?'Edit linked action':'Use reference',()=>{const now=rows().find(x=>x.source===r.source);if(open(now||null,r)){finder.hidden=true;find.setAttribute('aria-expanded','false');}});box.append(text,pick);hits.append(box);}}catch{if(seq===epoch)msg.textContent='The public index did not load. Try searching again or create a site action below.';}},220);});
 const heading=E('h4'),intro=E('p','Use your site’s expected annual change at full operation, not a published factory’s estimate. Blank amounts mean unknown; zero is an explicit assumption.','zr-caption'),main=E('div',null,'zr-grid');editor.append(heading,intro,main);
 const inputs={},timing={};let id=null,dirty=false,lockedSource='',originalReview=false;
 function drawer(title,caption){const d=E('details',null,'zr95-fold'),s=E('summary',title),g=E('div',null,'zr-grid');d.append(s,E('p',caption,'zr-caption'),g);editor.append(d);return g;}
 function input(g,key){const base=document.getElementById('zp-form').elements[key],l=E('label',base.labels[0].textContent.trim(),'zr-field'),x=base.cloneNode(false);x.id='zr95-'+key;if(key==='overlapReview'){l.classList.add('zr-check');l.prepend(x);}else l.append(x);g.append(l);inputs[key]=x;return x;}
 for(const key of ['title','life','emissionT','energyKwh'])input(main,key);
 const when=E('div',null,'zr-grid');editor.append(E('h5','Implementation timing'),E('p','Dates can be left blank for a draft. A partial first year starts at completion; the base year is historical.','zr-caption'),when);
 for(const [k,title] of [['start','Start year'],['finish','Completion year'],['share','Completion-year savings (%)']]){const l=E('label',title,'zr-field'),i=E('input');i.type='number';i.step=k==='share'?'any':'1';i.min=k==='share'?'0':'1900';i.max=k==='share'?'100':'2200';i.id='zr95-'+k;l.append(i);when.append(l);timing[k]=i;}
 const costs=drawer('Investment & operating assumptions','Only needed for investment and cash-flow results. Amounts are in the measure’s stated currency; no FX conversion is assumed.');
 for(const k of ['currency','equipmentCapex','otherCapex','annualBenefit','recurringCost'])input(costs,k);
 const ref=drawer('Equipment, evidence & dependencies','Record the site basis and group competing actions with overlapping savings.');for(const k of ['system','source','overlap','notes'])input(ref,k);
 const reviewed=input(editor,'overlapReview');const controls=E('div',null,'zr95-actions'),submit=E('button','Save action','btn');submit.type='submit';const cancel=button('Cancel',()=>close(true));controls.append(submit,cancel);editor.append(controls);
 editor.addEventListener('input',ev=>{dirty=true;if(originalReview&&ev.target!==reviewed&&!Object.values(timing).includes(ev.target)){reviewed.checked=false;originalReview=false;}});
 function close(focus){editor.hidden=true;dirty=false;id=null;lockedSource='';if(focus)add.focus();}
 function open(r,origin){if(!editor.hidden&&dirty&&!confirm('Discard unsaved edits to the open action?'))return false;id=r?.planId||null;lockedSource=!r&&origin?origin.source:'';editor.reset();for(const d of editor.querySelectorAll('details'))d.open=false;
   const data=r||{title:origin?.title||'',source:origin?.source||'',system:origin?.system||'',notes:origin?'Public reference '+origin.id+'. Savings and costs are site assumptions.':'',currency:params().currency||''};
   for(const [k,i] of Object.entries(inputs)){if(i.type==='checkbox')i.checked=data[k]===true;else i.value=data[k]??'';}originalReview=reviewed.checked;
   const v=r?schedule()[r.planId]||{}:{};for(const k of Object.keys(timing))timing[k].value=v[k]??'';
   heading.textContent=r?'Edit site action':origin?'Adapt a published action':'Create a site action';submit.textContent=r?'Update action':'Add to roadmap';status.textContent='';
   editor.hidden=false;dirty=false;inputs.title.focus();return true;
 }
 editor.addEventListener('submit',ev=>{ev.preventDefault();const dates=Object.fromEntries(Object.entries(timing).map(([k,i])=>[k,i.value])),p=params();if(dates.start&&dates.finish&&+dates.finish<+dates.start){timing.finish.setCustomValidity('Completion cannot be before start.');timing.finish.reportValidity();timing.finish.setCustomValidity('');return;}
   if(p.base&&p.end&&+p.end>+p.base&&[dates.start,dates.finish].some(y=>y!==''&&(+y<=+p.base||+y>+p.end))){const i=timing[[dates.start,dates.finish].find(y=>y!==''&&(+y<=+p.base||+y>+p.end))===dates.start?'start':'finish'];i.setCustomValidity('Use a year after the baseline and no later than the target.');i.reportValidity();i.setCustomValidity('');return;}
   if(!id&&lockedSource&&rows().some(x=>x.source===lockedSource)){status.textContent='This reference already has an action. Reopen it to edit that row.';return;}
   const raw=Object.fromEntries(Object.entries(inputs).map(([k,i])=>[k,i.type==='checkbox'?i.checked:i.value]));const result=store.commitManual(raw,id);if(result.error){status.textContent=result.error;return;}
   schedule()[result.id]=dates;afterSchedule();close(false);status.textContent='Saved: '+raw.title+'. Action Plan and MACC use this same row. Check any held actions below.';add.focus({preventScroll:true});
 });
 return {open,include:(r,checked)=>store.setIncluded(r.planId,checked),review:(r,checked)=>store.reviewed(r.planId,checked)};
};
})();

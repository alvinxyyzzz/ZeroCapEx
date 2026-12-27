'use strict';
(function() {
 const fields=['title','system','source','notes','energyKwh','emissionT','currency','equipmentCapex','otherCapex','annualBenefit','recurringCost','life','overlap','overlapReview'];
 const numeric=['energyKwh','emissionT','equipmentCapex','otherCapex','annualBenefit','recurringCost','life'];
 const signed=v=>v===null||v===undefined||typeof v==='boolean'||String(v).trim()===''?null:(Number.isFinite(Number(v))?Number(v):null);
 const num=v=>{const n=signed(v);return n!==null&&n>=0?n:null};
 const clean=v=>String(v??'').slice(0,2000);
 const normalize=(x={})=>{
   const row=Object.fromEntries(fields.map(k=>[k,numeric.includes(k)?(['energyKwh','emissionT','annualBenefit'].includes(k)?signed(x[k]):num(x[k])):k==='overlapReview'?x[k]===true:clean(x[k])]));
   row.currency=row.currency.trim().toUpperCase();if(!/^[A-Z]{3}$/.test(row.currency))row.currency='';
   row.title=row.title.trim().slice(0,180); row.overlap=row.overlap.trim();
   row.include=x.include!==false;
   row.planId=typeof x.planId==='string'&&/^[a-zA-Z0-9_-]{8,80}$/.test(x.planId)?x.planId:(globalThis.crypto?.randomUUID?.()||('zc'+Date.now().toString(36)+Math.random().toString(36).slice(2)));return row;
 };
 function score(r,ccy,discount,conflict=false) {
   if(conflict)return {reason:'Multiple selected measures share an overlap group'};
   if(!r.overlapReview)return {reason:'Non-overlap review required'};
   if(r.currency!==ccy||!ccy)return {reason:'Scenario currency mismatch or missing'};
   if(discount===null||discount>100)return {reason:'Discount rate invalid'};
   if(numeric.filter(k=>k!=='energyKwh').some(k=>r[k]===null))return {reason:'Incomplete numerical inputs'};
   if(r.energyKwh!==null&&r.energyKwh<0)return {reason:'Adverse energy change (negative reduction): review separately'};
   if(!(r.life>0)||!(r.emissionT>0))return {reason:'Life and annual tCO₂e reduction must be positive'};
   const r0=discount/100,crf=r0===0?1/r.life:r0/(-Math.expm1(-r.life*Math.log1p(r0)));
   const upfront=r.equipmentCapex+r.otherCapex,net=r.annualBenefit-r.recurringCost,cost=upfront*crf-net,macc=cost/r.emissionT;
   const lifetimeT=r.emissionT*r.life, capitalPerT=upfront>0?upfront/lifetimeT:0,carbonPerCapital=upfront>0?1000*lifetimeT/upfront:null,payback=net>0?upfront/net:null;
   return [upfront,net,cost,macc,lifetimeT,capitalPerT].every(Number.isFinite)?{upfront,net,cost,macc,lifetimeT,capitalPerT,carbonPerCapital,payback}:{reason:'Values outside supported numerical range'};
 }
 const spreadsheetCell=v=>{
   if(v===null||v===undefined)return '""';
   let s=String(v);if(typeof v==='string'&&/^[\s\u0000-\u0020]*[=+\-@]|^[\t\r\n]/.test(s))s="'"+s;
   return '"'+s.replace(/"/g,'""')+'"';
 };
 if(typeof module!=='undefined'&&module.exports){module.exports={num,normalize,score,spreadsheetCell};return;}
 const by=id=>document.getElementById(id),form=by('zp-form');if(!form)return;
 const key='zerocapex.actionPlan.v1',list=by('zp-list'),status=by('zp-status'),macc=by('zp-macc'),curr=by('zp-scenario-currency'),discount=by('zp-discount');
 let rows=[],editing=-1;const tabKey='zerocapex.actionPlan.tab.v1';
 if(window.ZCExample){rows=window.ZCExample.rows.map(normalize);curr.value='USD';discount.value='0';status.textContent='Fictional example. Changes are temporary.';}else try{const draft=sessionStorage.getItem(tabKey);const data=JSON.parse(draft||localStorage.getItem(key)||'null');if(data&&Array.isArray(data.rows)){rows=data.rows.slice(0,500).filter(r=>r&&typeof r==='object').map(normalize).filter(r=>r.title);if(/^[A-Z]{3}$/.test(data.currency))curr.value=data.currency;if(num(data.discount)!==null&&num(data.discount)<=100)discount.value=data.discount;if(num(data.budget)!==null)by('zp-cap-budget').value=data.budget;if(num(data.payLimit)!==null)by('zp-pay-limit').value=data.payLimit;status.textContent=draft?'Working action plan restored in this tab.':'Saved local plan restored.';}}catch{}
 const fmt=v=>v===null||!Number.isFinite(v)?'Unknown':new Intl.NumberFormat('en-US',{maximumFractionDigits:2}).format(v);
 function E(tag,content,cls){const n=document.createElement(tag);if(content!==undefined)n.textContent=content;if(cls)n.className=cls;return n;}
 function button(label,fn,disabled=false){const n=E('button',label,'btn light');n.type='button';n.disabled=disabled;n.addEventListener('click',fn);return n;}
 function notice(text){status.textContent=text;}
 function stash(){if(window.ZCExample)return true;try{sessionStorage.setItem(tabKey,JSON.stringify({rows,currency:curr.value.toUpperCase(),discount:num(discount.value),budget:num(by('zp-cap-budget')?.value),payLimit:num(by('zp-pay-limit')?.value)}));return true;}catch{return false;}}
 function dirty(text){const kept=stash();notice(text+(window.ZCExample?' Example only; changes are not saved.':kept?' Working copy kept in this tab. Save on this device for later.':' Tab storage unavailable. Save on this device before leaving.'));render();}
 function reset(){editing=-1;form.reset();by('zp-save-row').textContent='Add action';by('zp-edit-summary').textContent='Add a measure manually';}
 function edit(i){editing=i;for(const k of fields){const input=form.elements[k];if(k==='overlapReview')input.checked=rows[i][k];else input.value=rows[i][k]??'';}by('zp-editor').open=true;by('zp-edit-summary').textContent='Edit action';by('zp-save-row').textContent='Update action';form.elements.title.focus();}
 function shift(i,d){if(i+d<0||i+d>=rows.length)return;reset();[rows[i],rows[i+d]]=[rows[i+d],rows[i]];dirty('Action reordered.');}
 function groups(selected){const count=new Map();for(const r of selected){const k=r.overlap.toLowerCase();if(k)count.set(k,(count.get(k)||0)+1);}return count;}
 function plot(valid,ccy,totalT){if(Number.isFinite(totalT)&&totalT>0)macc.append(window.ZCCharts.macc(valid,ccy,totalT));}
 function scenario(){
   const ccy=curr.value.trim().toUpperCase(),rate=num(discount.value),selected=rows.filter(r=>r.include),conflicts=groups(selected),valid=[],held=[];
   for(const r of selected){const s=score(r,ccy,rate,!!(r.overlap&&conflicts.get(r.overlap.toLowerCase())>1));(s.reason?held:valid).push({r,...s});}
   valid.sort((a,b)=>a.macc-b.macc);
   const sum=k=>valid.reduce((a,x)=>a+x[k],0),totalT=valid.reduce((a,x)=>a+x.r.emissionT,0),totalE=valid.every(x=>x.r.energyKwh!==null)?valid.reduce((a,x)=>a+x.r.energyKwh,0):null;
   const summary=by('zp-summary');summary.replaceChildren();
   for(const [label,value] of [['Included actions',valid.length+' / '+selected.length],['Annual emissions reduction',valid.length?fmt(totalT)+' tCO₂e':'Not available'],['Annual energy reduction',valid.length&&totalE!==null?fmt(totalE)+' kWh':'Not available'],['Upfront costs',valid.length?ccy+' '+fmt(sum('upfront')):'Not available'],['Annual net cash benefit',valid.length?ccy+' '+fmt(sum('net')):'Not available'],['Annualized portfolio cost',valid.length?ccy+' '+fmt(sum('cost')):'Not available']]){const n=E('div',undefined,'zp-metric');n.append(E('span',label),E('strong',value));summary.append(n);}
   const budget=num(by('zp-cap-budget')?.value),limit=num(by('zp-pay-limit')?.value),budgetInfo=by('zp-budget-status');if(budgetInfo){const over=budget!==null&&valid.length?sum('upfront')-budget:null,slow=limit===null?[]:valid.filter(x=>x.payback===null||x.payback>limit).map(x=>x.r.title);budgetInfo.textContent=(over===null?'Budget not established. ':over>0?'Upfront budget exceeded by '+ccy+' '+fmt(over)+'. ':'Remaining upfront budget: '+ccy+' '+fmt(-over)+'. ')+(held.length?'Held measures excluded; total is partial. ':'')+(slow.length?'Outside payback preference or unknown: '+slow.join('; '):limit!==null&&valid.length?'All included measures meet the payback preference.':'');}
   const h=by('zp-held');h.textContent=held.length?'Held out (not counted): '+held.map(x=>x.r.title+' — '+x.reason).join('; '):selected.length?'No selected actions held out. Review assumptions before use.':'No actions selected.';
   macc.replaceChildren();if(!valid.length)return;
   macc.append(E('h3','Marginal abatement cost curve'));
   macc.append(E('p','Sorted lowest cost per tonne first. Rectangle width is annual tCO₂e reduction; height is signed cost per tonne. A line on zero marks a break-even measure. Tap the chart or choose a measure for exact values.','zp-caption'));
   plot(valid,ccy,totalT);
   valid.forEach((x,i)=>{const item=E('article',undefined,'zp-macc-row');const info=E('div');info.append(E('strong',(i+1)+'. '+x.r.title),E('span',fmt(x.r.emissionT)+' tCO₂e/year','zp-caption'));info.append(E('span','Lifetime upfront '+ccy+'/tCO₂e: '+fmt(x.capitalPerT)+' · Lifetime kgCO₂e/'+ccy+': '+(x.carbonPerCapital===null?'No upfront spend (ratio N/A)':fmt(x.carbonPerCapital))+' · Simple payback: '+(x.payback===null?'Not established':fmt(x.payback)+' yr'),'zp-caption'));item.append(info,E('b',ccy+' '+fmt(x.macc)+'/tCO₂e'));macc.append(item);});
 }
 function render(){
   list.replaceChildren();
   by('zp-csv').disabled=!rows.length;
   const compare=document.querySelector('.zp41-next');if(compare)compare.hidden=!rows.length;
   if(!rows.length){const box=E('div',undefined,'zp-empty');box.append(E('h3','Start with a candidate measure'),E('p','Browse published cases, add your own action, or calculate site savings. All three paths build the same portfolio.'));const links=E('div',undefined,'zp-tools'),calc=E('a','Calculate site savings →','btn light');calc.href='#calculate';links.append(calc);box.append(links);list.append(box);}
   rows.forEach((r,i)=>{
     const item=E('article',undefined,'zp-row');const title=E('h3',r.title),sub=E('p',r.system||'Equipment not specified','zp-caption');if(r.source){try{const u=new URL(r.source,location.href),base=new URL(window.ZCDecision?.base||'./',location.href);if(u.origin===base.origin&&u.pathname.startsWith(base.pathname)&&(u.pathname.includes('/cases/')||u.pathname.includes('/archive/')||u.pathname.includes('/practices/'))){const a=E('a','Original evidence ↗');a.href=u.href;sub.append(document.createTextNode(' · '),a);}else sub.append(document.createTextNode(' · '+r.source));}catch{sub.append(document.createTextNode(' · '+r.source));}}item.append(title,sub);
     const vals=E('div',undefined,'zp-row-values');for(const [k,u] of [['energyKwh','kWh/yr'],['emissionT','tCO₂e/yr'],['equipmentCapex',r.currency+' equipment CAPEX'],['otherCapex',r.currency+' other upfront']])vals.append(E('span',fmt(r[k])+' '+u));item.append(vals);
     if(r.notes)item.append(E('p',r.notes,'zp-note'));
     item.append(E('p',(r.overlap?'Overlap group: '+r.overlap+' · ':'')+(r.overlapReview?'Non-overlap reviewed':'Needs non-overlap review'),'zp-caption'));
     const controls=E('div',undefined,'zp-tools'),label=E('label',undefined,'zp-check');const ck=E('input');ck.type='checkbox';ck.checked=r.include;ck.addEventListener('change',()=>{setIncluded(r.planId,ck.checked);});label.append(ck,document.createTextNode('Include in scenario'));
     controls.append(label,button('Quantify',()=>{if(document.dispatchEvent(new CustomEvent('zc:link-action',{detail:{...r},cancelable:true})))location.hash='calculate';}),button('Edit',()=>edit(i)),button('Move up',()=>shift(i,-1),i===0),button('Move down',()=>shift(i,1),i===rows.length-1),button('Remove',()=>{rows.splice(i,1);reset();dirty('Action removed.');}));item.append(controls);list.append(item);
   });scenario();document.dispatchEvent(new CustomEvent('zc:roadmap-rows',{detail:rows.map(r=>({...r}))}));
 }
 // Shared API: all editors write the same normalized records. Never use DOM clicks to emulate edits.
 function commitManual(raw,id=null){
   const r=normalize(raw),i=id===null?-1:rows.findIndex(x=>x.planId===id);
   if(!r.title)return {error:'Enter an action name.'};
   if(id!==null&&i<0)return {error:'This action was removed. Reopen an existing action or add a new one.'};
   if(i<0&&rows.length>=500)return {error:'Plan limit is 500 actions.'};
   if(i>=0){const old=rows[i];r.include=old.include;r.planId=old.planId;
     if(fields.some(k=>k!=='overlapReview'&&old[k]!==r[k]))rows.forEach(x=>x.overlapReview=false);rows[i]=r;
   }else{rows.forEach(x=>x.overlapReview=false);rows.push(r);}
   dirty('Action saved to current session.');return {id:r.planId};
 }
 function setIncluded(id,include){const r=rows.find(x=>x.planId===id);if(!r||r.include===include)return;r.include=include;rows.forEach(x=>x.overlapReview=false);dirty('Scenario selection changed; please review overlaps.');}
 function reviewed(id,checked){const r=rows.find(x=>x.planId===id);if(!r||r.overlapReview===checked)return;r.overlapReview=checked;dirty('Overlap review updated.');}
 window.ZCPortfolio=Object.freeze({commitManual,setIncluded,reviewed});
 form.addEventListener('submit',e=>{e.preventDefault();const raw=Object.fromEntries(new FormData(form));raw.overlapReview=form.elements.overlapReview.checked;const saved=commitManual(raw,editing<0?null:rows[editing]?.planId);if(saved.error){notice(saved.error);return;}reset();by('zp-editor').open=false;});
 by('zp-cancel').addEventListener('click',()=>{reset();by('zp-editor').open=false;});
 document.addEventListener('zc:add-measure',e=>{if(!e.detail)return;const r=normalize(e.detail);if(!r.title)return;if(rows.length>=500){notice('Plan limit is 500 actions.');return;}r.overlapReview=false;rows.forEach(x=>x.overlapReview=false);rows.push(r);reset();dirty('Added '+r.title+' to current session. Review its assumptions.');});
 document.addEventListener('zc:upsert-measure',e=>{const r=normalize(e.detail||{});if(!r.title)return;const i=rows.findIndex(x=>x.planId===r.planId);if(i<0&&rows.length>=500){notice('Plan limit is 500 actions.');return;}rows.forEach(x=>x.overlapReview=false);r.overlapReview=false;if(i>=0){r.include=rows[i].include;rows[i]=r;}else rows.push(r);reset();dirty(i>=0?'Linked calculator action updated.':'Linked calculator action added.');});
 curr.addEventListener('input',()=>{stash();scenario()});discount.addEventListener('input',()=>{stash();scenario()});by('zp-cap-budget')?.addEventListener('input',()=>{stash();scenario()});by('zp-pay-limit')?.addEventListener('input',()=>{stash();scenario()});
 by('zp-local-save').addEventListener('click',()=>{if(window.ZCExample)return;try{localStorage.setItem(key,JSON.stringify({rows,currency:curr.value.toUpperCase(),discount:num(discount.value),budget:num(by('zp-cap-budget')?.value),payLimit:num(by('zp-pay-limit')?.value)}));stash();notice('Plan saved only in this browser.');}catch{notice('Could not save locally. Use Export CSV or keep this tab open.');}});
 by('zp-clear').addEventListener('click',()=>{if(window.ZCExample){if(confirm('Clear the fictional example actions for this visit?')){rows=[];reset();render();notice('Example cleared; your own plan is unchanged.');}return;}if(confirm('Clear every action and remove this device’s saved plan?')){rows=[];reset();try{localStorage.removeItem(key);sessionStorage.removeItem(tabKey);}catch{notice('Session cleared. Local saved data could not be removed.');render();return;}notice('Plan cleared from this browser.');render();}});
 by('zp-csv').addEventListener('click',()=>{if(!rows.length){notice('Add an action before exporting.');return;}const cols=[...fields,'include'];const body=[cols.map(spreadsheetCell).join(','),...rows.map(r=>cols.map(k=>spreadsheetCell(r[k])).join(','))].join('\r\n');const url=URL.createObjectURL(new Blob(['\ufeff'+body],{type:'text/csv;charset=utf-8'})),a=E('a');a.href=url;a.download='ZeroCapEx-action-plan.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);notice('CSV export requested by you.');});
 document.addEventListener('zc:roadmap-request',()=>document.dispatchEvent(new CustomEvent('zc:roadmap-rows',{detail:rows.map(r=>({...r}))})));
 render();

 document.querySelectorAll('#zp-form').forEach(form=>{const gate=form.querySelector('[data-zc-gate]');if(gate)gate.disabled=false});
})();

(() => {
'use strict';
const finite=n=>typeof n==='number'&&Number.isFinite(n);
const known=(...nums)=>nums.every(finite), safe=n=>finite(n)?n:null;
function parse(s,max=Infinity,min=0){if(s==null||(typeof s==='string'&&!s.trim()))return null;const n=Number(s);return Number.isFinite(n)&&n>=min&&n<=max?n:null}
function engineering(x){
 let baseline=null,scenario=null;
 if(x.method==='lighting'){
  if(known(x.power,x.baseHours,x.afterHours)&&x.baseHours<=8784&&x.afterHours<=8784){baseline=safe(x.power*x.baseHours);scenario=safe(x.power*x.afterHours)}
 }else if(known(x.baseline,x.scenario)){const f=x.method==='thermal'&&x.thermalBasis==='quantity'?(x.conversion>0&&String(x.quantityUnit||'').trim()?x.conversion:null):x.unit==='MWh'?1000:1;if(f!==null){baseline=safe(x.baseline*f);scenario=safe(x.scenario*f)}}
 const resourceKwh=x.matched&&known(baseline,scenario)?safe(baseline-scenario):null,energyKwh=x.method==='thermal'?(resourceKwh===null?null:0):resourceKwh,
 electricalBenefit=known(resourceKwh,x.tariff)?safe(resourceKwh*x.tariff):null,
 emissionT=known(resourceKwh,x.factor)?safe(resourceKwh*x.factor/1000):null;
 return {baseline,scenario,energyKwh,resourceKwh,electricalBenefit,emissionT};
}
function economics(x,e){
 const investment=known(x.equipment,x.other)?safe(x.equipment+x.other):null,
 annualBenefit=known(e.electricalBenefit,x.benefits)?safe(e.electricalBenefit+x.benefits):null,
 net=known(annualBenefit,x.recurring)?safe(annualBenefit-x.recurring):null,
 payback=known(investment,net)&&net>0?safe(investment/net):null;
 return {investment,annualBenefit,net,payback}
}
if(typeof module==='object'&&module.exports){module.exports={parse,engineering,economics};return;}
const d=document,el=id=>d.getElementById('zc-'+id);if(!el('calc-form'))return;
const get=(id,max=Infinity,min=0)=>parse(el(id).value,max,min),txt=id=>el(id).value.trim(),fm=new Intl.NumberFormat('en-US',{maximumSignificantDigits:7});
const notes={thermal:'Compare equivalent annual fuel / steam service using the same carrier and energy basis. For a physical quantity, provide a documented kWh per unit conversion (consistent LHV/HHV or steam enthalpy basis). Fuel switching between carriers needs separate boundary-matched calculations. Do not treat thermal savings as purchased electricity savings.',energy:'Compare equivalent annual totals or documented engineering estimates; document annualization and assumptions.',lighting:'Electricity = documented input power × operating hours. Use the same lighting power and required service. If power also changes, use annual electricity. Review safety and lighting quality with site staff.',air:'Use comparable compressor-system electricity estimates or meter values. Leak counts or airflow alone do not establish savings; ask the responsible engineer for load, service and baseline evidence. Do not alter pressure or controls.'};
function fields(){const m=txt('method'),thermal=m==='thermal',quantity=thermal&&txt('thermal-basis')==='quantity';el('light-fields').hidden=m!=='lighting';el('energy-fields').hidden=m==='lighting';el('thermal-fields').hidden=!thermal;el('energy-unit').closest('label').hidden=quantity;el('quantity-unit').closest('label').hidden=!quantity;el('conversion').closest('label').hidden=!quantity;el('base-label').textContent=quantity?'Baseline annual quantity':thermal?'Baseline annual thermal energy':'Baseline annual electricity';el('after-label').textContent=quantity?'Scenario annual quantity':thermal?'Scenario annual thermal energy':'Scenario annual electricity';el('tariff-label').textContent=thermal?'Energy charge (currency/kWh thermal basis)':'Electricity tariff (currency/kWh)';el('factor-label').textContent=thermal?'Emissions factor (kg CO₂e/kWh thermal basis)':'Electricity emissions factor (kg CO₂e/kWh)';el('method-note').textContent=notes[m]}
function values(){
 const x={evidenceMode:txt('evidence-mode'),method:txt('method'),thermalBasis:txt('thermal-basis'),conversion:get('conversion'),quantityUnit:txt('quantity-unit'),carrier:txt('carrier'),unit:txt('energy-unit'),baseline:get('base'),scenario:get('after'),power:get('power'),baseHours:get('base-hours',8784),afterHours:get('after-hours',8784),matched:el('matched').checked,tariff:get('tariff'),factor:get('factor'),equipment:get('equipment'),other:get('other'),benefits:get('benefits'),recurring:get('recurring'),life:get('life',100,.01),currency:txt('currency')};
 const relevant=x.method==='lighting'?['power','base-hours','after-hours']:x.method==='thermal'&&x.thermalBasis==='quantity'?['base','after','conversion']:['base','after'];
 const errors=[...relevant,'tariff','factor','equipment','other','benefits','recurring','life'].filter(id=>{const b=el(id);return b.validity.badInput||(b.value!==''&&(!b.validity.valid||!finite(Number(b.value))))});
 if(errors.length)return {x,error:'Correct invalid numbers. Use nonnegative finite entries, hours ≤ 8,784 and lifespan 0.01–100 years.'};
 const e=engineering(x),f=economics(x,e);return {x,e,f};
}
function metric(parent,label,n,unit){const box=d.createElement('div');box.className='metric';const name=d.createElement('small'),value=d.createElement('b');name.textContent=label;value.textContent=finite(n)?fm.format(n)+' '+unit:'Not established';box.append(name,value);parent.append(box)}
function render(){
 const v=values(),{x,e,f,error}=v,eng=el('eng-result'),fin=el('fin-result');eng.replaceChildren();fin.replaceChildren();el('calc-message').textContent=error||(!x.matched?'Confirm comparable annual boundary and service to calculate savings.':'');if(error)return v;
 metric(eng,x.method==='thermal'?'Baseline thermal energy':'Baseline electricity',e.baseline,'kWh/year');metric(eng,x.method==='thermal'?'Scenario thermal energy':'Scenario electricity',e.scenario,'kWh/year');metric(eng,x.method==='thermal'?'Thermal reduction (+) / increase (−)':'Electricity reduction (+) / increase (−)',e.resourceKwh,'kWh/year');metric(eng,'Estimated energy charge benefit',e.electricalBenefit,x.currency+'/year');metric(eng,'Estimated emissions reduction',e.emissionT,'tCO₂e/year');
 metric(fin,'Total upfront costs',f.investment,x.currency);metric(fin,'Total annual benefits',f.annualBenefit,x.currency+'/year');metric(fin,'Net annual cash benefit',f.net,x.currency+'/year');metric(fin,'Simple payback',f.payback,'years');
 if(known(f.investment,f.net)&&f.net<=0)el('calc-message').textContent='Simple payback is not meaningful when net annual benefit is zero or negative.';
 return v
}
el('method').addEventListener('change',()=>{fields();render()});el('thermal-basis').addEventListener('change',()=>{fields();render()});
[el('calc-form'),el('finance-form')].forEach(form=>{form.addEventListener('submit',e=>{e.preventDefault();render()});form.addEventListener('input',render);form.addEventListener('change',render)});
let linkedPlanId=null,linkedAction=null,calculatorDirty=false;
const put=(id,value)=>{el(id).value=value??'';};
for(const f of [el('calc-form'),el('finance-form')])f.addEventListener('input',()=>{calculatorDirty=true});
function linkMessage(){const n=el('linked-context');if(!n)return;n.hidden=!linkedAction;n.textContent=linkedAction?'Quantifying an existing action: '+linkedAction.title+'. This updates the same Action Plan row; its original evidence is retained. Unknown calculated fields keep any existing values.':'';}
el('calc-reset').onclick=()=>{linkedPlanId=null;linkedAction=null;calculatorDirty=false;linkMessage();el('add-scenario').textContent='Add scenario to action plan →';el('calc-form').reset();el('finance-form').reset();fields();render()};
d.addEventListener('zc:link-action',ev=>{
 const r=ev.detail;if(!r||!r.planId||!r.title){ev.preventDefault();return;}
 if(linkedPlanId===r.planId)return;
 if(calculatorDirty&&!confirm('Switching actions clears the current uncommitted calculator inputs. Continue?')){ev.preventDefault();return;}
 el('calc-form').reset();el('finance-form').reset();
 linkedPlanId=r.planId;linkedAction={...r};calculatorDirty=false;
 put('measure-title',r.title);const sys=String(r.system||'').toLowerCase();
 if(/compressed air|air compressor/.test(sys))put('method','air');
 else if(/lighting/.test(sys))put('method','lighting');
 else if(/steam|boiler|thermal|fuel oil|natural gas/.test(sys))put('method','thermal');
 if(r.currency&&[...el('currency').options].some(o=>o.value===r.currency))put('currency',r.currency);
 for(const [id,v] of Object.entries({equipment:r.equipmentCapex,other:r.otherCapex,recurring:r.recurringCost,life:r.life,overlap:r.overlap}))put(id,v);
 el('add-scenario').textContent='Update linked action →';linkMessage();fields();render();
});
el('add-scenario').onclick=()=>{
 const {x,e,f,error}=render();if(error)return;const title=txt('measure-title');if(!title){el('calc-message').textContent='Name this measure before adding it.';el('measure-title').focus();return;}
 if(linkedAction&&['equipmentCapex','otherCapex','annualBenefit','recurringCost'].some(k=>linkedAction[k]!==null&&linkedAction[k]!==undefined)&&linkedAction.currency!==x.currency){el('calc-message').textContent='Existing monetary amounts have a different or missing currency. Edit the action currency and amounts explicitly in Action Plan before converting this scenario.';return;}
 if(!linkedPlanId)linkedPlanId=globalThis.crypto?.randomUUID?.()||('zc'+Date.now().toString(36)+Math.random().toString(36).slice(2));
 const calcDetail={planId:linkedPlanId,title,system:x.method==='thermal'?(x.carrier||'Fuel / steam / thermal'):({energy:'Electricity',lighting:'Lighting',air:'Compressed air'})[x.method],source:x.evidenceMode==='engineering'?'User-supplied engineering inputs (not independently verified)':'User-supplied screening scenario',notes:(txt('boundary')||'Boundary not documented')+' | '+notes[x.method]+(x.method==='thermal'?' | Thermal energy change: '+(e.resourceKwh??'unknown')+' kWh/year; carrier: '+(x.carrier||'not specified')+'; conversion basis: '+(x.thermalBasis==='quantity'?(x.conversion??'unknown')+' kWh/'+(x.quantityUnit||'?'):'direct energy input'):'')+' | Tariff reference: '+(txt('tariff-source')||'Not documented')+' | Factor reference/year/basis: '+(txt('factor-source')||'Not documented'),energyKwh:e.energyKwh,emissionT:e.emissionT,currency:x.currency,equipmentCapex:x.equipment,otherCapex:x.other,annualBenefit:f.annualBenefit,recurringCost:x.recurring,life:x.life,overlap:txt('overlap')};
 if(linkedAction){
   const prior=linkedAction;calcDetail.system=prior.system||calcDetail.system;calcDetail.source=prior.source||calcDetail.source;
   const prefix=String(prior.notes||'').split(' | Calculator assessment: ')[0];calcDetail.notes=(prefix?prefix+' | Calculator assessment: ':'')+calcDetail.notes;
   for(const k of ['energyKwh','emissionT','equipmentCapex','otherCapex','annualBenefit','recurringCost','life'])if(calcDetail[k]===null&&prior[k]!==null&&prior[k]!==undefined)calcDetail[k]=prior[k];
 }
 d.dispatchEvent(new CustomEvent('zc:upsert-measure',{detail:calcDetail}));calculatorDirty=false;
 el('add-scenario').textContent='Update linked action →';el('calc-message').textContent='Linked action updated. MACC and Roadmap use the same row; review overlap after changes. Unknown values remain blank.';
};
d.addEventListener('zc:roadmap-rows',ev=>{if(!linkedAction||!Array.isArray(ev.detail))return;const found=ev.detail.find(x=>x.planId===linkedPlanId);if(found){linkedAction={...found};linkMessage();}else{linkedAction=null;linkedPlanId=null;linkMessage();el('add-scenario').textContent='Add scenario to action plan →';}});
d.addEventListener('zc:choose-method',e=>{const m=typeof e.detail==='string'?e.detail:e.detail?.method;const map={AIR_LEAK:'air',LIGHT_HOURS:'lighting'};if(map[m]){el('method').value=map[m];fields();render()}});
if(window.ZCExample){
 const r=window.ZCExample.rows[0];linkedAction={...r};linkedPlanId=r.planId;
 for(const [id,val] of Object.entries({'measure-title':r.title,method:'air','energy-unit':'kWh',base:100000,after:80000,tariff:0.10,factor:0.50,currency:'USD',equipment:1000,other:0,recurring:200,life:5,benefits:0,boundary:'Fictional matched annual compressor service','tariff-source':'Illustrative only','factor-source':'Illustrative only'}))put(id,val);
 el('matched').checked=true;el('add-scenario').textContent='Update linked action →';linkMessage();
}
fields();render();

 document.querySelectorAll('#zc-calc-form,#zc-finance-form').forEach(form=>{const gate=form.querySelector('[data-zc-gate]');if(gate)gate.disabled=false});
})();

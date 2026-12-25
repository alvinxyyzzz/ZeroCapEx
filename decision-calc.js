(() => {
'use strict';
const finite=n=>typeof n==='number'&&Number.isFinite(n);
const known=(...nums)=>nums.every(finite), safe=n=>finite(n)?n:null;
function parse(s,max=Infinity,min=0){if(s==null||(typeof s==='string'&&!s.trim()))return null;const n=Number(s);return Number.isFinite(n)&&n>=min&&n<=max?n:null}
function engineering(x){
 let baseline=null,scenario=null;
 if(x.method==='lighting'){
  if(known(x.power,x.baseHours,x.afterHours)&&x.baseHours<=8784&&x.afterHours<=8784){baseline=safe(x.power*x.baseHours);scenario=safe(x.power*x.afterHours)}
 }else if(known(x.baseline,x.scenario)){const f=x.unit==='MWh'?1000:1;baseline=safe(x.baseline*f);scenario=safe(x.scenario*f)}
 const energyKwh=x.matched&&known(baseline,scenario)?safe(baseline-scenario):null,
 electricalBenefit=known(energyKwh,x.tariff)?safe(energyKwh*x.tariff):null,
 emissionT=known(energyKwh,x.factor)?safe(energyKwh*x.factor/1000):null;
 return {baseline,scenario,energyKwh,electricalBenefit,emissionT};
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
const notes={energy:'Compare equivalent annual totals or documented engineering estimates; document annualization and assumptions.',lighting:'Electricity = documented input power × operating hours. Use the same lighting power and required service. If power also changes, use annual electricity. Review safety and lighting quality with site staff.',air:'Use comparable compressor-system electricity estimates or meter values. Leak counts or airflow alone do not establish savings; ask the responsible engineer for load, service and baseline evidence. Do not alter pressure or controls.'};
function fields(){const m=txt('method');el('light-fields').hidden=m!=='lighting';el('energy-fields').hidden=m==='lighting';el('method-note').textContent=notes[m]}
function values(){
 const x={method:txt('method'),unit:txt('energy-unit'),baseline:get('base'),scenario:get('after'),power:get('power'),baseHours:get('base-hours',8784),afterHours:get('after-hours',8784),matched:el('matched').checked,tariff:get('tariff'),factor:get('factor'),equipment:get('equipment'),other:get('other'),benefits:get('benefits'),recurring:get('recurring'),life:get('life',100,.01),currency:txt('currency')};
 const relevant=x.method==='lighting'?['power','base-hours','after-hours']:['base','after'];
 const errors=[...relevant,'tariff','factor','equipment','other','benefits','recurring','life'].filter(id=>{const b=el(id);return b.validity.badInput||(b.value!==''&&(!b.validity.valid||!finite(Number(b.value))))});
 if(errors.length)return {x,error:'Correct invalid numbers. Use nonnegative finite entries, hours ≤ 8,784 and lifespan 0.01–100 years.'};
 const e=engineering(x),f=economics(x,e);return {x,e,f};
}
function metric(parent,label,n,unit){const box=d.createElement('div');box.className='metric';const name=d.createElement('small'),value=d.createElement('b');name.textContent=label;value.textContent=finite(n)?fm.format(n)+' '+unit:'Not established';box.append(name,value);parent.append(box)}
function render(){
 const v=values(),{x,e,f,error}=v,eng=el('eng-result'),fin=el('fin-result');eng.replaceChildren();fin.replaceChildren();el('calc-message').textContent=error||(!x.matched?'Confirm comparable annual boundary and service to calculate savings.':'');if(error)return v;
 metric(eng,'Baseline electricity',e.baseline,'kWh/year');metric(eng,'Scenario electricity',e.scenario,'kWh/year');metric(eng,'Electricity reduction (+) / increase (−)',e.energyKwh,'kWh/year');metric(eng,'Estimated energy charge benefit',e.electricalBenefit,x.currency+'/year');metric(eng,'Estimated emissions reduction',e.emissionT,'tCO₂e/year');
 metric(fin,'Total upfront costs',f.investment,x.currency);metric(fin,'Total annual benefits',f.annualBenefit,x.currency+'/year');metric(fin,'Net annual cash benefit',f.net,x.currency+'/year');metric(fin,'Simple payback',f.payback,'years');
 if(known(f.investment,f.net)&&f.net<=0)el('calc-message').textContent='Simple payback is not meaningful when net annual benefit is zero or negative.';
 return v
}
el('method').addEventListener('change',()=>{fields();render()});
[el('calc-form'),el('finance-form')].forEach(form=>{form.addEventListener('submit',e=>{e.preventDefault();render()});form.addEventListener('input',render);form.addEventListener('change',render)});
el('calc-reset').onclick=()=>{el('calc-form').reset();el('finance-form').reset();fields();render()};
el('add-scenario').onclick=()=>{
 const {x,e,f,error}=render();if(error)return;const title=txt('measure-title');if(!title){el('calc-message').textContent='Name this measure before adding it.';el('measure-title').focus();return;}
 d.dispatchEvent(new CustomEvent('zc:add-measure',{detail:{title,system:({energy:'Electricity',lighting:'Lighting',air:'Compressed air'})[x.method],source:'User-supplied screening scenario',notes:(txt('boundary')||'Boundary not documented')+' | '+notes[x.method]+' | Tariff reference: '+(txt('tariff-source')||'Not documented')+' | Factor reference/year/basis: '+(txt('factor-source')||'Not documented'),energyKwh:e.energyKwh,emissionT:e.emissionT,currency:x.currency,equipmentCapex:x.equipment,otherCapex:x.other,annualBenefit:f.annualBenefit,recurringCost:x.recurring,life:x.life,overlap:txt('overlap')}}));
 el('calc-message').textContent='Scenario draft sent to action plan. Unknown values remain blank.';
};
d.addEventListener('zc:choose-method',e=>{const m=typeof e.detail==='string'?e.detail:e.detail?.method;const map={AIR_LEAK:'air',LIGHT_HOURS:'lighting'};if(map[m]){el('method').value=map[m];fields();render()}});
fields();render();

 document.querySelectorAll('#zc-calc-form,#zc-finance-form').forEach(form=>{const gate=form.querySelector('[data-zc-gate]');if(gate)gate.disabled=false});
})();

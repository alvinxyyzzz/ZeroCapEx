/* Layout refinement only. Core decision-plan.js remains the source of state. */
(() => {
 'use strict';
 const list=document.getElementById('zp-list'), macc=document.getElementById('zp-macc'); if(!list||!macc)return;
 const count=document.getElementById('zp41-count'), selection=document.getElementById('zp41-selection'), empty=document.getElementById('zp41-curve-empty');
 const refresh=()=>{
  const rows=[...list.querySelectorAll('.zp-row')];
  const selected=rows.filter(r=>r.querySelector('.zp-check input')?.checked).length;
  if(count)count.textContent=rows.length+(rows.length===1?' action':' actions');
  if(selection)selection.textContent=selected+' selected for scenario';
  for(const row of rows){
   const c=row.querySelector('.zp-check input');row.classList.toggle('zp41-selected',Boolean(c?.checked));
   const controls=row.querySelector('.zp-tools');
   if(!controls||controls.hasAttribute('data-zp41'))continue;
   // Style controls as quiet secondary tools, with named accessible buttons unchanged.
   controls.setAttribute('data-zp41','true');
   for(const btn of controls.querySelectorAll('button'))if(btn.textContent==='Remove')btn.classList.add('zp41-remove');
  }
  if(empty)empty.hidden=Boolean(macc.querySelector('.zp-macc-row'));
  const chart=macc.querySelector('.zp-macc-svg');if(chart&&!chart.closest('.zc94-plot')&&!chart.parentElement.classList.contains('zp41-chart-viewport')){
   const frame=document.createElement('div');frame.className='zp41-chart-viewport';frame.setAttribute('role','region');frame.setAttribute('aria-label','Marginal abatement curve, scroll horizontally on small screens');frame.tabIndex=0;
   chart.before(frame);frame.append(chart);
  }
 };
 let pending=false;const schedule=()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;refresh()})}};
 const observer=new MutationObserver(schedule);observer.observe(list,{childList:true,subtree:true});observer.observe(macc,{childList:true,subtree:true});
 refresh();
})();

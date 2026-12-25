'use strict';
(() => {
 const form=document.getElementById('practice-discover');
 const back=document.getElementById('practice-back');
 const params=new URLSearchParams(location.search);
 const known=new Set(['air','heat','electric','cooling','operations']);
 // A return URL is built locally from two bounded filter values, never copied
 // from an untrusted URL or storage. Native links and history continue to work.
 const clean=s=>(s||'').slice(0,160);
 if(back){
   const u=new URL(back.href);
   const q=clean(params.get('fromQuery')), c=params.get('fromCategory')||'';
   if(q)u.searchParams.set('q',q);
   if(known.has(c))u.searchParams.set('category',c);
   back.href=u.href;
   return;
 }
 if(!form)return;
 const q=document.getElementById('practice-query'),ct=document.getElementById('practice-category'),status=document.getElementById('practice-status'),empty=document.getElementById('practice-empty');
 const groups=[...document.querySelectorAll('.practice-group')];
 const normalize=s=>s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[-–—_/]/g,' ');
 const aliases=[[/空壓機|空壓|壓縮空氣|压缩空气|空压/g,'compressed air'],[/照明|燈具|灯具/g,'lighting'],[/蒸汽|蒸氣/g,'steam'],[/鍋爐|锅炉/g,'boiler'],[/水泵|幫浦/g,'pump'],[/洩漏|泄漏|漏氣|漏气/g,'leak'],[/馬達|马达/g,'motor']];
 const expand=s=>{for(const [pattern,value] of aliases)s=s.replace(pattern,' '+value+' ');return normalize(s)};
 const cards=[...document.querySelectorAll('.practice-card')].map(card=>({card,link:card.querySelector('h3 a'),text:normalize(card.textContent),original:card.querySelector('h3 a').href}));
 const apply=(sync=true)=>{
  const query=clean(q.value.trim()), category=ct.value, terms=expand(query).split(/\s+/).filter(Boolean);
  let count=0;
  for(const item of cards){
   const match=(!category||item.card.dataset.group===category)&&terms.every(term=>item.text.includes(term)||(term.length>3&&term.endsWith('s')&&item.text.includes(term.slice(0,-1))));
   item.card.hidden=!match;if(match)count++;
   const next=new URL(item.original);
   if(query)next.searchParams.set('fromQuery',query);
   if(category)next.searchParams.set('fromCategory',category);
   item.link.href=next.href;
  }
  for(const g of groups){
   const n=g.querySelectorAll('.practice-card:not([hidden])').length;g.hidden=!n;
   g.querySelector('.practice-group-count').textContent=n?(n+' '+(n===1?'brief':'briefs')):'0 briefs';
   const jump=document.querySelector('.practice-jumps a[href="#'+g.id+'"]');if(jump) {jump.hidden=!n;jump.querySelector('span').textContent=n;}
  }
  status.textContent=count+' of '+cards.length+' practice briefs';
  empty.hidden=count!==0;
  if(sync){
   const next=new URL(location.href);query?next.searchParams.set('q',query):next.searchParams.delete('q');category?next.searchParams.set('category',category):next.searchParams.delete('category');
   // A filter may hide the current fragment. Clear only obsolete fragment.
   const target=next.hash.slice(1);if(target){const dest=document.getElementById(target);if(dest&&(dest.hidden||dest.closest('[hidden]')))next.hash='';}
   if(next.href!==location.href)history.replaceState(history.state,'',next);
  }
 };
 const restore=()=>{const p=new URLSearchParams(location.search);q.value=clean(p.get('q'));const c=p.get('category');ct.value=known.has(c)?c:'';apply(false);};
 form.hidden=false;
 restore();
 q.addEventListener('input',()=>apply());ct.addEventListener('change',()=>apply());
 form.addEventListener('submit',e=>{e.preventDefault();apply();});
 document.getElementById('practice-clear').onclick=()=>{q.value='';ct.value='';apply();q.focus();};
 addEventListener('popstate',restore);
 addEventListener('pageshow',restore);
 // Return links contain the matching card fragment. Setting focus here does
 // not scroll a second time after the native hash landing.
 if(location.hash.startsWith('#practice-')){
   const target=document.getElementById(location.hash.slice(1));
   if(target&&!target.hidden)target.focus({preventScroll:true});
 }
})();

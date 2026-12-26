'use strict';
(() => {
  const html=document.documentElement,skip=document.getElementById('opening-skip');
  if(!skip)return;
  const media=matchMedia('(prefers-reduced-motion: reduce)');
  let timer;
  function end(){
     clearTimeout(timer);html.classList.remove('opening-active');skip.hidden=true;

  }
  function play(){
    if(media.matches){end();return}
    clearTimeout(timer);
    html.classList.remove('opening-active');void html.offsetWidth;html.classList.add('opening-active');skip.hidden=false;
    timer=setTimeout(end,1370);
  }
  skip.addEventListener('click',()=>{
    end();document.getElementById('home')?.focus({preventScroll:true})
  });
  document.querySelector('header .brand')?.addEventListener('click',e=>{if(e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();window.scrollTo({top:0,behavior:'instant'});play();if(!media.matches)skip.focus({preventScroll:true});});
  // Any attempted interaction with the site skips the decorative introduction.
  addEventListener('keydown',e=>{if(!html.classList.contains('opening-active'))return;if(e.key==='Escape'){e.preventDefault();end();}else if(e.target!==skip){end();}},true);
  addEventListener('pointerdown',e=>{if(html.classList.contains('opening-active')&&!skip.contains(e.target))end();},true);
  media.addEventListener?.('change',end);
  addEventListener('pagehide',end);
  if(html.classList.contains('opening-active')&&!media.matches)play();else end();
})();

/* Optional, local-only factory play. Native buttons handle keyboard and touch;
   SVG bays are alternate pointer targets, not duplicate keyboard stops. */
(() => {
 const scene=document.querySelector('.pixel-console'), board=scene?.querySelector('.station-board');
 if (!board) return;
 const switches={
  air:{key:'air',off:'open',on:'sealed',words:['Leaking','Sealed'],lines:['Psst! I hear a leak at the pipe joint.','Patched! The air line is quiet again.']},
  heat:{key:'heat',off:'idle',on:'lit',words:['Idle','Firing'],lines:['Burner resting. Steam is settling.','There’s the flame! Watch the steam rise.']},
  light:{key:'light',off:'off',on:'on',words:['Off','On'],lines:['Lights out. I’ll leave the empty bay dark.','Lights on. Back to the workbench!']}
 };
 const buttons=[...board.querySelectorAll('button[data-station]')];
 if(buttons.length!==3)return;
 const dialogue=scene.querySelector('.pip-dialogue');let reactionTimer;
 function play(key){
  const sw=switches[key],button=buttons.find(b=>b.dataset.station===key);
  if(!sw||!button)return;
  const on=scene.dataset[key]!==sw.on;
  scene.dataset[key]=on?sw.on:sw.off;scene.dataset.selected=key;
  button.setAttribute('aria-pressed',String(on));
  button.querySelector('.station-state').textContent=sw.words[Number(on)];
  dialogue.textContent=sw.lines[Number(on)];
  clearTimeout(reactionTimer);scene.removeAttribute('data-reacting');
  void scene.offsetWidth;scene.setAttribute('data-reacting','');
  reactionTimer=setTimeout(()=>scene.removeAttribute('data-reacting'),1100);
 }
 for(const b of buttons)b.addEventListener('click',()=>play(b.dataset.station));
 scene.querySelector('.factory-art').addEventListener('click',event=>{
  const key=event.target.closest('[data-bay]')?.getAttribute('data-bay');if(key)play(key);
 });
 scene.setAttribute('data-enabled','');board.hidden=false;
})();

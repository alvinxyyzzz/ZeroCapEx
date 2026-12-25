'use strict';
(() => {
  const html=document.documentElement,skip=document.getElementById('opening-skip'),replay=document.getElementById('opening-replay');
  if(!skip)return;
  const media=matchMedia('(prefers-reduced-motion: reduce)');
  let timer;
  function end(){
     clearTimeout(timer);html.classList.remove('opening-active');skip.hidden=true;
     if(replay)replay.hidden=media.matches;
  }
  function play(){
    if(media.matches){end();return}
    clearTimeout(timer);
    html.classList.add('opening-active');skip.hidden=false;
    if(replay)replay.hidden=true;
    timer=setTimeout(end,1370);
  }
  skip.addEventListener('click',()=>{
    end();document.getElementById('home')?.focus({preventScroll:true})
  });
  replay?.addEventListener('click',()=>{window.scrollTo({top:0,behavior:'instant'});play();skip.focus({preventScroll:true})});
  // Any attempted interaction with the site skips the decorative introduction.
  addEventListener('keydown',e=>{if(!html.classList.contains('opening-active'))return;if(e.key==='Escape'){e.preventDefault();end();}else if(e.target!==skip){end();}},true);
  addEventListener('pointerdown',e=>{if(html.classList.contains('opening-active')&&!skip.contains(e.target))end();},true);
  media.addEventListener?.('change',end);
  addEventListener('pagehide',end);
  if(html.classList.contains('opening-active')&&!media.matches)play();else end();
})();

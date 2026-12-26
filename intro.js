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

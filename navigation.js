/* ZeroCapEx navigation. Scroll only on a deliberate in-page link or page button.
   Do not capture ordinary touch/wheel gestures; the browser owns those. */
(() => {
  'use strict';
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const root = document.documentElement, head = document.querySelector('header');
  let active = null;
  function gutter() {
    return (head && ['sticky','fixed'].includes(getComputedStyle(head).position) ? head.getBoundingClientRect().height : 0) + 12;
  }
  function size() { root.style.setProperty('--zc-anchor-offset', Math.ceil(gutter()) + 'px'); }
  size(); if (window.ResizeObserver && head) new ResizeObserver(size).observe(head);
  window.addEventListener('resize', size, {passive:true});
  function stop() {
    if (!active) return;
    cancelAnimationFrame(active.frame); active = null;
  }
  function focusAt(node) {
    if (!node.hasAttribute('tabindex') && !node.matches('a[href],button,input,select,textarea,summary')) node.setAttribute('tabindex','-1');
    node.focus({preventScroll:true});
  }
  function navigate(node, hash, immediate=false) {
    if (!node) return;
    stop();
    const view = document.scrollingElement, y0 = window.scrollY;
    const y1 = Math.max(0, Math.min(node.getBoundingClientRect().top + y0 - gutter(), view.scrollHeight - view.clientHeight));
    const delta = y1 - y0, initialUrl = location.href;
    function finish() {
      active = null;
      if (hash && hash !== location.hash && initialUrl === location.href) {
        history.replaceState({...history.state, zcReturnY:y0},'');
        history.pushState({...history.state, zcReturnY:y1},'',hash);
      }
      focusAt(node);
    }
    if (immediate || motion.matches || Math.abs(delta)<3 || !window.requestAnimationFrame) {
      window.scrollTo({top:y1,behavior:'instant'}); finish(); return;
    }
    const duration = Math.min(820, Math.max(420, 385 + Math.sqrt(Math.abs(delta))*11));
    const a = active = {frame:0, start:performance.now()};
    function frame(now) {
      if (a !== active) return;
      const p=Math.min(1,Math.max(0,(now-a.start)/duration));
      // Initial ease-in, then a long, gentle low-velocity landing.
      const t=1-(1-p)**3*(1+3*p);
      window.scrollTo({top:y0 + delta*t,behavior:'instant'});
      if (p>=1) finish(); else a.frame=requestAnimationFrame(frame);
    }
    a.frame=requestAnimationFrame(frame);
  }
  function target(hash) {
    try { return hash && document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return null; }
  }
  function comparable(url) {
    let q = new URLSearchParams(url.search); q.delete('v'); q.sort();
    return url.origin+url.pathname+'?'+q;
  }
  document.addEventListener('click',e=>{
    if(e.defaultPrevented || e.button!==0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a=e.target.closest?.('a[href]'); if (!a || a.hasAttribute('download') || (a.target && a.target!=='_self')) return;
    const u=new URL(a.href,location.href), here=new URL(location.href);
    if(!u.hash || comparable(u)!==comparable(here)) return;
    const n=target(u.hash); if (!n) return;
    e.preventDefault(); navigate(n,u.hash,a.classList.contains('skip'));
  });
  for (const name of ['wheel','touchstart','pointerdown']) window.addEventListener(name,stop,{passive:true});
  window.addEventListener('keydown',stop);
  window.addEventListener('pagehide',stop);
  motion.addEventListener?.('change',stop);
  window.addEventListener('popstate',e=>{
    stop();
    // Only our own same-document entries carry a position. Ordinary
    // cross-document Back/Forward uses native history and its page cache.
    if (typeof e.state?.zcReturnY === 'number') {
      const y=e.state.zcReturnY, url=location.href;
      requestAnimationFrame(()=>{ if(location.href===url) window.scrollTo({top:y,behavior:'instant'}); });
    }
  });
  document.addEventListener('zc:go-to',e=>{ if(e.detail instanceof Element) navigate(e.detail,null); });
})();

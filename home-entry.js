// Inline only on the homepage. Preserve old explorer bookmarks without showing
// the entrance; never transmit user-entered decision values or rewrite a deep link.
(() => {
  const keys = new Set(['q','library','practice','country','province','sector','system','cap','energy','pay','status','scope','amount','carbon','benefit','stage','geography','lens','sort','page']);
  const u=new URL(location.href);
  const oldHash = /^(#main|#filters|#cards|#result-title|#explorer-title|#quickFilters|#count|#record(?:[-_].*)?)$/i;
  if ([...u.searchParams.keys()].some(k=>keys.has(k)) || oldHash.test(u.hash)) {
    const target = new URL('actions/',new URL(document.querySelector('meta[name=zc-root]').content,location.origin));
    for (const [k,v] of u.searchParams) if(keys.has(k))target.searchParams.append(k,v);
    if(u.hash&&oldHash.test(u.hash))target.hash=u.hash;
    location.replace(target.href);return;
  }
  if (u.hash || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  try {
    if (sessionStorage.getItem('zerocapex-entry-seen')) return;
    sessionStorage.setItem('zerocapex-entry-seen','1');
  } catch {return;}
  // Fixed artwork does not affect layout. CSS has its own fail-safe timer.
  document.documentElement.classList.add('opening-active');
})();

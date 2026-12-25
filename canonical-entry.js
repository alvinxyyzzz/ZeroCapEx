/* Small inline bootstrap also covers bookmarked pages loaded before the
   online-only navigation worker takes control. Keep the displayed URL clean. */
(() => {
  const meta=document.querySelector('meta[name="zc-build"]'), base=document.querySelector('meta[name="zc-root"]');
  if(!meta||!base)return;
  const root=new URL(base.content,location.origin);
  if(root.origin!==location.origin||!location.pathname.startsWith(root.pathname))return;
  const clean=new URL(location.href), prior=clean.searchParams.get('__zc_html');
  let cleaned=false;
  for(const key of ['v','__zc_html'])if(clean.searchParams.has(key)){clean.searchParams.delete(key);cleaned=true;}
  if(cleaned)history.replaceState(history.state,'',clean.pathname+clean.search+clean.hash);
  const worker='serviceWorker' in navigator && isSecureContext;
  if(worker)navigator.serviceWorker.register(new URL('latest-page.js',root),{scope:root.pathname,updateViaCache:'none'}).catch(()=>{});
  // Direct tool and evidence entries count as an already-entered visit.
  if(location.pathname!==root.pathname && location.pathname!==root.pathname+'index.html')try{sessionStorage.setItem('zerocapex-entry-seen','1');}catch{}
  let interacted=false;
  for(const event of ['input','change','pointerdown','keydown'])addEventListener(event,()=>{interacted=true},{once:true,capture:true});
  function update(target) {
    // Don't disturb a workspace or a visitor who has already started using
    // a page. The current tab never auto-refreshes away work in progress.
    if(!interacted&&!location.pathname.startsWith(root.pathname+'workspace/')){location.replace(target.href);return;}
    const offer=()=>{if(document.getElementById('zc-update'))return;
      const box=document.createElement('p'),link=document.createElement('a');box.id='zc-update';box.setAttribute('role','status');
      box.append('A newer release is available. Save any unfinished work first. ');link.href=target.href;link.textContent='Open latest';box.append(link);document.body.prepend(box);};
    if(document.body)offer();else addEventListener('DOMContentLoaded',offer,{once:true});
  }
  async function check(){
    try{
      const marker=new URL('current-release.json',root);marker.searchParams.set('check',String(Math.floor(Date.now()/10000)));
      const res=await fetch(marker,{signal:AbortSignal.timeout(4000),cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer'});
      if(!res.ok)return;const {build}=await res.json();
      if(!/^[a-f0-9]{20}$/.test(build)||build===meta.content||build===prior)return;
      const to=new URL(location.href);to.searchParams.set('__zc_html',build);update(to);
    }catch{/* Static HTML stays usable when revalidation is unavailable. */}
  }
  if(!worker||!navigator.serviceWorker.controller)check();
  addEventListener('pageshow',e=>{if(e.persisted)check();});
})();

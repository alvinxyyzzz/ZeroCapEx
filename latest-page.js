/* ZeroCapEx's scoped, network-only navigation worker. No offline app shell,
   CacheStorage, localStorage, telemetry, account data, or draft transmission.
   A stable worker URL lets the browser update it without changing bookmarks. */
'use strict';
const scope = new URL(self.registration.scope);
const options = {cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',redirect:'error'};
self.addEventListener('install',e=>e.waitUntil(self.skipWaiting()));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
function inScope(url) {
  return url.origin===scope.origin && url.pathname.startsWith(scope.pathname);
}
async function serveDocument(request) {
  const visible=new URL(request.url);
  // Static HTML is identical across client-side filters. Never send their
  // values, a hash, or a user's workspace data with the release check.
  const url=new URL(visible.pathname,scope);
  const mark=new URL('current-release.json',scope);
  mark.searchParams.set('check',String(Math.floor(Date.now()/10000)));
  let expected=null;
  try {
    const r=await fetch(mark,{...options,signal:AbortSignal.timeout(4000)});if(!r.ok)throw Error('unavailable');
    const {build}=await r.json();if(!/^[a-f0-9]{20}$/.test(build))throw Error('invalid release');
    expected=build;url.searchParams.set('__zc_html',build);
    const response=await fetch(url,{...options,signal:AbortSignal.timeout(9000)});
    if(response.status===404)return response;
    if(!response.ok||!(response.headers.get('content-type')||'').includes('text/html'))throw Error('invalid document');
    if(!(await response.clone().text()).includes('<meta name="zc-build" content="'+build+'">'))throw Error('release changed');
    return response;
  } catch {
    // Marker may be temporarily unavailable while Pages publishes. Try the
    // current HTML directly (never a stored shell or a known legacy page).
    try {
      url.search='';url.searchParams.set('__zc_fresh',String(Math.floor(Date.now()/10000)));
      const res=await fetch(url,{...options,signal:AbortSignal.timeout(5000)});
      if(res.status===404)return res;
      if(res.ok && (res.headers.get('content-type')||'').includes('text/html')){
        const stamp=/<meta name="zc-build" content="([a-f0-9]{20})">/.exec(await res.clone().text());
        if(stamp && (!expected||stamp[1]===expected))return res;
      }
    }catch{}
    // A verified network response is not available; make this explicit.
    return new Response('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ZeroCapEx | Reconnect</title><main><h1>Cannot confirm the current ZeroCapEx release</h1><p>Check your connection or try again in a moment. An older edition has not been substituted.</p><p><a href="">Try again</a></p></main></html>',{status:503,headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}});
  }
}
self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.mode!=='navigate'||req.method!=='GET')return;
  const url=new URL(req.url);
  if(!inScope(url))return;
  const tail=url.pathname.slice(scope.pathname.length);
  if(tail==='launch-v3-1/'||tail==='launch-v3-1/index.html'){
    e.respondWith(Response.redirect(scope.href,302));return;
  }
  if(!url.pathname.endsWith('/')&&!url.pathname.endsWith('/index.html'))return;
  e.respondWith(serveDocument(req));
});

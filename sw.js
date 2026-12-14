// 一度開いたファイルを端末に保存し、次からはそこから開く（電波がなくても遊べる）
const V='titan-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  const html=e.request.mode==='navigate';
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    // ページ本体は新しい版を先に取りに行き、だめなら保存分を使う
    if(html){try{const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r}catch(_){if(hit)return hit;throw _}}
    if(hit)return hit;
    const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r;
  }));
});

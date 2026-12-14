// 一度開いたファイルを端末に保存し、次からはそこから開く（電波がなくても遊べる）
const V='titan-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  const u=new URL(e.request.url);
  // ページ本体とゲームの処理（py/）は新しい版を先に取りに行く。重い pz/ は保存分を使う
  const html=e.request.mode==='navigate'||u.pathname.includes('/py/');
  e.respondWith(caches.open(V).then(async c=>{
    const hit=await c.match(e.request,{ignoreSearch:true});
    if(html){try{const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r}catch(_){if(hit)return hit;throw _}}
    if(hit)return hit;
    const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r;
  }));
});

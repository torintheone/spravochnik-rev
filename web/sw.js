// VERSION и FILES подставляет build_web.py. Префикс rev-: на том же домене живут кэши других приложений, их не трогаем.
const V='rev-VERSION',FILES=/*FILES*/[];
const fill=()=>caches.open(V).then(c=>c.keys().then(k=>k.length>=FILES.length?0:c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))));
addEventListener('install',e=>e.waitUntil(fill().then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('rev-')&&n!=V).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const r=e.request;if(r.method!='GET'||new URL(r.url).origin!=location.origin)return;
 // Если кэш стёрт (например, обновлением соседнего приложения), при открытии он собирается заново.
 if(r.mode=='navigate')e.waitUntil(fill().catch(()=>{}));
 e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true})).then(m=>m||fetch(r)))});

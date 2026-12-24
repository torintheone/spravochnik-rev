// VERSION и FILES подставляет build_web.py. Префикс rev-: на том же домене живут кэши других приложений, их не трогаем.
const V='rev-871b6f3f80',FILES=["./", "IBM-Plex-Sans-LICENSE.txt", "apple-touch-icon.png", "fonts.css", "ibm-plex-sans-cyrillic-400-normal.woff2", "ibm-plex-sans-cyrillic-500-normal.woff2", "ibm-plex-sans-cyrillic-600-normal.woff2", "ibm-plex-sans-cyrillic-700-normal.woff2", "ibm-plex-sans-latin-400-normal.woff2", "ibm-plex-sans-latin-500-normal.woff2", "ibm-plex-sans-latin-600-normal.woff2", "ibm-plex-sans-latin-700-normal.woff2", "icon-192.png", "icon-512-mask.png", "icon-512.png", "index.html", "manifest.webmanifest", "oslozhneniya.html", "pokazaniya.html", "vsuzi.html"];
const fill=()=>caches.open(V).then(c=>c.keys().then(k=>k.length>=FILES.length?0:c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))));
addEventListener('install',e=>e.waitUntil(fill().then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('rev-')&&n!=V).map(n=>caches.delete(n)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const r=e.request;if(r.method!='GET'||new URL(r.url).origin!=location.origin)return;
 // Если кэш стёрт (например, обновлением соседнего приложения), при открытии он собирается заново.
 if(r.mode=='navigate')e.waitUntil(fill().catch(()=>{}));
 e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true})).then(m=>m||fetch(r)))});

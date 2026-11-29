const CACHE='solutionlab-0991';
const FILES=['./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./favicon.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(p=>new Request(new URL(p,self.location.href),{cache:'reload',redirect:'error',referrerPolicy:'no-referrer'})))).then(()=>self.skipWaiting())));
self.addEventListener('message',e=>{if(e.data?.type==='SKIP_WAITING')self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('solutionlab-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
const ROOT=new URL('./',self.location.href);const allowed=new Set(FILES.map(p=>new URL(p,ROOT).href));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'){e.respondWith(Response.error());return;}if(e.request.mode==='navigate'&&(u.href===ROOT.href||u.href===new URL('index.html',ROOT).href)){e.respondWith(caches.open(CACHE).then(c=>c.match('./index.html')).then(r=>r||Response.error()));return;}if(!allowed.has(u.href)){e.respondWith(Response.error());return;}e.respondWith(caches.open(CACHE).then(c=>c.match(e.request)).then(r=>r||Response.error()));});

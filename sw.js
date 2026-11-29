const CACHE='solutionlab-1002';
const FILES=['./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./favicon.png'];
const ROOT=new URL('./',self.location.href);
const INDEX=new URL('./index.html',ROOT).href;
const allowed=new Set(FILES.map(p=>new URL(p,ROOT).href));
function staticRequest(url){return new Request(url,{method:'GET',cache:'reload',redirect:'error',credentials:'omit',referrerPolicy:'no-referrer'});}
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll([...allowed].map(staticRequest))).then(()=>self.skipWaiting())));
self.addEventListener('message',e=>{if(e.data?.type==='SKIP_WAITING')self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim().then(()=>caches.keys()).then(keys=>Promise.all(keys.filter(k=>k.startsWith('solutionlab-')&&k!==CACHE).map(k=>caches.delete(k))))));
async function serve(url){
 let cache;
 try{cache=await caches.open(CACHE);const hit=await cache.match(url);if(hit)return hit;}catch{}
 try{const response=await fetch(staticRequest(url));if(!response.ok||response.redirected)return Response.error();try{if(cache)await cache.put(url,response.clone());}catch{}return response;}catch{return Response.error();}
}
self.addEventListener('fetch',e=>{
 const u=new URL(e.request.url);
 if(e.request.method!=='GET'){e.respondWith(Response.error());return;}
 if(e.request.mode==='navigate'&&u.origin===ROOT.origin&&(u.pathname===ROOT.pathname||u.pathname===new URL(INDEX).pathname)){
  e.respondWith(serve(INDEX));return;
 }
 if(!allowed.has(u.href)){e.respondWith(Response.error());return;}
 e.respondWith(serve(u.href));
});

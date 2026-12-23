// Newest version when online, the last one seen when not.
const C = 'oopsularity';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(C);
    try { const r = await fetch(e.request, { cache: 'no-cache' }); if (r.status === 200) e.waitUntil(c.put(e.request, r.clone()).catch(() => { })); return r; }
    catch (x) { const h = await c.match(e.request, { ignoreSearch: true }); if (h) return h; throw x; }
  })());
});

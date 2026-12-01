/* 基础 PWA：缓存站点壳；大数据 JSON 按需网络优先 */
const CACHE = 'kg-shell-v1';
const SHELL = [
  '/',
  '/index.html',
  '/explore/',
  '/diagnose/',
  '/english/',
  '/children/',
  '/wrongbook/',
  '/iq/',
  '/assets/css/theme.css',
  '/assets/css/home.css',
  '/assets/css/explore.css',
  '/assets/css/diagnose.css',
  '/assets/js/subjects.js',
  '/assets/js/storage.js',
  '/assets/js/data-loader.js',
  '/assets/js/graph.js',
  '/assets/js/nav.js',
  '/assets/js/home.js',
  '/assets/js/explore.js',
  '/assets/js/diagnose.js',
  '/assets/js/diagnose-engine.js',
  '/assets/js/share-card.js',
  '/assets/vendor/cytoscape.min.js',
  '/assets/vendor/dagre.min.js',
  '/assets/vendor/cytoscape-dagre.js',
  '/assets/vendor/qrcode.js',
  '/manifest.webmanifest',
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/data/')) {
    event.respondWith(
      fetch(event.request)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(event.request, copy));
          return res;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }
  event.respondWith(
    caches.match(event.request).then((hit) => hit || fetch(event.request).then((res) => {
      if (event.request.method === 'GET' && res.ok) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(event.request, copy));
      }
      return res;
    }))
  );
});

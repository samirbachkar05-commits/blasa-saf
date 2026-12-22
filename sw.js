// بلا صف · service worker. Only same-origin requests; nothing external.
const CACHE = "bla-saf-667db8f39c";
const ASSETS = [
  "./",
  "index.html",
  "casier.html",
  "acte-naissance.html",
  "deces.html",
  "livret-famille.html",
  "passeport.html",
  "cnie.html",
  "talaq.html",
  "sources.html",
  "privacy.html",
  "manifest.webmanifest",
  "assets/style.css",
  "assets/favicon.svg",
  "assets/data.json",
  "assets/icons/icon-192.png",
  "assets/icons/icon-512.png",
  "assets/icons/maskable-512.png",
  "assets/icons/apple-touch-icon-180.png",
  "assets/forms/istirjaa-mablagh.docx",
  "assets/forms/istirjaa-mablagh.pdf",
  "assets/forms/talab-watiqa.docx",
  "assets/forms/talab-watiqa.pdf",
  "assets/forms/talab.docx",
  "assets/forms/talab.pdf",
  "assets/forms/tasrih-sharafi.docx",
  "assets/forms/tasrih-sharafi.pdf",
  "assets/forms/tazallum-idari.docx",
  "assets/forms/tazallum-idari.pdf"
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(req, { ignoreSearch: true });
    if (cached) return cached;
    try {
      const res = await fetch(req);
      if (res && res.status === 200 && res.type === 'basic') cache.put(req, res.clone());
      return res;
    } catch (err) {
      if (req.mode === 'navigate') {
        const fallback = await cache.match('./index.html');
        if (fallback) return fallback;
      }
      return new Response('', { status: 504, statusText: 'offline' });
    }
  })());
});

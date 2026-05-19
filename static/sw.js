/* Abonelik Dedektifi — Service Worker
 * Cache adını (SHELL_CACHE / FONT_CACHE) deployment'ta artır (v2, v3…)
 * /api/* rotaları asla önbelleklenmez; tüm veri akışı değişmez.
 */

const SHELL_CACHE = 'abonelik-shell-v1';
const FONT_CACHE  = 'abonelik-fonts-v1';

// Yükleme anında önbelleğe alınacak app-shell dosyaları
const APP_SHELL = [
    '/',
    '/css/styles.css',
    '/js/app.js',
    '/js/tailwind.config.js',
    '/manifest.json',
    '/icons/icon.svg',
    '/icons/icon-192.png',
    '/icons/icon-512.png',
];

// ── Install: app-shell'i önbelleğe al ──────────────────────────────────────
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(SHELL_CACHE)
            .then(cache => cache.addAll(APP_SHELL))
            .then(() => self.skipWaiting())
    );
});

// ── Activate: eski önbellekleri temizle ────────────────────────────────────
self.addEventListener('activate', event => {
    const KEEP = [SHELL_CACHE, FONT_CACHE];
    event.waitUntil(
        caches.keys()
            .then(keys => Promise.all(
                keys.filter(k => !KEEP.includes(k)).map(k => caches.delete(k))
            ))
            .then(() => self.clients.claim())
    );
});

// ── Fetch ──────────────────────────────────────────────────────────────────
self.addEventListener('fetch', event => {
    const req = event.request;
    const url = new URL(req.url);

    // Yalnızca GET isteklerini işle
    if (req.method !== 'GET') return;

    // /api/* → network-only (asla dokunma)
    if (url.origin === self.location.origin && url.pathname.startsWith('/api/')) return;

    // Harici kaynaklar (Fonts, Material Symbols, Tailwind CDN) → stale-while-revalidate
    if (url.origin !== self.location.origin) {
        event.respondWith(staleWhileRevalidate(req, FONT_CACHE));
        return;
    }

    // Yerel dosyalar → cache-first, arka planda güncelle
    event.respondWith(cacheFirst(req, SHELL_CACHE));
});

// ── Yardımcı fonksiyonlar ──────────────────────────────────────────────────

async function cacheFirst(req, cacheName) {
    const cache  = await caches.open(cacheName);
    const cached = await cache.match(req);
    if (cached) {
        // Arka planda sessizce güncelle
        fetch(req).then(r => { if (r.ok) cache.put(req, r); }).catch(() => {});
        return cached;
    }
    try {
        const response = await fetch(req);
        if (response.ok) cache.put(req, response.clone());
        return response;
    } catch (e) {
        return new Response('Offline', { status: 503 });
    }
}

async function staleWhileRevalidate(req, cacheName) {
    const cache  = await caches.open(cacheName);
    const cached = await cache.match(req);
    const networkFetch = fetch(req).then(r => {
        if (r.ok) cache.put(req, r.clone());
        return r;
    }).catch(() => cached || new Response('', { status: 503 }));
    return cached || networkFetch;
}

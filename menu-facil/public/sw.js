// Permite abrir la app sin conexión. El código se busca primero en la red; las fotos y fuentes, en la copia local.
const C = 'menu-facil-v11', BASE = ['./', 'app.css', 'manifest.json', 'logo.webp', 'fonts/marcellus.woff2', 'fonts/figtree.woff2', ...['app', 'ui', 'estado', 'cuenta', 'config', 'gen', 'complementos', 'recetas', 'ingredientes', 'creditos', 'ia', 'ia-prompts'].map(n => `js/${n}.js`)];
addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(BASE)).then(() => skipWaiting())));
addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('menu-facil-') && x !== C).map(x => caches.delete(x)))).then(() => clients.claim())));
addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.includes('/api/')) return;
  const red = () => fetch(e.request).then(r => { if (r.ok) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; });
  e.respondWith(/\/(img|fonts)\//.test(u.pathname) ? caches.match(e.request).then(r => r || red()) : red().catch(() => caches.match(e.request).then(r => r || (e.request.mode === 'navigate' ? caches.match('./') : Response.error()))));
});

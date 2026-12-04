// Service Worker: legt die App-Hülle im Cache ab, API und WebSocket laufen immer online.
const CACHE = "schattenmond-v44";
const SHELL = ["/", "/static/style.css", "/static/app.js", "/static/manifest.json", "/static/icon.svg"];

self.addEventListener("install", (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL))));
self.addEventListener("fetch", (e) => {
  if (new URL(e.request.url).pathname.startsWith("/api/")) return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});

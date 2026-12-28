// Service Worker leve para leitura offline do Klughub Codex (compatível com subpaths do GitHub Pages)

const CACHE_NAME = "klughub-codex-v32";
const CORE_ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./styles/tokens.css",
  "./styles/base.css",
  "./styles/layout.css",
  "./styles/components.css",
  "./js/app.js",
  "./js/home-view.js",
  "./js/router.js",
  "./js/markdown.js",
  "./js/reader.js",
  "./js/reading-progress.js",
  "./js/share.js",
  "./js/stats.js",
  "./js/glossary.js",
  "./js/search.js",
  "./js/bookmarks.js",
  "./js/quiz.js",
  "./js/visuals/index.js",
  "./data/catalog.json",
  "./data/glossary.json",
  "./data/quizzes.json",
  "./data/articles.json",
  "./assets/icon.svg",
  "./assets/icon-192.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(CORE_ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  event.respondWith(
    fetch(req, { cache: "no-cache" })
      .then((res) => {
        if (res && res.ok && res.type === "basic") {
          const clone = res.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(req, clone)).catch(() => {});
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req);
        if (cached) return cached;
        if (req.mode === "navigate") {
          return (await caches.match("./index.html")) || Response.error();
        }
        return Response.error();
      })
  );
});

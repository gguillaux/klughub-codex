// Service Worker leve com cache LRU para livros grandes (compatível com subpaths do GitHub Pages)

const CORE_CACHE = "klughub-codex-core-v71";
const DATA_CACHE = "klughub-codex-data-v71";
const MAX_DATA_ENTRIES = 16;

const CORE_ASSETS = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./styles/tokens.css",
  "./styles/base.css",
  "./styles/layout.css",
  "./styles/components.css",
  "./js/app.js",
  "./js/sidebar.js",
  "./js/home-view.js",
  "./js/trails.js",
  "./js/router.js",
  "./js/markdown.js",
  "./js/reader.js",
  "./js/reading-hud.js",
  "./js/bilingual-reader.js",
  "./js/integral-reader.js",
  "./js/reading-progress.js",
  "./js/share.js",
  "./js/pdf-export.js",
  "./js/stats.js",
  "./js/glossary.js",
  "./js/search.js",
  "./js/bookmarks.js",
  "./js/highlights.js",
  "./js/quiz.js",
  "./js/visuals/index.js",
  "./data/catalog.json",
  "./data/glossary.json",
  "./data/trails.json",
  "./assets/icon.svg",
  "./assets/icon-192.png",
];

function isHeavyDataPath(pathname) {
  return pathname.includes("/data/sources/") || pathname.includes("/data/translations/");
}

function isCacheFirstAsset(pathname) {
  return (
    isHeavyDataPath(pathname) ||
    pathname.includes("/assets/portraits/") ||
    pathname.includes("/js/visuals/") ||
    pathname.includes("/assets/icon")
  );
}

async function putDataWithLru(req, res) {
  try {
    const cache = await caches.open(DATA_CACHE);
    // Remove e reinsere para atualizar a posição LRU
    await cache.delete(req);
    await cache.put(req, res);
    const keys = await cache.keys();
    while (keys.length > MAX_DATA_ENTRIES) {
      const oldest = keys.shift();
      if (oldest) await cache.delete(oldest);
    }
  } catch (_) {}
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CORE_CACHE)
      .then((cache) => cache.addAll(CORE_ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  const valid = new Set([CORE_CACHE, DATA_CACHE]);
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => !valid.has(k)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  const heavy = isHeavyDataPath(url.pathname);
  const cacheFirst = isCacheFirstAsset(url.pathname);

  if (cacheFirst) {
    event.respondWith(
      caches.match(req, { ignoreSearch: true }).then((cached) => {
        if (cached) return cached;
        return fetch(req).then((res) => {
          if (res && res.ok && res.type === "basic") {
            const clone = res.clone();
            if (heavy) {
              putDataWithLru(req, clone);
            } else {
              caches.open(CORE_CACHE).then((cache) => cache.put(req, clone)).catch(() => {});
            }
          }
          return res;
        });
      })
    );
    return;
  }

  event.respondWith(
    fetch(req, { cache: "no-cache" })
      .then((res) => {
        if (res && res.ok && res.type === "basic") {
          const clone = res.clone();
          caches.open(CORE_CACHE).then((cache) => cache.put(req, clone)).catch(() => {});
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req, { ignoreSearch: true });
        if (cached) return cached;
        if (req.mode === "navigate") {
          return (await caches.match("./index.html", { ignoreSearch: true })) || Response.error();
        }
        return Response.error();
      })
  );
});

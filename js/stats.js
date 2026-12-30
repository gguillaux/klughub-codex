// Estatísticas globais anônimas (Abacus · CORS nativo · sem cookies) com espelho local em localStorage

import { escapeHtml } from "./markdown.js";
import { getAllReadingProgress } from "./reading-progress.js";
import { DIAGRAM_CATALOG } from "./visuals/index.js";

const ABACUS_BASE = "https://abacus.jasoncameron.dev";
const NAMESPACE = "gguillaux-github-io-klughub-codex";
const LOCAL_STATS_KEY = "klughub-codex-stats-local-v1";
const LOCAL_LIKES_KEY = "klughub-codex-likes-v1";
const LIKES_COUNT_CACHE_KEY = "klughub-codex-work-like-cache-v1";
const SESSION_SEEN_KEY = "klughub-codex-stats-session-v1";
const SNAPSHOT_CACHE_KEY = "klughub-codex-stats-snapshot-v3";
const PERSISTED_SNAPSHOT_KEY = "klughub-codex-stats-persisted-v3";
const SNAPSHOT_TTL_MS = 300_000;
const LIKE_CACHE_TTL_MS = 60_000;

function getLocalLikes() {
  const data = readJsonStorage(localStorage, LOCAL_LIKES_KEY, null);
  return {
    likedWorks: Array.isArray(data?.likedWorks) ? data.likedWorks : [],
    workCounts: data?.workCounts && typeof data.workCounts === "object" ? data.workCounts : {},
    philCounts: data?.philCounts && typeof data.philCounts === "object" ? data.philCounts : {},
  };
}

function saveLocalLikes(likes) {
  writeJsonStorage(localStorage, LOCAL_LIKES_KEY, likes);
}

export function isWorkLiked(slug) {
  if (!slug) return false;
  return getLocalLikes().likedWorks.includes(slug);
}

export async function getWorkLikeCount(slug) {
  if (!slug) return 0;
  const likes = getLocalLikes();
  const localVal = Number(likes.workCounts[slug]) || (likes.likedWorks.includes(slug) ? 1 : 0);
  const cache = readJsonStorage(sessionStorage, LIKES_COUNT_CACHE_KEY, {});
  const entry = cache[slug];
  if (entry && Date.now() - entry.ts < LIKE_CACHE_TTL_MS) {
    return Math.max(Number(entry.val) || 0, localVal);
  }
  const remote = await getRemoteCount(`like-w-${slug}`, 4500);
  const merged = typeof remote === "number" ? Math.max(remote, localVal) : localVal;
  cache[slug] = { val: merged, ts: Date.now() };
  writeJsonStorage(sessionStorage, LIKES_COUNT_CACHE_KEY, cache);
  return merged;
}

export async function likeWork(work) {
  if (!work || !work.slug) return { liked: false, count: 0 };
  const slug = work.slug;
  const likes = getLocalLikes();
  const cache = readJsonStorage(sessionStorage, LIKES_COUNT_CACHE_KEY, {});
  const currentCached = Number(cache[slug]?.val) || 0;
  const currentLocal = Number(likes.workCounts[slug]) || 0;
  const base = Math.max(currentCached, currentLocal);

  if (likes.likedWorks.includes(slug)) {
    return { liked: true, count: Math.max(base, 1) };
  }

  likes.likedWorks.push(slug);
  likes.workCounts[slug] = base + 1;
  if (work.philosopher) {
    likes.philCounts[work.philosopher] = (Number(likes.philCounts[work.philosopher]) || 0) + 1;
  }
  saveLocalLikes(likes);

  cache[slug] = { val: likes.workCounts[slug], ts: Date.now() };
  writeJsonStorage(sessionStorage, LIKES_COUNT_CACHE_KEY, cache);

  // Invalida snapshot de estatísticas para refletir a curtida imediatamente
  try {
    sessionStorage.removeItem(SNAPSHOT_CACHE_KEY);
  } catch (_) {}

  hitRemote(`like-w-${slug}`);
  if (work.philosopher) hitRemote(`like-p-${work.philosopher}`);

  return { liked: true, count: likes.workCounts[slug] };
}

function getPersistedSnapshot() {
  const saved = readJsonStorage(localStorage, PERSISTED_SNAPSHOT_KEY, null);
  if (!saved || !saved.updatedAt || !saved.works || !saved.philosophers || !saved.diagrams) {
    return null;
  }
  const local = getLocalStats();
  const likes = getLocalLikes();
  const philosophers = { ...saved.philosophers };
  for (const [slug, val] of Object.entries(local.philosophers)) {
    philosophers[slug] = Math.max(Number(philosophers[slug]) || 0, Number(val) || 0);
  }
  const works = { ...saved.works };
  for (const [slug, val] of Object.entries(local.works)) {
    works[slug] = Math.max(Number(works[slug]) || 0, Number(val) || 0);
  }
  const diagrams = { ...saved.diagrams };
  for (const [id, val] of Object.entries(local.diagrams)) {
    diagrams[id] = Math.max(Number(diagrams[id]) || 0, Number(val) || 0);
  }
  const workLikes = { ...(saved.workLikes || {}) };
  for (const [slug, val] of Object.entries(likes.workCounts)) {
    workLikes[slug] = Math.max(Number(workLikes[slug]) || 0, Number(val) || 0);
  }
  const philLikes = { ...(saved.philLikes || {}) };
  for (const [slug, val] of Object.entries(likes.philCounts)) {
    philLikes[slug] = Math.max(Number(philLikes[slug]) || 0, Number(val) || 0);
  }
  return {
    ...saved,
    online: true,
    partial: false,
    stale: true,
    uniqueVisitors: Math.max(Number(saved.uniqueVisitors) || 0, local.uniqueCounted ? 1 : 0),
    totalSessions: Math.max(Number(saved.totalSessions) || 0, local.sessions || 0),
    philosophers,
    works,
    diagrams,
    workLikes,
    philLikes,
  };
}

function readJsonStorage(storage, key, fallback) {
  try {
    const raw = storage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch (_) {
    return fallback;
  }
}

function writeJsonStorage(storage, key, val) {
  try {
    storage.setItem(key, JSON.stringify(val));
  } catch (_) {}
}

function getLocalStats() {
  const data = readJsonStorage(localStorage, LOCAL_STATS_KEY, null);
  return {
    uniqueCounted: Boolean(data?.uniqueCounted),
    sessions: Number(data?.sessions) || 0,
    works: data?.works && typeof data.works === "object" ? data.works : {},
    philosophers: data?.philosophers && typeof data.philosophers === "object" ? data.philosophers : {},
    diagrams: data?.diagrams && typeof data.diagrams === "object" ? data.diagrams : {},
  };
}

function saveLocalStats(stats) {
  writeJsonStorage(localStorage, LOCAL_STATS_KEY, stats);
}

function getSessionSeen() {
  const data = readJsonStorage(sessionStorage, SESSION_SEEN_KEY, null);
  return {
    sessionCounted: Boolean(data?.sessionCounted),
    works: Array.isArray(data?.works) ? data.works : [],
    philosophers: Array.isArray(data?.philosophers) ? data.philosophers : [],
    diagrams: Array.isArray(data?.diagrams) ? data.diagrams : [],
  };
}

function saveSessionSeen(seen) {
  writeJsonStorage(sessionStorage, SESSION_SEEN_KEY, seen);
}

function isTrackableHost() {
  return location.protocol === "https:" || location.protocol === "http:";
}

function hitRemote(key) {
  if (!isTrackableHost() || !navigator.onLine) return;
  try {
    fetch(`${ABACUS_BASE}/hit/${NAMESPACE}/${encodeURIComponent(key)}`, {
      method: "GET",
      mode: "cors",
      credentials: "omit",
      keepalive: true,
    }).catch(() => {});
  } catch (_) {}
}

async function getRemoteCount(key, timeoutMs = 6000) {
  if (!isTrackableHost()) return null;
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${ABACUS_BASE}/get/${NAMESPACE}/${encodeURIComponent(key)}`, {
      method: "GET",
      mode: "cors",
      credentials: "omit",
      signal: ctrl.signal,
    });
    if (res.status === 404) return 0;
    if (res.status === 429) return "rate_limited";
    if (!res.ok) return null;
    const data = await res.json();
    const val = Number(data?.value);
    return Number.isFinite(val) && val >= 0 ? val : 0;
  } catch (_) {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

export function trackSiteVisit() {
  const local = getLocalStats();
  const session = getSessionSeen();
  let changedLocal = false;
  let changedSession = false;

  if (!local.uniqueCounted) {
    local.uniqueCounted = true;
    changedLocal = true;
    hitRemote("site-unique-visitors");
  }
  if (!session.sessionCounted) {
    session.sessionCounted = true;
    local.sessions += 1;
    changedLocal = true;
    changedSession = true;
    hitRemote("site-total-views");
  }

  if (changedLocal) saveLocalStats(local);
  if (changedSession) saveSessionSeen(session);
}

export function trackPhilosopherView(slug) {
  if (!slug) return;
  const session = getSessionSeen();
  if (session.philosophers.includes(slug)) return;
  session.philosophers.push(slug);
  saveSessionSeen(session);

  const local = getLocalStats();
  local.philosophers[slug] = (Number(local.philosophers[slug]) || 0) + 1;
  saveLocalStats(local);
  hitRemote(`p-${slug}`);
}

export function trackWorkView(work) {
  if (!work || !work.slug) return;
  const session = getSessionSeen();
  if (!session.works.includes(work.slug)) {
    session.works.push(work.slug);
    saveSessionSeen(session);

    const local = getLocalStats();
    local.works[work.slug] = (Number(local.works[work.slug]) || 0) + 1;
    saveLocalStats(local);
    hitRemote(`w-${work.slug}`);
  }
  if (work.philosopher) {
    trackPhilosopherView(work.philosopher);
  }
}

export function trackDiagramView(diagramId) {
  if (!diagramId || typeof diagramId !== "string") return;
  const session = getSessionSeen();
  if (session.diagrams.includes(diagramId)) return;
  session.diagrams.push(diagramId);
  saveSessionSeen(session);

  const local = getLocalStats();
  local.diagrams[diagramId] = (Number(local.diagrams[diagramId]) || 0) + 1;
  saveLocalStats(local);
  hitRemote(`d-${diagramId}`);
}

export function observeDiagramAccess(diagramId, el, { dwellMs = 800, threshold = 0.35 } = {}) {
  if (!diagramId || !el) return;
  let done = false;
  let dwellTimer = null;
  let observer = null;

  const events = ["pointerdown", "keydown", "change", "input"];

  function cleanup() {
    if (dwellTimer) {
      clearTimeout(dwellTimer);
      dwellTimer = null;
    }
    if (observer) {
      observer.disconnect();
      observer = null;
    }
    for (const evt of events) {
      el.removeEventListener(evt, onInteract, { capture: true });
    }
  }

  function trigger() {
    if (done) return;
    done = true;
    cleanup();
    trackDiagramView(diagramId);
  }

  function onInteract() {
    trigger();
  }

  for (const evt of events) {
    el.addEventListener(evt, onInteract, { capture: true, passive: true });
  }

  if (typeof IntersectionObserver === "function") {
    observer = new IntersectionObserver(
      (entries) => {
        if (done) return;
        for (const entry of entries) {
          if (entry.isIntersecting && el.isConnected) {
            if (!dwellTimer) {
              dwellTimer = setTimeout(() => {
                if (el.isConnected) trigger();
                else cleanup();
              }, dwellMs);
            }
          } else if (dwellTimer) {
            clearTimeout(dwellTimer);
            dwellTimer = null;
          }
        }
      },
      { threshold }
    );
    observer.observe(el);
  }
}

function buildSnapshot({ online, partial, uniqueVisitors, totalSessions, philosophers, works, diagrams, workLikes = {}, philLikes = {}, updatedAt }) {
  return { online, partial, uniqueVisitors, totalSessions, philosophers, works, diagrams, workLikes, philLikes, updatedAt };
}

function getLocalFallbackSnapshot(catalog) {
  const local = getLocalStats();
  const likes = getLocalLikes();
  const philosophers = {};
  const philLikes = {};
  for (const p of catalog.philosophers || []) {
    philosophers[p.slug] = Number(local.philosophers[p.slug]) || 0;
    philLikes[p.slug] = Number(likes.philCounts[p.slug]) || 0;
  }
  const works = {};
  const workLikes = {};
  for (const w of catalog.works || []) {
    works[w.slug] = Number(local.works[w.slug]) || 0;
    workLikes[w.slug] = Number(likes.workCounts[w.slug]) || (likes.likedWorks.includes(w.slug) ? 1 : 0);
  }
  const diagrams = {};
  for (const d of DIAGRAM_CATALOG) {
    diagrams[d.id] = Number(local.diagrams[d.id]) || 0;
  }
  return buildSnapshot({
    online: false,
    partial: false,
    uniqueVisitors: local.uniqueCounted ? 1 : 0,
    totalSessions: local.sessions || 0,
    philosophers,
    works,
    diagrams,
    workLikes,
    philLikes,
    updatedAt: Date.now(),
  });
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function fetchBatchWithRetry(items, keyFn, onValue, { delayOnRetryMs = 4000 } = {}) {
  const results = await Promise.all(items.map((item) => getRemoteCount(keyFn(item))));
  const retryItems = [];
  items.forEach((item, idx) => {
    const val = results[idx];
    if (val === "rate_limited") {
      retryItems.push(item);
    } else if (typeof val === "number") {
      onValue(item, val);
    }
  });
  if (!retryItems.length) return true;
  await sleep(delayOnRetryMs);
  const retryResults = await Promise.all(retryItems.map((item) => getRemoteCount(keyFn(item))));
  let stillLimited = false;
  retryItems.forEach((item, idx) => {
    const val = retryResults[idx];
    if (val === "rate_limited") {
      stillLimited = true;
    } else if (typeof val === "number") {
      onValue(item, val);
    }
  });
  return !stillLimited;
}

export async function fetchGlobalStats(catalog, { force = false, onPartial = null } = {}) {
  if (!force) {
    const cached = readJsonStorage(sessionStorage, SNAPSHOT_CACHE_KEY, null);
    if (cached && cached.updatedAt && Date.now() - cached.updatedAt < SNAPSHOT_TTL_MS && cached.diagrams) {
      return cached;
    }
  }

  const local = getLocalStats();
  const likes = getLocalLikes();
  const philList = catalog.philosophers || [];
  const workList = catalog.works || [];
  const worksBySlug = new Map(workList.map((w) => [w.slug, w]));

  // Fase 1 com concorrência controlada (lotes de 6) para evitar HTTP 429
  const phase1Keys = [
    "site-unique-visitors",
    "site-total-views",
    ...philList.map((p) => `p-${p.slug}`),
  ];
  const phase1Results = [];
  for (let i = 0; i < phase1Keys.length; i += 6) {
    if (i > 0) await sleep(450);
    const chunk = phase1Keys.slice(i, i + 6);
    phase1Results.push(...(await Promise.all(chunk.map((k) => getRemoteCount(k)))));
  }
  const [uniqueRes, sessionsRes, ...philRes] = phase1Results;

  const anyOnline =
    typeof uniqueRes === "number" ||
    typeof sessionsRes === "number" ||
    philRes.some((v) => typeof v === "number");

  if (!anyOnline) {
    return getLocalFallbackSnapshot(catalog);
  }

  const philosophers = {};
  philList.forEach((p, i) => {
    const remoteVal = typeof philRes[i] === "number" ? philRes[i] : 0;
    const localVal = Number(local.philosophers[p.slug]) || 0;
    philosophers[p.slug] = Math.max(remoteVal, localVal);
  });

  const works = {};
  const workLikes = {};
  for (const w of workList) {
    works[w.slug] = Number(local.works[w.slug]) || 0;
    workLikes[w.slug] = Number(likes.workCounts[w.slug]) || (likes.likedWorks.includes(w.slug) ? 1 : 0);
  }

  const philLikes = {};
  for (const p of philList) {
    philLikes[p.slug] = Number(likes.philCounts[p.slug]) || 0;
  }

  const diagrams = {};
  for (const d of DIAGRAM_CATALOG) {
    diagrams[d.id] = Number(local.diagrams[d.id]) || 0;
  }

  const uniqueVisitors = Math.max(
    typeof uniqueRes === "number" ? uniqueRes : 0,
    local.uniqueCounted ? 1 : 0
  );
  const totalSessions = Math.max(
    typeof sessionsRes === "number" ? sessionsRes : 0,
    local.sessions || 0
  );

  const emitPartial = () => {
    if (typeof onPartial === "function") {
      onPartial(
        buildSnapshot({
          online: true,
          partial: true,
          uniqueVisitors,
          totalSessions,
          philosophers,
          works,
          diagrams,
          workLikes,
          philLikes,
          updatedAt: Date.now(),
        })
      );
    }
  };

  emitPartial();

  // Fase 1b: busca curtidas por autor (demanda agregada — leve: 1 chave por autor)
  let keepFetching = true;
  for (let i = 0; i < philList.length; i += 6) {
    if (i > 0) await sleep(600);
    const batch = philList.slice(i, i + 6);
    keepFetching = await fetchBatchWithRetry(
      batch,
      (p) => `like-p-${p.slug}`,
      (p, val) => {
        philLikes[p.slug] = Math.max(val, Number(likes.philCounts[p.slug]) || 0);
      }
    );
    emitPartial();
    if (!keepFetching) break;
  }

  // Fase 2: busca apenas obras de autores com >0 acessos (ou já vistas/curtidas localmente)
  const candidateWorks = workList
    .filter(
      (w) =>
        (philosophers[w.philosopher] || 0) > 0 ||
        (philLikes[w.philosopher] || 0) > 0 ||
        (local.works[w.slug] || 0) > 0 ||
        likes.likedWorks.includes(w.slug)
    )
    .sort(
      (a, b) =>
        (philLikes[b.philosopher] || 0) - (philLikes[a.philosopher] || 0) ||
        (philosophers[b.philosopher] || 0) - (philosophers[a.philosopher] || 0)
    );

  const WORK_BATCH = 6;
  if (keepFetching) {
    for (let i = 0; i < candidateWorks.length; i += WORK_BATCH) {
      if (i > 0) await sleep(1200);
      const batch = candidateWorks.slice(i, i + WORK_BATCH);
      keepFetching = await fetchBatchWithRetry(
        batch,
        (w) => `w-${w.slug}`,
        (w, val) => {
          works[w.slug] = Math.max(val, Number(local.works[w.slug]) || 0);
        }
      );
      emitPartial();
      if (!keepFetching) break;
    }
  }

  // Fase 2b: busca curtidas das obras de autores com curtidas > 0 ou curtidas localmente
  const likeCandidateWorks = workList
    .filter((w) => (philLikes[w.philosopher] || 0) > 0 || likes.likedWorks.includes(w.slug))
    .sort((a, b) => (philLikes[b.philosopher] || 0) - (philLikes[a.philosopher] || 0));

  if (keepFetching && likeCandidateWorks.length > 0) {
    for (let i = 0; i < likeCandidateWorks.length; i += WORK_BATCH) {
      await sleep(1100);
      const batch = likeCandidateWorks.slice(i, i + WORK_BATCH);
      keepFetching = await fetchBatchWithRetry(
        batch,
        (w) => `like-w-${w.slug}`,
        (w, val) => {
          const prev = Number(likes.workCounts[w.slug]) || (likes.likedWorks.includes(w.slug) ? 1 : 0);
          workLikes[w.slug] = Math.max(val, prev);
        }
      );
      emitPartial();
      if (!keepFetching) break;
    }
  }

  // Fase 3: busca contadores dos diagramas (prioriza os já acessados localmente ou de autores/obras ativos)
  if (keepFetching) {
    await sleep(candidateWorks.length > 0 ? 1500 : 1000);
    const sortedDiagrams = [...DIAGRAM_CATALOG].sort((a, b) => {
      const aScore =
        ((local.diagrams[a.id] || 0) > 0 ? 4 : 0) +
        ((works[a.workSlug] || 0) > 0 ? 2 : 0) +
        ((philosophers[worksBySlug.get(a.workSlug)?.philosopher] || 0) > 0 ? 1 : 0);
      const bScore =
        ((local.diagrams[b.id] || 0) > 0 ? 4 : 0) +
        ((works[b.workSlug] || 0) > 0 ? 2 : 0) +
        ((philosophers[worksBySlug.get(b.workSlug)?.philosopher] || 0) > 0 ? 1 : 0);
      return bScore - aScore;
    });

    const DIAG_BATCH = 6;
    for (let i = 0; i < sortedDiagrams.length; i += DIAG_BATCH) {
      if (i > 0) await sleep(2000);
      const batch = sortedDiagrams.slice(i, i + DIAG_BATCH);
      keepFetching = await fetchBatchWithRetry(
        batch,
        (d) => `d-${d.id}`,
        (d, val) => {
          diagrams[d.id] = Math.max(val, Number(local.diagrams[d.id]) || 0);
        }
      );
      emitPartial();
      if (!keepFetching) break;
    }
  }

  const finalSnap = buildSnapshot({
    online: true,
    partial: false,
    uniqueVisitors,
    totalSessions,
    philosophers,
    works,
    diagrams,
    workLikes,
    philLikes,
    updatedAt: Date.now(),
  });
  writeJsonStorage(sessionStorage, SNAPSHOT_CACHE_KEY, finalSnap);
  writeJsonStorage(localStorage, PERSISTED_SNAPSHOT_KEY, finalSnap);
  return finalSnap;
}

function formatNum(n) {
  return Number(n || 0).toLocaleString("pt-BR");
}

function formatRelativeTime(ts) {
  const diffSec = Math.max(0, Math.round((Date.now() - ts) / 1000));
  if (diffSec < 10) return "agora mesmo";
  if (diffSec < 60) return `há ${diffSec}s`;
  const min = Math.round(diffSec / 60);
  if (min < 60) return `há ${min} min`;
  const hours = Math.round(min / 60);
  if (hours < 24) return `há ${hours} h`;
  const days = Math.round(hours / 24);
  return `há ${days} d`;
}

function renderRankListHtml(items, emptyMessage, labelFn) {
  if (!items.length) {
    return `<p class="stats-empty">${escapeHtml(emptyMessage)}</p>`;
  }
  const maxVal = items[0].count || 1;
  return `
    <ol class="stats-rank-list">
      ${items
        .map((item, idx) => {
          const pct = Math.max(4, Math.round((item.count / maxVal) * 100));
          const medal = idx === 0 ? "is-top-1" : idx === 1 ? "is-top-2" : idx === 2 ? "is-top-3" : "";
          return `
            <li class="stats-rank-item">
              <div class="stats-rank-row">
                <div class="stats-rank-left">
                  <span class="stats-rank-pos ${medal}">${idx + 1}</span>
                  <span class="nav-dot" style="background:${escapeHtml(item.accent || "var(--accent)")}"></span>
                  <a href="${escapeHtml(item.href)}" class="stats-rank-name">${escapeHtml(item.name)}</a>
                  ${item.meta ? `<span class="stats-rank-meta">${escapeHtml(item.meta)}</span>` : ""}
                </div>
                <span class="stats-rank-count">${formatNum(item.count)} ${labelFn(item.count)}</span>
              </div>
              <div class="stats-rank-bar" aria-hidden="true">
                <span style="width:${pct}%; background:${escapeHtml(item.accent || "var(--accent)")}"></span>
              </div>
            </li>
          `;
        })
        .join("")}
    </ol>
  `;
}

export async function renderStatsPage(view, catalog) {
  const localProgress = getAllReadingProgress();
  const localStats = getLocalStats();
  const localWorksCount = Math.max(Object.keys(localStats.works).length, localProgress.length);
  const localDiagramsCount = Object.values(localStats.diagrams).filter((n) => Number(n) > 0).length;
  const completedCount = localProgress.filter((p) => p.percent >= 100).length;

  view.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span><span>Estatísticas</span>
    </nav>
    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow">Painel de Audiência</span>
        <span class="work-card-steph">Sem cookies · Dados anônimos</span>
      </div>
      <h1>Estatísticas do Klughub Codex</h1>
      <p class="work-subtitle">Acompanhe os acessos únicos ao site, as obras mais lidas, os filósofos mais explorados e os diagramas interativos mais acessados pela comunidade.</p>
    </header>
    <div id="stats-dynamic-mount">
      <div class="state-box">Carregando estatísticas globais…</div>
    </div>
  `;

  const mount = view.querySelector("#stats-dynamic-mount");

  function paint(snap, loadingForce = false) {
    const worksBySlug = new Map((catalog.works || []).map((w) => [w.slug, w]));
    const philsBySlug = new Map((catalog.philosophers || []).map((p) => [p.slug, p]));

    const workRanking = Object.entries(snap.works || {})
      .filter(([, count]) => count > 0)
      .map(([slug, count]) => {
        const w = worksBySlug.get(slug);
        if (!w) return null;
        return {
          slug,
          name: w.title,
          meta: w.authorName || "",
          accent: w.accent,
          href: `#/obra/${w.slug}`,
          count,
        };
      })
      .filter(Boolean)
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const philRanking = Object.entries(snap.philosophers || {})
      .filter(([, count]) => count > 0)
      .map(([slug, count]) => {
        const p = philsBySlug.get(slug);
        if (!p) return null;
        return {
          slug,
          name: p.name,
          meta: p.status === "coming_soon" ? "Pipeline" : p.languageLabel || "",
          accent: p.accent,
          href: `#/filosofo/${p.slug}`,
          count,
        };
      })
      .filter(Boolean)
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const diagramRanking = DIAGRAM_CATALOG.map((item) => {
      const count = Number(snap.diagrams?.[item.id]) || 0;
      if (count <= 0) return null;
      return {
        id: item.id,
        name: item.title,
        meta: item.workTitle,
        description: item.description,
        accent: worksBySlug.get(item.workSlug)?.accent || "var(--accent)",
        href: `#/diagramas/${encodeURIComponent(item.id)}`,
        workHref: `#/obra/${item.workSlug}`,
        count,
      };
    })
      .filter(Boolean)
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const totalWorkHits = Object.values(snap.works || {}).reduce((acc, n) => acc + (Number(n) || 0), 0);
    const totalDiagramHits = Object.values(snap.diagrams || {}).reduce((acc, n) => acc + (Number(n) || 0), 0);
    const totalWorkLikes = Object.values(snap.workLikes || {}).reduce((acc, n) => acc + (Number(n) || 0), 0);
    const totalPhilLikes = Object.values(snap.philLikes || {}).reduce((acc, n) => acc + (Number(n) || 0), 0);
    const displayedLikes = Math.max(totalWorkLikes, totalPhilLikes);

    const workLikeRanking = Object.entries(snap.workLikes || {})
      .filter(([, count]) => count > 0)
      .map(([slug, count]) => {
        const w = worksBySlug.get(slug);
        if (!w) return null;
        return {
          slug,
          name: w.title,
          meta: w.authorName || "",
          accent: w.accent,
          href: `#/obra/${w.slug}`,
          count,
        };
      })
      .filter(Boolean)
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const philLikeRanking = Object.entries(snap.philLikes || {})
      .filter(([, count]) => count > 0)
      .map(([slug, count]) => {
        const p = philsBySlug.get(slug);
        if (!p) return null;
        return {
          slug,
          name: p.name,
          meta: p.languageLabel || "",
          accent: p.accent,
          href: `#/filosofo/${p.slug}`,
          count,
        };
      })
      .filter(Boolean)
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const topDiagram = diagramRanking[0] || null;

    const topDiagramHtml = topDiagram
      ? `
        <div class="stats-top-diagram">
          <div class="stats-top-diagram-head">
            <span class="stats-top-diagram-badge">★ Diagrama mais acessado</span>
            <span class="stats-rank-count">${formatNum(topDiagram.count)} ${topDiagram.count === 1 ? "acesso" : "acessos"}</span>
          </div>
          <a href="${escapeHtml(topDiagram.href)}" class="stats-top-diagram-title">${escapeHtml(topDiagram.name)}</a>
          <span class="stats-rank-meta">${escapeHtml(topDiagram.meta)}</span>
          <p class="stats-top-diagram-desc">${escapeHtml(topDiagram.description)}</p>
          <div class="stats-top-diagram-actions">
            <a href="${escapeHtml(topDiagram.href)}" class="btn btn-primary btn-sm">Abrir no Laboratório →</a>
            <a href="${escapeHtml(topDiagram.workHref)}" class="btn btn-secondary btn-sm">Ver obra</a>
          </div>
        </div>
      `
      : "";

    mount.innerHTML = `
      <div class="stats-status-bar">
        <span class="stats-status-pill ${snap.online ? "online" : "offline"}">
          <span class="stats-status-dot"></span>
          ${
            snap.online
              ? snap.stale
                ? `Último snapshot (${formatRelativeTime(snap.updatedAt)}) · sincronizando dados globais…`
                : snap.partial
                ? "Sincronizando ranking de obras e diagramas…"
                : `Contagem global ativa · atualizado ${formatRelativeTime(snap.updatedAt)}`
              : "Modo local (offline) — exibindo apenas dados deste navegador"
          }
        </span>
        <button type="button" class="btn btn-secondary btn-sm" data-stats-refresh ${loadingForce ? "disabled" : ""}>
          ${loadingForce ? "Atualizando…" : "Atualizar dados"}
        </button>
      </div>

      <section class="stats-kpi-grid" aria-label="Indicadores principais">
        <article class="stats-kpi-card stats-kpi-primary">
          <span class="stats-kpi-label">Acessos Únicos</span>
          <strong class="stats-kpi-value">${formatNum(snap.uniqueVisitors)}</strong>
          <span class="stats-kpi-sub">${snap.online ? "visitantes únicos no site" : "contagem local deste navegador"}</span>
        </article>
        <article class="stats-kpi-card">
          <span class="stats-kpi-label">Sessões de Leitura</span>
          <strong class="stats-kpi-value">${formatNum(snap.totalSessions)}</strong>
          <span class="stats-kpi-sub">aberturas registradas</span>
        </article>
        <article class="stats-kpi-card">
          <span class="stats-kpi-label">Leituras de Obras</span>
          <strong class="stats-kpi-value">${formatNum(totalWorkHits)}</strong>
          <span class="stats-kpi-sub">${workRanking.length} ${workRanking.length === 1 ? "obra acessada" : "obras acessadas"}</span>
        </article>
        <article class="stats-kpi-card">
          <span class="stats-kpi-label">Acessos a Diagramas</span>
          <strong class="stats-kpi-value">${formatNum(totalDiagramHits)}</strong>
          <span class="stats-kpi-sub">${diagramRanking.length} de ${DIAGRAM_CATALOG.length} modelos explorados</span>
        </article>
        <article class="stats-kpi-card">
          <span class="stats-kpi-label">Curtidas em Obras</span>
          <strong class="stats-kpi-value">♥ ${formatNum(displayedLikes)}</strong>
          <span class="stats-kpi-sub">${workLikeRanking.length} ${workLikeRanking.length === 1 ? "obra curtida" : "obras curtidas"}</span>
        </article>
      </section>

      <section class="stats-rankings-grid">
        <article class="stats-panel">
          <div class="stats-panel-head">
            <h2>Obras mais curtidas</h2>
            <span class="nav-badge">Top ${Math.max(workLikeRanking.length, 0)}</span>
          </div>
          ${renderRankListHtml(
            workLikeRanking,
            snap.partial
              ? "Carregando curtidas por obra…"
              : "Ainda não há curtidas registradas. Clique em ♡ Curtir no topo de qualquer obra para inaugurar o ranking!",
            (c) => (c === 1 ? "curtida" : "curtidas")
          )}
        </article>

        <article class="stats-panel">
          <div class="stats-panel-head">
            <h2>Autores com maior demanda (curtidas)</h2>
            <span class="nav-badge">Top ${Math.max(philLikeRanking.length, 0)}</span>
          </div>
          ${renderRankListHtml(
            philLikeRanking,
            snap.partial
              ? "Carregando demanda por autor…"
              : "As curtidas das obras se somam automaticamente por filósofo para guiar novos vídeos e traduções.",
            (c) => (c === 1 ? "curtida" : "curtidas")
          )}
        </article>

        <article class="stats-panel">
          <div class="stats-panel-head">
            <h2>Obras mais acessadas</h2>
            <span class="nav-badge">Top ${Math.max(workRanking.length, 0)}</span>
          </div>
          ${renderRankListHtml(
            workRanking,
            snap.partial
              ? "Carregando acessos por obra…"
              : "Ainda não há leituras registradas para obras. Abra qualquer livro para estrear o ranking!",
            (c) => (c === 1 ? "acesso" : "acessos")
          )}
        </article>

        <article class="stats-panel">
          <div class="stats-panel-head">
            <h2>Autores mais acessados</h2>
            <span class="nav-badge">Top ${Math.max(philRanking.length, 0)}</span>
          </div>
          ${renderRankListHtml(
            philRanking,
            "Ainda não há acessos registrados para autores. Visite um perfil ou obra para iniciar o ranking!",
            (c) => (c === 1 ? "acesso" : "acessos")
          )}
        </article>

        <article class="stats-panel stats-panel-wide">
          <div class="stats-panel-head">
            <h2>Diagramas mais acessados</h2>
            <span class="nav-badge">Top ${Math.max(diagramRanking.length, 0)}</span>
          </div>
          ${topDiagramHtml}
          ${renderRankListHtml(
            diagramRanking,
            snap.partial
              ? "Sincronizando acessos dos diagramas…"
              : "Ainda não há acessos registrados para diagramas. Explore o Laboratório de Diagramas ou os artigos analíticos para estrear o ranking!",
            (c) => (c === 1 ? "acesso" : "acessos")
          )}
        </article>
      </section>

      <article class="stats-privacy-card">
        <div>
          <h3>Sua leitura neste navegador</h3>
          <p>
            Você já explorou <strong>${formatNum(localWorksCount)} ${localWorksCount === 1 ? "obra" : "obras"}</strong>
            e <strong>${formatNum(localDiagramsCount)} ${localDiagramsCount === 1 ? "diagrama" : "diagramas"}</strong>
            ${completedCount > 0 ? `, concluiu <strong>${formatNum(completedCount)}</strong>` : ""}
            em <strong>${formatNum(localStats.sessions)} ${localStats.sessions === 1 ? "sessão" : "sessões"}</strong> neste dispositivo.
            <a href="#/salvos">Ver progresso e passagens salvas →</a>
          </p>
        </div>
        <div class="stats-privacy-note">
          <strong>Privacidade &amp; transparência:</strong> as estatísticas globais usam contadores anônimos via
          <em>Abacus</em> (sem cookies, sem fingerprinting e sem dados pessoais). Um acesso único é contado uma vez por navegador;
          leituras de obras, autores e diagramas são deduplicadas por sessão.
        </div>
      </article>
    `;

    mount.querySelector("[data-stats-refresh]")?.addEventListener("click", async () => {
      paint(snap, true);
      const refreshed = await fetchGlobalStats(catalog, {
        force: true,
        onPartial: (p) => paint(p, true),
      });
      paint(refreshed, false);
    });
  }

  const sessionCached = readJsonStorage(sessionStorage, SNAPSHOT_CACHE_KEY, null);
  if (sessionCached && sessionCached.updatedAt && Date.now() - sessionCached.updatedAt < SNAPSHOT_TTL_MS && sessionCached.diagrams) {
    paint(sessionCached, false);
    return;
  }

  const persisted = getPersistedSnapshot();
  if (persisted) {
    paint(persisted, true);
  }

  const snap = await fetchGlobalStats(catalog, {
    force: false,
    onPartial: (partialSnap) => paint(partialSnap, false),
  });
  paint(snap, false);
}

// Estatísticas globais anônimas (Abacus · CORS nativo · sem cookies) com espelho local em localStorage

import { escapeHtml } from "./markdown.js";
import { getAllReadingProgress } from "./reading-progress.js";

const ABACUS_BASE = "https://abacus.jasoncameron.dev";
const NAMESPACE = "gguillaux-github-io-klughub-codex";
const LOCAL_STATS_KEY = "klughub-codex-stats-local-v1";
const SESSION_SEEN_KEY = "klughub-codex-stats-session-v1";
const SNAPSHOT_CACHE_KEY = "klughub-codex-stats-snapshot-v1";
const SNAPSHOT_TTL_MS = 60_000;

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

function buildSnapshot({ online, partial, uniqueVisitors, totalSessions, philosophers, works, updatedAt }) {
  return { online, partial, uniqueVisitors, totalSessions, philosophers, works, updatedAt };
}

function getLocalFallbackSnapshot(catalog) {
  const local = getLocalStats();
  const philosophers = {};
  for (const p of catalog.philosophers || []) {
    philosophers[p.slug] = Number(local.philosophers[p.slug]) || 0;
  }
  const works = {};
  for (const w of catalog.works || []) {
    works[w.slug] = Number(local.works[w.slug]) || 0;
  }
  return buildSnapshot({
    online: false,
    partial: false,
    uniqueVisitors: local.uniqueCounted ? 1 : 0,
    totalSessions: local.sessions || 0,
    philosophers,
    works,
    updatedAt: Date.now(),
  });
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

export async function fetchGlobalStats(catalog, { force = false, onPartial = null } = {}) {
  if (!force) {
    const cached = readJsonStorage(sessionStorage, SNAPSHOT_CACHE_KEY, null);
    if (cached && cached.updatedAt && Date.now() - cached.updatedAt < SNAPSHOT_TTL_MS) {
      return cached;
    }
  }

  const local = getLocalStats();
  const philList = catalog.philosophers || [];
  const workList = catalog.works || [];

  // Fase 1 (~15 reqs, bem abaixo do limite 30/10s do Abacus)
  const [uniqueRes, sessionsRes, ...philRes] = await Promise.all([
    getRemoteCount("site-unique-visitors"),
    getRemoteCount("site-total-views"),
    ...philList.map((p) => getRemoteCount(`p-${p.slug}`)),
  ]);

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
  for (const w of workList) {
    works[w.slug] = Number(local.works[w.slug]) || 0;
  }

  const uniqueVisitors = Math.max(
    typeof uniqueRes === "number" ? uniqueRes : 0,
    local.uniqueCounted ? 1 : 0
  );
  const totalSessions = Math.max(
    typeof sessionsRes === "number" ? sessionsRes : 0,
    local.sessions || 0
  );

  if (typeof onPartial === "function") {
    onPartial(
      buildSnapshot({
        online: true,
        partial: true,
        uniqueVisitors,
        totalSessions,
        philosophers,
        works,
        updatedAt: Date.now(),
      })
    );
  }

  // Fase 2: busca apenas obras de autores com >0 acessos (ou já vistas localmente), respeitando o limite 30 req/10s
  const candidateWorks = workList
    .filter((w) => (philosophers[w.philosopher] || 0) > 0 || (local.works[w.slug] || 0) > 0)
    .sort((a, b) => (philosophers[b.philosopher] || 0) - (philosophers[a.philosopher] || 0));

  const BATCH_SIZE = 10;
  for (let i = 0; i < candidateWorks.length; i += BATCH_SIZE) {
    if (i > 0) await sleep(1200);
    const batch = candidateWorks.slice(i, i + BATCH_SIZE);
    const results = await Promise.all(batch.map((w) => getRemoteCount(`w-${w.slug}`)));
    let rateLimited = false;
    batch.forEach((w, bi) => {
      const val = results[bi];
      if (val === "rate_limited") {
        rateLimited = true;
      } else if (typeof val === "number") {
        works[w.slug] = Math.max(val, Number(local.works[w.slug]) || 0);
      }
    });
    if (rateLimited) {
      // Se atingir throttle, mantém os dados já obtidos e encerra gentilmente
      break;
    }
  }

  const finalSnap = buildSnapshot({
    online: true,
    partial: false,
    uniqueVisitors,
    totalSessions,
    philosophers,
    works,
    updatedAt: Date.now(),
  });
  writeJsonStorage(sessionStorage, SNAPSHOT_CACHE_KEY, finalSnap);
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
  return `há ${min} min`;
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
  const activePhils = (catalog.philosophers || []).filter((p) => p.status !== "coming_soon").length;
  const fullTranslated = (catalog.works || []).filter((w) => w.hasFullTranslation).length;
  const localProgress = getAllReadingProgress();
  const localStats = getLocalStats();
  const localWorksCount = Math.max(Object.keys(localStats.works).length, localProgress.length);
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
      <p class="work-subtitle">Acompanhe os acessos únicos ao site, as obras mais lidas e os filósofos mais explorados pela comunidade.</p>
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

    const totalWorkHits = Object.values(snap.works || {}).reduce((acc, n) => acc + (Number(n) || 0), 0);

    mount.innerHTML = `
      <div class="stats-status-bar">
        <span class="stats-status-pill ${snap.online ? "online" : "offline"}">
          <span class="stats-status-dot"></span>
          ${
            snap.online
              ? snap.partial
                ? "Sincronizando ranking de obras…"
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
          <span class="stats-kpi-label">Acervo Publicado</span>
          <strong class="stats-kpi-value">${(catalog.works || []).length}</strong>
          <span class="stats-kpi-sub">${activePhils} filósofos ativos · ${fullTranslated} integrais bilíngues</span>
        </article>
      </section>

      <section class="stats-rankings-grid">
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
      </section>

      <article class="stats-privacy-card">
        <div>
          <h3>Sua leitura neste navegador</h3>
          <p>
            Você já explorou <strong>${formatNum(localWorksCount)} ${localWorksCount === 1 ? "obra" : "obras"}</strong>
            ${completedCount > 0 ? ` e concluiu <strong>${formatNum(completedCount)}</strong>` : ""}
            em <strong>${formatNum(localStats.sessions)} ${localStats.sessions === 1 ? "sessão" : "sessões"}</strong> neste dispositivo.
            <a href="#/salvos">Ver progresso e passagens salvas →</a>
          </p>
        </div>
        <div class="stats-privacy-note">
          <strong>Privacidade &amp; transparência:</strong> as estatísticas globais usam contadores anônimos via
          <em>Abacus</em> (sem cookies, sem fingerprinting e sem dados pessoais). Um acesso único é contado uma vez por navegador;
          leituras de obras e autores são deduplicadas por sessão.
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

  const snap = await fetchGlobalStats(catalog, {
    force: false,
    onPartial: (partialSnap) => paint(partialSnap, false),
  });
  paint(snap, false);
}

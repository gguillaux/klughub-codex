// Orquestrador principal do Klughub Codex

import { parseMarkdown, escapeHtml } from "./markdown.js";
import { parseRoute, navigate } from "./router.js";
import { openGlossaryModal, renderGlossaryPage } from "./glossary.js";
import { initSearch } from "./search.js";
import { renderBilingualReader, renderFullTextReader, restoreFontScale, restoreReadingFont } from "./reader.js";
import { printStudyArticle } from "./pdf-export.js";
import { DIAGRAM_CATALOG, mountAllDiagramSlots, mountDiagram } from "./visuals/index.js";
import { getBookmarks, renderBookmarksPage } from "./bookmarks.js";
import { renderWorkQuiz } from "./quiz.js";
import { getBestWorkProgress } from "./reading-progress.js";
import { renderHomeView, renderWorkCardsGrid } from "./home-view.js";
import {
  renderSidebar as renderSidebarView,
  loadSidebarFilter,
  loadTreeState,
  sortPhilosophersBySurname,
  getPhilosopherSortKey,
} from "./sidebar.js";
import { renderTrailsPage } from "./trails.js";
import { initSelectionShare, applySharedQuoteHighlight, buildSharePayload, openShareDialog } from "./share.js";
import { getHighlights, initHighlightPopover, buildHighlightDeepHash } from "./highlights.js";
import { trackSiteVisit, trackWorkView, trackPhilosopherView, trackDiagramView, observeDiagramAccess, renderStatsPage, isWorkLiked, getWorkLikeCount, likeWork } from "./stats.js";

async function ensureQuizzesLoaded() {
  if (state.quizzes) return state.quizzes;
  if (!state.quizzesPromise) {
    state.quizzesPromise = fetchJson("./data/quizzes.json")
      .then((data) => {
        state.quizzes = data || { works: {} };
        return state.quizzes;
      })
      .catch(() => {
        state.quizzes = { works: {} };
        return state.quizzes;
      });
  }
  return state.quizzesPromise;
}

function attachDiagramTracking(rootEl, opts) {
  if (!rootEl) return;
  rootEl.querySelectorAll(".diagram-slot[data-diagram]").forEach((slot) => {
    observeDiagramAccess(slot.dataset.diagram, slot, opts);
  });
}

const APP_ROOT = new URL("../", import.meta.url);
const SIDEBAR_COLLAPSED_KEY = "klughub-codex-sidebar-collapsed";

const state = {
  catalog: null,
  glossary: null,
  quizzes: null,
  quizzesPromise: null,
  trails: { trails: [] },
  mdCache: new Map(),
  articlesBundlePromise: null,
  tocObserver: null,
  renderSeq: 0,
  homeFilter: "all",
  expanded: loadTreeState(),
  sidebarFilter: loadSidebarFilter(),
  activeReaderNav: null,
  activeShareContext: null,
  deferredInstallPrompt: null,
  isAppInstalled:
    (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) ||
    window.navigator.standalone === true,
};

function resolveAppUrl(path) {
  const clean = String(path || "").replace(/^\.\//, "");
  return new URL(clean, APP_ROOT).href;
}

async function fetchJson(path) {
  const url = resolveAppUrl(path);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Falha ao carregar ${url} (${res.status})`);
  return res.json();
}

async function loadArticlesBundle() {
  if (!state.articlesBundlePromise) {
    state.articlesBundlePromise = fetchJson("./data/articles.json").catch(() => null);
  }
  return state.articlesBundlePromise;
}

async function fetchMarkdown(path) {
  const normalizedKey = path.startsWith("./") ? path : `./${path.replace(/^\/+/, "")}`;
  if (state.mdCache.has(normalizedKey)) return state.mdCache.get(normalizedKey);

  const url = resolveAppUrl(normalizedKey);
  try {
    const res = await fetch(url);
    if (res.ok) {
      const text = await res.text();
      state.mdCache.set(normalizedKey, text);
      return text;
    }
  } catch (_) {
    // Recorre ao bundle data/articles.json abaixo
  }

  const bundle = await loadArticlesBundle();
  if (bundle && typeof bundle[normalizedKey] === "string") {
    state.mdCache.set(normalizedKey, bundle[normalizedKey]);
    return bundle[normalizedKey];
  }

  throw new Error(`Não foi possível carregar ${url} nem o bundle de artigos.`);
}

function renderErrorBox(target, title, message, onRetry) {
  target.innerHTML = `
    <div class="state-box state-error" role="alert">
      <strong>${escapeHtml(title)}</strong>
      <p>${escapeHtml(message)}</p>
      <p class="state-hint">Verifique sua conexão ou, em ambiente local, confirme se o servidor HTTP (<code>python3 -m http.server</code>) está ativo.</p>
      <button type="button" class="btn btn-primary btn-sm" data-retry>Tentar novamente</button>
    </div>
  `;
  target.querySelector("[data-retry]")?.addEventListener("click", onRetry);
}

function setupTheme() {
  const buttons = document.querySelectorAll("[data-set-theme]");
  function apply(theme) {
    document.documentElement.dataset.theme = theme;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setTheme === theme)));
    try {
      localStorage.setItem("klughub-codex-theme", theme);
    } catch (_) {}
  }
  const current = document.documentElement.dataset.theme || "light";
  buttons.forEach((b) => {
    b.setAttribute("aria-pressed", String(b.dataset.setTheme === current));
    b.addEventListener("click", () => apply(b.dataset.setTheme));
  });
}

function setupDialogs() {
  document.querySelectorAll("dialog.codex-dialog").forEach((dialog) => {
    dialog.querySelectorAll("[data-close-dialog]").forEach((btn) => {
      btn.addEventListener("click", () => dialog.close());
    });
    dialog.addEventListener("click", (e) => {
      const rect = dialog.getBoundingClientRect();
      const inside =
        rect.top <= e.clientY &&
        e.clientY <= rect.top + rect.height &&
        rect.left <= e.clientX &&
        e.clientX <= rect.left + rect.width;
      if (!inside) dialog.close();
    });
  });
}

function setupSidebarToggle() {
  const menuBtn = document.getElementById("menu-btn");
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebar-backdrop");
  const mobileMq = window.matchMedia("(max-width: 900px)");

  function syncSidebarAccessibility() {
    if (!menuBtn || !sidebar) return;
    if (mobileMq.matches) {
      const isOpen = document.body.classList.contains("sidebar-open");
      sidebar.inert = !isOpen;
      menuBtn.setAttribute("aria-expanded", String(isOpen));
      const label = isOpen ? "Fechar menu lateral" : "Abrir menu lateral";
      menuBtn.setAttribute("aria-label", label);
      menuBtn.setAttribute("title", label);
    } else {
      const isCollapsed = document.documentElement.classList.contains("sidebar-collapsed");
      const isOpen = !isCollapsed;
      sidebar.inert = isCollapsed;
      menuBtn.setAttribute("aria-expanded", String(isOpen));
      const label = isOpen ? "Recolher menu lateral (tecla B)" : "Expandir menu lateral (tecla B)";
      menuBtn.setAttribute("aria-label", isOpen ? "Recolher menu lateral" : "Expandir menu lateral");
      menuBtn.setAttribute("title", label);
    }
  }

  function closeMobileSidebar() {
    if (document.body.classList.contains("sidebar-open")) {
      document.body.classList.remove("sidebar-open");
      syncSidebarAccessibility();
      return true;
    }
    return false;
  }

  function toggleSidebar() {
    if (document.body.classList.contains("focus-mode")) return;
    if (mobileMq.matches) {
      const opening = !document.body.classList.contains("sidebar-open");
      document.body.classList.toggle("sidebar-open", opening);
      syncSidebarAccessibility();
    } else {
      const nextCollapsed = !document.documentElement.classList.contains("sidebar-collapsed");
      document.documentElement.classList.toggle("sidebar-collapsed", nextCollapsed);
      try {
        localStorage.setItem(SIDEBAR_COLLAPSED_KEY, String(nextCollapsed));
      } catch (_) {}
      syncSidebarAccessibility();
    }
  }

  menuBtn?.addEventListener("click", toggleSidebar);
  backdrop?.addEventListener("click", closeMobileSidebar);
  window.addEventListener("hashchange", closeMobileSidebar);
  if (typeof mobileMq.addEventListener === "function") {
    mobileMq.addEventListener("change", () => {
      if (!mobileMq.matches) {
        document.body.classList.remove("sidebar-open");
      }
      syncSidebarAccessibility();
    });
  } else if (typeof mobileMq.addListener === "function") {
    mobileMq.addListener(() => {
      if (!mobileMq.matches) {
        document.body.classList.remove("sidebar-open");
      }
      syncSidebarAccessibility();
    });
  }

  syncSidebarAccessibility();
  return { toggleSidebar, closeMobileSidebar, syncSidebarAccessibility };
}

function setupFocusModeAndShortcuts(sidebarControls) {
  const focusBtn = document.getElementById("focus-mode-btn");
  function setFocus(next) {
    document.body.classList.toggle("focus-mode", next);
    focusBtn?.setAttribute("aria-pressed", String(next));
  }
  focusBtn?.addEventListener("click", () => setFocus(!document.body.classList.contains("focus-mode")));

  window.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = document.activeElement?.tagName;
    const isTyping = ["INPUT", "TEXTAREA", "SELECT"].includes(tag) || document.activeElement?.isContentEditable;
    const anyDialogOpen = Boolean(document.querySelector("dialog[open]"));
    if (anyDialogOpen) return;

    if (e.key === "Escape") {
      if (sidebarControls?.closeMobileSidebar?.()) return;
      if (document.body.classList.contains("focus-mode")) {
        setFocus(false);
        return;
      }
    }
    if (isTyping) return;

    const k = e.key.toLowerCase();
    if (k === "f") {
      e.preventDefault();
      setFocus(!document.body.classList.contains("focus-mode"));
    } else if (k === "b") {
      e.preventDefault();
      sidebarControls?.toggleSidebar?.();
    } else if (k === "j") {
      state.activeReaderNav?.nextSection?.();
    } else if (k === "k") {
      state.activeReaderNav?.prevSection?.();
    }
  });
}

function setupReadingProgress() {
  const bar = document.getElementById("reading-progress-bar");
  if (!bar) return;
  let ticking = false;
  window.addEventListener(
    "scroll",
    () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(() => {
        const doc = document.documentElement;
        const max = doc.scrollHeight - doc.clientHeight;
        const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
        bar.style.width = `${pct}%`;
        ticking = false;
      });
    },
    { passive: true }
  );
}

async function handlePwaInstallClick() {
  if (state.isAppInstalled) return;
  if (state.deferredInstallPrompt) {
    state.deferredInstallPrompt.prompt();
    try {
      const choice = await state.deferredInstallPrompt.userChoice;
      if (choice?.outcome === "accepted") {
        state.isAppInstalled = true;
      }
    } catch (_) {}
    state.deferredInstallPrompt = null;
    updatePwaInstallBtn();
    return;
  }
  const installDialog = document.getElementById("install-dialog");
  if (installDialog && !installDialog.open) {
    installDialog.showModal();
  }
}

function renderSidebar(route) {
  return renderSidebarView(route, state, { onInstallClick: handlePwaInstallClick });
}

function renderToc(tocItems) {
  const panel = document.getElementById("toc-panel");
  const shell = document.getElementById("app-shell");
  if (state.tocObserver) {
    state.tocObserver.disconnect();
    state.tocObserver = null;
  }

  if (!tocItems || tocItems.length < 2) {
    panel.classList.add("hidden");
    shell.classList.add("no-toc");
    panel.innerHTML = "";
    return;
  }

  panel.classList.remove("hidden");
  shell.classList.remove("no-toc");
  panel.innerHTML = `
    <div class="toc-title">Nesta página</div>
    <ul class="toc-list">
      ${tocItems
        .map(
          (item) => `
            <li>
              <a href="#${escapeHtml(item.id)}" class="toc-link depth-${item.depth}" data-toc-id="${escapeHtml(item.id)}">
                ${escapeHtml(item.title)}
              </a>
            </li>
          `
        )
        .join("")}
    </ul>
  `;

  panel.querySelectorAll("[data-toc-id]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const target = document.getElementById(link.dataset.tocId);
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  const headings = tocItems.map((t) => document.getElementById(t.id)).filter(Boolean);
  const tocLinks = new Map([...panel.querySelectorAll("[data-toc-id]")].map((a) => [a.dataset.tocId, a]));

  state.tocObserver = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          tocLinks.forEach((a) => a.classList.remove("active"));
          tocLinks.get(entry.target.id)?.classList.add("active");
          break;
        }
      }
    },
    { rootMargin: "-72px 0px -70% 0px", threshold: 0 }
  );
  headings.forEach((h) => state.tocObserver.observe(h));
}

function appendFooter(view) {
  const footer = document.createElement("footer");
  footer.className = "site-footer";
  footer.innerHTML = `
    <div>
      <strong>${escapeHtml(state.catalog.site.name)}</strong> · ${escapeHtml(state.catalog.site.collectionLabel || "Acervo Filosófico")} · Licença MIT
    </div>
    <div class="site-footer-links">
      <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer">YouTube @klughub</a>
      <a href="${escapeHtml(state.catalog.site.repoUrl)}" target="_blank" rel="noopener noreferrer">GitHub</a>
      <a href="#/sobre">Fontes &amp; IA</a>
      <a href="#/trilhas">Trilhas</a>
      <a href="#/estatisticas">Estatísticas</a>
      <a href="#/glossario">Glossário</a>
    </div>
  `;
  view.appendChild(footer);
}

function bindGlossaryButtons(root) {
  root.addEventListener("click", (e) => {
    const btn = e.target.closest(".glossary-ref[data-term]");
    if (!btn) return;
    openGlossaryModal(btn.dataset.term, state.glossary, state.catalog);
  });
}

function renderHome(view) {
  return renderHomeView(view, {
    state,
    renderToc,
    appendFooter,
    sortPhilosophersBySurname,
    getPhilosopherSortKey,
  });
}

function buildSeqNavHtml(work) {
  const list = state.catalog.works.filter((w) => w.philosopher === work.philosopher);
  const idx = list.findIndex((w) => w.slug === work.slug);
  const prev = idx > 0 ? list[idx - 1] : null;
  const next = idx >= 0 && idx < list.length - 1 ? list[idx + 1] : null;
  if (!prev && !next) return "";

  return `
    <nav class="work-seq-nav" aria-label="Navegação entre obras">
      ${
        prev
          ? `<a href="#/obra/${escapeHtml(prev.slug)}" class="work-seq-card">
              <span class="work-seq-label">← Obra anterior</span>
              <span class="work-seq-title">${escapeHtml(prev.title)}</span>
            </a>`
          : `<div></div>`
      }
      ${
        next
          ? `<a href="#/obra/${escapeHtml(next.slug)}" class="work-seq-card next">
              <span class="work-seq-label">Próxima obra →</span>
              <span class="work-seq-title">${escapeHtml(next.title)}</span>
            </a>`
          : `<div></div>`
      }
    </nav>
  `;
}

function buildKlughubVideosHtml(work) {
  const videos = Array.isArray(work.youtubeVideos) ? work.youtubeVideos.filter((v) => v && v.url) : [];
  const searchQuery = encodeURIComponent(work.channelSearchQuery || `${work.authorName || ""} ${work.title}`.trim());
  const searchUrl = `https://www.youtube.com/@klughub/search?query=${searchQuery}`;

  if (videos.length > 0) {
    return `
      <section class="klughub-watch-card" aria-label="Vídeos relacionados no YouTube">
        <div class="klughub-watch-head">
          <span class="badge-eyebrow">YouTube · @klughub</span>
          <h3>Assista no canal Klughub</h3>
          <p>Vídeos relacionados a <strong>${escapeHtml(work.title)}</strong> publicados no @klughub.</p>
        </div>
        <div class="klughub-video-list">
          ${videos
            .map(
              (v) => `
                <a href="${escapeHtml(v.url)}" target="_blank" rel="noopener noreferrer" class="klughub-video-item">
                  <span>▶</span>
                  <span>${escapeHtml(v.title || work.title)}</span>
                  <span style="margin-left:auto;">↗</span>
                </a>
              `
            )
            .join("")}
        </div>
      </section>
    `;
  }

  return `
    <section class="klughub-watch-card" aria-label="Canal Klughub no YouTube">
      <div class="klughub-watch-head">
        <span class="badge-eyebrow">YouTube · @klughub</span>
        <h3>Assista no @klughub</h3>
        <p>Aprofunde <strong>${escapeHtml(work.title)}</strong> com ensaios em vídeo sobre filosofia, literatura e IA generativa no canal oficial Klughub.</p>
      </div>
      <div class="klughub-watch-actions">
        <a href="${searchUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">Buscar sobre esta obra no @klughub ↗</a>
        <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">Abrir canal @klughub ↗</a>
      </div>
    </section>
  `;
}

async function renderWork(view, slug, tab, sectionId, seq, shareTarget = null) {
  const work = state.catalog.works.find((w) => w.slug === slug);
  if (!work) {
    renderHome(view);
    return;
  }

  if (work.isExcerptOnly && tab === "integral") {
    tab = "leitura";
  }

  view.classList.toggle("wide", tab !== "estudo");
  document.title = `${work.title} — Klughub Codex`;
  trackWorkView(work);

  const phil = state.catalog.philosophers.find((p) => p.slug === work.philosopher);
  const philName = phil ? phil.name : (work.authorName || "Filosofia");
  const refBadge = work.stephanusRange ? `Stephanus ${work.stephanusRange}` : (work.structureLabel || work.date);
  const sourceBadge = work.sourceBadge || (work.gutenbergId ? `Gutenberg #${work.gutenbergId}` : "Fonte Crítica (DE)");
  const origUrl = work.originalTextUrl || work.greekRepoUrl;
  const origLabel = work.originalTextLabel || "Texto original";
  const integralTabLabel = work.hasFullTranslation ? "Texto Integral (Bilíngue)" : "Texto Integral (Original)";

  const initialLiked = isWorkLiked(work.slug);
  view.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span>
      <a href="#/filosofo/${escapeHtml(work.philosopher)}">${escapeHtml(philName)}</a><span>/</span>
      <span>${escapeHtml(work.title)}</span>
    </nav>

    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow" style="color:${escapeHtml(work.accent)}; border-color:${escapeHtml(work.accent)}44;">${escapeHtml(work.period)}</span>
        <span class="work-card-steph">${escapeHtml(refBadge)}</span>
        <span class="work-card-steph">${escapeHtml(sourceBadge)}</span>
        ${work.hasFullTranslation ? `<span class="badge-integral">Integral Bilíngue</span>` : ""}
        ${work.isExcerptOnly ? `<span class="badge-excerpt">Trechos Canônicos</span>` : ""}
        <button
          type="button"
          class="work-like-btn${initialLiked ? " is-liked" : ""}"
          id="work-like-btn"
          aria-pressed="${initialLiked}"
          aria-label="${initialLiked ? "Obra curtida" : "Curtir esta obra"}"
          title="${initialLiked ? "Obrigado por curtir esta obra!" : "Curtir esta obra para ajudar a priorizar estudos e vídeos no @klughub"}"
        >
          <span class="work-like-icon" aria-hidden="true">${initialLiked ? "♥" : "♡"}</span>
          <span class="work-like-label">${initialLiked ? "Curtido" : "Curtir"}</span>
          <span class="work-like-count" id="work-like-count" hidden>0</span>
        </button>
      </div>
      <h1>${escapeHtml(work.title)}</h1>
      <p class="work-subtitle">${escapeHtml(work.greekTitle)} · ${escapeHtml(work.englishTitle)}</p>
      <div class="work-meta-grid">
        <span class="work-meta-item"><strong>Data:</strong> ${escapeHtml(work.date)}</span>
        <span class="work-meta-item"><strong>Nível:</strong> ${escapeHtml(work.difficulty)}</span>
        <span class="work-meta-item"><strong>Estudo:</strong> ~${work.readTimeMinutes} min</span>
        ${origUrl ? `<span class="work-meta-item"><a href="${escapeHtml(origUrl)}" target="_blank" rel="noopener noreferrer">${escapeHtml(origLabel)} ↗</a></span>` : ""}
      </div>
    </header>

    <div class="tabs" role="tablist" aria-label="Modos de estudo da obra">
      <button type="button" class="tab-btn" role="tab" aria-selected="${tab === "estudo"}" tabindex="${tab === "estudo" ? "0" : "-1"}" data-tab="estudo">Estudo &amp; Análise</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="${tab === "leitura"}" tabindex="${tab === "leitura" ? "0" : "-1"}" data-tab="leitura">Passagens Bilíngues (IA + Original)</button>
      ${
        work.isExcerptOnly
          ? ""
          : `<button type="button" class="tab-btn" role="tab" aria-selected="${tab === "integral"}" tabindex="${tab === "integral" ? "0" : "-1"}" data-tab="integral">${escapeHtml(integralTabLabel)}</button>`
      }
    </div>

    <div id="work-tab-panel" role="tabpanel"></div>
  `;

  const likeBtn = view.querySelector("#work-like-btn");
  const likeCountEl = view.querySelector("#work-like-count");
  const updateLikeUi = (liked, count) => {
    if (!likeBtn) return;
    likeBtn.classList.toggle("is-liked", liked);
    likeBtn.setAttribute("aria-pressed", String(liked));
    likeBtn.setAttribute("aria-label", liked ? `Obra curtida (${count})` : `Curtir esta obra (${count})`);
    likeBtn.title = liked
      ? "Obrigado por curtir esta obra!"
      : "Curtir esta obra para ajudar a priorizar estudos e vídeos no @klughub";
    const iconEl = likeBtn.querySelector(".work-like-icon");
    const labelEl = likeBtn.querySelector(".work-like-label");
    if (iconEl) iconEl.textContent = liked ? "♥" : "♡";
    if (labelEl) labelEl.textContent = liked ? "Curtido" : "Curtir";
    if (likeCountEl) {
      if (count > 0) {
        likeCountEl.hidden = false;
        likeCountEl.textContent = Number(count).toLocaleString("pt-BR");
      } else {
        likeCountEl.hidden = true;
      }
    }
  };
  if (likeBtn) {
    getWorkLikeCount(work.slug).then((cnt) => {
      if (seq === state.renderSeq) updateLikeUi(isWorkLiked(work.slug), cnt);
    });
    likeBtn.addEventListener("click", async () => {
      if (isWorkLiked(work.slug)) return;
      const cur = Number((likeCountEl?.textContent || "0").replace(/\D/g, "")) || 0;
      updateLikeUi(true, cur + 1);
      likeBtn.classList.add("just-liked");
      setTimeout(() => likeBtn.classList.remove("just-liked"), 360);
      const res = await likeWork(work);
      if (seq === state.renderSeq) updateLikeUi(res.liked, res.count);
    });
  }

  const tabButtons = [...view.querySelectorAll("[data-tab]")];
  const activateTab = (next) => {
    navigate(next === "estudo" ? `#/obra/${work.slug}` : `#/obra/${work.slug}/${next}`);
  };
  tabButtons.forEach((btn, idx) => {
    btn.addEventListener("click", () => activateTab(btn.dataset.tab));
    btn.addEventListener("keydown", (e) => {
      let targetIdx = null;
      if (e.key === "ArrowRight") targetIdx = (idx + 1) % tabButtons.length;
      else if (e.key === "ArrowLeft") targetIdx = (idx - 1 + tabButtons.length) % tabButtons.length;
      else if (e.key === "Home") targetIdx = 0;
      else if (e.key === "End") targetIdx = tabButtons.length - 1;
      if (targetIdx !== null) {
        e.preventDefault();
        tabButtons[targetIdx].focus();
        activateTab(tabButtons[targetIdx].dataset.tab);
      }
    });
  });

  const panel = view.querySelector("#work-tab-panel");
  state.activeShareContext = {
    author: philName,
    workTitle: work.title,
    sectionTitle: tab === "estudo" ? "Estudo & Análise" : "",
    baseHash: tab === "estudo" ? `#/obra/${work.slug}` : `#/obra/${work.slug}/${tab}`,
  };

  if (tab === "estudo") {
    panel.innerHTML = `<div class="state-box">Carregando artigo analítico…</div>`;
    try {
      const md = await fetchMarkdown(work.contentPath);
      if (seq !== state.renderSeq) return;
      const parsed = parseMarkdown(md);
      const cleanHtml = parsed.html.replace(/^\s*<h1[^>]*>.*?<\/h1>\s*/i, "");
      panel.innerHTML = `<div class="study-actions"><button type="button" class="print-btn" data-print-study title="Imprimir ou salvar este artigo em PDF">Imprimir / PDF</button></div><article class="prose">${cleanHtml}</article><div id="work-quiz-mount"></div>${buildKlughubVideosHtml(work)}${buildSeqNavHtml(work)}`;
      panel.querySelector("[data-print-study]")?.addEventListener("click", () => {
        printStudyArticle(work, panel.querySelector("article.prose"));
      });
      mountAllDiagramSlots(panel);
      attachDiagramTracking(panel, { dwellMs: 800, threshold: 0.35 });
      renderWorkQuiz(panel.querySelector("#work-quiz-mount"), work.slug, await ensureQuizzesLoaded());
      renderToc(parsed.toc);
      if (shareTarget && (shareTarget.quote || shareTarget.paraIdx !== null)) {
        applySharedQuoteHighlight(panel, shareTarget);
      }
    } catch (err) {
      if (seq !== state.renderSeq) return;
      renderErrorBox(panel, "Erro ao carregar conteúdo", err.message, () => renderCurrentRoute());
      renderToc([]);
    }
  } else if (tab === "leitura") {
    renderToc([]);
    const nav = await renderBilingualReader(panel, work, sectionId, shareTarget);
    if (seq !== state.renderSeq) return;
    state.activeReaderNav = nav;
  } else {
    renderToc([]);
    const nav = await renderFullTextReader(panel, work, sectionId, shareTarget);
    if (seq !== state.renderSeq) return;
    state.activeReaderNav = nav;
  }

  appendFooter(view);
}

async function renderMarkdownPage(view, { breadcrumb, path, titleSuffix, afterHtml = "", beforeHtml = "", proseClass = "" }, seq) {
  view.classList.remove("wide");
  view.innerHTML = `<nav class="breadcrumbs" aria-label="Caminho">${breadcrumb}</nav>${beforeHtml}<div class="state-box">Carregando página…</div>`;
  try {
    const md = await fetchMarkdown(path);
    if (seq !== state.renderSeq) return;
    const parsed = parseMarkdown(md);
    document.title = `${titleSuffix} — Klughub Codex`;
    view.innerHTML = `
      <nav class="breadcrumbs" aria-label="Caminho">${breadcrumb}</nav>
      ${beforeHtml}
      <article class="prose${proseClass ? ` ${proseClass}` : ""}">${parsed.html}</article>
      ${afterHtml}
    `;
    mountAllDiagramSlots(view);
    attachDiagramTracking(view, { dwellMs: 800, threshold: 0.35 });
    renderToc(parsed.toc);
  } catch (err) {
    if (seq !== state.renderSeq) return;
    renderErrorBox(view, "Erro ao carregar artigo", err.message, () => renderCurrentRoute());
    renderToc([]);
  }
  appendFooter(view);
}

function buildPhilosopherHeroHtml(phil) {
  if (!phil?.portraitPath) return "";
  const accent = escapeHtml(phil.accent || "var(--accent)");
  const metaParts = [phil.dates, phil.origin].filter(Boolean).map((x) => escapeHtml(x));
  const quoteHtml = phil.quote
    ? `
      <blockquote class="philosopher-hero-quote" style="border-left-color:${accent};">
        <p>“${escapeHtml(phil.quote)}”</p>
        ${phil.quoteSource ? `<cite>— ${escapeHtml(phil.quoteSource)}</cite>` : ""}
      </blockquote>
    `
    : "";
  return `
    <section class="philosopher-hero-plate" aria-label="Apresentação ilustrada de ${escapeHtml(phil.name)}">
      <figure class="philosopher-portrait-frame" style="--plate-accent:${accent};">
        <img
          src="${escapeHtml(phil.portraitPath)}"
          alt="Ilustração Art Nouveau de ${escapeHtml(phil.name)}"
          width="480"
          height="640"
          loading="eager"
          decoding="async"
        />
      </figure>
      <div class="philosopher-hero-copy">
        <div class="philosopher-hero-badges">
          <span class="badge-eyebrow" style="color:${accent}; border-color:${accent}44;">${escapeHtml(phil.era || phil.historicalPeriod || "Filosofia")}</span>
          ${phil.languageLabel ? `<span class="work-card-steph">${escapeHtml(phil.languageLabel)}</span>` : ""}
        </div>
        <h1>${escapeHtml(phil.name)}</h1>
        ${metaParts.length ? `<p class="philosopher-hero-meta">${metaParts.join(" · ")}</p>` : ""}
        ${phil.summary ? `<p class="philosopher-hero-summary">${escapeHtml(phil.summary)}</p>` : ""}
        ${quoteHtml}
      </div>
    </section>
  `;
}

function buildPhilosopherWorksSection(phil) {
  const sections = [];
  const activeWorks = state.catalog.works.filter((w) => w.philosopher === phil.slug);
  if (activeWorks.length > 0) {
    sections.push(`
      <section class="profile-works-section">
        <h2>Obras de ${escapeHtml(phil.name)} no Codex</h2>
        ${renderWorkCardsGrid(activeWorks)}
      </section>
    `);
  }
  if (Array.isArray(phil.plannedWorks) && phil.plannedWorks.length > 0) {
    sections.push(`
      <section class="profile-works-section">
        <h2>Obras no pipeline (${escapeHtml(phil.plannedLabel || "Roteiro")})</h2>
        <div class="cards-grid">
          ${phil.plannedWorks
            .map((pw) => {
              const badgeText = pw.sourceLabel || (pw.gutenbergId ? `Gutenberg #${pw.gutenbergId}` : "Backlog");
              const descText =
                pw.summary ||
                (pw.onChannel
                  ? "Já possui análise publicada no canal @klughub no YouTube."
                  : "Prevista para a próxima etapa de curadoria e tradução por IA.");
              const sourceBtn = pw.sourceUrl
                ? `<a href="${escapeHtml(pw.sourceUrl)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">Fonte original ↗</a>`
                : "";
              return `
                <article class="work-card planned-card">
                  <div class="work-card-top">
                    <span class="work-card-greek">${escapeHtml(pw.originalTitle ? `${pw.originalTitle} · ${pw.year}` : pw.year)}</span>
                    <span class="work-card-steph">${escapeHtml(badgeText)}</span>
                  </div>
                  <h3>${escapeHtml(pw.title)}</h3>
                  <p class="work-card-desc">${escapeHtml(descText)}</p>
                  <div class="work-card-actions">
                    ${sourceBtn}
                    <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">Acompanhar no @klughub ↗</a>
                  </div>
                </article>
              `;
            })
            .join("")}
        </div>
      </section>
    `);
  }
  return sections.join("\n");
}

function renderDiagramsLab(view, focusDiagramId = null) {
  view.classList.add("wide");
  renderToc([]);
  document.title = "Laboratório de Diagramas — Klughub Codex";

  view.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span><span>Laboratório de Diagramas</span>
    </nav>
    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow">Visualizações Interativas · JS / SVG</span>
        <span class="work-card-steph">${DIAGRAM_CATALOG.length} modelos</span>
      </div>
      <h1>Laboratório de Diagramas</h1>
      <p class="work-subtitle">Explore todas as ilustrações e simuladores filosóficos do Klughub Codex em uma única página.</p>
    </header>
    <div id="diagrams-lab-mount"></div>
  `;

  const mount = view.querySelector("#diagrams-lab-mount");
  let focusedEl = null;
  for (const item of DIAGRAM_CATALOG) {
    const wrap = document.createElement("section");
    wrap.className = "lab-diagram-section";
    wrap.dataset.diagramSection = item.id;
    wrap.style.marginBottom = "2rem";
    wrap.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:-0.75rem;">
        <span class="nav-group-label" style="padding:0;">${escapeHtml(item.workTitle)}</span>
        <a href="#/obra/${escapeHtml(item.workSlug)}" class="btn btn-ghost btn-sm">Ir para a obra →</a>
      </div>
      <div class="lab-slot"></div>
    `;
    mount.appendChild(wrap);
    const slotEl = wrap.querySelector(".lab-slot");
    mountDiagram(item.id, slotEl);
    observeDiagramAccess(item.id, slotEl, { dwellMs: 1500, threshold: 0.45 });
    if (focusDiagramId && item.id === focusDiagramId) {
      focusedEl = wrap;
    }
  }
  appendFooter(view);

  if (focusedEl) {
    trackDiagramView(focusDiagramId);
    focusedEl.classList.add("is-focused");
    requestAnimationFrame(() => {
      focusedEl.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
  return Boolean(focusedEl);
}

async function renderCurrentRoute() {
  const seq = ++state.renderSeq;
  state.activeReaderNav?.destroy?.();
  state.activeReaderNav = null;
  state.activeShareContext = null;
  const route = parseRoute();
  renderSidebar(route);
  const view = document.getElementById("app-view");
  const shareTarget =
    route.quote || (typeof route.paraIdx === "number" && route.paraIdx >= 0)
      ? { paraIdx: route.paraIdx, quote: route.quote }
      : null;

  let didFocusDiagram = false;
  if (route.name === "home") {
    renderHome(view);
  } else if (route.name === "work") {
    await renderWork(view, route.slug, route.tab, route.sectionId || null, seq, shareTarget);
  } else if (route.name === "bookmarks") {
    view.classList.remove("wide");
    renderToc([]);
    document.title = "Passagens Salvas — Klughub Codex";
    renderBookmarksPage(view, state.catalog);
    appendFooter(view);
  } else if (route.name === "trails") {
    renderTrailsPage(view, state.catalog, state.trails, { renderToc, appendFooter });
  } else if (route.name === "stats") {
    view.classList.add("wide");
    renderToc([]);
    document.title = "Estatísticas — Klughub Codex";
    await renderStatsPage(view, state.catalog);
    appendFooter(view);
  } else if (route.name === "philosopher") {
    const phil = state.catalog.philosophers.find((p) => p.slug === route.slug);
    if (!phil) {
      renderHome(view);
      return;
    }
    trackPhilosopherView(phil.slug);
    state.activeShareContext = {
      author: phil.name,
      workTitle: phil.name,
      sectionTitle: "Perfil filosófico",
      baseHash: `#/filosofo/${phil.slug}`,
    };
    const heroHtml = buildPhilosopherHeroHtml(phil);
    await renderMarkdownPage(
      view,
      {
        breadcrumb: `<a href="#/">Início</a><span>/</span><span>${escapeHtml(phil.name)}</span>`,
        path: phil.contentPath,
        titleSuffix: phil.name,
        beforeHtml: heroHtml,
        proseClass: heroHtml ? "prose-has-hero" : "",
        afterHtml: buildPhilosopherWorksSection(phil),
      },
      seq
    );
    if (seq === state.renderSeq && shareTarget) {
      applySharedQuoteHighlight(view, shareTarget);
    }
  } else if (route.name === "glossary") {
    view.classList.add("wide");
    renderToc([]);
    document.title = "Glossário Filosófico — Klughub Codex";
    renderGlossaryPage(view, state.glossary, state.catalog);
    appendFooter(view);
  } else if (route.name === "diagrams") {
    didFocusDiagram = renderDiagramsLab(view, route.diagramId);
  } else if (route.name === "about") {
    state.activeShareContext = {
      author: "Klughub Codex",
      workTitle: "Sobre o Klughub Codex",
      sectionTitle: "",
      baseHash: "#/sobre",
    };
    await renderMarkdownPage(
      view,
      {
        breadcrumb: `<a href="#/">Início</a><span>/</span><span>Sobre</span>`,
        path: "./content/sobre.md",
        titleSuffix: "Sobre",
      },
      seq
    );
  }

  if (seq === state.renderSeq && !shareTarget && !didFocusDiagram) {
    window.scrollTo({ top: 0, behavior: "instant" });
  }
}

function updatePwaInstallBtn() {
  const btn = document.getElementById("pwa-install-btn");
  if (!btn) return;
  btn.disabled = state.isAppInstalled;
  const label = btn.querySelector("span");
  if (label) {
    label.textContent = state.isAppInstalled ? "App instalado ✓" : "Instalar o app";
  }
}

async function boot() {
  setupTheme();
  restoreFontScale();
  restoreReadingFont();
  setupDialogs();
  const sidebarControls = setupSidebarToggle();
  setupFocusModeAndShortcuts(sidebarControls);
  setupReadingProgress();

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    state.deferredInstallPrompt = e;
    updatePwaInstallBtn();
  });

  window.addEventListener("appinstalled", () => {
    state.isAppInstalled = true;
    state.deferredInstallPrompt = null;
    updatePwaInstallBtn();
  });

  const updateSavedBadge = () => {
    const badge = document.getElementById("bookmarks-nav-badge");
    if (badge) badge.textContent = String(getBookmarks().length + getHighlights().length);
  };
  window.addEventListener("codex:bookmarks-changed", updateSavedBadge);
  window.addEventListener("codex:highlights-changed", updateSavedBadge);

  window.addEventListener("codex:progress-changed", (e) => {
    const slug = e.detail?.slug;
    if (!slug) return;
    const badges = document.querySelectorAll(`[data-nav-prog="${CSS.escape(slug)}"]`);
    if (!badges.length) return;
    const prog = getBestWorkProgress(slug);
    badges.forEach((badge) => {
      if (prog && prog.percent > 0) {
        badge.hidden = false;
        badge.textContent = prog.percent >= 100 ? "✓" : `${prog.percent}%`;
        badge.classList.toggle("done", prog.percent >= 100);
      } else {
        badge.hidden = true;
        badge.textContent = "";
        badge.classList.remove("done");
      }
    });
  });

  if (
    "serviceWorker" in navigator &&
    (location.protocol === "https:" || location.hostname === "localhost" || location.hostname === "127.0.0.1")
  ) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }

  const view = document.getElementById("app-view");
  bindGlossaryButtons(view);

  try {
    const [catalog, glossary, trails] = await Promise.all([
      fetchJson("./data/catalog.json"),
      fetchJson("./data/glossary.json"),
      fetchJson("./data/trails.json").catch(() => ({ trails: [] })),
    ]);
    state.catalog = catalog;
    state.glossary = glossary;
    state.trails = trails;

    initSearch({ catalog, glossary, trails });
    trackSiteVisit();
    initHighlightPopover({
      onShare: (h) => {
        const deepHash = buildHighlightDeepHash(h).split("?")[0];
        openShareDialog(
          buildSharePayload({
            quote: h.quote,
            author: h.authorName || "Klughub Codex",
            workTitle: h.workTitle || "",
            sectionTitle: h.sectionTitle || "",
            baseHash: deepHash,
            paraIdx: h.paraIdx,
          })
        );
      },
    });
    initSelectionShare(() => {
      const base = state.activeShareContext || {};
      const readerCtx = state.activeReaderNav?.getShareContext?.();
      if (readerCtx) {
        return {
          ...base,
          sectionTitle: readerCtx.sectionTitle || base.sectionTitle || "",
          baseHash: readerCtx.baseHash || base.baseHash || window.location.hash,
        };
      }
      return base;
    });
    window.addEventListener("hashchange", renderCurrentRoute);
    await renderCurrentRoute();
  } catch (err) {
    renderErrorBox(view, "Erro ao iniciar o Klughub Codex", err.message, () => window.location.reload());
  }
}

boot();

// Orquestrador principal do Klughub Codex

import { parseMarkdown, escapeHtml } from "./markdown.js";
import { parseRoute, navigate } from "./router.js";
import { openGlossaryModal, renderGlossaryPage } from "./glossary.js";
import { initSearch } from "./search.js";
import { renderBilingualReader, renderFullTextReader, restoreFontScale, restoreReadingFont } from "./reader.js";
import { DIAGRAM_CATALOG, mountAllDiagramSlots, mountDiagram } from "./visuals/index.js";
import { getBookmarks, renderBookmarksPage } from "./bookmarks.js";
import { renderWorkQuiz } from "./quiz.js";
import { getBestWorkProgress } from "./reading-progress.js";
import { initSelectionShare, applySharedQuoteHighlight } from "./share.js";
import { trackSiteVisit, trackWorkView, trackPhilosopherView, trackDiagramView, observeDiagramAccess, renderStatsPage } from "./stats.js";

function attachDiagramTracking(rootEl, opts) {
  if (!rootEl) return;
  rootEl.querySelectorAll(".diagram-slot[data-diagram]").forEach((slot) => {
    observeDiagramAccess(slot.dataset.diagram, slot, opts);
  });
}

const APP_ROOT = new URL("../", import.meta.url);
const TREE_STORAGE_KEY = "klughub-codex-sidebar-tree";
const SIDEBAR_COLLAPSED_KEY = "klughub-codex-sidebar-collapsed";
const SIDEBAR_FILTER_KEY = "klughub-codex-sidebar-filter";
const VALID_SIDEBAR_VIEWS = ["author", "nationality", "theme"];

function loadSidebarFilter() {
  try {
    const raw = localStorage.getItem(SIDEBAR_FILTER_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      const view = VALID_SIDEBAR_VIEWS.includes(parsed?.view) ? parsed.view : "author";
      const value = typeof parsed?.value === "string" ? parsed.value : "";
      return { view, value };
    }
  } catch (_) {}
  return { view: "author", value: "" };
}

function saveSidebarFilter() {
  try {
    localStorage.setItem(SIDEBAR_FILTER_KEY, JSON.stringify(state.sidebarFilter));
  } catch (_) {}
}

function comparePt(a, b) {
  return String(a).localeCompare(String(b), "pt-BR", { sensitivity: "base" });
}

function getPhilosopherSortKey(p) {
  const explicit = (p?.sortName || "").trim();
  if (explicit) return explicit;
  const parts = String(p?.name || "").trim().split(/\s+/);
  return parts[parts.length - 1] || "";
}

function sortPhilosophersBySurname(list) {
  return [...list].sort((a, b) => comparePt(getPhilosopherSortKey(a), getPhilosopherSortKey(b)));
}

const state = {
  catalog: null,
  glossary: null,
  quizzes: { works: {} },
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

function loadTreeState() {
  try {
    const raw = sessionStorage.getItem(TREE_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      return {
        philosophers: parsed.philosophers || { platao: true },
        works: parsed.works || {},
      };
    }
  } catch (_) {}
  return {
    philosophers: { platao: true, aristoteles: true, spinoza: true, schopenhauer: true, nietzsche: true, bergson: true, schleiermacher: true, dilthey: true, montaigne: true, descartes: true, hobbes: true, locke: true, hume: true, maquiavel: true, galileu: true },
    works: {},
  };
}

function saveTreeState() {
  try {
    sessionStorage.setItem(TREE_STORAGE_KEY, JSON.stringify(state.expanded));
  } catch (_) {}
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

const CHEVRON_SVG = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 4 4 4-4 4"/></svg>`;

function renderPhilosopherTreeItem(p, route, idPrefix = "") {
  const philWorks = state.catalog.works.filter((w) => w.philosopher === p.slug);
  const isPhilOpen = Boolean(state.expanded.philosophers[p.slug]);
  const isPhilActive = route.name === "philosopher" && route.slug === p.slug;
  const childrenId = `nav-children-${idPrefix}${p.slug}`;
  const badge =
    p.status === "coming_soon"
      ? `<span class="nav-badge soon">Em breve</span>`
      : `<span class="nav-badge">${philWorks.length} obras</span>`;

  const plannedItems =
    Array.isArray(p.plannedWorks) && p.plannedWorks.length > 0
      ? p.plannedWorks
          .map(
            (pw) => `
              <li>
                <a href="#/filosofo/${escapeHtml(p.slug)}" class="nav-link planned" title="No pipeline — ver no perfil de ${escapeHtml(p.name)}">
                  <span class="nav-link-inner">
                    <span class="nav-dot"></span>
                    <span>${escapeHtml(pw.title)}</span>
                  </span>
                  <span class="nav-badge soon">Em breve</span>
                </a>
              </li>
            `
          )
          .join("")
      : "";

  let childrenHtml = "";
  if (philWorks.length > 0) {
    const worksItems = philWorks
      .map((w) => {
        const isWorkOpen = Boolean(state.expanded.works[w.slug]);
        const isWorkActive = route.name === "work" && route.slug === w.slug;
        const subId = `nav-sub-${idPrefix}${w.slug}`;
        const activeTab = isWorkActive ? route.tab : null;
        const prog = getBestWorkProgress(w.slug);
        const progBadge =
          prog && prog.percent > 0
            ? `<span class="nav-progress-badge${prog.percent >= 100 ? " done" : ""}" data-nav-prog="${escapeHtml(w.slug)}">${prog.percent >= 100 ? "✓" : `${prog.percent}%`}</span>`
            : `<span class="nav-progress-badge" data-nav-prog="${escapeHtml(w.slug)}" hidden></span>`;

        return `
          <li class="nav-tree-item">
            <div class="nav-tree-row">
              <button
                type="button"
                class="nav-chevron-btn"
                data-toggle-work="${escapeHtml(w.slug)}"
                aria-expanded="${isWorkOpen}"
                aria-controls="${escapeHtml(subId)}"
                aria-label="Expandir seções de ${escapeHtml(w.title)}"
              >${CHEVRON_SVG}</button>
              <a href="#/obra/${escapeHtml(w.slug)}" class="nav-link${isWorkActive ? " active" : ""}">
                <span class="nav-link-inner">
                  <span class="nav-dot" style="background:${escapeHtml(w.accent)}"></span>
                  <span>${escapeHtml(w.title)}</span>
                </span>
                ${progBadge}
              </a>
            </div>
            <ul class="nav-subchildren" id="${escapeHtml(subId)}"${isWorkOpen ? "" : " hidden"}>
              <li>
                <a href="#/obra/${escapeHtml(w.slug)}" class="nav-sublink${activeTab === "estudo" ? " active" : ""}">Estudo &amp; Análise</a>
              </li>
              <li>
                <a href="#/obra/${escapeHtml(w.slug)}/leitura" class="nav-sublink${activeTab === "leitura" ? " active" : ""}">Passagens Bilíngues</a>
              </li>
              ${
                w.isExcerptOnly
                  ? ""
                  : `<li>
                      <a href="#/obra/${escapeHtml(w.slug)}/integral" class="nav-sublink${activeTab === "integral" ? " active" : ""}">${w.hasFullTranslation ? "Texto Integral ★" : "Texto Integral"}</a>
                    </li>`
              }
            </ul>
          </li>
        `;
      })
      .join("");

    childrenHtml = `
      <ul class="nav-children" id="${escapeHtml(childrenId)}"${isPhilOpen ? "" : " hidden"}>
        <li>
          <a href="#/filosofo/${escapeHtml(p.slug)}" class="nav-link${isPhilActive ? " active" : ""}">
            <span class="nav-link-inner">Visão Geral</span>
          </a>
        </li>
        ${worksItems}
        ${plannedItems}
      </ul>
    `;
  } else if (plannedItems) {
    childrenHtml = `
      <ul class="nav-children" id="${escapeHtml(childrenId)}"${isPhilOpen ? "" : " hidden"}>
        <li>
          <a href="#/filosofo/${escapeHtml(p.slug)}" class="nav-link${isPhilActive ? " active" : ""}">
            <span class="nav-link-inner">Visão Geral &amp; @klughub</span>
          </a>
        </li>
        ${plannedItems}
      </ul>
    `;
  }

  const displayName = getPhilosopherSortKey(p);
  return `
    <li class="nav-tree-item">
      <div class="nav-tree-row">
        <button
          type="button"
          class="nav-chevron-btn"
          data-toggle-phil="${escapeHtml(p.slug)}"
          aria-expanded="${isPhilOpen}"
          aria-controls="${escapeHtml(childrenId)}"
          aria-label="Expandir obras de ${escapeHtml(p.name)}"
        >${CHEVRON_SVG}</button>
        <a href="#/filosofo/${escapeHtml(p.slug)}" class="nav-link${isPhilActive ? " active" : ""}" title="${escapeHtml(p.name)}">
          <span class="nav-link-inner">
            <span class="nav-dot" style="background:${escapeHtml(p.accent)}"></span>
            <span>${escapeHtml(displayName)}</span>
          </span>
          ${badge}
        </a>
      </div>
      ${childrenHtml}
    </li>
  `;
}

function renderSidebar(route) {
  const sidebar = document.getElementById("sidebar");

  // Garante expansão automática do filósofo e da obra da rota ativa
  if (route.name === "philosopher") {
    state.expanded.philosophers[route.slug] = true;
  } else if (route.name === "work") {
    const activeWork = state.catalog.works.find((w) => w.slug === route.slug);
    if (activeWork) {
      state.expanded.philosophers[activeWork.philosopher] = true;
      state.expanded.works[activeWork.slug] = true;
    }
  }

  const sortedPhilosophers = sortPhilosophersBySurname(state.catalog.philosophers);
  const currentView = VALID_SIDEBAR_VIEWS.includes(state.sidebarFilter?.view)
    ? state.sidebarFilter.view
    : "author";
  let selectedVal = typeof state.sidebarFilter?.value === "string" ? state.sidebarFilter.value : "";

  let chipsHtml = "";
  let philosophersBodyHtml = "";

  if (currentView === "author") {
    philosophersBodyHtml = `<ul class="nav-list">${sortedPhilosophers
      .map((p) => renderPhilosopherTreeItem(p, route))
      .join("")}</ul>`;
  } else {
    const groupMap = new Map();
    if (currentView === "nationality") {
      for (const p of sortedPhilosophers) {
        const key = p.nationality || "Outras";
        if (!groupMap.has(key)) groupMap.set(key, []);
        groupMap.get(key).push(p);
      }
    } else {
      for (const p of sortedPhilosophers) {
        const themes = Array.isArray(p.themes) && p.themes.length > 0 ? p.themes : ["Geral"];
        for (const t of themes) {
          if (!groupMap.has(t)) groupMap.set(t, []);
          groupMap.get(t).push(p);
        }
      }
    }

    const keys = [...groupMap.keys()].sort(comparePt);
    if (selectedVal && !groupMap.has(selectedVal)) {
      selectedVal = "";
      state.sidebarFilter.value = "";
      saveSidebarFilter();
    }

    const allLabel = currentView === "nationality" ? "Todas" : "Todos";
    const chipLabel = currentView === "nationality" ? "Filtrar por origem" : "Filtrar por tema";
    chipsHtml = `
      <div class="sidebar-filter-chips" role="group" aria-label="${chipLabel}">
        <button type="button" class="sidebar-chip" data-sidebar-filter="" aria-pressed="${selectedVal === ""}">
          <span>${allLabel}</span><span class="sidebar-chip-count">${sortedPhilosophers.length}</span>
        </button>
        ${keys
          .map(
            (k) => `
              <button type="button" class="sidebar-chip" data-sidebar-filter="${escapeHtml(k)}" aria-pressed="${selectedVal === k}">
                <span>${escapeHtml(k)}</span><span class="sidebar-chip-count">${groupMap.get(k).length}</span>
              </button>
            `
          )
          .join("")}
      </div>
    `;

    if (selectedVal) {
      philosophersBodyHtml = `<ul class="nav-list">${groupMap
        .get(selectedVal)
        .map((p) => renderPhilosopherTreeItem(p, route))
        .join("")}</ul>`;
    } else {
      philosophersBodyHtml = keys
        .map((k, gi) => {
          const list = groupMap.get(k);
          const prefix = currentView === "theme" ? `t${gi}-` : `n${gi}-`;
          return `
            <div class="nav-subgroup">
              <div class="nav-subgroup-label">
                <span>${escapeHtml(k)}</span>
                <span class="nav-subgroup-count">${list.length}</span>
              </div>
              <ul class="nav-list">${list.map((p) => renderPhilosopherTreeItem(p, route, prefix)).join("")}</ul>
            </div>
          `;
        })
        .join("");
    }
  }

  sidebar.innerHTML = `
    <button
      type="button"
      class="sidebar-install-btn"
      id="pwa-install-btn"
      ${state.isAppInstalled ? "disabled" : ""}
      title="Instalar o Klughub Codex como aplicativo (PWA)"
    >
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M12 3v12m0 0-4-4m4 4 4-4M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>
      </svg>
      <span>${state.isAppInstalled ? "App instalado ✓" : "Instalar o app"}</span>
    </button>

    <div>
      <div class="nav-group-label">Explorar</div>
      <ul class="nav-list">
        <li><a href="#/" class="nav-link${route.name === "home" ? " active" : ""}"><span class="nav-link-inner">Início</span></a></li>
        <li><a href="#/diagramas" class="nav-link${route.name === "diagrams" ? " active" : ""}"><span class="nav-link-inner">Laboratório de Diagramas</span><span class="nav-badge">${DIAGRAM_CATALOG.length}</span></a></li>
        <li><a href="#/glossario" class="nav-link${route.name === "glossary" ? " active" : ""}"><span class="nav-link-inner">Glossário Filosófico</span><span class="nav-badge">${state.glossary.terms.length}</span></a></li>
        <li><a href="#/salvos" class="nav-link${route.name === "bookmarks" ? " active" : ""}"><span class="nav-link-inner">Passagens Salvas</span><span class="nav-badge" id="bookmarks-nav-badge">${getBookmarks().length}</span></a></li>
        <li><a href="#/estatisticas" class="nav-link${route.name === "stats" ? " active" : ""}"><span class="nav-link-inner">Estatísticas</span></a></li>
        <li><a href="#/sobre" class="nav-link${route.name === "about" ? " active" : ""}"><span class="nav-link-inner">Sobre o Klughub Codex</span></a></li>
      </ul>
    </div>

    <div>
      <div class="nav-group-label">Filósofos &amp; Obras</div>
      <div class="sidebar-view-switch" role="group" aria-label="Visualizar autores por">
        <button type="button" class="sidebar-view-btn" data-sidebar-view="author" aria-pressed="${currentView === "author"}">Autor</button>
        <button type="button" class="sidebar-view-btn" data-sidebar-view="nationality" aria-pressed="${currentView === "nationality"}">Origem</button>
        <button type="button" class="sidebar-view-btn" data-sidebar-view="theme" aria-pressed="${currentView === "theme"}">Tema</button>
      </div>
      ${chipsHtml}
      ${philosophersBodyHtml}
    </div>

    <div class="sidebar-footer">
      <strong>Klughub · @klughub</strong>
      Filosofia, literatura, economia e humanidades com IA Generativa.
      <div style="margin-top:0.55rem;">
        <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer">Visitar canal no YouTube ↗</a>
      </div>
    </div>
  `;

  sidebar.querySelectorAll("[data-sidebar-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const nextView = btn.dataset.sidebarView;
      if (!VALID_SIDEBAR_VIEWS.includes(nextView) || nextView === state.sidebarFilter.view) return;
      const prevScroll = sidebar.scrollTop;
      state.sidebarFilter = { view: nextView, value: "" };
      saveSidebarFilter();
      renderSidebar(route);
      sidebar.scrollTop = prevScroll;
    });
  });

  sidebar.querySelectorAll("[data-sidebar-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const val = btn.dataset.sidebarFilter || "";
      const prevScroll = sidebar.scrollTop;
      state.sidebarFilter.value = state.sidebarFilter.value === val ? "" : val;
      saveSidebarFilter();
      renderSidebar(route);
      sidebar.scrollTop = prevScroll;
    });
  });

  sidebar.querySelector("#pwa-install-btn")?.addEventListener("click", async () => {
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
  });

  sidebar.querySelectorAll("[data-toggle-phil]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const slug = btn.dataset.togglePhil;
      const next = !Boolean(state.expanded.philosophers[slug]);
      state.expanded.philosophers[slug] = next;
      saveTreeState();
      btn.setAttribute("aria-expanded", String(next));
      const target = document.getElementById(btn.getAttribute("aria-controls"));
      if (target) target.hidden = !next;
    });
  });

  sidebar.querySelectorAll("[data-toggle-work]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const slug = btn.dataset.toggleWork;
      const next = !Boolean(state.expanded.works[slug]);
      state.expanded.works[slug] = next;
      saveTreeState();
      btn.setAttribute("aria-expanded", String(next));
      const target = document.getElementById(btn.getAttribute("aria-controls"));
      if (target) target.hidden = !next;
    });
  });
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

function renderWorkCardsGrid(works) {
  return `
    <div class="cards-grid">
      ${works
        .map(
          (w) => {
            const prog = getBestWorkProgress(w.slug);
            const hasProg = Boolean(prog && prog.percent > 0);
            const resumeHash = hasProg
              ? `#/obra/${escapeHtml(w.slug)}/${prog.mode === "integral" ? "integral" : "leitura"}${prog.sectionId ? `/${encodeURIComponent(prog.sectionId)}` : ""}`
              : "";
            const progHtml = hasProg
              ? `<div class="work-card-progress${prog.percent >= 100 ? " is-done" : ""}">
                  <div class="work-card-progress-row">
                    <span>${prog.percent >= 100 ? "Concluído ✓" : `Em leitura · ${prog.percent}%`}</span>
                    ${prog.sectionTitle && prog.percent < 100 ? `<span class="work-card-progress-chap">${escapeHtml(prog.sectionTitle)}</span>` : ""}
                  </div>
                  <div class="work-card-progress-bar"><span style="width:${prog.percent}%"></span></div>
                </div>`
              : "";
            return `
            <article class="work-card">
              <div class="work-card-top">
                <span class="work-card-greek">${escapeHtml(w.greekTitle)}</span>
                <span class="work-card-steph">${escapeHtml(w.stephanusRange || w.structureLabel || w.date)}</span>
              </div>
              <h3><a href="#/obra/${escapeHtml(w.slug)}">${escapeHtml(w.title)}</a></h3>
              <div class="work-card-meta">
                <span>${escapeHtml(w.date)} · ${escapeHtml(w.difficulty)} · ~${w.readTimeMinutes} min</span>
                ${w.hasFullTranslation ? `<span class="badge-integral">Integral Bilíngue</span>` : ""}
                ${w.isExcerptOnly ? `<span class="badge-excerpt">Trechos Canônicos</span>` : ""}
              </div>
              <p class="work-card-desc">${escapeHtml(w.summary)}</p>
              <div class="tag-row">
                ${w.themes.slice(0, 4).map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("")}
              </div>
              ${progHtml}
              <div class="work-card-actions">
                ${
                  hasProg && prog.percent < 100
                    ? `<a href="${resumeHash}" class="btn btn-primary btn-sm">Continuar (${prog.percent}%)</a>`
                    : `<a href="#/obra/${escapeHtml(w.slug)}" class="btn btn-primary btn-sm">Estudar</a>`
                }
                <a href="#/obra/${escapeHtml(w.slug)}/leitura" class="btn btn-secondary btn-sm">Passagens Bilíngues</a>
                ${
                  w.isExcerptOnly
                    ? ""
                    : `<a href="#/obra/${escapeHtml(w.slug)}/integral" class="btn btn-ghost btn-sm">${w.hasFullTranslation ? "Integral Bilíngue" : "Integral"}</a>`
                }
              </div>
            </article>
          `;
          }
        )
        .join("")}
    </div>
  `;
}

function getFilteredWorksForHome(filterKey) {
  const philMap = new Map(state.catalog.philosophers.map((p) => [p.slug, p]));
  return state.catalog.works.filter((w) => {
    if (filterKey === "all") return true;
    if (filterKey === "full") return Boolean(w.hasFullTranslation);
    if (filterKey.startsWith("lang:")) {
      const code = filterKey.slice(5);
      const lang = w.sourceLanguage || philMap.get(w.philosopher)?.languageCode;
      return lang === code;
    }
    if (filterKey.startsWith("phil:")) {
      return w.philosopher === filterKey.slice(5);
    }
    return true;
  });
}

function buildHomeCatalogHtml(filterKey) {
  const activePhils = state.catalog.philosophers.filter((p) => p.status === "active");
  const filteredWorks = getFilteredWorksForHome(filterKey);
  const sections = activePhils
    .map((phil) => {
      const works = filteredWorks.filter((w) => w.philosopher === phil.slug);
      if (works.length === 0) return "";
      const langLabel = phil.languageLabel ? ` · ${phil.languageLabel}` : "";
      const desc = phil.homeSummary || phil.summary || "";
      return `
        <section class="home-phil-section">
          <div class="section-head">
            <h2><a href="#/filosofo/${escapeHtml(phil.slug)}" style="color:inherit;text-decoration:none;">${escapeHtml(phil.name)}${escapeHtml(langLabel)}</a></h2>
            <p>${escapeHtml(desc)}</p>
          </div>
          ${renderWorkCardsGrid(works)}
        </section>
      `;
    })
    .filter(Boolean)
    .join("");

  if (!sections) {
    return `<div class="state-box">Nenhuma obra encontrada para este filtro.</div>`;
  }
  return sections;
}

function formatCompactWords(totalWords) {
  if (totalWords >= 1_000_000) {
    return `${(totalWords / 1_000_000).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} mi`;
  }
  if (totalWords >= 1_000) {
    return `${Math.round(totalWords / 1000).toLocaleString("pt-BR")} mil`;
  }
  return totalWords.toLocaleString("pt-BR");
}

function renderHome(view) {
  view.classList.add("wide");
  renderToc([]);
  document.title = "Klughub Codex — Wiki Moderna e Didática de Filosofia";

  const totalWords = state.catalog.works.reduce((sum, w) => sum + (w.wordCountEn || 0), 0);
  const fullTranslatedCount = state.catalog.works.filter((w) => w.hasFullTranslation).length;
  const activePhils = state.catalog.philosophers.filter((p) => p.status === "active");
  const philMap = new Map(state.catalog.philosophers.map((p) => [p.slug, p]));
  const langCount = new Set(
    state.catalog.works
      .map((w) => w.sourceLanguage || philMap.get(w.philosopher)?.languageCode)
      .filter(Boolean)
  ).size;

  const filterPills = [
    { key: "all", label: `Todos (${state.catalog.works.length})` },
    { key: "full", label: `Integral Bilíngue (${fullTranslatedCount})` },
    { key: "lang:grc", label: "Grego Antigo" },
    { key: "lang:la", label: "Latim" },
    { key: "lang:de", label: "Alemão" },
    { key: "lang:fr", label: "Francês" },
    { key: "lang:en", label: "Inglês" },
    { key: "lang:it", label: "Italiano" },
    ...sortPhilosophersBySurname(activePhils).map((p) => ({
      key: `phil:${p.slug}`,
      label: getPhilosopherSortKey(p),
    })),
  ];

  view.innerHTML = `
    <section class="hero">
      <span class="hero-eyebrow">Acervo de Filosofia · Canal @klughub</span>
      <h1>Filosofia clássica e moderna, lida na fonte e explicada com clareza.</h1>
      <p class="hero-lead">
        O <strong>Klughub Codex</strong> é uma wiki didática em português para ler clássicos em domínio público no idioma original
        (<strong>Grego Antigo</strong>, <strong>Latim</strong>, <strong>Alemão</strong>, <strong>Francês</strong>, <strong>Inglês</strong> e <strong>Italiano</strong>), comparar com traduções geradas por IA, explorar notas analíticas
        e manipular diagramas filosóficos interativos.
      </p>
      <div class="hero-actions">
        <a href="#/obra/apologia-de-socrates/integral" class="btn btn-primary">Apologia Integral (GRC + PT) →</a>
        <a href="#/obra/assim-falou-zaratustra/integral" class="btn btn-secondary">Zaratustra Integral</a>
        <a href="#/filosofo/spinoza" class="btn btn-ghost">Explorar Spinoza</a>
      </div>
      <div class="hero-stats">
        <div class="stat">
          <span class="stat-value">${state.catalog.works.length}</span>
          <span class="stat-label">Obras (${activePhils.length} filósofos, ${langCount} idiomas)</span>
        </div>
        <div class="stat">
          <span class="stat-value" title="${totalWords.toLocaleString("pt-BR")} palavras">${formatCompactWords(totalWords)}</span>
          <span class="stat-label">Palavras em domínio público</span>
        </div>
        <div class="stat">
          <span class="stat-value">${fullTranslatedCount}</span>
          <span class="stat-label">Livros integrais bilíngues</span>
        </div>
        <div class="stat">
          <span class="stat-value">${DIAGRAM_CATALOG.length}</span>
          <span class="stat-label">Diagramas interativos em JS/SVG</span>
        </div>
      </div>
    </section>

    <div class="home-filters" role="group" aria-label="Filtrar obras por filósofo ou idioma">
      ${filterPills
        .map(
          (fp) => `<button type="button" class="filter-pill" data-home-filter="${escapeHtml(fp.key)}" aria-pressed="${state.homeFilter === fp.key}">${escapeHtml(fp.label)}</button>`
        )
        .join("")}
    </div>

    <div id="home-catalog-mount">${buildHomeCatalogHtml(state.homeFilter)}</div>

    <div class="feature-split">
      <section class="feature-card klughub">
        <span class="badge-eyebrow">YouTube · @klughub</span>
        <h3>Extensão editorial do canal Klughub</h3>
        <p>
          Filosofia, literatura, economia, humanidades e finanças impulsionadas por Inteligência Artificial Generativa.
          Use o Codex para aprofundar os vídeos com leitura direta das fontes primárias e visualização conceitual.
        </p>
        <div style="display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:auto;">
          <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm">Abrir @klughub ↗</a>
          <a href="#/sobre" class="btn btn-secondary btn-sm">Como usamos IA &amp; fontes</a>
        </div>
      </section>

      <section class="feature-card nietzsche">
        <span class="badge-eyebrow">Diálogo Crítico</span>
        <h3>Platão × Nietzsche × Bergson</h3>
        <p>
          Compare o idealismo das Formas eternas com o "platonismo invertido" de Nietzsche e a filosofia do tempo vivido (<em>durée</em>)
          e da criação contínua em Henri Bergson.
        </p>
        <div style="display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:auto;">
          <a href="#/filosofo/bergson" class="btn btn-secondary btn-sm">Perfil de Bergson →</a>
          <a href="#/filosofo/nietzsche" class="btn btn-ghost btn-sm">Nietzsche</a>
          <a href="#/filosofo/platao" class="btn btn-ghost btn-sm">Platão</a>
        </div>
      </section>
    </div>
  `;
  const catalogMount = view.querySelector("#home-catalog-mount");
  view.querySelectorAll("[data-home-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.homeFilter = btn.dataset.homeFilter;
      view.querySelectorAll("[data-home-filter]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b === btn));
      });
      if (catalogMount) catalogMount.innerHTML = buildHomeCatalogHtml(state.homeFilter);
    });
  });

  appendFooter(view);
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
      panel.innerHTML = `<article class="prose">${cleanHtml}</article><div id="work-quiz-mount"></div>${buildKlughubVideosHtml(work)}${buildSeqNavHtml(work)}`;
      mountAllDiagramSlots(panel);
      attachDiagramTracking(panel, { dwellMs: 800, threshold: 0.35 });
      renderWorkQuiz(panel.querySelector("#work-quiz-mount"), work.slug, state.quizzes);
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

async function renderMarkdownPage(view, { breadcrumb, path, titleSuffix, afterHtml = "" }, seq) {
  view.classList.remove("wide");
  view.innerHTML = `<div class="state-box">Carregando página…</div>`;
  try {
    const md = await fetchMarkdown(path);
    if (seq !== state.renderSeq) return;
    const parsed = parseMarkdown(md);
    document.title = `${titleSuffix} — Klughub Codex`;
    view.innerHTML = `
      <nav class="breadcrumbs" aria-label="Caminho">${breadcrumb}</nav>
      <article class="prose">${parsed.html}</article>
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
    await renderMarkdownPage(
      view,
      {
        breadcrumb: `<a href="#/">Início</a><span>/</span><span>${escapeHtml(phil.name)}</span>`,
        path: phil.contentPath,
        titleSuffix: phil.name,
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

  window.addEventListener("codex:bookmarks-changed", (e) => {
    const badge = document.getElementById("bookmarks-nav-badge");
    if (badge) badge.textContent = String(e.detail?.count ?? getBookmarks().length);
  });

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
    const [catalog, glossary, quizzes] = await Promise.all([
      fetchJson("./data/catalog.json"),
      fetchJson("./data/glossary.json"),
      fetchJson("./data/quizzes.json").catch(() => ({ works: {} })),
    ]);
    state.catalog = catalog;
    state.glossary = glossary;
    state.quizzes = quizzes;

    initSearch({ catalog, glossary });
    trackSiteVisit();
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

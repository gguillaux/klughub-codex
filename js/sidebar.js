// Módulo da barra lateral (árvore de filósofos/obras + filtros Autor / Origem / Período)

import { escapeHtml } from "./markdown.js";
import { getBestWorkProgress } from "./reading-progress.js";
import { getBookmarks } from "./bookmarks.js";
import { getHighlights } from "./highlights.js";
import { DIAGRAM_CATALOG } from "./visuals/index.js";

const TREE_STORAGE_KEY = "klughub-codex-sidebar-tree";
const SIDEBAR_FILTER_KEY = "klughub-codex-sidebar-filter";
export const VALID_SIDEBAR_VIEWS = ["author", "nationality", "period"];

export const PERIOD_ORDER = [
  "Filosofia Antiga",
  "Filosofia Medieval",
  "Renascimento",
  "Filosofia Moderna",
  "Filosofia Contemporânea",
];

const CHEVRON_SVG = `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 4 4 4-4 4"/></svg>`;

export function comparePt(a, b) {
  return String(a).localeCompare(String(b), "pt-BR", { sensitivity: "base" });
}

export function getPhilosopherSortKey(p) {
  const explicit = (p?.sortName || "").trim();
  if (explicit) return explicit;
  const parts = String(p?.name || "").trim().split(/\s+/);
  return parts[parts.length - 1] || "";
}

export function sortPhilosophersBySurname(list) {
  return [...list].sort((a, b) => comparePt(getPhilosopherSortKey(a), getPhilosopherSortKey(b)));
}

export function loadSidebarFilter() {
  try {
    const raw = localStorage.getItem(SIDEBAR_FILTER_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      // Migra silenciosamente o filtro legado "theme" para "period"
      const rawView = parsed?.view === "theme" ? "period" : parsed?.view;
      const view = VALID_SIDEBAR_VIEWS.includes(rawView) ? rawView : "author";
      const value = parsed?.view === "theme" ? "" : (typeof parsed?.value === "string" ? parsed.value : "");
      return { view, value };
    }
  } catch (_) {}
  return { view: "author", value: "" };
}

export function saveSidebarFilter(filter) {
  try {
    localStorage.setItem(SIDEBAR_FILTER_KEY, JSON.stringify(filter));
  } catch (_) {}
}

export function loadTreeState() {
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
    philosophers: {
      platao: true,
      aristoteles: true,
      spinoza: true,
      kant: true,
      hegel: true,
      schopenhauer: true,
      nietzsche: true,
      bergson: true,
      schleiermacher: true,
      dilthey: true,
      montaigne: true,
      descartes: true,
      hobbes: true,
      locke: true,
      hume: true,
      maquiavel: true,
      galileu: true,
    },
    works: {},
  };
}

export function saveTreeState(expanded) {
  try {
    sessionStorage.setItem(TREE_STORAGE_KEY, JSON.stringify(expanded));
  } catch (_) {}
}

function renderPhilosopherTreeItem(p, route, state, idPrefix = "") {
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

export function renderSidebar(route, state, { onInstallClick } = {}) {
  const sidebar = document.getElementById("sidebar");
  if (!sidebar) return;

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
      .map((p) => renderPhilosopherTreeItem(p, route, state))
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
        const key = p.historicalPeriod || "Outros";
        if (!groupMap.has(key)) groupMap.set(key, []);
        groupMap.get(key).push(p);
      }
    }

    const keys =
      currentView === "period"
        ? [...groupMap.keys()].sort((a, b) => {
            const ia = PERIOD_ORDER.indexOf(a);
            const ib = PERIOD_ORDER.indexOf(b);
            return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
          })
        : [...groupMap.keys()].sort(comparePt);

    if (selectedVal && !groupMap.has(selectedVal)) {
      selectedVal = "";
      state.sidebarFilter.value = "";
      saveSidebarFilter(state.sidebarFilter);
    }

    const allLabel = currentView === "nationality" ? "Todas" : "Todos";
    const chipLabel = currentView === "nationality" ? "Filtrar por origem" : "Filtrar por período";
    chipsHtml = `
      <div class="sidebar-filter-chips" role="group" aria-label="${chipLabel}">
        <button type="button" class="sidebar-chip" data-sidebar-filter="" aria-pressed="${selectedVal === ""}">
          <span>${allLabel}</span><span class="sidebar-chip-count">${sortedPhilosophers.length}</span>
        </button>
        ${keys
          .map(
            (k) => `
              <button type="button" class="sidebar-chip" data-sidebar-filter="${escapeHtml(k)}" aria-pressed="${selectedVal === k}">
                <span>${escapeHtml(k.replace(/^Filosofia\s+/, ""))}</span><span class="sidebar-chip-count">${groupMap.get(k).length}</span>
              </button>
            `
          )
          .join("")}
      </div>
    `;

    if (selectedVal) {
      philosophersBodyHtml = `<ul class="nav-list">${groupMap
        .get(selectedVal)
        .map((p) => renderPhilosopherTreeItem(p, route, state))
        .join("")}</ul>`;
    } else {
      philosophersBodyHtml = keys
        .map((k, gi) => {
          const list = groupMap.get(k);
          const prefix = currentView === "period" ? `p${gi}-` : `n${gi}-`;
          return `
            <div class="nav-subgroup">
              <div class="nav-subgroup-label">
                <span>${escapeHtml(k)}</span>
                <span class="nav-subgroup-count">${list.length}</span>
              </div>
              <ul class="nav-list">${list.map((p) => renderPhilosopherTreeItem(p, route, state, prefix)).join("")}</ul>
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
        <li><a href="#/trilhas" class="nav-link${route.name === "trails" ? " active" : ""}"><span class="nav-link-inner">Trilhas de Estudo</span><span class="nav-badge">${state.trails?.trails?.length || 6}</span></a></li>
        <li><a href="#/diagramas" class="nav-link${route.name === "diagrams" ? " active" : ""}"><span class="nav-link-inner">Laboratório de Diagramas</span><span class="nav-badge">${DIAGRAM_CATALOG.length}</span></a></li>
        <li><a href="#/glossario" class="nav-link${route.name === "glossary" ? " active" : ""}"><span class="nav-link-inner">Glossário Filosófico</span><span class="nav-badge">${state.glossary.terms.length}</span></a></li>
        <li><a href="#/salvos" class="nav-link${route.name === "bookmarks" ? " active" : ""}"><span class="nav-link-inner">Passagens Salvas</span><span class="nav-badge" id="bookmarks-nav-badge">${getBookmarks().length + getHighlights().length}</span></a></li>
        <li><a href="#/estatisticas" class="nav-link${route.name === "stats" ? " active" : ""}"><span class="nav-link-inner">Estatísticas</span></a></li>
        <li><a href="#/sobre" class="nav-link${route.name === "about" ? " active" : ""}"><span class="nav-link-inner">Sobre o Klughub Codex</span></a></li>
      </ul>
    </div>

    <div>
      <div class="nav-group-label">Filósofos &amp; Obras</div>
      <div class="sidebar-view-switch" role="group" aria-label="Visualizar autores por">
        <button type="button" class="sidebar-view-btn" data-sidebar-view="author" aria-pressed="${currentView === "author"}">Autor</button>
        <button type="button" class="sidebar-view-btn" data-sidebar-view="nationality" aria-pressed="${currentView === "nationality"}">Origem</button>
        <button type="button" class="sidebar-view-btn" data-sidebar-view="period" aria-pressed="${currentView === "period"}">Período</button>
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
      saveSidebarFilter(state.sidebarFilter);
      renderSidebar(route, state, { onInstallClick });
      sidebar.scrollTop = prevScroll;
    });
  });

  sidebar.querySelectorAll("[data-sidebar-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const val = btn.dataset.sidebarFilter || "";
      const prevScroll = sidebar.scrollTop;
      state.sidebarFilter.value = state.sidebarFilter.value === val ? "" : val;
      saveSidebarFilter(state.sidebarFilter);
      renderSidebar(route, state, { onInstallClick });
      sidebar.scrollTop = prevScroll;
    });
  });

  sidebar.querySelector("#pwa-install-btn")?.addEventListener("click", () => {
    onInstallClick?.();
  });

  sidebar.querySelectorAll("[data-toggle-phil]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const slug = btn.dataset.togglePhil;
      const next = !Boolean(state.expanded.philosophers[slug]);
      state.expanded.philosophers[slug] = next;
      saveTreeState(state.expanded);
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
      saveTreeState(state.expanded);
      btn.setAttribute("aria-expanded", String(next));
      const target = document.getElementById(btn.getAttribute("aria-controls"));
      if (target) target.hidden = !next;
    });
  });
}

// Orquestrador principal do Klughub Codex

import { parseMarkdown, escapeHtml } from "./markdown.js";
import { parseRoute, navigate } from "./router.js";
import { openGlossaryModal, renderGlossaryPage } from "./glossary.js";
import { initSearch } from "./search.js";
import { renderBilingualReader, renderFullTextReader, restoreFontScale } from "./reader.js";
import { DIAGRAM_CATALOG, mountAllDiagramSlots, mountDiagram } from "./visuals/index.js";

const state = {
  catalog: null,
  glossary: null,
  mdCache: new Map(),
  tocObserver: null,
};

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Falha ao carregar ${url} (${res.status})`);
  return res.json();
}

async function fetchMarkdown(url) {
  if (state.mdCache.has(url)) return state.mdCache.get(url);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Falha ao carregar ${url} (${res.status})`);
  const text = await res.text();
  state.mdCache.set(url, text);
  return text;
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
    // Light-dismiss ao clicar fora do conteúdo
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

function setupMobileDrawer() {
  const menuBtn = document.getElementById("menu-btn");
  const backdrop = document.getElementById("sidebar-backdrop");
  function setOpen(open) {
    document.body.classList.toggle("sidebar-open", open);
    menuBtn?.setAttribute("aria-expanded", String(open));
  }
  menuBtn?.addEventListener("click", () => setOpen(!document.body.classList.contains("sidebar-open")));
  backdrop?.addEventListener("click", () => setOpen(false));
  window.addEventListener("hashchange", () => setOpen(false));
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

function renderSidebar(route) {
  const sidebar = document.getElementById("sidebar");
  const worksHtml = state.catalog.works
    .map((w) => {
      const active = route.name === "work" && route.slug === w.slug;
      return `
        <li>
          <a href="#/obra/${escapeHtml(w.slug)}" class="nav-link${active ? " active" : ""}">
            <span class="nav-link-inner">
              <span class="nav-dot" style="background:${escapeHtml(w.accent)}"></span>
              <span>${escapeHtml(w.title)}</span>
            </span>
          </a>
        </li>
      `;
    })
    .join("");

  const philosophersHtml = state.catalog.philosophers
    .map((p) => {
      const active = route.name === "philosopher" && route.slug === p.slug;
      const badge =
        p.status === "coming_soon"
          ? `<span class="nav-badge soon">Em breve</span>`
          : `<span class="nav-badge">${p.worksCount} obras</span>`;
      return `
        <li>
          <a href="#/filosofo/${escapeHtml(p.slug)}" class="nav-link${active ? " active" : ""}">
            <span class="nav-link-inner">
              <span class="nav-dot" style="background:${escapeHtml(p.accent)}"></span>
              <span>${escapeHtml(p.name)}</span>
            </span>
            ${badge}
          </a>
        </li>
      `;
    })
    .join("");

  sidebar.innerHTML = `
    <div>
      <div class="nav-group-label">Explorar</div>
      <ul class="nav-list">
        <li><a href="#/" class="nav-link${route.name === "home" ? " active" : ""}"><span class="nav-link-inner">Início</span></a></li>
        <li><a href="#/diagramas" class="nav-link${route.name === "diagrams" ? " active" : ""}"><span class="nav-link-inner">Laboratório de Diagramas</span><span class="nav-badge">${DIAGRAM_CATALOG.length}</span></a></li>
        <li><a href="#/glossario" class="nav-link${route.name === "glossary" ? " active" : ""}"><span class="nav-link-inner">Glossário Filosófico</span><span class="nav-badge">${state.glossary.terms.length}</span></a></li>
        <li><a href="#/sobre" class="nav-link${route.name === "about" ? " active" : ""}"><span class="nav-link-inner">Sobre o Klughub Codex</span></a></li>
      </ul>
    </div>

    <div>
      <div class="nav-group-label">Filósofos</div>
      <ul class="nav-list">${philosophersHtml}</ul>
    </div>

    <div>
      <div class="nav-group-label">Diálogos de Platão</div>
      <ul class="nav-list">${worksHtml}</ul>
    </div>

    <div class="sidebar-footer">
      <strong>Klughub · @klughub</strong>
      Filosofia, literatura, economia e humanidades com IA Generativa.
      <div style="margin-top:0.55rem;">
        <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer">Visitar canal no YouTube ↗</a>
      </div>
    </div>
  `;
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

  // Faz âncoras internas rolarem sem quebrar o roteador hash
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
      <strong>${escapeHtml(state.catalog.site.name)}</strong> · ${escapeHtml(state.catalog.site.edition)} · Licença MIT
    </div>
    <div class="site-footer-links">
      <a href="${escapeHtml(state.catalog.site.channelUrl)}" target="_blank" rel="noopener noreferrer">YouTube @klughub</a>
      <a href="${escapeHtml(state.catalog.site.repoUrl)}" target="_blank" rel="noopener noreferrer">GitHub</a>
      <a href="#/sobre">Fontes &amp; IA</a>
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
  view.classList.add("wide");
  renderToc([]);
  document.title = "Klughub Codex — Wiki Moderna e Didática de Filosofia";

  const totalWords = state.catalog.works.reduce((sum, w) => sum + (w.wordCountEn || 0), 0);

  view.innerHTML = `
    <section class="hero">
      <span class="hero-eyebrow">${escapeHtml(state.catalog.site.edition)} · Canal @klughub</span>
      <h1>Filosofia clássica, lida na fonte e explicada com clareza.</h1>
      <p class="hero-lead">
        O <strong>Klughub Codex</strong> é uma wiki didática em português para ler textos em domínio público,
        comparar com traduções geradas por IA, explorar notas analíticas e manipular diagramas filosóficos interativos.
      </p>
      <div class="hero-actions">
        <a href="#/obra/apologia-de-socrates" class="btn btn-primary">Começar por Apologia de Sócrates →</a>
        <a href="#/obra/a-republica/leitura" class="btn btn-secondary">Leitura Bilíngue (IA + Original)</a>
        <a href="#/diagramas" class="btn btn-ghost">Laboratório de Diagramas</a>
      </div>
      <div class="hero-stats">
        <div class="stat">
          <span class="stat-value">4</span>
          <span class="stat-label">Diálogos integrais de Platão</span>
        </div>
        <div class="stat">
          <span class="stat-value">${Math.round(totalWords / 1000)} mil</span>
          <span class="stat-label">Palavras em domínio público</span>
        </div>
        <div class="stat">
          <span class="stat-value">${DIAGRAM_CATALOG.length}</span>
          <span class="stat-label">Diagramas interativos em JS/SVG</span>
        </div>
        <div class="stat">
          <span class="stat-value">${state.glossary.terms.length}</span>
          <span class="stat-label">Conceitos gregos no glossário</span>
        </div>
      </div>
    </section>

    <div class="section-head">
      <h2>Edição I · Diálogos de Platão</h2>
      <p>Escolha uma obra para estudar a análise, ler trechos bilíngues ou abrir o texto integral.</p>
    </div>

    <div class="cards-grid">
      ${state.catalog.works
        .map(
          (w) => `
            <article class="work-card">
              <div class="work-card-top">
                <span class="work-card-greek">${escapeHtml(w.greekTitle)}</span>
                <span class="work-card-steph">${escapeHtml(w.stephanusRange)}</span>
              </div>
              <h3><a href="#/obra/${escapeHtml(w.slug)}">${escapeHtml(w.title)}</a></h3>
              <div class="work-card-meta">${escapeHtml(w.date)} · ${escapeHtml(w.difficulty)} · ~${w.readTimeMinutes} min</div>
              <p class="work-card-desc">${escapeHtml(w.summary)}</p>
              <div class="tag-row">
                ${w.themes.slice(0, 4).map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("")}
              </div>
              <div class="work-card-actions">
                <a href="#/obra/${escapeHtml(w.slug)}" class="btn btn-primary btn-sm">Estudar</a>
                <a href="#/obra/${escapeHtml(w.slug)}/leitura" class="btn btn-secondary btn-sm">Bilíngue (IA)</a>
                <a href="#/obra/${escapeHtml(w.slug)}/integral" class="btn btn-ghost btn-sm">Integral</a>
              </div>
            </article>
          `
        )
        .join("")}
    </div>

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
        <span class="badge-eyebrow">Próximo no Codex · Edição II</span>
        <h3>Friedrich Nietzsche (em breve)</h3>
        <p>
          Depois de Platão, a wiki avança para seu grande antagonista — já explorado no canal @klughub com
          <em>Assim Falou Zaratustra</em> e <em>O Nascimento da Tragédia</em>. O pipeline de fontes em domínio público já está pronto.
        </p>
        <div style="display:flex; flex-wrap:wrap; gap:0.6rem; margin-top:auto;">
          <a href="#/filosofo/nietzsche" class="btn btn-secondary btn-sm">Ver roadmap Nietzsche →</a>
          <a href="#/filosofo/platao" class="btn btn-ghost btn-sm">Perfil de Platão</a>
        </div>
      </section>
    </div>
  `;
  appendFooter(view);
}

async function renderWork(view, slug, tab) {
  const work = state.catalog.works.find((w) => w.slug === slug);
  if (!work) {
    renderHome(view);
    return;
  }

  view.classList.toggle("wide", tab !== "estudo");
  document.title = `${work.title} — Klughub Codex`;

  view.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span>
      <a href="#/filosofo/platao">Platão</a><span>/</span>
      <span>${escapeHtml(work.title)}</span>
    </nav>

    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow" style="color:${escapeHtml(work.accent)}; border-color:${escapeHtml(work.accent)}44;">${escapeHtml(work.period)}</span>
        <span class="work-card-steph">Stephanus ${escapeHtml(work.stephanusRange)}</span>
        <span class="work-card-steph">Gutenberg #${work.gutenbergId}</span>
      </div>
      <h1>${escapeHtml(work.title)}</h1>
      <p class="work-subtitle">${escapeHtml(work.greekTitle)} · ${escapeHtml(work.englishTitle)}</p>
      <div class="work-meta-grid">
        <span class="work-meta-item"><strong>Data:</strong> ${escapeHtml(work.date)}</span>
        <span class="work-meta-item"><strong>Nível:</strong> ${escapeHtml(work.difficulty)}</span>
        <span class="work-meta-item"><strong>Estudo:</strong> ~${work.readTimeMinutes} min</span>
        <span class="work-meta-item"><a href="${escapeHtml(work.greekRepoUrl)}" target="_blank" rel="noopener noreferrer">Texto grego (GitHub) ↗</a></span>
      </div>
    </header>

    <div class="tabs" role="tablist" aria-label="Modos de estudo da obra">
      <button type="button" class="tab-btn" role="tab" aria-selected="${tab === "estudo"}" data-tab="estudo">Estudo &amp; Análise</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="${tab === "leitura"}" data-tab="leitura">Leitura Bilíngue (IA + Original)</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="${tab === "integral"}" data-tab="integral">Texto Integral (Domínio Público)</button>
    </div>

    <div id="work-tab-panel" role="tabpanel"></div>
  `;

  view.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = btn.dataset.tab;
      navigate(next === "estudo" ? `#/obra/${work.slug}` : `#/obra/${work.slug}/${next}`);
    });
  });

  const panel = view.querySelector("#work-tab-panel");

  if (tab === "estudo") {
    panel.innerHTML = `<div class="state-box">Carregando artigo analítico…</div>`;
    try {
      const md = await fetchMarkdown(work.contentPath);
      const parsed = parseMarkdown(md);
      // Remove h1 duplicado do cabeçalho
      const cleanHtml = parsed.html.replace(/^\s*<h1[^>]*>.*?<\/h1>\s*/i, "");
      panel.innerHTML = `<article class="prose">${cleanHtml}</article>`;
      mountAllDiagramSlots(panel);
      renderToc(parsed.toc);
    } catch (err) {
      panel.innerHTML = `<div class="state-box">Erro ao carregar conteúdo (${escapeHtml(err.message)}).</div>`;
      renderToc([]);
    }
  } else if (tab === "leitura") {
    renderToc([]);
    await renderBilingualReader(panel, work);
  } else {
    renderToc([]);
    await renderFullTextReader(panel, work);
  }

  appendFooter(view);
}

async function renderMarkdownPage(view, { breadcrumb, path, titleSuffix }) {
  view.classList.remove("wide");
  view.innerHTML = `<div class="state-box">Carregando página…</div>`;
  try {
    const md = await fetchMarkdown(path);
    const parsed = parseMarkdown(md);
    document.title = `${titleSuffix} — Klughub Codex`;
    view.innerHTML = `
      <nav class="breadcrumbs" aria-label="Caminho">${breadcrumb}</nav>
      <article class="prose">${parsed.html}</article>
    `;
    mountAllDiagramSlots(view);
    renderToc(parsed.toc);
  } catch (err) {
    view.innerHTML = `<div class="state-box">Erro ao carregar artigo (${escapeHtml(err.message)}).</div>`;
    renderToc([]);
  }
  appendFooter(view);
}

function renderDiagramsLab(view) {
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
  for (const item of DIAGRAM_CATALOG) {
    const wrap = document.createElement("section");
    wrap.style.marginBottom = "2rem";
    wrap.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:-0.75rem;">
        <span class="nav-group-label" style="padding:0;">${escapeHtml(item.workTitle)}</span>
        <a href="#/obra/${escapeHtml(item.workSlug)}" class="btn btn-ghost btn-sm">Ir para a obra →</a>
      </div>
      <div class="lab-slot"></div>
    `;
    mount.appendChild(wrap);
    mountDiagram(item.id, wrap.querySelector(".lab-slot"));
  }
  appendFooter(view);
}

async function renderCurrentRoute() {
  const route = parseRoute();
  renderSidebar(route);
  const view = document.getElementById("app-view");

  if (route.name === "home") {
    renderHome(view);
  } else if (route.name === "work") {
    await renderWork(view, route.slug, route.tab);
  } else if (route.name === "philosopher") {
    const phil = state.catalog.philosophers.find((p) => p.slug === route.slug);
    if (!phil) {
      renderHome(view);
      return;
    }
    await renderMarkdownPage(view, {
      breadcrumb: `<a href="#/">Início</a><span>/</span><span>${escapeHtml(phil.name)}</span>`,
      path: phil.contentPath,
      titleSuffix: phil.name,
    });
  } else if (route.name === "glossary") {
    view.classList.add("wide");
    renderToc([]);
    document.title = "Glossário Filosófico — Klughub Codex";
    renderGlossaryPage(view, state.glossary, state.catalog);
    appendFooter(view);
  } else if (route.name === "diagrams") {
    renderDiagramsLab(view);
  } else if (route.name === "about") {
    await renderMarkdownPage(view, {
      breadcrumb: `<a href="#/">Início</a><span>/</span><span>Sobre</span>`,
      path: "./content/sobre.md",
      titleSuffix: "Sobre",
    });
  }

  window.scrollTo({ top: 0, behavior: "instant" });
}

async function boot() {
  setupTheme();
  restoreFontScale();
  setupDialogs();
  setupMobileDrawer();
  setupReadingProgress();

  const view = document.getElementById("app-view");
  bindGlossaryButtons(view);

  try {
    const [catalog, glossary] = await Promise.all([
      fetchJson("./data/catalog.json"),
      fetchJson("./data/glossary.json"),
    ]);
    state.catalog = catalog;
    state.glossary = glossary;

    initSearch({ catalog, glossary });
    window.addEventListener("hashchange", renderCurrentRoute);
    await renderCurrentRoute();
  } catch (err) {
    view.innerHTML = `
      <div class="state-box">
        <h2>Erro ao iniciar o Klughub Codex</h2>
        <p>${escapeHtml(err.message)}</p>
        <p style="font-size:0.85rem;">Dica: abra o site via servidor HTTP local (ex.: <code>python3 -m http.server 8000</code>) ou pelo GitHub Pages.</p>
      </div>
    `;
  }
}

boot();

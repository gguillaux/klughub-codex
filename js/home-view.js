// Módulo de renderização da Home e grade de obras do Klughub Codex

import { escapeHtml } from "./markdown.js";
import { getBestWorkProgress, getAllReadingProgress } from "./reading-progress.js";
import { DIAGRAM_CATALOG } from "./visuals/index.js";

export function formatCompactWords(totalWords) {
  if (totalWords >= 1_000_000) {
    return `${(totalWords / 1_000_000).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} mi`;
  }
  if (totalWords >= 1_000) {
    return `${Math.round(totalWords / 1000).toLocaleString("pt-BR")} mil`;
  }
  return totalWords.toLocaleString("pt-BR");
}

export function renderWorkCardsGrid(works) {
  return `
    <div class="cards-grid">
      ${works
        .map((w) => {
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
        })
        .join("")}
    </div>
  `;
}

export function getFilteredWorksForHome(catalog, filterKey) {
  const philMap = new Map(catalog.philosophers.map((p) => [p.slug, p]));
  return catalog.works.filter((w) => {
    if (filterKey === "all") return true;
    if (filterKey === "full") return Boolean(w.hasFullTranslation);
    if (filterKey === "pending") return !w.hasFullTranslation && !w.isExcerptOnly;
    if (filterKey.startsWith("period:")) {
      const target = filterKey.slice(7);
      return philMap.get(w.philosopher)?.historicalPeriod === target;
    }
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

function buildContinueReadingHtml(catalog) {
  const inProgress = getAllReadingProgress()
    .filter((p) => p.percent > 0 && p.percent < 100)
    .slice(0, 4);
  if (inProgress.length === 0) return "";
  const workMap = new Map(catalog.works.map((w) => [w.slug, w]));
  const cards = inProgress
    .map((prog) => {
      const w = workMap.get(prog.slug);
      if (!w) return "";
      const modeSeg = prog.mode === "integral" ? "integral" : "leitura";
      const secSeg = prog.sectionId ? `/${encodeURIComponent(prog.sectionId)}` : "";
      const href = `#/obra/${escapeHtml(w.slug)}/${modeSeg}${secSeg}`;
      return `
        <a href="${href}" class="continue-reading-card">
          <div class="continue-reading-top">
            <span class="continue-reading-author">${escapeHtml(w.authorName || "")}</span>
            <span class="continue-reading-pct">${prog.percent}%</span>
          </div>
          <strong class="continue-reading-title">${escapeHtml(w.title)}</strong>
          ${prog.sectionTitle ? `<span class="continue-reading-chap">${escapeHtml(prog.sectionTitle)}</span>` : ""}
          <div class="work-card-progress-bar"><span style="width:${prog.percent}%"></span></div>
        </a>
      `;
    })
    .filter(Boolean)
    .join("");
  if (!cards) return "";
  return `
    <section class="continue-reading-section" aria-label="Continuar de onde parou">
      <div class="continue-reading-head">
        <h2>Continuar de onde parou</h2>
        <span class="continue-reading-sub">Seu progresso salvo neste navegador</span>
      </div>
      <div class="continue-reading-grid">${cards}</div>
    </section>
  `;
}

export function buildHomeCatalogHtml(catalog, filterKey) {
  const activePhils = [...catalog.philosophers]
    .filter((p) => p.status === "active")
    .sort((a, b) => (a.birthYear ?? 9999) - (b.birthYear ?? 9999));
  const filteredWorks = getFilteredWorksForHome(catalog, filterKey);
  const sections = activePhils
    .map((phil) => {
      const works = filteredWorks.filter((w) => w.philosopher === phil.slug);
      if (works.length === 0) return "";
      const langLabel = phil.languageLabel ? ` · ${phil.languageLabel}` : "";
      const datesLabel = phil.dates ? ` · ${phil.dates}` : "";
      const desc = phil.homeSummary || phil.summary || "";
      return `
        <section class="home-phil-section">
          <div class="section-head">
            <h2><a href="#/filosofo/${escapeHtml(phil.slug)}" style="color:inherit;text-decoration:none;">${escapeHtml(phil.name)}${escapeHtml(langLabel)}${escapeHtml(datesLabel)}</a></h2>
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

export function renderHomeView(view, { state, renderToc, appendFooter }) {
  view.classList.add("wide");
  renderToc([]);
  document.title = "Klughub Codex — Wiki Moderna e Didática de Filosofia";

  const totalWords = state.catalog.works.reduce((sum, w) => sum + (w.wordCountEn || 0), 0);
  const fullTranslatedCount = state.catalog.works.filter((w) => w.hasFullTranslation).length;
  const pendingCount = state.catalog.works.filter((w) => !w.hasFullTranslation && !w.isExcerptOnly).length;
  const activePhils = state.catalog.philosophers.filter((p) => p.status === "active");
  const philMap = new Map(state.catalog.philosophers.map((p) => [p.slug, p]));
  const langCount = new Set(
    state.catalog.works
      .map((w) => w.sourceLanguage || philMap.get(w.philosopher)?.languageCode)
      .filter(Boolean)
  ).size;

  const periodPills = [
    { key: "period:Filosofia Antiga", label: "Antiga" },
    { key: "period:Filosofia Medieval", label: "Medieval" },
    { key: "period:Renascimento", label: "Renascimento" },
    { key: "period:Filosofia Moderna", label: "Moderna" },
    { key: "period:Filosofia Contemporânea", label: "Contemporânea" },
  ];

  const filterPills = [
    { key: "all", label: `Todos (${state.catalog.works.length})` },
    { key: "full", label: `Integral Bilíngue (${fullTranslatedCount})` },
    ...(pendingCount > 0 ? [{ key: "pending", label: `Somente Original (${pendingCount})` }] : []),
    ...periodPills,
    { key: "lang:grc", label: "Grego Antigo" },
    { key: "lang:la", label: "Latim" },
    { key: "lang:de", label: "Alemão" },
    { key: "lang:fr", label: "Francês" },
    { key: "lang:en", label: "Inglês" },
    { key: "lang:it", label: "Italiano" },
    { key: "lang:da", label: "Dinamarquês" },
  ];

  if (state.homeFilter && state.homeFilter.startsWith("phil:")) {
    state.homeFilter = "all";
  }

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

    ${buildContinueReadingHtml(state.catalog)}

    <div class="home-filters" role="group" aria-label="Filtrar obras por período histórico ou idioma">
      ${filterPills
        .map(
          (fp) => `<button type="button" class="filter-pill" data-home-filter="${escapeHtml(fp.key)}" aria-pressed="${state.homeFilter === fp.key}">${escapeHtml(fp.label)}</button>`
        )
        .join("")}
    </div>

    <div id="home-catalog-mount">${buildHomeCatalogHtml(state.catalog, state.homeFilter)}</div>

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
      if (catalogMount) catalogMount.innerHTML = buildHomeCatalogHtml(state.catalog, state.homeFilter);
    });
  });

  appendFooter(view);
}

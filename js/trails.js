// Página de Trilhas Guiadas de Estudo (#/trilhas) do Klughub Codex

import { escapeHtml } from "./markdown.js";
import { getBestWorkProgress } from "./reading-progress.js";

const TAB_LABEL = {
  estudo: "Estudo & Análise",
  leitura: "Passagens Bilíngues",
  integral: "Texto Integral",
};

export function renderTrailsPage(view, catalog, trailsData, { renderToc, appendFooter }) {
  view.classList.add("wide");
  document.title = "Trilhas de Estudo — Klughub Codex";

  const trails = Array.isArray(trailsData?.trails) ? trailsData.trails : [];
  const workMap = new Map(catalog.works.map((w) => [w.slug, w]));

  const tocItems = trails.map((t) => ({ id: `trilha-${t.id}`, text: t.title, level: 2 }));
  renderToc(tocItems);

  view.innerHTML = `
    <div class="breadcrumbs">
      <a href="#/">Início</a> <span>/</span> <span>Trilhas de Estudo</span>
    </div>

    <header class="page-head">
      <span class="badge-eyebrow">Percursos Guiados · Curadoria Klughub</span>
      <h1>Trilhas de Estudo</h1>
      <p class="page-lead">
        Não sabe por onde começar entre <strong>${catalog.works.length} obras</strong>? Escolha um dos
        <strong>${trails.length} percursos didáticos</strong> abaixo — cada trilha organiza os clássicos em ordem
        argumentativa e acompanha seu progresso real de leitura automaticamente.
      </p>
    </header>

    <div class="trails-list">
      ${trails
        .map((trail) => {
          const validSteps = trail.steps
            .map((st, idx) => ({ ...st, idx, work: workMap.get(st.slug) }))
            .filter((st) => Boolean(st.work));

          const progressVals = validSteps.map((st) => {
            const p = getBestWorkProgress(st.slug);
            return p ? Math.min(100, Math.max(0, p.percent)) : 0;
          });
          const avgPct = progressVals.length
            ? Math.round(progressVals.reduce((a, b) => a + b, 0) / progressVals.length)
            : 0;
          const completedCount = progressVals.filter((v) => v >= 100).length;

          return `
            <section class="trail-card" id="trilha-${escapeHtml(trail.id)}" style="--trail-accent:${escapeHtml(trail.accent || "var(--accent)")};">
              <div class="trail-head">
                <div>
                  <span class="trail-level">${escapeHtml(trail.level)} · ${validSteps.length} leituras</span>
                  <h2>${escapeHtml(trail.title)}</h2>
                  <p class="trail-subtitle">${escapeHtml(trail.subtitle)}</p>
                </div>
                <div class="trail-progress-summary">
                  <strong>${avgPct}%</strong>
                  <span>${completedCount}/${validSteps.length} concluída${completedCount === 1 ? "" : "s"}</span>
                </div>
              </div>
              <div class="trail-progress-bar" aria-label="Progresso da trilha ${escapeHtml(trail.title)}: ${avgPct}%">
                <span style="width:${avgPct}%"></span>
              </div>
              <p class="trail-desc">${escapeHtml(trail.description)}</p>
              <ol class="trail-steps">
                ${validSteps
                  .map((st) => {
                    const prog = getBestWorkProgress(st.slug);
                    const pct = prog ? Math.min(100, Math.max(0, prog.percent)) : 0;
                    const tab = st.suggestedTab || "estudo";
                    const href = tab === "estudo"
                      ? `#/obra/${escapeHtml(st.slug)}`
                      : `#/obra/${escapeHtml(st.slug)}/${tab}`;
                    const actionLabel = pct >= 100
                      ? "Rever ✓"
                      : pct > 0
                      ? `Continuar (${pct}%)`
                      : "Iniciar →";
                    return `
                      <li class="trail-step${pct >= 100 ? " is-done" : ""}">
                        <span class="trail-step-num">${st.idx + 1}</span>
                        <div class="trail-step-body">
                          <div class="trail-step-top">
                            <a href="#/obra/${escapeHtml(st.slug)}" class="trail-step-title">${escapeHtml(st.work.title)}</a>
                            <span class="trail-step-meta">${escapeHtml(st.work.authorName)} · ${escapeHtml(st.work.date)}</span>
                          </div>
                          <p class="trail-step-why">${escapeHtml(st.why)}</p>
                          <div class="trail-step-foot">
                            <span class="trail-step-badge">Sugestão: ${escapeHtml(TAB_LABEL[tab] || "Estudo")}</span>
                            ${st.work.hasFullTranslation ? `<span class="badge-integral">Integral Bilíngue</span>` : ""}
                            ${pct > 0 ? `<span class="trail-step-pct">${pct}% lido</span>` : ""}
                          </div>
                        </div>
                        <a href="${href}" class="btn ${pct > 0 && pct < 100 ? "btn-primary" : "btn-secondary"} btn-sm trail-step-cta">${actionLabel}</a>
                      </li>
                    `;
                  })
                  .join("")}
              </ol>
            </section>
          `;
        })
        .join("")}
    </div>
  `;

  appendFooter(view);
}

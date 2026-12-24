// Glossário filosófico: página completa + modal rápido de definição

import { escapeHtml } from "./markdown.js";

function normalizeSearch(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

export function openGlossaryModal(termId, glossary, catalog) {
  const dialog = document.getElementById("glossary-dialog");
  const titleEl = document.getElementById("glossary-dialog-title");
  const greekEl = document.getElementById("glossary-dialog-greek");
  const bodyEl = document.getElementById("glossary-dialog-body");
  if (!dialog || !glossary) return;

  const entry = glossary.terms.find((t) => t.id === termId);
  if (!entry) return;

  titleEl.textContent = entry.term;
  greekEl.textContent = `${entry.greek} (${entry.translit}) · ${entry.category}`;

  const workLinks = (entry.works || [])
    .map((slug) => {
      const work = catalog.works.find((w) => w.slug === slug);
      return work
        ? `<a href="#/obra/${escapeHtml(work.slug)}" class="btn btn-secondary btn-sm" data-close-on-click>${escapeHtml(work.title)}</a>`
        : "";
    })
    .join("");

  bodyEl.innerHTML = `
    <p style="font-family: var(--font-serif); font-size: 1.08rem; line-height: 1.65; margin-top: 0;">
      ${escapeHtml(entry.short)}
    </p>
    <p style="font-size: 0.92rem; line-height: 1.6; color: var(--text-secondary);">
      ${escapeHtml(entry.definition)}
    </p>
    ${workLinks ? `<div style="margin-top: 1.15rem; padding-top: 0.85rem; border-top: 1px solid var(--border);"><div class="nav-group-label" style="padding:0; margin-bottom:0.5rem;">Aparece em</div><div style="display:flex; flex-wrap:wrap; gap:0.45rem;">${workLinks}</div></div>` : ""}
    <div style="margin-top: 1.15rem; display: flex; justify-content: flex-end;">
      <a href="#/glossario" class="btn btn-ghost btn-sm" data-close-on-click>Abrir glossário completo →</a>
    </div>
  `;

  bodyEl.querySelectorAll("[data-close-on-click]").forEach((el) => {
    el.addEventListener("click", () => dialog.close());
  });

  if (!dialog.open) dialog.showModal();
}

export function renderGlossaryPage(container, glossary, catalog) {
  const categories = ["Todos", ...new Set(glossary.terms.map((t) => t.category))];

  container.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span><span>Glossário</span>
    </nav>
    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow">Léxico Filosófico</span>
        <span class="work-card-steph">${glossary.terms.length} conceitos</span>
      </div>
      <h1>Glossário Filosófico</h1>
      <p class="work-subtitle">Conceitos essenciais em Grego Antigo, Alemão e Latim explicados de forma didática para acompanhar Platão e Nietzsche.</p>
    </header>

    <div class="glossary-controls">
      <input
        type="search"
        id="glossary-filter-input"
        class="reader-input"
        placeholder="Filtrar conceito, termo grego ou definição…"
        style="flex: 1; min-width: 240px;"
      />
      <div class="chip-bar" id="glossary-cat-bar" style="margin: 0;">
        ${categories
          .map(
            (cat, i) =>
              `<button type="button" class="chip-btn${i === 0 ? " active" : ""}" data-cat="${escapeHtml(cat)}">${escapeHtml(cat)}</button>`
          )
          .join("")}
      </div>
    </div>

    <div class="glossary-grid" id="glossary-grid"></div>
  `;

  const input = container.querySelector("#glossary-filter-input");
  const catBar = container.querySelector("#glossary-cat-bar");
  const grid = container.querySelector("#glossary-grid");
  let activeCat = "Todos";

  function paint() {
    const rawQuery = (input.value || "").trim();
    const q = normalizeSearch(rawQuery);
    const filtered = glossary.terms.filter((t) => {
      const catOk = activeCat === "Todos" || t.category === activeCat;
      if (!catOk) return false;
      if (!q) return true;
      return (
        normalizeSearch(t.term).includes(q) ||
        normalizeSearch(t.greek).includes(q) ||
        normalizeSearch(t.translit).includes(q) ||
        normalizeSearch(t.category).includes(q) ||
        normalizeSearch(t.short).includes(q) ||
        normalizeSearch(t.definition).includes(q)
      );
    });

    if (filtered.length === 0) {
      grid.innerHTML = `<div class="state-box" style="grid-column: 1 / -1;">Nenhum conceito encontrado para "${escapeHtml(rawQuery)}".</div>`;
      return;
    }

    grid.innerHTML = filtered
      .map((t) => {
        const links = (t.works || [])
          .map((slug) => {
            const w = catalog.works.find((x) => x.slug === slug);
            return w ? `<a href="#/obra/${escapeHtml(w.slug)}" class="tag">${escapeHtml(w.title)}</a>` : "";
          })
          .join("");
        return `
          <article class="glossary-card" id="term-${escapeHtml(t.id)}">
            <span class="glossary-cat">${escapeHtml(t.category)}</span>
            <div class="glossary-card-head">
              <h3>${escapeHtml(t.term)}</h3>
            </div>
            <div class="glossary-greek">${escapeHtml(t.greek)} · <em>${escapeHtml(t.translit)}</em></div>
            <p><strong>Resumo:</strong> ${escapeHtml(t.short)}</p>
            <p>${escapeHtml(t.definition)}</p>
            <div class="glossary-links">${links}</div>
          </article>
        `;
      })
      .join("");
  }

  input.addEventListener("input", paint);
  catBar.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-cat]");
    if (!btn) return;
    activeCat = btn.dataset.cat;
    catBar.querySelectorAll(".chip-btn").forEach((b) => b.classList.toggle("active", b === btn));
    paint();
  });

  paint();
}

// Busca global instantânea (<dialog>) cobrindo filósofos, obras, diagramas e glossário

import { escapeHtml } from "./markdown.js";
import { navigate } from "./router.js";
import { openGlossaryModal } from "./glossary.js";
import { DIAGRAM_CATALOG } from "./visuals/index.js";

function normalize(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

export function initSearch({ catalog, glossary }) {
  const dialog = document.getElementById("search-dialog");
  const openBtn = document.getElementById("search-open-btn");
  const input = document.getElementById("search-modal-input");
  const list = document.getElementById("search-results");
  if (!dialog || !input || !list) return;

  const index = [
    ...catalog.philosophers.map((p) => ({
      kind: "Filósofo",
      title: p.name,
      snippet: `${p.dates} — ${p.summary}`,
      tokens: normalize(`${p.name} ${p.greekName} ${p.summary} ${p.era}`),
      action: () => navigate(`#/filosofo/${p.slug}`),
    })),
    ...catalog.works.map((w) => ({
      kind: "Obra",
      title: w.title,
      snippet: `${w.greekTitle} (${w.stephanusRange || w.structureLabel || w.date}) — ${w.summary}`,
      tokens: normalize(`${w.title} ${w.englishTitle} ${w.greekTitle} ${w.authorName || ""} ${w.summary} ${(w.themes || []).join(" ")}`),
      action: () => navigate(`#/obra/${w.slug}`),
    })),
    ...catalog.works.map((w) => ({
      kind: "Bilíngue",
      title: `${w.title} — Leitura Bilíngue (IA)`,
      snippet: `Trechos comentados em PT-BR + texto original (${w.stephanusRange || w.structureLabel || w.date}).`,
      tokens: normalize(`bilingue traducao ia leitura ${w.title} ${w.englishTitle} ${w.authorName || ""}`),
      action: () => navigate(`#/obra/${w.slug}/leitura`),
    })),
    ...catalog.works.flatMap((w) =>
      (w.canonicalHighlights || []).map((h) => ({
        kind: "Passagem",
        title: `${h.title} (${w.title})`,
        snippet: `${h.stephanus} — ${h.snippet}`,
        tokens: normalize(`${h.title} ${h.stephanus} ${h.snippet} ${w.title} ${w.authorName || ""} passagem trecho`),
        action: () => navigate(h.tab === "leitura" ? `#/obra/${w.slug}/leitura` : `#/obra/${w.slug}`),
      }))
    ),
    ...DIAGRAM_CATALOG.map((d) => ({
      kind: "Diagrama",
      title: d.title,
      snippet: d.description,
      tokens: normalize(`diagrama simulador ilustracao ${d.title} ${d.description} ${d.workTitle}`),
      action: () => navigate(`#/obra/${d.workSlug}`),
    })),
    ...glossary.terms.map((t) => ({
      kind: "Glossário",
      title: `${t.term} (${t.greek})`,
      snippet: t.short,
      tokens: normalize(`${t.term} ${t.greek} ${t.translit} ${t.short} ${t.definition} ${t.category}`),
      action: () => openGlossaryModal(t.id, glossary, catalog),
    })),
  ];

  let activeIdx = 0;
  let currentMatches = [];

  function renderResults(query) {
    const q = normalize(query.trim());
    currentMatches = q
      ? index.filter((item) => item.tokens.includes(q)).slice(0, 14)
      : index.slice(0, 8);
    activeIdx = 0;

    if (currentMatches.length === 0) {
      list.innerHTML = `<li style="padding: 1.5rem; text-align: center; color: var(--text-muted); font-size: 0.9rem;">Nenhum resultado para "${escapeHtml(query)}".</li>`;
      return;
    }

    list.innerHTML = currentMatches
      .map(
        (item, idx) => `
          <li>
            <button type="button" class="search-result-btn${idx === 0 ? " active" : ""}" data-idx="${idx}" role="option">
              <div class="search-result-top">
                <span class="search-result-title">${escapeHtml(item.title)}</span>
                <span class="search-result-kind">${escapeHtml(item.kind)}</span>
              </div>
              <span class="search-result-snippet">${escapeHtml(item.snippet)}</span>
            </button>
          </li>
        `
      )
      .join("");
  }

  function openSearch() {
    if (!dialog.open) {
      dialog.showModal();
      input.value = "";
      renderResults("");
      setTimeout(() => input.focus(), 20);
    }
  }

  function runSelected(idx) {
    const item = currentMatches[idx];
    if (!item) return;
    dialog.close();
    item.action();
  }

  openBtn?.addEventListener("click", openSearch);
  input.addEventListener("input", () => renderResults(input.value));

  input.addEventListener("keydown", (e) => {
    const buttons = list.querySelectorAll(".search-result-btn");
    if (e.key === "ArrowDown") {
      e.preventDefault();
      if (buttons.length === 0) return;
      activeIdx = (activeIdx + 1) % buttons.length;
      buttons.forEach((b, i) => b.classList.toggle("active", i === activeIdx));
      buttons[activeIdx].scrollIntoView({ block: "nearest" });
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      if (buttons.length === 0) return;
      activeIdx = (activeIdx - 1 + buttons.length) % buttons.length;
      buttons.forEach((b, i) => b.classList.toggle("active", i === activeIdx));
      buttons[activeIdx].scrollIntoView({ block: "nearest" });
    } else if (e.key === "Enter" && currentMatches.length > 0) {
      e.preventDefault();
      runSelected(activeIdx);
    }
  });

  list.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-idx]");
    if (!btn) return;
    runSelected(Number(btn.dataset.idx));
  });

  window.addEventListener("keydown", (e) => {
    const isTyping = ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName);
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      openSearch();
    } else if (e.key === "/" && !isTyping && !dialog.open) {
      e.preventDefault();
      openSearch();
    }
  });
}

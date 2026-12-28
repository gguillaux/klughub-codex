// Busca global instantânea (<dialog>) cobrindo filósofos, obras, diagramas, glossário
// e busca sob demanda nos textos PT-BR da Leitura Bilíngue

import { escapeHtml } from "./markdown.js";
import { navigate } from "./router.js";
import { openGlossaryModal } from "./glossary.js";
import { DIAGRAM_CATALOG } from "./visuals/index.js";

const APP_ROOT = new URL("../", import.meta.url);

function resolveAppUrl(path) {
  const clean = String(path || "").replace(/^\.\//, "");
  return new URL(clean, APP_ROOT).href;
}

function normalize(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();
}

function extractCenteredSnippet(rawText, query) {
  const clean = String(rawText || "").replace(/\s+/g, " ").trim();
  if (!query) return clean.slice(0, 140) + (clean.length > 140 ? "…" : "");
  const normClean = normalize(clean);
  const normQ = normalize(query);
  const idx = normClean.indexOf(normQ);
  if (idx === -1) return clean.slice(0, 140) + (clean.length > 140 ? "…" : "");
  const start = Math.max(0, idx - 55);
  const end = Math.min(clean.length, idx + query.length + 85);
  return `${start > 0 ? "…" : ""}${clean.slice(start, end)}${end < clean.length ? "…" : ""}`;
}

export function initSearch({ catalog, glossary, trails }) {
  const dialog = document.getElementById("search-dialog");
  const openBtn = document.getElementById("search-open-btn");
  const input = document.getElementById("search-modal-input");
  const list = document.getElementById("search-results");
  if (!dialog || !input || !list) return;

  // Garante rodapé informativo no modal de busca
  let statusEl = dialog.querySelector(".search-modal-footer");
  if (!statusEl) {
    statusEl = document.createElement("div");
    statusEl.className = "search-modal-footer";
    statusEl.textContent = "↑↓ navegar · Enter abrir · Esc fechar";
    dialog.appendChild(statusEl);
  }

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
        action: () => {
          if (h.tab === "leitura") {
            const secSuffix = h.sectionId ? `/${encodeURIComponent(h.sectionId)}` : "";
            navigate(`#/obra/${w.slug}/leitura${secSuffix}`);
          } else {
            navigate(`#/obra/${w.slug}`);
          }
        },
      }))
    ),
    ...((trails?.trails || []).map((tr) => ({
      kind: "Trilha",
      title: tr.title,
      snippet: tr.subtitle || tr.description || "",
      tokens: normalize(`trilha roteiro guia estudo ${tr.title} ${tr.subtitle || ""} ${tr.description || ""} ${tr.level || ""}`),
      action: () => navigate("#/trilhas"),
    }))),
    {
      kind: "Página",
      title: "Estatísticas do Codex",
      snippet: "Acessos, obras, autores e diagramas mais estudados.",
      tokens: normalize("estatisticas acessos metricas ranking obras populares autores diagramas"),
      action: () => navigate("#/estatisticas"),
    },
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

  let bilingualLoaded = false;
  let bilingualPromise = null;

  function ensureBilingualCorpus() {
    if (bilingualLoaded || bilingualPromise) return bilingualPromise;
    statusEl.textContent = "Indexando traduções bilíngues em PT-BR…";
    bilingualPromise = Promise.allSettled(
      catalog.works.map(async (w) => {
        const res = await fetch(resolveAppUrl(w.bilingualPath));
        if (!res.ok) return null;
        return { work: w, data: await res.json() };
      })
    ).then((results) => {
      let pairCount = 0;
      for (const r of results) {
        if (r.status !== "fulfilled" || !r.value) continue;
        const { work: w, data } = r.value;
        for (const sec of data.sections || []) {
          for (const pair of sec.pairs || []) {
            if (!pair.pt) continue;
            index.push({
              kind: "Trecho PT-BR",
              title: `${sec.title} (${w.title})`,
              stephanus: pair.stephanus || sec.stephanus || "",
              rawText: pair.pt,
              tokens: normalize(`${pair.pt} ${pair.note || ""} ${sec.title} ${w.title} ${w.authorName || ""}`),
              action: () => navigate(`#/obra/${w.slug}/leitura/${encodeURIComponent(sec.id)}`),
            });
            pairCount++;
          }
        }
      }
      bilingualLoaded = true;
      statusEl.textContent = `↑↓ navegar · Enter abrir · Esc fechar · ${pairCount} trechos PT-BR indexados`;
      if (dialog.open && input.value.trim().length > 0) {
        renderResults(input.value);
      }
    });
    return bilingualPromise;
  }

  let activeIdx = 0;
  let currentMatches = [];

  function renderResults(query) {
    const rawQ = query.trim();
    const q = normalize(rawQ);
    if (!q) {
      currentMatches = index.filter((item) => item.kind !== "Trecho PT-BR").slice(0, 8);
    } else {
      const metaHits = index.filter((item) => item.kind !== "Trecho PT-BR" && item.tokens.includes(q));
      const textHits = index.filter((item) => item.kind === "Trecho PT-BR" && item.tokens.includes(q));
      currentMatches = [...metaHits.slice(0, 10), ...textHits.slice(0, 8)].slice(0, 16);
    }
    activeIdx = 0;

    if (currentMatches.length === 0) {
      list.innerHTML = `<li style="padding: 1.5rem; text-align: center; color: var(--text-muted); font-size: 0.9rem;">Nenhum resultado para "${escapeHtml(query)}".</li>`;
      return;
    }

    list.innerHTML = currentMatches
      .map((item, idx) => {
        const snippet =
          item.kind === "Trecho PT-BR"
            ? `${item.stephanus ? `${item.stephanus} — ` : ""}${extractCenteredSnippet(item.rawText, rawQ)}`
            : item.snippet;
        return `
          <li>
            <button type="button" class="search-result-btn${idx === 0 ? " active" : ""}" data-idx="${idx}" role="option">
              <div class="search-result-top">
                <span class="search-result-title">${escapeHtml(item.title)}</span>
                <span class="search-result-kind">${escapeHtml(item.kind)}</span>
              </div>
              <span class="search-result-snippet">${escapeHtml(snippet)}</span>
            </button>
          </li>
        `;
      })
      .join("");
  }

  function openSearch() {
    if (!dialog.open) {
      dialog.showModal();
      input.value = "";
      renderResults("");
      ensureBilingualCorpus();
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

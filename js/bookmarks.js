// Caderno de Citações Favoritas (localStorage) + exportação em Markdown

import { escapeHtml } from "./markdown.js";
import { getAllReadingProgress, clearWorkProgress } from "./reading-progress.js";
import {
  HIGHLIGHT_COLORS,
  getHighlights,
  removeHighlight,
  clearHighlights,
  buildHighlightDeepHash,
  exportHighlightsMarkdown,
  exportHighlightsBackupJson,
  importHighlightsBackupJson,
} from "./highlights.js";

const STORAGE_KEY = "klughub-codex-bookmarks";

export function makeBookmarkId(workSlug, sectionId, pairIdx) {
  return `${workSlug}:${sectionId}:${pairIdx}`;
}

export function getBookmarks() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.sort((a, b) => (b.savedAt || 0) - (a.savedAt || 0));
  } catch (_) {
    return [];
  }
}

function saveBookmarks(list) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  } catch (_) {}
  window.dispatchEvent(new CustomEvent("codex:bookmarks-changed", { detail: { count: list.length } }));
}

export function isBookmarked(id) {
  return getBookmarks().some((b) => b.id === id);
}

export function toggleBookmark(item) {
  const list = getBookmarks();
  const idx = list.findIndex((b) => b.id === item.id);
  if (idx >= 0) {
    list.splice(idx, 1);
    saveBookmarks(list);
    return false;
  }
  list.unshift({
    ...item,
    savedAt: Date.now(),
  });
  saveBookmarks(list);
  return true;
}

export function removeBookmark(id) {
  const next = getBookmarks().filter((b) => b.id !== id);
  saveBookmarks(next);
}

export function clearBookmarks() {
  saveBookmarks([]);
}

export function exportBookmarksMarkdown(items = getBookmarks()) {
  const dateStr = new Date().toLocaleDateString("pt-BR");
  const lines = [
    "# Caderno de Citações — Klughub Codex",
    "",
    `Exportado em ${dateStr} · ${items.length} ${items.length === 1 ? "trecho salvo" : "trechos salvos"}.`,
    "",
  ];

  const baseUrl = `${window.location.origin}${window.location.pathname}`;
  for (const b of items) {
    const quoteLines = String(b.pt || "")
      .split(/\n{2,}/)
      .map((p) => p.trim())
      .filter(Boolean)
      .map((p) => `> ${p}`)
      .join("\n>\n");

    const ref = `${b.authorName || "Filosofia"}, *${b.workTitle}* (${b.stephanus || b.sectionTitle || ""})`;
    const deepHash = `#/obra/${encodeURIComponent(b.workSlug)}/leitura/${encodeURIComponent(b.sectionId)}`;
    lines.push(`## ${b.sectionTitle || b.workTitle}`);
    lines.push("");
    lines.push(quoteLines);
    lines.push("");
    lines.push(`— ${ref} · [Abrir passagem no Klughub Codex](${baseUrl}${deepHash})`);
    lines.push("");
    lines.push("---");
    lines.push("");
  }

  return lines.join("\n");
}

export function renderBookmarksPage(view, catalog = null) {
  const items = getBookmarks();
  const highlights = getHighlights();
  const readings = getAllReadingProgress();
  const workMap = new Map((catalog?.works || []).map((w) => [w.slug, w]));

  const readingsHtml =
    readings.length > 0
      ? `<section class="reading-progress-section" aria-label="Minhas Leituras em Andamento">
          <div class="reading-progress-head">
            <h2>Minhas Leituras em Andamento</h2>
            <span class="work-card-steph">${readings.length} ${readings.length === 1 ? "obra" : "obras"}</span>
          </div>
          <div class="reading-progress-grid">
            ${readings
              .map((r) => {
                const w = workMap.get(r.slug);
                const title = w?.title || r.slug;
                const modeLabel = r.mode === "integral" ? "Texto Integral" : "Passagens Bilíngues";
                const deepHash = `#/obra/${encodeURIComponent(r.slug)}/${r.mode === "integral" ? "integral" : "leitura"}${r.sectionId ? `/${encodeURIComponent(r.sectionId)}` : ""}`;
                const posLabel =
                  r.sectionCount > 0
                    ? `${r.mode === "integral" ? "Cap." : "Passagem"} ${r.sectionIdx + 1}/${r.sectionCount}${r.sectionTitle ? ` · ${r.sectionTitle}` : ""}`
                    : r.sectionTitle || "";
                return `
                  <article class="reading-progress-card">
                    <div class="reading-progress-card-top">
                      <div>
                        <span class="reading-progress-mode">${escapeHtml(modeLabel)}</span>
                        <h3><a href="${deepHash}">${escapeHtml(title)}</a></h3>
                      </div>
                      <span class="reading-hud-pct${r.percent >= 100 ? " is-done" : ""}">${r.percent >= 100 ? "100% ✓" : `${r.percent}%`}</span>
                    </div>
                    ${posLabel ? `<p class="reading-progress-pos">${escapeHtml(posLabel)}</p>` : ""}
                    <div class="work-card-progress-bar"><span style="width:${r.percent}%"></span></div>
                    <div class="reading-progress-card-actions">
                      <a href="${deepHash}" class="btn btn-primary btn-sm">${r.percent >= 100 ? "Rever obra →" : "Continuar →"}</a>
                      <button type="button" class="btn btn-ghost btn-sm" data-reset-prog="${escapeHtml(r.slug)}">Zerar</button>
                    </div>
                  </article>
                `;
              })
              .join("")}
          </div>
        </section>`
      : "";

  view.innerHTML = `
    <nav class="breadcrumbs" aria-label="Caminho">
      <a href="#/">Início</a><span>/</span><span>Passagens Salvas</span>
    </nav>

    <header class="work-header">
      <div class="work-header-top">
        <span class="badge-eyebrow">Caderno Pessoal · localStorage</span>
        <span class="work-card-steph">${items.length} ${items.length === 1 ? "passagem" : "passagens"} · ${highlights.length} ${highlights.length === 1 ? "grifo" : "grifos"}</span>
      </div>
      <h1>Passagens Salvas &amp; Grifos</h1>
      <p class="work-subtitle">Reúna seus trechos favoritos, grifos da Leitura Integral Bilíngue e acompanhe seu progresso em todas as obras do Codex.</p>
    </header>

    ${readingsHtml}

    <section class="highlights-section" aria-label="Meus Grifos na Leitura Integral">
      <div class="reading-progress-head">
        <h2>Meus Grifos (Leitura Integral)</h2>
        <span class="work-card-steph">${highlights.length} ${highlights.length === 1 ? "grifo" : "grifos"}</span>
      </div>
      <div class="bookmarks-toolbar">
        <div class="bookmarks-toolbar-left">
          ${highlights.length > 0 ? `<button type="button" class="btn btn-primary btn-sm" id="hl-copy-md">Copiar grifos (.md)</button>` : ""}
          ${highlights.length > 0 ? `<button type="button" class="btn btn-secondary btn-sm" id="hl-download-md">Baixar .md</button>` : ""}
          <button type="button" class="btn btn-secondary btn-sm" id="hl-export-json">Backup (.json)</button>
          <label class="btn btn-secondary btn-sm" style="cursor:pointer;">
            Restaurar (.json)
            <input type="file" id="hl-import-json" accept=".json,application/json" hidden />
          </label>
        </div>
        ${highlights.length > 0 ? `<button type="button" class="btn btn-ghost btn-sm" id="hl-clear-all">Limpar grifos</button>` : ""}
      </div>
      <p id="hl-import-status" class="hl-import-status" hidden role="status"></p>
      ${
        highlights.length === 0
          ? `<div class="state-box" style="margin-bottom:1.5rem;">
              <strong>Nenhum grifo ainda.</strong>
              <p>Na aba <em>Texto Integral (Bilíngue)</em> de qualquer obra, selecione qualquer trecho em PT-BR ou no original e clique em uma das 3 cores (Âmbar, Sálvia ou Índigo) na barra flutuante.</p>
            </div>`
          : `<div class="bookmarks-grid" style="margin-bottom:1.8rem;">
              ${highlights
                .map((h) => {
                  const deepHash = buildHighlightDeepHash(h);
                  const colLabel = h.column === "orig" ? "Original" : "PT-BR";
                  const colorLabel = HIGHLIGHT_COLORS.find((c) => c.id === h.color)?.label || "Âmbar";
                  return `
                    <article class="bookmark-card hl-card hl-card-${escapeHtml(h.color)}" data-hl-card-id="${escapeHtml(h.id)}">
                      <div class="bookmark-card-head">
                        <div>
                          <div class="bookmark-card-meta">
                            <span class="hl-dot-inline hl-swatch-${escapeHtml(h.color)}" title="${escapeHtml(colorLabel)}"></span>
                            <strong>${escapeHtml(h.workTitle)}</strong>${h.authorName ? ` · ${escapeHtml(h.authorName)}` : ""}
                            · <span class="work-card-steph">§${h.paraIdx + 1} · ${colLabel}</span>
                          </div>
                          <h3><a href="${escapeHtml(deepHash)}">${escapeHtml(h.sectionTitle || h.workTitle)}</a></h3>
                        </div>
                        <button type="button" class="btn btn-ghost btn-sm" data-hl-remove="${escapeHtml(h.id)}" aria-label="Remover grifo">Remover</button>
                      </div>
                      <blockquote class="bookmark-quote hl-quote-${escapeHtml(h.color)}">${escapeHtml(h.quote)}</blockquote>
                      ${h.note ? `<p class="hl-card-note"><strong>Nota:</strong> ${escapeHtml(h.note)}</p>` : ""}
                      <div class="bookmark-card-actions">
                        <a href="${escapeHtml(deepHash)}" class="btn btn-secondary btn-sm">Ir para o trecho →</a>
                      </div>
                    </article>
                  `;
                })
                .join("")}
            </div>`
      }
    </section>

    <div class="reading-progress-head" style="margin-top:0.5rem;">
      <h2>Passagens Salvas (Bilíngues)</h2>
      <span class="work-card-steph">${items.length} ${items.length === 1 ? "trecho" : "trechos"}</span>
    </div>

    ${
      items.length > 0
        ? `<div class="bookmarks-toolbar">
            <div class="bookmarks-toolbar-left">
              <button type="button" class="btn btn-primary btn-sm" id="bm-copy-md">Copiar tudo em Markdown</button>
              <button type="button" class="btn btn-secondary btn-sm" id="bm-download-md">Baixar .md</button>
            </div>
            <button type="button" class="btn btn-ghost btn-sm" id="bm-clear-all">Limpar caderno</button>
          </div>`
        : ""
    }

    <div id="bookmarks-list">
      ${
        items.length === 0
          ? `<div class="state-box">
              <strong>Seu caderno ainda está vazio.</strong>
              <p>Na aba <em>Leitura Bilíngue (IA)</em> de qualquer obra, clique em <strong>Salvar ☆</strong> para guardar passagens aqui e exportá-las em Markdown.</p>
              <div style="display:flex; flex-wrap:wrap; justify-content:center; gap:0.6rem; margin-top:1rem;">
                <a href="#/obra/apologia-de-socrates/leitura" class="btn btn-primary btn-sm">Ler Platão →</a>
                <a href="#/obra/genealogia-da-moral/leitura" class="btn btn-secondary btn-sm">Ler Nietzsche →</a>
              </div>
            </div>`
          : `<div class="bookmarks-grid">
              ${items
                .map((b) => {
                  const deepHash = `#/obra/${encodeURIComponent(b.workSlug)}/leitura/${encodeURIComponent(b.sectionId)}`;
                  const paras = String(b.pt || "")
                    .split(/\n{2,}/)
                    .map((p) => p.trim())
                    .filter(Boolean)
                    .map((p) => `<p>${escapeHtml(p)}</p>`)
                    .join("");
                  return `
                    <article class="bookmark-card" data-bm-id="${escapeHtml(b.id)}">
                      <div class="bookmark-card-head">
                        <div>
                          <div class="bookmark-card-meta">
                            <strong>${escapeHtml(b.workTitle)}</strong> · ${escapeHtml(b.authorName || "")}
                            ${b.stephanus ? ` · <span class="work-card-steph">${escapeHtml(b.stephanus)}</span>` : ""}
                          </div>
                          <h3><a href="${deepHash}">${escapeHtml(b.sectionTitle || b.workTitle)}</a></h3>
                        </div>
                        <button type="button" class="btn btn-ghost btn-sm" data-bm-remove="${escapeHtml(b.id)}" aria-label="Remover passagem">Remover</button>
                      </div>
                      <blockquote class="bookmark-quote" lang="pt-BR">${paras}</blockquote>
                      <div class="bookmark-card-actions">
                        <a href="${deepHash}" class="btn btn-secondary btn-sm">Abrir na obra →</a>
                        <button type="button" class="copy-quote-btn" data-bm-copy="${escapeHtml(b.id)}">Copiar citação</button>
                      </div>
                    </article>
                  `;
                })
                .join("")}
            </div>`
      }
    </div>
  `;

  view.querySelector("#bm-copy-md")?.addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    const md = exportBookmarksMarkdown(items);
    try {
      await navigator.clipboard.writeText(md);
      const orig = btn.textContent;
      btn.textContent = "Markdown copiado ✓";
      setTimeout(() => {
        btn.textContent = orig;
      }, 1800);
    } catch (_) {
      btn.textContent = "Falha ao copiar";
      setTimeout(() => {
        btn.textContent = "Copiar tudo em Markdown";
      }, 1800);
    }
  });

  view.querySelector("#bm-download-md")?.addEventListener("click", () => {
    const md = exportBookmarksMarkdown(items);
    const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "klughub-codex-citacoes.md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  view.querySelectorAll("[data-reset-prog]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const slug = btn.dataset.resetProg;
      if (window.confirm("Zerar o progresso de leitura desta obra?")) {
        clearWorkProgress(slug);
        renderBookmarksPage(view, catalog);
      }
    });
  });

  view.querySelector("#bm-clear-all")?.addEventListener("click", () => {
    if (window.confirm("Deseja remover todas as passagens salvas deste navegador?")) {
      clearBookmarks();
      renderBookmarksPage(view, catalog);
    }
  });

  view.querySelectorAll("[data-bm-remove]").forEach((btn) => {
    btn.addEventListener("click", () => {
      removeBookmark(btn.dataset.bmRemove);
      renderBookmarksPage(view, catalog);
    });
  });

  view.querySelectorAll("[data-bm-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const b = items.find((item) => item.id === btn.dataset.bmCopy);
      if (!b) return;
      const citation = `“${b.pt}”\n— ${b.authorName || "Filosofia"}, ${b.workTitle} (${b.stephanus || ""}) · Klughub Codex`;
      try {
        await navigator.clipboard.writeText(citation);
        btn.textContent = "Copiado ✓";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = "Copiar citação";
          btn.classList.remove("copied");
        }, 1800);
      } catch (_) {}
    });
  });

  // Ações da seção Meus Grifos
  view.querySelector("#hl-copy-md")?.addEventListener("click", async (e) => {
    const btn = e.currentTarget;
    try {
      await navigator.clipboard.writeText(exportHighlightsMarkdown(highlights));
      const orig = btn.textContent;
      btn.textContent = "Copiado ✓";
      setTimeout(() => {
        btn.textContent = orig;
      }, 1800);
    } catch (_) {}
  });

  view.querySelector("#hl-download-md")?.addEventListener("click", () => {
    const blob = new Blob([exportHighlightsMarkdown(highlights)], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "klughub-codex-grifos.md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  view.querySelector("#hl-export-json")?.addEventListener("click", () => {
    const blob = new Blob([exportHighlightsBackupJson()], { type: "application/json;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "klughub-codex-grifos-backup.json";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  view.querySelector("#hl-import-json")?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    const statusEl = view.querySelector("#hl-import-status");
    if (!file) return;
    try {
      const txt = await file.text();
      const res = importHighlightsBackupJson(txt);
      if (!res.ok) {
        if (statusEl) {
          statusEl.hidden = false;
          statusEl.textContent = `Erro ao restaurar: ${res.error}`;
          statusEl.classList.add("is-error");
        }
        return;
      }
      renderBookmarksPage(view, catalog);
      const nextStatus = view.querySelector("#hl-import-status");
      if (nextStatus) {
        nextStatus.hidden = false;
        nextStatus.textContent = `Backup restaurado: ${res.added} ${res.added === 1 ? "novo grifo adicionado" : "novos grifos adicionados"} (${res.total} no total).`;
        nextStatus.classList.remove("is-error");
      }
    } catch (_) {
      if (statusEl) {
        statusEl.hidden = false;
        statusEl.textContent = "Não foi possível ler o arquivo JSON selecionado.";
        statusEl.classList.add("is-error");
      }
    } finally {
      e.target.value = "";
    }
  });

  view.querySelector("#hl-clear-all")?.addEventListener("click", () => {
    if (window.confirm("Deseja remover todos os grifos salvos deste navegador?")) {
      clearHighlights();
      renderBookmarksPage(view, catalog);
    }
  });

  view.querySelectorAll("[data-hl-remove]").forEach((btn) => {
    btn.addEventListener("click", () => {
      removeHighlight(btn.dataset.hlRemove);
      renderBookmarksPage(view, catalog);
    });
  });
}

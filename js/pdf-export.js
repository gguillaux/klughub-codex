// Motor Editorial de Exportação para PDF / Impressão (zero dependências externas)
// Gera uma folha limpa (#codex-print-sheet) diretamente dos dados em memória,
// evitando truncamento por paginação, vazamento de tema escuro e lixo de UI.

import { escapeHtml, formatInline } from "./markdown.js";
import { getHighlightsForCell, renderHighlightedText } from "./highlights.js";

const PRINT_SHEET_ID = "codex-print-sheet";
const PRINT_PAGE_STYLE_ID = "codex-print-page-style";
const DIALOG_ID = "pdf-export-dialog";

let dialogBound = false;
let activeCtx = null;
let previousTitle = null;
let afterPrintCleanup = null;

function stripFilenameChars(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[<>:"/\\|?*]+/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

export function buildPdfDocumentTitle(ctx, opts) {
  const author = stripFilenameChars(ctx.work?.authorName || "");
  const title = stripFilenameChars(ctx.work?.title || "Obra");
  const modeTag =
    opts.layout === "both" ? "Bilingue" : opts.layout === "pt" ? "PT-BR" : "Original";
  let scopeTag = "";
  if (opts.scope === "all") {
    scopeTag = ctx.mode === "bilingual" ? "Passagens" : "Integral";
  } else if (ctx.mode === "bilingual") {
    const sec = ctx.bilingual?.sections?.[ctx.activeSectionIdx];
    scopeTag = stripFilenameChars(sec?.stephanus || sec?.title || "Passagem");
  } else {
    const sec = ctx.source?.sections?.[ctx.activeSectionIdx];
    scopeTag = stripFilenameChars(sec?.title || `Cap ${ctx.activeSectionIdx + 1}`);
  }
  const core = [author, title].filter(Boolean).join(" - ");
  const suffix = [scopeTag, modeTag].filter(Boolean).join(" · ");
  return `${core} (${suffix}) - Klughub Codex`.slice(0, 120);
}

function getSourceStats(ctx, scope) {
  if (ctx.mode === "bilingual") {
    const sections = scope === "all" ? ctx.bilingual.sections : [ctx.bilingual.sections[ctx.activeSectionIdx]];
    const pairCount = sections.reduce((acc, s) => acc + (s?.pairs?.length || 0), 0);
    return { sections, sectionCount: sections.length, unitCount: pairCount, unitLabel: "passagens" };
  }
  const sections = scope === "all" ? ctx.source.sections : [ctx.source.sections[ctx.activeSectionIdx]];
  const paraCount = sections.reduce((acc, s) => acc + (s?.paragraphs?.length || 0), 0);
  return { sections, sectionCount: sections.length, unitCount: paraCount, unitLabel: "parágrafos" };
}

function hasFullPtTranslation(ctx) {
  if (ctx.mode === "bilingual") return true;
  return Boolean(ctx.translation && Array.isArray(ctx.translation.sections) && ctx.translation.sections.length > 0);
}

function getOrigColumnLabel(ctx) {
  if (ctx.mode === "bilingual") {
    if (ctx.origVariant === "english") {
      return "Inglês (Referência · Domínio Público)";
    }
    return ctx.bilingual.originalSourceLabel || `${ctx.origLangName || "Original"} (Original)`;
  }
  return ctx.defaultSubtitleLang || "Original (Domínio Público)";
}

function getOrigLangAttr(ctx) {
  if (ctx.mode === "bilingual") {
    return ctx.origVariant === "english" ? "en" : ctx.origLang || "grc";
  }
  return ctx.srcLang || "en";
}

function renderCellText(rawText, { workSlug, secId, idx, col, includeHighlights }) {
  const clean = String(rawText || "");
  if (!includeHighlights) return escapeHtml(clean);
  const cellHls = getHighlightsForCell(workSlug, secId, idx, col);
  if (!cellHls.length) return escapeHtml(clean);
  return renderHighlightedText(clean, cellHls);
}

function buildCoverHtml(ctx, opts, stats) {
  const work = ctx.work || {};
  const metaSrc = ctx.mode === "bilingual" ? ctx.bilingual : ctx.source;
  const origTitle = work.greekTitle || metaSrc?.titleOriginal || "";
  const license = metaSrc?.originalLicense || metaSrc?.license || "Domínio Público";
  const srcUrl = metaSrc?.originalSourceUrl || metaSrc?.sourceUrl || work.originalTextUrl || "";
  const pageUrl = `${window.location.origin}${window.location.pathname}#/obra/${work.slug}/${
    ctx.mode === "bilingual" ? "leitura" : "integral"
  }`;
  const dateStr = new Date().toLocaleDateString("pt-BR");
  const modeDesc =
    ctx.mode === "bilingual"
      ? opts.scope === "all"
        ? "Edição Bilíngue Comentada · Todas as Passagens"
        : "Edição Bilíngue Comentada · Passagem Selecionada"
      : opts.scope === "all"
      ? "Texto Integral · Obra Completa"
      : "Texto Integral · Capítulo Selecionado";
  const layoutDesc =
    opts.layout === "both" ? "Lado a lado (PT-BR + Original)" : opts.layout === "pt" ? "Somente Português (PT-BR)" : "Somente Original";

  const tocHtml =
    opts.scope === "all" && stats.sections.length > 1
      ? `<nav class="pdf-toc" aria-label="Sumário">
           <h2>Sumário</h2>
           <ol>
             ${stats.sections
               .map((s) => {
                 const ref = ctx.mode === "bilingual" && s.stephanus ? ` <span class="pdf-toc-ref">(${escapeHtml(s.stephanus)})</span>` : "";
                 const count =
                   ctx.mode === "bilingual"
                     ? `${s.pairs?.length || 0} trecho${(s.pairs?.length || 0) === 1 ? "" : "s"}`
                     : `${s.paragraphs?.length || 0} §`;
                 return `<li><span class="pdf-toc-title">${escapeHtml(s.title)}${ref}</span><span class="pdf-toc-meta">${count}</span></li>`;
               })
               .join("")}
           </ol>
         </nav>`
      : "";

  return `
    <header class="pdf-cover${opts.scope === "all" ? " pdf-cover-full" : ""}">
      <div class="pdf-cover-frame">
        <div class="pdf-cover-brand">KLUGHUB CODEX · EDIÇÃO PARA LEITURA</div>
        <div class="pdf-cover-author">${escapeHtml(work.authorName || "")}</div>
        <h1 class="pdf-cover-title">${escapeHtml(work.title || "")}</h1>
        ${origTitle ? `<div class="pdf-cover-orig-title">${escapeHtml(origTitle)}</div>` : ""}
        <div class="pdf-cover-rule"></div>
        <div class="pdf-cover-meta">
          <div><strong>Edição:</strong> ${escapeHtml(modeDesc)}</div>
          <div><strong>Layout:</strong> ${escapeHtml(layoutDesc)}</div>
          ${work.date ? `<div><strong>Data original:</strong> ${escapeHtml(work.date)}</div>` : ""}
          <div><strong>Fonte &amp; licença:</strong> ${escapeHtml(license)}</div>
          <div><strong>Exportado em:</strong> ${escapeHtml(dateStr)} · ${stats.sectionCount} seç. / ${stats.unitCount} ${stats.unitLabel}</div>
          ${srcUrl ? `<div class="pdf-cover-url"><strong>Original:</strong> ${escapeHtml(srcUrl)}</div>` : ""}
          <div class="pdf-cover-url"><strong>Codex:</strong> ${escapeHtml(pageUrl)}</div>
        </div>
      </div>
      ${tocHtml}
    </header>
  `;
}

function buildIntegralBodyHtml(ctx, opts, sections) {
  const ptSectionsById = new Map((ctx.translation?.sections || []).map((s) => [s.id, s]));
  const origLangAttr = getOrigLangAttr(ctx);
  const origLabel = getOrigColumnLabel(ctx);
  const isSingleAll = opts.scope === "all";

  return sections
    .map((sec, si) => {
      const ptSec = ptSectionsById.get(sec.id);
      const hasPt = Boolean(ptSec && ptSec.paragraphs?.length > 0);
      const useBoth = opts.layout === "both" && hasPt;
      const usePt = opts.layout === "pt" && hasPt;
      const cleanSub =
        sec.subtitle && sec.subtitle.trim().toLowerCase() !== (sec.title || "").trim().toLowerCase()
          ? sec.subtitle.trim()
          : "";

      const headHtml = `
        <div class="pdf-chapter-head">
          ${isSingleAll ? `<div class="pdf-chapter-kicker">Capítulo ${si + 1} de ${sections.length}</div>` : ""}
          <h2>${escapeHtml(sec.title)}</h2>
          ${cleanSub ? `<p class="pdf-chapter-sub">${escapeHtml(cleanSub)}</p>` : ""}
        </div>
      `;

      if (useBoth) {
        const rows = sec.paragraphs
          .map((origP, idx) => {
            const ptP = ptSec.paragraphs[idx] || "";
            const ptHtml = renderCellText(ptP, {
              workSlug: ctx.work.slug,
              secId: sec.id,
              idx,
              col: "pt",
              includeHighlights: opts.includeHighlights,
            });
            const origHtml = renderCellText(origP, {
              workSlug: ctx.work.slug,
              secId: sec.id,
              idx,
              col: "orig",
              includeHighlights: opts.includeHighlights,
            });
            return `
              <tr class="pdf-para-row">
                <td class="pdf-col-pt" lang="pt-BR">
                  <span class="pdf-para-num">${idx + 1}</span><span class="pdf-para-text">${ptHtml}</span>
                </td>
                <td class="pdf-col-orig" lang="${escapeHtml(origLangAttr)}">
                  <span class="pdf-para-text">${origHtml}</span>
                </td>
              </tr>
            `;
          })
          .join("");

        return `
          <section class="pdf-chapter${si > 0 ? " pdf-chapter-break" : ""}">
            ${headHtml}
            <table class="pdf-bilingual-table">
              <thead>
                <tr>
                  <th>Português (PT-BR · Tradução por IA)</th>
                  <th>${escapeHtml(origLabel)}</th>
                </tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </section>
        `;
      }

      const paras = usePt ? ptSec.paragraphs : sec.paragraphs;
      const colKey = usePt ? "pt" : "orig";
      const langAttr = usePt ? "pt-BR" : origLangAttr;
      const bodyHtml = paras
        .map((p, idx) => {
          const pHtml = renderCellText(p, {
            workSlug: ctx.work.slug,
            secId: sec.id,
            idx,
            col: colKey,
            includeHighlights: opts.includeHighlights,
          });
          return `
            <p class="pdf-single-para" lang="${escapeHtml(langAttr)}">
              <span class="pdf-para-num">${idx + 1}</span><span class="pdf-para-text">${pHtml}</span>
            </p>
          `;
        })
        .join("");

      return `
        <section class="pdf-chapter${si > 0 ? " pdf-chapter-break" : ""}">
          ${headHtml}
          <div class="pdf-single-flow">${bodyHtml}</div>
        </section>
      `;
    })
    .join("");
}

function buildBilingualBodyHtml(ctx, opts, sections) {
  const origLangAttr = getOrigLangAttr(ctx);
  const origLabel = getOrigColumnLabel(ctx);
  const refPrefix = ctx.refPrefix || "";

  return sections
    .map((sec, si) => {
      const pairsHtml = (sec.pairs || [])
        .map((pair, pi) => {
          const rawOrig = ctx.origVariant === "english" && pair.english ? pair.english : pair.original;
          const ptParas = String(pair.pt || "")
            .split(/\n{2,}/)
            .map((c) => c.trim())
            .filter(Boolean);
          const origParas = String(rawOrig || "")
            .split(/\n{2,}/)
            .map((c) => c.trim())
            .filter(Boolean);

          const meta = `
            <div class="pdf-pair-meta">
              <strong>${escapeHtml(pair.speaker || "Passagem")}</strong>
              <span>Trecho ${pi + 1}${pair.stephanus ? ` · ${escapeHtml(pair.stephanus)}` : ""}</span>
            </div>
          `;

          let contentHtml = "";
          if (opts.layout === "both") {
            const maxRows = Math.max(ptParas.length, origParas.length);
            const rows = Array.from({ length: maxRows }, (_, ri) => `
              <tr class="pdf-para-row">
                <td class="pdf-col-pt" lang="pt-BR">${escapeHtml(ptParas[ri] || "")}</td>
                <td class="pdf-col-orig" lang="${escapeHtml(origLangAttr)}">${escapeHtml(origParas[ri] || "")}</td>
              </tr>
            `).join("");
            contentHtml = `
              <table class="pdf-bilingual-table">
                <thead>
                  <tr>
                    <th>Português (PT-BR · Tradução por IA)</th>
                    <th>${escapeHtml(origLabel)}</th>
                  </tr>
                </thead>
                <tbody>${rows}</tbody>
              </table>
            `;
          } else if (opts.layout === "pt") {
            contentHtml = `<div class="pdf-single-flow">${ptParas
              .map((c) => `<p class="pdf-single-para" lang="pt-BR">${escapeHtml(c)}</p>`)
              .join("")}</div>`;
          } else {
            contentHtml = `<div class="pdf-single-flow">${origParas
              .map((c) => `<p class="pdf-single-para" lang="${escapeHtml(origLangAttr)}">${escapeHtml(c)}</p>`)
              .join("")}</div>`;
          }

          const noteHtml =
            opts.includeNotes && pair.note
              ? `<div class="pdf-note-box"><strong>Nota analítica:</strong> ${formatInline(pair.note)}</div>`
              : "";

          return `<article class="pdf-pair-block">${meta}${contentHtml}${noteHtml}</article>`;
        })
        .join("");

      return `
        <section class="pdf-chapter${si > 0 ? " pdf-chapter-break" : ""}">
          <div class="pdf-chapter-head">
            ${sec.stephanus ? `<div class="pdf-chapter-kicker">${escapeHtml(refPrefix + sec.stephanus)}</div>` : ""}
            <h2>${escapeHtml(sec.title)}</h2>
            ${sec.summary ? `<p class="pdf-chapter-sub">${escapeHtml(sec.summary)}</p>` : ""}
          </div>
          ${pairsHtml}
        </section>
      `;
    })
    .join("");
}

export function buildPrintSheetHtml(ctx, opts) {
  const stats = getSourceStats(ctx, opts.scope);
  const cover = opts.includeCover ? buildCoverHtml(ctx, opts, stats) : "";
  const body =
    ctx.mode === "bilingual"
      ? buildBilingualBodyHtml(ctx, opts, stats.sections)
      : buildIntegralBodyHtml(ctx, opts, stats.sections);

  const colophon = `
    <footer class="pdf-colophon">
      <div><strong>Klughub Codex</strong> · Wiki aberta de filosofia · ${escapeHtml(window.location.origin + window.location.pathname)}</div>
      <div>Traduções em PT-BR geradas com auxílio de IA para fins didáticos e acompanhadas da fonte em domínio público.</div>
    </footer>
  `;
  return `${cover}<div class="pdf-body">${body}</div>${colophon}`;
}

export function cleanupPrintSheet() {
  document.getElementById(PRINT_SHEET_ID)?.remove();
  document.getElementById(PRINT_PAGE_STYLE_ID)?.remove();
  document.body.classList.remove("codex-printing");
  if (previousTitle !== null) {
    document.title = previousTitle;
    previousTitle = null;
  }
  if (afterPrintCleanup) {
    window.removeEventListener("afterprint", afterPrintCleanup);
    afterPrintCleanup = null;
  }
}

export function mountPrintSheet(ctx, opts) {
  cleanupPrintSheet();

  const pageStyle = document.createElement("style");
  pageStyle.id = PRINT_PAGE_STYLE_ID;
  const orient = opts.orientation === "landscape" ? "landscape" : "portrait";
  const margins = orient === "landscape" ? "13mm 14mm 15mm 14mm" : "16mm 14mm 18mm 14mm";
  pageStyle.textContent = `@media print { @page { size: A4 ${orient}; margin: ${margins}; } }`;
  document.head.appendChild(pageStyle);

  const sheet = document.createElement("section");
  sheet.id = PRINT_SHEET_ID;
  sheet.className = `pdf-sheet pdf-font-${opts.fontSize || "book"} pdf-layout-${opts.layout || "both"}`;
  sheet.setAttribute("aria-hidden", "true");
  sheet.innerHTML = buildPrintSheetHtml(ctx, opts);
  document.body.appendChild(sheet);

  previousTitle = document.title;
  document.title = buildPdfDocumentTitle(ctx, opts);
  document.body.classList.add("codex-printing");

  afterPrintCleanup = () => cleanupPrintSheet();
  window.addEventListener("afterprint", afterPrintCleanup, { once: true });
  return sheet;
}

export function executePdfPrint(ctx, opts) {
  mountPrintSheet(ctx, opts);
  const dialog = document.getElementById(DIALOG_ID);
  if (dialog?.open) dialog.close("print");
  requestAnimationFrame(() => {
    window.print();
  });
}

export function printStudyArticle(work, proseEl) {
  if (!proseEl) {
    window.print();
    return;
  }
  cleanupPrintSheet();

  const pageStyle = document.createElement("style");
  pageStyle.id = PRINT_PAGE_STYLE_ID;
  pageStyle.textContent = `@media print { @page { size: A4 portrait; margin: 16mm 16mm 18mm 16mm; } }`;
  document.head.appendChild(pageStyle);

  const cloned = proseEl.cloneNode(true);
  cloned.querySelectorAll(".diagram-tabs, .btn, button").forEach((b) => b.remove());

  const author = stripFilenameChars(work?.authorName || "");
  const title = stripFilenameChars(work?.title || "Estudo");
  const dateStr = new Date().toLocaleDateString("pt-BR");
  const pageUrl = `${window.location.origin}${window.location.pathname}#/obra/${work?.slug || ""}`;

  const sheet = document.createElement("section");
  sheet.id = PRINT_SHEET_ID;
  sheet.className = "pdf-sheet pdf-font-book pdf-study-sheet";
  sheet.setAttribute("aria-hidden", "true");
  sheet.innerHTML = `
    <header class="pdf-chapter-head pdf-study-head">
      <div class="pdf-chapter-kicker">Klughub Codex · Estudo &amp; Análise · ${escapeHtml(work?.authorName || "")}</div>
      <h1>${escapeHtml(work?.title || "")}</h1>
      ${work?.greekTitle ? `<p class="pdf-chapter-sub">${escapeHtml(work.greekTitle)}${work?.date ? ` · ${escapeHtml(work.date)}` : ""}</p>` : ""}
    </header>
    <div class="pdf-study-prose"></div>
    <footer class="pdf-colophon">
      <div><strong>Klughub Codex</strong> · Wiki aberta de filosofia · Exportado em ${escapeHtml(dateStr)}</div>
      <div>${escapeHtml(pageUrl)}</div>
    </footer>
  `;
  sheet.querySelector(".pdf-study-prose").appendChild(cloned);
  document.body.appendChild(sheet);

  previousTitle = document.title;
  document.title = `${[author, title].filter(Boolean).join(" - ")} (Estudo e Analise) - Klughub Codex`.slice(0, 120);
  document.body.classList.add("codex-printing");

  afterPrintCleanup = () => cleanupPrintSheet();
  window.addEventListener("afterprint", afterPrintCleanup, { once: true });

  requestAnimationFrame(() => {
    window.print();
  });
}

function bindDialogOnce(dialog) {
  if (dialogBound) return;
  dialogBound = true;

  dialog.querySelectorAll("[data-close-dialog]").forEach((btn) => {
    btn.addEventListener("click", () => dialog.close("cancel"));
  });

  dialog.addEventListener("close", () => {
    dialog.returnValue = "";
  });

  // Fallback light-dismiss para navegadores sem suporte a <dialog closedby="any"> (ex.: Safari)
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    let pressedOutside = false;
    const isOutside = (e) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    dialog.addEventListener("pointerdown", (e) => {
      pressedOutside = isOutside(e);
    });
    dialog.addEventListener("pointerup", (e) => {
      if (pressedOutside && isOutside(e)) dialog.close("dismiss");
    });
  }
}

export function openPdfExportDialog(ctx) {
  const dialog = document.getElementById(DIALOG_ID);
  const body = document.getElementById("pdf-export-body");
  const subtitle = document.getElementById("pdf-export-subtitle");
  if (!dialog || !body) {
    // Fallback defensivo se o modal não estiver no DOM
    executePdfPrint(ctx, {
      scope: "current",
      layout: hasFullPtTranslation(ctx) ? "both" : "orig",
      orientation: "portrait",
      fontSize: "book",
      includeCover: true,
      includeNotes: true,
      includeHighlights: true,
    });
    return;
  }

  bindDialogOnce(dialog);
  cleanupPrintSheet();
  activeCtx = ctx;

  const hasPt = hasFullPtTranslation(ctx);
  const defaultLayout =
    ctx.mode === "bilingual"
      ? ctx.currentViewMode === "pt" || ctx.currentViewMode === "orig" || ctx.currentViewMode === "both"
        ? ctx.currentViewMode
        : "both"
      : !hasPt
      ? "orig"
      : ctx.currentLangMode === "pt"
      ? "pt"
      : ctx.currentLangMode === "en"
      ? "orig"
      : "both";

  const curStats = getSourceStats(ctx, "current");
  const allStats = getSourceStats(ctx, "all");
  const origName = ctx.mode === "bilingual" ? (ctx.origVariant === "english" ? "Inglês" : ctx.origLangName || "Original") : ctx.work?.languageLabel || "Original";

  const state = {
    scope: "current",
    layout: defaultLayout,
    orientation: defaultLayout === "both" ? "landscape" : "portrait",
    fontSize: "book",
    includeCover: true,
    includeNotes: true,
    includeHighlights: true,
  };

  if (subtitle) {
    subtitle.textContent = `${ctx.work?.authorName || ""} · ${ctx.work?.title || ""} (${ctx.mode === "bilingual" ? "Passagens Bilíngues" : "Texto Integral"})`;
  }

  function renderForm() {
    const chosenStats = state.scope === "all" ? allStats : curStats;
    const isHeavy = chosenStats.unitCount > 600;
    const curSecTitle =
      ctx.mode === "bilingual"
        ? ctx.bilingual.sections[ctx.activeSectionIdx]?.title || "Passagem atual"
        : ctx.source.sections[ctx.activeSectionIdx]?.title || "Capítulo atual";

    body.innerHTML = `
      <form class="pdf-export-form" id="pdf-export-form">
        <fieldset class="pdf-opt-group">
          <legend>Escopo da exportação</legend>
          <div class="pdf-radio-grid pdf-radio-2">
            <label class="pdf-radio-card${state.scope === "current" ? " active" : ""}">
              <input type="radio" name="pdf-scope" value="current" ${state.scope === "current" ? "checked" : ""} />
              <span class="pdf-radio-title">${ctx.mode === "bilingual" ? "Passagem atual" : "Capítulo atual"}</span>
              <span class="pdf-radio-desc">${escapeHtml(curSecTitle)} · ${curStats.unitCount} ${curStats.unitLabel} (sem truncar)</span>
            </label>
            <label class="pdf-radio-card${state.scope === "all" ? " active" : ""}">
              <input type="radio" name="pdf-scope" value="all" ${state.scope === "all" ? "checked" : ""} />
              <span class="pdf-radio-title">${ctx.mode === "bilingual" ? "Todas as passagens" : "Obra inteira"}</span>
              <span class="pdf-radio-desc">${allStats.sectionCount} seç. · ${allStats.unitCount} ${allStats.unitLabel}${state.scope === "all" ? " + sumário" : ""}</span>
            </label>
          </div>
        </fieldset>

        <fieldset class="pdf-opt-group">
          <legend>Idioma &amp; layout</legend>
          <div class="pdf-radio-grid pdf-radio-3">
            <label class="pdf-radio-card${state.layout === "both" ? " active" : ""}${!hasPt ? " disabled" : ""}">
              <input type="radio" name="pdf-layout" value="both" ${state.layout === "both" ? "checked" : ""} ${!hasPt ? "disabled" : ""} />
              <span class="pdf-radio-title">Lado a lado</span>
              <span class="pdf-radio-desc">PT-BR + ${escapeHtml(origName)}</span>
            </label>
            <label class="pdf-radio-card${state.layout === "pt" ? " active" : ""}${!hasPt ? " disabled" : ""}">
              <input type="radio" name="pdf-layout" value="pt" ${state.layout === "pt" ? "checked" : ""} ${!hasPt ? "disabled" : ""} />
              <span class="pdf-radio-title">Só Português</span>
              <span class="pdf-radio-desc">Leitura corrida PT-BR</span>
            </label>
            <label class="pdf-radio-card${state.layout === "orig" ? " active" : ""}">
              <input type="radio" name="pdf-layout" value="orig" ${state.layout === "orig" ? "checked" : ""} />
              <span class="pdf-radio-title">Só Original</span>
              <span class="pdf-radio-desc">${escapeHtml(origName)}</span>
            </label>
          </div>
        </fieldset>

        <div class="pdf-row-2col">
          <fieldset class="pdf-opt-group">
            <legend>Orientação (A4)</legend>
            <div class="pdf-seg">
              <button type="button" class="pdf-seg-btn${state.orientation === "portrait" ? " active" : ""}" data-orient="portrait">Retrato</button>
              <button type="button" class="pdf-seg-btn${state.orientation === "landscape" ? " active" : ""}" data-orient="landscape">Paisagem</button>
            </div>
          </fieldset>

          <fieldset class="pdf-opt-group">
            <legend>Tamanho da fonte</legend>
            <div class="pdf-seg">
              <button type="button" class="pdf-seg-btn${state.fontSize === "compact" ? " active" : ""}" data-fsize="compact">Compacto</button>
              <button type="button" class="pdf-seg-btn${state.fontSize === "book" ? " active" : ""}" data-fsize="book">Livro</button>
              <button type="button" class="pdf-seg-btn${state.fontSize === "large" ? " active" : ""}" data-fsize="large">Grande</button>
            </div>
          </fieldset>
        </div>

        <fieldset class="pdf-opt-group">
          <legend>Opções editoriais</legend>
          <div class="pdf-check-list">
            <label class="pdf-check">
              <input type="checkbox" name="pdf-cover" ${state.includeCover ? "checked" : ""} />
              <span>Incluir folha de rosto editorial (e sumário quando for a obra inteira)</span>
            </label>
            ${
              ctx.mode === "bilingual"
                ? `<label class="pdf-check">
                     <input type="checkbox" name="pdf-notes" ${state.includeNotes ? "checked" : ""} />
                     <span>Expandir e imprimir todas as notas analíticas</span>
                   </label>`
                : `<label class="pdf-check">
                     <input type="checkbox" name="pdf-highlights" ${state.includeHighlights ? "checked" : ""} />
                     <span>Manter meus grifos coloridos salvos</span>
                   </label>`
            }
          </div>
        </fieldset>

        <div class="pdf-preview-summary${isHeavy ? " is-warn" : ""}">
          <span><strong>Arquivo sugerido:</strong> ${escapeHtml(buildPdfDocumentTitle(ctx, state))}.pdf</span>
          ${
            isHeavy
              ? `<span class="pdf-warn-note">Obra longa (${chosenStats.unitCount} parágrafos): o navegador pode levar alguns segundos para paginar o PDF.</span>`
              : `<span>Dica: no diálogo do navegador, escolha <strong>Salvar como PDF</strong> e desmarque “Cabeçalhos e rodapés” para um acabamento de livro.</span>`
          }
        </div>

        <div class="pdf-dialog-actions">
          <button type="button" class="btn btn-ghost btn-sm" data-pdf-cancel>Cancelar</button>
          <button type="submit" class="btn btn-primary" autofocus>Gerar PDF / Imprimir</button>
        </div>
      </form>
    `;

    body.querySelectorAll('input[name="pdf-scope"]').forEach((el) => {
      el.addEventListener("change", () => {
        state.scope = el.value;
        renderForm();
      });
    });
    body.querySelectorAll('input[name="pdf-layout"]').forEach((el) => {
      el.addEventListener("change", () => {
        state.layout = el.value;
        if (el.value === "both") state.orientation = "landscape";
        else state.orientation = "portrait";
        renderForm();
      });
    });
    body.querySelectorAll("[data-orient]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.orientation = btn.dataset.orient;
        renderForm();
      });
    });
    body.querySelectorAll("[data-fsize]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.fontSize = btn.dataset.fsize;
        renderForm();
      });
    });
    body.querySelector('input[name="pdf-cover"]')?.addEventListener("change", (e) => {
      state.includeCover = e.target.checked;
    });
    body.querySelector('input[name="pdf-notes"]')?.addEventListener("change", (e) => {
      state.includeNotes = e.target.checked;
    });
    body.querySelector('input[name="pdf-highlights"]')?.addEventListener("change", (e) => {
      state.includeHighlights = e.target.checked;
    });
    body.querySelector("[data-pdf-cancel]")?.addEventListener("click", () => {
      dialog.close("cancel");
    });
    body.querySelector("#pdf-export-form")?.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!activeCtx) return;
      executePdfPrint(activeCtx, { ...state });
    });
  }

  renderForm();
  if (!dialog.open) dialog.showModal();
}

// Leitor de Texto Integral (com paginação incremental e modo Lado a Lado)

import { escapeHtml } from "./markdown.js";
import { buildSharePayload, openShareDialog, applySharedQuoteHighlight } from "./share.js";
import { openPdfExportDialog } from "./pdf-export.js";
import { getHighlightsForCell, renderHighlightedText } from "./highlights.js";
import { computeSectionWeights, getReadingProgress } from "./reading-progress.js";
import {
  buildTranslationIssueUrl,
  formatSectionOptionLabel,
  buildReadingHudHtml,
  attachReadingTracker,
  fetchJson,
  getSavedSection,
  saveSection,
  getFontScale,
  setFontScale,
  buildFontFamilyControlsHtml,
  bindFontFamilyControls,
  highlightQuery,
  renderRetryBox,
  syncDeepLink,
} from "./reading-hud.js";

const sourceCache = new Map();
const translationCache = new Map();

export async function renderFullTextReader(container, work, initialSectionId = null, shareTarget = null) {
  container.innerHTML = `<div class="state-box">Carregando texto integral em domínio público de <strong>${escapeHtml(work.title)}</strong>…</div>`;

  let source;
  let fullTranslation = null;
  try {
    if (!sourceCache.has(work.slug)) {
      sourceCache.set(work.slug, await fetchJson(work.sourcePath));
    }
    source = sourceCache.get(work.slug);

    if (work.hasFullTranslation === true) {
      if (!translationCache.has(work.slug)) {
        try {
          const tp = work.translationPath || `./data/translations/${work.slug}.json`;
          translationCache.set(work.slug, await fetchJson(tp));
        } catch (_) {
          translationCache.set(work.slug, null);
        }
      }
      fullTranslation = translationCache.get(work.slug);
    }
  } catch (err) {
    renderRetryBox(
      container,
      "Não foi possível carregar o texto integral",
      err.message || "Falha de rede.",
      () => renderFullTextReader(container, work, initialSectionId)
    );
    return null;
  }

  const progressKey = `klughub-codex-progress:${work.slug}:source`;
  const weights = computeSectionWeights(source.sections, "integral");
  const initialProg = getReadingProgress(work.slug, "integral");
  let activeSectionIdx = getSavedSection(progressKey, source.sections.length);
  if (initialSectionId) {
    const foundIdx = source.sections.findIndex((s) => s.id === initialSectionId);
    if (foundIdx >= 0) activeSectionIdx = foundIdx;
  }
  const resumeItemHint =
    initialProg && !initialProg.isLegacy && initialProg.sectionIdx === activeSectionIdx && initialProg.itemIdx > 0
      ? { itemIdx: initialProg.itemIdx, pct: initialProg.percent, itemCount: initialProg.itemCount }
      : null;
  let resumeShown = false;
  let langMode = fullTranslation ? "both" : "en";
  let searchQuery = "";
  const ptSectionsById = new Map((fullTranslation?.sections || []).map((s) => [s.id, s]));
  const selectId = `source-sec-${work.slug}`;
  const searchId = `source-search-${work.slug}`;

  const srcLang = source.language || "en";
  const isGreekSource = srcLang === "grc";
  const isLatinSource = srcLang === "la";
  const isGermanSource = srcLang === "de";
  const isFrenchSource = srcLang === "fr";
  const isItalianSource = srcLang === "it";
  const isDanishSource = srcLang === "da";
  const defaultLangLabel = isGreekSource
    ? "GRC (Original)"
    : isLatinSource
    ? "LA (Original)"
    : isGermanSource
    ? "DE (Original)"
    : isFrenchSource
    ? "FR (Original)"
    : isItalianSource
    ? "IT (Original)"
    : isDanishSource
    ? "DA (Original)"
    : "EN (Original)";
  const origLangLabelFull = isGreekSource
    ? "Grego Antigo"
    : isLatinSource
    ? "Latim"
    : isGermanSource
    ? "Alemão"
    : isFrenchSource
    ? "Francês"
    : isItalianSource
    ? "Italiano"
    : isDanishSource
    ? "Dinamarquês"
    : "Inglês";
  const origHintPhrase = isGreekSource
    ? "em grego antigo (Burnet / Perseus)"
    : isLatinSource
    ? "em latim original (Wikisource LA)"
    : isGermanSource
    ? "em alemão original"
    : isFrenchSource
    ? "em francês original"
    : isItalianSource
    ? "em italiano original (Wikisource IT)"
    : isDanishSource
    ? "em dinamarquês original (domínio público)"
    : "em inglês original (domínio público)";
  const defaultSubtitleLang = isGreekSource
    ? `Original em Grego Antigo (${source.translator || "John Burnet / Perseus"} · ${source.license})`
    : isLatinSource
    ? `Original em Latim (${source.license})`
    : isGermanSource
    ? `Original em Alemão (${source.license})`
    : isFrenchSource
    ? `Original em Francês (${source.license})`
    : isItalianSource
    ? `Original em Italiano (${source.license})`
    : isDanishSource
    ? `Original em Dinamarquês (${source.license})`
    : `Original em Inglês (${source.translator} · ${source.license})`;

  const metaLinks = [
    source.sourceUrl && source.sourceUrl !== source.gutenbergUrl
      ? `<a href="${escapeHtml(source.sourceUrl)}" target="_blank" rel="noopener noreferrer">Fonte original (${escapeHtml(origLangLabelFull)}) ↗</a>`
      : "",
    source.gutenbergUrl
      ? `<a href="${escapeHtml(source.gutenbergUrl)}" target="_blank" rel="noopener noreferrer">Project Gutenberg${source.gutenbergId ? ` #${source.gutenbergId}` : ""} ↗</a>`
      : "",
    source.greekSourceUrl
      ? `<a href="${escapeHtml(source.greekSourceUrl)}" target="_blank" rel="noopener noreferrer">Original em Grego (GitHub) ↗</a>`
      : "",
    source.englishRefUrl && source.englishRefUrl !== source.gutenbergUrl
      ? `<a href="${escapeHtml(source.englishRefUrl)}" target="_blank" rel="noopener noreferrer">Ref. em Inglês (Gutenberg) ↗</a>`
      : "",
  ].filter(Boolean).join("");

  container.innerHTML = `
    <div class="source-meta-bar">
      <div>
        <strong>${escapeHtml(source.titleOriginal)}</strong> ·
        ${source.wordCount.toLocaleString("pt-BR")} palavras ·
        ${source.sectionCount} ${work.slug === "a-republica" ? "partes" : "seções"} ·
        ${escapeHtml(source.translator)} (${escapeHtml(source.license)})
      </div>
      <div class="source-meta-links">${metaLinks}</div>
    </div>

    ${
      fullTranslation
        ? `<div class="bilingual-banner"><div><strong>Livro inteiro traduzido por IA (PT-BR) + Original em ${escapeHtml(origLangLabelFull)}!</strong> Leia lado a lado ou alterne entre idiomas abaixo (${source.sectionCount} capítulos, alinhados parágrafo a parágrafo).</div></div>`
        : `<div class="bilingual-banner" style="background: var(--callout-nota-bg); border-color: color-mix(in srgb, var(--teal) 32%, transparent);">
            <div>
              <strong style="color: var(--teal);">Quer traduzir a obra inteira para PT-BR com IA?</strong>
              O texto integral abaixo está no domínio público ${escapeHtml(origHintPhrase)}. Para gerar sua tradução completa localmente via Gemini, rode:
              <code>python3 scripts/translate_gemini.py ${escapeHtml(work.slug)}</code>
            </div>
          </div>`
    }

    <div class="reader-toolbar">
      <div class="toolbar-group">
        <label for="${escapeHtml(selectId)}" class="sr-only">Selecionar seção ou livro</label>
        <select id="${escapeHtml(selectId)}" class="reader-select">
          ${source.sections
            .map((s, i) => `<option value="${i}"${i === activeSectionIdx ? " selected" : ""}>${escapeHtml(formatSectionOptionLabel(s))}</option>`)
            .join("")}
        </select>

        ${
          fullTranslation
            ? `<div class="segmented" role="group" aria-label="Idioma">
                <button type="button" data-lang="both" aria-pressed="true">Lado a Lado</button>
                <button type="button" data-lang="pt" aria-pressed="false">PT-BR (IA)</button>
                <button type="button" data-lang="en" aria-pressed="false">${escapeHtml(defaultLangLabel)}</button>
              </div>`
            : ""
        }
      </div>

      <div class="toolbar-group">
        <input
          type="search"
          id="${escapeHtml(searchId)}"
          class="reader-input"
          placeholder="Buscar dentro desta obra…"
        />
        ${buildFontFamilyControlsHtml()}
        <div class="segmented" role="group" aria-label="Tamanho da fonte">
          <button type="button" data-font="down" title="Diminuir fonte">A-</button>
          <button type="button" data-font="reset" title="Fonte padrão">A</button>
          <button type="button" data-font="up" title="Aumentar fonte">A+</button>
        </div>
      </div>
    </div>

    ${buildReadingHudHtml("integral", source.sections.length)}

    <div data-role="source-stage"></div>
  `;

  bindFontFamilyControls(container);

  const select = container.querySelector(`#${selectId}`);
  const searchInput = container.querySelector(`#${searchId}`);
  const stage = container.querySelector('[data-role="source-stage"]');

  const tracker = attachReadingTracker({
    container,
    stage,
    select,
    work,
    mode: "integral",
    sections: source.sections,
    weights,
    onJumpSection(idx) {
      activeSectionIdx = idx;
      select.value = String(idx);
      searchQuery = "";
      searchInput.value = "";
      paint();
      container.scrollIntoView({ behavior: "smooth", block: "start" });
    },
  });

  let pendingShareTarget =
    shareTarget && (shareTarget.quote || (typeof shareTarget.paraIdx === "number" && shareTarget.paraIdx >= 0))
      ? shareTarget
      : null;

  function paint() {
    const q = searchQuery.trim();
    if (q.length >= 2) {
      tracker.disconnect();
      const qLower = q.toLowerCase();
      const hits = [];
      for (let si = 0; si < source.sections.length; si++) {
        const sec = source.sections[si];
        const ptSec = ptSectionsById.get(sec.id);
        const origParas = sec.paragraphs;
        const ptParas = ptSec?.paragraphs || [];
        const maxLen = Math.max(origParas.length, ptParas.length);
        for (let pi = 0; pi < maxLen; pi++) {
          const origP = origParas[pi] || "";
          const ptP = ptParas[pi] || "";
          const matchOrig = (langMode === "en" || langMode === "both") && origP.toLowerCase().includes(qLower);
          const matchPt = (langMode === "pt" || langMode === "both") && ptP.toLowerCase().includes(qLower);
          if (matchOrig || matchPt) {
            hits.push({
              si,
              secTitle: sec.title,
              pi,
              text: matchPt ? ptP : origP,
              origText: matchOrig && matchPt ? origP : "",
            });
            if (hits.length >= 40) break;
          }
        }
        if (hits.length >= 40) break;
      }

      stage.innerHTML = `
        <div class="source-reader">
          <h2>Resultados da busca: "${escapeHtml(q)}"</h2>
          <p class="source-subtitle">${hits.length === 40 ? "Mostrando os primeiros 40 trechos encontrados" : `${hits.length} trecho(s) encontrado(s)`} nesta obra.</p>
          ${
            hits.length === 0
              ? `<p style="color: var(--text-muted);">Nenhuma ocorrência encontrada para "${escapeHtml(q)}".</p>`
              : hits
                  .map(
                    (h) => `
                      <div class="source-para" style="padding: 0.7rem 0; border-bottom: 1px solid var(--border); flex-direction: column; gap: 0.3rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center; font-family:var(--font-mono); font-size:0.72rem; color:var(--text-muted);">
                          <span>${escapeHtml(h.secTitle)} · §${h.pi + 1}</span>
                          <button type="button" class="btn btn-ghost btn-sm" data-jump-sec="${h.si}">Abrir seção →</button>
                        </div>
                        <div>${highlightQuery(h.text, q)}</div>
                        ${h.origText ? `<div style="font-size:0.86rem; color:var(--text-muted); margin-top:0.25rem;">${highlightQuery(h.origText, q)}</div>` : ""}
                      </div>
                    `
                  )
                  .join("")
          }
        </div>
      `;

      stage.querySelectorAll("[data-jump-sec]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeSectionIdx = Number(btn.dataset.jumpSec);
          select.value = String(activeSectionIdx);
          searchQuery = "";
          searchInput.value = "";
          paint();
        });
      });
      return;
    }

    saveSection(progressKey, activeSectionIdx);
    const sec = source.sections[activeSectionIdx];
    syncDeepLink(work.slug, "integral", sec.id, Boolean(pendingShareTarget));
    const ptSec = ptSectionsById.get(sec.id);
    const hasPt = Boolean(ptSec && ptSec.paragraphs.length > 0);
    const useBoth = langMode === "both" && hasPt;
    const usePt = langMode === "pt" && hasPt;
    const paragraphs = usePt ? ptSec.paragraphs : sec.paragraphs;

    const showResume = !pendingShareTarget && !resumeShown && resumeItemHint && activeSectionIdx === initialProg?.sectionIdx && resumeItemHint.itemIdx < sec.paragraphs.length;
    if (showResume) resumeShown = true;

    const totalParas = useBoth ? sec.paragraphs.length : paragraphs.length;
    const PAGINATE_THRESHOLD = 120;
    const PAGE_STEP = 100;
    let visibleLimit = totalParas > PAGINATE_THRESHOLD ? PAGE_STEP : totalParas;
    if (pendingShareTarget && Number.isInteger(pendingShareTarget.itemIdx)) {
      visibleLimit = Math.min(totalParas, Math.max(visibleLimit, pendingShareTarget.itemIdx + 40));
    }

    function renderParaChunk(fromIdx, toIdx) {
      if (useBoth) {
        return sec.paragraphs
          .slice(fromIdx, toIdx)
          .map((origP, offset) => {
            const idx = fromIdx + offset;
            const ptText = ptSec.paragraphs[idx] || "";
            const ptHtml = renderHighlightedText(ptText, getHighlightsForCell(work.slug, sec.id, idx, "pt"));
            const origHtml = renderHighlightedText(origP, getHighlightsForCell(work.slug, sec.id, idx, "orig"));
            return `
              <div class="source-para-bilingual" data-item-idx="${idx}">
                <div class="source-bilingual-pt" lang="pt-BR">
                  <span class="source-para-num">${idx + 1}</span>
                  <div data-hl-col="pt">${ptHtml}</div>
                </div>
                <div class="source-bilingual-orig" lang="${escapeHtml(srcLang)}">
                  <div data-hl-col="orig">${origHtml}</div>
                </div>
              </div>
            `;
          })
          .join("");
      }
      const singleCol = usePt ? "pt" : "orig";
      return paragraphs
        .slice(fromIdx, toIdx)
        .map((p, offset) => {
          const idx = fromIdx + offset;
          const pHtml = renderHighlightedText(p, getHighlightsForCell(work.slug, sec.id, idx, singleCol));
          return `
            <div class="source-para" data-item-idx="${idx}">
              <span class="source-para-num">${idx + 1}</span>
              <div data-hl-col="${singleCol}">${pHtml}</div>
            </div>
          `;
        })
        .join("");
    }

    stage.innerHTML = `
      ${
        showResume
          ? `<div class="resume-pill-bar" role="status">
              <span><strong>Retomar de onde parou:</strong> §${resumeItemHint.itemIdx + 1} de ${sec.paragraphs.length} (${resumeItemHint.pct}% do livro)</span>
              <div class="resume-pill-actions">
                <button type="button" class="btn btn-primary btn-sm" data-resume-jump="${resumeItemHint.itemIdx}">Ir para §${resumeItemHint.itemIdx + 1} ↓</button>
                <button type="button" class="btn btn-ghost btn-sm" data-resume-dismiss>Fechar</button>
              </div>
            </div>`
          : ""
      }
      <article class="source-reader${useBoth ? " source-reader-bilingual" : ""}" data-hl-work="${escapeHtml(work.slug)}" data-hl-sec="${escapeHtml(sec.id)}" lang="${usePt ? "pt-BR" : escapeHtml(srcLang)}">
        <div class="section-head-row" style="margin-bottom:0.35rem;">
          <h2 style="margin:0;">${escapeHtml(sec.title)}</h2>
          <div style="display:inline-flex; gap:0.4rem; flex-wrap:wrap;">
            <button type="button" class="copy-link-btn" data-copy-integral-link title="Copiar link direto para este capítulo">
              Copiar link
            </button>
            <button type="button" class="share-inline-btn" data-share-integral-chapter title="Compartilhar este capítulo">
              Compartilhar
            </button>
            <button type="button" class="print-btn" data-print-chapter title="Imprimir ou salvar este capítulo em PDF">
              Imprimir / PDF
            </button>
            ${
              hasPt
                ? `<a href="${escapeHtml(buildTranslationIssueUrl({ work, modeLabel: "Texto Integral Bilíngue", sectionTitle: sec.title, sectionId: sec.id, refLabel: sec.subtitle || "", excerpt: ptSec.paragraphs[0] || "" }))}" target="_blank" rel="noopener noreferrer" class="suggest-fix-btn" title="Sugerir melhoria na tradução deste capítulo via GitHub Issue">
                    Corrigir tradução ↗
                  </a>`
                : ""
            }
          </div>
        </div>
        <div class="source-subtitle">
          ${(() => {
            const cleanSub =
              sec.subtitle && sec.subtitle.trim().toLowerCase() !== (sec.title || "").trim().toLowerCase()
                ? sec.subtitle.trim()
                : "";
            const modeLabel = useBoth
              ? "Texto Integral Bilíngue (PT-BR IA + Original)"
              : usePt
              ? "Tradução Integral por IA (PT-BR)"
              : defaultSubtitleLang;
            return `${cleanSub ? `${escapeHtml(cleanSub)} · ` : ""}${escapeHtml(modeLabel)}`;
          })()}
        </div>

        ${
          useBoth
            ? `<div class="source-bilingual-head">
                <span>Português (Tradução Integral por IA · Klughub Codex)</span>
                <span>${escapeHtml(defaultSubtitleLang)}</span>
              </div>`
            : ""
        }
        <div data-role="source-para-list">${renderParaChunk(0, visibleLimit)}</div>
        ${
          visibleLimit < totalParas
            ? `<div class="load-more-bar" data-role="load-more-bar" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:0.6rem;padding:1.2rem 0 0.4rem;">
                <button type="button" class="btn btn-primary btn-sm" data-load-more>
                  Carregar mais parágrafos (mostrando ${visibleLimit} de ${totalParas})
                </button>
                <button type="button" class="btn btn-secondary btn-sm" data-load-all>
                  Mostrar capítulo inteiro (${totalParas} §)
                </button>
              </div>`
            : ""
        }
      </article>

      <div class="source-nav">
        <button type="button" class="btn btn-secondary" data-nav="prev" ${activeSectionIdx === 0 ? "disabled" : ""}>← Capítulo anterior</button>
        <button type="button" class="btn btn-ghost btn-complete-toggle" data-toggle-complete aria-pressed="false">Marcar como lido</button>
        <button type="button" class="btn btn-primary" data-nav="next" ${activeSectionIdx >= source.sections.length - 1 ? "disabled" : ""}>Próximo capítulo →</button>
      </div>
    `;

    stage.querySelector("[data-copy-integral-link]")?.addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const url = `${window.location.origin}${window.location.pathname}#/obra/${work.slug}/integral/${encodeURIComponent(sec.id)}`;
      try {
        await navigator.clipboard.writeText(url);
        btn.textContent = "Link copiado ✓";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = "Copiar link";
          btn.classList.remove("copied");
        }, 1800);
      } catch (_) {}
    });

    stage.querySelector("[data-print-chapter]")?.addEventListener("click", () => {
      openPdfExportDialog({
        mode: "integral",
        work,
        source,
        translation: fullTranslation,
        activeSectionIdx,
        currentLangMode: langMode,
        defaultSubtitleLang,
        srcLang,
      });
    });

    stage.querySelector("[data-share-integral-chapter]")?.addEventListener("click", () => {
      const payload = buildSharePayload({
        quote: "",
        author: work.authorName || "Filosofia",
        workTitle: work.title,
        sectionTitle: sec.title,
        baseHash: `#/obra/${work.slug}/integral/${encodeURIComponent(sec.id)}`,
      });
      openShareDialog(payload);
    });

    stage.querySelector('[data-nav="prev"]')?.addEventListener("click", () => {
      if (activeSectionIdx > 0) {
        activeSectionIdx--;
        select.value = String(activeSectionIdx);
        paint();
        container.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
    stage.querySelector('[data-nav="next"]')?.addEventListener("click", () => {
      if (activeSectionIdx < source.sections.length - 1) {
        tracker.completeCurrentOnAdvance();
        activeSectionIdx++;
        select.value = String(activeSectionIdx);
        paint();
        container.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });

    const paraListEl = stage.querySelector('[data-role="source-para-list"]');
    const loadMoreBar = stage.querySelector('[data-role="load-more-bar"]');
    function expandVisibleTo(nextLimit) {
      const clamped = Math.min(totalParas, Math.max(visibleLimit, nextLimit));
      if (clamped <= visibleLimit || !paraListEl) return;
      paraListEl.insertAdjacentHTML("beforeend", renderParaChunk(visibleLimit, clamped));
      visibleLimit = clamped;
      if (loadMoreBar) {
        if (visibleLimit >= totalParas) {
          loadMoreBar.remove();
        } else {
          const btnMore = loadMoreBar.querySelector("[data-load-more]");
          if (btnMore) btnMore.textContent = `Carregar mais parágrafos (mostrando ${visibleLimit} de ${totalParas})`;
        }
      }
      tracker.bindSection(
        activeSectionIdx,
        totalParas,
        useBoth ? ".source-para-bilingual" : ".source-para",
        0
      );
    }

    loadMoreBar?.querySelector("[data-load-more]")?.addEventListener("click", () => {
      expandVisibleTo(visibleLimit + PAGE_STEP);
    });
    loadMoreBar?.querySelector("[data-load-all]")?.addEventListener("click", () => {
      expandVisibleTo(totalParas);
    });

    tracker.bindSection(
      activeSectionIdx,
      totalParas,
      useBoth ? ".source-para-bilingual" : ".source-para",
      0
    );

    if (showResume && resumeItemHint && resumeItemHint.itemIdx >= visibleLimit) {
      stage.querySelector("[data-resume-jump]")?.addEventListener(
        "click",
        () => {
          expandVisibleTo(resumeItemHint.itemIdx + 40);
          const el = stage.querySelector(`${useBoth ? ".source-para-bilingual" : ".source-para"}[data-item-idx="${resumeItemHint.itemIdx}"]`);
          if (el) {
            el.scrollIntoView({ behavior: "smooth", block: "center" });
            el.classList.add("resume-highlight");
            setTimeout(() => el.classList.remove("resume-highlight"), 2200);
          }
        },
        { capture: true }
      );
    }
    if (pendingShareTarget) {
      const target = pendingShareTarget;
      pendingShareTarget = null;
      applySharedQuoteHighlight(stage, target);
    }
  }

  select.addEventListener("change", () => {
    activeSectionIdx = Number(select.value);
    searchQuery = "";
    searchInput.value = "";
    paint();
  });

  let debounce;
  searchInput.addEventListener("input", () => {
    clearTimeout(debounce);
    debounce = setTimeout(() => {
      searchQuery = searchInput.value;
      paint();
    }, 180);
  });

  container.querySelectorAll("[data-lang]").forEach((btn) => {
    btn.addEventListener("click", () => {
      langMode = btn.dataset.lang;
      container.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      paint();
    });
  });

  container.querySelectorAll("[data-font]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const act = btn.dataset.font;
      if (act === "down") setFontScale(getFontScale() - 0.08);
      else if (act === "up") setFontScale(getFontScale() + 0.08);
      else setFontScale(1);
    });
  });

  paint();

  // Repinta apenas o parágrafo alterado quando um grifo é criado, editado ou removido
  const onHighlightsChanged = (e) => {
    if (!container.isConnected) {
      window.removeEventListener("codex:highlights-changed", onHighlightsChanged);
      return;
    }
    const d = e.detail || {};
    const curSec = source.sections[activeSectionIdx];
    if (!curSec) return;
    if (d.action === "clear" || d.action === "import") {
      stage.querySelectorAll("[data-item-idx] [data-hl-col]").forEach((el) => {
        const idx = Number(el.closest("[data-item-idx]")?.dataset.itemIdx);
        const col = el.dataset.hlCol;
        const ptSec = ptSectionsById.get(curSec.id);
        const raw = col === "pt" ? ptSec?.paragraphs[idx] || "" : curSec.paragraphs[idx] || "";
        el.innerHTML = renderHighlightedText(raw, getHighlightsForCell(work.slug, curSec.id, idx, col));
      });
      return;
    }
    if (d.workSlug !== work.slug || d.sectionId !== curSec.id) return;
    if (!Number.isInteger(d.paraIdx) || !d.column) return;
    const cell = stage.querySelector(`[data-item-idx="${d.paraIdx}"] [data-hl-col="${d.column}"]`);
    if (!cell) return;
    const ptSec = ptSectionsById.get(curSec.id);
    const raw = d.column === "pt" ? ptSec?.paragraphs[d.paraIdx] || "" : curSec.paragraphs[d.paraIdx] || "";
    cell.innerHTML = renderHighlightedText(raw, getHighlightsForCell(work.slug, curSec.id, d.paraIdx, d.column));
  };
  window.addEventListener("codex:highlights-changed", onHighlightsChanged);

  return {
    prevSection() {
      if (activeSectionIdx > 0) {
        activeSectionIdx--;
        select.value = String(activeSectionIdx);
        searchQuery = "";
        searchInput.value = "";
        paint();
        container.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    },
    nextSection() {
      if (activeSectionIdx < source.sections.length - 1) {
        activeSectionIdx++;
        select.value = String(activeSectionIdx);
        searchQuery = "";
        searchInput.value = "";
        paint();
        container.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    },
    getShareContext() {
      const sec = source.sections[activeSectionIdx];
      return {
        workSlug: work.slug,
        workTitle: work.title,
        authorName: work.authorName || "",
        sectionId: sec?.id || "",
        sectionTitle: sec?.title || "",
        baseHash: sec ? `#/obra/${work.slug}/integral/${encodeURIComponent(sec.id)}` : `#/obra/${work.slug}/integral`,
      };
    },
    destroy() {
      window.removeEventListener("codex:highlights-changed", onHighlightsChanged);
    },
  };
}

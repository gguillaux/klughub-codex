// Leitor Bilíngue Canônico (IA PT-BR + Original Domínio Público)

import { escapeHtml, formatInline } from "./markdown.js";
import { makeBookmarkId, isBookmarked, toggleBookmark } from "./bookmarks.js";
import { buildSharePayload, openShareDialog, applySharedQuoteHighlight } from "./share.js";
import { openPdfExportDialog } from "./pdf-export.js";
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
  formatParagraphsHtml,
  renderRetryBox,
  syncDeepLink,
} from "./reading-hud.js";

const bilingualCache = new Map();

export async function renderBilingualReader(container, work, initialSectionId = null, shareTarget = null) {
  container.innerHTML = `<div class="state-box">Carregando edição bilíngue comentada de <strong>${escapeHtml(work.title)}</strong>…</div>`;

  let data;
  try {
    if (!bilingualCache.has(work.slug)) {
      bilingualCache.set(work.slug, await fetchJson(work.bilingualPath));
    }
    data = bilingualCache.get(work.slug);
  } catch (err) {
    renderRetryBox(
      container,
      "Não foi possível carregar a edição bilíngue",
      err.message || "Falha de rede.",
      () => renderBilingualReader(container, work, initialSectionId)
    );
    return null;
  }

  const progressKey = `klughub-codex-progress:${work.slug}:bilingual`;
  const origLang = data.originalLang || "grc";
  const origLangName = data.originalLangName || "Original";
  const hasEnglishRef = data.sections.some((s) => s.pairs.some((p) => Boolean(p.english)));
  const weights = computeSectionWeights(data.sections, "bilingual");
  const initialProg = getReadingProgress(work.slug, "bilingual");
  let viewMode = "both"; // "both" | "pt" | "orig"
  let origVariant = "original"; // "original" (Grego Antigo padrão) | "english" (referência opcional)
  let activeSectionIdx = getSavedSection(progressKey, data.sections.length);
  if (initialSectionId) {
    const foundIdx = data.sections.findIndex((s) => s.id === initialSectionId);
    if (foundIdx >= 0) activeSectionIdx = foundIdx;
  }
  const resumeItemHint =
    initialProg && !initialProg.isLegacy && initialProg.sectionIdx === activeSectionIdx && initialProg.itemIdx > 0
      ? { itemIdx: initialProg.itemIdx, pct: initialProg.percent, itemCount: initialProg.itemCount }
      : null;
  let resumeShown = false;
  const selectId = `bilingual-sec-${work.slug}`;

  const hasStephanus = Boolean(work.stephanusRange);
  const refPrefix = hasStephanus ? "Stephanus " : "";

  const sourceLinksHtml = [
    data.perseusUrl
      ? `<a href="${escapeHtml(data.perseusUrl)}" target="_blank" rel="noopener noreferrer">Perseus Digital Library ↗</a>`
      : "",
    data.originalSourceUrl
      ? `<a href="${escapeHtml(data.originalSourceUrl)}" target="_blank" rel="noopener noreferrer">${data.perseusUrl ? `XML ${escapeHtml(origLangName)} (GitHub)` : `Fonte original (${escapeHtml(origLangName)})`} ↗</a>`
      : "",
  ]
    .filter(Boolean)
    .join(" · ");

  container.innerHTML = `
    <div class="bilingual-banner">
      <div>
        <strong>Edição Bilíngue Comentada (Passagens e Discursos Canônicos) — ${escapeHtml(origLangName)} + PT-BR:</strong>
        ${escapeHtml(data.translationMethod)}
        ${data.originalLicense ? ` · <span style="opacity:0.9;">${escapeHtml(data.originalLicense)}</span>` : ""}
        ${sourceLinksHtml ? `<div style="margin-top:0.3rem; font-size:0.78rem;">${sourceLinksHtml}</div>` : ""}
      </div>
      ${
        work.isExcerptOnly
          ? ""
          : `<a href="#/obra/${escapeHtml(work.slug)}/integral" class="btn btn-secondary btn-sm">${
              work.hasFullTranslation ? "Ler livro inteiro bilíngue →" : "Ver texto integral →"
            }</a>`
      }
    </div>

    <div class="reader-toolbar">
      <div class="toolbar-group">
        <label for="${escapeHtml(selectId)}" class="sr-only">Escolher passagem</label>
        <select id="${escapeHtml(selectId)}" class="reader-select">
          ${data.sections
            .map(
              (s, i) => `<option value="${i}"${i === activeSectionIdx ? " selected" : ""}>${i + 1}. ${escapeHtml(s.title)} (${escapeHtml(s.stephanus)})</option>`
            )
            .join("")}
        </select>

        ${
          hasEnglishRef
            ? `<div class="segmented" role="group" aria-label="Versão da coluna original">
                <button type="button" data-orig-variant="original" aria-pressed="true">${escapeHtml(origLangName)}</button>
                <button type="button" data-orig-variant="english" aria-pressed="false">Inglês (Jowett)</button>
              </div>`
            : ""
        }
      </div>

      <div class="toolbar-group">
        <div class="segmented" role="group" aria-label="Modo de exibição">
          <button type="button" data-view="both" aria-pressed="true">Lado a Lado</button>
          <button type="button" data-view="pt" aria-pressed="false">Português (IA)</button>
          <button type="button" data-view="orig" aria-pressed="false">${escapeHtml(origLangName === "Grego Antigo" ? "Grego (Original)" : `${origLangName} (Original)`)}</button>
        </div>

        ${buildFontFamilyControlsHtml()}

        <div class="segmented" role="group" aria-label="Tamanho da fonte">
          <button type="button" data-font="down" title="Diminuir fonte">A-</button>
          <button type="button" data-font="reset" title="Fonte padrão">A</button>
          <button type="button" data-font="up" title="Aumentar fonte">A+</button>
        </div>
      </div>
    </div>

    ${buildReadingHudHtml("bilingual", data.sections.length)}

    <div data-role="bilingual-stage"></div>
  `;

  bindFontFamilyControls(container);

  const select = container.querySelector(`#${selectId}`);
  const stage = container.querySelector('[data-role="bilingual-stage"]');

  const tracker = attachReadingTracker({
    container,
    stage,
    select,
    work,
    mode: "bilingual",
    sections: data.sections,
    weights,
    onJumpSection(idx) {
      activeSectionIdx = idx;
      select.value = String(idx);
      paint();
      container.scrollIntoView({ behavior: "smooth", block: "start" });
    },
  });

  let pendingShareTarget =
    shareTarget && (shareTarget.quote || (typeof shareTarget.paraIdx === "number" && shareTarget.paraIdx >= 0))
      ? shareTarget
      : null;

  function paint() {
    const sec = data.sections[activeSectionIdx];
    saveSection(progressKey, activeSectionIdx);
    const keepQuery = Boolean(pendingShareTarget);
    syncDeepLink(work.slug, "leitura", sec.id, keepQuery);
    const gridClass = viewMode === "pt" ? "pair-grid mode-pt" : viewMode === "orig" ? "pair-grid mode-orig" : "pair-grid";
    const showResume = !pendingShareTarget && !resumeShown && resumeItemHint && activeSectionIdx === initialProg?.sectionIdx && resumeItemHint.itemIdx < sec.pairs.length;
    if (showResume) resumeShown = true;

    stage.innerHTML = `
      ${
        showResume
          ? `<div class="resume-pill-bar" role="status">
              <span><strong>Retomar de onde parou:</strong> Trecho ${resumeItemHint.itemIdx + 1} de ${sec.pairs.length} (${resumeItemHint.pct}% lido)</span>
              <div class="resume-pill-actions">
                <button type="button" class="btn btn-primary btn-sm" data-resume-jump="${resumeItemHint.itemIdx}">Ir para trecho ${resumeItemHint.itemIdx + 1} ↓</button>
                <button type="button" class="btn btn-ghost btn-sm" data-resume-dismiss>Fechar</button>
              </div>
            </div>`
          : ""
      }
      <div class="bilingual-section-head">
        <div class="section-head-row">
          <span class="work-card-steph">${escapeHtml(refPrefix + sec.stephanus)}</span>
          <div style="display:inline-flex; gap:0.4rem; flex-wrap:wrap;">
            <button type="button" class="copy-link-btn" data-copy-link title="Copiar link direto para esta passagem">
              Copiar link
            </button>
            <button type="button" class="print-btn" data-print-bilingual title="Imprimir ou salvar esta passagem em PDF">
              Imprimir / PDF
            </button>
          </div>
        </div>
        <h2>${escapeHtml(sec.title)}</h2>
        <p>${escapeHtml(sec.summary)}</p>
      </div>

      ${sec.pairs
        .map((pair, pi) => {
          const bmId = makeBookmarkId(work.slug, sec.id, pi);
          const saved = isBookmarked(bmId);
          const ptParas = String(pair.pt || "")
            .split(/\n{2,}/)
            .map((chunk) => chunk.trim())
            .filter(Boolean);
          const rawOrig = origVariant === "english" && pair.english ? pair.english : pair.original;
          const origParas = String(rawOrig || "")
            .split(/\n{2,}/)
            .map((chunk) => chunk.trim())
            .filter(Boolean);
          const origLangAttr = origVariant === "english" ? "en" : origLang;
          const origLabel =
            origVariant === "english"
              ? "Inglês (Referência em Domínio Público · Benjamin Jowett)"
              : data.originalSourceLabel || `${origLangName} (Original)`;
          const isAligned = ptParas.length > 0 && ptParas.length === origParas.length;

          const bodyHtml = isAligned
            ? `
              <div class="${gridClass} pair-grid-aligned">
                <div class="pair-head-row">
                  <div class="pair-head-cell pair-col-pt"><span class="pair-col-label">Português (Tradução por IA · Klughub Codex)</span></div>
                  <div class="pair-head-cell pair-col-orig"><span class="pair-col-label">${escapeHtml(origLabel)}</span></div>
                </div>
                ${ptParas
                  .map(
                    (ptChunk, ri) => `
                      <div class="pair-row">
                        <div class="pair-cell pair-col-pt" lang="pt-BR"><p>${escapeHtml(ptChunk)}</p></div>
                        <div class="pair-cell pair-col-orig" lang="${escapeHtml(origLangAttr)}"><p>${escapeHtml(origParas[ri])}</p></div>
                      </div>
                    `
                  )
                  .join("")}
              </div>
            `
            : `
              <div class="${gridClass}">
                <div class="pair-col pair-col-pt" lang="pt-BR">
                  <span class="pair-col-label">Português (Tradução por IA · Klughub Codex)</span>
                  <div>${formatParagraphsHtml(pair.pt)}</div>
                </div>
                <div class="pair-col pair-col-orig" lang="${escapeHtml(origLangAttr)}">
                  <span class="pair-col-label">${escapeHtml(origLabel)}</span>
                  <div>${formatParagraphsHtml(rawOrig)}</div>
                </div>
              </div>
            `;

          return `
            <article class="pair-card" data-item-idx="${pi}">
              <div class="pair-head">
                <span class="pair-speaker">${escapeHtml(pair.speaker || "Passagem")}</span>
                <div class="pair-head-right">
                  <span>Trecho ${pi + 1} · ${escapeHtml(pair.stephanus)}</span>
                  <button type="button" class="bookmark-btn${saved ? " saved" : ""}" data-bookmark-idx="${pi}" aria-pressed="${saved}" title="Salvar trecho no caderno">
                    ${saved ? "Salvo ★" : "Salvar ☆"}
                  </button>
                  <button type="button" class="copy-quote-btn" data-copy-idx="${pi}" title="Copiar citação em português">
                    Copiar citação
                  </button>
                  <button type="button" class="share-inline-btn" data-share-idx="${pi}" title="Compartilhar este trecho">
                    Compartilhar
                  </button>
                  <a href="${escapeHtml(buildTranslationIssueUrl({ work, modeLabel: "Passagens Bilíngues", sectionTitle: sec.title, sectionId: sec.id, refLabel: pair.stephanus ? `Trecho ${pi + 1} · ${pair.stephanus}` : `Trecho ${pi + 1}`, excerpt: pair.pt }))}" target="_blank" rel="noopener noreferrer" class="suggest-fix-btn" title="Sugerir melhoria nesta tradução via GitHub Issue">
                    Corrigir ↗
                  </a>
                </div>
              </div>
              ${bodyHtml}
              ${
                pair.note
                  ? `<details class="pair-note" ${pi === 0 ? "open" : ""}>
                      <summary>Nota analítica &amp; contexto</summary>
                      <div class="pair-note-body">${formatInline(pair.note)}</div>
                    </details>`
                  : ""
              }
            </article>
          `;
        })
        .join("")}

      <div class="source-nav">
        <button type="button" class="btn btn-secondary" data-nav="prev" ${activeSectionIdx === 0 ? "disabled" : ""}>← Passagem anterior</button>
        <button type="button" class="btn btn-ghost btn-complete-toggle" data-toggle-complete aria-pressed="false">Marcar como lida</button>
        <button type="button" class="btn btn-primary" data-nav="next" ${activeSectionIdx >= data.sections.length - 1 ? "disabled" : ""}>Próxima passagem →</button>
      </div>
    `;

    stage.querySelector("[data-print-bilingual]")?.addEventListener("click", () => {
      openPdfExportDialog({
        mode: "bilingual",
        work,
        bilingual: data,
        activeSectionIdx,
        currentViewMode: viewMode,
        origVariant,
        refPrefix,
        origLang,
        origLangName,
      });
    });

    stage.querySelector("[data-copy-link]")?.addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      const url = `${window.location.origin}${window.location.pathname}#/obra/${work.slug}/leitura/${encodeURIComponent(sec.id)}`;
      try {
        await navigator.clipboard.writeText(url);
        btn.textContent = "Link copiado ✓";
        btn.classList.add("copied");
        setTimeout(() => {
          btn.textContent = "Copiar link";
          btn.classList.remove("copied");
        }, 1800);
      } catch (_) {
        btn.textContent = "Falha ao copiar";
        setTimeout(() => {
          btn.textContent = "Copiar link";
        }, 1800);
      }
    });

    stage.querySelectorAll("[data-bookmark-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pi = Number(btn.dataset.bookmarkIdx);
        const pair = sec.pairs[pi];
        if (!pair) return;
        const id = makeBookmarkId(work.slug, sec.id, pi);
        const nowSaved = toggleBookmark({
          id,
          workSlug: work.slug,
          workTitle: work.title,
          authorName: work.authorName || "Filosofia",
          sectionId: sec.id,
          sectionTitle: sec.title,
          stephanus: pair.stephanus,
          pt: pair.pt,
        });
        btn.textContent = nowSaved ? "Salvo ★" : "Salvar ☆";
        btn.classList.toggle("saved", nowSaved);
        btn.setAttribute("aria-pressed", String(nowSaved));
      });
    });

    stage.querySelectorAll("[data-copy-idx]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const pair = sec.pairs[Number(btn.dataset.copyIdx)];
        if (!pair) return;
        const authorLabel = work.authorName || "Platão";
        const citation = `“${pair.pt}”\n— ${authorLabel}, ${work.title} (${pair.stephanus}) · Klughub Codex`;
        try {
          await navigator.clipboard.writeText(citation);
          const originalLabel = btn.textContent;
          btn.textContent = "Copiado ✓";
          btn.classList.add("copied");
          setTimeout(() => {
            btn.textContent = originalLabel;
            btn.classList.remove("copied");
          }, 1800);
        } catch (_) {
          btn.textContent = "Falha ao copiar";
          setTimeout(() => {
            btn.textContent = "Copiar citação";
          }, 1800);
        }
      });
    });

    stage.querySelectorAll("[data-share-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pi = Number(btn.dataset.shareIdx);
        const pair = sec.pairs[pi];
        if (!pair) return;
        const payload = buildSharePayload({
          quote: pair.pt,
          author: work.authorName || "Filosofia",
          workTitle: work.title,
          sectionTitle: pair.stephanus || sec.title,
          baseHash: `#/obra/${work.slug}/leitura/${encodeURIComponent(sec.id)}`,
          paraIdx: pi,
        });
        openShareDialog(payload);
      });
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
      if (activeSectionIdx < data.sections.length - 1) {
        tracker.completeCurrentOnAdvance();
        activeSectionIdx++;
        select.value = String(activeSectionIdx);
        paint();
        container.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });

    tracker.bindSection(activeSectionIdx, sec.pairs.length, ".pair-card", 0);
    if (pendingShareTarget) {
      const target = pendingShareTarget;
      pendingShareTarget = null;
      applySharedQuoteHighlight(stage, target);
    }
  }

  select.addEventListener("change", () => {
    activeSectionIdx = Number(select.value);
    paint();
  });

  container.querySelectorAll("[data-orig-variant]").forEach((btn) => {
    btn.addEventListener("click", () => {
      origVariant = btn.dataset.origVariant;
      container.querySelectorAll("[data-orig-variant]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      paint();
    });
  });

  container.querySelectorAll("[data-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      viewMode = btn.dataset.view;
      container.querySelectorAll("[data-view]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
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

  function goPrev() {
    if (activeSectionIdx > 0) {
      activeSectionIdx--;
      select.value = String(activeSectionIdx);
      paint();
      container.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
  function goNext() {
    if (activeSectionIdx < data.sections.length - 1) {
      activeSectionIdx++;
      select.value = String(activeSectionIdx);
      paint();
      container.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
  return {
    prevSection: goPrev,
    nextSection: goNext,
    getShareContext() {
      const sec = data.sections[activeSectionIdx];
      return {
        sectionId: sec?.id || "",
        sectionTitle: sec ? `${sec.title}${sec.stephanus ? ` · ${sec.stephanus}` : ""}` : "",
        baseHash: sec ? `#/obra/${work.slug}/leitura/${encodeURIComponent(sec.id)}` : `#/obra/${work.slug}/leitura`,
      };
    },
  };
}

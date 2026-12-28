// Leitor Bilíngue (IA PT-BR + Original Domínio Público) & Leitor de Texto Integral

import { escapeHtml, formatInline } from "./markdown.js";
import { makeBookmarkId, isBookmarked, toggleBookmark } from "./bookmarks.js";
import { buildSharePayload, openShareDialog, applySharedQuoteHighlight } from "./share.js";
import {
  computeSectionWeights,
  computeWeightedPercent,
  estimateMinutesLeft,
  getReadingProgress,
  saveReadingProgress,
  markSectionCompleted,
  toggleSectionCompleted,
} from "./reading-progress.js";

const ISSUES_BASE_URL = "https://github.com/gguillaux/klughub-codex/issues/new";

function buildTranslationIssueUrl({ work, modeLabel, sectionTitle, sectionId, refLabel = "", excerpt = "" }) {
  const title = `[Tradução] ${work.title} — ${sectionTitle}${refLabel ? ` (${refLabel})` : ""}`;
  const modeSlug = modeLabel === "Texto Integral Bilíngue" ? "integral" : "leitura";
  const directLink = `${window.location.origin}${window.location.pathname}#/obra/${work.slug}/${modeSlug}/${encodeURIComponent(sectionId)}`;
  const cleanExcerpt = String(excerpt || "").replace(/\s+/g, " ").trim().slice(0, 280);
  const bodyLines = [
    `**Obra:** ${work.title} (\`${work.slug}\`)`,
    `**Modo:** ${modeLabel}`,
    `**Seção / Capítulo:** ${sectionTitle} (\`${sectionId}\`)`,
    refLabel ? `**Referência:** ${refLabel}` : null,
    `**Link direto:** ${directLink}`,
    cleanExcerpt ? `\n**Trecho atual:**\n> ${cleanExcerpt}${cleanExcerpt.length >= 280 ? "…" : ""}` : null,
    "\n**Sugestão de melhoria:**\n",
  ].filter(Boolean);
  const params = new URLSearchParams({
    labels: "traducao",
    title,
    body: bodyLines.join("\n"),
  });
  return `${ISSUES_BASE_URL}?${params.toString()}`;
}

function truncateAtWord(str, maxLen = 52) {
  const s = (str || "").trim();
  if (s.length <= maxLen) return s;
  const sliced = s.slice(0, maxLen);
  const lastSpace = sliced.lastIndexOf(" ");
  const cut = lastSpace >= Math.floor(maxLen * 0.6) ? sliced.slice(0, lastSpace) : sliced;
  return `${cut.replace(/[\s,.;:—–-]+$/, "")}…`;
}

function formatSectionOptionLabel(sec) {
  const title = (sec?.title || "").trim();
  const sub = (sec?.subtitle || "").trim();
  if (!sub) return title;
  const tLow = title.toLowerCase();
  const sLow = sub.toLowerCase();
  if (sLow === tLow || tLow.includes(sLow)) return title;
  return `${title} — ${truncateAtWord(sub, 52)}`;
}

function buildReadingHudHtml(mode, sectionsCount) {
  const unitLabel = mode === "integral" ? "Cap." : "Passagem";
  return `
    <div class="reading-hud" data-role="reading-hud" aria-label="Progresso de leitura">
      <div class="reading-hud-row">
        <div class="reading-hud-meta">
          <span class="reading-hud-badge" data-hud="pos">${unitLabel} 1/${sectionsCount}</span>
          <span class="reading-hud-title" data-hud="title"></span>
          <span class="reading-hud-sub" data-hud="item"></span>
          <span class="reading-hud-sub" data-hud="eta"></span>
        </div>
        <div class="reading-hud-actions">
          <span class="reading-hud-pct" data-hud="pct">0%</span>
          <button type="button" class="hud-icon-btn" data-hud-nav="prev" title="Anterior">←</button>
          <button type="button" class="hud-icon-btn" data-hud-nav="next" title="Próximo">→</button>
          <button type="button" class="hud-map-btn" data-hud-toggle-map aria-expanded="false">Sumário</button>
        </div>
      </div>
      <div class="reading-hud-track" aria-hidden="true">
        <div class="reading-hud-fill-book" data-hud="bar-book"></div>
        <div class="reading-hud-fill-chapter" data-hud="bar-chapter"></div>
      </div>
      <div class="chapter-map-drawer" data-role="chapter-map" hidden></div>
    </div>
  `;
}

function attachReadingTracker({
  container,
  stage,
  select,
  work,
  mode,
  sections,
  weights,
  onJumpSection,
}) {
  const hud = container.querySelector('[data-role="reading-hud"]');
  const mapDrawer = container.querySelector('[data-role="chapter-map"]');
  const mapBtn = container.querySelector("[data-hud-toggle-map]");
  let activeObserver = null;
  let saveTimer = null;
  let activeIdx = 0;
  let activeItemIdx = 0;
  let activeItemCount = 1;

  function disconnect() {
    if (activeObserver) {
      activeObserver.disconnect();
      activeObserver = null;
    }
    if (saveTimer) {
      clearTimeout(saveTimer);
      saveTimer = null;
    }
  }

  function refreshSelectMarks() {
    if (!select) return;
    const saved = getReadingProgress(work.slug, mode);
    const doneSet = new Set(saved?.completedIds || []);
    [...select.options].forEach((opt) => {
      const idx = Number(opt.value);
      const sec = sections[idx];
      if (!sec) return;
      const base = opt.dataset.baseLabel || opt.textContent;
      if (!opt.dataset.baseLabel) opt.dataset.baseLabel = base;
      opt.textContent = doneSet.has(sec.id) ? `✓ ${base}` : base;
    });
  }

  function renderMap() {
    if (!mapDrawer) return;
    const saved = getReadingProgress(work.slug, mode);
    const doneSet = new Set(saved?.completedIds || []);
    const doneCount = doneSet.size;
    const unitName = mode === "integral" ? "capítulos lidos" : "passagens lidas";
    mapDrawer.innerHTML = `
      <div class="chapter-map-head">
        <strong>${mode === "integral" ? "Mapa do Livro" : "Mapa das Passagens"}</strong>
        <span>${doneCount}/${sections.length} ${unitName}</span>
      </div>
      <div class="chapter-map-list">
        ${sections
          .map((sec, idx) => {
            const isDone = doneSet.has(sec.id);
            const isCur = idx === activeIdx;
            const statusIcon = isDone ? "✓" : isCur ? "●" : "○";
            const statusCls = isDone ? "is-done" : isCur ? "is-current" : "";
            const wc = weights.wordCounts[idx] || 0;
            const countLabel = mode === "integral" ? `${sec.paragraphs.length} § · ${wc.toLocaleString("pt-BR")} pal.` : `${sec.pairs.length} ${sec.pairs.length === 1 ? "trecho" : "trechos"}`;
            return `
              <button type="button" class="chapter-map-item ${statusCls}" data-map-idx="${idx}">
                <span class="chapter-map-icon" aria-hidden="true">${statusIcon}</span>
                <span class="chapter-map-title">${escapeHtml(sec.title)}</span>
                <span class="chapter-map-meta">${countLabel}</span>
              </button>
            `;
          })
          .join("")}
      </div>
    `;
    mapDrawer.querySelectorAll("[data-map-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.mapIdx);
        mapDrawer.hidden = true;
        mapBtn?.setAttribute("aria-expanded", "false");
        onJumpSection(idx);
      });
    });
  }

  function updateHudVisuals() {
    if (!hud) return;
    const sec = sections[activeIdx];
    const saved = getReadingProgress(work.slug, mode);
    const doneIds = saved?.completedIds || [];
    const pct = computeWeightedPercent(weights, activeIdx, activeItemIdx, activeItemCount, doneIds);
    const etaMin = estimateMinutesLeft(weights.wordCounts[activeIdx] || 0, activeItemIdx, activeItemCount);
    const unitLabel = mode === "integral" ? "Cap." : "Passagem";
    const itemWord = mode === "integral" ? `§${activeItemIdx + 1}/${activeItemCount}` : `Trecho ${activeItemIdx + 1}/${activeItemCount}`;
    const chapterPct = Math.round(((activeItemIdx + 1) / Math.max(activeItemCount, 1)) * 100);

    const posEl = hud.querySelector('[data-hud="pos"]');
    const titleEl = hud.querySelector('[data-hud="title"]');
    const itemEl = hud.querySelector('[data-hud="item"]');
    const etaEl = hud.querySelector('[data-hud="eta"]');
    const pctEl = hud.querySelector('[data-hud="pct"]');
    const barBook = hud.querySelector('[data-hud="bar-book"]');
    const barChap = hud.querySelector('[data-hud="bar-chapter"]');
    const prevBtn = hud.querySelector('[data-hud-nav="prev"]');
    const nextBtn = hud.querySelector('[data-hud-nav="next"]');

    if (posEl) posEl.textContent = `${unitLabel} ${activeIdx + 1}/${sections.length}`;
    if (titleEl) titleEl.textContent = sec?.title || "";
    if (itemEl) itemEl.textContent = itemWord;
    if (etaEl) etaEl.textContent = etaMin > 0 ? `~${etaMin} min rest.` : "Fim do cap.";
    if (pctEl) pctEl.textContent = `${pct}%`;
    if (barBook) barBook.style.width = `${pct}%`;
    if (barChap) barChap.style.width = `${chapterPct}%`;
    if (prevBtn) prevBtn.disabled = activeIdx === 0;
    if (nextBtn) nextBtn.disabled = activeIdx >= sections.length - 1;
  }

  function persist(immediate = false) {
    const sec = sections[activeIdx];
    if (!sec) return;
    const run = () => {
      const prev = getReadingProgress(work.slug, mode);
      const doneIds = prev?.completedIds || [];
      const pct = computeWeightedPercent(weights, activeIdx, activeItemIdx, activeItemCount, doneIds);
      saveReadingProgress({
        slug: work.slug,
        mode,
        sectionIdx: activeIdx,
        sectionId: sec.id,
        sectionTitle: sec.title || "",
        sectionCount: sections.length,
        itemIdx: activeItemIdx,
        itemCount: activeItemCount,
        completedIds: doneIds,
        percent: pct,
      });
    };
    if (immediate) {
      if (saveTimer) clearTimeout(saveTimer);
      run();
    } else {
      if (saveTimer) clearTimeout(saveTimer);
      saveTimer = setTimeout(run, 350);
    }
  }

  function updateCompleteBtn() {
    const btn = stage.querySelector("[data-toggle-complete]");
    if (!btn) return;
    const sec = sections[activeIdx];
    const saved = getReadingProgress(work.slug, mode);
    const isDone = Boolean(sec && (saved?.completedIds || []).includes(sec.id));
    btn.setAttribute("aria-pressed", String(isDone));
    btn.classList.toggle("completed", isDone);
    btn.textContent = isDone
      ? mode === "integral" ? "Capítulo lido ✓" : "Passagem lida ✓"
      : mode === "integral" ? "Marcar como lido" : "Marcar como lida";
  }

  function bindSection(secIdx, itemCount, itemSelector, initialSavedItemIdx = 0) {
    disconnect();
    activeIdx = secIdx;
    activeItemCount = Math.max(1, itemCount);
    activeItemIdx = Math.min(Math.max(0, initialSavedItemIdx), activeItemCount - 1);

    refreshSelectMarks();
    updateHudVisuals();
    updateCompleteBtn();
    persist(true);

    if (mapDrawer && !mapDrawer.hidden) renderMap();

    stage.querySelector("[data-toggle-complete]")?.addEventListener("click", () => {
      const sec = sections[activeIdx];
      if (!sec) return;
      toggleSectionCompleted(work.slug, mode, sec, weights, activeIdx, activeItemIdx, activeItemCount);
      refreshSelectMarks();
      updateHudVisuals();
      updateCompleteBtn();
      if (mapDrawer && !mapDrawer.hidden) renderMap();
    });

    stage.querySelector("[data-resume-jump]")?.addEventListener("click", (e) => {
      const targetIdx = Number(e.currentTarget.dataset.resumeJump);
      const targetEl = stage.querySelector(`${itemSelector}[data-item-idx="${targetIdx}"]`);
      if (targetEl) {
        targetEl.scrollIntoView({ behavior: "smooth", block: "center" });
        targetEl.classList.add("resume-highlight");
        setTimeout(() => targetEl.classList.remove("resume-highlight"), 2200);
      }
      e.currentTarget.closest(".resume-pill-bar")?.remove();
    });

    stage.querySelector("[data-resume-dismiss]")?.addEventListener("click", (e) => {
      e.currentTarget.closest(".resume-pill-bar")?.remove();
    });

    const items = [...stage.querySelectorAll(itemSelector)];
    if (items.length === 0 || typeof IntersectionObserver === "undefined") return;

    activeObserver = new IntersectionObserver(
      (entries) => {
        if (!document.body.contains(stage)) {
          disconnect();
          return;
        }
        let maxVisible = -1;
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const idx = Number(entry.target.dataset.itemIdx);
            if (Number.isInteger(idx) && idx > maxVisible) maxVisible = idx;
          }
        }
        if (maxVisible >= 0 && maxVisible !== activeItemIdx) {
          activeItemIdx = Math.max(activeItemIdx, maxVisible);
          updateHudVisuals();
          if (activeItemIdx >= activeItemCount - 1) {
            const sec = sections[activeIdx];
            if (sec) {
              markSectionCompleted(work.slug, mode, sec, weights, activeIdx, activeItemIdx, activeItemCount);
              refreshSelectMarks();
              updateCompleteBtn();
              if (mapDrawer && !mapDrawer.hidden) renderMap();
            }
          } else {
            persist(false);
          }
        }
      },
      { rootMargin: "-115px 0px -45% 0px", threshold: 0 }
    );
    items.forEach((el) => activeObserver.observe(el));
  }

  function completeCurrentOnAdvance() {
    const sec = sections[activeIdx];
    if (!sec) return;
    markSectionCompleted(work.slug, mode, sec, weights, activeIdx, activeItemCount - 1, activeItemCount);
  }

  hud?.querySelector('[data-hud-nav="prev"]')?.addEventListener("click", () => {
    if (activeIdx > 0) onJumpSection(activeIdx - 1);
  });
  hud?.querySelector('[data-hud-nav="next"]')?.addEventListener("click", () => {
    if (activeIdx < sections.length - 1) {
      completeCurrentOnAdvance();
      onJumpSection(activeIdx + 1);
    }
  });
  mapBtn?.addEventListener("click", () => {
    if (!mapDrawer) return;
    const willOpen = mapDrawer.hidden;
    if (willOpen) renderMap();
    mapDrawer.hidden = !willOpen;
    mapBtn.setAttribute("aria-expanded", String(willOpen));
  });

  return { bindSection, completeCurrentOnAdvance, disconnect };
}

const APP_ROOT = new URL("../", import.meta.url);
const sourceCache = new Map();
const bilingualCache = new Map();
const translationCache = new Map();

function resolveAppUrl(path) {
  const clean = String(path || "").replace(/^\.\//, "");
  return new URL(clean, APP_ROOT).href;
}

async function fetchJson(path) {
  const url = resolveAppUrl(path);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} ao carregar ${url}`);
  return res.json();
}

function getSavedSection(key, maxLen) {
  try {
    const val = Number(localStorage.getItem(key));
    if (Number.isInteger(val) && val >= 0 && val < maxLen) return val;
  } catch (_) {}
  return 0;
}

function saveSection(key, idx) {
  try {
    localStorage.setItem(key, String(idx));
  } catch (_) {}
}

function getFontScale() {
  return Number(document.documentElement.style.getPropertyValue("--reader-font-scale")) || 1;
}

function setFontScale(next) {
  const clamped = Math.min(1.3, Math.max(0.85, Math.round(next * 100) / 100));
  document.documentElement.style.setProperty("--reader-font-scale", String(clamped));
  try {
    localStorage.setItem("klughub-codex-font-scale", String(clamped));
  } catch (_) {}
}

export function restoreFontScale() {
  try {
    const saved = Number(localStorage.getItem("klughub-codex-font-scale"));
    if (saved >= 0.85 && saved <= 1.3) {
      document.documentElement.style.setProperty("--reader-font-scale", String(saved));
    }
  } catch (_) {}
}

export function restoreReadingFont() {
  try {
    const saved = localStorage.getItem("klughub-codex-font-family");
    if (saved === "editorial" || saved === "book" || saved === "sans") {
      document.documentElement.dataset.readingFont = saved;
    }
  } catch (_) {}
}

function setReadingFont(family) {
  if (family !== "editorial" && family !== "book" && family !== "sans") return;
  document.documentElement.dataset.readingFont = family;
  try {
    localStorage.setItem("klughub-codex-font-family", family);
  } catch (_) {}
}

function getReadingFont() {
  return document.documentElement.dataset.readingFont || "editorial";
}

function buildFontFamilyControlsHtml() {
  const cur = getReadingFont();
  return `
    <div class="segmented" role="group" aria-label="Família tipográfica de leitura">
      <button type="button" data-font-family="editorial" aria-pressed="${cur === "editorial"}" title="Source Serif 4 (estilo Aeon / New Yorker)">Editorial</button>
      <button type="button" data-font-family="book" aria-pressed="${cur === "book"}" title="Literata (estudos de legibilidade em tela)">Livro</button>
      <button type="button" data-font-family="sans" aria-pressed="${cur === "sans"}" title="Inter (sem serifa)">Sans</button>
    </div>
  `;
}

function bindFontFamilyControls(container) {
  container.querySelectorAll("[data-font-family]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const fam = btn.dataset.fontFamily;
      setReadingFont(fam);
      document.querySelectorAll("[data-font-family]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.dataset.fontFamily === fam));
      });
    });
  });
}

function formatParagraphsHtml(text) {
  return String(text || "")
    .split(/\n{2,}/)
    .map((chunk) => chunk.trim())
    .filter(Boolean)
    .map((chunk) => `<p>${escapeHtml(chunk)}</p>`)
    .join("");
}

function highlightQuery(text, query) {
  const safe = escapeHtml(text);
  const q = (query || "").trim();
  if (!q || q.length < 2) return safe;
  const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return safe.replace(new RegExp(`(${escaped})`, "gi"), "<mark>$1</mark>");
}

function renderRetryBox(container, title, message, onRetry) {
  container.innerHTML = `
    <div class="state-box state-error" role="alert">
      <strong>${escapeHtml(title)}</strong>
      <p>${escapeHtml(message)}</p>
      <p class="state-hint">Verifique sua conexão ou, em ambiente local, confirme se o servidor HTTP (<code>python3 -m http.server</code>) está ativo.</p>
      <button type="button" class="btn btn-primary btn-sm" data-retry>Tentar novamente</button>
    </div>
  `;
  container.querySelector("[data-retry]")?.addEventListener("click", onRetry);
}

function syncDeepLink(slug, tab, sectionId, preserveQuery = false) {
  if (!sectionId) return;
  const baseHash = `#/obra/${slug}/${tab}/${encodeURIComponent(sectionId)}`;
  if (preserveQuery) {
    const curHash = window.location.hash || "";
    if (curHash.split("?")[0] === baseHash && curHash.includes("?")) {
      return;
    }
  }
  if (window.location.hash !== baseHash) {
    try {
      history.replaceState(null, "", baseHash);
    } catch (_) {}
  }
}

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
          <button type="button" class="copy-link-btn" data-copy-link title="Copiar link direto para esta passagem">
            Copiar link
          </button>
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
          translationCache.set(work.slug, await fetchJson(work.translationPath));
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
            return `
              <div class="source-para-bilingual" data-item-idx="${idx}">
                <div class="source-bilingual-pt" lang="pt-BR">
                  <span class="source-para-num">${idx + 1}</span>
                  <div>${escapeHtml(ptSec.paragraphs[idx] || "")}</div>
                </div>
                <div class="source-bilingual-orig" lang="${escapeHtml(srcLang)}">
                  <div>${escapeHtml(origP)}</div>
                </div>
              </div>
            `;
          })
          .join("");
      }
      return paragraphs
        .slice(fromIdx, toIdx)
        .map((p, offset) => {
          const idx = fromIdx + offset;
          return `
            <div class="source-para" data-item-idx="${idx}">
              <span class="source-para-num">${idx + 1}</span>
              <div>${escapeHtml(p)}</div>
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
      <article class="source-reader${useBoth ? " source-reader-bilingual" : ""}" lang="${usePt ? "pt-BR" : escapeHtml(srcLang)}">
        <div class="section-head-row" style="margin-bottom:0.35rem;">
          <h2 style="margin:0;">${escapeHtml(sec.title)}</h2>
          <div style="display:inline-flex; gap:0.4rem; flex-wrap:wrap;">
            <button type="button" class="copy-link-btn" data-copy-integral-link title="Copiar link direto para este capítulo">
              Copiar link
            </button>
            <button type="button" class="share-inline-btn" data-share-integral-chapter title="Compartilhar este capítulo">
              Compartilhar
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
        sectionId: sec?.id || "",
        sectionTitle: sec?.title || "",
        baseHash: sec ? `#/obra/${work.slug}/integral/${encodeURIComponent(sec.id)}` : `#/obra/${work.slug}/integral`,
      };
    },
  };
}

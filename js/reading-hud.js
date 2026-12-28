// Utilitários compartilhados, HUD de progresso e controles tipográficos do leitor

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

export function buildTranslationIssueUrl({ work, modeLabel, sectionTitle, sectionId, refLabel = "", excerpt = "" }) {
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

export function truncateAtWord(str, maxLen = 52) {
  const s = (str || "").trim();
  if (s.length <= maxLen) return s;
  const sliced = s.slice(0, maxLen);
  const lastSpace = sliced.lastIndexOf(" ");
  const cut = lastSpace >= Math.floor(maxLen * 0.6) ? sliced.slice(0, lastSpace) : sliced;
  return `${cut.replace(/[\s,.;:—–-]+$/, "")}…`;
}

export function formatSectionOptionLabel(sec) {
  const title = (sec?.title || "").trim();
  const sub = (sec?.subtitle || "").trim();
  if (!sub) return title;
  const tLow = title.toLowerCase();
  const sLow = sub.toLowerCase();
  if (sLow === tLow || tLow.includes(sLow)) return title;
  return `${title} — ${truncateAtWord(sub, 52)}`;
}

export function buildReadingHudHtml(mode, sectionsCount) {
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

export function attachReadingTracker({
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

export function resolveAppUrl(path) {
  const clean = String(path || "").replace(/^\.\//, "");
  return new URL(clean, APP_ROOT).href;
}

export async function fetchJson(path) {
  const url = resolveAppUrl(path);
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status} ao carregar ${url}`);
  return res.json();
}

export function getSavedSection(key, maxLen) {
  try {
    const val = Number(localStorage.getItem(key));
    if (Number.isInteger(val) && val >= 0 && val < maxLen) return val;
  } catch (_) {}
  return 0;
}

export function saveSection(key, idx) {
  try {
    localStorage.setItem(key, String(idx));
  } catch (_) {}
}

export function getFontScale() {
  return Number(document.documentElement.style.getPropertyValue("--reader-font-scale")) || 1;
}

export function setFontScale(next) {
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

export function setReadingFont(family) {
  if (family !== "editorial" && family !== "book" && family !== "sans") return;
  document.documentElement.dataset.readingFont = family;
  try {
    localStorage.setItem("klughub-codex-font-family", family);
  } catch (_) {}
}

export function getReadingFont() {
  return document.documentElement.dataset.readingFont || "editorial";
}

export function buildFontFamilyControlsHtml() {
  const cur = getReadingFont();
  return `
    <div class="segmented" role="group" aria-label="Família tipográfica de leitura">
      <button type="button" data-font-family="editorial" aria-pressed="${cur === "editorial"}" title="Source Serif 4 (estilo Aeon / New Yorker)">Editorial</button>
      <button type="button" data-font-family="book" aria-pressed="${cur === "book"}" title="Literata (estudos de legibilidade em tela)">Livro</button>
      <button type="button" data-font-family="sans" aria-pressed="${cur === "sans"}" title="Inter (sem serifa)">Sans</button>
    </div>
  `;
}

export function bindFontFamilyControls(container) {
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

export function formatParagraphsHtml(text) {
  return String(text || "")
    .split(/\n{2,}/)
    .map((chunk) => chunk.trim())
    .filter(Boolean)
    .map((chunk) => `<p>${escapeHtml(chunk)}</p>`)
    .join("");
}

export function highlightQuery(text, query) {
  const safe = escapeHtml(text);
  const q = (query || "").trim();
  if (!q || q.length < 2) return safe;
  const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return safe.replace(new RegExp(`(${escaped})`, "gi"), "<mark>$1</mark>");
}

export function renderRetryBox(container, title, message, onRetry) {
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

export function syncDeepLink(slug, tab, sectionId, preserveQuery = false) {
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

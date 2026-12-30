// Compartilhamento de trechos selecionados (deep links, redes sociais, WhatsApp e destaque automático)

import { escapeHtml } from "./markdown.js";
import { HIGHLIGHT_COLORS, addHighlight } from "./highlights.js";

const READING_SCOPE_SELECTOR = "#app-view .prose, #app-view .pair-card, #app-view .source-reader";
const MAX_URL_QUOTE_CHARS = 140;
const MAX_SOCIAL_QUOTE_CHARS = 240;

function normalizeSpaces(text) {
  return String(text || "")
    .replace(/\s+/g, " ")
    .trim();
}

function truncateAtWord(text, maxChars) {
  const clean = normalizeSpaces(text);
  if (clean.length <= maxChars) return clean;
  const slice = clean.slice(0, maxChars);
  const lastSpace = slice.lastIndexOf(" ");
  const base = lastSpace > maxChars * 0.6 ? slice.slice(0, lastSpace) : slice;
  return base.replace(/[,;:\-–—]+$/, "").trim();
}

export function buildShareUrl({ baseHash, paraIdx = null, quote = "" }) {
  const rawHash = String(baseHash || window.location.hash || "#/").split("?")[0];
  const normalizedHash = rawHash.startsWith("#") ? rawHash : `#${rawHash}`;
  const params = new URLSearchParams();
  if (typeof paraIdx === "number" && Number.isInteger(paraIdx) && paraIdx >= 0) {
    params.set("p", String(paraIdx));
  }
  const shortQuote = truncateAtWord(quote, MAX_URL_QUOTE_CHARS);
  if (shortQuote) {
    params.set("q", shortQuote);
  }
  const qs = params.toString();
  return `${window.location.origin}${window.location.pathname}${normalizedHash}${qs ? `?${qs}` : ""}`;
}

export function buildSharePayload({
  quote = "",
  author = "Klughub Codex",
  workTitle = "",
  sectionTitle = "",
  baseHash = "",
  paraIdx = null,
}) {
  const quoteClean = normalizeSpaces(quote);
  const url = buildShareUrl({ baseHash, paraIdx, quote: quoteClean });
  const parts = [author, workTitle].filter(Boolean);
  const attribution = `— ${parts.join(", ")}${sectionTitle ? ` (${sectionTitle})` : ""}`;

  const socialQuote = quoteClean
    ? truncateAtWord(quoteClean, MAX_SOCIAL_QUOTE_CHARS) +
      (quoteClean.length > MAX_SOCIAL_QUOTE_CHARS ? "…" : "")
    : "";

  const whatsappText = socialQuote
    ? `“${socialQuote}”\n\n${attribution}\nLeia no Klughub Codex:\n${url}`
    : `${parts.join(" — ") || "Klughub Codex"}${sectionTitle ? ` (${sectionTitle})` : ""}\nLeia no Klughub Codex:\n${url}`;

  const xQuoteMax = Math.max(80, 225 - attribution.length);
  const xQuote = quoteClean
    ? truncateAtWord(quoteClean, xQuoteMax) + (quoteClean.length > xQuoteMax ? "…" : "")
    : "";
  const xText = xQuote ? `“${xQuote}”\n${attribution}` : `${parts.join(" — ") || "Klughub Codex"}`;

  const telegramText = socialQuote ? `“${socialQuote}”\n${attribution}` : attribution;

  const fullText = quoteClean
    ? `“${quoteClean}”\n\n${attribution} · Klughub Codex\n${url}`
    : `${parts.join(" — ") || "Klughub Codex"}${sectionTitle ? ` (${sectionTitle})` : ""}\n${url}`;

  return {
    url,
    quoteClean,
    attribution,
    title: workTitle ? `${workTitle} — Klughub Codex` : "Klughub Codex",
    whatsappUrl: `https://wa.me/?text=${encodeURIComponent(whatsappText)}`,
    xUrl: `https://twitter.com/intent/tweet?text=${encodeURIComponent(xText)}&url=${encodeURIComponent(url)}`,
    telegramUrl: `https://t.me/share/url?url=${encodeURIComponent(url)}&text=${encodeURIComponent(telegramText)}`,
    linkedinUrl: `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`,
    fullText,
  };
}

async function copyTextSafe(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (_) {
    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      ta.remove();
      return ok;
    } catch (__) {
      return false;
    }
  }
}

export function openShareDialog(payload) {
  const dialog = document.getElementById("share-dialog");
  const body = document.getElementById("share-dialog-body");
  if (!dialog || !body || !payload) return;

  const canNativeShare = typeof navigator.share === "function";
  const quoteDisplay = payload.quoteClean
    ? truncateAtWord(payload.quoteClean, 380) + (payload.quoteClean.length > 380 ? "…" : "")
    : "";

  body.innerHTML = `
    ${
      quoteDisplay
        ? `<blockquote class="share-quote-preview">
            <p>“${escapeHtml(quoteDisplay)}”</p>
            <footer>${escapeHtml(payload.attribution)}</footer>
          </blockquote>`
        : `<div class="share-quote-preview share-quote-preview--meta">
            <p><strong>${escapeHtml(payload.title)}</strong></p>
            <footer>${escapeHtml(payload.attribution)}</footer>
          </div>`
    }

    <label class="share-field-label" for="share-url-input">Link direto ${quoteDisplay ? "com destaque automático do trecho" : "para este capítulo"}</label>
    <div class="share-link-row">
      <input type="text" id="share-url-input" class="share-url-input" readonly value="${escapeHtml(payload.url)}" />
      <button type="button" class="btn btn-primary btn-sm" data-share-copy="url">Copiar link</button>
    </div>

    <div class="share-social-grid">
      <a href="${escapeHtml(payload.whatsappUrl)}" target="_blank" rel="noopener noreferrer" class="share-social-btn share-wa">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.9-2-.9-.3-.1-.5-.1-.7.1-.2.3-.7.9-.9 1.1-.2.2-.3.2-.6.1-.3-.1-1.2-.4-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.4.1-.6.1-.1.3-.3.4-.5.1-.1.2-.3.3-.4.1-.2 0-.3 0-.5-.1-.1-.7-1.6-.9-2.2-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.1 4.9 4.3.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3ZM12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Z"/></svg>
        <span>WhatsApp</span>
      </a>
      <a href="${escapeHtml(payload.xUrl)}" target="_blank" rel="noopener noreferrer" class="share-social-btn share-x">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.2 2h3.4l-7.4 8.5L23 22h-6.8l-5.3-7-6.1 7H1.4l7.9-9L1 2h7l4.8 6.4L18.2 2Zm-1.2 18h1.9L7.1 3.9H5.1L17 20Z"/></svg>
        <span>X / Twitter</span>
      </a>
      <a href="${escapeHtml(payload.telegramUrl)}" target="_blank" rel="noopener noreferrer" class="share-social-btn share-tg">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21.9 4.6c.2-.9-.6-1.5-1.4-1.2L2.9 10.2c-.9.3-.8 1.6.1 1.8l4.5 1.4 1.7 5.3c.2.7 1.1.9 1.6.3l2.5-2.5 4.7 3.4c.7.5 1.6.1 1.8-.7l2.1-14.6ZM9.3 13.1l8.6-5.4-6.9 6.7-.3 3.2-1.4-4.5Z"/></svg>
        <span>Telegram</span>
      </a>
      <a href="${escapeHtml(payload.linkedinUrl)}" target="_blank" rel="noopener noreferrer" class="share-social-btn share-li">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.9 8.4a2 2 0 1 1 0-4 2 2 0 0 1 0 4ZM5.2 19.8h3.4V9.9H5.2v9.9Zm5.5-9.9h3.2v1.4h.1c.5-.8 1.6-1.7 3.2-1.7 3.4 0 4 2.2 4 5.1v5.1h-3.4v-4.5c0-1.1 0-2.5-1.5-2.5s-1.8 1.2-1.8 2.4v4.6h-3.4V9.9h-.4Z"/></svg>
        <span>LinkedIn</span>
      </a>
    </div>

    <div class="share-dialog-actions">
      <button type="button" class="btn btn-secondary btn-sm" data-share-copy="full">Copiar texto + link</button>
      ${
        canNativeShare
          ? `<button type="button" class="btn btn-ghost btn-sm" data-share-native>Mais opções…</button>`
          : ""
      }
    </div>
  `;

  const urlInput = body.querySelector("#share-url-input");
  urlInput?.addEventListener("focus", () => urlInput.select());

  body.querySelectorAll("[data-share-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const mode = btn.dataset.shareCopy;
      const ok = await copyTextSafe(mode === "full" ? payload.fullText : payload.url);
      if (!ok) return;
      const orig = btn.textContent;
      btn.textContent = mode === "full" ? "Citação copiada ✓" : "Copiado ✓";
      btn.classList.add("copied");
      setTimeout(() => {
        btn.textContent = orig;
        btn.classList.remove("copied");
      }, 1800);
    });
  });

  body.querySelector("[data-share-native]")?.addEventListener("click", async () => {
    try {
      await navigator.share({
        title: payload.title,
        text: payload.quoteClean ? `“${payload.quoteClean}”\n${payload.attribution}` : payload.attribution,
        url: payload.url,
      });
    } catch (_) {}
  });

  if (!dialog.open) {
    dialog.showModal();
  }
}

export function initSelectionShare(getContext) {
  if (document.getElementById("selection-share-bar")) return;

  const bar = document.createElement("div");
  bar.id = "selection-share-bar";
  bar.className = "selection-share-bar";
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", "Compartilhar trecho selecionado");
  bar.hidden = true;
  bar.innerHTML = `
    <div class="selection-hl-group" data-hl-group hidden role="group" aria-label="Grifar trecho selecionado">
      ${HIGHLIGHT_COLORS.map(
        (c) =>
          `<button type="button" class="hl-swatch hl-swatch-${c.id}" data-sel-hl="${c.id}" aria-label="Grifar em ${escapeHtml(c.label)}" title="Grifar em ${escapeHtml(c.label)}"></button>`
      ).join("")}
      <span class="selection-share-sep" aria-hidden="true"></span>
    </div>
    <button type="button" class="selection-share-btn" data-sel-act="modal" title="Abrir opções de compartilhamento">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>
        <path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/>
      </svg>
      <span>Compartilhar</span>
    </button>
    <span class="selection-share-sep" aria-hidden="true"></span>
    <a href="#" target="_blank" rel="noopener noreferrer" class="selection-share-btn selection-share-wa" data-sel-act="wa" title="Enviar trecho pelo WhatsApp">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.9-2-.9-.3-.1-.5-.1-.7.1-.2.3-.7.9-.9 1.1-.2.2-.3.2-.6.1-.3-.1-1.2-.4-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.4.1-.6.1-.1.3-.3.4-.5.1-.1.2-.3.3-.4.1-.2 0-.3 0-.5-.1-.1-.7-1.6-.9-2.2-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.1 4.9 4.3.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.5-.1 1.7-.7 1.9-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3ZM12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Z"/></svg>
      <span>WhatsApp</span>
    </a>
    <span class="selection-share-sep" aria-hidden="true"></span>
    <button type="button" class="selection-share-btn" data-sel-act="copy" title="Copiar link direto para o trecho">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7.1-7.1l-1.7 1.7"/>
        <path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7.1 7.1l1.7-1.7"/>
      </svg>
      <span>Copiar link</span>
    </button>
  `;
  document.body.appendChild(bar);

  const waAnchor = bar.querySelector('[data-sel-act="wa"]');
  const copyBtn = bar.querySelector('[data-sel-act="copy"]');
  const hlGroup = bar.querySelector("[data-hl-group]");
  let currentPayload = null;
  let currentHighlight = null;
  let hideTimer = null;

  function hideBar() {
    bar.hidden = true;
    bar.classList.remove("below");
    currentPayload = null;
    currentHighlight = null;
    if (hlGroup) hlGroup.hidden = true;
  }

  function updateFromSelection() {
    if (document.querySelector("dialog[open]")) {
      hideBar();
      return;
    }
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) {
      hideBar();
      return;
    }
    const quote = normalizeSpaces(sel.toString());
    if (quote.length < 8) {
      hideBar();
      return;
    }

    const range = sel.getRangeAt(0);
    const commonNode = range.commonAncestorContainer;
    const commonEl = commonNode.nodeType === Node.ELEMENT_NODE ? commonNode : commonNode.parentElement;
    if (!commonEl) {
      hideBar();
      return;
    }
    if (commonEl.closest("input, textarea, select, dialog, #sidebar, #toc-panel, .topbar, .selection-share-bar")) {
      hideBar();
      return;
    }
    const scope = commonEl.closest(READING_SCOPE_SELECTOR);
    if (!scope) {
      hideBar();
      return;
    }

    const rect = range.getBoundingClientRect();
    if (!rect || (rect.width === 0 && rect.height === 0)) {
      hideBar();
      return;
    }

    const itemEl = commonEl.closest("[data-item-idx]");
    const paraIdx =
      itemEl && /^\d+$/.test(itemEl.dataset.itemIdx || "") ? Number(itemEl.dataset.itemIdx) : null;

    const ctx = (typeof getContext === "function" ? getContext() : null) || {};
    currentPayload = buildSharePayload({
      quote,
      author: ctx.author || ctx.authorName || "Klughub Codex",
      workTitle: ctx.workTitle || "",
      sectionTitle: ctx.sectionTitle || "",
      baseHash: ctx.baseHash || window.location.hash,
      paraIdx,
    });
    waAnchor.href = currentPayload.whatsappUrl;

    // Detecta seleção dentro de uma única célula grifável da Leitura Integral
    currentHighlight = null;
    const startEl = range.startContainer.nodeType === Node.ELEMENT_NODE ? range.startContainer : range.startContainer.parentElement;
    const endEl = range.endContainer.nodeType === Node.ELEMENT_NODE ? range.endContainer : range.endContainer.parentElement;
    const startCol = startEl?.closest?.("[data-hl-col]");
    const endCol = endEl?.closest?.("[data-hl-col]");
    const readerArt = startCol?.closest?.(".source-reader[data-hl-work][data-hl-sec]");
    if (startCol && startCol === endCol && readerArt && paraIdx !== null) {
      try {
        const preStart = document.createRange();
        preStart.selectNodeContents(startCol);
        preStart.setEnd(range.startContainer, range.startOffset);
        const startOffset = preStart.toString().length;
        const preEnd = document.createRange();
        preEnd.selectNodeContents(startCol);
        preEnd.setEnd(range.endContainer, range.endOffset);
        const endOffset = preEnd.toString().length;
        const exactQuote = startCol.textContent.slice(startOffset, endOffset);
        if (endOffset > startOffset && exactQuote.trim().length >= 3) {
          currentHighlight = {
            workSlug: readerArt.dataset.hlWork,
            workTitle: ctx.workTitle || readerArt.dataset.hlWork,
            authorName: ctx.authorName || ctx.author || "",
            sectionId: readerArt.dataset.hlSec,
            sectionTitle: ctx.sectionTitle || "",
            paraIdx,
            column: startCol.dataset.hlCol === "orig" ? "orig" : "pt",
            start: startOffset,
            end: endOffset,
            quote: exactQuote,
          };
        }
      } catch (_) {}
    }
    if (hlGroup) hlGroup.hidden = !currentHighlight;

    // Medir largura/altura com segurança antes de posicionar
    bar.hidden = false;
    bar.classList.remove("below");
    const barW = bar.offsetWidth || 280;
    const barH = bar.offsetHeight || 40;
    const margin = 12;

    let top = rect.top - barH - 10;
    let placeBelow = false;
    if (top < 78) {
      top = rect.bottom + 10;
      placeBelow = true;
    }
    top = Math.max(margin, Math.min(window.innerHeight - barH - margin, top));

    let left = rect.left + rect.width / 2 - barW / 2;
    left = Math.max(margin, Math.min(window.innerWidth - barW - margin, left));

    bar.style.top = `${Math.round(top)}px`;
    bar.style.left = `${Math.round(left)}px`;
    bar.classList.toggle("below", placeBelow);
  }

  // Evita desfazer a seleção ao clicar nos botões da barra
  bar.addEventListener("pointerdown", (e) => {
    if (e.target.closest("button")) {
      e.preventDefault();
    }
  });

  bar.querySelectorAll("[data-sel-hl]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!currentHighlight) return;
      const color = btn.dataset.selHl;
      addHighlight({ ...currentHighlight, color });
      try {
        window.getSelection()?.removeAllRanges();
      } catch (_) {}
      hideBar();
    });
  });

  bar.querySelector('[data-sel-act="modal"]')?.addEventListener("click", () => {
    if (!currentPayload) return;
    const payload = currentPayload;
    hideBar();
    openShareDialog(payload);
  });

  waAnchor?.addEventListener("click", () => {
    setTimeout(hideBar, 80);
  });

  copyBtn?.addEventListener("click", async () => {
    if (!currentPayload) return;
    const ok = await copyTextSafe(currentPayload.url);
    if (!ok) return;
    const label = copyBtn.querySelector("span");
    const orig = label?.textContent || "Copiar link";
    if (label) label.textContent = "Copiado ✓";
    copyBtn.classList.add("copied");
    setTimeout(() => {
      if (label) label.textContent = orig;
      copyBtn.classList.remove("copied");
      hideBar();
    }, 1100);
  });

  let selTimer;
  const scheduleUpdate = () => {
    clearTimeout(selTimer);
    selTimer = setTimeout(updateFromSelection, 90);
  };

  document.addEventListener("mouseup", scheduleUpdate);
  document.addEventListener("touchend", scheduleUpdate);
  document.addEventListener("keyup", (e) => {
    if (e.shiftKey || e.key === "ArrowLeft" || e.key === "ArrowRight" || e.key === "ArrowUp" || e.key === "ArrowDown") {
      scheduleUpdate();
    } else if (e.key === "Escape") {
      hideBar();
    }
  });
  document.addEventListener("selectionchange", () => {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed) {
      clearTimeout(hideTimer);
      hideTimer = setTimeout(hideBar, 80);
    }
  });
  window.addEventListener("scroll", hideBar, { passive: true });
  window.addEventListener("resize", hideBar, { passive: true });
  window.addEventListener("hashchange", hideBar);
}

function wrapQuoteInTextNodes(scopeEl, needle) {
  const cleanNeedle = normalizeSpaces(needle).toLowerCase();
  if (!cleanNeedle || cleanNeedle.length < 4) return null;

  // Se o trecho já estiver dentro de um grifo salvo pelo usuário, pulsa o <mark> existente sem aninhar
  const existingMarks = scopeEl.querySelectorAll("mark.codex-hl");
  for (const mark of existingMarks) {
    const markText = normalizeSpaces(mark.textContent || "").toLowerCase();
    if (!markText) continue;
    if (markText.includes(cleanNeedle) || (markText.length >= 6 && cleanNeedle.includes(markText))) {
      mark.classList.add("shared-quote-pulse");
      return mark;
    }
  }

  const walker = document.createTreeWalker(scopeEl, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      const parent = node.parentElement;
      if (!parent) return NodeFilter.FILTER_REJECT;
      if (parent.closest("button, script, style, .source-para-num, .shared-quote-banner, mark.codex-hl, mark.shared-quote-highlight")) {
        return NodeFilter.FILTER_REJECT;
      }
      return node.nodeValue && node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
    },
  });

  let node;
  while ((node = walker.nextNode())) {
    const raw = node.nodeValue;
    const low = raw.toLowerCase();
    const directIdx = low.indexOf(cleanNeedle);
    if (directIdx >= 0) {
      try {
        const range = document.createRange();
        range.setStart(node, directIdx);
        range.setEnd(node, directIdx + cleanNeedle.length);
        const mark = document.createElement("mark");
        mark.className = "shared-quote-highlight";
        range.surroundContents(mark);
        return mark;
      } catch (_) {
        return null;
      }
    }
  }

  // Fallback tolerante a espaços/quebras diferentes dentro de um único nó de texto
  const escaped = cleanNeedle
    .replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
    .replace(/\s+/g, "\\s+");
  let regex;
  try {
    regex = new RegExp(escaped, "i");
  } catch (_) {
    return null;
  }
  const walker2 = document.createTreeWalker(scopeEl, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      const parent = node.parentElement;
      if (!parent || parent.closest("button, script, style, .source-para-num, .shared-quote-banner, mark.codex-hl, mark.shared-quote-highlight")) {
        return NodeFilter.FILTER_REJECT;
      }
      return node.nodeValue && node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
    },
  });
  while ((node = walker2.nextNode())) {
    const m = regex.exec(node.nodeValue);
    if (m) {
      try {
        const range = document.createRange();
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        const mark = document.createElement("mark");
        mark.className = "shared-quote-highlight";
        range.surroundContents(mark);
        return mark;
      } catch (_) {
        return null;
      }
    }
  }

  return null;
}

export function applySharedQuoteHighlight(container, shareTarget) {
  if (!container || !shareTarget) return false;
  const paraIdx =
    typeof shareTarget.paraIdx === "number" && Number.isInteger(shareTarget.paraIdx)
      ? shareTarget.paraIdx
      : null;
  const quote = normalizeSpaces(shareTarget.quote || "");
  if (paraIdx === null && !quote) return false;

  const paraEl = paraIdx !== null ? container.querySelector(`[data-item-idx="${paraIdx}"]`) : null;
  const scopeEl = paraEl || container;

  let highlightedEl = null;
  if (quote) {
    highlightedEl = wrapQuoteInTextNodes(scopeEl, quote);
    if (!highlightedEl && paraEl) {
      highlightedEl = wrapQuoteInTextNodes(container, quote);
    }
  }
  if (!highlightedEl && paraEl) {
    paraEl.classList.add("shared-para-highlight");
    highlightedEl = paraEl;
  } else if (highlightedEl && paraEl && highlightedEl !== paraEl) {
    paraEl.classList.add("shared-para-highlight");
  }

  // Banner discreto de contexto compartilhado
  container.querySelector(".shared-quote-banner")?.remove();
  const banner = document.createElement("div");
  banner.className = "shared-quote-banner";
  banner.setAttribute("role", "status");
  const displayText = quote
    ? `“${truncateAtWord(quote, 120)}${quote.length > 120 ? "…" : ""}”`
    : `Parágrafo §${(paraIdx ?? 0) + 1}`;
  banner.innerHTML = `
    <div class="shared-quote-banner-text">
      <strong>Trecho compartilhado:</strong> <span>${escapeHtml(displayText)}</span>
    </div>
    <div class="shared-quote-banner-actions">
      ${highlightedEl ? `<button type="button" class="btn btn-primary btn-sm" data-sq-jump>Ver destaque ↓</button>` : ""}
      <button type="button" class="btn btn-ghost btn-sm" data-sq-close>Fechar</button>
    </div>
  `;
  container.prepend(banner);

  const scrollTarget = () => {
    highlightedEl?.scrollIntoView({ behavior: "smooth", block: "center" });
  };
  banner.querySelector("[data-sq-jump]")?.addEventListener("click", scrollTarget);
  banner.querySelector("[data-sq-close]")?.addEventListener("click", () => {
    banner.remove();
    container.querySelectorAll(".shared-para-highlight").forEach((el) => el.classList.remove("shared-para-highlight"));
    container.querySelectorAll("mark.codex-hl.shared-quote-pulse").forEach((el) => el.classList.remove("shared-quote-pulse"));
    container.querySelectorAll("mark.shared-quote-highlight").forEach((mark) => {
      const parent = mark.parentNode;
      if (parent) {
        parent.replaceChild(document.createTextNode(mark.textContent || ""), mark);
        parent.normalize();
      }
    });
    const cleanHash = window.location.hash.split("?")[0];
    if (window.location.hash !== cleanHash) {
      try {
        history.replaceState(null, "", cleanHash);
      } catch (_) {}
    }
  });

  if (highlightedEl) {
    requestAnimationFrame(() => setTimeout(scrollTarget, 80));
  }
  return Boolean(highlightedEl);
}

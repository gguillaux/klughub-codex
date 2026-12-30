// Sistema leve e seguro de highlights (grifos) com nota opcional para a Leitura Integral Bilíngue

import { escapeHtml } from "./markdown.js";

const STORAGE_KEY = "klughub-codex-highlights-v1";
const MAX_BACKUP_BYTES = 1024 * 1024; // 1 MB
const MAX_HIGHLIGHTS = 2000;
const MAX_QUOTE_LEN = 1200;
const MAX_NOTE_LEN = 600;

export const HIGHLIGHT_COLORS = [
  { id: "amber", label: "Âmbar" },
  { id: "sage", label: "Sálvia" },
  { id: "indigo", label: "Índigo" },
];

const VALID_COLORS = new Set(HIGHLIGHT_COLORS.map((c) => c.id));
const VALID_COLS = new Set(["pt", "orig"]);

function normalizeColor(color) {
  return VALID_COLORS.has(color) ? color : "amber";
}

function makeHighlightId() {
  return `hl_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`;
}

function clampText(str, maxLen) {
  return String(str || "").trim().slice(0, maxLen);
}

function sanitizeHighlightRecord(raw) {
  if (!raw || typeof raw !== "object") return null;
  const workSlug = String(raw.workSlug || "").trim();
  const sectionId = String(raw.sectionId || "").trim();
  const paraIdx = Number(raw.paraIdx);
  const start = Number(raw.start);
  const end = Number(raw.end);
  const column = VALID_COLS.has(raw.column) ? raw.column : "pt";
  if (!workSlug || !sectionId || !/^[a-z0-9-]+$/i.test(workSlug)) return null;
  if (!Number.isInteger(paraIdx) || paraIdx < 0) return null;
  if (!Number.isInteger(start) || !Number.isInteger(end) || start < 0 || end <= start) return null;
  const quote = clampText(raw.quote, MAX_QUOTE_LEN);
  if (!quote) return null;
  return {
    id: typeof raw.id === "string" && /^hl_[a-z0-9_]+$/i.test(raw.id) ? raw.id : makeHighlightId(),
    workSlug,
    workTitle: clampText(raw.workTitle || workSlug, 160),
    authorName: clampText(raw.authorName || "", 120),
    sectionId,
    sectionTitle: clampText(raw.sectionTitle || "", 180),
    paraIdx,
    column,
    start,
    end,
    quote,
    color: normalizeColor(raw.color),
    note: clampText(raw.note || "", MAX_NOTE_LEN),
    createdAt: Number.isFinite(Number(raw.createdAt)) ? Number(raw.createdAt) : Date.now(),
  };
}

export function getHighlights() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed
      .map(sanitizeHighlightRecord)
      .filter(Boolean)
      .sort((a, b) => (b.createdAt || 0) - (a.createdAt || 0));
  } catch (_) {
    return [];
  }
}

function saveHighlights(list, meta = {}) {
  const safe = list.slice(0, MAX_HIGHLIGHTS);
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(safe));
  } catch (_) {}
  window.dispatchEvent(
    new CustomEvent("codex:highlights-changed", {
      detail: { count: safe.length, ...meta },
    })
  );
}

export function getHighlightsForSection(workSlug, sectionId) {
  if (!workSlug || !sectionId) return [];
  return getHighlights().filter((h) => h.workSlug === workSlug && h.sectionId === sectionId);
}

export function getHighlightsForCell(workSlug, sectionId, paraIdx, column) {
  if (!workSlug || !sectionId) return [];
  return getHighlights().filter(
    (h) =>
      h.workSlug === workSlug &&
      h.sectionId === sectionId &&
      h.paraIdx === paraIdx &&
      h.column === column
  );
}

export function addHighlight(input) {
  const record = sanitizeHighlightRecord({
    ...input,
    id: makeHighlightId(),
    createdAt: Date.now(),
  });
  if (!record) return null;

  const list = getHighlights();
  const existingIdx = list.findIndex(
    (h) =>
      h.workSlug === record.workSlug &&
      h.sectionId === record.sectionId &&
      h.paraIdx === record.paraIdx &&
      h.column === record.column &&
      h.start === record.start &&
      h.end === record.end
  );
  if (existingIdx >= 0) {
    list[existingIdx] = {
      ...list[existingIdx],
      color: record.color,
      quote: record.quote,
    };
    saveHighlights(list, {
      action: "update",
      workSlug: record.workSlug,
      sectionId: record.sectionId,
      paraIdx: record.paraIdx,
      column: record.column,
    });
    return list[existingIdx];
  }

  list.unshift(record);
  saveHighlights(list, {
    action: "add",
    workSlug: record.workSlug,
    sectionId: record.sectionId,
    paraIdx: record.paraIdx,
    column: record.column,
  });
  return record;
}

export function updateHighlight(id, patch = {}) {
  const list = getHighlights();
  const idx = list.findIndex((h) => h.id === id);
  if (idx < 0) return null;
  const cur = list[idx];
  const next = {
    ...cur,
    color: patch.color !== undefined ? normalizeColor(patch.color) : cur.color,
    note: patch.note !== undefined ? clampText(patch.note, MAX_NOTE_LEN) : cur.note,
  };
  list[idx] = next;
  saveHighlights(list, {
    action: "update",
    workSlug: cur.workSlug,
    sectionId: cur.sectionId,
    paraIdx: cur.paraIdx,
    column: cur.column,
  });
  return next;
}

export function removeHighlight(id) {
  const list = getHighlights();
  const target = list.find((h) => h.id === id);
  if (!target) return false;
  const next = list.filter((h) => h.id !== id);
  saveHighlights(next, {
    action: "remove",
    workSlug: target.workSlug,
    sectionId: target.sectionId,
    paraIdx: target.paraIdx,
    column: target.column,
  });
  return true;
}

export function clearHighlights() {
  saveHighlights([], { action: "clear" });
}

/**
 * Renderização por fatiamento de string pura (anti-XSS, zero Range.surroundContents bugs).
 * Sobreposições são resolvidas mantendo sempre offsets válidos em relação ao texto original.
 */
export function renderHighlightedText(rawText, cellHighlights) {
  const text = String(rawText || "");
  if (!Array.isArray(cellHighlights) || cellHighlights.length === 0 || !text) {
    return escapeHtml(text);
  }

  const len = text.length;
  const valid = cellHighlights
    .filter((h) => h && Number.isInteger(h.start) && Number.isInteger(h.end))
    .map((h) => ({
      ...h,
      start: Math.max(0, Math.min(len, h.start)),
      end: Math.max(0, Math.min(len, h.end)),
    }))
    .filter((h) => h.end > h.start)
    .sort((a, b) => a.start - b.start || (b.createdAt || 0) - (a.createdAt || 0));

  if (!valid.length) return escapeHtml(text);

  let html = "";
  let cursor = 0;
  for (const h of valid) {
    if (h.end <= cursor) continue;
    const s = Math.max(h.start, cursor);
    const e = h.end;
    if (s > cursor) {
      html += escapeHtml(text.slice(cursor, s));
    }
    const col = normalizeColor(h.color);
    const titleText = h.note ? `Nota: ${h.note} (clique para editar)` : "Grifo salvo (clique para editar)";
    const noteDot = h.note ? `<span class="codex-hl-note-dot" aria-hidden="true"></span>` : "";
    html += `<mark class="codex-hl codex-hl-${col}" data-hl-id="${escapeHtml(h.id)}" tabindex="0" role="button" title="${escapeHtml(titleText)}">${escapeHtml(text.slice(s, e))}${noteDot}</mark>`;
    cursor = e;
  }
  if (cursor < len) {
    html += escapeHtml(text.slice(cursor));
  }
  return html;
}

export function buildHighlightDeepHash(h) {
  const shortQ = String(h.quote || "").replace(/\s+/g, " ").trim().slice(0, 120);
  const params = new URLSearchParams();
  params.set("p", String(h.paraIdx));
  if (shortQ) params.set("q", shortQ);
  return `#/obra/${encodeURIComponent(h.workSlug)}/integral/${encodeURIComponent(h.sectionId)}?${params.toString()}`;
}

export function exportHighlightsMarkdown(items = getHighlights()) {
  const dateStr = new Date().toLocaleDateString("pt-BR");
  const lines = [
    "# Meus Grifos (Leitura Integral) — Klughub Codex",
    "",
    `Exportado em ${dateStr} · ${items.length} ${items.length === 1 ? "grifo" : "grifos"}.`,
    "",
  ];

  const baseUrl = `${window.location.origin}${window.location.pathname}`;
  const groups = new Map();
  for (const h of items) {
    const k = h.workSlug;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(h);
  }

  for (const [, list] of groups) {
    const first = list[0];
    lines.push(`## ${first.workTitle}${first.authorName ? ` — ${first.authorName}` : ""}`);
    lines.push("");
    for (const h of list) {
      const colLabel = h.column === "orig" ? "Original" : "PT-BR";
      const colorName = HIGHLIGHT_COLORS.find((c) => c.id === h.color)?.label || "Âmbar";
      const link = `${baseUrl}${buildHighlightDeepHash(h)}`;
      lines.push(`> ${h.quote}`);
      lines.push("");
      if (h.note) {
        lines.push(`*Nota:* ${h.note}`);
        lines.push("");
      }
      lines.push(`— ${h.sectionTitle || h.sectionId} · §${h.paraIdx + 1} · ${colLabel} · [${colorName}] · [Abrir passagem](${link})`);
      lines.push("");
    }
    lines.push("---");
    lines.push("");
  }

  return lines.join("\n");
}

export function exportHighlightsBackupJson() {
  return JSON.stringify(
    {
      format: "klughub-codex-highlights",
      version: 1,
      exportedAt: new Date().toISOString(),
      highlights: getHighlights(),
    },
    null,
    2
  );
}

export function importHighlightsBackupJson(rawText) {
  if (typeof rawText !== "string" || rawText.length === 0) {
    return { ok: false, error: "Arquivo vazio." };
  }
  if (rawText.length > MAX_BACKUP_BYTES) {
    return { ok: false, error: "Arquivo acima do limite de 1 MB." };
  }
  let parsed;
  try {
    parsed = JSON.parse(rawText);
  } catch (_) {
    return { ok: false, error: "JSON inválido." };
  }
  const arr = Array.isArray(parsed) ? parsed : Array.isArray(parsed?.highlights) ? parsed.highlights : null;
  if (!arr) {
    return { ok: false, error: "Formato de backup não reconhecido." };
  }
  if (arr.length > MAX_HIGHLIGHTS) {
    return { ok: false, error: `Limite máximo de ${MAX_HIGHLIGHTS} grifos excedido.` };
  }

  const current = getHighlights();
  const seenKeys = new Set(
    current.map((h) => `${h.workSlug}|${h.sectionId}|${h.paraIdx}|${h.column}|${h.start}|${h.end}`)
  );

  let added = 0;
  for (const item of arr) {
    const clean = sanitizeHighlightRecord(item);
    if (!clean) continue;
    const key = `${clean.workSlug}|${clean.sectionId}|${clean.paraIdx}|${clean.column}|${clean.start}|${clean.end}`;
    if (seenKeys.has(key)) continue;
    seenKeys.add(key);
    current.unshift(clean);
    added++;
  }
  if (added > 0) {
    saveHighlights(current, { action: "import" });
  }
  return { ok: true, added, total: current.length };
}

export function initHighlightPopover({ onShare = null } = {}) {
  if (document.getElementById("highlight-edit-popover")) return;

  const pop = document.createElement("div");
  pop.id = "highlight-edit-popover";
  pop.className = "highlight-popover";
  pop.setAttribute("role", "dialog");
  pop.setAttribute("aria-label", "Editar grifo");
  pop.hidden = true;
  pop.innerHTML = `
    <div class="hl-pop-row">
      <div class="hl-pop-colors" role="group" aria-label="Cor do grifo">
        ${HIGHLIGHT_COLORS.map(
          (c) =>
            `<button type="button" class="hl-swatch hl-swatch-${c.id}" data-hl-set-color="${c.id}" aria-label="Cor ${escapeHtml(c.label)}" title="${escapeHtml(c.label)}"></button>`
        ).join("")}
      </div>
      <div class="hl-pop-actions">
        <button type="button" class="hl-pop-btn" data-hl-share title="Compartilhar trecho">Compartilhar</button>
        <button type="button" class="hl-pop-btn hl-pop-danger" data-hl-delete title="Remover grifo">Apagar</button>
      </div>
    </div>
    <div class="hl-pop-note-wrap">
      <textarea id="hl-pop-note" class="hl-pop-note" rows="2" maxlength="${MAX_NOTE_LEN}" placeholder="Adicionar nota pessoal (opcional)…"></textarea>
      <div class="hl-pop-note-foot">
        <button type="button" class="btn btn-primary btn-sm" data-hl-save-note>Salvar nota</button>
        <button type="button" class="btn btn-ghost btn-sm" data-hl-close>Fechar</button>
      </div>
    </div>
  `;
  document.body.appendChild(pop);

  const noteInput = pop.querySelector("#hl-pop-note");
  let activeId = null;

  function hidePop() {
    pop.hidden = true;
    activeId = null;
  }

  function openForMark(markEl) {
    const id = markEl.dataset.hlId;
    const h = getHighlights().find((item) => item.id === id);
    if (!h) return;
    activeId = id;
    noteInput.value = h.note || "";
    pop.querySelectorAll("[data-hl-set-color]").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.hlSetColor === h.color);
      btn.setAttribute("aria-pressed", String(btn.dataset.hlSetColor === h.color));
    });

    const rect = markEl.getBoundingClientRect();
    pop.hidden = false;
    const popW = pop.offsetWidth || 290;
    const popH = pop.offsetHeight || 135;
    let top = rect.bottom + 8;
    if (top + popH > window.innerHeight - 12) {
      top = Math.max(12, rect.top - popH - 8);
    }
    let left = rect.left + rect.width / 2 - popW / 2;
    left = Math.max(12, Math.min(window.innerWidth - popW - 12, left));
    pop.style.top = `${Math.round(top)}px`;
    pop.style.left = `${Math.round(left)}px`;
  }

  document.addEventListener("click", (e) => {
    const mark = e.target.closest?.("mark.codex-hl[data-hl-id]");
    if (mark) {
      e.preventDefault();
      e.stopPropagation();
      openForMark(mark);
      return;
    }
    if (!pop.hidden && !pop.contains(e.target)) {
      hidePop();
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !pop.hidden) {
      hidePop();
      return;
    }
    if ((e.key === "Enter" || e.key === " ") && e.target.matches?.("mark.codex-hl[data-hl-id]")) {
      e.preventDefault();
      openForMark(e.target);
    }
  });

  pop.querySelectorAll("[data-hl-set-color]").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!activeId) return;
      const color = btn.dataset.hlSetColor;
      updateHighlight(activeId, { color });
      pop.querySelectorAll("[data-hl-set-color]").forEach((b) => {
        b.classList.toggle("is-active", b.dataset.hlSetColor === color);
        b.setAttribute("aria-pressed", String(b.dataset.hlSetColor === color));
      });
    });
  });

  pop.querySelector("[data-hl-save-note]")?.addEventListener("click", () => {
    if (!activeId) return;
    updateHighlight(activeId, { note: noteInput.value });
    hidePop();
  });

  pop.querySelector("[data-hl-delete]")?.addEventListener("click", () => {
    if (!activeId) return;
    removeHighlight(activeId);
    hidePop();
  });

  pop.querySelector("[data-hl-share]")?.addEventListener("click", () => {
    if (!activeId) return;
    const h = getHighlights().find((item) => item.id === activeId);
    hidePop();
    if (h && typeof onShare === "function") onShare(h);
  });

  pop.querySelector("[data-hl-close]")?.addEventListener("click", hidePop);
  window.addEventListener("scroll", () => {
    if (!pop.hidden) hidePop();
  }, { passive: true });
}

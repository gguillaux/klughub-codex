// Parser Markdown seguro para o Klughub Codex
// Escapa HTML bruto antes de formatar, valida URLs, gera IDs para o TOC,
// suporta callouts (> [!CONCEITO]), referências [[termo]] e slots :::diagram id:::

export function escapeHtml(str = "") {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function slugify(text) {
  return String(text)
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, "")
    .trim()
    .replace(/\s+/g, "-")
    .slice(0, 64) || "secao";
}

function sanitizeUrl(rawUrl) {
  const url = rawUrl.trim();
  if (url.startsWith("#") || url.startsWith("./") || url.startsWith("../")) {
    return escapeHtml(url);
  }
  try {
    const parsed = new URL(url, window.location.href);
    if (parsed.protocol === "http:" || parsed.protocol === "https:") {
      return escapeHtml(parsed.href);
    }
  } catch (_) {}
  return "#";
}

export function formatInline(rawText) {
  // 1) Protege código inline com placeholders
  const codeTokens = [];
  let text = escapeHtml(rawText).replace(/`([^`]+)`/g, (_, code) => {
    const idx = codeTokens.push(`<code>${code}</code>`) - 1;
    return `\u0000CODE${idx}\u0000`;
  });

  // 2) Links Markdown [label](url)
  text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, url) => {
    const safeUrl = sanitizeUrl(url.replace(/&amp;/g, "&"));
    const isExt = /^https?:\/\//i.test(safeUrl);
    const attrs = isExt ? ' target="_blank" rel="noopener noreferrer"' : "";
    return `<a href="${safeUrl}"${attrs}>${label}</a>`;
  });

  // 3) Referências do Glossário [[termo]] ou [[termo|rótulo]]
  // Suporta também \| escapado dentro de tabelas Markdown
  text = text.replace(/\[\[([a-z0-9_-]+)(?:\\?\|([^\]]+))?\]\]/gi, (_, id, label) => {
    const cleanId = escapeHtml(id.toLowerCase());
    const textLabel = label ? label.trim() : id;
    return `<button type="button" class="glossary-ref" data-term="${cleanId}">${textLabel}</button>`;
  });

  // 4) Negrito e itálico
  text = text.replace(/\*\*\*([^*]+)\*\*\*/g, "<strong><em>$1</em></strong>");
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*([^*]+)\*/g, "<em>$1</em>");

  // 5) Restaura código inline
  text = text.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => codeTokens[Number(i)]);
  return text;
}

function splitTableRow(line) {
  let inner = line.trim();
  if (inner.startsWith("|")) inner = inner.slice(1);
  if (inner.endsWith("|")) inner = inner.slice(0, -1);
  const cells = [];
  let current = "";
  for (let i = 0; i < inner.length; i++) {
    if (inner[i] === "\\" && inner[i + 1] === "|") {
      current += "|";
      i++;
    } else if (inner[i] === "|") {
      cells.push(current.trim());
      current = "";
    } else {
      current += inner[i];
    }
  }
  cells.push(current.trim());
  return cells;
}

const CALLOUT_LABELS = {
  CONCEITO: { cls: "conceito", label: "Conceito-Chave" },
  KLUGHUB: { cls: "klughub", label: "Conexão Klughub" },
  NOTA: { cls: "nota", label: "Nota Editorial" },
  CITACAO: { cls: "citacao", label: "Citação" },
  "CITAÇÃO": { cls: "citacao", label: "Citação" },
};

export function parseMarkdown(md) {
  const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
  const html = [];
  const toc = [];
  const diagrams = [];
  const seenIds = new Set();

  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i++;
      continue;
    }

    // Bloco de código cercado (```lang ... ```)
    const fenceMatch = trimmed.match(/^```([a-z0-9_-]*)\s*$/i);
    if (fenceMatch) {
      const lang = escapeHtml(fenceMatch[1] || "");
      i++;
      const codeLines = [];
      while (i < lines.length && !/^```\s*$/.test(lines[i].trim())) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < lines.length) i++;
      const langAttr = lang ? ` class="language-${lang}"` : "";
      html.push(`<pre class="code-block"><code${langAttr}>${escapeHtml(codeLines.join("\n"))}</code></pre>`);
      continue;
    }

    // Linha horizontal (--- ou ***)
    if (/^(?:---+|\*\*\*+)\s*$/.test(trimmed)) {
      html.push(`<hr class="prose-hr" />`);
      i++;
      continue;
    }

    // Slot de diagrama interativo: :::diagram id::: (aceita também sem ::: final)
    const diagMatch = trimmed.match(/^:::diagram\s+([a-z0-9-]+)(?:\s*:::\s*)?$/i);
    if (diagMatch) {
      const id = diagMatch[1];
      diagrams.push(id);
      html.push(`<div class="diagram-slot" data-diagram="${escapeHtml(id)}"></div>`);
      i++;
      continue;
    }

    // Cabeçalhos
    const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (hMatch) {
      const level = hMatch[1].length;
      const rawTitle = hMatch[2].trim();
      const plainTitle = rawTitle.replace(/\[\[([a-z0-9_-]+)(?:\\?\|([^\]]+))?\]\]/gi, (_, tid, lbl) => lbl || tid).replace(/[*_`]/g, "");
      let id = slugify(plainTitle);
      let counter = 2;
      while (seenIds.has(id)) {
        id = `${slugify(plainTitle)}-${counter++}`;
      }
      seenIds.add(id);
      if (level === 2 || level === 3) {
        toc.push({ id, title: plainTitle, depth: level });
      }
      html.push(`<h${level} id="${id}">${formatInline(rawTitle)}</h${level}>`);
      i++;
      continue;
    }

    // Citação / Callout (> [!TIPO] Título opcional)
    if (trimmed.startsWith(">")) {
      const quoteLines = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        quoteLines.push(lines[i].trim().replace(/^>\s?/, ""));
        i++;
      }
      const first = quoteLines[0] || "";
      const calloutMatch = first.match(/^\[!([A-ZÀ-Ú]+)\]\s*(.*)$/);
      if (calloutMatch && CALLOUT_LABELS[calloutMatch[1]]) {
        const meta = CALLOUT_LABELS[calloutMatch[1]];
        const title = calloutMatch[2].trim() || meta.label;
        const bodyMd = quoteLines.slice(1).join("\n");
        const inner = parseMarkdown(bodyMd).html;
        html.push(
          `<aside class="callout ${meta.cls}" role="note">
            <div class="callout-title">${escapeHtml(title)}</div>
            <div class="callout-body">${inner}</div>
          </aside>`
        );
      } else {
        const inner = parseMarkdown(quoteLines.join("\n")).html;
        html.push(`<blockquote>${inner}</blockquote>`);
      }
      continue;
    }

    // Tabela GFM
    if (trimmed.includes("|") && i + 1 < lines.length && /^\|?[\s:-]+\|[\s|:-]+\|?$/.test(lines[i + 1].trim())) {
      const headers = splitTableRow(trimmed);
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().includes("|") && lines[i].trim() !== "") {
        rows.push(splitTableRow(lines[i]));
        i++;
      }
      const thead = headers.map((h) => `<th>${formatInline(h)}</th>`).join("");
      const tbody = rows
        .map((r) => `<tr>${headers.map((_, ci) => `<td>${formatInline(r[ci] || "")}</td>`).join("")}</tr>`)
        .join("");
      html.push(`<div class="table-wrap"><table><thead><tr>${thead}</tr></thead><tbody>${tbody}</tbody></table></div>`);
      continue;
    }

    // Lista não ordenada
    if (/^[-*]\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^[-*]\s+/.test(lines[i].trim())) {
        items.push(`<li>${formatInline(lines[i].trim().replace(/^[-*]\s+/, ""))}</li>`);
        i++;
      }
      html.push(`<ul>${items.join("")}</ul>`);
      continue;
    }

    // Lista ordenada
    if (/^\d+\.\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^\d+\.\s+/.test(lines[i].trim())) {
        items.push(`<li>${formatInline(lines[i].trim().replace(/^\d+\.\s+/, ""))}</li>`);
        i++;
      }
      html.push(`<ol>${items.join("")}</ol>`);
      continue;
    }

    // Parágrafo comum
    const paraLines = [];
    while (
      i < lines.length &&
      lines[i].trim() !== "" &&
      !lines[i].trim().startsWith("#") &&
      !lines[i].trim().startsWith(">") &&
      !lines[i].trim().startsWith(":::diagram") &&
      !lines[i].trim().startsWith("```") &&
      !/^(?:---+|\*\*\*+)\s*$/.test(lines[i].trim()) &&
      !/^[-*]\s+/.test(lines[i].trim()) &&
      !/^\d+\.\s+/.test(lines[i].trim())
    ) {
      paraLines.push(lines[i].trim());
      i++;
    }
    if (paraLines.length === 0) {
      paraLines.push(lines[i].trim());
      i++;
    }
    html.push(`<p>${formatInline(paraLines.join(" "))}</p>`);
  }

  return { html: html.join("\n"), toc, diagrams };
}

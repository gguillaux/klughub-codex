// Diagrama Interativo: A Balança "Que Sais-Je?" & Mapa dos Ensaios — Michel de Montaigne

import { escapeHtml } from "../markdown.js";

const POSITIONS = [
  {
    id: "dogmatico",
    label: "Dogmatismo",
    color: "#9e3b2e",
    verdict: "“Eu sei com certeza absoluta.”",
    desc: "Presume que a razão humana já encontrou a verdade definitiva sobre o ser e os costumes — esquecendo a diversidade histórica e a falibilidade dos sentidos.",
  },
  {
    id: "pirronico",
    label: "Ceticismo Pirrônico (Que sais-je?)",
    color: "#8b5a2b",
    verdict: "“Que sei eu?” (Suspensão / Épochè)",
    desc: "A divisa gravada por Montaigne em sua medalha: suspende o juízo diante das pretensões absolutas e usa a dúvida como remédio contra a arrogância e o fanatismo.",
  },
  {
    id: "humanista",
    label: "Sabedoria do Ensaio",
    color: "#2e6b62",
    verdict: "“Eu próprio sou a matéria de meu livro.”",
    desc: "A dúvida não paralisa: abre espaço para observar o costume (coutume), a amizade, a tolerância entre culturas e a arte prática de aprender a viver e morrer.",
  },
];

const ESSAYS = [
  { id: "I.20", book: "Livro I, cap. 20", title: "Que filosofar é aprender a morrer", note: "Diálogo estoico com Sêneca e Cícero sobre perder o medo da morte." },
  { id: "I.28", book: "Livro I, cap. 28", title: "Da amizade", note: "Homenagem a Étienne de La Boétie: 'porque era ele, porque era eu'." },
  { id: "I.31", book: "Livro I, cap. 31", title: "Dos canibais", note: "Relativização radical do eurocentrismo: 'cada um chama barbárie ao que não é de seu uso'." },
  { id: "II.12", book: "Livro II, cap. 12", title: "Apologia de Raymond Sebond", note: "O coração cético dos Essais — crítica à presunção da razão humana." },
  { id: "III.2", book: "Livro III, cap. 2", title: "Do arrependimento", note: "A forma mutável do eu: 'não pinto o ser, pinto a passagem'." },
  { id: "III.13", book: "Livro III, cap. 13", title: "Da experiência", note: "Síntese madura: aceitar a condição humana inteira, corpo e espírito." },
];

export function mountMontaigneBalanceDiagram(container) {
  let mode = "balance"; // "balance" | "essays"
  let activePos = "pirronico";
  let activeEssay = 0;

  function render() {
    const pos = POSITIONS.find((p) => p.id === activePos) || POSITIONS[1];
    const es = ESSAYS[activeEssay];
    const tilt = activePos === "dogmatico" ? -12 : activePos === "humanista" ? 12 : 0;

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Michel de Montaigne · 1580–1588</span>
            <h3>${mode === "balance" ? 'A Balança "Que Sais-Je?"' : "Mapa dos Grandes Ensaios"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="balance" aria-pressed="${mode === "balance"}">Balança</button>
            <button type="button" data-mode="essays" aria-pressed="${mode === "essays"}">Ensaios</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "balance"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.9rem;">
                  <svg viewBox="0 0 500 135" width="100%" style="max-width:520px; height:auto;" aria-hidden="true">
                    <line x1="250" y1="120" x2="250" y2="30" stroke="var(--border-strong)" stroke-width="3" />
                    <polygon points="222,124 278,124 260,112 240,112" fill="var(--border-strong)" />
                    <g transform="rotate(${tilt} 250 38)">
                      <line x1="95" y1="38" x2="405" y2="38" stroke="${pos.color}" stroke-width="3.5" stroke-linecap="round" />
                      <circle cx="95" cy="56" r="18" fill="color-mix(in srgb, #9e3b2e 20%, var(--bg-elevated))" stroke="#9e3b2e" stroke-width="2" />
                      <text x="95" y="60" text-anchor="middle" font-family="var(--font-mono)" font-size="8" font-weight="700" fill="#9e3b2e">DOGM.</text>
                      <circle cx="405" cy="56" r="18" fill="color-mix(in srgb, #2e6b62 20%, var(--bg-elevated))" stroke="#2e6b62" stroke-width="2" />
                      <text x="405" y="60" text-anchor="middle" font-family="var(--font-mono)" font-size="8" font-weight="700" fill="#2e6b62">ENSAIO</text>
                    </g>
                    <circle cx="250" cy="38" r="8" fill="${pos.color}" />
                    <text x="250" y="18" text-anchor="middle" font-family="var(--font-serif)" font-size="13" font-style="italic" fill="${pos.color}">Que sais-je?</text>
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.9rem;">
                  ${POSITIONS.map(
                    (item) => `<button type="button" class="btn btn-sm ${item.id === activePos ? "btn-primary" : "btn-secondary"}" data-pos="${item.id}">${escapeHtml(item.label)}</button>`
                  ).join("")}
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${pos.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.08rem; color:${pos.color};">${escapeHtml(pos.verdict)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(pos.desc)}</p>
                </div>
              `
              : `
                <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:0.45rem; margin-bottom:0.9rem;">
                  ${ESSAYS.map(
                    (item, idx) => `<button type="button" class="btn btn-sm ${idx === activeEssay ? "btn-primary" : "btn-secondary"}" data-eidx="${idx}">${escapeHtml(item.id)}</button>`
                  ).join("")}
                </div>
                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid #8b5a2b;">
                  <span style="font-family:var(--font-mono); font-size:0.68rem; color:#8b5a2b; font-weight:700;">${escapeHtml(es.book)}</span>
                  <h4 style="margin:0.25rem 0 0.35rem; font-family:var(--font-serif); font-size:1.12rem;">${escapeHtml(es.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(es.note)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.dataset.mode;
        render();
      });
    });
    container.querySelectorAll("[data-pos]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activePos = btn.dataset.pos;
        render();
      });
    });
    container.querySelectorAll("[data-eidx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeEssay = Number(btn.dataset.eidx);
        render();
      });
    });
  }

  render();
}

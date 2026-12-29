// Diagrama Interativo: O Uso do Tempo & As 3 Dimensões da Vida em Sêneca
// Lúcio Aneu Sêneca — De brevitate vitae & Cartas a Lucílio

import { escapeHtml } from "../markdown.js";

const DIMENSIONS = [
  { id: "passado", label: "Passado", pct: 40, color: "#4b6b52", desc: "É a única parte da vida segura e fora da fortuna: ninguém pode tomá-la de quem viveu com retidão e memória lúcida." },
  { id: "presente", label: "Presente", pct: 20, color: "#6b5038", desc: "Fugaz e decisivo: é onde agimos e reivindicamos a nós mesmos ('vindica te tibi', Carta 1)." },
  { id: "futuro", label: "Futuro", pct: 40, color: "#7a3e3e", desc: "Incerto e ansioso: quem adia viver desperdiça hoje esperando um amanhã que pode nunca chegar." },
];

export function mountSenecaTimeDiagram(container) {
  let active = "presente";
  let wastePct = 55;

  function render() {
    const dim = DIMENSIONS.find((d) => d.id === active) || DIMENSIONS[1];
    const lifePct = 100 - wastePct;

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Sêneca · Sobre a Brevidade da Vida &amp; Cartas a Lucílio</span>
            <h3>A Vida Não é Curta — Nós a Desperdiçamos</h3>
          </div>
        </div>

        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.9rem;">
            <svg viewBox="0 0 560 120" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Barra visual comparando tempo vivido e tempo desperdiçado em distrações">
              <text x="16" y="24" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="var(--text-muted)">COMO DISTRIBUÍMOS UMA VIDA (SIMULAÇÃO QUALITATIVA)</text>

              <rect x="16" y="38" width="${Math.round(5.28 * lifePct)}" height="38" rx="6" fill="#4b6b52" />
              <rect x="${16 + Math.round(5.28 * lifePct)}" y="38" width="${Math.round(5.28 * wastePct)}" height="38" rx="6" fill="#7a3e3e" opacity="0.82" />

              ${lifePct >= 18 ? `<text x="${16 + Math.round(2.64 * lifePct)}" y="61" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="#fff">Vida real: ${lifePct}%</text>` : ""}
              ${wastePct >= 20 ? `<text x="${16 + Math.round(5.28 * lifePct) + Math.round(2.64 * wastePct)}" y="61" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="#fff">Ocupações vazias: ${wastePct}%</text>` : ""}

              <text x="280" y="102" text-anchor="middle" font-family="var(--font-serif)" font-style="italic" font-size="11.5" fill="var(--text-secondary)">“Não recebemos uma vida curta, mas a tornamos curta.” — De brevitate vitae, I</text>
            </svg>
          </div>

          <label style="display:flex; align-items:center; gap:0.75rem; margin-bottom:1rem; font-size:0.86rem; color:var(--text-secondary);">
            <span>Distrações &amp; ocupações alheias:</span>
            <input type="range" min="10" max="85" step="5" value="${wastePct}" data-seneca-range style="flex:1;" />
            <strong style="font-family:var(--font-mono); min-width:3rem; text-align:right;">${wastePct}%</strong>
          </label>

          <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.85rem;">
            ${DIMENSIONS.map(
              (d) => `<button type="button" class="btn btn-sm ${d.id === active ? "btn-primary" : "btn-secondary"}" data-dim="${d.id}">${escapeHtml(d.label)}</button>`
            ).join("")}
          </div>

          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${dim.color};">
            <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">Tempo: ${escapeHtml(dim.label)}</h4>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(dim.desc)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelector("[data-seneca-range]")?.addEventListener("input", (e) => {
      wastePct = Number(e.target.value);
      render();
    });
    container.querySelectorAll("[data-dim]").forEach((btn) => {
      btn.addEventListener("click", () => { active = btn.dataset.dim; render(); });
    });
  }

  render();
}

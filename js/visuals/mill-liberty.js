// Diagrama Interativo: Princípio do Dano & Prazeres Superiores em John Stuart Mill
// Sobre a Liberdade (1859) & Utilitarismo (1861)

import { escapeHtml } from "../markdown.js";

const CASES = [
  { id: "opiniao", label: "Opinião impopular", zone: "protected", desc: "Protegida integralmente: silenciar uma opinião empobrece o debate até quando a opinião é falsa, pois impede a verdade de permanecer viva." },
  { id: "estilo", label: "Estilo de vida excêntrico", zone: "protected", desc: "Sem dano a terceiros, a esfera individual é soberana — antídoto direto contra a tirania da maioria." },
  { id: "fraude", label: "Fraude ou agressão física", zone: "limited", desc: "Aqui o Estado pode intervir legitimamente pelo Princípio do Dano: a única razão para restringir a liberdade é evitar prejuízo a outros." },
];

export function mountMillLibertyDiagram(container) {
  let mode = "harm"; // "harm" | "util"
  let activeCase = "opiniao";

  function render() {
    const c = CASES.find((x) => x.id === activeCase) || CASES[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">John Stuart Mill · 1859–1861</span>
            <h3>${mode === "harm" ? "Princípio do Dano (Sobre a Liberdade)" : "Prazeres Superiores × Inferiores (Utilitarismo)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Mill">
            <button type="button" data-mode="harm" aria-pressed="${mode === "harm"}">Princípio do Dano</button>
            <button type="button" data-mode="util" aria-pressed="${mode === "util"}">Utilitarismo Qualitativo</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "harm"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 150" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Esfera protegida da liberdade individual versus zona de dano a terceiros">
                    <circle cx="195" cy="75" r="62" fill="color-mix(in srgb, #5e466e 18%, var(--bg-subtle))" stroke="#5e466e" stroke-width="2.2" />
                    <text x="195" y="68" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#5e466e">ESFERA PRIVADA</text>
                    <text x="195" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text)">autonomia soberana</text>

                    <line x1="286" y1="20" x2="286" y2="130" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />

                    <circle cx="385" cy="75" r="56" fill="color-mix(in srgb, #9e3b2e 14%, var(--bg-subtle))" stroke="#9e3b2e" stroke-width="2" />
                    <text x="385" y="68" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#9e3b2e">DANO A TERCEIROS</text>
                    <text x="385" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text)">ação legítima da lei</text>
                  </svg>
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${CASES.map((x) => `<button type="button" class="btn btn-sm ${x.id === activeCase ? "btn-primary" : "btn-secondary"}" data-case="${x.id}">${escapeHtml(x.label)}</button>`).join("")}
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${c.zone === "protected" ? "#5e466e" : "#9e3b2e"};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${c.zone === "protected" ? "#5e466e" : "#9e3b2e"}; text-transform:uppercase; margin-bottom:0.2rem;">${c.zone === "protected" ? "Liberdade protegida" : "Intervenção legítima"}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(c.desc)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 140" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Comparação entre prazeres superiores intelectuais e inferiores sensoriais">
                    <rect x="20" y="20" width="520" height="44" rx="10" fill="color-mix(in srgb, #5e466e 20%, var(--bg-subtle))" stroke="#5e466e" stroke-width="2" />
                    <text x="280" y="47" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#5e466e">PRAZERES SUPERIORES — Intelecto · Ética · Imaginação · Dignidade</text>
                    <rect x="20" y="76" width="320" height="44" rx="10" fill="var(--bg-subtle)" stroke="#6b7280" stroke-width="1.5" />
                    <text x="180" y="103" text-anchor="middle" font-family="var(--font-mono)" font-size="9.3" font-weight="600" fill="var(--text-secondary)">PRAZERES INFERIORES — Meramente corporais</text>
                  </svg>
                </div>
                <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary); text-align:center;">
                  “É melhor ser um ser humano insatisfeito do que um porco satisfeito; melhor ser Sócrates insatisfeito do que um tolo satisfeito.” — <em>Utilitarismo</em>, Cap. II
                </p>
              `
          }
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.mode; render(); }));
    container.querySelectorAll("[data-case]").forEach((b) => b.addEventListener("click", () => { activeCase = b.dataset.case; render(); }));
  }
  render();
}

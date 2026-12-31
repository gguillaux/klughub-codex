// Diagrama Interativo: As 4 Dimensões da Alienação & a Práxis em Karl Marx
// Karl Marx — Manuscritos de 1844, Teses sobre Feuerbach (1845) & Manifesto Comunista (1848)

import { escapeHtml } from "../markdown.js";

const DIMS = [
  { id: "produto", title: "1. Do Produto", color: "#944038", desc: "O trabalhador produz objetos que se tornam uma potência estranha e hostil a ele: quanto mais riqueza cria, mais pobre e dependente se torna perante a mercadoria que fabricou." },
  { id: "ato", title: "2. Da Atividade", color: "#7a4444", desc: "O próprio trabalho deixa de ser expressão criativa e livre para tornar-se esforço externo, forçado e mortificante — o trabalhador só se sente em si fora do trabalho." },
  { id: "especie", title: "3. Do Ser Genérico", color: "#8e5138", desc: "A capacidade humana de transformar conscientemente a natureza em comunidade (Gattungswesen) é rebaixada a mero meio de sobrevivência biológica individual." },
  { id: "outro", title: "4. Do Outro", color: "#6b3f5e", desc: "Estranhado do produto, da atividade e da própria essência humana, o indivíduo passa a ver o outro como concorrente ou instrumento — e o capital se consolida na relação social." },
];

export function mountMarxAlienationPraxisDiagram(container) {
  let activeId = "produto";

  function render() {
    const current = DIMS.find((d) => d.id === activeId) || DIMS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Karl Marx · Manuscritos de 1844 & Teses sobre Feuerbach</span>
            <h3>As 4 Dimensões da Alienação & Práxis</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="As quatro dimensões do trabalho alienado segundo Karl Marx">
              ${DIMS.map((d, idx) => {
                const x = 14 + idx * 136;
                return `
                  <rect x="${x}" y="18" width="124" height="78" rx="10" fill="color-mix(in srgb, ${d.color} 15%, var(--bg-subtle))" stroke="${d.color}" stroke-width="${activeId === d.id ? "2.6" : "1.5"}" />
                  <text x="${x + 62}" y="48" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" font-weight="700" fill="${d.color}">${escapeHtml(d.title.toUpperCase())}</text>
                  <text x="${x + 62}" y="70" text-anchor="middle" font-family="var(--font-sans)" font-size="8.2" fill="var(--text-secondary)">${idx === 0 ? "Mercadoria" : idx === 1 ? "Processo" : idx === 2 ? "Gattungswesen" : "Relação social"}</text>
                `;
              }).join("")}
              <text x="280" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="8.3" fill="var(--text-muted)">Tese XI: “Os filósofos apenas interpretaram o mundo; o que importa é transformá-lo” (práxis)</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${DIMS.map((d) => `<button type="button" class="btn btn-sm ${d.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${d.id}">${escapeHtml(d.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc)}</p>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-item]").forEach((btn) =>
      btn.addEventListener("click", () => {
        activeId = btn.dataset.item;
        render();
      })
    );
  }
  render();
}

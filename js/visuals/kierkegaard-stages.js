// Diagrama Interativo: Os 3 Estádios da Existência em Søren Kierkegaard
// Søren Kierkegaard — Ou-Ou (1843) & Temor e Tremor (1843)

import { escapeHtml } from "../markdown.js";

const STAGES = [
  { id: "estetico", title: "Estádio Estético", sub: "Imediaticidade & Prazer", color: "#694c7a", desc: "Governado pelo desejo, pela novidade e pelo instante (ex.: Don Giovanni e o Sedutor de Ou-Ou). Ao fugir do tédio sem assumir compromissos duradouros, o esteta acaba no desespero vazio." },
  { id: "etico", title: "Estádio Ético", sub: "Dever & Universalidade", color: "#4f4678", desc: "Marcado pela escolha séria de si mesmo, pela responsabilidade no tempo e pela adesão às leis universais da moral (o Juiz Wilhelm em Ou-Ou). Oferece sentido e constância, mas ainda esbarra no limite da culpa humana." },
  { id: "religioso", title: "Estádio Religioso", sub: "Salto de Fé & Paradoxo", color: "#5c4d7d", desc: "Exige o salto de fé singular diante do paradoxo e do absurdo (Abraão em Temor e Tremor). A relação absoluta com Deus pode suspender teleologicamente a norma ética universal." },
];

export function mountKierkegaardStagesDiagram(container) {
  let activeId = "estetico";

  function render() {
    const current = STAGES.find((s) => s.id === activeId) || STAGES[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Søren Kierkegaard · Ou-Ou & Temor e Tremor (1843)</span>
            <h3>Os 3 Estádios da Existência</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Os três estádios da existência segundo Søren Kierkegaard">
              ${STAGES.map((s, idx) => {
                const x = 18 + idx * 184;
                const y = 34 - idx * 10;
                return `
                  <rect x="${x}" y="${y}" width="156" height="70" rx="10" fill="color-mix(in srgb, ${s.color} 15%, var(--bg-subtle))" stroke="${s.color}" stroke-width="${activeId === s.id ? "2.6" : "1.5"}" />
                  <text x="${x + 78}" y="${y + 28}" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="${s.color}">${escapeHtml(s.title.toUpperCase())}</text>
                  <text x="${x + 78}" y="${y + 49}" text-anchor="middle" font-family="var(--font-sans)" font-size="8.4" fill="var(--text-secondary)">${escapeHtml(s.sub)}</text>
                  ${idx < 2 ? `<text x="${x + 170}" y="${y + 38}" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">→</text>` : ""}
                `;
              }).join("")}
              <text x="280" y="121" text-anchor="middle" font-family="var(--font-mono)" font-size="8.2" fill="var(--text-muted)">A transição não é automática nem lógica: nasce da angústia, da decisão e do salto</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${STAGES.map((s) => `<button type="button" class="btn btn-sm ${s.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${s.id}">${escapeHtml(s.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)} · ${escapeHtml(current.sub)}</div>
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

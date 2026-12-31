// Diagrama Interativo: Os 4 Ídolos da Mente & Método Indutivo em Francis Bacon
// Francis Bacon — Novum Organum (1620) & Ensaios (1597–1625)

import { escapeHtml } from "../markdown.js";

const IDOLS = [
  { id: "tribo", title: "Ídolos da Tribo", color: "#8a5a2b", desc: "Vieses inatos à própria natureza humana: projetar ordem excessiva onde há caos, privilegiar exemplos que confirmam nossas crenças e ignorar contraexemplos." },
  { id: "caverna", title: "Ídolos da Caverna", color: "#7c5c2d", desc: "Preconceitos individuais nascidos da educação, do temperamento, das leituras e dos hábitos de cada pessoa — a 'caverna' particular de cada mente." },
  { id: "foro", title: "Ídolos do Foro", color: "#6e473b", desc: "Distorções produzidas pela linguagem e pelo comércio verbal: palavras vagas, ambíguas ou inventadas para coisas que não existem acabam governando o pensamento." },
  { id: "teatro", title: "Ídolos do Teatro", color: "#944038", desc: "Sistemas filosóficos e dogmas tradicionais aceitos por autoridade cega, como peças encenadas que constroem mundos imaginários em vez de investigar a natureza." },
];

export function mountBaconIdolsDiagram(container) {
  let activeId = "tribo";

  function render() {
    const current = IDOLS.find((i) => i.id === activeId) || IDOLS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Francis Bacon · Novum Organum (1620)</span>
            <h3>Os 4 Ídolos da Mente</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Os quatro ídolos da mente segundo Francis Bacon">
              ${IDOLS.map((id, idx) => {
                const x = 14 + idx * 136;
                return `
                  <rect x="${x}" y="18" width="124" height="78" rx="10" fill="color-mix(in srgb, ${id.color} 15%, var(--bg-subtle))" stroke="${id.color}" stroke-width="${activeId === id.id ? "2.6" : "1.5"}" />
                  <text x="${x + 62}" y="48" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="${id.color}">${escapeHtml(id.title.replace("Ídolos d", "D").toUpperCase())}</text>
                  <text x="${x + 62}" y="70" text-anchor="middle" font-family="var(--font-sans)" font-size="8.3" fill="var(--text-secondary)">${idx === 0 ? "Espécie humana" : idx === 1 ? "Hábito individual" : idx === 2 ? "Linguagem" : "Dogmas"}</text>
                `;
              }).join("")}
              <text x="280" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">“Saber é poder” — para comandar a natureza é preciso primeiro obedecê-la via indução</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${IDOLS.map((i) => `<button type="button" class="btn btn-sm ${i.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${i.id}">${escapeHtml(i.title)}</button>`).join("")}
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

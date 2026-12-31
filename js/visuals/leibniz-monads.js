// Diagrama Interativo: Mônadas, Harmonia Preestabelecida & Razão Suficiente em Leibniz
// Gottfried Wilhelm Leibniz — Monadologia (1714) & Discurso de Metafísica (1686)

import { escapeHtml } from "../markdown.js";

const PILLARS = [
  { id: "monadas", title: "Mônadas sem Janelas", color: "#34597c", desc: "Átomos metafísicos imateriais e indivisíveis: cada mônada é um ponto de força e percepção que não recebe influências causais mecânicas de fora, mas espelha todo o universo a partir de seu próprio ângulo." },
  { id: "harmonia", title: "Harmonia Preestabelecida", color: "#24527a", desc: "Como dois relógios perfeitos ajustados desde o início marcam a mesma hora sem se tocar, corpo e alma (e todas as mônadas entre si) evoluem em sincronia por criação racional divina." },
  { id: "razao", title: "Razão Suficiente", color: "#435585", desc: "Nada acontece sem que haja uma razão suficiente para ser assim e não de outro modo — fundamento tanto das verdades de fato quanto da pergunta última: 'Por que existe algo em vez de nada?'" },
];

export function mountLeibnizMonadsDiagram(container) {
  let activeId = "monadas";

  function render() {
    const current = PILLARS.find((p) => p.id === activeId) || PILLARS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">G. W. Leibniz · 1686–1714</span>
            <h3>Mônadas, Harmonia & Razão Suficiente</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 144" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Três pilares da metafísica das mônadas em Leibniz">
              <circle cx="115" cy="64" r="44" fill="color-mix(in srgb, #34597c 15%, var(--bg-subtle))" stroke="#34597c" stroke-width="${activeId === "monadas" ? "2.6" : "1.5"}" />
              <circle cx="115" cy="64" r="22" fill="none" stroke="#34597c" stroke-dasharray="3 3" opacity="0.7" />
              <circle cx="115" cy="64" r="4" fill="#34597c" />
              <text x="115" y="124" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#34597c">MÔNADAS</text>

              <circle cx="280" cy="64" r="44" fill="color-mix(in srgb, #24527a 15%, var(--bg-subtle))" stroke="#24527a" stroke-width="${activeId === "harmonia" ? "2.6" : "1.5"}" />
              <line x1="255" y1="64" x2="305" y2="64" stroke="#24527a" stroke-width="1.6" />
              <line x1="280" y1="39" x2="280" y2="89" stroke="#24527a" stroke-width="1.6" />
              <text x="280" y="124" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#24527a">HARMONIA</text>

              <circle cx="445" cy="64" r="44" fill="color-mix(in srgb, #435585 15%, var(--bg-subtle))" stroke="#435585" stroke-width="${activeId === "razao" ? "2.6" : "1.5"}" />
              <text x="445" y="68" text-anchor="middle" font-family="var(--font-serif)" font-size="18" font-weight="700" fill="#435585">∴</text>
              <text x="445" y="124" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#435585">RAZÃO SUFICIENTE</text>

              <line x1="162" y1="64" x2="233" y2="64" stroke="var(--text-muted)" stroke-width="1.4" stroke-dasharray="4 3" />
              <line x1="327" y1="64" x2="398" y2="64" stroke="var(--text-muted)" stroke-width="1.4" stroke-dasharray="4 3" />
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${PILLARS.map((p) => `<button type="button" class="btn btn-sm ${p.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${p.id}">${escapeHtml(p.title)}</button>`).join("")}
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

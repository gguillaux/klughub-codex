// Diagrama Interativo: Du mécanique plaqué sur du vivant — Henri Bergson, O Riso (1900)

import { escapeHtml } from "../markdown.js";

const ARCHETYPES = [
  {
    id: "tropeco",
    label: "Distração / Tropeço",
    rigidity: 72,
    category: "Cômico das Formas & Movimentos",
    desc: "Alguém corre na rua, tropeça e cai. Rimos não porque ele quis cair, mas pela rigidez mecânica involuntária: o corpo continuou o movimento por inércia, sem se adaptar elasticamente à pedra.",
  },
  {
    id: "mola",
    label: "Boneco de Mola",
    rigidity: 84,
    category: "Cômico de Situações (Repetição)",
    desc: "O efeito clássico de 'caixa com boneco de mola': você empurra uma ideia ou personagem para baixo e ele sempre salta de volta com a mesma frase ou gesto automático.",
  },
  {
    id: "bola-neve",
    label: "Bola de Neve",
    rigidity: 78,
    category: "Efeito em Cadeia",
    desc: "Um pequeno mal-entendido desencadeia reações automáticas crescentes até um desfecho desproporcional — como peças de dominó que caem sem consciência.",
  },
  {
    id: "inversao",
    label: "Inversão",
    rigidity: 65,
    category: "Inversão de Papéis",
    desc: "O ladrão roubado, o juiz julgado, o médico doente que ignora o próprio diagnóstico: uma simetria mecânica inverte subitamente uma cena viva.",
  },
  {
    id: "carater",
    label: "Caráter Rígido",
    rigidity: 92,
    category: "Cômico de Caráter (Molière)",
    desc: "O avarento, o pedante ou o burocrata que trata a vida inteira por uma fórmula fixa e fecha os olhos ao que é único no presente — o alvo clássico do riso como correção social.",
  },
];

export function mountComicMechanismDiagram(container) {
  let rigidity = 72;
  let activeId = "tropeco";

  function render() {
    const item = ARCHETYPES.find((a) => a.id === activeId) || ARCHETYPES[0];
    const t = rigidity / 100;
    const labelEstado =
      rigidity < 30
        ? "Elasticidade Viva (atenção plena e adaptação)"
        : rigidity < 60
        ? "Tensão Limítrofe (sinais de hábito rígido)"
        : "Efeito Cômico Forte (mecânico enxertado no vivo)";

    // Interpola a curva orgânica entre onda viva (t=0) e degraus quadrados rígidos (t=1)
    const amp = Math.round(32 * (1 - t * 0.4));
    const organicPath = `M 30 95 Q 85 ${95 - amp} 140 95 T 250 95 T 360 95 T 470 95`;
    const gearOpacity = Math.max(0.12, t).toFixed(2);

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">O Riso (1900) · Cap. I–III</span>
            <h3>O Mecânico Enxertado sobre o Vivo</h3>
          </div>
          <p class="diagram-sub">Compare a elasticidade da vida com a rigidez automática que desperta o riso social.</p>
        </div>

        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:1rem;">
            <svg viewBox="0 0 500 185" width="100%" style="max-width:520px; height:auto;" role="img" aria-label="Balança entre elasticidade viva e rigidez mecânica">
              <rect x="10" y="10" width="480" height="165" rx="12" fill="var(--bg-subtle)" stroke="var(--border)" />

              <!-- Curva orgânica (Vivo) -->
              <path d="${organicPath}" fill="none" stroke="var(--teal)" stroke-width="3.5" stroke-linecap="round" opacity="${(1 - t * 0.55).toFixed(2)}" />

              <!-- Blocos rígidos / engrenagens sobrepostas (Mecânico) -->
              <g opacity="${gearOpacity}">
                <rect x="65" y="65" width="52" height="58" rx="4" fill="color-mix(in srgb, var(--crimson) 24%, var(--bg-elevated))" stroke="var(--crimson)" stroke-width="2" />
                <line x1="65" y1="94" x2="117" y2="94" stroke="var(--crimson)" stroke-width="1.5" stroke-dasharray="4 3" />
                <rect x="224" y="65" width="52" height="58" rx="4" fill="color-mix(in srgb, var(--crimson) 24%, var(--bg-elevated))" stroke="var(--crimson)" stroke-width="2" />
                <line x1="250" y1="65" x2="250" y2="123" stroke="var(--crimson)" stroke-width="1.5" stroke-dasharray="4 3" />
                <rect x="383" y="65" width="52" height="58" rx="4" fill="color-mix(in srgb, var(--crimson) 24%, var(--bg-elevated))" stroke="var(--crimson)" stroke-width="2" />
                <circle cx="409" cy="94" r="10" fill="none" stroke="var(--crimson)" stroke-width="2" />
              </g>

              <!-- Legendas -->
              <text x="26" y="34" font-family="var(--font-mono)" font-size="10.5" fill="var(--teal)">VIVO (ELASTICIDADE)</text>
              <text x="474" y="34" text-anchor="end" font-family="var(--font-mono)" font-size="10.5" fill="var(--crimson)">MECÂNICO (RIGIDEZ)</text>
              <text x="250" y="156" text-anchor="middle" font-family="var(--font-mono)" font-size="11" font-weight="600" fill="var(--text)">${escapeHtml(labelEstado)}</text>
            </svg>
          </div>

          <div style="margin-bottom:1rem;">
            <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.74rem; color:var(--text-muted); margin-bottom:0.35rem;">
              <span>Fluidez Viva</span>
              <strong>Grau de Rigidez / Automatismo: ${rigidity}%</strong>
              <span>Caricatura Mecânica</span>
            </div>
            <input type="range" min="0" max="100" value="${rigidity}" data-role="rigidity-slider" aria-label="Grau de rigidez mecânica" style="width:100%;" />
          </div>

          <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
            ${ARCHETYPES.map(
              (a) => `
                <button type="button" class="btn btn-sm ${a.id === activeId ? "btn-primary" : "btn-secondary"}" data-arch="${a.id}">
                  ${escapeHtml(a.label)}
                </button>
              `
            ).join("")}
          </div>

          <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid var(--crimson);">
            <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--crimson); margin-bottom:0.25rem;">${escapeHtml(item.category)}</div>
            <h4 style="margin:0 0 0.4rem; font-family:var(--font-serif); font-size:1.12rem;">${escapeHtml(item.label)}</h4>
            <p style="margin:0; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(item.desc)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelector('[data-role="rigidity-slider"]')?.addEventListener("input", (e) => {
      rigidity = Number(e.target.value);
      render();
    });

    container.querySelectorAll("[data-arch]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeId = btn.dataset.arch;
        const found = ARCHETYPES.find((a) => a.id === activeId);
        if (found) rigidity = found.rigidity;
        render();
      });
    });
  }

  render();
}

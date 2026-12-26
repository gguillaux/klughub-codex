// Diagrama Interativo: Intuição, Sentimento & Individualidade — Friedrich Schleiermacher (1799–1800)

import { escapeHtml } from "../markdown.js";

const NODES = {
  intuicao: {
    id: "intuicao",
    label: "Intuição do Universo",
    german: "Anschauung des Universums",
    color: "#6c4f7d",
    desc: "A experiência originária de perceber o todo infinito agindo no particular finito — anterior a qualquer dogma, sistema metafísico ou código moral.",
    contrast: "Não é Metafísica (que especula e classifica o ser).",
    works: "Sobre a Religião (II Discurso, 1799)",
  },
  sentimento: {
    id: "sentimento",
    label: "Sentimento (Gefühl)",
    german: "Gefühl · Dependência Absoluta",
    color: "#2b4f7c",
    desc: "A ressonância íntima dessa intuição na consciência viva: cada indivíduo é afetado singularmente pelo infinito e encontra aí sua própria voz espiritual.",
    contrast: "Não é Moral (que dita deveres externos e prescrições).",
    works: "Sobre a Religião (1799) · Fé Cristã (1821)",
  },
  individualidade: {
    id: "individualidade",
    label: "Individualidade & Liberdade",
    german: "Eigentümlichkeit",
    color: "#3d6b59",
    desc: "Cada ser humano representa a humanidade de maneira irrepetível. O autoconhecimento interior e a escuta da própria singularidade fundam a ética e a interpretação.",
    contrast: "Recusa o uniformismo e o hábito mecânico da velhice espiritual.",
    works: "Monólogos (1800) · Hermenêutica (1838)",
  },
};

export function mountSchleiermacherIntuitionDiagram(container) {
  let active = "intuicao";

  function render() {
    const n = NODES[active];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Schleiermacher · 1799–1800</span>
            <h3>A Tríade Intuição · Sentimento · Individualidade</h3>
          </div>
          <div class="segmented" role="group" aria-label="Selecionar eixo">
            <button type="button" data-node="intuicao" aria-pressed="${active === "intuicao"}">Intuição</button>
            <button type="button" data-node="sentimento" aria-pressed="${active === "sentimento"}">Sentimento</button>
            <button type="button" data-node="individualidade" aria-pressed="${active === "individualidade"}">Individualidade</button>
          </div>
        </div>

        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:1rem;">
            <svg viewBox="0 0 540 245" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Triângulo conceitual de Schleiermacher ligando Intuição, Sentimento e Individualidade">
              <!-- Arestas do triângulo -->
              <line x1="270" y1="52" x2="115" y2="190" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />
              <line x1="270" y1="52" x2="425" y2="190" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />
              <line x1="115" y1="190" x2="425" y2="190" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />

              <!-- Centro -->
              <circle cx="270" cy="144" r="36" fill="color-mix(in srgb, ${n.color} 12%, var(--bg-subtle))" stroke="${n.color}" stroke-width="1.5" />
              <text x="270" y="140" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="${n.color}">ESPÍRITO</text>
              <text x="270" y="153" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text-muted)">VIVO</text>

              <!-- Topo: Intuição -->
              <g data-node="intuicao" style="cursor:pointer;">
                <rect x="172" y="14" width="196" height="58" rx="14"
                  fill="${active === "intuicao" ? "color-mix(in srgb, #6c4f7d 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                  stroke="#6c4f7d" stroke-width="${active === "intuicao" ? 3 : 1.6}" />
                <text x="270" y="39" text-anchor="middle" font-family="var(--font-serif)" font-size="13.5" font-weight="700" fill="var(--text)">Intuição do Universo</text>
                <text x="270" y="57" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#6c4f7d">Anschauung</text>
              </g>

              <!-- Base Esquerda: Sentimento -->
              <g data-node="sentimento" style="cursor:pointer;">
                <rect x="20" y="170" width="190" height="58" rx="14"
                  fill="${active === "sentimento" ? "color-mix(in srgb, #2b4f7c 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                  stroke="#2b4f7c" stroke-width="${active === "sentimento" ? 3 : 1.6}" />
                <text x="115" y="195" text-anchor="middle" font-family="var(--font-serif)" font-size="13.5" font-weight="700" fill="var(--text)">Sentimento Íntimo</text>
                <text x="115" y="213" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#2b4f7c">Gefühl</text>
              </g>

              <!-- Base Direita: Individualidade -->
              <g data-node="individualidade" style="cursor:pointer;">
                <rect x="330" y="170" width="190" height="58" rx="14"
                  fill="${active === "individualidade" ? "color-mix(in srgb, #3d6b59 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                  stroke="#3d6b59" stroke-width="${active === "individualidade" ? 3 : 1.6}" />
                <text x="425" y="195" text-anchor="middle" font-family="var(--font-serif)" font-size="13.5" font-weight="700" fill="var(--text)">Individualidade</text>
                <text x="425" y="213" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#3d6b59">Eigentümlichkeit</text>
              </g>
            </svg>
          </div>

          <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${n.color};">
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:0.4rem; margin-bottom:0.35rem;">
              <h4 style="margin:0; font-family:var(--font-serif); font-size:1.12rem;">${escapeHtml(n.label)} <span style="font-weight:400; color:var(--text-muted); font-size:0.92rem;">(${escapeHtml(n.german)})</span></h4>
              <span style="font-family:var(--font-mono); font-size:0.7rem; color:${n.color};">${escapeHtml(n.works)}</span>
            </div>
            <p style="margin:0 0 0.5rem; font-size:0.92rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(n.desc)}</p>
            <p style="margin:0; font-size:0.8rem; color:var(--text-muted);"><strong>Diferenciação:</strong> ${escapeHtml(n.contrast)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-node]").forEach((el) => {
      el.addEventListener("click", () => {
        active = el.dataset.node;
        render();
      });
    });
  }

  render();
}

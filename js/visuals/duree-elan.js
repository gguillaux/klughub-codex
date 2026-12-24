// Diagrama Interativo: Duração vs. Tempo Espacializado & Árvore do Élan Vital
// Henri Bergson — A Evolução Criadora (1907)

import { escapeHtml } from "../markdown.js";

const BRANCHES = [
  {
    id: "torpor",
    label: "Torpor Vegetal",
    color: "#3d6b59",
    title: "Torpor Vegetal (Plantas)",
    desc: "Concentra energia na mesma posição para fabricar alimento a partir do solo e da luz solar. Renuncia à mobilidade rápida e à consciência desperta.",
  },
  {
    id: "instinto",
    label: "Instinto (Artrópodes)",
    color: "#9c6615",
    title: "Instinto — Formigas e Abelhas",
    desc: "Aplica ferramentas orgânicas inatas diretamente à vida. Age com precisão assombrosa de dentro da matéria viva, mas com pouca flexibilidade criativa fora do roteiro da espécie.",
  },
  {
    id: "inteligencia",
    label: "Inteligência & Intuição",
    color: "#2b4f7c",
    title: "Inteligência Prática & Intuição Filosófica (Humanos)",
    desc: "Fabrica ferramentas artificiais e domina o espaço e os sólidos. Quando ultrapassa a si mesma através da intuição, consegue redescobrir o fluxo criador da própria durée.",
  },
];

export function mountDureeElanDiagram(container) {
  let mode = "duree"; // "duree" | "elan"
  let activeBranch = "inteligencia";

  function render() {
    const br = BRANCHES.find((b) => b.id === activeBranch) || BRANCHES[2];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">A Evolução Criadora (1907)</span>
            <h3>${mode === "duree" ? "Tempo Espacializado × Duração (Durée)" : "As Bifurcações do Élan Vital"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="duree" aria-pressed="${mode === "duree"}">Duração × Relógio</button>
            <button type="button" data-mode="elan" aria-pressed="${mode === "elan"}">Árvore do Élan Vital</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "duree"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:1rem;">
                  <svg viewBox="0 0 520 220" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Comparação entre tempo espacializado e duração real">
                    <!-- Faixa 1: Tempo Espacializado (Cinematográfico) -->
                    <text x="20" y="30" font-family="var(--font-mono)" font-size="11" font-weight="600" fill="var(--text-muted)">1. TEMPO ESPACIALIZADO (CINEMATÓGRAFO / RELÓGIO)</text>
                    <line x1="20" y1="68" x2="500" y2="68" stroke="var(--border-strong)" stroke-width="2" />
                    ${[50, 120, 190, 260, 330, 400, 470]
                      .map(
                        (x, idx) => `
                          <rect x="${x - 22}" y="48" width="44" height="40" rx="5" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-width="1.5" />
                          <text x="${x}" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="10" fill="var(--text-secondary)">t${idx + 1}</text>
                        `
                      )
                      .join("")}
                    <text x="20" y="106" font-size="11.5" fill="var(--text-secondary)">Instantes idênticos, separados e reversíveis — úteis à física, mas cegos à criação viva.</text>

                    <!-- Faixa 2: Duração Real (Durée) -->
                    <text x="20" y="140" font-family="var(--font-mono)" font-size="11" font-weight="600" fill="var(--teal)">2. DURAÇÃO REAL (DURÉE — FLUXO QUALITATIVO)</text>
                    <defs>
                      <linearGradient id="dureeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#2b4f7c" stop-opacity="0.35" />
                        <stop offset="50%" stop-color="#3d6b59" stop-opacity="0.7" />
                        <stop offset="100%" stop-color="#deb05e" stop-opacity="0.9" />
                      </linearGradient>
                    </defs>
                    <path d="M 20 175 Q 110 148 200 175 T 370 165 T 500 170 L 500 190 Q 380 202 260 184 T 20 192 Z" fill="url(#dureeGrad)" />
                    <path d="M 20 175 Q 110 148 200 175 T 370 165 T 500 170" fill="none" stroke="var(--teal)" stroke-width="2.5" />
                    <text x="20" y="212" font-size="11.5" fill="var(--text-secondary)">O passado se funde e cresce continuamente no presente — cada instante inventa algo novo.</text>
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid var(--teal); font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">
                  <strong>“O tempo é invenção ou não é absolutamente nada.”</strong> Para Bergson, o intelecto funciona como um <em>cinematógrafo</em> que recorta fotos fixas de um movimento contínuo. A <em>intuição</em> devolve o olhar ao fluxo vivo da <em>durée</em>.
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:1rem;">
                  <svg viewBox="0 0 520 220" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Árvore divergente do élan vital">
                    <!-- Tronco originário -->
                    <line x1="60" y1="115" x2="180" y2="115" stroke="var(--gold)" stroke-width="4" stroke-linecap="round" />
                    <circle cx="60" cy="115" r="9" fill="var(--gold)" />
                    <text x="30" y="142" font-family="var(--font-mono)" font-size="10.5" font-weight="600" fill="var(--gold)">ÉLAN VITAL</text>

                    <!-- Ramo 1: Torpor Vegetal -->
                    <path d="M 180 115 C 240 115, 250 42, 340 42" fill="none" stroke="#3d6b59" stroke-width="${activeBranch === "torpor" ? 4.5 : 2.5}" opacity="${activeBranch === "torpor" ? 1 : 0.45}" />
                    <circle cx="340" cy="42" r="7" fill="#3d6b59" />
                    <text x="358" y="46" font-family="var(--font-mono)" font-size="11" fill="var(--text)">Torpor Vegetal</text>

                    <!-- Ramo 2: Instinto -->
                    <path d="M 180 115 C 250 115, 260 115, 340 115" fill="none" stroke="#9c6615" stroke-width="${activeBranch === "instinto" ? 4.5 : 2.5}" opacity="${activeBranch === "instinto" ? 1 : 0.45}" />
                    <circle cx="340" cy="115" r="7" fill="#9c6615" />
                    <text x="358" y="119" font-family="var(--font-mono)" font-size="11" fill="var(--text)">Instinto (Artrópodes)</text>

                    <!-- Ramo 3: Inteligência & Intuição -->
                    <path d="M 180 115 C 240 115, 250 185, 340 185" fill="none" stroke="#2b4f7c" stroke-width="${activeBranch === "inteligencia" ? 4.5 : 2.5}" opacity="${activeBranch === "inteligencia" ? 1 : 0.45}" />
                    <circle cx="340" cy="185" r="7" fill="#2b4f7c" />
                    <text x="358" y="189" font-family="var(--font-mono)" font-size="11" fill="var(--text)">Inteligência &amp; Intuição</text>
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
                  ${BRANCHES.map(
                    (b) => `
                      <button type="button" class="btn btn-sm ${b.id === activeBranch ? "btn-primary" : "btn-secondary"}" data-branch="${b.id}">
                        ${escapeHtml(b.label)}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${br.color};">
                  <h4 style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.1rem;">${escapeHtml(br.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(br.desc)}</p>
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

    container.querySelectorAll("[data-branch]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeBranch = btn.dataset.branch;
        render();
      });
    });
  }

  render();
}

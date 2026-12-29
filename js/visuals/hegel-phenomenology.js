// Diagrama Interativo: Jornada Dialética da Consciência & Senhor e Escravo
// G. W. F. Hegel — Fenomenologia do Espírito (1807)

import { escapeHtml } from "../markdown.js";

const FIGURES = [
  { id: "consciencia", num: "I–III", title: "Consciência", x: 64, y: 142, color: "#6d3b47", desc: "A ilusão do saber imediato: da Certeza Sensível ('Agora é noite') à Percepção e ao Entendimento das leis e forças naturais." },
  { id: "autoconsciencia", num: "IV", title: "Autoconsciência", x: 162, y: 90, color: "#8c4a58", desc: "A consciência volta-se para si mesma e descobre o desejo de reconhecimento — palco do Senhor e do Escravo e da Consciência Infeliz." },
  { id: "razao", num: "V", title: "Razão", x: 268, y: 132, color: "#5e4b75", desc: "A certeza subjetiva de ser toda a realidade: razão observadora da natureza, razão ativa e busca da virtude individual." },
  { id: "espirito", num: "VI", title: "Espírito (Geist)", x: 374, y: 80, color: "#2c4a6e", desc: "A razão encarnada na história coletiva: Eticidade grega, Cultura alienada, Esclarecimento, Terror revolucionário e Moralidade." },
  { id: "religiao", num: "VII", title: "Religião", x: 478, y: 122, color: "#9a6b24", desc: "O Espírito pensa a si mesmo sob a forma da representação simbólica: religião natural, arte grega e religião revelada." },
  { id: "absoluto", num: "VIII", title: "Saber Absoluto", x: 576, y: 60, color: "#2e7266", desc: "O Espírito reconhece toda alteridade histórica como expressão de si mesmo — superando a cisão entre sujeito e objeto." },
];

const MASTER_SLAVE = [
  { step: 1, title: "Encontro de duas consciências", color: "#6d3b47", text: "Cada autoconsciência deseja ser reconhecida como livre e essencial pelo outro — pois só existimos plenamente através do reconhecimento mútuo." },
  { step: 2, title: "Luta de vida ou morte", color: "#9e3b2e", text: "Para provar sua independência da vida biológica, ambas arriscam a morte. Uma cede por medo da aniquilação e se submete." },
  { step: 3, title: "Senhor × Escravo e Trabalho", color: "#9a6b24", text: "O Senhor goza os frutos sem transformar o mundo; o Escravo trabalha a matéria, disciplina o desejo e dá forma durável à natureza." },
  { step: 4, title: "Inversão dialética (Aufhebung)", color: "#2e7266", text: "O Senhor torna-se dependente do Escravo para reconhecer-se e consumir; o Escravo encontra sua própria liberdade gravada no mundo que transformou." },
];

export function mountHegelPhenomenologyDiagram(container) {
  let mode = "journey"; // "journey" | "ms"
  let activeFig = "autoconsciencia";
  let activeStep = 4;

  function render() {
    const fig = FIGURES.find((f) => f.id === activeFig) || FIGURES[1];
    const ms = MASTER_SLAVE.find((s) => s.step === activeStep) || MASTER_SLAVE[3];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">G. W. F. Hegel · Fenomenologia do Espírito (1807)</span>
            <h3>${mode === "journey" ? "A Jornada Dialética da Consciência (Aufhebung)" : "Dialética do Senhor e do Escravo"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Hegel">
            <button type="button" data-mode="journey" aria-pressed="${mode === "journey"}">6 Figuras</button>
            <button type="button" data-mode="ms" aria-pressed="${mode === "ms"}">Senhor &amp; Escravo</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "journey"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 640 190" width="100%" style="max-width:640px; height:auto;" role="img" aria-label="Trajetória ascendente das 6 grandes figuras da Fenomenologia do Espírito">
                    <defs>
                      <marker id="hegelPhArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>

                    <path d="M 64 142 Q 113 102 162 90 T 268 132 T 374 80 T 478 122 T 576 60" fill="none" stroke="var(--border-strong)" stroke-width="2.2" stroke-dasharray="4 4" marker-end="url(#hegelPhArrow)" />

                    ${FIGURES.map((f) => {
                      const active = f.id === activeFig;
                      return `
                        <g data-fig="${f.id}" style="cursor:pointer;">
                          <circle cx="${f.x}" cy="${f.y}" r="${active ? 22 : 17}" fill="${active ? `color-mix(in srgb, ${f.color} 24%, var(--bg-elevated))` : "var(--bg-subtle)"}" stroke="${f.color}" stroke-width="${active ? 3 : 1.8}" />
                          <text x="${f.x}" y="${f.y + 4}" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="${active ? f.color : "var(--text)"}">${escapeHtml(f.num)}</text>
                          <text x="${f.x}" y="${f.y + 37}" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" font-weight="${active ? 700 : 500}" fill="${active ? f.color : "var(--text-secondary)"}">${escapeHtml(f.title)}</text>
                        </g>
                      `;
                    }).join("")}

                    <text x="320" y="20" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" fill="var(--text-muted)">Aufhebung: negar a limitação · conservar o essencial · elevar a uma nova síntese</text>
                  </svg>
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${fig.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${fig.color}; text-transform:uppercase; margin-bottom:0.2rem;">Capítulo ${escapeHtml(fig.num)}</div>
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.1rem;">${escapeHtml(fig.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(fig.desc)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 580 135" width="100%" style="max-width:580px; height:auto;" role="img" aria-label="Quatro passos da dialética do Senhor e do Escravo">
                    <defs>
                      <marker id="hegelMsArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>

                    ${MASTER_SLAVE.map((s, idx) => {
                      const x = 14 + idx * 142;
                      const active = s.step === activeStep;
                      return `
                        ${idx > 0 ? `<line x1="${x - 16}" y1="68" x2="${x - 2}" y2="68" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#hegelMsArrow)" />` : ""}
                        <g data-ms="${s.step}" style="cursor:pointer;">
                          <rect x="${x}" y="26" width="124" height="84" rx="10"
                            fill="${active ? `color-mix(in srgb, ${s.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${s.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${x + 62}" y="52" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${s.color}">PASSO ${s.step}</text>
                          <text x="${x + 62}" y="72" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text)">${escapeHtml(s.title.split(" ").slice(0, 2).join(" "))}</text>
                          <text x="${x + 62}" y="86" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-muted)">${escapeHtml(s.title.split(" ").slice(2).join(" "))}</text>
                        </g>
                      `;
                    }).join("")}
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${MASTER_SLAVE.map(
                    (s) => `
                      <button type="button" class="btn btn-sm ${s.step === activeStep ? "btn-primary" : "btn-secondary"}" data-ms="${s.step}">
                        ${s.step}. ${escapeHtml(s.title.split(" ")[0])}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${ms.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.08rem;">Passo ${ms.step} — ${escapeHtml(ms.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(ms.text)}</p>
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
    container.querySelectorAll("[data-fig]").forEach((el) => {
      el.addEventListener("click", () => {
        activeFig = el.dataset.fig;
        render();
      });
    });
    container.querySelectorAll("[data-ms]").forEach((el) => {
      el.addEventListener("click", () => {
        activeStep = Number(el.dataset.ms);
        render();
      });
    });
  }

  render();
}

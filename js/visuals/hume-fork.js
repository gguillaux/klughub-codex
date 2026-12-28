// Diagrama Interativo: A Forquilha de Hume & o Problema da Indução — David Hume

import { escapeHtml } from "../markdown.js";

const EXAMPLES = [
  {
    text: "“A soma dos ângulos de um triângulo euclidiano é 180°.”",
    kind: "ideas",
    label: "Relação de Ideias",
    color: "#2b4f7c",
    why: "Verdade demonstrativa e necessária: negá-la implica contradição lógica. Não depende de observação empírica.",
  },
  {
    text: "“O sol nascerá amanhã pela manhã.”",
    kind: "fact",
    label: "Questão de Fato",
    color: "#7d4e57",
    why: "Não há contradição lógica em imaginar que o sol não nasça amanhã. Nossa certeza nasce do hábito (indução), não de prova a priori.",
  },
  {
    text: "“Uma bola de bilhar que colide em outra a põe em movimento.”",
    kind: "fact",
    label: "Questão de Fato (Causalidade)",
    color: "#7d4e57",
    why: "Observamos conjunção constante (A seguido de B), mas nunca a “conexão necessária” — a mente projeta a expectativa pelo costume.",
  },
  {
    text: "“Todo solteiro é não casado.”",
    kind: "ideas",
    label: "Relação de Ideias",
    color: "#2b4f7c",
    why: "Verdade analítica contida na própria definição dos conceitos.",
  },
  {
    text: "“Especulações metafísicas sem matemática nem experiência.”",
    kind: "reject",
    label: "Fora da Forquilha (Rejeitar)",
    color: "#9e3b2e",
    why: "Fecho célebre da Seção XII: “Lançai às chamas, pois não pode conter senão sofisma e ilusão.”",
  },
];

function renderSvg(kind) {
  return `
    <svg viewBox="0 0 640 205" role="img" aria-label="Forquilha de Hume dividindo todo conhecimento" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <rect x="225" y="16" width="190" height="40" rx="8" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.5" />
      <text x="320" y="40" text-anchor="middle" font-family="var(--font-sans)" font-size="11.5" font-weight="700" fill="var(--text)">Todo Enunciado Cognitivo</text>

      <!-- Bifurcação -->
      <path d="M 320 56 L 320 76 L 122 76 L 122 96" fill="none" stroke="${kind === "ideas" ? "#2b4f7c" : "var(--border-strong)"}" stroke-width="${kind === "ideas" ? 2.6 : 1.4}" />
      <path d="M 320 76 L 320 96" fill="none" stroke="${kind === "fact" ? "#7d4e57" : "var(--border-strong)"}" stroke-width="${kind === "fact" ? 2.6 : 1.4}" />
      <path d="M 320 76 L 518 76 L 518 96" fill="none" stroke="${kind === "reject" ? "#9e3b2e" : "var(--border-strong)"}" stroke-width="${kind === "reject" ? 2.6 : 1.4}" stroke-dasharray="${kind === "reject" ? "none" : "4 3"}" />

      <rect x="30" y="96" width="184" height="72" rx="9" fill="${kind === "ideas" ? "#2b4f7c" : "var(--bg-elevated)"}" stroke="#2b4f7c" stroke-width="${kind === "ideas" ? 2.2 : 1.4}" />
      <text x="122" y="122" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${kind === "ideas" ? "#fff" : "#2b4f7c"}">RELAÇÕES DE IDEIAS</text>
      <text x="122" y="140" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="${kind === "ideas" ? "#e8eef6" : "var(--text-secondary)"}">A priori · Lógica &amp; Matemática</text>
      <text x="122" y="155" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="${kind === "ideas" ? "#e8eef6" : "var(--text-muted)"}">Contrário contraditório</text>

      <rect x="228" y="96" width="184" height="72" rx="9" fill="${kind === "fact" ? "#7d4e57" : "var(--bg-elevated)"}" stroke="#7d4e57" stroke-width="${kind === "fact" ? 2.2 : 1.4}" />
      <text x="320" y="122" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${kind === "fact" ? "#fff" : "#7d4e57"}">QUESTÕES DE FATO</text>
      <text x="320" y="140" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="${kind === "fact" ? "#f4eaec" : "var(--text-secondary)"}">A posteriori · Experiência</text>
      <text x="320" y="155" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="${kind === "fact" ? "#f4eaec" : "var(--text-muted)"}">Depende do Hábito / Indução</text>

      <rect x="426" y="96" width="184" height="72" rx="9" fill="${kind === "reject" ? "#9e3b2e" : "var(--bg-elevated)"}" stroke="#9e3b2e" stroke-width="${kind === "reject" ? 2.2 : 1.4}" stroke-dasharray="${kind === "reject" ? "none" : "4 3"}" />
      <text x="518" y="122" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${kind === "reject" ? "#fff" : "#9e3b2e"}">FORA DA FORQUILHA</text>
      <text x="518" y="140" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="${kind === "reject" ? "#f8e8e6" : "var(--text-secondary)"}">Metafísica dogmática</text>
      <text x="518" y="155" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="${kind === "reject" ? "#f8e8e6" : "var(--text-muted)"}">“Sofisma e ilusão” (Seç. XII)</text>

      <text x="320" y="191" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text-muted)">Impressão vívida → Ideia → Conjunção constante → Hábito → Crença causal</text>
    </svg>
  `;
}

export function mountHumeForkDiagram(container) {
  let idx = 1;

  function render() {
    const ex = EXAMPLES[idx];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">David Hume · 1739 / 1748 / 1779</span>
            <h3>A Forquilha de Hume &amp; o Problema da Indução</h3>
          </div>
        </div>
        <div class="diagram-body">
          ${renderSvg(ex.kind)}
          <p style="margin:0 0 0.45rem; font-family:var(--font-mono); font-size:0.7rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.06em;">Teste um enunciado na Forquilha:</p>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${EXAMPLES.map(
              (item, i) => `<button type="button" class="btn btn-sm ${i === idx ? "btn-primary" : "btn-secondary"}" data-ex="${i}">Exemplo ${i + 1}</button>`
            ).join("")}
          </div>

          <div style="padding:0.95rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-elevated); border:1px solid var(--border); border-left:4px solid ${ex.color};">
            <span style="display:inline-block; font-family:var(--font-mono); font-size:0.68rem; font-weight:700; color:${ex.color}; text-transform:uppercase; margin-bottom:0.25rem;">${escapeHtml(ex.label)}</span>
            <p style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.05rem; color:var(--text);">${escapeHtml(ex.text)}</p>
            <p style="margin:0; font-size:0.85rem; color:var(--text-secondary); line-height:1.52;">${escapeHtml(ex.why)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-ex]").forEach((btn) => {
      btn.addEventListener("click", () => {
        idx = Number(btn.dataset.ex);
        render();
      });
    });
  }

  render();
}

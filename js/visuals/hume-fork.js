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
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.65rem; margin-bottom:1rem;">
            <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #2b4f7c 10%, var(--bg-subtle)); border-left:3px solid #2b4f7c;">
              <strong style="font-family:var(--font-mono); font-size:0.7rem; color:#2b4f7c;">RAMO 1 · RELAÇÕES DE IDEIAS</strong>
              <p style="margin:0.25rem 0 0; font-size:0.82rem; color:var(--text-secondary);">Álgebra, geometria e lógica. Certeza intuitiva ou demonstrativa; não dizem nada sobre o que existe.</p>
            </div>
            <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #7d4e57 10%, var(--bg-subtle)); border-left:3px solid #7d4e57;">
              <strong style="font-family:var(--font-mono); font-size:0.7rem; color:#7d4e57;">RAMO 2 · QUESTÕES DE FATO</strong>
              <p style="margin:0.25rem 0 0; font-size:0.82rem; color:var(--text-secondary);">Ciência empírica e história. O contrário é sempre concebível; dependem da experiência e do <strong>hábito</strong>.</p>
            </div>
          </div>

          <p style="margin:0 0 0.45rem; font-family:var(--font-mono); font-size:0.7rem; color:var(--text-muted); text-transform:uppercase; letter-spacing:0.06em;">Teste um enunciado na Forquilha:</p>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${EXAMPLES.map(
              (item, i) => `<button type="button" class="btn btn-sm ${i === idx ? "btn-primary" : "btn-secondary"}" data-ex="${i}">Exemplo ${i + 1}</button>`
            ).join("")}
          </div>

          <div style="padding:0.95rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-elevated); border:1px solid var(--border); border-left:4px solid ${ex.color}; margin-bottom:0.9rem;">
            <span style="display:inline-block; font-family:var(--font-mono); font-size:0.68rem; font-weight:700; color:${ex.color}; text-transform:uppercase; margin-bottom:0.25rem;">${escapeHtml(ex.label)}</span>
            <p style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.05rem; color:var(--text);">${escapeHtml(ex.text)}</p>
            <p style="margin:0; font-size:0.85rem; color:var(--text-secondary); line-height:1.52;">${escapeHtml(ex.why)}</p>
          </div>

          <div style="padding:0.7rem 0.9rem; border-radius:var(--radius-sm); background:var(--bg-subtle); font-family:var(--font-mono); font-size:0.74rem; color:var(--text-secondary); text-align:center;">
            Impressão vívida → Ideia (cópia) → Conjunção constante → Hábito / Costume → Crença causal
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

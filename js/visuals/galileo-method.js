// Diagrama Interativo: O Livro da Natureza & os Dois Sistemas do Mundo — Galileu Galilei

import { escapeHtml } from "../markdown.js";

const VIEWS = {
  copernico: {
    title: "Sistema Copernicano + Telescópio (1610–1632)",
    color: "#2a5c8a",
    points: [
      "As montanhas e crateras da Lua mostram que o céu não é feito de uma substância perfeita e imutável.",
      "Os 4 Planetas Mediceus (luas de Júpiter) provam que nem todos os astros giram em torno da Terra.",
      "A Via Láctea é uma multidão de estrelas invisíveis a olho nu, ampliando radicalmente o cosmos.",
      "O experimento do navio (Giornata seconda) ilustra a relatividade do movimento: não sentimos a rotação da Terra.",
    ],
  },
  ptolomeu: {
    title: "Cosmologia Aristotélico-Ptolemaica (Tradição)",
    color: "#7a5c2e",
    points: [
      "Terra imóvel no centro do universo; Sol, Lua e planetas giram em esferas cristalinas ao seu redor.",
      "Separação rígida entre mundo sublunar (corruptível) e supralunar (eterno, perfeito e circular).",
      "Argumento de autoridade: apelo frequente aos textos de Aristóteles acima da observação direta.",
      "Crítica de Galileu: “O livro da natureza está escrito em linguagem matemática”, não em pergaminhos antigos.",
    ],
  },
  metodo: {
    title: "O Ciclo do Método Experimental Galileano",
    color: "#28645d",
    points: [
      "1. Sensatas experiências: observação precisa e controlada (telescópio, planos inclinados, pêndulo).",
      "2. Hipótese matemática: abstração de grandezas mensuráveis (tempo, espaço, aceleração).",
      "3. Demonstração necessária: dedução rigorosa de consequências verificáveis.",
      "4. Teste empírico: refuta ou confirma a hipótese sem recorrer ao argumento de autoridade.",
    ],
  },
};

export function mountGalileoMethodDiagram(container) {
  let tab = "copernico";

  function render() {
    const v = VIEWS[tab];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Galileu Galilei · 1610 / 1632</span>
            <h3>O Livro da Natureza &amp; os Dois Sistemas do Mundo</h3>
          </div>
          <div class="segmented" role="group" aria-label="Comparador de Galileu">
            <button type="button" data-tab="copernico" aria-pressed="${tab === "copernico"}">Copérnico</button>
            <button type="button" data-tab="ptolomeu" aria-pressed="${tab === "ptolomeu"}">Ptolomeu</button>
            <button type="button" data-tab="metodo" aria-pressed="${tab === "metodo"}">Método</button>
          </div>
        </div>
        <div class="diagram-body">
          <div style="padding:1rem 1.2rem; border-radius:var(--radius-sm); background:color-mix(in srgb, ${v.color} 10%, var(--bg-subtle)); border-left:3px solid ${v.color};">
            <h4 style="margin:0 0 0.55rem; font-family:var(--font-serif); font-size:1.1rem; color:${v.color};">${escapeHtml(v.title)}</h4>
            <ul style="margin:0; padding-left:1.2rem; display:flex; flex-direction:column; gap:0.4rem; font-size:0.87rem; color:var(--text-secondary); line-height:1.52;">
              ${v.points.map((pt) => `<li>${escapeHtml(pt)}</li>`).join("")}
            </ul>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        tab = btn.dataset.tab;
        render();
      });
    });
  }

  render();
}

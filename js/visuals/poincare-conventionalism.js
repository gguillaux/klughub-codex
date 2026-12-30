// Diagrama Interativo: Convencionalismo, Hipóteses & Invenção Matemática em Poincaré
// Henri Poincaré — A Ciência e a Hipótese (1902), O Valor da Ciência (1905) & Ciência e Método (1908)

import { escapeHtml } from "../markdown.js";

const HYPOTHESES = [
  {
    id: "convencoes",
    title: "1. Convenções Cômodas",
    color: "#483c6b",
    desc: "Os axiomas da geometria (euclidiana, elíptica ou hiperbólica) não são 'verdades a priori' nem fatos empíricos puros: são convenções livres escolhidas pela maior comodidade na descrição dos fenômenos.",
  },
  {
    id: "indiferentes",
    title: "2. Hipóteses Indiferentes",
    color: "#2b5876",
    desc: "Modelos auxiliares (como imagens de fluidos ou átomos provisórios) que podem ser trocados por outros equivalentes sem alterar as previsões observáveis — úteis para a imaginação heurística do cientista.",
  },
  {
    id: "verificaveis",
    title: "3. Generalizações Verificáveis",
    color: "#52489c",
    desc: "Leis e hipóteses físicas testáveis diretamente pela experiência: são fecundas justamente porque arriscam previsões que os fatos podem confirmar ou refutar.",
  },
];

const INVENTION = [
  {
    id: "trabalho",
    title: "Trabalho Consciente",
    color: "#483c6b",
    desc: "Esforço intenso e deliberado de análise que combina ideias e 'coloca em movimento' os átomos mentais do problema matemático.",
  },
  {
    id: "incubacao",
    title: "Incubação Inconsciente",
    color: "#2b5876",
    desc: "Longe da escrivaninha (como no célebre embarque no ônibus em Coutances), o eu subliminar continua combinando possibilidades em silêncio.",
  },
  {
    id: "iluminacao",
    title: "Iluminação Estética",
    color: "#9a4a3a",
    desc: "A sensibilidade à harmonia, à simetria e à simplicidade matemática filtra as combinações fecundas e faz emergir a ideia decisiva.",
  },
  {
    id: "verificacao",
    title: "Verificação Rigorosa",
    color: "#3f6a58",
    desc: "A intuição descobre, mas só a lógica rigorosa demonstra e consolida o teorema — evitando ilusões nascidas da confiança súbita.",
  },
];

export function mountPoincareConventionalismDiagram(container) {
  let mode = "hypotheses"; // "hypotheses" | "invention"
  let activeId = "convencoes";

  function render() {
    const items = mode === "hypotheses" ? HYPOTHESES : INVENTION;
    const current = items.find((i) => i.id === activeId) || items[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Henri Poincaré · 1902–1908</span>
            <h3>${mode === "hypotheses" ? "Convencionalismo & Hierarquia das Hipóteses" : "Ciclo da Invenção Matemática"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Henri Poincaré">
            <button type="button" data-mode="hypotheses" aria-pressed="${mode === "hypotheses"}">Hipóteses</button>
            <button type="button" data-mode="invention" aria-pressed="${mode === "invention"}">Invenção</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "hypotheses"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 150" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Três níveis de hipóteses na filosofia da ciência de Poincaré">
                    <rect x="26" y="16" width="508" height="36" rx="9" fill="color-mix(in srgb, #483c6b 16%, var(--bg-subtle))" stroke="#483c6b" stroke-width="${activeId === "convencoes" ? "2.4" : "1.4"}" />
                    <text x="280" y="38" text-anchor="middle" font-family="var(--font-mono)" font-size="9.4" font-weight="700" fill="#483c6b">CONVENÇÕES CÔMODAS (Geometria: Euclidiana × Não-Euclidiana)</text>

                    <rect x="64" y="60" width="432" height="36" rx="9" fill="color-mix(in srgb, #2b5876 15%, var(--bg-subtle))" stroke="#2b5876" stroke-width="${activeId === "indiferentes" ? "2.4" : "1.4"}" />
                    <text x="280" y="82" text-anchor="middle" font-family="var(--font-mono)" font-size="9.4" font-weight="700" fill="#2b5876">HIPÓTESES INDIFERENTES (Modelos heurísticos intercambiáveis)</text>

                    <rect x="102" y="104" width="356" height="36" rx="9" fill="color-mix(in srgb, #52489c 16%, var(--bg-subtle))" stroke="#52489c" stroke-width="${activeId === "verificaveis" ? "2.4" : "1.4"}" />
                    <text x="280" y="126" text-anchor="middle" font-family="var(--font-mono)" font-size="9.4" font-weight="700" fill="#52489c">GENERALIZAÇÕES VERIFICÁVEIS (Teste empírico)</text>
                  </svg>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Quatro etapas da invenção matemática em Poincaré">
                    <defs>
                      <marker id="poincare-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M0,1 L10,5 L0,9 z" fill="#483c6b" />
                      </marker>
                    </defs>
                    ${INVENTION.map((st, idx) => {
                      const x = 14 + idx * 136;
                      return `
                        <rect x="${x}" y="26" width="120" height="72" rx="10" fill="color-mix(in srgb, ${st.color} 15%, var(--bg-subtle))" stroke="${st.color}" stroke-width="${activeId === st.id ? "2.4" : "1.5"}" />
                        <text x="${x + 60}" y="54" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" font-weight="700" fill="${st.color}">0${idx + 1}</text>
                        <text x="${x + 60}" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text)">${escapeHtml(st.title.split(" ")[0])}</text>
                        <text x="${x + 60}" y="86" text-anchor="middle" font-family="var(--font-sans)" font-size="8.1" fill="var(--text-secondary)">${escapeHtml(st.title.split(" ").slice(1).join(" "))}</text>
                        ${idx < 3 ? `<line x1="${x + 122}" y1="62" x2="${x + 134}" y2="62" stroke="#483c6b" stroke-width="1.6" marker-end="url(#poincare-arrow)" />` : ""}
                      `;
                    }).join("")}
                    <text x="280" y="119" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">“Com a lógica provamos; com a intuição inventamos.” — Poincaré</text>
                  </svg>
                </div>
              `
          }
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${items
              .map(
                (item) =>
                  `<button type="button" class="btn btn-sm ${item.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${item.id}">${escapeHtml(item.title)}</button>`
              )
              .join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.dataset.mode;
        activeId = mode === "hypotheses" ? HYPOTHESES[0].id : INVENTION[0].id;
        render();
      });
    });
    container.querySelectorAll("[data-item]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeId = btn.dataset.item;
        render();
      });
    });
  }

  render();
}

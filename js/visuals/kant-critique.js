// Diagrama Interativo: Arquitetura da Razão Pura & Matriz de Juízos
// Immanuel Kant — Crítica da Razão Pura (1787, Edição B)

import { escapeHtml } from "../markdown.js";

const STAGES = [
  {
    id: "intuicao",
    label: "Dados Empíricos",
    sub: "matéria sensível",
    color: "#6b7280",
    x: 20,
    y: 52,
    w: 98,
    h: 64,
    title: "1. Multiplicidade Empírica",
    body: "As impressões brutas recebidas pelos sentidos antes de qualquer ordenação conceitual. Sozinhas, seriam um caos sem forma (\"intuições sem conceitos são cegas\", B75).",
  },
  {
    id: "estetica",
    label: "Sensibilidade",
    sub: "Espaço & Tempo",
    color: "#2c4a6e",
    x: 142,
    y: 52,
    w: 112,
    h: 64,
    title: "2. Estética Transcendental (Espaço & Tempo)",
    body: "As duas formas puras a priori da intuição humana. Não são objetos fora de nós, mas as lentes que tornam possível localizar fenômenos no espaço e ordená-los no tempo.",
  },
  {
    id: "entendimento",
    label: "Entendimento",
    sub: "12 Categorias",
    color: "#2e7266",
    x: 278,
    y: 52,
    w: 114,
    h: 64,
    title: "3. Analítica Transcendental (12 Categorias)",
    body: "O entendimento sintetiza as intuições por meio de conceitos puros (unidade, causalidade, substância, necessidade...). \"Pensamentos sem conteúdo são vazios\" (B75).",
  },
  {
    id: "fenomeno",
    label: "Fenômeno",
    sub: "objeto conhecido",
    color: "#3c6487",
    x: 416,
    y: 52,
    w: 102,
    h: 64,
    title: "4. Fenômeno (Experiência Possível)",
    body: "A realidade tal como aparece a um sujeito humano após atravessar Espaço, Tempo e Categorias — o campo legítimo da matemática e da física.",
  },
  {
    id: "numeno",
    label: "Númeno",
    sub: "coisa em si",
    color: "#9a6b24",
    x: 548,
    y: 52,
    w: 92,
    h: 64,
    title: "Fronteira: Númeno (Coisa em Si)",
    body: "Conceito-limite: aquilo que não pode ser objeto dos sentidos nem conhecido cientificamente, mas pode ser pensado sem contradição — abrindo espaço à liberdade moral.",
  },
];

const JUDGMENTS = [
  {
    id: "apriori-analitico",
    quad: "Analítico · A Priori",
    color: "#4a6fa5",
    status: "Válido (não amplia)",
    example: "“Todo corpo é extenso.” / “Todo solteiro não é casado.”",
    desc: "O predicado já está contido no sujeito. Verdadeiro por pura identidade lógica, antes da experiência, mas não acrescenta novo conteúdo.",
  },
  {
    id: "apriori-sintetico",
    quad: "Sintético · A Priori",
    color: "#2e7266",
    status: "Coração da Crítica ★",
    example: "“7 + 5 = 12” / “Todo evento tem uma causa.”",
    desc: "Amplia o conhecimento (sintético) com necessidade e universalidade (a priori). É a base da matemática, da física pura e da pergunta central da KrV (B19).",
  },
  {
    id: "aposteriori-analitico",
    quad: "Analítico · A Posteriori",
    color: "#6b7280",
    status: "Impossível",
    example: "—",
    desc: "Contradição lógica: não precisamos da experiência para confirmar um predicado que já está contido na própria definição do sujeito.",
  },
  {
    id: "aposteriori-sintetico",
    quad: "Sintético · A Posteriori",
    color: "#9a6b24",
    status: "Válido (contingente)",
    example: "“Esta mesa é de madeira.” / “Hoje está chovendo.”",
    desc: "Amplia nosso saber por meio da observação empírica, mas é contingente e não oferece universalidade estrita.",
  },
];

export function mountKantCritiqueDiagram(container) {
  let mode = "arch"; // "arch" | "judgments"
  let activeStage = "entendimento";
  let activeQuad = "apriori-sintetico";

  function render() {
    const st = STAGES.find((s) => s.id === activeStage) || STAGES[2];
    const jd = JUDGMENTS.find((j) => j.id === activeQuad) || JUDGMENTS[1];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Immanuel Kant · Crítica da Razão Pura (1787, Ed. B)</span>
            <h3>${mode === "arch" ? "Arquitetura da Razão Pura & Limite Fenômeno × Númeno" : "Matriz de Juízos de Kant (B10–B19)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Kant">
            <button type="button" data-mode="arch" aria-pressed="${mode === "arch"}">Arquitetura</button>
            <button type="button" data-mode="judgments" aria-pressed="${mode === "judgments"}">Matriz de Juízos</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "arch"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 660 185" width="100%" style="max-width:660px; height:auto;" role="img" aria-label="Fluxo da Sensibilidade ao Fenômeno e fronteira do Númeno">
                    <defs>
                      <marker id="kantCritArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>

                    <text x="268" y="26" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="var(--text-muted)">DOMÍNIO DO CONHECIMENTO POSSÍVEL (REVOLUÇÃO COPERNICANA)</text>
                    <line x1="533" y1="18" x2="533" y2="165" stroke="#9a6b24" stroke-width="2" stroke-dasharray="5 5" />
                    <text x="533" y="177" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="#9a6b24">limite da experiência</text>

                    <line x1="118" y1="84" x2="140" y2="84" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantCritArrow)" />
                    <line x1="254" y1="84" x2="276" y2="84" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantCritArrow)" />
                    <line x1="392" y1="84" x2="414" y2="84" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantCritArrow)" />

                    ${STAGES.map((s) => {
                      const active = s.id === activeStage;
                      return `
                        <g data-stage="${s.id}" style="cursor:pointer;">
                          <rect x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="10"
                            fill="${active ? `color-mix(in srgb, ${s.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${s.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${s.x + s.w / 2}" y="${s.y + 28}" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="${active ? 700 : 600}" fill="${active ? s.color : "var(--text)"}">${escapeHtml(s.label)}</text>
                          <text x="${s.x + s.w / 2}" y="${s.y + 46}" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-muted)">${escapeHtml(s.sub)}</text>
                        </g>
                      `;
                    }).join("")}

                    <rect x="142" y="132" width="376" height="28" rx="8" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-width="1" />
                    <text x="330" y="150" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" fill="var(--text-secondary)">Ideias Regulativas da Razão: Alma · Mundo · Deus (orientam, mas não demonstram)</text>
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${STAGES.map(
                    (s) => `
                      <button type="button" class="btn btn-sm ${s.id === activeStage ? "btn-primary" : "btn-secondary"}" data-stage="${s.id}">
                        ${escapeHtml(s.label)}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${st.color};">
                  <h4 style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.08rem;">${escapeHtml(st.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(st.body)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 540 210" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Matriz 2x2 de juízos analíticos, sintéticos, a priori e a posteriori">
                    <text x="200" y="20" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="var(--text-muted)">ANALÍTICO</text>
                    <text x="410" y="20" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="var(--text-muted)">SINTÉTICO</text>
                    <text x="46" y="75" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="var(--text-muted)">A PRIORI</text>
                    <text x="46" y="160" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="var(--text-muted)">A POSTERIORI</text>

                    ${[
                      { j: JUDGMENTS[0], x: 100, y: 34 },
                      { j: JUDGMENTS[1], x: 310, y: 34 },
                      { j: JUDGMENTS[2], x: 100, y: 120 },
                      { j: JUDGMENTS[3], x: 310, y: 120 },
                    ]
                      .map(({ j, x, y }) => {
                        const active = j.id === activeQuad;
                        return `
                          <g data-quad="${j.id}" style="cursor:pointer;">
                            <rect x="${x}" y="${y}" width="198" height="74" rx="10"
                              fill="${active ? `color-mix(in srgb, ${j.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                              stroke="${j.color}" stroke-width="${active ? 2.8 : 1.5}" />
                            <text x="${x + 99}" y="${y + 30}" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${j.color}">${escapeHtml(j.status)}</text>
                            <text x="${x + 99}" y="${y + 50}" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="var(--text-secondary)">${escapeHtml(j.quad)}</text>
                          </g>
                        `;
                      })
                      .join("")}
                  </svg>
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${jd.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; text-transform:uppercase; color:${jd.color}; margin-bottom:0.2rem;">${escapeHtml(jd.quad)} · ${escapeHtml(jd.status)}</div>
                  <div style="font-family:var(--font-serif); font-size:1.05rem; margin-bottom:0.35rem;">${escapeHtml(jd.example)}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(jd.desc)}</p>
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
    container.querySelectorAll("[data-stage]").forEach((el) => {
      el.addEventListener("click", () => {
        activeStage = el.dataset.stage;
        render();
      });
    });
    container.querySelectorAll("[data-quad]").forEach((el) => {
      el.addEventListener("click", () => {
        activeQuad = el.dataset.quad;
        render();
      });
    });
  }

  render();
}

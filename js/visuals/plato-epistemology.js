// Diagrama Interativo: Linguagem, Epistemologia & Medição — Protágoras, Crátilo & Teeteto (Platão)

import { escapeHtml } from "../markdown.js";

const TABS = {
  cratilo: {
    label: "Crátilo · Phýsis × Nómos",
    title: "A Origem e a Correção dos Nomes (Crátilo)",
    subtitle: "O nome (ónoma) é um produto da natureza ou da convenção humana?",
    svg: `
      <svg viewBox="0 0 640 190" role="img" aria-label="Espectro entre natureza e convenção na linguagem segundo o Crátilo">
        <defs>
          <linearGradient id="cratilo-grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="#2f5f98" stop-opacity="0.22"/>
            <stop offset="50%" stop-color="#28645d" stop-opacity="0.18"/>
            <stop offset="100%" stop-color="#9e3b2e" stop-opacity="0.22"/>
          </linearGradient>
        </defs>
        <rect x="20" y="64" width="600" height="36" rx="18" fill="url(#cratilo-grad)" stroke="var(--border-strong)"/>
        <circle cx="95" cy="82" r="14" fill="#2f5f98"/>
        <circle cx="320" cy="82" r="16" fill="#28645d"/>
        <circle cx="545" cy="82" r="14" fill="#9e3b2e"/>
        <text x="95" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Hermógenes</text>
        <text x="95" y="128" text-anchor="middle" fill="var(--text-secondary)" font-size="11.5">Nómos (Convenção)</text>
        <text x="95" y="146" text-anchor="middle" fill="var(--text-muted)" font-size="10.5">Qualquer acordo vale</text>
        <text x="320" y="38" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Sócrates (Síntese)</text>
        <text x="320" y="128" text-anchor="middle" fill="var(--text-secondary)" font-size="11.5">Instrumento Dialético</text>
        <text x="320" y="146" text-anchor="middle" fill="var(--text-muted)" font-size="10.5">Usar o nome sob exame das Formas</text>
        <text x="545" y="42" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Crátilo</text>
        <text x="545" y="128" text-anchor="middle" fill="var(--text-secondary)" font-size="11.5">Phýsis (Natureza)</text>
        <text x="545" y="146" text-anchor="middle" fill="var(--text-muted)" font-size="10.5">Mímese exata da coisa</text>
      </svg>
    `,
    points: [
      "<strong>Contra Hermógenes (385b–390e):</strong> se nomear fosse puro arbítrio, não haveria enunciado falso. O nome é um instrumento (órganon) que ensina e distingue a essência — como a lançadeira do tecelão.",
      "<strong>Contra Crátilo (432b–433c):</strong> uma imagem perfeitamente idêntica à coisa deixaria de ser imagem e se tornaria um duplo. A linguagem admite convenção e graus de exatidão.",
      "<strong>Conclusão (439c–440e):</strong> se tudo flui sem cessar, nada pode ser conhecido nem nomeado. É preciso conhecer as coisas em si (as Formas), e não apenas por seus nomes.",
    ],
  },
  teeteto: {
    label: "Teeteto · 3 Definições",
    title: "O Que É Conhecimento? (Teeteto)",
    subtitle: "Três definições submetidas à maiêutica socrática — todas terminam em aporia fecunda.",
    svg: `
      <svg viewBox="0 0 640 190" role="img" aria-label="As três definições de epistéme examinadas no Teeteto">
        <rect x="20" y="40" width="176" height="106" rx="12" fill="var(--bg-subtle)" stroke="#2f5f98" stroke-width="1.5"/>
        <text x="108" y="68" text-anchor="middle" fill="#2f5f98" font-size="12" font-weight="700">1ª DEFINIÇÃO (151e)</text>
        <text x="108" y="92" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Percepção (Aísthesis)</text>
        <text x="108" y="114" text-anchor="middle" fill="var(--text-muted)" font-size="11">Liga-se a Protágoras</text>
        <text x="108" y="130" text-anchor="middle" fill="#9e3b2e" font-size="10.5">Refutada: autorrefutação</text>

        <path d="M200 93h28" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#ep-arrow)"/>

        <rect x="232" y="40" width="176" height="106" rx="12" fill="var(--bg-subtle)" stroke="#7a5c2e" stroke-width="1.5"/>
        <text x="320" y="68" text-anchor="middle" fill="#7a5c2e" font-size="12" font-weight="700">2ª DEFINIÇÃO (187b)</text>
        <text x="320" y="92" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Opinião Verdadeira</text>
        <text x="320" y="114" text-anchor="middle" fill="var(--text-muted)" font-size="11">Bloco de cera &amp; pombal</text>
        <text x="320" y="130" text-anchor="middle" fill="#9e3b2e" font-size="10.5">Insuficiente: juízos por acaso</text>

        <path d="M412 93h28" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#ep-arrow)"/>

        <rect x="444" y="40" width="176" height="106" rx="12" fill="var(--bg-subtle)" stroke="#28645d" stroke-width="1.5"/>
        <text x="532" y="68" text-anchor="middle" fill="#28645d" font-size="12" font-weight="700">3ª DEFINIÇÃO (201c)</text>
        <text x="532" y="92" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Dóxa + Lógos</text>
        <text x="532" y="114" text-anchor="middle" fill="var(--text-muted)" font-size="11">Fala, elementos ou diferença</text>
        <text x="532" y="130" text-anchor="middle" fill="#9e3b2e" font-size="10.5">Aporia: circularidade lógica</text>

        <defs>
          <marker id="ep-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
            <path d="M0,0 L8,4 L0,8 Z" fill="var(--border-strong)"/>
          </marker>
        </defs>
      </svg>
    `,
    points: [
      "<strong>Contra Protágoras (170a–171c):</strong> se toda opinião é verdadeira para quem a sustenta, então a opinião dos que negam a tese de Protágoras também é verdadeira — logo, o relativismo se autorrefuta.",
      "<strong>Contra a Dóxa verdadeira (201a–c):</strong> um júri persuadido por um advogado hábil pode acertar o veredicto sem ter presenciado o crime — acerto sem ciência.",
      "<strong>Legado moderno:</strong> a fórmula 'crença verdadeira justificada' discutida no Teeteto tornou-se o ponto de partida da epistemologia analítica contemporânea.",
    ],
  },
  protagoras: {
    label: "Protágoras · Medição",
    title: "Virtude, Sofística & Ciência da Medição (Protágoras)",
    subtitle: "O choque entre a educação política dos sofistas e a unidade socrática das virtudes.",
    svg: `
      <svg viewBox="0 0 640 190" role="img" aria-label="Comparação entre perspectiva imediata e ciência da medição no Protágoras">
        <rect x="28" y="34" width="265" height="122" rx="12" fill="var(--bg-subtle)" stroke="#9e3b2e" stroke-width="1.5"/>
        <text x="160" y="60" text-anchor="middle" fill="#9e3b2e" font-size="12" font-weight="700">PODER DA APARÊNCIA (PHAINÓMENON)</text>
        <text x="160" y="88" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Ilusão de Perspectiva</text>
        <text x="160" y="112" text-anchor="middle" fill="var(--text-secondary)" font-size="11.5">O prazer imediato parece maior</text>
        <text x="160" y="130" text-anchor="middle" fill="var(--text-muted)" font-size="11">que um bem futuro distante → arrependimento</text>

        <rect x="347" y="34" width="265" height="122" rx="12" fill="var(--bg-subtle)" stroke="#28645d" stroke-width="1.5"/>
        <text x="480" y="60" text-anchor="middle" fill="#28645d" font-size="12" font-weight="700">TÉCHNE METRETIKÉ (356d)</text>
        <text x="480" y="88" text-anchor="middle" fill="var(--text)" font-size="13" font-weight="700">Ciência da Medição</text>
        <text x="480" y="112" text-anchor="middle" fill="var(--text-secondary)" font-size="11.5">Anula o engano da distância</text>
        <text x="480" y="130" text-anchor="middle" fill="var(--text-muted)" font-size="11">Mostra a verdade → serenidade e salvação da vida</text>

        <line x1="300" y1="95" x2="340" y2="95" stroke="var(--gold)" stroke-width="3"/>
        <text x="320" y="84" text-anchor="middle" fill="var(--gold)" font-size="13" font-weight="700">vs</text>
      </svg>
    `,
    points: [
      "<strong>Mito de Prometeu (320c–322d):</strong> Zeus ordena a Hermes distribuir Aidós (pudor moral) e Díke (justiça) a todos os cidadãos igualmente — base mítica da democracia ateniense.",
      "<strong>Inversão final (361a–c):</strong> Sócrates começou duvidando que a virtude seja ensinável e Protágoras afirmando que sim; ao concluir que virtude é ciência (conhecimento), os papéis se invertem com ironia brilhante.",
      "<strong>Intelectualismo socrático:</strong> ninguém erra voluntariamente; a fraqueza da vontade (acrasia) seria, no Protágoras, um erro de cálculo sobre o bem real.",
    ],
  },
};

export function mountPlatoEpistemologyDiagram(container) {
  let activeKey = "cratilo";

  function render() {
    const t = TABS[activeKey];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div>
            <span class="diagram-eyebrow">Linguagem, Conhecimento &amp; Virtude · Platão</span>
            <h3>${escapeHtml(t.title)}</h3>
            <p class="diagram-sub">${escapeHtml(t.subtitle)}</p>
          </div>
          <div class="segmented" role="group" aria-label="Alternar diálogo">
            ${Object.entries(TABS)
              .map(
                ([k, v]) =>
                  `<button type="button" data-ep-tab="${k}" aria-pressed="${k === activeKey}">${escapeHtml(v.label)}</button>`
              )
              .join("")}
          </div>
        </div>
        <div style="margin:0.85rem 0;">${t.svg}</div>
        <ul style="margin:0; padding-left:1.15rem; font-size:0.88rem; line-height:1.58; color:var(--text-secondary); display:flex; flex-direction:column; gap:0.4rem;">
          ${t.points.map((p) => `<li>${p}</li>`).join("")}
        </ul>
      </div>
    `;
    container.querySelectorAll("[data-ep-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeKey = btn.dataset.epTab;
        render();
      });
    });
  }

  render();
}

// Diagrama Interativo: Estado de Natureza → Contrato Social → Leviatã — Thomas Hobbes

import { escapeHtml } from "../markdown.js";

const STAGES = [
  {
    id: "nature",
    label: "1. Estado de Natureza",
    color: "#9e3b2e",
    title: "Bellum omnium contra omnes",
    quote: "“A vida do homem é solitária, pobre, sórdida, embrutecida e curta.” (Leviatã, XIII)",
    desc: "Sem poder comum que inspire temor, cada indivíduo tem direito natural a tudo o que julgar necessário à sobrevivência. Competição, desconfiança e glória produzem guerra latente de todos contra todos.",
    metrics: [
      { k: "Segurança", v: 12 },
      { k: "Liberdade irrestrita", v: 95 },
      { k: "Cooperação / Indústria", v: 10 },
    ],
  },
  {
    id: "pact",
    label: "2. Contrato Social",
    color: "#9a6d28",
    title: "Transferência recíproca do direito de força",
    quote: "“Autorizo e cedo meu direito de governar a mim mesmo a este homem ou assembleia…” (Leviatã, XVII)",
    desc: "Movidos pelo medo da morte violenta e guiados pelas leis da natureza (buscar a paz), os indivíduos renunciam ao uso privado da violência em favor de uma autoridade comum.",
    metrics: [
      { k: "Segurança", v: 62 },
      { k: "Liberdade irrestrita", v: 45 },
      { k: "Cooperação / Indústria", v: 58 },
    ],
  },
  {
    id: "leviathan",
    label: "3. Leviatã (Soberania)",
    color: "#5c4742",
    title: "O Deus Mortal que garante a paz",
    quote: "“Pactos sem a espada são apenas palavras.” (Leviatã, XVII)",
    desc: "O soberano concentra a espada e a lei para assegurar contratos, propriedade e vida pacífica. Em contraposição, Locke exige poderes limitados e Spinoza preserva a liberdade de pensar.",
    metrics: [
      { k: "Segurança", v: 92 },
      { k: "Liberdade irrestrita", v: 22 },
      { k: "Cooperação / Indústria", v: 88 },
    ],
  },
];

const COMPARE = [
  { who: "Hobbes (1651)", color: "#5c4742", note: "Soberano indivisível e absoluto para impedir a guerra civil; prioridade máxima: segurança e paz." },
  { who: "Spinoza (1670)", color: "#2e6b62", note: "Democracia imanente: cada um cede o direito de agir isoladamente, mas jamais o de pensar e julgar." },
  { who: "Locke (1689)", color: "#2e6b8a", note: "Governo limitado por consentimento, divisão de poderes e direitos naturais (vida, liberdade, propriedade)." },
];

function renderSvg(active) {
  const nodes = [
    [95, 72], [205, 64], [140, 134], [82, 168], [218, 160],
  ];
  const centerX = 485;
  const centerY = 114;
  return `
    <svg viewBox="0 0 640 210" role="img" aria-label="Transição do Estado de Natureza para o Leviatã" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <text x="150" y="24" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="${active === "nature" ? "#9e3b2e" : "var(--text-muted)"}">ESTADO DE NATUREZA</text>
      <text x="485" y="24" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="${active === "leviathan" ? "#5c4742" : "var(--text-muted)"}">LEVIATÃ (CORPO POLÍTICO)</text>

      <!-- Estado de natureza: conflito cruzado -->
      <rect x="34" y="38" width="232" height="154" rx="10" fill="var(--bg-elevated)" stroke="${active === "nature" ? "#9e3b2e" : "var(--border)"}" stroke-width="${active === "nature" ? 2.2 : 1.2}" />
      ${nodes.map(([x, y], i) => {
        const [x2, y2] = nodes[(i + 2) % nodes.length];
        return `<line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}" stroke="#9e3b2e" stroke-width="1.3" stroke-dasharray="3 3" opacity="${active === "nature" ? 0.85 : 0.35}" />`;
      }).join("")}
      ${nodes.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="11" fill="#9e3b2e" opacity="${active === "nature" ? 0.9 : 0.45}" />`).join("")}

      <!-- Seta do Pacto Social -->
      <g>
        <line x1="274" y1="114" x2="358" y2="114" stroke="#9a6d28" stroke-width="${active === "pact" ? 3 : 2}" />
        <polygon points="356,108 368,114 356,120" fill="#9a6d28" />
        <text x="320" y="102" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#9a6d28">PACTO</text>
        <text x="320" y="132" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Leis naturais</text>
      </g>

      <!-- Leviatã: convergência -->
      <rect x="374" y="38" width="232" height="154" rx="10" fill="var(--bg-elevated)" stroke="${active === "leviathan" ? "#5c4742" : "var(--border)"}" stroke-width="${active === "leviathan" ? 2.2 : 1.2}" />
      ${[[418, 72], [552, 72], [418, 156], [552, 156], [485, 174]].map(([x, y]) => `
        <line x1="${x}" y1="${y}" x2="${centerX}" y2="${centerY}" stroke="#5c4742" stroke-width="1.3" opacity="${active === "leviathan" ? 0.85 : 0.4}" />
        <circle cx="${x}" cy="${y}" r="8" fill="#5c4742" opacity="${active === "leviathan" ? 0.85 : 0.4}" />
      `).join("")}
      <circle cx="${centerX}" cy="${centerY}" r="28" fill="#5c4742" opacity="${active === "nature" ? 0.45 : 0.95}" />
      <text x="${centerX}" y="${centerY - 2}" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#fff">LEVIATÃ</text>
      <text x="${centerX}" y="${centerY + 11}" text-anchor="middle" font-family="var(--font-sans)" font-size="8.5" fill="#fff">Lei + Espada</text>
    </svg>
  `;
}

export function mountHobbesLeviathanDiagram(container) {
  let active = "nature";

  function render() {
    const s = STAGES.find((x) => x.id === active) || STAGES[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Thomas Hobbes · Leviatã &amp; De Cive</span>
            <h3>Estado de Natureza → Contrato → Leviatã</h3>
          </div>
          <div class="segmented" role="group" aria-label="Etapas do pacto hobbesiano">
            ${STAGES.map(
              (st) => `<button type="button" data-stage="${st.id}" aria-pressed="${st.id === active}">${escapeHtml(st.label)}</button>`
            ).join("")}
          </div>
        </div>
        <div class="diagram-body">
          ${renderSvg(active)}
          <div style="padding:1rem 1.2rem; border-radius:var(--radius-sm); background:color-mix(in srgb, ${s.color} 9%, var(--bg-subtle)); border-left:3px solid ${s.color}; margin-bottom:1rem;">
            <h4 style="margin:0 0 0.25rem; font-family:var(--font-serif); font-size:1.12rem; color:${s.color};">${escapeHtml(s.title)}</h4>
            <p style="margin:0 0 0.45rem; font-style:italic; font-size:0.86rem; color:var(--text);">${escapeHtml(s.quote)}</p>
            <p style="margin:0; font-size:0.88rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(s.desc)}</p>
          </div>

          <div style="display:flex; flex-direction:column; gap:0.55rem; margin-bottom:1.1rem;">
            ${s.metrics
              .map(
                (m) => `
                  <div>
                    <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.72rem; color:var(--text-secondary); margin-bottom:0.2rem;">
                      <span>${escapeHtml(m.k)}</span><span>${m.v}%</span>
                    </div>
                    <div style="height:8px; border-radius:999px; background:var(--bg-subtle); overflow:hidden;">
                      <div style="height:100%; width:${m.v}%; background:${s.color}; border-radius:999px; transition:width 260ms var(--ease);"></div>
                    </div>
                  </div>
                `
              )
              .join("")}
          </div>

          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(195px, 1fr)); gap:0.55rem;">
            ${COMPARE.map(
              (c) => `
                <div style="padding:0.7rem 0.85rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated); border-top:3px solid ${c.color};">
                  <strong style="display:block; font-size:0.82rem; color:${c.color}; margin-bottom:0.2rem;">${escapeHtml(c.who)}</strong>
                  <span style="font-size:0.78rem; color:var(--text-secondary); line-height:1.45;">${escapeHtml(c.note)}</span>
                </div>
              `
            ).join("")}
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-stage]").forEach((btn) => {
      btn.addEventListener("click", () => {
        active = btn.dataset.stage;
        render();
      });
    });
  }

  render();
}

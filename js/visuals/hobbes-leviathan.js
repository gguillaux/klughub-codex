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

// Diagrama Interativo: Eticidade (Sittlichkeit) & Progresso da Liberdade na História em Hegel
// G. W. F. Hegel — Princípios da Filosofia do Direito (1821) & Lições sobre a Filosofia da História (1837)

import { escapeHtml } from "../markdown.js";

const NODES = [
  {
    id: "familia",
    group: "Eticidade",
    title: "Família",
    sub: "Unidade imediata",
    color: "#6d3b47",
    desc: "Primeira esfera da [[eticidade-sittlichkeit|eticidade]]: os indivíduos não se relacionam como átomos isolados, mas unidos pelo amor, confiança mútua, patrimônio comum e educação dos filhos.",
  },
  {
    id: "sociedade-civil",
    group: "Eticidade",
    title: "Sociedade Civil",
    sub: "Bürgerliche Gesellschaft",
    color: "#294c60",
    desc: "Esfera moderna do mercado, do trabalho, do direito e das corporações ([[sociedade-civil-hegel|sociedade civil]]). Cada um persegue seu interesse privado, mas só o realiza dependendo do sistema universal de necessidades.",
  },
  {
    id: "estado",
    group: "Eticidade",
    title: "Estado",
    sub: "Liberdade concreta",
    color: "#5b4b6e",
    desc: "Síntese ética que não anula a família nem a sociedade civil, mas garante as leis, os direitos e a coesão institucional na qual a liberdade subjetiva reconhece-se no bem comum. Só ao crepúsculo alça voo a [[coruja-de-minerva|coruja de Minerva]].",
  },
  {
    id: "historia",
    group: "História",
    title: "Arco da Liberdade",
    sub: "1 → Alguns → Todos",
    color: "#3b5f82",
    desc: "Nas Lições sobre a Filosofia da História, Hegel interpreta a história universal como progresso na consciência da liberdade: no Oriente apenas um é livre; na Grécia e Roma alguns são livres; no mundo moderno germânico todos são reconhecidos como livres em si.",
  },
  {
    id: "astucia",
    group: "História",
    title: "Astúcia da Razão",
    sub: "List der Vernunft",
    color: "#8c5230",
    desc: "Nada de grande se realiza na história sem paixão: pela [[astucia-da-razao|astúcia da razão]], interesses particulares e conflitos de indivíduos histórico-mundiais acabam produzindo transformações institucionais mais amplas do que eles próprios pretendiam.",
  },
];

export function mountHegelRightHistoryDiagram(container) {
  let activeId = "sociedade-civil";

  function render() {
    const current = NODES.find((n) => n.id === activeId) || NODES[0];
    const sittNodes = NODES.slice(0, 3);
    const histNodes = NODES.slice(3);
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">G. W. F. Hegel · Filosofia do Direito (1821) & Filosofia da História (1837)</span>
            <h3>Eticidade (Sittlichkeit) & Progresso da Liberdade</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 156" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="As três esferas da Eticidade e o arco histórico da liberdade em Hegel">
              ${sittNodes
                .map((n, idx) => {
                  const x = 18 + idx * 184;
                  return `
                    <rect x="${x}" y="14" width="156" height="62" rx="10" fill="color-mix(in srgb, ${n.color} 15%, var(--bg-subtle))" stroke="${n.color}" stroke-width="${activeId === n.id ? "2.6" : "1.5"}" />
                    <text x="${x + 78}" y="38" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="${n.color}">${escapeHtml(n.title.toUpperCase())}</text>
                    <text x="${x + 78}" y="57" text-anchor="middle" font-family="var(--font-sans)" font-size="8.2" fill="var(--text-secondary)">${escapeHtml(n.sub)}</text>
                    ${idx < 2 ? `<text x="${x + 170}" y="48" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">→</text>` : ""}
                  `;
                })
                .join("")}
              ${histNodes
                .map((n, idx) => {
                  const x = 44 + idx * 246;
                  return `
                    <rect x="${x}" y="92" width="224" height="48" rx="9" fill="color-mix(in srgb, ${n.color} 14%, var(--bg-subtle))" stroke="${n.color}" stroke-width="${activeId === n.id ? "2.5" : "1.4"}" />
                    <text x="${x + 112}" y="113" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="${n.color}">${escapeHtml(n.title.toUpperCase())}</text>
                    <text x="${x + 112}" y="129" text-anchor="middle" font-family="var(--font-sans)" font-size="8" fill="var(--text-secondary)">${escapeHtml(n.sub)}</text>
                  `;
                })
                .join("")}
              <text x="280" y="152" text-anchor="middle" font-family="var(--font-mono)" font-size="7.9" fill="var(--text-muted)">Sittlichkeit: onde liberdade subjetiva e instituições concretas se reconciliam na história</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${NODES.map((n) => `<button type="button" class="btn btn-sm ${n.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${n.id}">${escapeHtml(n.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.group)} · ${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc.replace(/\[\[[^|\]]+\|([^\]]+)\]\]/g, "$1"))}</p>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-item]").forEach((btn) =>
      btn.addEventListener("click", () => {
        activeId = btn.dataset.item;
        render();
      })
    );
  }
  render();
}

// Diagrama Interativo: Tipos de Dominação Legítima & Ética da Convicção × Responsabilidade
// Max Weber — A Ciência como Vocação (1919), A Política como Vocação (1919) & A Ética Protestante (1904–1905)

import { escapeHtml } from "../markdown.js";

const DOMINATIONS = [
  {
    id: "tradicional",
    title: "Dominação Tradicional",
    color: "#8c5230",
    desc: "Baseada na santidade dos costumes herdados ('o eterno ontem'), como nos patriarcados, reinos dinásticos e linhagens antigas.",
  },
  {
    id: "carismatica",
    title: "Dominação Carismática",
    color: "#9a4a3a",
    desc: "Baseada na devoção pessoal às qualidades extraordinárias (graça, heroísmo, profecia) atribuídas a um líder — intensa, porém instável e sujeita à rotinização.",
  },
  {
    id: "racional",
    title: "Dominação Racional-Legal",
    color: "#6d4c7d",
    desc: "Baseada na crença na legalidade de normas impessoais e estatutos: é o fundamento do Estado moderno, do monopólio legítimo da força e da burocracia.",
  },
];

const ETHICS = [
  {
    id: "conviccao",
    title: "Ética da Convicção",
    color: "#9a4a3a",
    desc: "Gesinnungsethik: age segundo a pureza absoluta da intenção e do princípio ('faça o bem e entregue o resultado a Deus'), recusando compromissos com meios ambíguos.",
  },
  {
    id: "responsabilidade",
    title: "Ética da Responsabilidade",
    color: "#3f6a58",
    desc: "Verantwortungsethik: avalia lucidamente as consequências previsíveis da própria ação — indispensável para quem maneja o poder e os meios violentos do Estado.",
  },
  {
    id: "sintese",
    title: "Vocação Política Madura",
    color: "#6d4c7d",
    desc: "Para Weber, as duas éticas não são absolutos excludentes, mas se complementam: o político autêntico une paixão ardente, senso de proporção e responsabilidade pelos efeitos.",
  },
];

export function mountWeberDominationEthicsDiagram(container) {
  let mode = "domination"; // "domination" | "ethics"
  let activeId = "tradicional";

  function render() {
    const items = mode === "domination" ? DOMINATIONS : ETHICS;
    const current = items.find((i) => i.id === activeId) || items[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Max Weber · 1904–1919</span>
            <h3>${mode === "domination" ? "Os 3 Tipos Puros de Dominação Legítima" : "Convicção × Responsabilidade na Política"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Max Weber">
            <button type="button" data-mode="domination" aria-pressed="${mode === "domination"}">Dominação</button>
            <button type="button" data-mode="ethics" aria-pressed="${mode === "ethics"}">Duas Éticas</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "domination"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 144" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Três tipos puros de dominação legítima em Max Weber">
                    ${DOMINATIONS.map((d, idx) => {
                      const x = 18 + idx * 180;
                      return `
                        <rect x="${x}" y="20" width="164" height="84" rx="11" fill="color-mix(in srgb, ${d.color} 15%, var(--bg-subtle))" stroke="${d.color}" stroke-width="${activeId === d.id ? "2.6" : "1.5"}" />
                        <text x="${x + 82}" y="52" text-anchor="middle" font-family="var(--font-mono)" font-size="9.0" font-weight="700" fill="${d.color}">${escapeHtml(d.title.replace("Dominação ", "").toUpperCase())}</text>
                        <text x="${x + 82}" y="76" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">${idx === 0 ? "Costume · Eterno ontem" : idx === 1 ? "Líder · Graça pessoal" : "Lei impessoal · Burocracia"}</text>
                      `;
                    }).join("")}
                    <text x="280" y="128" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">Estado = monopólio do uso legítimo da força física dentro de um território</text>
                  </svg>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 144" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Tensão complementar entre ética da convicção e ética da responsabilidade em Weber">
                    <rect x="20" y="22" width="188" height="78" rx="11" fill="color-mix(in srgb, #9a4a3a 15%, var(--bg-subtle))" stroke="#9a4a3a" stroke-width="${activeId === "conviccao" ? "2.6" : "1.5"}" />
                    <text x="114" y="54" text-anchor="middle" font-family="var(--font-mono)" font-size="9.0" font-weight="700" fill="#9a4a3a">CONVICÇÃO</text>
                    <text x="114" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">Gesinnungsethik</text>

                    <rect x="228" y="34" width="104" height="54" rx="27" fill="color-mix(in srgb, #6d4c7d 18%, var(--bg-subtle))" stroke="#6d4c7d" stroke-width="${activeId === "sintese" ? "2.6" : "1.6"}" />
                    <text x="280" y="65" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#6d4c7d">VOCAÇÃO</text>

                    <rect x="352" y="22" width="188" height="78" rx="11" fill="color-mix(in srgb, #3f6a58 15%, var(--bg-subtle))" stroke="#3f6a58" stroke-width="${activeId === "responsabilidade" ? "2.6" : "1.5"}" />
                    <text x="446" y="54" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" font-weight="700" fill="#3f6a58">RESPONSABILIDADE</text>
                    <text x="446" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">Verantwortungsethik</text>

                    <line x1="208" y1="61" x2="228" y2="61" stroke="#6d4c7d" stroke-width="1.6" />
                    <line x1="332" y1="61" x2="352" y2="61" stroke="#6d4c7d" stroke-width="1.6" />
                    <text x="280" y="128" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">“A política é um lento e forte perfurar de tábuas duras.” — Weber (1919)</text>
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
        activeId = mode === "domination" ? DOMINATIONS[0].id : ETHICS[0].id;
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

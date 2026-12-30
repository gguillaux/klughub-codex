// Diagrama Interativo: O Espectador Imparcial & A Divisão do Trabalho em Adam Smith
// Adam Smith — A Teoria dos Sentimentos Morais (1759) & A Riqueza das Nações (1776)

import { escapeHtml } from "../markdown.js";

const STAGES = [
  {
    id: "simpatia",
    title: "1. Simpatia Imaginativa",
    color: "#2d6a6a",
    desc: "Não sentimos diretamente o que o outro sente: colocamo-nos imaginativamente em sua situação. A simpatia nasce da concordância entre a paixão observada e o que o espectador aprovaria naquela circunstância.",
  },
  {
    id: "espectador",
    title: "2. Espectador Imparcial",
    color: "#1e5f74",
    desc: "Ao julgar a nós mesmos, criamos um 'juiz no peito' — o espectador imparcial e bem informado — capaz de moderar o amor-próprio e exigir proporção entre causa, afeto e ação.",
  },
  {
    id: "justica",
    title: "3. Justiça × Beneficência",
    color: "#7f4f24",
    desc: "A beneficência adorna a sociedade, mas não pode ser imposta pela força; a justiça é o pilar estrutural sem o qual o edifício social desmorona diante da injúria mútua.",
  },
];

const WEALTH_NODES = [
  {
    id: "alfinetes",
    title: "Divisão do Trabalho",
    color: "#3a6b4c",
    desc: "Na célebre fábrica de alfinetes, dividir a produção em cerca de 18 operações multiplica exponencialmente a produtividade por destreza, economia de tempo e invenção de ferramentas.",
  },
  {
    id: "troca",
    title: "Troca & Mercado",
    color: "#2d6a6a",
    desc: "A extensão do mercado limita a divisão do trabalho. Não esperamos o jantar da benevolência do açougueiro, do cervejeiro ou do padeiro, mas do cuidado deles com seu próprio interesse em trocas voluntárias.",
  },
  {
    id: "instituicoes",
    title: "Instituições & Estado",
    color: "#8c5230",
    desc: "Contra o mito do laissez-faire absoluto, Smith atribui ao soberano três deveres claros: defesa comum, administração imparcial da justiça e obras/educação pública que o interesse privado sozinho não sustenta.",
  },
];

export function mountSmithSympathyWealthDiagram(container) {
  let mode = "moral"; // "moral" | "wealth"
  let activeId = "simpatia";

  function render() {
    const items = mode === "moral" ? STAGES : WEALTH_NODES;
    const current = items.find((i) => i.id === activeId) || items[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Adam Smith · 1759–1776</span>
            <h3>${mode === "moral" ? "Simpatia & Espectador Imparcial" : "Divisão do Trabalho & Ordem Espontânea"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Adam Smith">
            <button type="button" data-mode="moral" aria-pressed="${mode === "moral"}">Moral (1759)</button>
            <button type="button" data-mode="wealth" aria-pressed="${mode === "wealth"}">Riqueza (1776)</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "moral"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 142" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Triângulo da simpatia e do espectador imparcial em Adam Smith">
                    <defs>
                      <marker id="smith-arrow-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M0,1 L10,5 L0,9 z" fill="#2d6a6a" />
                      </marker>
                    </defs>
                    <rect x="20" y="34" width="146" height="72" rx="11" fill="color-mix(in srgb, #2d6a6a 15%, var(--bg-subtle))" stroke="#2d6a6a" stroke-width="${activeId === "simpatia" ? "2.6" : "1.6"}" />
                    <text x="93" y="64" text-anchor="middle" font-family="var(--font-mono)" font-size="9.4" font-weight="700" fill="#2d6a6a">AGENTE</text>
                    <text x="93" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Paixão &amp; motivo</text>

                    <rect x="207" y="18" width="146" height="76" rx="11" fill="color-mix(in srgb, #1e5f74 16%, var(--bg-subtle))" stroke="#1e5f74" stroke-width="${activeId === "espectador" ? "2.6" : "1.6"}" />
                    <text x="280" y="48" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#1e5f74">ESPECTADOR</text>
                    <text x="280" y="63" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#1e5f74">IMPARCIAL</text>
                    <text x="280" y="80" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">Juiz interior</text>

                    <rect x="394" y="34" width="146" height="72" rx="11" fill="color-mix(in srgb, #7f4f24 15%, var(--bg-subtle))" stroke="#7f4f24" stroke-width="${activeId === "justica" ? "2.6" : "1.6"}" />
                    <text x="467" y="64" text-anchor="middle" font-family="var(--font-mono)" font-size="9.4" font-weight="700" fill="#7f4f24">JUSTIÇA</text>
                    <text x="467" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Pilar da sociedade</text>

                    <line x1="168" y1="62" x2="203" y2="56" stroke="#2d6a6a" stroke-width="1.8" marker-end="url(#smith-arrow-teal)" />
                    <line x1="355" y1="56" x2="390" y2="62" stroke="#2d6a6a" stroke-width="1.8" marker-end="url(#smith-arrow-teal)" />
                    <text x="280" y="128" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text-muted)">A simpatia aproxima afeto e razão — impedindo tanto o egoísmo cego quanto a indiferença</text>
                  </svg>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 142" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Ciclo entre divisão do trabalho, troca voluntária e instituições em Adam Smith">
                    <defs>
                      <marker id="smith-arrow-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M0,1 L10,5 L0,9 z" fill="#3a6b4c" />
                      </marker>
                    </defs>
                    <rect x="20" y="28" width="148" height="74" rx="11" fill="color-mix(in srgb, #3a6b4c 15%, var(--bg-subtle))" stroke="#3a6b4c" stroke-width="${activeId === "alfinetes" ? "2.6" : "1.6"}" />
                    <text x="94" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#3a6b4c">ESPECIALIZAÇÃO</text>
                    <text x="94" y="78" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">Fábrica de alfinetes</text>

                    <rect x="206" y="28" width="148" height="74" rx="11" fill="color-mix(in srgb, #2d6a6a 15%, var(--bg-subtle))" stroke="#2d6a6a" stroke-width="${activeId === "troca" ? "2.6" : "1.6"}" />
                    <text x="280" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#2d6a6a">TROCA &amp; PREÇOS</text>
                    <text x="280" y="78" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">Coordenação descentral.</text>

                    <rect x="392" y="28" width="148" height="74" rx="11" fill="color-mix(in srgb, #8c5230 15%, var(--bg-subtle))" stroke="#8c5230" stroke-width="${activeId === "instituicoes" ? "2.6" : "1.6"}" />
                    <text x="466" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#8c5230">INSTITUIÇÕES</text>
                    <text x="466" y="78" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">Justiça &amp; bens públicos</text>

                    <line x1="170" y1="65" x2="202" y2="65" stroke="#3a6b4c" stroke-width="1.8" marker-end="url(#smith-arrow-green)" />
                    <line x1="356" y1="65" x2="388" y2="65" stroke="#3a6b4c" stroke-width="1.8" marker-end="url(#smith-arrow-green)" />
                    <text x="280" y="128" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text-muted)">“Mão invisível” opera dentro de regras de justiça, confiança mútua e competição aberta</text>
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
        activeId = mode === "moral" ? STAGES[0].id : WEALTH_NODES[0].id;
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

// Diagrama Interativo: Contrato Social & Vontade Geral
// Jean-Jacques Rousseau — Do Contrato Social (1762) & Discurso sobre a Desigualdade (1755)

import { escapeHtml } from "../markdown.js";

const STAGES = [
  { id: "natureza", title: "Estado de Natureza", color: "#3b6e52", desc: "Liberdade natural, autopreservação (amour de soi) e piedade espontânea — antes da propriedade privada e da comparação social (amour-propre)." },
  { id: "desigualdade", title: "Propriedade & Desigualdade", color: "#7a3e3e", desc: "“O primeiro que cercou um terreno e disse: isto é meu...” — nascem a dependência mútua, a vaidade e as leis feitas pelos ricos para perpetuar privilégios." },
  { id: "contrato", title: "O Pacto Legítimo", color: "#2c4a6e", desc: "Cada cidadão entrega seus direitos à comunidade inteira — e, obedecendo à lei que ajudou a criar, permanece tão livre quanto antes." },
];

export function mountRousseauContractDiagram(container) {
  let mode = "will"; // "will" | "stages"
  let activeStage = "contrato";

  function render() {
    const st = STAGES.find((s) => s.id === activeStage) || STAGES[2];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Jean-Jacques Rousseau · 1755–1762</span>
            <h3>${mode === "will" ? "Vontade Geral × Vontade de Todos" : "Do Estado de Natureza ao Pacto Social"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Rousseau">
            <button type="button" data-mode="will" aria-pressed="${mode === "will"}">Vontade Geral</button>
            <button type="button" data-mode="stages" aria-pressed="${mode === "stages"}">Trajetória Histórica</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "will"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 150" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Comparação entre Vontade de Todos e Vontade Geral">
                    <rect x="14" y="16" width="250" height="118" rx="12" fill="var(--bg-subtle)" stroke="#7a3e3e" stroke-width="1.6" />
                    <text x="139" y="42" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#7a3e3e">VONTADE DE TODOS</text>
                    <text x="139" y="68" text-anchor="middle" font-family="var(--font-sans)" font-size="9.8" fill="var(--text)">Soma aritmética de interesses</text>
                    <text x="139" y="85" text-anchor="middle" font-family="var(--font-sans)" font-size="9.8" fill="var(--text)">particulares e facções</text>
                    <text x="139" y="112" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="var(--text-muted)">olha apenas para o interesse privado</text>

                    <rect x="296" y="16" width="250" height="118" rx="12" fill="color-mix(in srgb, #3b6e52 14%, var(--bg-subtle))" stroke="#3b6e52" stroke-width="2" />
                    <text x="421" y="42" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="#3b6e52">VONTADE GERAL</text>
                    <text x="421" y="68" text-anchor="middle" font-family="var(--font-sans)" font-size="9.8" fill="var(--text)">Orientação cívica voltada ao</text>
                    <text x="421" y="85" text-anchor="middle" font-family="var(--font-sans)" font-size="9.8" fill="var(--text)">bem comum e à lei igualitária</text>
                    <text x="421" y="112" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="#3b6e52">fundamento da soberania popular</text>
                  </svg>
                </div>
                <p style="margin:0; font-size:0.89rem; line-height:1.56; color:var(--text-secondary); text-align:center;">
                  “O homem nasce livre, e por toda parte encontra-se a ferros.” — <em>Do Contrato Social</em>, Livro I, Cap. 1
                </p>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 580 120" width="100%" style="max-width:580px; height:auto;" role="img" aria-label="Etapas do estado de natureza ao contrato social">
                    <defs>
                      <marker id="rousArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>
                    ${STAGES.map((s, idx) => {
                      const x = 14 + idx * 190;
                      const active = s.id === activeStage;
                      return `
                        ${idx > 0 ? `<line x1="${x - 16}" y1="60" x2="${x - 2}" y2="60" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#rousArrow)" />` : ""}
                        <g data-stage="${s.id}" style="cursor:pointer;">
                          <rect x="${x}" y="26" width="172" height="68" rx="10"
                            fill="${active ? `color-mix(in srgb, ${s.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${s.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${x + 86}" y="64" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="${active ? s.color : "var(--text)"}">${escapeHtml(s.title)}</text>
                        </g>
                      `;
                    }).join("")}
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${st.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">${escapeHtml(st.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(st.desc)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.mode; render(); }));
    container.querySelectorAll("[data-stage]").forEach((b) => b.addEventListener("click", () => { activeStage = b.dataset.stage; render(); }));
  }
  render();
}

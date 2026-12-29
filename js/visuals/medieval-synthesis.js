// Diagrama Interativo: O Tempo em Agostinho & Essência/Existência em Tomás de Aquino
// Filosofia Medieval — Confissões (Livro XI) & De ente et essentia

import { escapeHtml } from "../markdown.js";

const AUG_TIME = [
  { id: "passado", label: "Presente do Passado", faculty: "Memória (memoria)", color: "#6e4b2a", desc: "O passado já não existe fora da alma — subsiste como lembrança viva inscrita na memória." },
  { id: "presente", label: "Presente do Presente", faculty: "Atenção (contuitus)", color: "#3b4f75", desc: "O instante fugaz sem duração fixa que atravessa a mente consciente antes de escorrer para o passado." },
  { id: "futuro", label: "Presente do Futuro", faculty: "Expectativa (exspectatio)", color: "#4b6b52", desc: "O futuro ainda não é — existe apenas como antecipação presente na imaginação e na esperança." },
];

const THOMIST = [
  { id: "essencia", title: "Essência (essentia)", color: "#3b4f75", desc: "O que uma coisa é — sua definição inteligível (ex.: ser 'animal racional' em todo ser humano)." },
  { id: "existencia", title: "Existência (esse)", color: "#6e4b2a", desc: "O ato pelo qual essa essência existe de fato na realidade concreta. Em seres finitos, essência e existência são distintas." },
  { id: "deus", title: "Ato Puro (Deus)", color: "#9a6b24", desc: "Em Deus apenas, segundo Tomás, a essência é idêntica ao próprio ato de existir (ipsum esse subsistens)." },
];

export function mountMedievalSynthesisDiagram(container) {
  let mode = "augustine"; // "augustine" | "aquinas"
  let activeAug = "presente";
  let activeTh = "existencia";

  function render() {
    const aug = AUG_TIME.find((a) => a.id === activeAug) || AUG_TIME[1];
    const th = THOMIST.find((t) => t.id === activeTh) || THOMIST[1];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Filosofia Medieval · Agostinho &amp; Tomás de Aquino</span>
            <h3>${mode === "augustine" ? "Os Três Tempos na Alma (Distentio Animi)" : "Essência × Existência (De ente et essentia)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama medieval">
            <button type="button" data-mode="augustine" aria-pressed="${mode === "augustine"}">Agostinho · Tempo</button>
            <button type="button" data-mode="aquinas" aria-pressed="${mode === "aquinas"}">Tomás · Ser</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "augustine"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 580 140" width="100%" style="max-width:580px; height:auto;" role="img" aria-label="Três dimensões do tempo presentes na alma humana">
                    <defs>
                      <marker id="medArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>
                    ${AUG_TIME.map((a, idx) => {
                      const x = 16 + idx * 190;
                      const active = a.id === activeAug;
                      return `
                        ${idx > 0 ? `<line x1="${x - 16}" y1="68" x2="${x - 2}" y2="68" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#medArrow)" />` : ""}
                        <g data-aug="${a.id}" style="cursor:pointer;">
                          <rect x="${x}" y="26" width="170" height="84" rx="10"
                            fill="${active ? `color-mix(in srgb, ${a.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${a.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${x + 85}" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="${a.color}">${escapeHtml(a.label)}</text>
                          <text x="${x + 85}" y="80" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">${escapeHtml(a.faculty)}</text>
                        </g>
                      `;
                    }).join("")}
                    <text x="290" y="130" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" fill="var(--text-muted)">“Se ninguém me pergunta, eu sei; se quero explicar, não sei.” — Confissões, XI</text>
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${aug.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">${escapeHtml(aug.label)} — ${escapeHtml(aug.faculty)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(aug.desc)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 580 140" width="100%" style="max-width:580px; height:auto;" role="img" aria-label="Composição essência e existência nos seres finitos e identidade em Deus">
                    ${THOMIST.map((t, idx) => {
                      const x = 16 + idx * 190;
                      const active = t.id === activeTh;
                      return `
                        ${idx === 1 ? `<text x="${x - 9}" y="73" text-anchor="middle" font-family="var(--font-mono)" font-size="16" font-weight="700" fill="var(--text-muted)">+</text>` : ""}
                        ${idx === 2 ? `<text x="${x - 9}" y="73" text-anchor="middle" font-family="var(--font-mono)" font-size="15" font-weight="700" fill="var(--text-muted)">→</text>` : ""}
                        <g data-th="${t.id}" style="cursor:pointer;">
                          <rect x="${x}" y="26" width="170" height="84" rx="10"
                            fill="${active ? `color-mix(in srgb, ${t.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${t.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${x + 85}" y="62" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="${t.color}">${escapeHtml(t.title.split(" (")[0])}</text>
                          <text x="${x + 85}" y="82" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-muted)">${escapeHtml(t.id === "deus" ? "essência = esse" : t.id === "essencia" ? "potência / o que é" : "ato / que é")}</text>
                        </g>
                      `;
                    }).join("")}
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${th.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">${escapeHtml(th.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(th.desc)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => { mode = btn.dataset.mode; render(); });
    });
    container.querySelectorAll("[data-aug]").forEach((el) => {
      el.addEventListener("click", () => { activeAug = el.dataset.aug; render(); });
    });
    container.querySelectorAll("[data-th]").forEach((el) => {
      el.addEventListener("click", () => { activeTh = el.dataset.th; render(); });
    });
  }

  render();
}

// Diagrama Interativo: O Pêndulo da Vontade & Os 3 Pilares da Sabedoria de Vida — Arthur Schopenhauer

import { escapeHtml } from "../markdown.js";

const PILLARS = [
  {
    id: "ist",
    title: "1. O que se é (Personalidade)",
    german: "Was einer ist",
    color: "#2e6b62",
    rank: "Peso decisivo",
    desc: "Saúde, serenidade de temperamento, clareza de espírito, caráter moral e riqueza interior. É o único bem que você carrega sempre consigo e que ninguém pode confiscar.",
    ref: "Aforismos para a Sabedoria de Vida, Cap. II",
  },
  {
    id: "hat",
    title: "2. O que se tem (Bens Materiais)",
    german: "Was einer hat",
    color: "#9c6615",
    rank: "Meio instrumental",
    desc: "Patrimônio e segurança material importam sobretudo para proteger a independência e a liberdade do espírito — acima do suficiente, a busca infinita por riqueza volta a alimentar a ansiedade da Vontade.",
    ref: "Aforismos para a Sabedoria de Vida, Cap. III",
  },
  {
    id: "vorstellt",
    title: "3. O que se representa (Opinião Alheia)",
    german: "Was einer vorstellt",
    color: "#9e3b2e",
    rank: "Fonte frequente de ilusão",
    desc: "Reputação, status, honra exterior e fama. Segundo Schopenhauer, é um erro clássico depositar nossa felicidade na cabeça alheia — algo instável e fora de nosso controle.",
    ref: "Aforismos para a Sabedoria de Vida, Cap. IV",
  },
];

export function mountSchopenhauerWillDiagram(container) {
  let mode = "pendulum"; // "pendulum" | "pillars"
  let slider = 50;
  let activePillar = "ist";

  function render() {
    const isPain = slider < 30;
    const isBoredom = slider > 70;
    const zoneColor = isPain ? "#9e3b2e" : isBoredom ? "#4a4e69" : "#2e6b62";
    const zoneTitle = isPain
      ? "Polo da Dor (Carência & Desejo)"
      : isBoredom
      ? "Polo do Tédio (Saturação & Vazio)"
      : "Pausa da Vontade: Arte, Contemplação & Compaixão";
    const zoneDesc = isPain
      ? "Enquanto a Vontade deseja algo que não possui, o ser humano sofre pela falta. Cada desejo satisfeito logo gera outro desejo."
      : isBoredom
      ? "Quando todos os desejos imediatos são saciados sem esforço, instala-se o peso vazio do tédio — prova de que a existência oscila entre dois polos negativos."
      : "Na contemplação estética desinteressada (sobretudo na música), na filosofia e na compaixão (Mitleid), o sujeito suspende por instantes o jogo cego da Vontade.";

    const p = PILLARS.find((item) => item.id === activePillar) || PILLARS[0];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Arthur Schopenhauer · 1819 / 1851</span>
            <h3>${mode === "pendulum" ? "O Pêndulo da Vontade: Dor ↔ Tédio" : "Os 3 Pilares da Sabedoria de Vida"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="pendulum" aria-pressed="${mode === "pendulum"}">Pêndulo</button>
            <button type="button" data-mode="pillars" aria-pressed="${mode === "pillars"}">3 Pilares</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "pendulum"
              ? `
                <div style="margin-bottom:1rem;">
                  <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.72rem; color:var(--text-muted); margin-bottom:0.4rem;">
                    <span style="color:#9e3b2e;">← Dor (Carência)</span>
                    <strong style="color:#2e6b62;">Contemplação</strong>
                    <span style="color:#4a4e69;">Tédio (Saturação) →</span>
                  </div>
                  <input type="range" min="0" max="100" value="${slider}" data-slider style="width:100%; accent-color:${zoneColor}; cursor:pointer;" aria-label="Posição do pêndulo entre dor e tédio" />
                  <svg viewBox="0 0 520 118" width="100%" style="max-width:560px; height:auto; display:block; margin:0.35rem auto 0;" aria-hidden="true">
                    <path d="M 100 84 Q 260 116 420 84" fill="none" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />
                    <circle cx="260" cy="12" r="5" fill="var(--text-muted)" />
                    <line x1="260" y1="12" x2="${110 + slider * 3}" y2="${84 + Math.sin((slider / 100) * Math.PI) * 14}" stroke="${zoneColor}" stroke-width="2.5" />
                    <circle cx="${110 + slider * 3}" cy="${84 + Math.sin((slider / 100) * Math.PI) * 14}" r="14" fill="${zoneColor}" stroke="var(--bg-elevated)" stroke-width="2.5" />
                    <text x="95" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#9e3b2e">DOR</text>
                    <text x="260" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#2e6b62">ARTE / PAUSA</text>
                    <text x="425" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#4a4e69">TÉDIO</text>
                  </svg>
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${zoneColor};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.1rem; color:${zoneColor};">${escapeHtml(zoneTitle)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(zoneDesc)}</p>
                </div>
              `
              : `
                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
                  ${PILLARS.map(
                    (item) => `<button type="button" class="btn btn-sm ${item.id === activePillar ? "btn-primary" : "btn-secondary"}" data-pillar="${item.id}">${escapeHtml(item.title)}</button>`
                  ).join("")}
                </div>
                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${p.color};">
                  <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:0.35rem; margin-bottom:0.3rem;">
                    <h4 style="margin:0; font-family:var(--font-serif); font-size:1.1rem;">${escapeHtml(p.title)} <span style="font-weight:400; color:var(--text-muted); font-size:0.9rem;">(${escapeHtml(p.german)})</span></h4>
                    <span style="font-family:var(--font-mono); font-size:0.7rem; color:${p.color};">${escapeHtml(p.rank)}</span>
                  </div>
                  <p style="margin:0 0 0.45rem; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(p.desc)}</p>
                  <p style="margin:0; font-size:0.78rem; color:var(--text-muted);">${escapeHtml(p.ref)}</p>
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
    container.querySelector("[data-slider]")?.addEventListener("input", (e) => {
      slider = Number(e.target.value);
      render();
    });
    container.querySelectorAll("[data-pillar]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activePillar = btn.dataset.pillar;
        render();
      });
    });
  }

  render();
}

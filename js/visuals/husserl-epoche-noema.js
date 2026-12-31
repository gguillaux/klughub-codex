// Diagrama Interativo: Epoché, Intencionalidade, Noese & Noema em Edmund Husserl
// Edmund Husserl — A Filosofia como Ciência Rigorosa (1911) & Ideias I (1913)

import { escapeHtml } from "../markdown.js";

const STEPS = [
  { id: "atitude", title: "1. Atitude Natural", color: "#35686b", desc: "Na vida cotidiana assumimos espontaneamente (a 'tese geral') que o mundo existe independente de nossa consciência, como um fato dado e óbvio." },
  { id: "epoche", title: "2. Epoché (Entre Parênteses)", color: "#2d5a6b", desc: "A suspensão do juízo não nega o mundo: apenas coloca entre parênteses a tese de existência exterior para descrever rigorosamente como os fenômenos aparecem à consciência." },
  { id: "noese", title: "3. Noese (Ato Intencional)", color: "#38667a", desc: "O polo subjetivo da experiência consciente — o modo de visar (perceber, lembrar, imaginar, julgar, duvidar). Toda consciência é sempre 'consciência de algo'." },
  { id: "noema", title: "4. Noema (Sentido Visado)", color: "#28645d", desc: "O polo objetivo correlato ao ato — a coisa exatamente tal como aparece e é significada na vivência (ex.: a árvore percebida, não a hipótese física sobre ela)." },
];

export function mountHusserlEpocheNoemaDiagram(container) {
  let activeId = "epoche";

  function render() {
    const current = STEPS.find((s) => s.id === activeId) || STEPS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Edmund Husserl · Ideias I (1913)</span>
            <h3>Epoché, Intencionalidade, Noese & Noema</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Estrutura da epoché fenomenológica, noese e noema em Husserl">
              ${STEPS.map((s, idx) => {
                const x = 14 + idx * 136;
                return `
                  <rect x="${x}" y="18" width="124" height="78" rx="10" fill="color-mix(in srgb, ${s.color} 15%, var(--bg-subtle))" stroke="${s.color}" stroke-width="${activeId === s.id ? "2.6" : "1.5"}" />
                  <text x="${x + 62}" y="46" text-anchor="middle" font-family="var(--font-mono)" font-size="8.2" font-weight="700" fill="${s.color}">${idx === 0 ? "ATITUDE NATURAL" : idx === 1 ? "EPOCHÉ" : idx === 2 ? "NOESE" : "NOEMA"}</text>
                  <text x="${x + 62}" y="68" text-anchor="middle" font-family="var(--font-sans)" font-size="8.1" fill="var(--text-secondary)">${idx === 0 ? "Tese geral" : idx === 1 ? "[ ... ] suspensão" : idx === 2 ? "Ato de visar" : "Sentido visado"}</text>
                `;
              }).join("")}
              <text x="280" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="8.2" fill="var(--text-muted)">“Zu den Sachen selbst!” — retorno às coisas mesmas tal como se dão à experiência</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${STEPS.map((s) => `<button type="button" class="btn btn-sm ${s.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${s.id}">${escapeHtml(s.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc)}</p>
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

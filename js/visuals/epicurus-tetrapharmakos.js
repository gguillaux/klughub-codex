// Diagrama Interativo: Tetrapharmakos & Hierarquia dos Desejos em Epicuro
// Epicuro — Carta a Meneceu & Máximas Principais

import { escapeHtml } from "../markdown.js";

const REMEDIES = [
  { id: "deuses", title: "1. Não temer os deuses", color: "#2e5e4e", desc: "Os deuses bem-aventurados não se ocupam em punir ou premiar mortais: a serenidade cósmica não inspira terror religioso." },
  { id: "morte", title: "2. Não temer a morte", color: "#3c6e47", desc: "Quando existimos, a morte não está presente; quando a morte chega, já não existimos. Ela nada é para nós." },
  { id: "bem", title: "3. O bem é fácil de obter", color: "#2a6f68", desc: "O que realmente precisamos para a ataraxia e a aponia (pão, água, abrigo e amizade) está ao alcance de quem vive com sobriedade." },
  { id: "mal", title: "4. O mal é suportável", color: "#7c5c2d", desc: "A dor aguda dura pouco; a dor crônica costuma ser leve e compensada pelas boas lembranças e pela companhia dos amigos." },
];

const DESIRES = [
  { id: "nat-nec", title: "Naturais e Necessários", color: "#2e5e4e", desc: "Alimentação simples, sono, abrigo, filosofia e amizade. Satisfazê-los traz paz duradoura (aponia e ataraxia)." },
  { id: "nat-nao", title: "Naturais, não Necessários", color: "#2a6f68", desc: "Banquetes sofisticados, prazeres variados. Podem ser desfrutados com moderação, mas nunca devem gerar dependência." },
  { id: "vaos", title: "Vãos e Artificiais", color: "#874356", desc: "Fama ilimitada, poder político e riqueza infinita. Nascem de opiniões falsas e nunca trazem saciedade real." },
];

export function mountEpicurusTetrapharmakosDiagram(container) {
  let mode = "remedies";
  let activeId = "deuses";

  function render() {
    const items = mode === "remedies" ? REMEDIES : DESIRES;
    const current = items.find((i) => i.id === activeId) || items[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Epicuro · O Jardim (c. 307 a.C.)</span>
            <h3>${mode === "remedies" ? "Os 4 Remédios (Tetrapharmakos)" : "Classificação dos Desejos"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Epicuro">
            <button type="button" data-mode="remedies" aria-pressed="${mode === "remedies"}">Tetrapharmakos</button>
            <button type="button" data-mode="desires" aria-pressed="${mode === "desires"}">Desejos</button>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Diagrama visual do tetrapharmakos e dos desejos em Epicuro">
              ${
                mode === "remedies"
                  ? REMEDIES.map((r, i) => {
                      const x = 12 + i * 136;
                      return `
                        <rect x="${x}" y="20" width="126" height="76" rx="10" fill="color-mix(in srgb, ${r.color} 15%, var(--bg-subtle))" stroke="${r.color}" stroke-width="${activeId === r.id ? "2.6" : "1.5"}" />
                        <text x="${x + 63}" y="50" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="${r.color}">REMÉDIO 0${i + 1}</text>
                        <text x="${x + 63}" y="72" text-anchor="middle" font-family="var(--font-sans)" font-size="8.5" fill="var(--text)">${escapeHtml(r.title.replace(/^\d+\.\s*/, ""))}</text>
                      `;
                    }).join("")
                  : DESIRES.map((d, i) => {
                      const x = 22 + i * 176;
                      return `
                        <rect x="${x}" y="20" width="164" height="76" rx="10" fill="color-mix(in srgb, ${d.color} 15%, var(--bg-subtle))" stroke="${d.color}" stroke-width="${activeId === d.id ? "2.6" : "1.5"}" />
                        <text x="${x + 82}" y="50" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" font-weight="700" fill="${d.color}">${i === 0 ? "ESSENCIAL" : i === 1 ? "MODERAR" : "EVITAR"}</text>
                        <text x="${x + 82}" y="72" text-anchor="middle" font-family="var(--font-sans)" font-size="8.4" fill="var(--text)">${escapeHtml(d.title)}</text>
                      `;
                    }).join("")
              }
              <text x="280" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">Prazer sábio = Aponia (ausência de dor no corpo) + Ataraxia (serenidade na alma)</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${items.map((i) => `<button type="button" class="btn btn-sm ${i.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${i.id}">${escapeHtml(i.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc)}</p>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((btn) =>
      btn.addEventListener("click", () => {
        mode = btn.dataset.mode;
        activeId = mode === "remedies" ? REMEDIES[0].id : DESIRES[0].id;
        render();
      })
    );
    container.querySelectorAll("[data-item]").forEach((btn) =>
      btn.addEventListener("click", () => {
        activeId = btn.dataset.item;
        render();
      })
    );
  }
  render();
}

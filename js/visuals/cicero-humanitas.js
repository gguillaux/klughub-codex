// Diagrama Interativo: Honestum × Utile & As 4 Virtudes Cardeais em Cícero
// Marco Túlio Cícero — De Officiis (Dos Deveres), Laelius (Amizade) & Cato Maior (Velhice)

import { escapeHtml } from "../markdown.js";

const DILEMMAS = [
  {
    id: "graos",
    title: "O Mercador de Rodes (III, 50–53)",
    color: "#3b5f82",
    desc: "Um mercador chega com trigo a uma cidade faminta sabendo que outros navios chegam logo atrás. Deve avisar ou calar para lucrar mais? Cícero sustenta que ocultar a informação por ganho privado viola o honestum e a boa-fé cívica.",
  },
  {
    id: "piratas",
    title: "Promessa sob Coerção (III, 107)",
    color: "#8c4a52",
    desc: "É obrigatório cumprir um juramento arrancado à força por piratas? Cícero distingue o pacto entre cidadãos sob o direito comum da violência do inimigo de todos — a justiça exige discernimento racional, não formalismo cego.",
  },
  {
    id: "giges",
    title: "O Anel de Giges (III, 38)",
    color: "#7a5c2e",
    desc: "Retomando Platão, Cícero pergunta: se pudesses agir invisível e impune, trairias a justiça? A resposta é categórica: o verdadeiramente útil nunca se separa da retidão moral.",
  },
];

const VIRTUES = [
  { label: "Prudência", sub: "Sabedoria prática", color: "#3b5f82" },
  { label: "Justiça", sub: "Bem comum & boa-fé", color: "#3b6e52" },
  { label: "Fortaleza", sub: "Grandeza de alma", color: "#8c4a52" },
  { label: "Temperança", sub: "Decorum & medida", color: "#7a5c2e" },
];

export function mountCiceroHumanitasDiagram(container) {
  let mode = "honestum"; // "honestum" | "virtues"
  let activeDilemma = "graos";

  function render() {
    const dil = DILEMMAS.find((d) => d.id === activeDilemma) || DILEMMAS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Cícero · De Officiis (44 a.C.)</span>
            <h3>${mode === "honestum" ? "Honestum × Utile (Dilemas Morais)" : "As 4 Virtudes Cardeais & Humanitas"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Cícero">
            <button type="button" data-mode="honestum" aria-pressed="${mode === "honestum"}">Honestum × Utile</button>
            <button type="button" data-mode="virtues" aria-pressed="${mode === "virtues"}">4 Virtudes</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "honestum"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 128" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Convergência entre o honesto e o verdadeiramente útil em Cícero">
                    <rect x="20" y="18" width="220" height="86" rx="12" fill="color-mix(in srgb, #3b5f82 15%, var(--bg-subtle))" stroke="#3b5f82" stroke-width="2" />
                    <text x="130" y="49" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#3b5f82">HONESTUM</text>
                    <text x="130" y="70" text-anchor="middle" font-family="var(--font-sans)" font-size="9.4" fill="var(--text)">Retidão moral · Dever</text>
                    <text x="130" y="87" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">dignidade intrínseca</text>

                    <text x="280" y="68" text-anchor="middle" font-family="var(--font-serif)" font-size="22" font-weight="700" fill="var(--gold, #b88a35)">=</text>

                    <rect x="320" y="18" width="220" height="86" rx="12" fill="color-mix(in srgb, #3b6e52 15%, var(--bg-subtle))" stroke="#3b6e52" stroke-width="2" />
                    <text x="430" y="49" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#3b6e52">VERUM UTILE</text>
                    <text x="430" y="70" text-anchor="middle" font-family="var(--font-sans)" font-size="9.4" fill="var(--text)">Verdadeira utilidade</text>
                    <text x="430" y="87" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">bem comum duradouro</text>
                  </svg>
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${DILEMMAS.map((d) => `<button type="button" class="btn btn-sm ${d.id === activeDilemma ? "btn-primary" : "btn-secondary"}" data-dil="${d.id}">${escapeHtml(d.title)}</button>`).join("")}
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${dil.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${dil.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(dil.title)}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(dil.desc)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.8rem;">
                  <svg viewBox="0 0 560 155" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="As quatro virtudes cardeais que sustentam a humanitas ciceroniana">
                    ${VIRTUES.map((v, idx) => {
                      const x = 14 + idx * 136;
                      return `
                        <rect x="${x}" y="20" width="124" height="92" rx="10" fill="color-mix(in srgb, ${v.color} 15%, var(--bg-subtle))" stroke="${v.color}" stroke-width="1.8" />
                        <text x="${x + 62}" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="${v.color}">${escapeHtml(v.label)}</text>
                        <text x="${x + 62}" y="82" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">${escapeHtml(v.sub)}</text>
                      `;
                    }).join("")}
                    <text x="280" y="139" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="var(--text-muted)">“Non nobis solum nati sumus” — Não nascemos apenas para nós mesmos (De Officiis, I, 22)</text>
                  </svg>
                </div>
              `
          }
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.mode; render(); }));
    container.querySelectorAll("[data-dil]").forEach((b) => b.addEventListener("click", () => { activeDilemma = b.dataset.dil; render(); }));
  }

  render();
}

// Diagrama Interativo: Sólidos Platônicos, Chóra & Atlântida — Timeu & Crítias (Platão)

import { escapeHtml } from "../markdown.js";

const SOLIDS = [
  {
    key: "fogo",
    name: "Tetraedro",
    element: "Fogo",
    faces: "4 triângulos equiláteros",
    color: "#c04b33",
    desc: "O mais leve e agudo dos sólidos: penetra e corta os outros corpos, explicando a sensação de calor e ardor (56a).",
    svg: `<polygon points="100,26 162,134 38,134" fill="rgba(192,75,51,0.18)" stroke="#c04b33" stroke-width="2"/><line x1="100" y1="26" x2="100" y2="100" stroke="#c04b33" stroke-width="1.4" stroke-dasharray="4 3"/><line x1="38" y1="134" x2="100" y2="100" stroke="#c04b33" stroke-width="1.4" stroke-dasharray="4 3"/><line x1="162" y1="134" x2="100" y2="100" stroke="#c04b33" stroke-width="1.4" stroke-dasharray="4 3"/>`,
  },
  {
    key: "terra",
    name: "Hexaedro (Cubo)",
    element: "Terra",
    faces: "6 quadrados",
    color: "#7a5c2e",
    desc: "O mais estável e difícil de mover; não se transforma em fogo, ar ou água porque usa triângulos retângulos isósceles próprios (55e).",
    svg: `<rect x="52" y="56" width="72" height="72" fill="rgba(122,92,46,0.18)" stroke="#7a5c2e" stroke-width="2"/><polygon points="52,56 80,32 152,32 124,56" fill="rgba(122,92,46,0.12)" stroke="#7a5c2e" stroke-width="1.8"/><polygon points="124,56 152,32 152,104 124,128" fill="rgba(122,92,46,0.25)" stroke="#7a5c2e" stroke-width="1.8"/>`,
  },
  {
    key: "ar",
    name: "Octaedro",
    element: "Ar",
    faces: "8 triângulos equiláteros",
    color: "#2f5f98",
    desc: "Intermediário entre o fogo e a água: móvel e leve, pode decompor-se em partículas de fogo ou recompor-se em água (56b).",
    svg: `<polygon points="100,20 158,86 100,152 42,86" fill="rgba(47,95,152,0.18)" stroke="#2f5f98" stroke-width="2"/><line x1="42" y1="86" x2="158" y2="86" stroke="#2f5f98" stroke-width="1.5"/><line x1="100" y1="20" x2="100" y2="152" stroke="#2f5f98" stroke-width="1.2" stroke-dasharray="4 3"/>`,
  },
  {
    key: "agua",
    name: "Icosaedro",
    element: "Água",
    faces: "20 triângulos equiláteros",
    color: "#28645d",
    desc: "O maior e mais fluido dos sólidos de base triangular; aproxima-se da forma esférica e rola com facilidade (56b).",
    svg: `<polygon points="100,20 154,52 154,118 100,150 46,118 46,52" fill="rgba(40,100,93,0.16)" stroke="#28645d" stroke-width="2"/><polygon points="100,48 142,108 58,108" fill="rgba(40,100,93,0.22)" stroke="#28645d" stroke-width="1.5"/><line x1="100" y1="20" x2="100" y2="48" stroke="#28645d" stroke-width="1.2"/><line x1="46" y1="52" x2="100" y2="48" stroke="#28645d" stroke-width="1.2"/><line x1="154" y1="52" x2="100" y2="48" stroke="#28645d" stroke-width="1.2"/>`,
  },
  {
    key: "cosmos",
    name: "Dodecaedro",
    element: "Todo o Cosmos",
    faces: "12 pentágonos regulares",
    color: "#6c4f7d",
    desc: "O quinto sólido: empregado pelo Demiurgo para 'bordar' a esfera do universo inteiro com constelações (55c).",
    svg: `<polygon points="100,22 154,60 134,126 66,126 46,60" fill="rgba(108,79,125,0.18)" stroke="#6c4f7d" stroke-width="2"/><polygon points="100,48 130,70 119,104 81,104 70,70" fill="rgba(108,79,125,0.14)" stroke="#6c4f7d" stroke-width="1.4"/><line x1="100" y1="22" x2="100" y2="48" stroke="#6c4f7d" stroke-width="1.2"/><line x1="154" y1="60" x2="130" y2="70" stroke="#6c4f7d" stroke-width="1.2"/><line x1="134" y1="126" x2="119" y2="104" stroke="#6c4f7d" stroke-width="1.2"/><line x1="66" y1="126" x2="81" y2="104" stroke="#6c4f7d" stroke-width="1.2"/><line x1="46" y1="60" x2="70" y2="70" stroke="#6c4f7d" stroke-width="1.2"/>`,
  },
];

export function mountPlatoCosmosDiagram(container) {
  let mode = "solidos";
  let activeSolid = 0;

  function render() {
    const s = SOLIDS[activeSolid];
    const bodyHtml =
      mode === "solidos"
        ? `
          <div style="display:flex; flex-wrap:wrap; gap:0.35rem; margin:0.65rem 0;">
            ${SOLIDS.map(
              (item, idx) =>
                `<button type="button" class="btn ${idx === activeSolid ? "btn-primary" : "btn-secondary"} btn-sm" data-solid-idx="${idx}">${escapeHtml(item.element)}</button>`
            ).join("")}
          </div>
          <div style="display:grid; grid-template-columns:180px minmax(0,1fr); gap:1rem; align-items:center;">
            <svg viewBox="0 0 200 170" role="img" aria-label="${escapeHtml(s.name)} (${escapeHtml(s.element)})" style="width:100%; max-width:180px; background:var(--bg-subtle); border-radius:var(--radius-sm); border:1px solid var(--border);">${s.svg}</svg>
            <div style="font-size:0.88rem; line-height:1.58;">
              <div style="font-family:var(--font-mono); font-size:0.7rem; color:${s.color}; text-transform:uppercase; font-weight:700;">${escapeHtml(s.faces)}</div>
              <h4 style="margin:0.2rem 0 0.4rem; font-size:1.12rem;">${escapeHtml(s.name)} — ${escapeHtml(s.element)}</h4>
              <p style="margin:0; color:var(--text-secondary);">${escapeHtml(s.desc)}</p>
              <p style="margin:0.55rem 0 0; font-size:0.8rem; color:var(--text-muted);">Tríade cosmológica do <em>Timeu</em> (48e–52c): <strong>Modelo Eterno</strong> (inteligível) + <strong>Chóra</strong> (receptáculo espacial) → <strong>Cópia Sensível</strong> (cosmos visível).</p>
            </div>
          </div>
        `
        : `
          <div style="display:grid; grid-template-columns:220px minmax(0,1fr); gap:1.1rem; align-items:center; margin-top:0.7rem;">
            <svg viewBox="0 0 220 220" role="img" aria-label="Anéis concêntricos de terra e água da cidadela da Atlântida no Crítias" style="width:100%; max-width:220px;">
              <circle cx="110" cy="110" r="98" fill="rgba(47,95,152,0.28)" stroke="#2f5f98" stroke-width="1.5"/>
              <circle cx="110" cy="110" r="78" fill="rgba(122,92,46,0.25)" stroke="#7a5c2e" stroke-width="1.5"/>
              <circle cx="110" cy="110" r="60" fill="rgba(47,95,152,0.34)" stroke="#2f5f98" stroke-width="1.5"/>
              <circle cx="110" cy="110" r="44" fill="rgba(122,92,46,0.3)" stroke="#7a5c2e" stroke-width="1.5"/>
              <circle cx="110" cy="110" r="30" fill="rgba(47,95,152,0.42)" stroke="#2f5f98" stroke-width="1.5"/>
              <circle cx="110" cy="110" r="18" fill="rgba(192,75,51,0.35)" stroke="#c04b33" stroke-width="1.8"/>
              <text x="110" y="114" text-anchor="middle" fill="var(--text)" font-size="8.5" font-weight="700">Clito</text>
            </svg>
            <div style="font-size:0.88rem; line-height:1.6; color:var(--text-secondary);">
              <h4 style="margin:0 0 0.45rem; font-size:1.05rem; color:var(--text);">Atenas Primordial × Atlântida (Crítias, 110c–121c)</h4>
              <p style="margin:0 0 0.45rem;"><strong>Atenas antiga (Atena &amp; Hefesto):</strong> moderação, terra fértil e guardiões sem propriedade privada — encarnação histórica da pólis de <em>A República</em>.</p>
              <p style="margin:0 0 0.45rem;"><strong>Atlântida (Posídon &amp; Clito):</strong> 3 anéis de mar e 2 de terra esculpidos ao redor da colina central, abundância de ouro e oricalco.</p>
              <p style="margin:0;"><strong>Queda por hýbris (121a–b):</strong> quando o elemento divino se diluiu no humano, a ganância substituiu a virtude — e Zeus convocou os deuses para julgar a ilha (onde o diálogo se interrompe).</p>
            </div>
          </div>
        `;

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div>
            <span class="diagram-eyebrow">Cosmologia &amp; Mito Político · Timeu &amp; Crítias</span>
            <h3>${mode === "solidos" ? "Os 5 Sólidos Platônicos & a Chóra" : "Anéis de Posídon: Atlântida vs. Atenas"}</h3>
            <p class="diagram-sub">${mode === "solidos" ? "A geometria molecular dos quatro elementos e da esfera cósmica no Timeu (53c–56c)." : "Contraste moral e geométrico entre a cidade justa e o império que cedeu à hýbris no Crítias."}</p>
          </div>
          <div class="segmented" role="group" aria-label="Alternar visualização">
            <button type="button" data-cos-mode="solidos" aria-pressed="${mode === "solidos"}">Timeu · Sólidos</button>
            <button type="button" data-cos-mode="atlantida" aria-pressed="${mode === "atlantida"}">Crítias · Atlântida</button>
          </div>
        </div>
        ${bodyHtml}
      </div>
    `;
    container.querySelectorAll("[data-cos-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.dataset.cosMode;
        render();
      });
    });
    container.querySelectorAll("[data-solid-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeSolid = Number(btn.dataset.solidIdx);
        render();
      });
    });
  }

  render();
}

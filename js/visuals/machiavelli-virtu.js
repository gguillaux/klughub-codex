// Diagrama Interativo: Virtù × Fortuna & Estabilidade Política — Nicolau Maquiavel

import { escapeHtml } from "../markdown.js";

export function mountMachiavelliVirtuDiagram(container) {
  let virtu = 65;
  let fortuna = 55;

  function assess() {
    const diff = virtu - fortuna;
    if (diff >= 20) {
      return {
        label: "Diques construídos · Estabilidade alta",
        color: "#28645d",
        text: "A virtù (previsão, leis, armas próprias e capacidade de adaptação) contém os impetos da fortuna como canais bem preparados no Capítulo XXV de O Príncipe.",
      };
    }
    if (diff >= -15) {
      return {
        label: "Tensão dinâmica · Equilíbrio frágil",
        color: "#9a6d28",
        text: "Situação típica da política real: força (leão) e astúcia (raposa) precisam se alternar conforme o vento dos tempos para evitar a ruína.",
      };
    }
    return {
      label: "Rio impetuoso · Risco de ruptura",
      color: "#8f2d2d",
      text: "A fortuna domina quando a comunidade descuida de instituições e armas próprias na calmaria. Sem preparo prévio, a crise arrasta o regime.",
    };
  }

  function renderSvg(res) {
    const angle = Math.max(-18, Math.min(18, (fortuna - virtu) * 0.28));
    const riverH = 26 + (fortuna / 100) * 62;
    const dikeH = 24 + (virtu / 100) * 76;
    return `
      <svg viewBox="0 0 640 205" role="img" aria-label="Balança e dique entre Virtù e Fortuna" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
        <!-- Esquerda: Balança Virtù x Fortuna -->
        <text x="170" y="24" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--text-muted)">BALANÇA POLÍTICA</text>
        <polygon points="170,126 150,174 190,174" fill="var(--border-strong)" />
        <g transform="rotate(${angle.toFixed(1)}, 170, 126)">
          <line x1="66" y1="126" x2="274" y2="126" stroke="${res.color}" stroke-width="5" stroke-linecap="round" />
          <rect x="48" y="88" width="70" height="34" rx="7" fill="#28645d" />
          <text x="83" y="109" text-anchor="middle" font-family="var(--font-sans)" font-size="10.5" font-weight="700" fill="#fff">Virtù ${virtu}%</text>
          <rect x="222" y="88" width="76" height="34" rx="7" fill="#8f2d2d" />
          <text x="260" y="109" text-anchor="middle" font-family="var(--font-sans)" font-size="10.5" font-weight="700" fill="#fff">Fortuna ${fortuna}%</text>
        </g>

        <!-- Direita: Metáfora do Rio e do Dique (Cap. XXV) -->
        <text x="485" y="24" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--text-muted)">METÁFORA DO RIO (CAP. XXV)</text>
        <rect x="355" y="42" width="256" height="134" rx="9" fill="var(--bg-elevated)" stroke="var(--border)" />
        <!-- Água da fortuna -->
        <rect x="366" y="${(166 - riverH).toFixed(1)}" width="122" height="${riverH.toFixed(1)}" rx="4" fill="#2a5c8a" opacity="0.72" />
        <text x="427" y="156" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" font-weight="700" fill="#fff">Rio (Fortuna)</text>
        <!-- Dique da virtù -->
        <rect x="492" y="${(166 - dikeH).toFixed(1)}" width="34" height="${dikeH.toFixed(1)}" rx="4" fill="#28645d" />
        <text x="509" y="${Math.max(58, 156 - dikeH).toFixed(1)}" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" font-weight="700" fill="#28645d">DIQUE</text>
        <!-- Cidade protegida -->
        <rect x="538" y="128" width="58" height="38" rx="4" fill="${virtu + 15 >= fortuna ? "var(--bg-subtle)" : "#8f2d2d"}" opacity="${virtu + 15 >= fortuna ? 1 : 0.25}" stroke="${res.color}" stroke-width="1.4" />
        <text x="567" y="151" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" font-weight="700" fill="var(--text)">Estado</text>
        ${riverH > dikeH + 2 ? `<path d="M 488 ${(166 - riverH + 6).toFixed(1)} Q 520 ${(160 - dikeH).toFixed(1)} 558 134" fill="none" stroke="#8f2d2d" stroke-width="2.4" stroke-dasharray="4 2" />` : ""}
      </svg>
    `;
  }

  function render() {
    const res = assess();
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Nicolau Maquiavel · 1513 / 1521</span>
            <h3>A Balança Virtù × Fortuna (O Príncipe, Cap. XXV)</h3>
          </div>
        </div>
        <div class="diagram-body">
          ${renderSvg(res)}
          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.85rem; margin-bottom:1rem;">
            <label style="display:flex; flex-direction:column; gap:0.35rem; font-size:0.82rem; font-weight:600; color:#28645d;">
              <span>Virtù (preparo, estratégia e energia cívica): <span data-v-out>${virtu}</span>%</span>
              <input type="range" min="0" max="100" value="${virtu}" data-slider="virtu" />
            </label>
            <label style="display:flex; flex-direction:column; gap:0.35rem; font-size:0.82rem; font-weight:600; color:#8f2d2d;">
              <span>Fortuna (acaso, crise e força dos tempos): <span data-f-out>${fortuna}</span>%</span>
              <input type="range" min="0" max="100" value="${fortuna}" data-slider="fortuna" />
            </label>
          </div>

          <div style="padding:0.95rem 1.15rem; border-radius:var(--radius-sm); background:color-mix(in srgb, ${res.color} 10%, var(--bg-subtle)); border-left:3px solid ${res.color}; margin-bottom:0.95rem;" data-assess-box>
            <strong style="display:block; color:${res.color}; font-family:var(--font-serif); font-size:1.05rem; margin-bottom:0.25rem;">${escapeHtml(res.label)}</strong>
            <p style="margin:0; font-size:0.86rem; color:var(--text-secondary); line-height:1.54;">${escapeHtml(res.text)}</p>
          </div>

          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:0.55rem;">
            <div style="padding:0.7rem 0.85rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
              <strong style="display:block; font-size:0.82rem; color:#8f2d2d;">Leão &amp; Raposa (Cap. XVIII)</strong>
              <span style="font-size:0.78rem; color:var(--text-secondary);">Força para intimidar lobos e astúcia para reconhecer armadilhas.</span>
            </div>
            <div style="padding:0.7rem 0.85rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
              <strong style="display:block; font-size:0.82rem; color:#28645d;">Armas Próprias (Arte da Guerra)</strong>
              <span style="font-size:0.78rem; color:var(--text-secondary);">Mercenários são inúteis e perigosos; a liberdade exige milícia cívica própria.</span>
            </div>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-slider]").forEach((inp) => {
      inp.addEventListener("input", () => {
        if (inp.dataset.slider === "virtu") virtu = Number(inp.value);
        else fortuna = Number(inp.value);
        render();
      });
    });
  }

  render();
}

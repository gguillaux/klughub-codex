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

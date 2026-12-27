// Diagrama Interativo: Tábula Rasa & Governo Limitado — John Locke

import { escapeHtml } from "../markdown.js";

export function mountLockeEmpiricismDiagram(container) {
  let mode = "mind"; // "mind" | "state"

  function render() {
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">John Locke · 1689</span>
            <h3>${mode === "mind" ? "Da Tábula Rasa às Ideias Complexas" : "Direitos Naturais & Separação de Poderes"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Locke">
            <button type="button" data-mode="mind" aria-pressed="${mode === "mind"}">Tábula Rasa</button>
            <button type="button" data-mode="state" aria-pressed="${mode === "state"}">Governo Limitado</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "mind"
              ? `
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.65rem; margin-bottom:0.9rem;">
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #2e6b8a 10%, var(--bg-subtle)); border-left:3px solid #2e6b8a;">
                    <strong style="font-family:var(--font-mono); font-size:0.7rem; color:#2e6b8a;">1. SENSAÇÃO (EXTERNA)</strong>
                    <p style="margin:0.25rem 0 0; font-size:0.83rem; color:var(--text-secondary);">Os sentidos gravam na folha em branco (<em>white paper</em>) cores, sons, extensão, movimento e solidez.</p>
                  </div>
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #28645d 10%, var(--bg-subtle)); border-left:3px solid #28645d;">
                    <strong style="font-family:var(--font-mono); font-size:0.7rem; color:#28645d;">2. REFLEXÃO (INTERNA)</strong>
                    <p style="margin:0.25rem 0 0; font-size:0.83rem; color:var(--text-secondary);">A mente observa suas próprias operações: perceber, pensar, duvidar, crer, raciocinar e querer.</p>
                  </div>
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.65rem;">
                  <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
                    <strong style="display:block; color:var(--text); font-size:0.86rem; margin-bottom:0.2rem;">Qualidades Primárias (no objeto)</strong>
                    <span style="font-size:0.8rem; color:var(--text-secondary);">Solidez, extensão, figura, número e movimento — inseparáveis dos corpos reais.</span>
                  </div>
                  <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
                    <strong style="display:block; color:var(--text); font-size:0.86rem; margin-bottom:0.2rem;">Qualidades Secundárias (na percepção)</strong>
                    <span style="font-size:0.8rem; color:var(--text-secondary);">Cor, sabor, som, calor e odor — poderes dos corpos de produzir sensações em nós.</span>
                  </div>
                </div>
              `
              : `
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(175px, 1fr)); gap:0.55rem; margin-bottom:0.9rem;">
                  <div style="padding:0.75rem 0.9rem; border-radius:var(--radius-sm); border-top:3px solid #2e6b8a; background:var(--bg-elevated); border:1px solid var(--border); border-top-width:3px;">
                    <strong style="display:block; font-size:0.84rem; color:#2e6b8a;">Vida</strong>
                    <span style="font-size:0.78rem; color:var(--text-secondary);">Direito natural anterior ao Estado; ninguém pode dispor arbitrariamente da vida alheia.</span>
                  </div>
                  <div style="padding:0.75rem 0.9rem; border-radius:var(--radius-sm); border-top:3px solid #28645d; background:var(--bg-elevated); border:1px solid var(--border); border-top-width:3px;">
                    <strong style="display:block; font-size:0.84rem; color:#28645d;">Liberdade</strong>
                    <span style="font-size:0.78rem; color:var(--text-secondary);">“Onde não há lei, não há liberdade” — proteção contra o arbítrio absoluto.</span>
                  </div>
                  <div style="padding:0.75rem 0.9rem; border-radius:var(--radius-sm); border-top:3px solid #9a6d28; background:var(--bg-elevated); border:1px solid var(--border); border-top-width:3px;">
                    <strong style="display:block; font-size:0.84rem; color:#9a6d28;">Propriedade</strong>
                    <span style="font-size:0.78rem; color:var(--text-secondary);">A mistura do trabalho pessoal com a natureza legitima o fruto do esforço.</span>
                  </div>
                </div>
                <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); font-size:0.84rem; color:var(--text-secondary); line-height:1.55;">
                  <strong style="color:var(--text);">Freios ao poder:</strong> Poder <strong>Legislativo</strong> (supremo, por consentimento) separado do <strong>Executivo</strong> e do <strong>Federativo</strong>. Se o governo trai a confiança pública, o povo conserva o <strong>direito de resistência</strong>.
                  Na <em>Carta acerca da Tolerância</em>, a consciência religiosa também fica fora do alcance da coerção estatal.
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
  }

  render();
}

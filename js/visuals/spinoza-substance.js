// Diagrama Interativo: Deus sive Natura, Conatus & Liberdade de Filosofar — Baruch Spinoza

import { escapeHtml } from "../markdown.js";

const NODES = {
  substancia: {
    label: "Substância Única (Deus sive Natura)",
    color: "#2e6b62",
    desc: "Existe apenas uma única substância infinita e causa de si mesma (causa sui). Não há um Deus criador fora do mundo: tudo o que existe está em Deus (imanência radical).",
    ref: "Ética, Parte I, Def. III & Prop. XV",
  },
  atributos: {
    label: "Paralelismo: Pensamento & Extensão",
    color: "#2b4f7c",
    desc: "Mente e corpo não são duas substâncias separadas que se combatem (contra Descartes), mas dois atributos paralelos da mesma realidade: 'a ordem e conexão das ideias é a mesma que a ordem e conexão das coisas'.",
    ref: "Ética, Parte II, Prop. VII",
  },
  conatus: {
    label: "Conatus & Afetos",
    color: "#8c3b5b",
    desc: "Todo ser singular esforça-se para perseverar em seu próprio ser (conatus). Quando nossa potência de agir aumenta, sentimos Alegria (Laetitia); quando diminui, sentimos Tristeza (Tristitia).",
    ref: "Ética, Parte III, Prop. VI–XI",
  },
  liberdade: {
    label: "Liberdade & Democracia",
    color: "#9c6615",
    desc: "Compreender as causas dos afetos conduz à liberdade racional e ao Amor Dei Intellectualis. Na política, o fim do Estado é garantir a liberdade de pensar e expressar sem medo nem superstição.",
    ref: "Ética, Parte V · TTP, Cap. XX",
  },
};

export function mountSpinozaSubstanceDiagram(container) {
  let mode = "ethics"; // "ethics" | "ttp"
  let active = "substancia";

  function render() {
    const n = NODES[active];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Baruch Spinoza · 1670 / 1677</span>
            <h3>${mode === "ethics" ? "Arquitetura da Ética (Deus sive Natura)" : "Servidão Passional × República Livre (TTP)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="ethics" aria-pressed="${mode === "ethics"}">Ética (Imanência)</button>
            <button type="button" data-mode="ttp" aria-pressed="${mode === "ttp"}">TTP (Política)</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "ethics"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:1rem;">
                  <svg viewBox="0 0 540 220" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Diagrama da substância única de Spinoza">
                    <!-- Conexões -->
                    <line x1="270" y1="62" x2="118" y2="122" stroke="var(--border-strong)" stroke-width="2" />
                    <line x1="270" y1="62" x2="422" y2="122" stroke="var(--border-strong)" stroke-width="2" />
                    <line x1="118" y1="158" x2="270" y2="188" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 4" />
                    <line x1="422" y1="158" x2="270" y2="188" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 4" />

                    <g data-node="substancia" style="cursor:pointer;">
                      <rect x="135" y="10" width="270" height="54" rx="14"
                        fill="${active === "substancia" ? "color-mix(in srgb, #2e6b62 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                        stroke="#2e6b62" stroke-width="${active === "substancia" ? 3 : 1.6}" />
                      <text x="270" y="34" text-anchor="middle" font-family="var(--font-serif)" font-size="13.5" font-weight="700" fill="var(--text)">Deus sive Natura</text>
                      <text x="270" y="51" text-anchor="middle" font-family="var(--font-mono)" font-size="9" fill="#2e6b62">Substância Única · Causa sui</text>
                    </g>

                    <g data-node="atributos" style="cursor:pointer;">
                      <rect x="20" y="110" width="196" height="52" rx="12"
                        fill="${active === "atributos" ? "color-mix(in srgb, #2b4f7c 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                        stroke="#2b4f7c" stroke-width="${active === "atributos" ? 3 : 1.6}" />
                      <text x="118" y="133" text-anchor="middle" font-family="var(--font-serif)" font-size="12.5" font-weight="700" fill="var(--text)">Pensamento &amp; Extensão</text>
                      <text x="118" y="149" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" fill="#2b4f7c">Atributos Paralelos</text>
                    </g>

                    <g data-node="conatus" style="cursor:pointer;">
                      <rect x="324" y="110" width="196" height="52" rx="12"
                        fill="${active === "conatus" ? "color-mix(in srgb, #8c3b5b 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                        stroke="#8c3b5b" stroke-width="${active === "conatus" ? 3 : 1.6}" />
                      <text x="422" y="133" text-anchor="middle" font-family="var(--font-serif)" font-size="12.5" font-weight="700" fill="var(--text)">Conatus &amp; Afetos</text>
                      <text x="422" y="149" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" fill="#8c3b5b">Alegria (+ potência) / Tristeza (-)</text>
                    </g>

                    <g data-node="liberdade" style="cursor:pointer;">
                      <rect x="150" y="166" width="240" height="44" rx="12"
                        fill="${active === "liberdade" ? "color-mix(in srgb, #9c6615 18%, var(--bg-elevated))" : "var(--bg-elevated)"}"
                        stroke="#9c6615" stroke-width="${active === "liberdade" ? 3 : 1.6}" />
                      <text x="270" y="193" text-anchor="middle" font-family="var(--font-serif)" font-size="12.5" font-weight="700" fill="var(--text)">Liberdade Racional &amp; Beatitude</text>
                    </g>
                  </svg>
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${n.color};">
                  <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:0.35rem; margin-bottom:0.3rem;">
                    <h4 style="margin:0; font-family:var(--font-serif); font-size:1.08rem;">${escapeHtml(n.label)}</h4>
                    <span style="font-family:var(--font-mono); font-size:0.7rem; color:${n.color};">${escapeHtml(n.ref)}</span>
                  </div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(n.desc)}</p>
                </div>
              `
              : `
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.9rem;">
                  <div style="padding:1rem 1.1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #9e3b2e 8%, var(--bg-subtle)); border-left:3px solid #9e3b2e;">
                    <span style="font-family:var(--font-mono); font-size:0.68rem; color:#9e3b2e; text-transform:uppercase; font-weight:700;">Regime da Superstição</span>
                    <h4 style="margin:0.35rem 0; font-family:var(--font-serif);">Medo → Credulidade → Servidão</h4>
                    <p style="margin:0; font-size:0.86rem; line-height:1.55; color:var(--text-secondary);">
                      No Prefácio do <em>TTP</em>, Spinoza mostra como o medo do acaso alimenta a superstição — e como regimes tirânicos manipulam esse medo para que os cidadãos lutem por sua própria servidão como se fosse salvação.
                    </p>
                  </div>
                  <div style="padding:1rem 1.1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #2e6b62 8%, var(--bg-subtle)); border-left:3px solid #2e6b62;">
                    <span style="font-family:var(--font-mono); font-size:0.68rem; color:#2e6b62; text-transform:uppercase; font-weight:700;">República Livre</span>
                    <h4 style="margin:0.35rem 0; font-family:var(--font-serif);">Leitura Crítica → Razão → Liberdade</h4>
                    <p style="margin:0; font-size:0.86rem; line-height:1.55; color:var(--text-secondary);">
                      Separando filosofia de teologia (Cap. XIV–XV) e defendendo o método histórico de leitura da Escritura (Cap. VII), Spinoza conclui no Cap. XX: <strong>“O verdadeiro fim do Estado é a liberdade.”</strong>
                    </p>
                  </div>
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
    container.querySelectorAll("[data-node]").forEach((el) => {
      el.addEventListener("click", () => {
        active = el.dataset.node;
        render();
      });
    });
  }

  render();
}

// Diagrama Interativo: Círculo Hermenêutico & Métodos de Tradução — Friedrich Schleiermacher

import { escapeHtml } from "../markdown.js";

const AXES = {
  gramatical: {
    label: "Eixo Gramatical (Língua Comum)",
    color: "#2b4f7c",
    desc: "Investiga o sistema compartilhado da língua: vocabulário, sintaxe, época histórica e gênero literário. Define o horizonte objetivo daquilo que o autor podia dizer.",
    whole: "Língua, época & gênero",
    part: "Palavra, frase & contexto",
  },
  psicologico: {
    label: "Eixo Psicológico / Técnico (Estilo Singular)",
    color: "#6c4f7d",
    desc: "Reconstroi o movimento criador e a individualidade do autor: escolhas estilísticas, metáforas recorrentes, propósito argumentativo e tensão com a tradição.",
    whole: "Vida, intenção & obra inteira",
    part: "Gesto estilístico & decisão",
  },
};

const TRANSLATION_EXAMPLES = [
  {
    max: 34,
    zone: "Estrangeirização (Levar o leitor ao autor)",
    color: "#6c4f7d",
    quote: "“Manter o termo original + nuance: eidos (Ideia/Forma), Übermensch (Além-do-Homem), Verstehen (Compreensão).”",
    note: "Estratégia defendida por Schleiermacher (1813) para obras filosóficas e literárias: o leitor sente a distância histórica e o frescor conceitual da língua original.",
  },
  {
    max: 67,
    zone: "Equilíbrio Didático Bilíngue (Klughub Codex)",
    color: "#2b4f7c",
    quote: "“Português fluido e preciso + original lado a lado (Grego / Alemão / Francês) com notas de glossário.”",
    note: "Proporciona clareza editorial ao leitor brasileiro sem esconder a raiz lexical original — permitindo checar e comparar os dois lados em tempo real.",
  },
  {
    max: 100,
    zone: "Domesticação (Trazer o autor ao leitor)",
    color: "#9c6615",
    quote: "“Adaptar expressões estrangeiras como se o filósofo tivesse escrito diretamente no Brasil atual.”",
    note: "Facilita a leitura imediata, mas corre o risco de apagar a alteridade histórica e achatar conceitos técnicos em sinônimos cotidianos.",
  },
];

export function mountHermeneuticCircleDiagram(container) {
  let mode = "circle"; // "circle" | "translate"
  let axis = "gramatical";
  let focus = "both"; // "both" | "whole" | "part"
  let slider = 22;

  function render() {
    const ax = AXES[axis];
    const ex = TRANSLATION_EXAMPLES.find((item) => slider <= item.max) || TRANSLATION_EXAMPLES[2];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Schleiermacher · 1813 / 1838</span>
            <h3>${mode === "circle" ? "O Círculo Hermenêutico" : "Os Dois Caminhos da Tradução"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="circle" aria-pressed="${mode === "circle"}">Círculo Hermenêutico</button>
            <button type="button" data-mode="translate" aria-pressed="${mode === "translate"}">Métodos de Tradução</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "circle"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:1rem;">
                  <svg viewBox="0 0 520 225" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Diagrama do círculo hermenêutico entre todo e parte">
                    <!-- Órbita do círculo -->
                    <ellipse cx="260" cy="112" rx="158" ry="72" fill="none" stroke="${ax.color}" stroke-width="2.5" stroke-dasharray="8 6" opacity="0.65" />

                    <!-- Setas direcionais -->
                    <polygon points="260,33 272,40 260,47" fill="${ax.color}" />
                    <polygon points="260,177 248,184 260,191" fill="${ax.color}" />

                    <!-- Nó TODO -->
                    <g data-focus="whole" style="cursor:pointer;">
                      <rect x="30" y="76" width="175" height="72" rx="14"
                        fill="${focus === "whole" || focus === "both" ? `color-mix(in srgb, ${ax.color} 18%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                        stroke="${ax.color}" stroke-width="${focus === "whole" ? 3 : 1.8}" />
                      <text x="117" y="106" text-anchor="middle" font-family="var(--font-mono)" font-size="11" font-weight="700" fill="${ax.color}">O TODO</text>
                      <text x="117" y="126" text-anchor="middle" font-size="12" fill="var(--text)">${escapeHtml(ax.whole)}</text>
                    </g>

                    <!-- Nó PARTE -->
                    <g data-focus="part" style="cursor:pointer;">
                      <rect x="315" y="76" width="175" height="72" rx="14"
                        fill="${focus === "part" || focus === "both" ? `color-mix(in srgb, ${ax.color} 18%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                        stroke="${ax.color}" stroke-width="${focus === "part" ? 3 : 1.8}" />
                      <text x="402" y="106" text-anchor="middle" font-family="var(--font-mono)" font-size="11" font-weight="700" fill="${ax.color}">A PARTE</text>
                      <text x="402" y="126" text-anchor="middle" font-size="12" fill="var(--text)">${escapeHtml(ax.part)}</text>
                    </g>

                    <!-- Centro -->
                    <text x="260" y="106" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="var(--text-muted)">ESPIRAL</text>
                    <text x="260" y="122" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text-muted)">DE SENTIDO</text>
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.9rem;">
                  <button type="button" class="btn btn-sm ${axis === "gramatical" ? "btn-primary" : "btn-secondary"}" data-axis="gramatical">Eixo Gramatical</button>
                  <button type="button" class="btn btn-sm ${axis === "psicologico" ? "btn-primary" : "btn-secondary"}" data-axis="psicologico">Eixo Psicológico / Técnico</button>
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${ax.color};">
                  <h4 style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.1rem;">${escapeHtml(ax.label)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(ax.desc)}</p>
                </div>
              `
              : `
                <div style="margin-bottom:1rem;">
                  <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.74rem; color:var(--text-muted); margin-bottom:0.4rem;">
                    <span>← Leitor vai ao Autor (Estrangeirizar)</span>
                    <strong>${slider}%</strong>
                    <span>Autor vai ao Leitor (Domesticar) →</span>
                  </div>
                  <input type="range" min="0" max="100" value="${slider}" data-role="trans-slider" aria-label="Espectro entre estrangeirização e domesticação" style="width:100%;" />
                </div>

                <div style="padding:1.1rem 1.2rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${ex.color};">
                  <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:${ex.color}; margin-bottom:0.35rem;">${escapeHtml(ex.zone)}</div>
                  <p style="margin:0 0 0.5rem; font-family:var(--font-serif); font-style:italic; font-size:1.03rem; color:var(--text);">${escapeHtml(ex.quote)}</p>
                  <p style="margin:0; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(ex.note)}</p>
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

    container.querySelectorAll("[data-axis]").forEach((btn) => {
      btn.addEventListener("click", () => {
        axis = btn.dataset.axis;
        focus = "both";
        render();
      });
    });

    container.querySelectorAll("[data-focus]").forEach((el) => {
      el.addEventListener("click", () => {
        focus = focus === el.dataset.focus ? "both" : el.dataset.focus;
        render();
      });
    });

    container.querySelector('[data-role="trans-slider"]')?.addEventListener("input", (e) => {
      slider = Number(e.target.value);
      render();
    });
  }

  render();
}

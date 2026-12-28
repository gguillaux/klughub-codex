// Diagrama Interativo: Erklären × Verstehen & Tríade Erlebnis–Ausdruck–Verstehen
// Wilhelm Dilthey — Hermenêutica & Ciências do Espírito

import { escapeHtml } from "../markdown.js";

const TRIAD = [
  {
    id: "erlebnis",
    title: "Erlebnis (Vivência)",
    color: "#5b6642",
    x: 110,
    y: 165,
    desc: "A experiência imediata, integral e temporalmente vivida pela consciência — antes de qualquer abstração científica. Nela sentimos, pensamos e queremos simultaneamente.",
    example: "Ex.: a dor de uma perda, o espanto diante de uma descoberta ou a atmosfera de uma época histórica.",
  },
  {
    id: "ausdruck",
    title: "Ausdruck (Expressão)",
    color: "#9c6615",
    x: 260,
    y: 52,
    desc: "A objetivação durável da vivência em sinais sensíveis externos: palavras, livros, leis, música, arquitetura, instituições e obras de arte.",
    example: "Ex.: um diálogo de Platão, uma carta, um código civil, uma sinfonia ou um manifesto filosófico.",
  },
  {
    id: "verstehen",
    title: "Verstehen (Compreensão)",
    color: "#2b4f7c",
    x: 410,
    y: 165,
    desc: "O ato interpretativo que, partindo dos sinais sensíveis dados de fora (Ausdruck), reconhece e revive o sentido interior (Erlebnis) que os originou.",
    example: "Ex.: ler um texto antigo e compreender a visão de mundo, os conflitos e o horizonte histórico de quem o escreveu.",
  },
];

export function mountErklarenVerstehenDiagram(container) {
  let mode = "compare"; // "compare" | "triad"
  let activeNode = "verstehen";

  function render() {
    const node = TRIAD.find((t) => t.id === activeNode) || TRIAD[2];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Wilhelm Dilthey · 1883–1910</span>
            <h3>${mode === "compare" ? "Explicar (Erklären) × Compreender (Verstehen)" : "Ciclo Erlebnis → Ausdruck → Verstehen"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="compare" aria-pressed="${mode === "compare"}">Erklären × Verstehen</button>
            <button type="button" data-mode="triad" aria-pressed="${mode === "triad"}">Tríade da Vida</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "compare"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.95rem;">
                  <svg viewBox="0 0 560 150" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Comparação visual entre Erklären causal linear e Verstehen hermenêutico circular">
                    <defs>
                      <marker id="dilCmpArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                      <marker id="dilCmpGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="#5b6642" />
                      </marker>
                    </defs>

                    <!-- Lado esquerdo: Erklären (linear) -->
                    <rect x="10" y="10" width="258" height="130" rx="12" fill="var(--bg-subtle)" stroke="#6b7280" stroke-width="1.4" />
                    <text x="139" y="34" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" font-weight="700" fill="#6b7280">ERKLÄREN · LINEAR</text>
                    <rect x="24" y="60" width="60" height="32" rx="7" fill="var(--bg-elevated)" stroke="#6b7280" stroke-width="1.4" />
                    <text x="54" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Causa</text>
                    <line x1="84" y1="76" x2="106" y2="76" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#dilCmpArrow)" />
                    <rect x="109" y="60" width="60" height="32" rx="7" fill="var(--bg-elevated)" stroke="#6b7280" stroke-width="1.4" />
                    <text x="139" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Lei geral</text>
                    <line x1="169" y1="76" x2="191" y2="76" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#dilCmpArrow)" />
                    <rect x="194" y="60" width="60" height="32" rx="7" fill="var(--bg-elevated)" stroke="#6b7280" stroke-width="1.4" />
                    <text x="224" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Efeito</text>
                    <text x="139" y="120" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text-muted)">observação externa e previsão</text>

                    <!-- Lado direito: Verstehen (circular) -->
                    <rect x="292" y="10" width="258" height="130" rx="12" fill="var(--bg-subtle)" stroke="#5b6642" stroke-width="1.4" />
                    <text x="421" y="34" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" font-weight="700" fill="#5b6642">VERSTEHEN · CIRCULAR</text>
                    <path d="M 390 54 A 36 28 0 0 1 452 54" fill="none" stroke="#5b6642" stroke-width="2" marker-end="url(#dilCmpGreen)" />
                    <path d="M 452 98 A 36 28 0 0 1 390 98" fill="none" stroke="#5b6642" stroke-width="2" marker-end="url(#dilCmpGreen)" />
                    <rect x="330" y="60" width="64" height="32" rx="7" fill="var(--bg-elevated)" stroke="#5b6642" stroke-width="1.4" />
                    <text x="362" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Parte</text>
                    <rect x="448" y="60" width="64" height="32" rx="7" fill="var(--bg-elevated)" stroke="#5b6642" stroke-width="1.4" />
                    <text x="480" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Todo</text>
                    <text x="421" y="79" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" font-weight="700" fill="#5b6642">sentido</text>
                    <text x="421" y="120" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text-muted)">círculo hermenêutico e vivência</text>
                  </svg>
                </div>

                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:0.9rem;">
                  <div style="padding:1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-top:3px solid #6b7280;">
                    <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); margin-bottom:0.25rem;">Naturwissenschaften</div>
                    <h4 style="margin:0 0 0.5rem; font-family:var(--font-serif); font-size:1.15rem;">Erklären — Explicar</h4>
                    <ul style="margin:0; padding-left:1.15rem; font-size:0.89rem; line-height:1.58; color:var(--text-secondary);">
                      <li><strong>Objeto:</strong> fenômenos físicos externos.</li>
                      <li><strong>Método:</strong> leis causais, medição e hipóteses gerais.</li>
                      <li><strong>Objetivo:</strong> prever e controlar processos naturais.</li>
                      <li><strong>Exemplos:</strong> física, química, astronomia.</li>
                    </ul>
                  </div>

                  <div style="padding:1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-top:3px solid #5b6642;">
                    <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:#5b6642; margin-bottom:0.25rem;">Geisteswissenschaften</div>
                    <h4 style="margin:0 0 0.5rem; font-family:var(--font-serif); font-size:1.15rem;">Verstehen — Compreender</h4>
                    <ul style="margin:0; padding-left:1.15rem; font-size:0.89rem; line-height:1.58; color:var(--text-secondary);">
                      <li><strong>Objeto:</strong> expressões culturais, textos e história humana.</li>
                      <li><strong>Método:</strong> hermenêutica, contexto e círculo todo–parte.</li>
                      <li><strong>Objetivo:</strong> captar sentido, valor e vivência interior.</li>
                      <li><strong>Exemplos:</strong> história, filosofia, literatura, direito.</li>
                    </ul>
                  </div>
                </div>
                <p style="margin:0.9rem 0 0; font-size:0.86rem; color:var(--text-muted); font-style:italic; text-align:center;">
                  “Die Natur erklären wir, das Seelenleben verstehen wir.” — Explicamos a natureza, mas compreendemos a vida psíquica.
                </p>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.9rem;">
                  <svg viewBox="0 0 520 220" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Ciclo hermenêutico entre Erlebnis, Ausdruck e Verstehen">
                    <defs>
                      <marker id="dilArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>
                    <!-- Arcos triangulares -->
                    <line x1="145" y1="138" x2="225" y2="75" stroke="var(--border-strong)" stroke-width="2.2" marker-end="url(#dilArrow)" />
                    <line x1="295" y1="75" x2="375" y2="138" stroke="var(--border-strong)" stroke-width="2.2" marker-end="url(#dilArrow)" />
                    <path d="M 355 182 Q 260 218 165 182" fill="none" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" marker-end="url(#dilArrow)" />
                    <text x="260" y="210" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text-muted)">enriquece nova vivência</text>

                    ${TRIAD.map((t) => {
                      const active = t.id === activeNode;
                      return `
                        <g data-node="${t.id}" style="cursor:pointer;">
                          <rect x="${t.x - 84}" y="${t.y - 26}" width="168" height="52" rx="12"
                            fill="${active ? `color-mix(in srgb, ${t.color} 20%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${t.color}" stroke-width="${active ? 3 : 1.6}" />
                          <text x="${t.x}" y="${t.y + 4}" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" font-weight="${active ? 700 : 600}" fill="${active ? t.color : "var(--text)"}">${escapeHtml(t.title)}</text>
                        </g>
                      `;
                    }).join("")}
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.9rem;">
                  ${TRIAD.map(
                    (t) => `
                      <button type="button" class="btn btn-sm ${t.id === activeNode ? "btn-primary" : "btn-secondary"}" data-node="${t.id}">
                        ${escapeHtml(t.title)}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${node.color};">
                  <h4 style="margin:0 0 0.35rem; font-family:var(--font-serif); font-size:1.1rem;">${escapeHtml(node.title)}</h4>
                  <p style="margin:0 0 0.45rem; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(node.desc)}</p>
                  <p style="margin:0; font-size:0.83rem; color:var(--text-muted); font-style:italic;">${escapeHtml(node.example)}</p>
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
        activeNode = el.dataset.node;
        render();
      });
    });
  }

  render();
}

// Diagrama Interativo: Imperativo Categórico, Esclarecimento & Paz Perpétua
// Immanuel Kant — Razão Prática (1788), Aufklärung (1784) e Zum ewigen Frieden (1795)

import { escapeHtml } from "../markdown.js";

const DILEMMAS = [
  {
    id: "promessa",
    label: "Promessa falsa",
    maxima: "“Quando precisar de dinheiro, prometerei pagar sabendo que não vou.”",
    univ: "Contradição lógica: se todos prometessem em falso, a própria instituição da promessa deixaria de existir.",
    human: "Reprovado: usa o credor como simples meio para o próprio interesse.",
    verdict: "PROIBIDA",
    color: "#9e3b2e",
  },
  {
    id: "ajuda",
    label: "Omissão de ajuda",
    maxima: "“Nunca ajudarei quem sofre, mesmo podendo fazê-lo sem grande perda.”",
    univ: "Contradição da vontade: nenhum ser racional finito pode querer um mundo onde nunca receberá auxílio quando precisar.",
    human: "Reprovado: ignora os fins legítimos da humanidade no outro.",
    verdict: "REPROVADA",
    color: "#9a6b24",
  },
  {
    id: "verdade",
    label: "Dizer a verdade",
    maxima: "“Agirei com sinceridade e respeito mesmo quando mentir pareça mais vantajoso.”",
    univ: "Coerente: um mundo onde todos prezam a veracidade preserva a confiança e a razão comunicativa.",
    human: "Aprovado: trata o interlocutor como agente racional e autônomo.",
    verdict: "DEVER MORAL",
    color: "#2e7266",
  },
  {
    id: "talento",
    label: "Cultivar talentos",
    maxima: "“Desenvolverei minhas capacidades racionais e práticas em vez de abandoná-las à preguiça.”",
    univ: "Coerente: um ser racional quer necessariamente que suas faculdades permaneçam aptas para todos os fins.",
    human: "Aprovado: promove a dignidade e a maioridade na própria pessoa.",
    verdict: "APROVADA",
    color: "#2c4a6e",
  },
];

export function mountKantEthicsPeaceDiagram(container) {
  let mode = "imperative"; // "imperative" | "peace"
  let activeDilemma = "promessa";

  function render() {
    const d = DILEMMAS.find((x) => x.id === activeDilemma) || DILEMMAS[0];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Immanuel Kant · 1784–1795</span>
            <h3>${mode === "imperative" ? "Teste do Imperativo Categórico (3 Filtros)" : "Esclarecimento & Arquitetura da Paz Perpétua"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama ético e político">
            <button type="button" data-mode="imperative" aria-pressed="${mode === "imperative"}">Imperativo Categórico</button>
            <button type="button" data-mode="peace" aria-pressed="${mode === "peace"}">Esclarecimento &amp; Paz</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "imperative"
              ? `
                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${DILEMMAS.map(
                    (x) => `
                      <button type="button" class="btn btn-sm ${x.id === activeDilemma ? "btn-primary" : "btn-secondary"}" data-dilemma="${x.id}">
                        ${escapeHtml(x.label)}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 620 140" width="100%" style="max-width:620px; height:auto;" role="img" aria-label="Fluxo de avaliação de uma máxima pelo Imperativo Categórico">
                    <defs>
                      <marker id="kantEthArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>

                    <rect x="10" y="34" width="118" height="68" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-width="1.5" />
                    <text x="69" y="63" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="var(--text)">MÁXIMA</text>
                    <text x="69" y="80" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-muted)">${escapeHtml(d.label)}</text>

                    <line x1="128" y1="68" x2="152" y2="68" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantEthArrow)" />

                    <rect x="155" y="20" width="138" height="96" rx="10" fill="var(--bg-subtle)" stroke="#2c4a6e" stroke-width="1.5" />
                    <text x="224" y="45" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#2c4a6e">1. UNIVERSALIDADE</text>
                    <text x="224" y="65" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">Pode valer como</text>
                    <text x="224" y="79" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">lei para todos</text>
                    <text x="224" y="93" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">sem contradição?</text>

                    <line x1="293" y1="68" x2="317" y2="68" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantEthArrow)" />

                    <rect x="320" y="20" width="138" height="96" rx="10" fill="var(--bg-subtle)" stroke="#2e7266" stroke-width="1.5" />
                    <text x="389" y="45" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#2e7266">2. HUMANIDADE</text>
                    <text x="389" y="65" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">Trata cada pessoa</text>
                    <text x="389" y="79" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">como fim em si,</text>
                    <text x="389" y="93" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">nunca só meio?</text>

                    <line x1="458" y1="68" x2="482" y2="68" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#kantEthArrow)" />

                    <rect x="485" y="34" width="124" height="68" rx="10" fill="color-mix(in srgb, ${d.color} 20%, var(--bg-elevated))" stroke="${d.color}" stroke-width="2.4" />
                    <text x="547" y="64" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="700" fill="${d.color}">${escapeHtml(d.verdict)}</text>
                    <text x="547" y="81" text-anchor="middle" font-family="var(--font-sans)" font-size="8.5" fill="var(--text-muted)">autonomia da razão</text>
                  </svg>
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${d.color};">
                  <p style="margin:0 0 0.45rem; font-family:var(--font-serif); font-style:italic; font-size:0.98rem;">${escapeHtml(d.maxima)}</p>
                  <p style="margin:0 0 0.25rem; font-size:0.88rem; color:var(--text-secondary);"><strong>Universalização:</strong> ${escapeHtml(d.univ)}</p>
                  <p style="margin:0; font-size:0.88rem; color:var(--text-secondary);"><strong>Humanidade como fim:</strong> ${escapeHtml(d.human)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 580 185" width="100%" style="max-width:580px; height:auto;" role="img" aria-label="Triângulo dos Três Artigos Definitivos da Paz Perpétua">
                    <line x1="290" y1="54" x2="128" y2="132" stroke="#2c4a6e" stroke-width="2" />
                    <line x1="290" y1="54" x2="452" y2="132" stroke="#2e7266" stroke-width="2" />
                    <line x1="196" y1="146" x2="384" y2="146" stroke="#9a6b24" stroke-width="2" />

                    <rect x="190" y="14" width="200" height="50" rx="10" fill="var(--bg-subtle)" stroke="#2c4a6e" stroke-width="2" />
                    <text x="290" y="36" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#2c4a6e">1º ARTIGO DEFINITIVO</text>
                    <text x="290" y="52" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text)">Constituição Republicana</text>

                    <rect x="24" y="120" width="192" height="50" rx="10" fill="var(--bg-subtle)" stroke="#2e7266" stroke-width="2" />
                    <text x="120" y="142" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#2e7266">2º ARTIGO DEFINITIVO</text>
                    <text x="120" y="158" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text)">Federação de Estados Livres</text>

                    <rect x="364" y="120" width="192" height="50" rx="10" fill="var(--bg-subtle)" stroke="#9a6b24" stroke-width="2" />
                    <text x="460" y="142" text-anchor="middle" font-family="var(--font-mono)" font-size="9.6" font-weight="700" fill="#9a6b24">3º ARTIGO DEFINITIVO</text>
                    <text x="460" y="158" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text)">Hospitalidade Cosmopolita</text>

                    <text x="290" y="112" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="var(--text-muted)">PAZ PERPÉTUA</text>
                  </svg>
                </div>

                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.75rem;">
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-top:3px solid #2c4a6e;">
                    <div style="font-family:var(--font-mono); font-size:0.7rem; color:#2c4a6e; text-transform:uppercase; margin-bottom:0.2rem;">Uso Público da Razão</div>
                    <p style="margin:0; font-size:0.86rem; line-height:1.5; color:var(--text-secondary);">Livre e irrestrito diante da esfera pública dos leitores — condição do progresso intelectual (*Sapere aude!*).</p>
                  </div>
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-top:3px solid #9a6b24;">
                    <div style="font-family:var(--font-mono); font-size:0.7rem; color:#9a6b24; text-transform:uppercase; margin-bottom:0.2rem;">Uso Privado da Razão</div>
                    <p style="margin:0; font-size:0.86rem; line-height:1.5; color:var(--text-secondary);">Exercido dentro de um cargo civil ou institucional — limitado pela função para manter a ordem coletiva.</p>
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
    container.querySelectorAll("[data-dilemma]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeDilemma = btn.dataset.dilemma;
        render();
      });
    });
  }

  render();
}

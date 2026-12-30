// Diagrama Interativo: Metafísica (4 Causas & Motor Imóvel) e Poética (Arco Trágico)
// Aristóteles — Metafísica (Α, Γ, Ζ, Θ, Λ) & Poética (Caps. 1–18)

import { escapeHtml } from "../markdown.js";

const CAUSES = [
  {
    id: "material",
    label: "Material (Hýlē)",
    short: "Do que é feita?",
    color: "#7a5c2e",
    example: "O mármore ou bronze bruto da estátua — o substrato que recebe a forma e representa a potência (dýnamis).",
  },
  {
    id: "formal",
    label: "Formal (Morphé)",
    short: "Qual é a essência?",
    color: "#5b6d3b",
    example: "O desenho ou estrutura que define o que a coisa é enquanto substância (ousía) — princípio inteligível imanente.",
  },
  {
    id: "eficiente",
    label: "Eficiente (Kinêsan)",
    short: "Quem produziu?",
    color: "#3b5f82",
    example: "O escultor e o ato do cinzel — o agente que põe o processo de transformação em movimento.",
  },
  {
    id: "final",
    label: "Final (Télos)",
    short: "Para que existe?",
    color: "#8c4a52",
    example: "A beleza ou função contemplativa a que a estátua se destina — a causa das causas; no cosmos, o Primeiro Motor Imóvel move como objeto amado.",
  },
];

const POETICS_STEPS = [
  {
    id: "mimese",
    label: "Mímese",
    sub: "Caps. 1–5",
    color: "#5b6d3b",
    desc: "A representação criativa de ações humanas (não cópia servil). Gera prazer cognitivo e revela o universal — por isso a poesia é mais filosófica que a história.",
  },
  {
    id: "hamartia",
    label: "Mythos & Hamartia",
    sub: "Caps. 6–13",
    color: "#7a5c2e",
    desc: "A alma da tragédia é o enredo coerente (mythos). O herói nobre cai não por maldade absoluta, mas por um erro trágico de julgamento (hamartía).",
  },
  {
    id: "peripeia",
    label: "Peripécia & Anagnórise",
    sub: "Caps. 11–16",
    color: "#3b5f82",
    desc: "As melhores tramas unem a reviravolta dos acontecimentos (peripéteia) à descoberta súbita da verdade oculta (anagnórisis), como em Édipo Rei.",
  },
  {
    id: "catarse",
    label: "Catarse",
    sub: "Cap. 6 · 1449b",
    color: "#8c4a52",
    desc: "Mediante compaixão (éleos) e temor (phóbos) despertados pela ação completa, a tragédia opera a purificação e clarificação dessas emoções (kátharsis).",
  },
];

export function mountAristotleMetaphysicsPoeticsDiagram(container) {
  let mode = "metaphysics"; // "metaphysics" | "poetics"
  let activeCause = "final";
  let activeStep = "catarse";

  function render() {
    const cause = CAUSES.find((c) => c.id === activeCause) || CAUSES[3];
    const step = POETICS_STEPS.find((s) => s.id === activeStep) || POETICS_STEPS[3];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Aristóteles · Liceu (c. 340–325 a.C.)</span>
            <h3>${mode === "metaphysics" ? "As 4 Causas, Ato/Potência & Motor Imóvel" : "O Arco Dramático da Tragédia (Poética)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Aristóteles">
            <button type="button" data-mode="metaphysics" aria-pressed="${mode === "metaphysics"}">Metafísica</button>
            <button type="button" data-mode="poetics" aria-pressed="${mode === "poetics"}">Poética</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "metaphysics"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 600 185" width="100%" style="max-width:600px; height:auto;" role="img" aria-label="As quatro causas de Aristóteles e a ascensão da potência ao Primeiro Motor Imóvel">
                    <defs>
                      <marker id="arMpArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>
                    ${CAUSES.map((c, idx) => {
                      const col = idx % 2;
                      const row = Math.floor(idx / 2);
                      const x = 14 + col * 204;
                      const y = 14 + row * 78;
                      const isActive = c.id === activeCause;
                      return `
                        <g data-cause="${c.id}" style="cursor:pointer;">
                          <rect x="${x}" y="${y}" width="190" height="64" rx="10"
                            fill="${isActive ? `color-mix(in srgb, ${c.color} 20%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${c.color}" stroke-width="${isActive ? 2.6 : 1.4}" />
                          <text x="${x + 95}" y="${y + 27}" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="${isActive ? c.color : "var(--text)"}">${escapeHtml(c.label)}</text>
                          <text x="${x + 95}" y="${y + 45}" text-anchor="middle" font-family="var(--font-sans)" font-size="9.4" fill="var(--text-secondary)">${escapeHtml(c.short)}</text>
                        </g>
                      `;
                    }).join("")}
                    <line x1="414" y1="86" x2="438" y2="86" stroke="var(--border-strong)" stroke-width="2" marker-end="url(#arMpArrow)" />
                    <rect x="444" y="24" width="142" height="124" rx="12" fill="color-mix(in srgb, #5b6d3b 16%, var(--bg-subtle))" stroke="#5b6d3b" stroke-width="2" />
                    <text x="515" y="50" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#5b6d3b">LIVRO Λ · 1072b</text>
                    <text x="515" y="75" text-anchor="middle" font-family="var(--font-serif)" font-size="11.5" font-weight="700" fill="var(--text)">Motor Imóvel</text>
                    <text x="515" y="96" text-anchor="middle" font-family="var(--font-sans)" font-size="8.8" fill="var(--text-secondary)">Ato Puro (Enérgeia)</text>
                    <text x="515" y="114" text-anchor="middle" font-family="var(--font-sans)" font-size="8.6" fill="var(--text-secondary)">sem potência</text>
                    <text x="515" y="133" text-anchor="middle" font-family="var(--font-mono)" font-size="8" fill="#5b6d3b">move como amado</text>
                    <text x="300" y="176" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text-muted)">Clique em cada causa para explorar o exemplo clássico · Potência (dýnamis) → Ato (enérgeia)</text>
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${cause.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${cause.color}; text-transform:uppercase; margin-bottom:0.2rem;">Causa ${escapeHtml(cause.label)}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(cause.example)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 620 148" width="100%" style="max-width:620px; height:auto;" role="img" aria-label="Arco dramático da tragédia na Poética de Aristóteles">
                    <defs>
                      <marker id="arPoArrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                        <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--border-strong)" />
                      </marker>
                    </defs>
                    <path d="M 80 112 Q 310 2 540 112" fill="none" stroke="var(--border)" stroke-width="2" stroke-dasharray="5 5" />
                    ${POETICS_STEPS.map((s, idx) => {
                      const x = 12 + idx * 152;
                      const isActive = s.id === activeStep;
                      return `
                        ${idx > 0 ? `<line x1="${x - 14}" y1="74" x2="${x - 2}" y2="74" stroke="var(--border-strong)" stroke-width="1.8" marker-end="url(#arPoArrow)" />` : ""}
                        <g data-step="${s.id}" style="cursor:pointer;">
                          <rect x="${x}" y="38" width="136" height="72" rx="10"
                            fill="${isActive ? `color-mix(in srgb, ${s.color} 20%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${s.color}" stroke-width="${isActive ? 2.6 : 1.4}" />
                          <text x="${x + 68}" y="68" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" font-weight="700" fill="${isActive ? s.color : "var(--text)"}">${escapeHtml(s.label)}</text>
                          <text x="${x + 68}" y="88" text-anchor="middle" font-family="var(--font-mono)" font-size="7.8" fill="var(--text-muted)">${escapeHtml(s.sub)}</text>
                        </g>
                      `;
                    }).join("")}
                    <text x="310" y="138" text-anchor="middle" font-family="var(--font-mono)" font-size="8.4" fill="var(--text-muted)">Clique nas etapas para acompanhar o efeito da tragédia (Poética, Caps. 1–18)</text>
                  </svg>
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${step.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${step.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(step.label)} · ${escapeHtml(step.sub)}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(step.desc)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((b) =>
      b.addEventListener("click", () => {
        mode = b.dataset.mode;
        render();
      })
    );
    container.querySelectorAll("[data-cause]").forEach((g) =>
      g.addEventListener("click", () => {
        activeCause = g.dataset.cause;
        render();
      })
    );
    container.querySelectorAll("[data-step]").forEach((g) =>
      g.addEventListener("click", () => {
        activeStep = g.dataset.step;
        render();
      })
    );
  }

  render();
}

// Diagrama Interativo: Justa Medida (Mesótes) & Matriz dos 6 Regimes Políticos — Aristóteles

import { escapeHtml } from "../markdown.js";

const VIRTUES = [
  {
    id: "coragem",
    name: "Coragem (Ἀνδρεία)",
    deficiency: "Covardia",
    mean: "Coragem",
    excess: "Temeridade",
    defDesc: "Temer em demasia até os perigos que podem e devem ser enfrentados.",
    meanDesc: "Enfrentar o perigo na medida certa, pelo motivo certo e no momento certo.",
    excDesc: "Desprezar todo perigo sem prudência nem avaliação racional.",
    ref: "Ética a Nicômaco, Livro III, 1115a–1117b",
  },
  {
    id: "temperanca",
    name: "Temperança (Σωφροσύνη)",
    deficiency: "Insensibilidade",
    mean: "Temperança",
    excess: "Intemperança",
    defDesc: "Recusar até os prazeres corporais naturais e necessários (raro, quase anti-humano).",
    meanDesc: "Desfrutar dos prazeres sensíveis em harmonia com a saúde e a razão prática.",
    excDesc: "Escravizar-se ao prazer imediato além do limite racional.",
    ref: "Ética a Nicômaco, Livro III, 1117b–1119b",
  },
  {
    id: "generosidade",
    name: "Generosidade (Ἐλευθεριότης)",
    deficiency: "Avareza",
    mean: "Generosidade",
    excess: "Prodigalidade",
    defDesc: "Apego excessivo à riqueza e recusa em dar mesmo quando convém.",
    meanDesc: "Dar e receber recursos de forma justa, às pessoas certas e na proporção adequada.",
    excDesc: "Desperdiçar bens sem critério nem consideração pelo futuro.",
    ref: "Ética a Nicômaco, Livro IV, 1119b–1122a",
  },
  {
    id: "magnanimidade",
    name: "Magnanimidade (Μεγαλοψυχία)",
    deficiency: "Pusilanimidade",
    mean: "Magnanimidade",
    excess: "Vaidade",
    defDesc: "Considerar-se indigno de grandes honras quando na verdade as merece.",
    meanDesc: "Reconhecer com serenidade o próprio valor ético e buscar a excelência.",
    excDesc: "Julgar-se digno de honras grandiosas sem possuir virtude correspondente.",
    ref: "Ética a Nicômaco, Livro IV, 1123a–1125a",
  },
];

const REGIMES = [
  {
    who: "Um só (1)",
    good: "Monarquia",
    goodDesc: "O rei governa visando o bem comum da pólis.",
    bad: "Tirania",
    badDesc: "O tirano governa exclusivamente em proveito próprio.",
  },
  {
    who: "Poucos",
    good: "Aristocracia",
    goodDesc: "Os melhores em virtude governam em benefício de todos.",
    bad: "Oligarquia",
    badDesc: "Os ricos governam protegendo apenas o próprio patrimônio.",
  },
  {
    who: "Muitos",
    good: "Politeia (Governo Constitucional)",
    goodDesc: "A cidadania ampla (ancorada na classe média) busca o bem comum.",
    bad: "Democracia (no sentido crítico)",
    badDesc: "A maioria pobre governa contra a minoria acima da lei comum.",
  },
];

export function mountAristotleGoldenMeanDiagram(container) {
  let mode = "mean"; // "mean" | "regimes"
  let vIdx = 0;
  let slider = 50;

  function render() {
    const v = VIRTUES[vIdx];
    const zone = slider < 34 ? "def" : slider > 66 ? "exc" : "mean";
    const zoneColor = zone === "mean" ? "#2e6b62" : "#9e3b2e";
    const zoneTitle = zone === "def" ? `Vício por falta: ${v.deficiency}` : zone === "exc" ? `Vício por excesso: ${v.excess}` : `Justa Medida (Mesótes): ${v.mean}`;
    const zoneDesc = zone === "def" ? v.defDesc : zone === "exc" ? v.excDesc : v.meanDesc;

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Aristóteles · Ética &amp; Política</span>
            <h3>${mode === "mean" ? "A Balança da Justa Medida (Mesótes)" : "Os 6 Regimes Políticos (Política, III)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="mean" aria-pressed="${mode === "mean"}">Justa Medida</button>
            <button type="button" data-mode="regimes" aria-pressed="${mode === "regimes"}">6 Regimes</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "mean"
              ? `
                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
                  ${VIRTUES.map(
                    (item, idx) => `<button type="button" class="btn btn-sm ${idx === vIdx ? "btn-primary" : "btn-secondary"}" data-vidx="${idx}">${escapeHtml(item.mean)}</button>`
                  ).join("")}
                </div>

                <div style="margin-bottom:1rem;">
                  <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.72rem; color:var(--text-muted); margin-bottom:0.4rem;">
                    <span>${escapeHtml(v.deficiency)} (Falta)</span>
                    <strong style="color:#2e6b62;">${escapeHtml(v.mean)}</strong>
                    <span>${escapeHtml(v.excess)} (Excesso)</span>
                  </div>
                  <input type="range" min="0" max="100" value="${slider}" data-slider style="width:100%; accent-color:${zoneColor}; cursor:pointer;" aria-label="Ajustar posição entre falta e excesso" />
                  <svg viewBox="0 0 520 58" width="100%" style="max-width:560px; height:auto; display:block; margin:0.4rem auto 0;" aria-hidden="true">
                    <rect x="20" y="20" width="150" height="14" rx="7" fill="color-mix(in srgb, #9e3b2e 22%, var(--bg-subtle))" />
                    <rect x="185" y="16" width="150" height="22" rx="11" fill="color-mix(in srgb, #2e6b62 28%, var(--bg-subtle))" stroke="#2e6b62" stroke-width="1.5" />
                    <rect x="350" y="20" width="150" height="14" rx="7" fill="color-mix(in srgb, #9e3b2e 22%, var(--bg-subtle))" />
                    <circle cx="${20 + slider * 4.8}" cy="27" r="10" fill="${zoneColor}" stroke="var(--bg-elevated)" stroke-width="2.5" />
                    <text x="260" y="53" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text-muted)">${escapeHtml(v.name)} · ${escapeHtml(v.ref)}</text>
                  </svg>
                </div>

                <div style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${zoneColor};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.1rem; color:${zoneColor};">${escapeHtml(zoneTitle)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(zoneDesc)}</p>
                </div>
              `
              : `
                <div style="overflow-x:auto;">
                  <table style="width:100%; border-collapse:collapse; font-size:0.86rem;">
                    <thead>
                      <tr style="border-bottom:2px solid var(--border-strong); text-align:left;">
                        <th style="padding:0.6rem;">Quem governa</th>
                        <th style="padding:0.6rem; color:#2e6b62;">Forma Reta (Bem Comum)</th>
                        <th style="padding:0.6rem; color:#9e3b2e;">Forma Desviada (Interesse Próprio)</th>
                      </tr>
                    </thead>
                    <tbody>
                      ${REGIMES.map(
                        (r) => `
                          <tr style="border-bottom:1px solid var(--border);">
                            <td style="padding:0.65rem; font-weight:700; white-space:nowrap;">${escapeHtml(r.who)}</td>
                            <td style="padding:0.65rem;">
                              <strong style="color:#2e6b62;">${escapeHtml(r.good)}</strong>
                              <div style="font-size:0.8rem; color:var(--text-secondary); margin-top:0.15rem;">${escapeHtml(r.goodDesc)}</div>
                            </td>
                            <td style="padding:0.65rem;">
                              <strong style="color:#9e3b2e;">${escapeHtml(r.bad)}</strong>
                              <div style="font-size:0.8rem; color:var(--text-secondary); margin-top:0.15rem;">${escapeHtml(r.badDesc)}</div>
                            </td>
                          </tr>
                        `
                      ).join("")}
                    </tbody>
                  </table>
                </div>
                <p style="margin:0.85rem 0 0; font-size:0.82rem; color:var(--text-muted);">
                  Na <em>Política</em> (Livro IV, 1295b), Aristóteles destaca a estabilidade da <strong>politeia</strong> quando sustentada por uma ampla classe média — espelho político da <em>mesótes</em> ética.
                </p>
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
    container.querySelectorAll("[data-vidx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        vIdx = Number(btn.dataset.vidx);
        slider = 50;
        render();
      });
    });
    container.querySelector("[data-slider]")?.addEventListener("input", (e) => {
      slider = Number(e.target.value);
      render();
    });
  }

  render();
}

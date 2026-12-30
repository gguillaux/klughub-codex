// Diagrama Interativo: Átomos, Vazio, Clinamen & Tetrapharmakos Epicurista
// Lucrécio — De Rerum Natura (Sobre a Natureza das Coisas, c. 55 a.C.)

import { escapeHtml } from "../markdown.js";

const REMEDIES = [
  { id: "deuses", label: "Não temer os deuses", color: "#3b6e52", desc: "Se os deuses existem, vivem em perfeita beatitude e não governam raios, terremotos nem destinos humanos por capricho ou vingança." },
  { id: "morte", label: "Não temer a morte", color: "#4a5d7c", desc: "“Nil igitur mors est ad nos”: onde estamos, a morte ainda não está; quando a morte chega, já não há sensibilidade nem sujeito para sofrer." },
  { id: "bem", label: "O bem é fácil de obter", color: "#9a6c3a", desc: "Os desejos naturais e necessários — alimento simples, abrigo, amizade verdadeira — são fáceis de satisfazer e conduzem à serenidade." },
  { id: "mal", label: "A dor é suportável", color: "#8c4a52", desc: "Dores agudas tendem a ser breves; dores crônicas moderam-se com o tempo, a memória dos prazeres vividos e o apoio dos amigos." },
];

export function mountLucretiusAtomsDiagram(container) {
  let mode = "clinamen"; // "clinamen" | "tetrapharmakos"
  let swerve = true;
  let activeRemedy = "morte";

  function render() {
    const rem = REMEDIES.find((r) => r.id === activeRemedy) || REMEDIES[1];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Lucrécio · De Rerum Natura (c. 55 a.C.)</span>
            <h3>${mode === "clinamen" ? "Átomos, Vazio & Clinamen" : "O Tetrapharmakos Epicurista"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Lucrécio">
            <button type="button" data-mode="clinamen" aria-pressed="${mode === "clinamen"}">Clinamen</button>
            <button type="button" data-mode="tetrapharmakos" aria-pressed="${mode === "tetrapharmakos"}">Tetrapharmakos</button>
          </div>
        </div>
        <div class="diagram-body">
          ${
            mode === "clinamen"
              ? `
                <div style="display:flex; justify-content:center; gap:0.5rem; margin-bottom:0.8rem;">
                  <button type="button" class="btn btn-sm ${!swerve ? "btn-primary" : "btn-secondary"}" data-swerve="off">Queda Reta (Determinismo)</button>
                  <button type="button" class="btn btn-sm ${swerve ? "btn-primary" : "btn-secondary"}" data-swerve="on">Com Clinamen (Desvio Livre)</button>
                </div>
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 190" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Trajetórias de átomos caindo no vazio com ou sem desvio clinamen">
                    <rect x="12" y="10" width="536" height="170" rx="12" fill="var(--bg-subtle)" stroke="var(--border)" stroke-width="1.4" />
                    ${
                      swerve
                        ? `
                          <line x1="120" y1="24" x2="120" y2="162" stroke="#4a5d7c" stroke-width="2" stroke-dasharray="4 4" />
                          <path d="M 220 24 L 220 74 Q 230 98 282 118" fill="none" stroke="#9a6c3a" stroke-width="2.5" />
                          <line x1="290" y1="24" x2="290" y2="112" stroke="#3b6e52" stroke-width="2.5" />
                          <path d="M 290 118 Q 332 132 365 162" fill="none" stroke="#3b6e52" stroke-width="2.2" />
                          <path d="M 282 118 Q 248 136 226 164" fill="none" stroke="#9a6c3a" stroke-width="2.2" />
                          <line x1="430" y1="24" x2="430" y2="162" stroke="#4a5d7c" stroke-width="2" stroke-dasharray="4 4" />
                          <circle cx="120" cy="60" r="6" fill="#4a5d7c" />
                          <circle cx="220" cy="54" r="7" fill="#9a6c3a" />
                          <circle cx="290" cy="70" r="7" fill="#3b6e52" />
                          <circle cx="430" cy="94" r="6" fill="#4a5d7c" />
                          <circle cx="286" cy="118" r="14" fill="color-mix(in srgb, #8c4a52 24%, transparent)" stroke="#8c4a52" stroke-width="1.8" />
                          <text x="286" y="156" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#8c4a52">colisão criadora · mundos &amp; livre-arbítrio</text>
                          <text x="195" y="100" text-anchor="end" font-family="var(--font-mono)" font-size="8.2" fill="#9a6c3a">clinamen (mínimo desvio)</text>
                        `
                        : `
                          ${[110, 200, 280, 360, 450].map((x) => `
                            <line x1="${x}" y1="24" x2="${x}" y2="160" stroke="#4a5d7c" stroke-width="2" stroke-dasharray="5 5" />
                            <circle cx="${x}" cy="70" r="6.5" fill="#4a5d7c" />
                          `).join("")}
                          <text x="280" y="170" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="var(--text-muted)">sem desvio, os átomos caem paralelos como gotas de chuva — nada nasce nem se encontra</text>
                        `
                    }
                  </svg>
                </div>
                <p style="margin:0; font-size:0.89rem; line-height:1.56; color:var(--text-secondary);">
                  ${
                    swerve
                      ? "No Livro II, Lucrécio descreve o <strong>clinamen</strong>: um desvio espontâneo e imprevisível dos átomos no vazio. Ele explica tanto a formação dos corpos quanto a abertura para a <strong>libera voluntas</strong> (vontade livre) humana."
                      : "Se os átomos apenas caíssem em linha reta pela gravidade, nunca colidiriam entre si: não haveria natureza, vida nem liberdade — apenas necessidade cega."
                  }
                </p>
              `
              : `
                <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:0.5rem; margin-bottom:0.85rem;">
                  ${REMEDIES.map((r) => `
                    <button type="button" class="btn btn-sm ${r.id === activeRemedy ? "btn-primary" : "btn-secondary"}" data-rem="${r.id}" style="white-space:normal; line-height:1.25;">${escapeHtml(r.label)}</button>
                  `).join("")}
                </div>
                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${rem.color};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${rem.color}; text-transform:uppercase; margin-bottom:0.2rem;">Remédio Epicurista · ${escapeHtml(rem.label)}</div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(rem.desc)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.mode; render(); }));
    container.querySelectorAll("[data-swerve]").forEach((b) => b.addEventListener("click", () => { swerve = b.dataset.swerve === "on"; render(); }));
    container.querySelectorAll("[data-rem]").forEach((b) => b.addEventListener("click", () => { activeRemedy = b.dataset.rem; render(); }));
  }

  render();
}

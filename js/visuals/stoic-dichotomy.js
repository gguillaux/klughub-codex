// Diagrama Interativo: Dicotomia do Controle & Cidadela Interior
// Epicteto (Enquirídio) & Marco Aurélio (Meditações)

import { escapeHtml } from "../markdown.js";

const CONTROL_ITEMS = [
  { id: "juizos", label: "Nossos juízos e opiniões", side: "in", desc: "Não são os acontecimentos que nos perturbam, mas os juízos que formamos sobre eles." },
  { id: "escolhas", label: "Intenções e escolhas (prohairesis)", side: "in", desc: "A faculdade moral de consentir ou recusar impulsos é inteiramente nossa e inviolável." },
  { id: "desejos", label: "Desejos e aversões", side: "in", desc: "Podemos treinar a desejar apenas aquilo que depende da própria virtude e razão." },
  { id: "corpo", label: "Saúde, doença e morte", side: "out", desc: "O corpo é frágil e sujeito a causas externas; cuidar dele é prudente, mas controlá-lo absolutamente é impossível." },
  { id: "fama", label: "Reputação e opinião alheia", side: "out", desc: "O que os outros pensam ou falam foge do nosso domínio — depender disso entrega nossa paz a terceiros." },
  { id: "riqueza", label: "Bens materiais e clima político", side: "out", desc: "Riqueza, cargos e infortúnios externos são indiferentes preferíveis: aproveite-os sem se tornar escravo." },
];

const CITADEL = [
  { id: "logica", title: "Disciplina do Assentimento", color: "#4b6b52", x: 100, y: 120, desc: "Suspender o juízo precipitado e testar toda impressão antes de aceitá-la como verdade ou mal." },
  { id: "etica", title: "Disciplina da Ação", color: "#6b5038", x: 270, y: 58, desc: "Agir com justiça, temperança e serviço à comunidade humana (cosmopolitismo estoico)." },
  { id: "fisica", title: "Disciplina do Desejo", color: "#2c4a6e", x: 440, y: 120, desc: "Alinhar a vontade ao curso racional do cosmos (amor ao destino / aceitação serena)." },
];

export function mountStoicDichotomyDiagram(container) {
  let mode = "dichotomy"; // "dichotomy" | "citadel"
  let activeItem = "juizos";
  let activePillar = "etica";

  function render() {
    const it = CONTROL_ITEMS.find((x) => x.id === activeItem) || CONTROL_ITEMS[0];
    const pil = CITADEL.find((x) => x.id === activePillar) || CITADEL[1];

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Estoicismo · Epicteto &amp; Marco Aurélio</span>
            <h3>${mode === "dichotomy" ? "Dicotomia do Controle (eph' hēmin × ouk eph' hēmin)" : "As 3 Disciplinas da Cidadela Interior"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama estoico">
            <button type="button" data-mode="dichotomy" aria-pressed="${mode === "dichotomy"}">Controle</button>
            <button type="button" data-mode="citadel" aria-pressed="${mode === "citadel"}">Cidadela Interior</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "dichotomy"
              ? `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 560 155" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Esferas da dicotomia do controle estoica">
                    <rect x="14" y="14" width="252" height="126" rx="14" fill="color-mix(in srgb, #4b6b52 14%, var(--bg-subtle))" stroke="#4b6b52" stroke-width="2" />
                    <text x="140" y="38" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="#4b6b52">DEPENDE DE NÓS (ἐφ' ἡμῖν)</text>
                    <text x="140" y="64" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Juízos · Opiniões</text>
                    <text x="140" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Escolhas (Prohairesis)</text>
                    <text x="140" y="104" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Desejos · Aversões</text>
                    <text x="140" y="126" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="#4b6b52">fonte da liberdade e ataraxia</text>

                    <line x1="280" y1="22" x2="280" y2="134" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="5 5" />

                    <rect x="294" y="14" width="252" height="126" rx="14" fill="color-mix(in srgb, #7a3e3e 10%, var(--bg-subtle))" stroke="#7a3e3e" stroke-width="1.6" />
                    <text x="420" y="38" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="#7a3e3e">NÃO DEPENDE (οὐκ ἐφ' ἡμῖν)</text>
                    <text x="420" y="64" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Corpo · Doença · Morte</text>
                    <text x="420" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Reputação · Opinião alheia</text>
                    <text x="420" y="104" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text)">Riqueza · Clima · Passado</text>
                    <text x="420" y="126" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" fill="#7a3e3e">aceitar com serenidade</text>
                  </svg>
                </div>

                <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
                  ${CONTROL_ITEMS.map(
                    (c) => `
                      <button type="button" class="btn btn-sm ${c.id === activeItem ? "btn-primary" : "btn-secondary"}" data-item="${c.id}">
                        ${c.side === "in" ? "●" : "○"} ${escapeHtml(c.label.split(" ")[0])}
                      </button>
                    `
                  ).join("")}
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${it.side === "in" ? "#4b6b52" : "#7a3e3e"};">
                  <div style="font-family:var(--font-mono); font-size:0.72rem; color:${it.side === "in" ? "#4b6b52" : "#7a3e3e"}; text-transform:uppercase; margin-bottom:0.2rem;">${it.side === "in" ? "Sob nosso controle" : "Fora do nosso controle"}</div>
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">${escapeHtml(it.label)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(it.desc)}</p>
                </div>
              `
              : `
                <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
                  <svg viewBox="0 0 540 175" width="100%" style="max-width:540px; height:auto;" role="img" aria-label="Triângulo das três disciplinas da cidadela interior">
                    <line x1="100" y1="120" x2="270" y2="58" stroke="var(--border-strong)" stroke-width="2" />
                    <line x1="270" y1="58" x2="440" y2="120" stroke="var(--border-strong)" stroke-width="2" />
                    <line x1="100" y1="120" x2="440" y2="120" stroke="var(--border-strong)" stroke-width="2" stroke-dasharray="4 4" />
                    ${CITADEL.map((c) => {
                      const active = c.id === activePillar;
                      return `
                        <g data-pillar="${c.id}" style="cursor:pointer;">
                          <rect x="${c.x - 86}" y="${c.y - 24}" width="172" height="48" rx="10"
                            fill="${active ? `color-mix(in srgb, ${c.color} 22%, var(--bg-elevated))` : "var(--bg-subtle)"}"
                            stroke="${c.color}" stroke-width="${active ? 2.8 : 1.5}" />
                          <text x="${c.x}" y="${c.y + 4}" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="${active ? 700 : 600}" fill="${active ? c.color : "var(--text)"}">${escapeHtml(c.title.replace("Disciplina ", ""))}</text>
                        </g>
                      `;
                    }).join("")}
                    <text x="270" y="156" text-anchor="middle" font-family="var(--font-mono)" font-size="9" fill="var(--text-muted)">Cidadela Interior — um refúgio racional sempre disponível</text>
                  </svg>
                </div>

                <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${pil.color};">
                  <h4 style="margin:0 0 0.3rem; font-family:var(--font-serif); font-size:1.05rem;">${escapeHtml(pil.title)}</h4>
                  <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(pil.desc)}</p>
                </div>
              `
          }
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => { mode = btn.dataset.mode; render(); });
    });
    container.querySelectorAll("[data-item]").forEach((btn) => {
      btn.addEventListener("click", () => { activeItem = btn.dataset.item; render(); });
    });
    container.querySelectorAll("[data-pillar]").forEach((el) => {
      el.addEventListener("click", () => { activePillar = el.dataset.pillar; render(); });
    });
  }

  render();
}

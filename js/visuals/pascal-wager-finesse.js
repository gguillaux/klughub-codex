// Diagrama Interativo: Espírito de Geometria × Finura & A Aposta de Pascal
// Blaise Pascal — Pensamentos (Pensées, 1670)

import { escapeHtml } from "../markdown.js";

const SPIRITS = [
  { id: "geometria", title: "Espírito de Geometria", color: "#34597c", desc: "Lida com princípios abstratos e nítidos, distantes do uso cotidiano. Opera por dedução passo a passo — rigoroso, mas insuficiente para captar nuances humanas." },
  { id: "finura", title: "Espírito de Finura", color: "#7a3b52", desc: "Apreende de relance princípios sutis e inumeráveis imersos na vida real ('o coração tem suas razões que a própria razão desconhece')." },
  { id: "canico", title: "O Caniço Pensante", color: "#874356", desc: "Fisicamente frágil como o mais débil caniço, o ser humano supera o universo inteiro porque sabe que morre — toda a nossa dignidade consiste no pensamento." },
];

const WAGER = [
  { id: "crer-sim", title: "Apostar que Deus existe (se existe)", color: "#2e5e4e", desc: "Ganho infinito: bem-aventurança eterna em troca de renúncias finitas e de uma vida mais ordenada e sóbria." },
  { id: "crer-nao", title: "Apostar que Deus existe (se não existe)", color: "#7c5c2d", desc: "Perda finita e leve: viveu-se com virtude, sinceridade, moderação e paz interior — sem dano irreparável." },
  { id: "nao-crer-sim", title: "Não apostar / negar (se existe)", color: "#944038", desc: "Perda infinita: arrisca-se o todo em nome de prazeres breves e passageiros." },
  { id: "nao-crer-nao", title: "Não apostar / negar (se não existe)", color: "#4f4678", desc: "Ganho finito: mantém-se apenas a autonomia imediata sobre bens temporários e fugazes." },
];

export function mountPascalWagerFinesseDiagram(container) {
  let mode = "spirits";
  let activeId = "geometria";

  function render() {
    const items = mode === "spirits" ? SPIRITS : WAGER;
    const current = items.find((i) => i.id === activeId) || items[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Blaise Pascal · Pensées (1670)</span>
            <h3>${mode === "spirits" ? "Geometria × Finura & Caniço Pensante" : "Matriz da Aposta de Pascal (fr. 233)"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Pascal">
            <button type="button" data-mode="spirits" aria-pressed="${mode === "spirits"}">Dois Espíritos</button>
            <button type="button" data-mode="wager" aria-pressed="${mode === "wager"}">A Aposta</button>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            <svg viewBox="0 0 560 138" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Diagrama dos dois espíritos e matriz da aposta em Pascal">
              ${
                mode === "spirits"
                  ? `
                    <rect x="20" y="20" width="164" height="78" rx="10" fill="color-mix(in srgb, #34597c 15%, var(--bg-subtle))" stroke="#34597c" stroke-width="${activeId === "geometria" ? "2.6" : "1.5"}" />
                    <text x="102" y="52" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="#34597c">GEOMETRIA</text>
                    <text x="102" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.4" fill="var(--text-secondary)">Dedução · Axiomas</text>
                    <rect x="198" y="20" width="164" height="78" rx="10" fill="color-mix(in srgb, #7a3b52 15%, var(--bg-subtle))" stroke="#7a3b52" stroke-width="${activeId === "finura" ? "2.6" : "1.5"}" />
                    <text x="280" y="52" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="#7a3b52">FINURA</text>
                    <text x="280" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.4" fill="var(--text-secondary)">Intuição · Coração</text>
                    <rect x="376" y="20" width="164" height="78" rx="10" fill="color-mix(in srgb, #874356 15%, var(--bg-subtle))" stroke="#874356" stroke-width="${activeId === "canico" ? "2.6" : "1.5"}" />
                    <text x="458" y="52" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" font-weight="700" fill="#874356">CANIÇO PENSANTE</text>
                    <text x="458" y="74" text-anchor="middle" font-family="var(--font-sans)" font-size="8.4" fill="var(--text-secondary)">Fragilidade &amp; grandeza</text>
                  `
                  : `
                    <rect x="130" y="14" width="195" height="44" rx="8" fill="color-mix(in srgb, #2e5e4e 16%, var(--bg-subtle))" stroke="#2e5e4e" stroke-width="${activeId === "crer-sim" ? "2.6" : "1.4"}" />
                    <text x="227" y="40" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" font-weight="700" fill="#2e5e4e">Apostar + Existe = +∞</text>
                    <rect x="335" y="14" width="195" height="44" rx="8" fill="color-mix(in srgb, #7c5c2d 15%, var(--bg-subtle))" stroke="#7c5c2d" stroke-width="${activeId === "crer-nao" ? "2.6" : "1.4"}" />
                    <text x="432" y="40" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#7c5c2d">Apostar + Não existe = -finito</text>
                    <rect x="130" y="66" width="195" height="44" rx="8" fill="color-mix(in srgb, #944038 15%, var(--bg-subtle))" stroke="#944038" stroke-width="${activeId === "nao-crer-sim" ? "2.6" : "1.4"}" />
                    <text x="227" y="92" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" font-weight="700" fill="#944038">Negar + Existe = -∞</text>
                    <rect x="335" y="66" width="195" height="44" rx="8" fill="color-mix(in srgb, #4f4678 15%, var(--bg-subtle))" stroke="#4f4678" stroke-width="${activeId === "nao-crer-nao" ? "2.6" : "1.4"}" />
                    <text x="432" y="92" text-anchor="middle" font-family="var(--font-mono)" font-size="8.6" font-weight="700" fill="#4f4678">Negar + Não existe = +finito</text>
                    <text x="72" y="40" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text)">APOSTAR</text>
                    <text x="72" y="92" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" fill="var(--text)">NEGAR</text>
                  `
              }
              <text x="280" y="128" text-anchor="middle" font-family="var(--font-mono)" font-size="8.3" fill="var(--text-muted)">“Você já está embarcado” — mesmo não decidir já é uma forma de apostar</text>
            </svg>
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${items.map((i) => `<button type="button" class="btn btn-sm ${i.id === current.id ? "btn-primary" : "btn-secondary"}" data-item="${i.id}">${escapeHtml(i.title)}</button>`).join("")}
          </div>
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${current.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${current.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(current.title)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(current.desc)}</p>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-mode]").forEach((btn) =>
      btn.addEventListener("click", () => {
        mode = btn.dataset.mode;
        activeId = mode === "spirits" ? SPIRITS[0].id : WAGER[0].id;
        render();
      })
    );
    container.querySelectorAll("[data-item]").forEach((btn) =>
      btn.addEventListener("click", () => {
        activeId = btn.dataset.item;
        render();
      })
    );
  }
  render();
}

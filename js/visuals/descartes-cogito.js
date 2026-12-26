// Diagrama Interativo: Escada da Dúvida Hiperbólica, Cogito & 6 Paixões — René Descartes

import { escapeHtml } from "../markdown.js";

const STEPS = [
  {
    n: "1",
    title: "Os Sentidos Enganam",
    color: "#9e3b2e",
    desc: "Uma torre quadrada parece redonda de longe; os sentidos já nos enganaram algumas vezes — não é prudente confiar inteiramente no que já falhou.",
    ref: "Meditação I",
  },
  {
    n: "2",
    title: "Argumento do Sonho",
    color: "#9c6615",
    desc: "Como distinguir com certeza absoluta se estou acordado lendo este texto ou apenas sonhando que o faço?",
    ref: "Meditação I",
  },
  {
    n: "3",
    title: "Gênio Maligno (Dúvida Hiperbólica)",
    color: "#6c4f7d",
    desc: "E se um ser todo-poderoso e enganador me levasse ao erro até em 2 + 3 = 5? A dúvida atinge seu ponto máximo.",
    ref: "Meditação I",
  },
  {
    n: "4",
    title: "O Ponto Arquimediano: Cogito",
    color: "#2c5d63",
    desc: "Mesmo que o gênio maligno me engane sempre, para ser enganado eu preciso existir pensando: “Je pense, donc je suis” (Eu sou, eu existo).",
    ref: "Discurso, IV · Meditação II",
  },
  {
    n: "5",
    title: "Deus Veraz & Mundo Externo",
    color: "#2b4f7c",
    desc: "Encontrando em si a ideia do infinito perfeito, Descartes argumenta que Deus existe e não é enganador — garantindo a validade das ideias claras e distintas e da res extensa.",
    ref: "Meditações III & VI",
  },
];

const PASSIONS = [
  { name: "Admiração", note: "Surpresa diante do novo (a primeira das seis paixões primitivas)." },
  { name: "Amor", note: "União pela vontade àquilo que nos parece conveniente." },
  { name: "Ódio", note: "Separação daquilo que se apresenta como nocivo." },
  { name: "Desejo", note: "Impulso voltado ao futuro para obter um bem ou evitar um mal." },
  { name: "Alegria", note: "Prazer intelectual/afetivo da posse de um bem presente." },
  { name: "Tristeza", note: "Desconforto diante de um mal que a alma sente como seu." },
];

export function mountDescartesCogitoDiagram(container) {
  let mode = "doubt"; // "doubt" | "passions"
  let stepIdx = 3;

  function render() {
    const s = STEPS[stepIdx];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">René Descartes · 1637 / 1641 / 1649</span>
            <h3>${mode === "doubt" ? "A Escada da Dúvida Hiperbólica & o Cogito" : "Dualismo & as 6 Paixões Primitivas"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama">
            <button type="button" data-mode="doubt" aria-pressed="${mode === "doubt"}">Dúvida → Cogito</button>
            <button type="button" data-mode="passions" aria-pressed="${mode === "passions"}">6 Paixões</button>
          </div>
        </div>

        <div class="diagram-body">
          ${
            mode === "doubt"
              ? `
                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
                  ${STEPS.map(
                    (item, idx) => `<button type="button" class="btn btn-sm ${idx === stepIdx ? "btn-primary" : "btn-secondary"}" data-sidx="${idx}">${escapeHtml(item.n)}. ${escapeHtml(item.title.split(":")[0])}</button>`
                  ).join("")}
                </div>
                <div style="padding:1.05rem 1.2rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${s.color};">
                  <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:0.35rem; margin-bottom:0.3rem;">
                    <h4 style="margin:0; font-family:var(--font-serif); font-size:1.12rem; color:${s.color};">Degrau ${escapeHtml(s.n)} · ${escapeHtml(s.title)}</h4>
                    <span style="font-family:var(--font-mono); font-size:0.7rem; color:var(--text-muted);">${escapeHtml(s.ref)}</span>
                  </div>
                  <p style="margin:0; font-size:0.9rem; line-height:1.58; color:var(--text-secondary);">${escapeHtml(s.desc)}</p>
                </div>
              `
              : `
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0.65rem; margin-bottom:0.9rem;">
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #2c5d63 10%, var(--bg-subtle)); border-left:3px solid #2c5d63;">
                    <strong style="font-family:var(--font-mono); font-size:0.72rem; color:#2c5d63;">RES COGITANS (Mente)</strong>
                    <p style="margin:0.3rem 0 0; font-size:0.84rem; color:var(--text-secondary);">Substância pensante, indivisível, não espacial: dúvida, razão, vontade e livre-arbítrio.</p>
                  </div>
                  <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:color-mix(in srgb, #2b4f7c 10%, var(--bg-subtle)); border-left:3px solid #2b4f7c;">
                    <strong style="font-family:var(--font-mono); font-size:0.72rem; color:#2b4f7c;">RES EXTENSA (Corpo / Matéria)</strong>
                    <p style="margin:0.3rem 0 0; font-size:0.84rem; color:var(--text-secondary);">Substância extensa e geométrica, regida por leis mecânicas de movimento e choque.</p>
                  </div>
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fill, minmax(165px, 1fr)); gap:0.5rem;">
                  ${PASSIONS.map(
                    (pa) => `
                      <div style="padding:0.7rem 0.85rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
                        <strong style="display:block; font-family:var(--font-serif); font-size:0.98rem; color:var(--text);">${escapeHtml(pa.name)}</strong>
                        <span style="font-size:0.78rem; color:var(--text-secondary); line-height:1.45;">${escapeHtml(pa.note)}</span>
                      </div>
                    `
                  ).join("")}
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
    container.querySelectorAll("[data-sidx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        stepIdx = Number(btn.dataset.sidx);
        render();
      });
    });
  }

  render();
}

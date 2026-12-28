// Diagrama Interativo: Escada da Dúvida Hiperbólica, Cogito & 6 Paixões — René Descartes

import { escapeHtml } from "../markdown.js";

const STEPS = [
  {
    n: "1",
    short: "Sentidos",
    title: "Os Sentidos Enganam",
    color: "#9e3b2e",
    desc: "Uma torre quadrada parece redonda de longe; os sentidos já nos enganaram algumas vezes — não é prudente confiar inteiramente no que já falhou.",
    ref: "Meditação I",
  },
  {
    n: "2",
    short: "Sonho",
    title: "Argumento do Sonho",
    color: "#9c6615",
    desc: "Como distinguir com certeza absoluta se estou acordado lendo este texto ou apenas sonhando que o faço?",
    ref: "Meditação I",
  },
  {
    n: "3",
    short: "Gênio Maligno",
    title: "Gênio Maligno (Dúvida Hiperbólica)",
    color: "#6c4f7d",
    desc: "E se um ser todo-poderoso e enganador me levasse ao erro até em 2 + 3 = 5? A dúvida atinge seu ponto máximo.",
    ref: "Meditação I",
  },
  {
    n: "4",
    short: "Cogito",
    title: "O Ponto Arquimediano: Cogito",
    color: "#2c5d63",
    desc: "Mesmo que o gênio maligno me engane sempre, para ser enganado eu preciso existir pensando: “Je pense, donc je suis” (Eu sou, eu existo).",
    ref: "Discurso, IV · Meditação II",
  },
  {
    n: "5",
    short: "Ciência",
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

function renderDoubtSvg(stepIdx) {
  const xs = [30, 148, 266, 384, 502];
  const ys = [146, 122, 98, 72, 48];
  return `
    <svg viewBox="0 0 640 220" role="img" aria-label="Escada da dúvida hiperbólica até o Cogito" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <text x="20" y="24" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">ESCADA DA DÚVIDA METÓDICA → PONTO ARQUIMEDIANO</text>
      <path d="M 30 198 L 610 198" stroke="var(--border-strong)" stroke-width="1.2" />
      ${STEPS.map((st, i) => {
        const active = i === stepIdx;
        const h = 198 - ys[i];
        return `
          <g data-sidx="${i}" style="cursor:pointer;">
            <rect x="${xs[i]}" y="${ys[i]}" width="108" height="${h}" rx="7" fill="${active ? st.color : "var(--bg-elevated)"}" stroke="${st.color}" stroke-width="${active ? 2.4 : 1.4}" opacity="${active ? 1 : 0.9}" />
            <text x="${xs[i] + 54}" y="${ys[i] + 22}" text-anchor="middle" font-family="var(--font-mono)" font-size="10" font-weight="700" fill="${active ? "#fff" : st.color}">DEGRAU ${st.n}</text>
            <text x="${xs[i] + 54}" y="${ys[i] + 40}" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="${active ? "#fff" : "var(--text)"}">${escapeHtml(st.short)}</text>
            ${i === 3 ? `<text x="${xs[i] + 54}" y="${ys[i] + 58}" text-anchor="middle" font-family="var(--font-serif)" font-size="9.5" font-style="italic" fill="${active ? "#fff" : "var(--text-secondary)"}">Penso, logo sou</text>` : ""}
          </g>
        `;
      }).join("")}
    </svg>
  `;
}

function renderPassionsSvg() {
  return `
    <svg viewBox="0 0 640 160" role="img" aria-label="Dualismo mente e corpo em Descartes" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <rect x="28" y="34" width="210" height="92" rx="10" fill="var(--bg-elevated)" stroke="#2c5d63" stroke-width="1.8" />
      <text x="133" y="62" text-anchor="middle" font-family="var(--font-mono)" font-size="11" font-weight="700" fill="#2c5d63">RES COGITANS</text>
      <text x="133" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--text)">Mente · Pensamento</text>
      <text x="133" y="103" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="var(--text-secondary)">Indivisível · Livre · Não espacial</text>

      <circle cx="320" cy="80" r="30" fill="#9c6615" opacity="0.18" stroke="#9c6615" stroke-width="1.6" />
      <text x="320" y="76" text-anchor="middle" font-family="var(--font-mono)" font-size="8.5" font-weight="700" fill="#9c6615">GLÂNDULA</text>
      <text x="320" y="90" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" font-weight="700" fill="#9c6615">PINEAL</text>
      <line x1="238" y1="80" x2="290" y2="80" stroke="#9c6615" stroke-width="1.6" stroke-dasharray="4 2" />
      <line x1="350" y1="80" x2="402" y2="80" stroke="#9c6615" stroke-width="1.6" stroke-dasharray="4 2" />

      <rect x="402" y="34" width="210" height="92" rx="10" fill="var(--bg-elevated)" stroke="#2b4f7c" stroke-width="1.8" />
      <text x="507" y="62" text-anchor="middle" font-family="var(--font-mono)" font-size="11" font-weight="700" fill="#2b4f7c">RES EXTENSA</text>
      <text x="507" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--text)">Corpo · Matéria</text>
      <text x="507" y="103" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="var(--text-secondary)">Extensão · Movimento · Mecânica</text>
    </svg>
  `;
}

export function mountDescartesCogitoDiagram(container) {
  let mode = "doubt";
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
                ${renderDoubtSvg(stepIdx)}
                <div style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.85rem;">
                  ${STEPS.map(
                    (item, idx) => `<button type="button" class="btn btn-sm ${idx === stepIdx ? "btn-primary" : "btn-secondary"}" data-sidx="${idx}">${escapeHtml(item.n)}. ${escapeHtml(item.short)}</button>`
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
                ${renderPassionsSvg()}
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

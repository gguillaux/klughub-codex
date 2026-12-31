// Diagrama Interativo: Tetralogia do Julgamento de Sócrates, Quadrado do Mênon & Retórica no Górgias
// Platão — Eutífron, Apologia, Críton, Fédon, Mênon e Górgias

import { escapeHtml } from "../markdown.js";

const TABS = [
  {
    id: "tetralogia",
    label: "Tetralogia Socrática",
    color: "#2f6659",
    title: "Do Tribunal à Morte de Sócrates (399 a.C.)",
    desc: "Os quatro diálogos formam uma narrativa dramática contínua: no pórtico do tribunal, Sócrates questiona a piedade (Eutífron); diante dos juízes, defende a vida examinada (Apologia); na prisão, recusa fugir por respeito às leis (Críton); na última tarde, debate a imortalidade da alma antes da cicuta (Fédon).",
  },
  {
    id: "menon",
    label: "Quadrado do Mênon",
    color: "#4d6b47",
    title: "Reminiscência Geométrica (Mênon, 82b–85b)",
    desc: "Para dobrar a área de um quadrado de lado 2 (área 4 → 8), dobrar o lado gera área 16 (erro comum). Ao guiar o escravo com perguntas, Sócrates mostra que o novo quadrado deve ser construído sobre a DIAGONAL (d = 2√2, área = 8). A verdade é despertada por dentro (anámnēsis).",
  },
  {
    id: "gorgias",
    label: "Sócrates × Cálicles",
    color: "#7d4f38",
    title: "Phýsis × Nómos e o Verdadeiro Poder (Górgias)",
    desc: "Cálicles defende o direito natural do mais forte (phýsis) e a satisfação ilimitada dos desejos. Sócrates responde com a tese mais radical da ética antiga: é preferível sofrer injustiça do que cometê-la, pois a injustiça corrompe a própria alma — e a retórica sem verdade é apenas lisonja (como a culinária diante da medicina).",
  },
];

export function mountPlatoSocraticEthicsDiagram(container) {
  let active = "tetralogia";
  let side = 2; // 2 = original, 4 = naive double, 0 = diagonal solution

  function renderSvg() {
    if (active === "tetralogia") {
      const steps = [
        ["EUTÍFRON", "2a–16a", "Piedade & Dilema", "#2f6659"],
        ["APOLOGIA", "17a–42a", "Defesa & Vida Examinada", "#3a6278"],
        ["CRÍTON", "43a–54e", "Pacto das Leis", "#5c4a72"],
        ["FÉDON", "57a–118a", "Alma & Formas", "#4d6b47"],
      ];
      return `
        <svg viewBox="0 0 560 132" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Tetralogia do julgamento e morte de Sócrates">
          ${steps
            .map(([t, st, sub, col], i) => {
              const x = 14 + i * 136;
              return `
                <rect x="${x}" y="18" width="122" height="76" rx="10" fill="color-mix(in srgb, ${col} 15%, var(--bg-subtle))" stroke="${col}" stroke-width="2" />
                <text x="${x + 61}" y="42" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="${col}">${t}</text>
                <text x="${x + 61}" y="60" text-anchor="middle" font-family="var(--font-mono)" font-size="7.6" fill="var(--text-muted)">${st}</text>
                <text x="${x + 61}" y="79" text-anchor="middle" font-family="var(--font-sans)" font-size="7.9" fill="var(--text-secondary)">${sub}</text>
                ${i < 3 ? `<text x="${x + 129}" y="60" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">→</text>` : ""}
              `;
            })
            .join("")}
          <text x="280" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="8.2" fill="var(--text-muted)">“Cuidar da alma” — fio dramático e filosófico que une os quatro diálogos</text>
        </svg>
      `;
    }
    if (active === "menon") {
      // Interactive geometric recollection diagram
      return `
        <svg viewBox="0 0 560 164" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Demonstração geométrica da reminiscência no Mênon">
          <g transform="translate(86, 18)">
            <rect x="0" y="0" width="120" height="120" fill="color-mix(in srgb, #4d6b47 ${side === 4 ? "24%" : "7%"}, var(--bg-subtle))" stroke="var(--border-strong)" stroke-width="1.6" />
            <line x1="60" y1="0" x2="60" y2="120" stroke="var(--border-strong)" stroke-dasharray="4 3" />
            <line x1="0" y1="60" x2="120" y2="60" stroke="var(--border-strong)" stroke-dasharray="4 3" />
            <rect x="0" y="60" width="60" height="60" fill="color-mix(in srgb, #3a6278 24%, transparent)" stroke="#3a6278" stroke-width="2" />
            ${side === 0 ? `<polygon points="60,0 120,60 60,120 0,60" fill="color-mix(in srgb, #4d6b47 32%, transparent)" stroke="#4d6b47" stroke-width="2.6" />` : ""}
            <line x1="0" y1="60" x2="60" y2="120" stroke="#7d4f38" stroke-width="2.4" />
            <text x="30" y="94" text-anchor="middle" font-family="var(--font-mono)" font-size="9" font-weight="700" fill="#3a6278">Área 4</text>
            <text x="60" y="138" text-anchor="middle" font-family="var(--font-mono)" font-size="8.1" fill="var(--text-muted)">${side === 2 ? "Quadrado inicial: lado 2 × 2 = 4" : side === 4 ? "Dobrar o lado (4 × 4) = 16 (grande demais!)" : "Quadrado sobre a diagonal = 4 triângulos = 8 ✓"}</text>
          </g>
          <g transform="translate(290, 32)">
            <text x="0" y="16" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#4d6b47">PASSOS DA ANÁMNĒSIS</text>
            <text x="0" y="42" font-family="var(--font-sans)" font-size="10.2" fill="var(--text-secondary)">1. Hipótese inicial: lado = 2 → área = 4</text>
            <text x="0" y="66" font-family="var(--font-sans)" font-size="10.2" fill="var(--text-secondary)">2. Erro: lado = 4 → área = 16 (≠ 8)</text>
            <text x="0" y="90" font-family="var(--font-sans)" font-size="10.2" fill="var(--text-secondary)">3. Descoberta: lado = diagonal → área = 8</text>
            <text x="0" y="114" font-family="var(--font-mono)" font-size="8.2" fill="var(--text-muted)">Sem fórmula prévia: a razão reconhece a prova</text>
          </g>
        </svg>
      `;
    }
    return `
      <svg viewBox="0 0 560 144" width="100%" style="max-width:560px; height:auto;" role="img" aria-label="Comparação entre retórica lisonjeira e filosofia em Górgias">
        <rect x="24" y="18" width="236" height="96" rx="10" fill="color-mix(in srgb, #7d4f38 14%, var(--bg-subtle))" stroke="#7d4f38" stroke-width="2" />
        <text x="142" y="42" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#7d4f38">LISONJA / RETÓRICA</text>
        <text x="142" y="64" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Corpo: Culinária · Cosmética</text>
        <text x="142" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Alma: Sofística · Retórica</text>
        <text x="142" y="102" text-anchor="middle" font-family="var(--font-mono)" font-size="7.8" fill="var(--text-muted)">Busca prazer aparente (dóxa)</text>

        <text x="280" y="70" text-anchor="middle" font-family="var(--font-mono)" font-size="12" fill="var(--text-muted)">×</text>

        <rect x="300" y="18" width="236" height="96" rx="10" fill="color-mix(in srgb, #2f6659 14%, var(--bg-subtle))" stroke="#2f6659" stroke-width="2" />
        <text x="418" y="42" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="700" fill="#2f6659">ARTES VERDADEIRAS</text>
        <text x="418" y="64" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Corpo: Ginástica · Medicina</text>
        <text x="418" y="84" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Alma: Legislação · Justiça</text>
        <text x="418" y="102" text-anchor="middle" font-family="var(--font-mono)" font-size="7.8" fill="var(--text-muted)">Busca o bem e a verdade (epistḗmē)</text>

        <text x="280" y="132" text-anchor="middle" font-family="var(--font-mono)" font-size="8.2" fill="var(--text-muted)">Analogia das 4 artes (Górgias, 464b–466a): cuidar da saúde real × simular prazer</text>
      </svg>
    `;
  }

  function render() {
    const cur = TABS.find((t) => t.id === active) || TABS[0];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Platão · Ética Socrática, Reminiscência & Política</span>
            <h3>${escapeHtml(cur.title)}</h3>
          </div>
        </div>
        <div class="diagram-body">
          <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.85rem;">
            ${TABS.map((t) => `<button type="button" class="btn btn-sm ${t.id === active ? "btn-primary" : "btn-secondary"}" data-pl-tab="${t.id}">${escapeHtml(t.label)}</button>`).join("")}
          </div>
          <div style="display:flex; justify-content:center; margin-bottom:0.85rem;">
            ${renderSvg()}
          </div>
          ${
            active === "menon"
              ? `<div style="display:flex; flex-wrap:wrap; gap:0.4rem; justify-content:center; margin-bottom:0.85rem;">
                  <button type="button" class="btn btn-sm ${side === 2 ? "btn-primary" : "btn-secondary"}" data-sq="2">Lado 2 (área 4)</button>
                  <button type="button" class="btn btn-sm ${side === 4 ? "btn-primary" : "btn-secondary"}" data-sq="4">Testar lado 4 (área 16)</button>
                  <button type="button" class="btn btn-sm ${side === 0 ? "btn-primary" : "btn-secondary"}" data-sq="0">Diagonal (área 8 ✓)</button>
                </div>`
              : ""
          }
          <div style="padding:0.95rem 1.1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid ${cur.color};">
            <div style="font-family:var(--font-mono); font-size:0.72rem; color:${cur.color}; text-transform:uppercase; margin-bottom:0.2rem;">${escapeHtml(cur.label)}</div>
            <p style="margin:0; font-size:0.9rem; line-height:1.56; color:var(--text-secondary);">${escapeHtml(cur.desc)}</p>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-pl-tab]").forEach((btn) =>
      btn.addEventListener("click", () => {
        active = btn.dataset.plTab;
        render();
      })
    );
    container.querySelectorAll("[data-sq]").forEach((btn) =>
      btn.addEventListener("click", () => {
        side = Number(btn.dataset.sq);
        render();
      })
    );
  }
  render();
}

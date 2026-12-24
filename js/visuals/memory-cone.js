// Diagrama Interativo: O Cone da Memória (SAB) — Henri Bergson, Matéria e Memória (Cap. III)

import { escapeHtml } from "../markdown.js";

const LEVELS = [
  {
    id: "s",
    label: "S · Ação Presente",
    pct: 0,
    y: 238,
    rx: 12,
    tag: "Memória-Hábito & Percepção",
    title: "Vértice S — Corpo e Ação Imediata",
    desc: "O vértice S toca o plano móvel P (a realidade material atual). Aqui o passado inteiro se contrai ao máximo em mecanismos sensório-motores úteis para agir agora.",
    example: "Ex.: desviar de um carro, digitar sem olhar para o teclado, recitar uma tabuada decorada.",
  },
  {
    id: "a1b1",
    label: "A'B' · Contratação",
    pct: 35,
    y: 178,
    rx: 68,
    tag: "Atenção Pragmática",
    title: "Plano A'B' — Lembranças Úteis",
    desc: "Um grau moderado de distância da ação imediata: a consciência convoca esquemas gerais e experiências semelhantes que ajudam a interpretar o problema prático diante de você.",
    example: "Ex.: reconhecer o rosto de um conhecido ou escolher uma estratégia em uma reunião de trabalho.",
  },
  {
    id: "a2b2",
    label: "A''B'' · Expansão",
    pct: 70,
    y: 118,
    rx: 124,
    tag: "Reflexão & Rememoração",
    title: "Plano A''B'' — Recordações Singulares",
    desc: "Com a urgência prática suspensa, as lembranças começam a se diferenciar com suas datas, rostos e atmosferas próprias — aproximando-se da história pessoal vivida.",
    example: "Ex.: lembrar a conversa exata e o clima de uma tarde marcante há cinco anos.",
  },
  {
    id: "ab",
    label: "AB · Memória Pura",
    pct: 100,
    y: 58,
    rx: 180,
    tag: "Passado Integral (Virtual)",
    title: "Base AB — Memória Pura e Sonho",
    desc: "A base imóvel conserva integralmente cada instante vivido em sua unicidade irrepetível. No sonho ou no devaneio profundo, desacoplamos da ação imediata e visitamos esta vastidão virtual.",
    example: "Ex.: a lembrança vívida e involuntária de uma cena única da infância (como em Proust).",
  },
];

export function mountMemoryConeDiagram(container) {
  let activePct = 35;

  function pickLevel(pct) {
    return LEVELS.reduce((best, lv) => (Math.abs(lv.pct - pct) < Math.abs(best.pct - pct) ? lv : best), LEVELS[0]);
  }

  function render() {
    const lv = pickLevel(activePct);
    const curY = 238 - (activePct / 100) * 180;
    const curRx = 12 + (activePct / 100) * 168;
    const cx = 250;

    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Matéria e Memória · Cap. III</span>
            <h3>O Cone da Memória (SAB)</h3>
          </div>
          <p class="diagram-sub">Deslize a tensão psicológica entre a ação imediata (S) e a memória pura (AB).</p>
        </div>

        <div class="diagram-body">
          <div style="display:flex; justify-content:center; margin-bottom:1rem;">
            <svg viewBox="0 0 500 295" width="100%" style="max-width:520px; height:auto;" role="img" aria-label="Cone da Memória de Bergson">
              <!-- Plano P (Universo atual / Matéria) -->
              <polygon points="40,266 130,214 460,214 370,266" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-width="1.5" />
              <text x="415" y="229" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">Plano P (Presente)</text>

              <!-- Cone invertido SAB -->
              <polygon points="${cx - 180},58 ${cx + 180},58 ${cx},238" fill="color-mix(in srgb, var(--accent) 9%, transparent)" stroke="var(--accent)" stroke-width="1.8" />
              <ellipse cx="${cx}" cy="58" rx="180" ry="20" fill="color-mix(in srgb, var(--accent) 12%, transparent)" stroke="var(--accent)" stroke-width="1.8" />

              <!-- Seções de referência A''B'' e A'B' -->
              <ellipse cx="${cx}" cy="118" rx="124" ry="14" fill="none" stroke="var(--border-strong)" stroke-width="1" stroke-dasharray="4 4" />
              <ellipse cx="${cx}" cy="178" rx="68" ry="8" fill="none" stroke="var(--border-strong)" stroke-width="1" stroke-dasharray="4 4" />

              <!-- Rótulos laterais -->
              <text x="46" y="62" font-family="var(--font-mono)" font-size="11" font-weight="600" fill="var(--text-secondary)">A</text>
              <text x="442" y="62" font-family="var(--font-mono)" font-size="11" font-weight="600" fill="var(--text-secondary)">B</text>
              <text x="95" y="122" font-family="var(--font-mono)" font-size="10" fill="var(--text-muted)">A''</text>
              <text x="385" y="122" font-family="var(--font-mono)" font-size="10" fill="var(--text-muted)">B''</text>
              <text x="155" y="182" font-family="var(--font-mono)" font-size="10" fill="var(--text-muted)">A'</text>
              <text x="328" y="182" font-family="var(--font-mono)" font-size="10" fill="var(--text-muted)">B'</text>

              <!-- Plano dinâmico ativo -->
              <ellipse cx="${cx}" cy="${curY.toFixed(1)}" rx="${curRx.toFixed(1)}" ry="${Math.max(4, curRx * 0.11).toFixed(1)}"
                fill="color-mix(in srgb, var(--gold) 28%, transparent)"
                stroke="var(--gold)" stroke-width="2.5" />

              <!-- Vértice S (corpo) -->
              <circle cx="${cx}" cy="238" r="${activePct < 15 ? 8 : 5.5}" fill="var(--gold)" stroke="var(--bg-elevated)" stroke-width="2" />
              <text x="${cx + 12}" y="246" font-family="var(--font-mono)" font-size="12" font-weight="700" fill="var(--text)">S (Corpo)</text>

              <!-- Seta vertical de tensão -->
              <line x1="22" y1="234" x2="22" y2="62" stroke="var(--text-muted)" stroke-width="1.2" stroke-dasharray="3 3" />
              <text x="12" y="152" font-family="var(--font-mono)" font-size="9" fill="var(--text-muted)" transform="rotate(-90 12 152)" text-anchor="middle">MEMÓRIA PURA ↑   ↓ AÇÃO</text>
            </svg>
          </div>

          <div style="margin-bottom:1rem;">
            <div style="display:flex; justify-content:space-between; font-family:var(--font-mono); font-size:0.74rem; color:var(--text-muted); margin-bottom:0.35rem;">
              <span>S · Ação (Hábito)</span>
              <strong>Expansão da Memória: ${activePct}%</strong>
              <span>AB · Sonho (Pura)</span>
            </div>
            <input type="range" min="0" max="100" value="${activePct}" class="diagram-slider" data-role="cone-slider" aria-label="Nível de expansão no Cone da Memória" style="width:100%;" />
          </div>

          <div class="diagram-pills" style="display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:1rem;">
            ${LEVELS.map(
              (item) => `
                <button type="button" class="btn btn-sm ${item.id === lv.id ? "btn-primary" : "btn-secondary"}" data-pick-pct="${item.pct}">
                  ${escapeHtml(item.label)}
                </button>
              `
            ).join("")}
          </div>

          <div class="diagram-detail-box" style="padding:1rem 1.15rem; border-radius:var(--radius-sm); background:var(--bg-subtle); border-left:3px solid var(--gold);">
            <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--gold); margin-bottom:0.25rem;">${escapeHtml(lv.tag)}</div>
            <h4 style="margin:0 0 0.4rem; font-family:var(--font-serif); font-size:1.12rem;">${escapeHtml(lv.title)}</h4>
            <p style="margin:0 0 0.45rem; font-size:0.9rem; line-height:1.55; color:var(--text-secondary);">${escapeHtml(lv.desc)}</p>
            <p style="margin:0; font-size:0.83rem; color:var(--text-muted); font-style:italic;">${escapeHtml(lv.example)}</p>
          </div>
        </div>
      </div>
    `;

    container.querySelector('[data-role="cone-slider"]')?.addEventListener("input", (e) => {
      activePct = Number(e.target.value);
      render();
    });

    container.querySelectorAll("[data-pick-pct]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activePct = Number(btn.dataset.pickPct);
        render();
      });
    });
  }

  render();
}

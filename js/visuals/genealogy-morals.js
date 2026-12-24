// Diagrama Interativo 8: Inversão Genealógica dos Valores (Genealogia da Moral & Além do Bem e do Mal)

let instanceCounter = 0;

const DISSERTATIONS = [
  {
    id: "d1",
    label: "Dissertação I · Ressentimento",
    title: "Da oposição 'Bom / Ruim' para 'Bom / Mau'",
    desc: "Na avaliação ativa (senhores), 'bom' nasce da própria plenitude vital e 'ruim' apenas designa o que é vulgar ou fraco. Pela rebelião escrava movida pelo ressentimento, o forte passa a ser demonizado como 'mau' — e a impotência vira 'bondade'."
  },
  {
    id: "d2",
    label: "Dissertação II · Má Consciência",
    title: "Schuld (Dívida × Culpa) e o animal que promete",
    desc: "Para criar um animal confiável que possa prometer o futuro, a sociedade gravou a memória moral pela dor. Quando os instintos agressivos são impedidos de sair para o mundo, voltam-se para dentro — gerando a má consciência."
  },
  {
    id: "d3",
    label: "Dissertação III · Ideal Ascético",
    title: "“O homem prefere querer o nada a não querer”",
    desc: "O ideal ascético (renúncia ao corpo e à terra) triunfou por oferecer uma resposta ao grito 'para que sofrer?'. Contra o horror ao vácuo do niilismo passivo, a vontade humana aceita até negar a própria vida desde que haja um sentido."
  }
];

export function mountGenealogyMoralsDiagram(el) {
  const uid = `gm-${++instanceCounter}`;
  let mode = "senhores";
  let dissIdx = 0;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · Genealogia da Moral &amp; Além do Bem e do Mal</span>
          <h3 class="diagram-title">A Inversão Genealógica dos Valores</h3>
          <p class="diagram-sub">Alterne entre as duas gramáticas morais e explore as três dissertações da obra.</p>
        </div>
        <div class="segmented" role="group" aria-label="Tipo de moral">
          <button type="button" data-gm-mode="senhores" aria-pressed="true">Moral dos Senhores</button>
          <button type="button" data-gm-mode="escravos" aria-pressed="false">Moral dos Escravos</button>
        </div>
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 165" role="img" aria-label="Comparação entre moral dos senhores e moral dos escravos">
          <rect x="24" y="24" width="230" height="118" rx="12" fill="var(--bg-elevated)" stroke="var(--gold)" stroke-width="2" data-role="left-box" />
          <text data-role="left-tag" x="139" y="54" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="var(--gold)">1º · AFIRMAÇÃO DE SI</text>
          <text data-role="left-word" x="139" y="94" text-anchor="middle" font-family="Newsreader, serif" font-size="24" font-weight="700" fill="var(--text)">BOM (Nobre)</text>
          <text data-role="left-sub" x="139" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="var(--text-muted)">Força, coragem, criação ativa</text>

          <line x1="254" y1="83" x2="374" y2="83" stroke="var(--accent)" stroke-width="2.5" stroke-dasharray="5 4" />
          <polygon points="374,77 386,83 374,89" fill="var(--accent)" />
          <text data-role="arrow-lbl" x="319" y="70" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="600" fill="var(--accent)">CONTRASTE SECUNDÁRIO</text>

          <rect x="386" y="24" width="230" height="118" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="2" data-role="right-box" />
          <text data-role="right-tag" x="501" y="54" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="var(--text-muted)">2º · POR DERIVADO</text>
          <text data-role="right-word" x="501" y="94" text-anchor="middle" font-family="Newsreader, serif" font-size="24" font-weight="700" fill="var(--text-secondary)">RUIM (Vulgar)</text>
          <text data-role="right-sub" x="501" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="11" fill="var(--text-muted)">Simples, fraco, sem ódio moral</text>
        </svg>
      </div>

      <div style="margin-top: 1rem; padding-top: 0.9rem; border-top: 1px solid var(--border);">
        <div class="chip-bar" data-role="diss-bar">
          ${DISSERTATIONS.map((d, i) => `<button type="button" class="chip-btn${i === dissIdx ? " active" : ""}" data-diss="${i}">${d.label}</button>`).join("")}
        </div>
        <div class="diagram-panel" data-role="diss-panel" style="margin-top:0;"></div>
      </div>
    </div>
  `;

  function paintMode() {
    const isMaster = mode === "senhores";
    el.querySelectorAll("[data-gm-mode]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.gmMode === mode)));
    el.querySelector('[data-role="left-box"]').setAttribute("stroke", isMaster ? "var(--gold)" : "var(--crimson)");
    el.querySelector('[data-role="left-tag"]').setAttribute("fill", isMaster ? "var(--gold)" : "var(--crimson)");
    el.querySelector('[data-role="left-tag"]').textContent = isMaster ? "1º · AFIRMAÇÃO DE SI" : "1º · NEGAÇÃO REATIVA";
    el.querySelector('[data-role="left-word"]').textContent = isMaster ? "BOM (Nobre)" : "MAU (Perigoso)";
    el.querySelector('[data-role="left-sub"]').textContent = isMaster ? "Força, coragem, criação ativa" : "O forte visto com rancor e medo";

    el.querySelector('[data-role="arrow-lbl"]').textContent = isMaster ? "CONTRASTE SECUNDÁRIO" : "INVERSÃO POR RESSENTIMENTO";

    el.querySelector('[data-role="right-box"]').setAttribute("stroke", isMaster ? "var(--border-strong)" : "var(--teal)");
    el.querySelector('[data-role="right-tag"]').setAttribute("fill", isMaster ? "var(--text-muted)" : "var(--teal)");
    el.querySelector('[data-role="right-tag"]').textContent = isMaster ? "2º · POR DERIVADO" : "2º · AUTODEFINIÇÃO";
    el.querySelector('[data-role="right-word"]').textContent = isMaster ? "RUIM (Vulgar)" : "BOM (Inofensivo)";
    el.querySelector('[data-role="right-sub"]').textContent = isMaster ? "Simples, fraco, sem ódio moral" : "Impotência rebatizada como virtude";
  }

  function paintDiss() {
    const d = DISSERTATIONS[dissIdx];
    el.querySelectorAll("[data-diss]").forEach((b, i) => b.classList.toggle("active", i === dissIdx));
    el.querySelector('[data-role="diss-panel"]').innerHTML = `<h4>${d.title}</h4><p>${d.desc}</p>`;
  }

  el.querySelectorAll("[data-gm-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      mode = btn.dataset.gmMode;
      paintMode();
    });
  });

  el.querySelector('[data-role="diss-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-diss]");
    if (!btn) return;
    dissIdx = Number(btn.dataset.diss);
    paintDiss();
  });

  paintMode();
  paintDiss();
}

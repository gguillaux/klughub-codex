// Diagrama Interativo 2: A Alegoria da Biga Alada (Fedro 246a–254e) + Phármakon

let instanceCounter = 0;

const PHARMAKON_MODES = [
  {
    id: "oral",
    label: "Oralidade Viva (Sócrates)",
    title: "Diálogo dialético face a face",
    pros: "Adapta-se à alma do interlocutor; responde perguntas; gera compreensão ativa (mnémē).",
    cons: "Efêmero e restrito ao alcance da voz e da memória biológica.",
    verdict: "Modelo ideal de filosofia viva para Platão."
  },
  {
    id: "escrita",
    label: "Escrita (Theuth)",
    title: "Phármakon: remédio ou veneno da memória",
    pros: "Preserva ideias através dos séculos e permite estudar clássicos como o próprio Fedro.",
    cons: "Segundo o rei Thamus, pode criar 'aparência de sabedoria' se substituir a reflexão interna (hypómnēsis).",
    verdict: "Ferramenta poderosa quando lida criticamente — e não repetida mecanicamente."
  },
  {
    id: "ia",
    label: "IA Generativa (Era Klughub)",
    title: "O novo phármakon cognitivo",
    pros: "Traduz clássicos, organiza sínteses, gera diagramas e acelera o diálogo interdisciplinar.",
    cons: "Se terceirizar o pensamento crítico, produz a ilusão de saber sem leitura real das fontes.",
    verdict: "Exatamente o equilíbrio buscado pelo Klughub Codex: IA como guia, jamais como muleta."
  }
];

export function mountChariotDiagram(el) {
  const uid = `chariot-${++instanceCounter}`;
  const gradId = `${uid}-skyGrad`;
  const rId = `${uid}-reason`;
  const tId = `${uid}-thymos`;
  const eId = `${uid}-epith`;
  let activeTab = "chariot";
  let pharmIdx = 2;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Simulador Interativo · Fedro</span>
          <h3 class="diagram-title">A Biga Alada &amp; o Phármakon da Memória</h3>
          <p class="diagram-sub">Ajuste o equilíbrio entre Razão, Honra e Desejo para observar o voo da alma rumo às Formas.</p>
        </div>
        <div class="segmented" role="group" aria-label="Alternar visualização">
          <button type="button" data-ch-tab="chariot" aria-pressed="true">Biga Alada</button>
          <button type="button" data-ch-tab="pharmakon" aria-pressed="false">Phármakon (Oral · Escrita · IA)</button>
        </div>
      </div>

      <div data-role="chariot-view">
        <div class="diagram-stage">
          <svg viewBox="0 0 640 245" role="img" aria-label="Simulador SVG da Alegoria da Biga Alada de Platão">
            <defs>
              <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="var(--accent-soft)" />
                <stop offset="68%" stop-color="var(--bg-subtle)" />
                <stop offset="100%" stop-color="var(--gold-soft)" />
              </linearGradient>
            </defs>
            <rect x="0" y="0" width="640" height="245" rx="10" fill="url(#${gradId})" />
            <line x1="20" y1="52" x2="620" y2="52" stroke="var(--gold)" stroke-width="1.2" stroke-dasharray="5 5" />
            <text x="28" y="42" font-family="JetBrains Mono, monospace" font-size="11" font-weight="600" fill="var(--gold)">PLANO DAS FORMAS (HYPEROURÁNIOS TÓPOS)</text>
            <text x="28" y="232" font-family="JetBrains Mono, monospace" font-size="11" fill="var(--text-muted)">MUNDO SENSÍVEL / CORPO TERRENO</text>

            <g data-role="chariot-group" transform="translate(220, 108)">
              <path d="M55 24 Q15 -28 85 -18 Q68 8 85 28 Z" fill="var(--gold)" opacity="0.88" />
              <line x1="65" y1="30" x2="155" y2="22" stroke="var(--text)" stroke-width="1.8" />
              <line x1="65" y1="36" x2="148" y2="58" stroke="var(--text)" stroke-width="1.8" />
              <rect x="20" y="34" width="54" height="26" rx="6" fill="var(--accent)" />
              <circle cx="44" cy="59" r="11" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="3" />
              <circle cx="52" cy="18" r="8" fill="var(--accent)" />
              <line x1="52" y1="26" x2="52" y2="36" stroke="var(--accent)" stroke-width="4" stroke-linecap="round" />
              <text x="44" y="84" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="700" fill="var(--accent)">Cocheiro</text>
              <g>
                <rect x="128" y="10" width="56" height="22" rx="9" fill="#fdfbf7" stroke="var(--border-strong)" stroke-width="1.6" />
                <circle cx="190" cy="14" r="8" fill="#fdfbf7" stroke="var(--border-strong)" stroke-width="1.6" />
                <text x="156" y="4" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" font-weight="600" fill="var(--text)">Thymós</text>
              </g>
              <g>
                <rect x="122" y="46" width="56" height="22" rx="9" fill="#2b2824" stroke="var(--text)" stroke-width="1.2" />
                <circle cx="184" cy="54" r="8" fill="#2b2824" />
                <text x="150" y="82" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" font-weight="600" fill="var(--text-muted)">Epithymía</text>
              </g>
            </g>

            <rect x="596" y="32" width="12" height="182" rx="6" fill="var(--bg-elevated)" stroke="var(--border-strong)" />
            <rect data-role="alt-fill" x="596" y="110" width="12" height="104" rx="6" fill="var(--accent)" />
          </svg>
        </div>

        <div class="diagram-controls">
          <div class="slider-box">
            <label for="${rId}"><span>Cocheiro (Logistikón)</span><span data-role="v-reason">72%</span></label>
            <input id="${rId}" data-role="s-reason" type="range" min="10" max="100" value="72" />
          </div>
          <div class="slider-box">
            <label for="${tId}"><span>Cavalo Branco (Thymós)</span><span data-role="v-thymos">65%</span></label>
            <input id="${tId}" data-role="s-thymos" type="range" min="10" max="100" value="65" />
          </div>
          <div class="slider-box">
            <label for="${eId}"><span>Cavalo Negro (Epithymía)</span><span data-role="v-epith">42%</span></label>
            <input id="${eId}" data-role="s-epith" type="range" min="10" max="100" value="42" />
          </div>
        </div>

        <div class="diagram-panel" data-role="chariot-status"></div>
      </div>

      <div data-role="pharmakon-view" style="display: none;">
        <div class="chip-bar" data-role="pharm-bar">
          ${PHARMAKON_MODES.map((m, i) => `<button type="button" class="chip-btn${i === pharmIdx ? " active" : ""}" data-pharm="${i}">${m.label}</button>`).join("")}
        </div>
        <div class="diagram-panel" data-role="pharm-panel" style="margin-top:0;"></div>
      </div>
    </div>
  `;

  function updateChariot() {
    const r = Number(el.querySelector('[data-role="s-reason"]').value);
    const t = Number(el.querySelector('[data-role="s-thymos"]').value);
    const e = Number(el.querySelector('[data-role="s-epith"]').value);
    el.querySelector('[data-role="v-reason"]').textContent = `${r}%`;
    el.querySelector('[data-role="v-thymos"]').textContent = `${t}%`;
    el.querySelector('[data-role="v-epith"]').textContent = `${e}%`;

    const altitude = Math.max(0, Math.min(100, Math.round((r * 0.62 + t * 0.45) - (e * 0.42) + 28)));
    const y = 160 - (altitude / 100) * 124;
    const tilt = Math.max(-18, Math.min(18, Math.round((e - (r * 0.55 + t * 0.45)) * 0.28)));
    el.querySelector('[data-role="chariot-group"]').setAttribute("transform", `translate(210, ${y}) rotate(${tilt} 100 40)`);

    const fillH = Math.round((altitude / 100) * 182);
    const fill = el.querySelector('[data-role="alt-fill"]');
    fill.setAttribute("y", String(214 - fillH));
    fill.setAttribute("height", String(fillH));

    let diagnosis = "";
    if (altitude >= 72) {
      diagnosis = "<strong>Voo contemplativo (Anámnese plena):</strong> A razão governa com firmeza e o brio apoia a ascensão; os desejos são canalizados sem arrastar a biga para o chão.";
    } else if (altitude >= 42) {
      diagnosis = "<strong>Tensão humana característica:</strong> A alma oscila entre o desejo imediato e a busca da beleza eterna — o retrato exato da condição mortal descrita por Sócrates.";
    } else {
      diagnosis = "<strong>Perda das asas:</strong> O cavalo negro sobrepuja o cocheiro; a alma cai no domínio dos apetites imediatos e esquece o que contemplou antes de nascer.";
    }

    el.querySelector('[data-role="chariot-status"]').innerHTML = `<h4>Altitude da alma: ${altitude}%</h4><p>${diagnosis}</p>`;
  }

  function updatePharm() {
    const m = PHARMAKON_MODES[pharmIdx];
    el.querySelector('[data-role="pharm-panel"]').innerHTML = `
      <h4>${m.title}</h4>
      <p style="margin-bottom:0.55rem;"><strong style="color:var(--teal);">Remédio (virtude):</strong> ${m.pros}</p>
      <p style="margin-bottom:0.55rem;"><strong style="color:var(--crimson);">Veneno (risco):</strong> ${m.cons}</p>
      <p><strong>Síntese Klughub:</strong> ${m.verdict}</p>
    `;
    el.querySelectorAll("[data-pharm]").forEach((b, i) => b.classList.toggle("active", i === pharmIdx));
  }

  el.querySelectorAll("[data-ch-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeTab = btn.dataset.chTab;
      el.querySelectorAll("[data-ch-tab]").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      el.querySelector('[data-role="chariot-view"]').style.display = activeTab === "chariot" ? "" : "none";
      el.querySelector('[data-role="pharmakon-view"]').style.display = activeTab === "pharmakon" ? "" : "none";
    });
  });

  ['[data-role="s-reason"]', '[data-role="s-thymos"]', '[data-role="s-epith"]'].forEach((sel) => {
    el.querySelector(sel).addEventListener("input", updateChariot);
  });
  el.querySelector('[data-role="pharm-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-pharm]");
    if (!btn) return;
    pharmIdx = Number(btn.dataset.pharm);
    updatePharm();
  });

  updateChariot();
  updatePharm();
}

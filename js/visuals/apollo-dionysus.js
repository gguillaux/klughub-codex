// Diagrama Interativo 6: Apolíneo × Dionisíaco (O Nascimento da Tragédia)

let instanceCounter = 0;

const PRESETS = [
  { label: "Tragédia Ática", apollo: 50, dion: 50, note: "Equilíbrio criador (Ésquilo e Sófocles): a música dionisíaca revela o abismo trágico enquanto a forma apolínea o torna suportável e belo." },
  { label: "Socratismo (Eurípides)", apollo: 85, dion: 15, note: "Triunfo do racionalismo teórico ('tudo tem de ser inteligível para ser belo'): a tragédia perde seu mistério musical e vira debate lógico." },
  { label: "Êxtase Puro", apollo: 18, dion: 82, note: "Embriaguez desmedida sem forma: dissolução do indivíduo sem o contorno protetor e luminoso de Apolo." },
  { label: "Rigidez Apolínea", apollo: 92, dion: 8, note: "Ordem fria, estática e burocrática: beleza calculada sem vitalidade criadora." }
];

export function mountApolloDionysusDiagram(el) {
  const uid = `ad-${++instanceCounter}`;
  const sliderId = `${uid}-balance`;
  let apolloVal = 50;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Simulador Interativo · O Nascimento da Tragédia</span>
          <h3 class="diagram-title">A Balança Apolíneo × Dionisíaco</h3>
          <p class="diagram-sub">Deslize o controle ou escolha um cenário histórico para observar a tensão entre forma e êxtase.</p>
        </div>
      </div>

      <div class="chip-bar" data-role="presets">
        ${PRESETS.map((p, i) => `<button type="button" class="chip-btn${i === 0 ? " active" : ""}" data-preset="${i}">${p.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 200" role="img" aria-label="Balança interativa entre o Apolíneo e o Dionisíaco">
          <!-- Fulcro -->
          <polygon points="320,118 296,172 344,172" fill="var(--border-strong)" />
          <line x1="200" y1="172" x2="440" y2="172" stroke="var(--border-strong)" stroke-width="4" stroke-linecap="round" />

          <!-- Barra giratória -->
          <g data-role="beam" transform="rotate(0 320 116)">
            <line x1="120" y1="116" x2="520" y2="116" stroke="var(--text)" stroke-width="5" stroke-linecap="round" />
            <!-- Apolo -->
            <circle cx="130" cy="84" r="32" fill="var(--gold)" opacity="0.92" />
            <text x="130" y="81" text-anchor="middle" font-family="Newsreader, serif" font-size="14" font-weight="700" fill="#ffffff">Apolo</text>
            <text data-role="pct-ap" x="130" y="99" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#fff8e6">50%</text>
            <!-- Dioniso -->
            <circle cx="510" cy="84" r="32" fill="var(--crimson)" opacity="0.92" />
            <text x="510" y="81" text-anchor="middle" font-family="Newsreader, serif" font-size="13.5" font-weight="700" fill="#ffffff">Dioniso</text>
            <text data-role="pct-di" x="510" y="99" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#ffecea">50%</text>
          </g>

          <circle cx="320" cy="116" r="7" fill="var(--accent)" stroke="var(--bg-elevated)" stroke-width="2" />
          <text x="130" y="190" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--gold)">FORMA · SONHO · MEDIDA</text>
          <text x="510" y="190" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--crimson)">MÚSICA · ÊXTASE · CAOS</text>
        </svg>
      </div>

      <div class="slider-box" style="margin-top: 0.9rem;">
        <label for="${sliderId}"><span>Mais Apolíneo</span><span data-role="ratio-label">50% / 50%</span><span>Mais Dionisíaco</span></label>
        <input id="${sliderId}" data-role="slider" type="range" min="5" max="95" value="50" />
      </div>

      <div class="diagram-panel" data-role="panel"></div>
    </div>
  `;

  function paint(customNote) {
    const dionVal = 100 - apolloVal;
    const tilt = Math.round((dionVal - apolloVal) * 0.24);
    el.querySelector('[data-role="beam"]').setAttribute("transform", `rotate(${tilt} 320 116)`);
    el.querySelector('[data-role="pct-ap"]').textContent = `${apolloVal}%`;
    el.querySelector('[data-role="pct-di"]').textContent = `${dionVal}%`;
    el.querySelector('[data-role="ratio-label"]').textContent = `${apolloVal}% Apolo · ${dionVal}% Dioniso`;
    el.querySelector('[data-role="slider"]').value = String(dionVal);

    let title = "";
    let desc = customNote || "";
    if (!desc) {
      if (Math.abs(apolloVal - 50) <= 12) {
        title = "Síntese Trágica (Equilíbrio Criador)";
        desc = "Como na tragédia de Ésquilo e Sófocles, as duas forças se potenciam mutuamente: o abismo dionisíaco ganha beleza e forma apolínea.";
      } else if (apolloVal > 62) {
        title = "Predomínio Apolíneo / Racionalista";
        desc = "Clareza, ordem e controle sobrepõem-se ao instinto musical. Em excesso, conduz ao 'socratismo estético' criticado por Nietzsche.";
      } else {
        title = "Predomínio Dionisíaco / Extático";
        desc = "Energia bruta, música e transbordamento vital. Sem a moldura apolínea, arrisca dissolver o contorno artístico no caos.";
      }
    } else {
      title = `Configuração: ${apolloVal}% Apolíneo × ${dionVal}% Dionisíaco`;
    }

    el.querySelector('[data-role="panel"]').innerHTML = `<h4>${title}</h4><p>${desc}</p>`;
  }

  el.querySelector('[data-role="slider"]').addEventListener("input", (e) => {
    const dionVal = Number(e.target.value);
    apolloVal = 100 - dionVal;
    el.querySelectorAll("[data-preset]").forEach((b) => b.classList.remove("active"));
    paint();
  });

  el.querySelector('[data-role="presets"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-preset]");
    if (!btn) return;
    const preset = PRESETS[Number(btn.dataset.preset)];
    apolloVal = preset.apollo;
    el.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("active", b === btn));
    paint(preset.note);
  });

  paint(PRESETS[0].note);
}

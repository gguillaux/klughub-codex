// Diagrama Interativo 4: Alegoria da Caverna & Linha Dividida (A República VI–VII)

let instanceCounter = 0;

const LEVELS = [
  {
    id: "eikasia",
    label: "1. Eikasia",
    domain: "Doxa · Mundo Visível",
    object: "Sombras, reflexos e ecos",
    cave: "Prisioneiros acorrentados olhando apenas a parede de sombras.",
    modern: "Narrativas de segunda mão, bolhas algorítmicas e aparências sem checagem.",
    desc: "O grau mais frágil de apreensão do real: tomamos imagens projetadas por terceiros como se fossem o próprio mundo.",
    cx: 95
  },
  {
    id: "pistis",
    label: "2. Pistis",
    domain: "Doxa · Mundo Visível",
    object: "Objetos físicos, corpos e estatuetas",
    cave: "A fogueira e os manipuladores carregando marionetes sobre o muro.",
    modern: "Observação empírica direta e senso comum — ainda sujeitos à mudança e ao contexto.",
    desc: "Ao soltar as correntes e virar a cabeça, o prisioneiro vê a origem das sombras, mas ainda permanece dentro da caverna sensível.",
    cx: 245
  },
  {
    id: "dianoia",
    label: "3. Dianoia",
    domain: "Episteme · Mundo Inteligível",
    object: "Entes matemáticos e hipóteses",
    cave: "Saída da caverna: reflexos na água e objetos reais sob a luz externa.",
    modern: "Modelos científicos, lógica formal, matemática e abstrações analíticas.",
    desc: "O pensamento discursivo raciocina a partir de hipóteses claras e diagramas, inaugurando o domínio inteligível.",
    cx: 410
  },
  {
    id: "noesis",
    label: "4. Noesis",
    domain: "Episteme · Mundo Inteligível",
    object: "As Formas (Eidos) e a Ideia do Bem",
    cave: "Olhar diretamente para o Sol — fonte de luz, verdade e ser.",
    modern: "Filosofia crítica capaz de examinar seus próprios pressupostos éticos e ontológicos.",
    desc: "O ápice da Linha Dividida: a dialética sobe pelas hipóteses até alcançar um princípio incondicionado — o Bem.",
    cx: 560
  }
];

export function mountCaveDiagram(el) {
  const uid = `cave-${++instanceCounter}`;
  let active = 0;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · A República (Livros VI–VII)</span>
          <h3 class="diagram-title">Alegoria da Caverna &amp; Linha Dividida</h3>
          <p class="diagram-sub">Clique nos botões ou diretamente nas quatro zonas da ilustração para percorrer das sombras até o Sol.</p>
        </div>
      </div>

      <div class="chip-bar" data-role="cave-bar">
        ${LEVELS.map((lv, i) => `<button type="button" class="chip-btn${i === active ? " active" : ""}" data-lv="${i}">${lv.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 235" role="img" aria-label="Diagrama SVG interativo da Alegoria da Caverna e Linha Dividida">
          <!-- Fundo Caverna vs Exterior -->
          <rect x="0" y="0" width="320" height="175" rx="8" fill="#1d222b" />
          <rect x="320" y="0" width="320" height="175" rx="8" fill="var(--accent-soft)" />
          <line x1="320" y1="0" x2="320" y2="175" stroke="var(--gold)" stroke-width="2" stroke-dasharray="5 4" />

          <text x="160" y="24" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#9fb0c8">MUNDO VISÍVEL (DOXA)</text>
          <text x="480" y="24" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="var(--accent)">MUNDO INTELIGÍVEL (EPISTEME)</text>

          <!-- Zona 1: Sombras (Eikasia) -->
          <g class="cave-zone" data-lv="0" role="button" tabindex="0" aria-label="Eikasia: Sombras e reflexos" style="cursor:pointer;">
            <rect class="zone-ring" x="14" y="40" width="150" height="128" rx="8" fill="transparent" stroke="var(--gold)" stroke-width="2" opacity="1" />
            <rect x="28" y="64" width="12" height="72" rx="3" fill="#4f5b70" />
            <circle cx="95" cy="108" r="14" fill="#3a4354" />
            <path d="M95 122 L80 144 M95 122 L110 144" stroke="#3a4354" stroke-width="5" stroke-linecap="round" />
            <text x="95" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#cbd5e1">Eikasia</text>
          </g>

          <!-- Zona 2: Muro & Fogo (Pistis) -->
          <g class="cave-zone" data-lv="1" role="button" tabindex="0" aria-label="Pistis: Crença sensível" style="cursor:pointer;">
            <rect class="zone-ring" x="174" y="40" width="136" height="128" rx="8" fill="transparent" stroke="var(--gold)" stroke-width="2" opacity="0" />
            <rect x="196" y="102" width="12" height="44" rx="2" fill="#7c6648" />
            <circle cx="248" cy="102" r="16" fill="#f59e0b" opacity="0.88" />
            <circle cx="248" cy="102" r="24" fill="#f59e0b" opacity="0.22" />
            <text x="245" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#fde68a">Pistis</text>
          </g>

          <!-- Zona 3: Dianoia -->
          <g class="cave-zone" data-lv="2" role="button" tabindex="0" aria-label="Dianoia: Pensamento matemático" style="cursor:pointer;">
            <rect class="zone-ring" x="330" y="40" width="152" height="128" rx="8" fill="transparent" stroke="var(--accent)" stroke-width="2" opacity="0" />
            <polygon points="410,64 440,122 380,122" fill="none" stroke="var(--accent)" stroke-width="2.5" />
            <circle cx="410" cy="102" r="14" fill="none" stroke="var(--gold)" stroke-width="2" />
            <text x="410" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="var(--accent)">Dianoia</text>
          </g>

          <!-- Zona 4: Sol / Bem (Noesis) -->
          <g class="cave-zone" data-lv="3" role="button" tabindex="0" aria-label="Noesis: Formas e Ideia do Bem" style="cursor:pointer;">
            <rect class="zone-ring" x="490" y="40" width="136" height="128" rx="8" fill="transparent" stroke="var(--gold)" stroke-width="2" opacity="0" />
            <circle cx="560" cy="88" r="26" fill="var(--gold)" />
            <circle cx="560" cy="88" r="38" fill="var(--gold)" opacity="0.25" />
            <text x="560" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="700" fill="var(--gold)">Noesis (Bem)</text>
          </g>

          <!-- Linha Dividida na base -->
          <line x1="20" y1="200" x2="620" y2="200" stroke="var(--border-strong)" stroke-width="3" />
          <line x1="170" y1="192" x2="170" y2="208" stroke="var(--border-strong)" stroke-width="2" />
          <line x1="320" y1="186" x2="320" y2="214" stroke="var(--gold)" stroke-width="3" />
          <line x1="485" y1="192" x2="485" y2="208" stroke="var(--border-strong)" stroke-width="2" />
          <circle data-role="marker" cx="95" cy="200" r="8" fill="var(--accent)" stroke="#ffffff" stroke-width="2.5" />
          <text x="95" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Sombras</text>
          <text x="245" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Coisas</text>
          <text x="410" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Matemática</text>
          <text x="560" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Formas / Bem</text>
        </svg>
      </div>

      <div class="diagram-panel" data-role="cave-panel"></div>
    </div>
  `;

  function paint() {
    const lv = LEVELS[active];
    el.querySelector('[data-role="marker"]').setAttribute("cx", String(lv.cx));
    el.querySelectorAll("[data-lv]").forEach((node) => {
      const idx = Number(node.dataset.lv);
      if (node.tagName === "BUTTON") {
        node.classList.toggle("active", idx === active);
      } else {
        const ring = node.querySelector(".zone-ring");
        if (ring) ring.setAttribute("opacity", idx === active ? "1" : "0");
      }
    });
    el.querySelector('[data-role="cave-panel"]').innerHTML = `
      <div style="font-family:var(--font-mono); font-size:0.72rem; color:var(--gold); margin-bottom:0.25rem;">${lv.domain} · Objeto: ${lv.object}</div>
      <h4>${lv.label}</h4>
      <p style="margin-bottom:0.45rem;">${lv.desc}</p>
      <p style="margin-bottom:0.35rem;"><strong>Na Caverna:</strong> ${lv.cave}</p>
      <p><strong>Analogia contemporânea:</strong> ${lv.modern}</p>
    `;
  }

  el.querySelector('[data-role="cave-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-lv]");
    if (!btn) return;
    active = Number(btn.dataset.lv);
    paint();
  });

  el.querySelectorAll(".cave-zone").forEach((zone) => {
    const select = () => {
      active = Number(zone.dataset.lv);
      paint();
    };
    zone.addEventListener("click", select);
    zone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        select();
      }
    });
  });

  paint();
}

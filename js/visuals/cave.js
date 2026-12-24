// Diagrama Interativo 4: Alegoria da Caverna & Linha Dividida (A República VI–VII)

const LEVELS = [
  {
    id: "eikasia",
    label: "1. Eikasia",
    domain: "Doxa · Mundo Visível",
    object: "Sombras, reflexos e ecos",
    cave: "Prisioneiros acorrentados olhando apenas a parede de sombras.",
    modern: "Boas ou más narrativas de segunda mão, bolhas algorítmicas e aparências sem checagem.",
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
  let active = 0;

  el.innerHTML = `
    <div class="diagram-card">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · A República (Livros VI–VII)</span>
          <h3 class="diagram-title">Alegoria da Caverna &amp; Linha Dividida</h3>
          <p class="diagram-sub">Clique nos quatro níveis epistêmicos para iluminar cada região da travessia — das sombras até o Sol.</p>
        </div>
      </div>

      <div class="chip-bar" id="cave-bar">
        ${LEVELS.map((lv, i) => `<button type="button" class="chip-btn${i === active ? " active" : ""}" data-lv="${i}">${lv.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 235" role="img" aria-label="Diagrama SVG da Alegoria da Caverna e Linha Dividida">
          <!-- Fundo Caverna vs Exterior -->
          <rect x="0" y="0" width="320" height="175" rx="8" fill="#1d222b" />
          <rect x="320" y="0" width="320" height="175" rx="8" fill="var(--accent-soft)" />
          <line x1="320" y1="0" x2="320" y2="175" stroke="var(--gold)" stroke-width="2" stroke-dasharray="5 4" />

          <text x="160" y="24" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="#9fb0c8">MUNDO VISÍVEL (DOXA)</text>
          <text x="480" y="24" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" fill="var(--accent)">MUNDO INTELIGÍVEL (EPISTEME)</text>

          <!-- Zona 1: Sombras -->
          <rect x="28" y="64" width="12" height="72" rx="3" fill="#4f5b70" />
          <circle cx="95" cy="108" r="14" fill="#3a4354" />
          <path d="M95 122 L80 144 M95 122 L110 144" stroke="#3a4354" stroke-width="5" stroke-linecap="round" />
          <text x="95" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#cbd5e1">Eikasia</text>

          <!-- Zona 2: Muro & Fogo -->
          <rect x="196" y="102" width="12" height="44" rx="2" fill="#7c6648" />
          <circle cx="248" cy="102" r="16" fill="#f59e0b" opacity="0.88" />
          <circle cx="248" cy="102" r="24" fill="#f59e0b" opacity="0.22" />
          <text x="245" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="#fde68a">Pistis</text>

          <!-- Zona 3: Dianoia -->
          <polygon points="410,64 440,122 380,122" fill="none" stroke="var(--accent)" stroke-width="2.5" />
          <circle cx="410" cy="102" r="14" fill="none" stroke="var(--gold)" stroke-width="2" />
          <text x="410" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="600" fill="var(--accent)">Dianoia</text>

          <!-- Zona 4: Sol / Bem -->
          <circle cx="560" cy="88" r="26" fill="var(--gold)" />
          <circle cx="560" cy="88" r="38" fill="var(--gold)" opacity="0.25" />
          <text x="560" y="160" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" font-weight="700" fill="var(--gold)">Noesis (Bem)</text>

          <!-- Linha Dividida na base -->
          <line x1="20" y1="200" x2="620" y2="200" stroke="var(--border-strong)" stroke-width="3" />
          <line x1="170" y1="192" x2="170" y2="208" stroke="var(--border-strong)" stroke-width="2" />
          <line x1="320" y1="186" x2="320" y2="214" stroke="var(--gold)" stroke-width="3" />
          <line x1="485" y1="192" x2="485" y2="208" stroke="var(--border-strong)" stroke-width="2" />
          <circle id="cave-marker" cx="95" cy="200" r="8" fill="var(--accent)" stroke="#ffffff" stroke-width="2.5" />
          <text x="95" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Sombras</text>
          <text x="245" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Coisas</text>
          <text x="410" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Matemática</text>
          <text x="560" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" fill="var(--text-muted)">Formas / Bem</text>
        </svg>
      </div>

      <div class="diagram-panel" id="cave-panel"></div>
    </div>
  `;

  function paint() {
    const lv = LEVELS[active];
    el.querySelector("#cave-marker").setAttribute("cx", String(lv.cx));
    el.querySelectorAll("[data-lv]").forEach((b, i) => b.classList.toggle("active", i === active));
    el.querySelector("#cave-panel").innerHTML = `
      <div style="font-family:var(--font-mono); font-size:0.72rem; color:var(--gold); margin-bottom:0.25rem;">${lv.domain} · Objeto: ${lv.object}</div>
      <h4>${lv.label}</h4>
      <p style="margin-bottom:0.45rem;">${lv.desc}</p>
      <p style="margin-bottom:0.35rem;"><strong>Na Caverna:</strong> ${lv.cave}</p>
      <p><strong>Analogia contemporânea:</strong> ${lv.modern}</p>
    `;
  }

  el.querySelector("#cave-bar").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-lv]");
    if (!btn) return;
    active = Number(btn.dataset.lv);
    paint();
  });

  paint();
}

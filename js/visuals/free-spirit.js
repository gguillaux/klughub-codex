// Diagrama Interativo 9: As 3 Fases de Nietzsche (1872–1888) & Mapa do Ecce Homo

let instanceCounter = 0;

const TIMELINE = [
  {
    year: "1872",
    title: "O Nascimento da Tragédia",
    phase: "Fase Estética",
    slug: "o-nascimento-da-tragedia",
    desc: "Apolíneo × Dionisíaco, crítica ao socratismo estético e defesa da arte como justificação da existência."
  },
  {
    year: "1878",
    title: "Humano, Demasiado Humano",
    phase: "Espírito Livre",
    slug: "humano-demasiado-humano",
    desc: "Ruptura com o romantismo: nascimento da filosofia histórica, do estilo aforístico e do ethos do andarilho."
  },
  {
    year: "1882/87",
    title: "A Gaia Ciência",
    phase: "Virada Trágica",
    slug: "a-gaia-ciencia",
    desc: "Morte de Deus (§125), Sombras de Deus (§108), Amor Fati (§276), Eterno Retorno (§341) e Grande Saúde (§382)."
  },
  {
    year: "1883–85",
    title: "Assim Falou Zaratustra",
    phase: "Poema Filosófico",
    slug: "assim-falou-zaratustra",
    desc: "Morte de Deus, Übermensch, Três Metamorfoses do Espírito, corpo como 'grande razão' e Eterno Retorno."
  },
  {
    year: "1886",
    title: "Além do Bem e do Mal",
    phase: "Crítica Conceitual",
    slug: "alem-do-bem-e-do-mal",
    desc: "Questionamento da 'vontade de verdade', perspectivismo e distinção entre moral dos senhores e dos escravos."
  },
  {
    year: "1887",
    title: "Genealogia da Moral",
    phase: "Obra-Prima Analítica",
    slug: "genealogia-da-moral",
    desc: "Três dissertações sobre Ressentimento, Má Consciência (Schuld) e o triunfo do Ideal Ascético."
  },
  {
    year: "1888",
    title: "Ecce Homo",
    phase: "Balanço Final",
    slug: "ecce-homo",
    desc: "Autobiografia irônica e lúcida que revisita cada obra e resume sua ética no Amor Fati."
  }
];

export function mountFreeSpiritDiagram(el) {
  const uid = `fs-${++instanceCounter}`;
  let active = 1;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Linha do Tempo Interativa · Nietzsche (1872–1888)</span>
          <h3 class="diagram-title">As Três Fases Filosóficas &amp; Sete Obras do Codex</h3>
          <p class="diagram-sub">Clique em qualquer ano para explorar a evolução de Nietzsche da tragédia grega até o Amor Fati.</p>
        </div>
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 135" role="img" aria-label="Linha do tempo das 7 obras de Nietzsche no Klughub Codex">
          <line x1="42" y1="68" x2="598" y2="68" stroke="var(--border-strong)" stroke-width="3" />
          ${TIMELINE.map((t, i) => {
            const x = 48 + i * 90;
            return `
              <g class="fs-node" data-idx="${i}" role="button" tabindex="0" aria-label="${t.year}: ${t.title}" style="cursor:pointer;">
                <circle cx="${x}" cy="68" r="${i === active ? 13 : 9}" fill="${i === active ? "var(--crimson)" : "var(--bg-elevated)"}" stroke="${i === active ? "var(--gold)" : "var(--border-strong)"}" stroke-width="2.5" />
                <text x="${x}" y="40" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="${i === active ? "var(--crimson)" : "var(--text-muted)"}">${t.year}</text>
                <text x="${x}" y="106" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.2" font-weight="600" fill="${i === active ? "var(--text)" : "var(--text-muted)"}">${t.phase.split(" ")[0]}</text>
              </g>
            `;
          }).join("")}
        </svg>
      </div>

      <div class="diagram-panel" data-role="panel"></div>
    </div>
  `;

  function paint() {
    const t = TIMELINE[active];
    el.querySelectorAll(".fs-node").forEach((g, i) => {
      const c = g.querySelector("circle");
      const texts = g.querySelectorAll("text");
      const isAct = i === active;
      c.setAttribute("r", isAct ? "13" : "9");
      c.setAttribute("fill", isAct ? "var(--crimson)" : "var(--bg-elevated)");
      c.setAttribute("stroke", isAct ? "var(--gold)" : "var(--border-strong)");
      texts[0].setAttribute("fill", isAct ? "var(--crimson)" : "var(--text-muted)");
      texts[1].setAttribute("fill", isAct ? "var(--text)" : "var(--text-muted)");
    });
    el.querySelector('[data-role="panel"]').innerHTML = `
      <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem;">
        <h4 style="margin:0;">${t.year} · ${t.title} <span style="font-family:var(--font-mono); font-size:0.72rem; color:var(--gold);">(${t.phase})</span></h4>
        <a href="#/obra/${t.slug}" class="btn btn-secondary btn-sm">Abrir obra →</a>
      </div>
      <p style="margin-top:0.45rem;">${t.desc}</p>
    `;
  }

  el.querySelectorAll(".fs-node").forEach((g) => {
    const select = () => {
      active = Number(g.dataset.idx);
      paint();
    };
    g.addEventListener("click", select);
    g.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        select();
      }
    });
  });

  paint();
}

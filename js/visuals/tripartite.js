// Diagrama Interativo 5: Alma Tripartite × Pólis × Regimes Políticos (A República IV & VIII)

let instanceCounter = 0;

const PARTS = [
  {
    id: "razao",
    label: "Logistikón (Razão)",
    cityClass: "Governantes (Filósofos)",
    virtue: "Sabedoria (Sophía)",
    color: "var(--accent)",
    desc: "Ama o conhecimento e delibera pelo bem do conjunto. Sem o comando da razão, coragem vira fanatismo e desejo vira compulsão."
  },
  {
    id: "brio",
    label: "Thymós (Brio / Honra)",
    cityClass: "Guardiões (Auxiliares)",
    virtue: "Coragem (Andreía)",
    color: "var(--gold)",
    desc: "Energia da honra, lealdade e indignação diante da injustiça. Bem educada, torna-se a grande aliada da razão."
  },
  {
    id: "desejo",
    label: "Epithymía (Apetites)",
    cityClass: "Produtores (Artesãos / Comércio)",
    virtue: "Temperança (Sōphrosýnē)",
    color: "var(--teal)",
    desc: "Necessidades vitais, prazeres e busca de riqueza. Quando disciplinada em acordo com as outras partes, garante prosperidade material sem corromper o todo."
  }
];

const REGIMES = [
  { name: "1. Aristocracia", ruler: "Razão (Sabedoria)", desc: "Governo dos melhores no sentido ético e intelectual — ideal em que filosofia e poder convergem." },
  { name: "2. Timocracia", ruler: "Brio (Honra / Glória)", desc: "Quando a elite começa a competir por prestígio e poder militar (modelo inspirado em Esparta)." },
  { name: "3. Oligarquia", ruler: "Apetite necessário (Riqueza)", desc: "O governo dos poucos ricos: a virtude é substituída pelo censo patrimonial, dividindo a cidade em duas — ricos e pobres." },
  { name: "4. Democracia", ruler: "Liberdade ilimitada", desc: "Todos os desejos tornam-se equivalentes; a cidade encanta pela diversidade, mas pode fragilizar-se frente a demagogos." },
  { name: "5. Tirania", ruler: "Paixões desenfreadas", desc: "O excesso de liberdade e a polarização abrem espaço para o 'protetor do povo' que governa pelo medo — a alma mais escrava." }
];

export function mountTripartiteDiagram(el) {
  const uid = `trip-${++instanceCounter}`;
  let partIdx = 0;
  let regimeIdx = 0;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · A República (Livros IV &amp; VIII)</span>
          <h3 class="diagram-title">Alma Tripartite × Pólis &amp; Ciclo dos Regimes</h3>
          <p class="diagram-sub">Explore a simetria entre psicologia individual e política, e percorra a degeneração das cinco constituições.</p>
        </div>
      </div>

      <div class="chip-bar" data-role="trip-bar">
        ${PARTS.map((p, i) => `<button type="button" class="chip-btn${i === partIdx ? " active" : ""}" data-part="${i}">${p.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 164" role="img" aria-label="Correspondência entre Alma, Pólis e Virtude em A República">
          <rect x="20" y="20" width="176" height="122" rx="12" fill="var(--bg-elevated)" stroke="var(--accent)" stroke-width="2" data-role="box-alma" />
          <text x="108" y="48" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text-muted)">PARTE DA ALMA</text>
          <text data-role="txt-alma" x="108" y="88" text-anchor="middle" font-family="Newsreader, serif" font-size="18" font-weight="700" fill="var(--accent)">Logistikón</text>

          <line x1="196" y1="81" x2="232" y2="81" stroke="var(--gold)" stroke-width="2.5" />
          <polygon points="232,76 242,81 232,86" fill="var(--gold)" />

          <rect x="242" y="20" width="176" height="122" rx="12" fill="var(--bg-elevated)" stroke="var(--gold)" stroke-width="2" data-role="box-polis" />
          <text x="330" y="48" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text-muted)">CLASSE NA PÓLIS</text>
          <text data-role="txt-polis" x="330" y="88" text-anchor="middle" font-family="Newsreader, serif" font-size="16.5" font-weight="700" fill="var(--text)">Governantes</text>

          <line x1="418" y1="81" x2="454" y2="81" stroke="var(--gold)" stroke-width="2.5" />
          <polygon points="454,76 464,81 454,86" fill="var(--gold)" />

          <rect x="464" y="20" width="156" height="122" rx="12" fill="var(--bg-elevated)" stroke="var(--teal)" stroke-width="2" data-role="box-virtue" />
          <text x="542" y="48" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text-muted)">VIRTUDE PRÓPRIA</text>
          <text data-role="txt-virtue" x="542" y="88" text-anchor="middle" font-family="Newsreader, serif" font-size="16.5" font-weight="700" fill="var(--teal)">Sabedoria</text>
        </svg>
      </div>

      <div class="diagram-panel" data-role="trip-panel"></div>

      <div style="margin-top: 1.15rem; padding-top: 1rem; border-top: 1px solid var(--border);">
        <div class="diagram-eyebrow" style="margin-bottom: 0.5rem;">Ciclo de Degeneração dos 5 Regimes (Livro VIII)</div>
        <div class="chip-bar" data-role="reg-bar">
          ${REGIMES.map((r, i) => `<button type="button" class="chip-btn${i === regimeIdx ? " active" : ""}" data-reg="${i}">${r.name}</button>`).join("")}
        </div>
        <div class="diagram-panel" data-role="reg-panel" style="margin-top:0;"></div>
      </div>
    </div>
  `;

  function paintPart() {
    const p = PARTS[partIdx];
    el.querySelector('[data-role="txt-alma"]').textContent = p.label.split(" ")[0];
    el.querySelector('[data-role="txt-alma"]').setAttribute("fill", p.color);
    el.querySelector('[data-role="txt-polis"]').textContent = p.cityClass.split(" (")[0];
    el.querySelector('[data-role="txt-virtue"]').textContent = p.virtue.split(" (")[0];
    el.querySelector('[data-role="box-alma"]').setAttribute("stroke", p.color);
    el.querySelectorAll("[data-part]").forEach((b, i) => b.classList.toggle("active", i === partIdx));
    el.querySelector('[data-role="trip-panel"]').innerHTML = `
      <h4>${p.label} → ${p.cityClass} → ${p.virtue}</h4>
      <p>${p.desc} Quando todas operam em harmonia, emerge a quarta virtude: a <strong>Justiça (Dikaiosyne)</strong>.</p>
    `;
  }

  function paintRegime() {
    const r = REGIMES[regimeIdx];
    el.querySelectorAll("[data-reg]").forEach((b, i) => b.classList.toggle("active", i === regimeIdx));
    el.querySelector('[data-role="reg-panel"]').innerHTML = `
      <h4>${r.name} <span style="font-family:var(--font-mono); font-size:0.72rem; color:var(--gold);">· Princípio dominante: ${r.ruler}</span></h4>
      <p>${r.desc}</p>
    `;
  }

  el.querySelector('[data-role="trip-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-part]");
    if (!btn) return;
    partIdx = Number(btn.dataset.part);
    paintPart();
  });
  el.querySelector('[data-role="reg-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-reg]");
    if (!btn) return;
    regimeIdx = Number(btn.dataset.reg);
    paintRegime();
  });

  paintPart();
  paintRegime();
}

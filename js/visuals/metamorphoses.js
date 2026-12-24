// Diagrama Interativo 7: As Três Metamorfoses do Espírito (Assim Falou Zaratustra)

let instanceCounter = 0;

const STAGES = [
  {
    id: "camelo",
    label: "1. Camelo",
    motto: "“Tu deves!”",
    subtitle: "O espírito que carrega o peso",
    color: "#8b6b3e",
    desc: "O camelo ajoelha-se e aceita os fardos mais pesados: tradição, moral herdada, culpa, respeito às autoridades e regras alheias. Sem essa disciplina inicial, não há força para atravessar o deserto."
  },
  {
    id: "leao",
    label: "2. Leão",
    motto: "“Eu quero!”",
    subtitle: "A conquista da liberdade negativa",
    color: "var(--crimson)",
    desc: "No deserto, o camelo transforma-se em leão para enfrentar o grande dragão chamado 'Tu deves'. O leão diz um sagrado 'NÃO' aos dogmas — conquistando liberdade, mas ainda incapaz de criar novos valores."
  },
  {
    id: "crianca",
    label: "3. Criança",
    motto: "“Sagrado dizer-sim”",
    subtitle: "Inocência, jogo e criação",
    color: "var(--gold)",
    desc: "Por fim, o leão vira criança: inocência e esquecimento, um novo começo, uma roda que gira por si mesma. Só quem cria sem ressentimento encarna o ideal do Além-do-Homem (Übermensch)."
  }
];

export function mountMetamorphosesDiagram(el) {
  const uid = `meta-${++instanceCounter}`;
  let active = 0;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · Assim Falou Zaratustra (Parte I, §1)</span>
          <h3 class="diagram-title">As Três Metamorfoses do Espírito</h3>
          <p class="diagram-sub">Clique em cada estágio no diagrama ou nos botões para acompanhar a travessia do dever à criação.</p>
        </div>
      </div>

      <div class="chip-bar" data-role="stage-bar">
        ${STAGES.map((s, i) => `<button type="button" class="chip-btn${i === active ? " active" : ""}" data-st="${i}">${s.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 190" role="img" aria-label="As três metamorfoses do espírito: Camelo, Leão e Criança">
          <line x1="192" y1="95" x2="230" y2="95" stroke="var(--gold)" stroke-width="2.5" />
          <polygon points="230,89 242,95 230,101" fill="var(--gold)" />
          <line x1="398" y1="95" x2="436" y2="95" stroke="var(--gold)" stroke-width="2.5" />
          <polygon points="436,89 448,95 436,101" fill="var(--gold)" />

          ${STAGES.map((s, i) => {
            const x = 22 + i * 212;
            return `
              <g class="meta-node" data-st="${i}" role="button" tabindex="0" aria-label="${s.label}: ${s.motto}" style="cursor:pointer;">
                <rect x="${x}" y="24" width="170" height="142" rx="14" fill="var(--bg-elevated)" stroke="${i === active ? s.color : "var(--border-strong)"}" stroke-width="${i === active ? "3" : "1.5"}" />
                <text x="${x + 85}" y="58" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="${s.color}">${s.label.toUpperCase()}</text>
                <text x="${x + 85}" y="98" text-anchor="middle" font-family="Newsreader, serif" font-size="19" font-weight="700" fill="var(--text)">${s.motto}</text>
                <text x="${x + 85}" y="132" text-anchor="middle" font-family="Inter, sans-serif" font-size="10.5" fill="var(--text-muted)">${s.subtitle}</text>
              </g>
            `;
          }).join("")}
        </svg>
      </div>

      <div class="diagram-panel" data-role="panel"></div>
    </div>
  `;

  function paint() {
    const s = STAGES[active];
    el.querySelectorAll("[data-st]").forEach((node) => {
      const idx = Number(node.dataset.st);
      if (node.tagName === "BUTTON") {
        node.classList.toggle("active", idx === active);
      } else {
        const rect = node.querySelector("rect");
        rect.setAttribute("stroke", idx === active ? STAGES[idx].color : "var(--border-strong)");
        rect.setAttribute("stroke-width", idx === active ? "3" : "1.5");
      }
    });
    el.querySelector('[data-role="panel"]').innerHTML = `
      <h4>${s.label} — ${s.motto} <span style="font-family:var(--font-mono); font-size:0.72rem; color:var(--text-muted);">(${s.subtitle})</span></h4>
      <p>${s.desc}</p>
    `;
  }

  el.querySelector('[data-role="stage-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-st]");
    if (!btn) return;
    active = Number(btn.dataset.st);
    paint();
  });

  el.querySelectorAll(".meta-node").forEach((node) => {
    const select = () => {
      active = Number(node.dataset.st);
      paint();
    };
    node.addEventListener("click", select);
    node.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        select();
      }
    });
  });

  paint();
}

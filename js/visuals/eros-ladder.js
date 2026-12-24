// Diagrama Interativo 3: Escada de Eros (Diotima) & Os 7 Discursos (O Banquete)

let instanceCounter = 0;

const STEPS = [
  { n: 1, title: "Um belo corpo", tag: "Sensível", desc: "A iniciação começa no encantamento concreto por uma única pessoa bela — Eros nasce da experiência real, não de abstrações frias." },
  { n: 2, title: "Todos os belos corpos", tag: "Generalização", desc: "O amante descobre que a beleza num corpo é irmã da beleza em outro, libertando-se da possessividade exclusiva." },
  { n: 3, title: "Beleza das almas", tag: "Interioridade", desc: "Passa-se a valorizar a beleza de caráter, inteligência e integridade acima da aparência passageira." },
  { n: 4, title: "Belas ações e leis", tag: "Ética & Pólis", desc: "O desejo alarga-se para a justiça, instituições bem ordenadas e costumes nobres que educam a comunidade." },
  { n: 5, title: "Belos conhecimentos", tag: "Episteme", desc: "A alma enamora-se das ciências, da matemática e da filosofia — o grande 'oceano do belo'." },
  { n: 6, title: "A Beleza em Si (Eidos)", tag: "Contemplação", desc: "Visão súbita do belo eterno, incorruptível e imutável: o ápice da ascensão filosófica narrada por Diotima (210e–212a)." }
];

const SPEECHES = [
  { who: "Fedro", role: "Entusiasta literário", thesis: "Eros é o mais antigo dos deuses e inspira coragem moral e vergonha do que é vil." },
  { who: "Pausânias", role: "Legalista", thesis: "Distingue o Eros Vulgar (focado só no corpo) do Eros Celeste (voltado à virtude e à educação)." },
  { who: "Erixímaco", role: "Médico", thesis: "Estende Eros ao cosmos inteiro: harmonia dos opostos na saúde, música e natureza." },
  { who: "Aristófanes", role: "Comediógrafo", thesis: "O mito dos andróginos: éramos seres duplos partidos por Zeus; amar é buscar nossa metade perdida." },
  { who: "Agatão", role: "Poeta trágico", thesis: "Elogia Eros como o mais jovem, delicado, belo e virtuoso dos deuses — puro brilho retórico." },
  { who: "Sócrates / Diotima", role: "Filósofo", thesis: "Eros é um daimon entre ignorância e sabedoria (filho de Poros e Pênia) que nos eleva pela Escada do Belo." },
  { who: "Alcibíades", role: "Político / General", thesis: "Troca o elogio ao deus pelo elogio a Sócrates: feio por fora como um Sileno, mas divino por dentro." }
];

export function mountErosLadderDiagram(el) {
  const uid = `eros-${++instanceCounter}`;
  let activeStep = 5;
  let activeSpeech = 5;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · O Banquete</span>
          <h3 class="diagram-title">A Escada de Eros &amp; os Sete Discursos</h3>
          <p class="diagram-sub">Clique em cada degrau de Diotima para percorrer a ascensão do desejo, ou compare os oradores da noite.</p>
        </div>
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 240" role="img" aria-label="Escada de Eros de Diotima em seis degraus">
          ${STEPS.map((s, i) => {
            const x = 24 + i * 98;
            const h = 44 + i * 32;
            const y = 216 - h;
            return `
              <g class="eros-step" data-step="${i}" role="button" tabindex="0" aria-label="Degrau ${s.n}: ${s.title}" style="cursor:pointer;">
                <rect x="${x}" y="${y}" width="88" height="${h}" rx="8" fill="${i === activeStep ? "var(--accent)" : "var(--bg-elevated)"}" stroke="${i === activeStep ? "var(--gold)" : "var(--border-strong)"}" stroke-width="${i === activeStep ? "2.5" : "1.2"}" />
                <text x="${x + 44}" y="${y + 22}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="${i === activeStep ? "#ffffff" : "var(--gold)"}">Degrau ${s.n}</text>
                <text x="${x + 44}" y="${y + 39}" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" font-weight="600" fill="${i === activeStep ? "#f5f7fa" : "var(--text-secondary)"}">${s.tag}</text>
              </g>
            `;
          }).join("")}
        </svg>
      </div>

      <div class="diagram-panel" data-role="step-panel"></div>

      <div style="margin-top: 1.15rem; padding-top: 1rem; border-top: 1px solid var(--border);">
        <div class="diagram-eyebrow" style="margin-bottom: 0.5rem;">Comparador dos 7 Oradores do Banquete</div>
        <div class="chip-bar" data-role="speech-bar">
          ${SPEECHES.map((sp, i) => `<button type="button" class="chip-btn${i === activeSpeech ? " active" : ""}" data-speech="${i}">${i + 1}. ${sp.who}</button>`).join("")}
        </div>
        <div class="diagram-panel" data-role="speech-panel" style="margin-top:0;"></div>
      </div>
    </div>
  `;

  function paintStep() {
    const s = STEPS[activeStep];
    el.querySelectorAll(".eros-step").forEach((g, i) => {
      const rect = g.querySelector("rect");
      const texts = g.querySelectorAll("text");
      const isAct = i === activeStep;
      rect.setAttribute("fill", isAct ? "var(--accent)" : "var(--bg-elevated)");
      rect.setAttribute("stroke", isAct ? "var(--gold)" : "var(--border-strong)");
      rect.setAttribute("stroke-width", isAct ? "2.5" : "1.2");
      texts[0].setAttribute("fill", isAct ? "#ffffff" : "var(--gold)");
      texts[1].setAttribute("fill", isAct ? "#f5f7fa" : "var(--text-secondary)");
    });
    el.querySelector('[data-role="step-panel"]').innerHTML = `
      <h4>Degrau ${s.n}: ${s.title} <span style="font-family:var(--font-mono); font-size:0.72rem; color:var(--gold);">(${s.tag})</span></h4>
      <p>${s.desc}</p>
    `;
  }

  function paintSpeech() {
    const sp = SPEECHES[activeSpeech];
    el.querySelector('[data-role="speech-panel"]').innerHTML = `
      <h4>${sp.who} <span style="font-family:var(--font-mono); font-size:0.72rem; color:var(--text-muted);">· ${sp.role}</span></h4>
      <p>${sp.thesis}</p>
    `;
    el.querySelectorAll("[data-speech]").forEach((b, i) => b.classList.toggle("active", i === activeSpeech));
  }

  el.querySelectorAll(".eros-step").forEach((g) => {
    const select = () => {
      activeStep = Number(g.dataset.step);
      paintStep();
    };
    g.addEventListener("click", select);
    g.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        select();
      }
    });
  });

  el.querySelector('[data-role="speech-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-speech]");
    if (!btn) return;
    activeSpeech = Number(btn.dataset.speech);
    paintSpeech();
  });

  paintStep();
  paintSpeech();
}

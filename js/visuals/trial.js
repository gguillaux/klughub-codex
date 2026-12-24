// Diagrama Interativo 1: O Julgamento de Sócrates (399 a.C.) & Simulador do Elenchus

let instanceCounter = 0;

const PHASES = [
  {
    id: "acusacao",
    label: "1. Acusações",
    title: "As duas camadas de acusação",
    text: "Meleto, Ânito e Lícon formalizam duas queixas: corromper a juventude e impiedade (não reconhecer os deuses oficiais e introduzir o daimonion). Mas Sócrates afirma temer mais os 'acusadores antigos' — décadas de boatos e a caricatura de Aristófanes em As Nuvens.",
    guilty: 0,
    acquitted: 0,
    note: "Júri sorteado com ~500 cidadãos atenienses na Helieia."
  },
  {
    id: "veredicto",
    label: "2. Votação de Culpa",
    title: "Culpado por margem estreita (~280 × 220)",
    text: "Após o primeiro discurso e o interrogatório de Meleto, cerca de 280 juízes votam pela culpa e 220 pela absolvição. Sócrates comenta com ironia que bastariam 30 votos para mudar o resultado — prova de que quase metade do júri se convenceu.",
    guilty: 280,
    acquitted: 220,
    note: "Margem de apenas 30 votos para reverter o veredicto."
  },
  {
    id: "pena",
    label: "3. Votação da Pena",
    title: "Sentença de morte por margem maior (~360 × 140)",
    text: "Ao ser convidado a propor uma contrapena, Sócrates provoca o tribunal sugerindo ser sustentado no Pritaneu como benfeitor público; só depois propõe 30 minas com fiança dos amigos. Irritados com a recusa em bajular, mais juízes votam pela morte (cicuta).",
    guilty: 360,
    acquitted: 140,
    note: "Valores aproximados reconstruídos a partir de Diógenes Laércio e da Apologia."
  }
];

const ELENCHUS_STEPS = [
  { step: "1. Tese inicial", speaker: "Meleto", text: "“Sócrates é o único homem em Atenas que corrompe os jovens; todos os outros cidadãos os tornam melhores.”" },
  { step: "2. Analogia socrática", speaker: "Sócrates", text: "“No caso dos cavalos, são muitos os que os aprimoram e só um os estraga, ou o oposto — apenas o adestrador sabe treiná-los?”" },
  { step: "3. Contradição exposta", speaker: "Elenchus", text: "A tese original entra em choque com o bom senso aceito pelo próprio interlocutor: excelência educativa exige conhecimento técnico raro, não consenso da multidão." },
  { step: "4. Aporia & exame", speaker: "Conclusão", text: "Quem acusa sem saber definir o que é educar demonstra não ter pensado seriamente no problema. A falsidade aparente se dissolve." }
];

export function mountTrialDiagram(el) {
  const uid = `trial-${++instanceCounter}`;
  let activePhase = 1;
  let elenchusStep = 0;

  el.innerHTML = `
    <div class="diagram-card" data-uid="${uid}">
      <div class="diagram-header">
        <div>
          <span class="diagram-eyebrow">Ilustração Interativa · Apologia de Sócrates</span>
          <h3 class="diagram-title">O Julgamento de 399 a.C. e o Método Elenchus</h3>
          <p class="diagram-sub">Alterne entre as fases do tribunal e avance passo a passo pelo interrogatório socrático.</p>
        </div>
      </div>

      <div class="chip-bar" data-role="phase-bar">
        ${PHASES.map((p, i) => `<button type="button" class="chip-btn${i === activePhase ? " active" : ""}" data-phase="${i}">${p.label}</button>`).join("")}
      </div>

      <div class="diagram-stage">
        <svg viewBox="0 0 640 160" role="img" aria-label="Gráfico das votações do julgamento de Sócrates">
          <rect x="0" y="0" width="640" height="160" fill="transparent" />
          <text x="20" y="34" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="var(--text)">Proporção do júri (~500 cidadãos)</text>
          <rect x="20" y="52" width="600" height="44" rx="10" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.5" />
          <rect data-role="bar-guilty" x="20" y="52" width="336" height="44" rx="10" fill="var(--crimson)" />
          <rect data-role="bar-acquit" x="356" y="52" width="264" height="44" rx="10" fill="var(--teal)" />
          <text data-role="txt-guilty" x="36" y="79" font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#ffffff">280 condenam</text>
          <text data-role="txt-acquit" x="604" y="79" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#ffffff">220 absolvem</text>
          <text data-role="note" x="20" y="128" font-family="Inter, sans-serif" font-size="12" fill="var(--text-muted)"></text>
          <line x1="320" y1="45" x2="320" y2="104" stroke="var(--gold)" stroke-width="2" stroke-dasharray="4 3" />
          <text x="320" y="148" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="var(--gold)">Maioria (251 votos)</text>
        </svg>
      </div>

      <div class="diagram-panel" data-role="phase-panel"></div>

      <div style="margin-top: 1.15rem; padding-top: 1rem; border-top: 1px solid var(--border);">
        <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem; margin-bottom:0.6rem;">
          <span class="diagram-eyebrow">Simulador do Elenchus (24c–25c)</span>
          <div style="display:flex; gap:0.4rem;">
            <button type="button" class="btn btn-secondary btn-sm" data-role="el-prev">← Anterior</button>
            <button type="button" class="btn btn-primary btn-sm" data-role="el-next">Próximo passo →</button>
          </div>
        </div>
        <div class="diagram-panel" data-role="el-panel" style="margin-top:0;"></div>
      </div>
    </div>
  `;

  function paintPhase() {
    const p = PHASES[activePhase];
    const gBar = el.querySelector('[data-role="bar-guilty"]');
    const aBar = el.querySelector('[data-role="bar-acquit"]');
    const gTxt = el.querySelector('[data-role="txt-guilty"]');
    const aTxt = el.querySelector('[data-role="txt-acquit"]');
    const note = el.querySelector('[data-role="note"]');
    const panel = el.querySelector('[data-role="phase-panel"]');

    if (p.guilty === 0 && p.acquitted === 0) {
      gBar.setAttribute("width", "0");
      aBar.setAttribute("x", "20");
      aBar.setAttribute("width", "0");
      gTxt.textContent = "Aguardando votação";
      gTxt.setAttribute("fill", "var(--text-muted)");
      aTxt.textContent = "";
    } else {
      const total = p.guilty + p.acquitted;
      const gW = Math.round((p.guilty / total) * 600);
      const aW = 600 - gW;
      gBar.setAttribute("width", String(gW));
      aBar.setAttribute("x", String(20 + gW));
      aBar.setAttribute("width", String(aW));
      gTxt.textContent = `${p.guilty} condenam`;
      gTxt.setAttribute("fill", "#ffffff");
      aTxt.textContent = `${p.acquitted} absolvem`;
    }
    note.textContent = p.note;
    panel.innerHTML = `<h4>${p.title}</h4><p>${p.text}</p>`;
    el.querySelectorAll("[data-phase]").forEach((b, i) => b.classList.toggle("active", i === activePhase));
  }

  function paintElenchus() {
    const s = ELENCHUS_STEPS[elenchusStep];
    el.querySelector('[data-role="el-panel"]').innerHTML = `
      <div style="font-family: var(--font-mono); font-size: 0.72rem; color: var(--gold); margin-bottom: 0.25rem;">
        ${s.step} · ${s.speaker}
      </div>
      <p style="font-family: var(--font-serif); font-size: 1.03rem; color: var(--text);">${s.text}</p>
    `;
    el.querySelector('[data-role="el-prev"]').disabled = elenchusStep === 0;
    el.querySelector('[data-role="el-next"]').disabled = elenchusStep === ELENCHUS_STEPS.length - 1;
  }

  el.querySelector('[data-role="phase-bar"]').addEventListener("click", (e) => {
    const btn = e.target.closest("[data-phase]");
    if (!btn) return;
    activePhase = Number(btn.dataset.phase);
    paintPhase();
  });
  el.querySelector('[data-role="el-prev"]').addEventListener("click", () => {
    if (elenchusStep > 0) {
      elenchusStep--;
      paintElenchus();
    }
  });
  el.querySelector('[data-role="el-next"]').addEventListener("click", () => {
    if (elenchusStep < ELENCHUS_STEPS.length - 1) {
      elenchusStep++;
      paintElenchus();
    }
  });

  paintPhase();
  paintElenchus();
}

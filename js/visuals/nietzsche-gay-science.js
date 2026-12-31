// Diagrama Interativo 52: A Gaia Ciência — Morte de Deus, Eterno Retorno & Amor Fati

let instanceCounter = 0;

export function mountNietzscheGayScienceDiagram(el) {
  const uid = `ngs-${++instanceCounter}`;
  let tab = "morte";
  let erMode = "afirmacao";

  const renderSvg = () => {
    if (tab === "morte") {
      return `
        <svg viewBox="0 0 640 215" role="img" aria-label="Da Morte de Deus às Sombras de Deus na Gaia Ciência">
          <defs>
            <radialGradient id="${uid}-sun" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stop-color="var(--gold)" stop-opacity="0.85" />
              <stop offset="100%" stop-color="var(--crimson)" stop-opacity="0.08" />
            </radialGradient>
          </defs>
          <rect x="20" y="28" width="175" height="156" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
          <circle cx="107" cy="84" r="24" fill="url(#${uid}-sun)" stroke="var(--gold)" stroke-width="1.8" stroke-dasharray="4 3" />
          <text x="107" y="88" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700" fill="var(--text)">§125</text>
          <text x="107" y="130" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Morte de Deus</text>
          <text x="107" y="148" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Perda do sol fixo</text>
          <text x="107" y="162" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">(sem "alto" nem "baixo")</text>

          <path d="M 195 106 L 230 106" stroke="var(--gold)" stroke-width="2" />
          <polygon points="228,101 236,106 228,111" fill="var(--gold)" />

          <rect x="236" y="28" width="172" height="156" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
          <rect x="280" y="56" width="84" height="52" rx="8" fill="rgba(45,106,106,0.18)" stroke="#4c9b9b" stroke-width="1.5" stroke-dasharray="5 3" />
          <text x="322" y="86" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700" fill="var(--text)">§108</text>
          <text x="322" y="130" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Sombras de Deus</text>
          <text x="322" y="148" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Moral universal, fé</text>
          <text x="322" y="162" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">na verdade &amp; progresso</text>

          <path d="M 408 106 L 443 106" stroke="var(--gold)" stroke-width="2" />
          <polygon points="441,101 449,106 441,111" fill="var(--gold)" />

          <rect x="449" y="28" width="171" height="156" rx="12" fill="var(--bg-elevated)" stroke="var(--gold)" stroke-width="1.8" />
          <path d="M 500 94 Q 534 52 568 94" fill="none" stroke="var(--crimson)" stroke-width="2.2" />
          <circle cx="534" cy="70" r="5" fill="var(--gold)" />
          <text x="534" y="106" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="var(--gold)">§343 · §382</text>
          <text x="534" y="130" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Novo Horizonte</text>
          <text x="534" y="148" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Criar valores próprios</text>
          <text x="534" y="162" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">no mar aberto</text>
        </svg>
      `;
    }

    if (tab === "retorno") {
      const isAfirm = erMode === "afirmacao";
      const accent = isAfirm ? "var(--gold)" : "var(--crimson)";
      return `
        <svg viewBox="0 0 640 215" role="img" aria-label="Eterno Retorno: O Maior Peso (§341)">
          <circle cx="195" cy="108" r="68" fill="none" stroke="${accent}" stroke-width="3" stroke-dasharray="10 6" />
          <circle cx="195" cy="108" r="44" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.5" />
          <text x="195" y="102" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="${accent}">§341</text>
          <text x="195" y="119" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="var(--text)">O mesmo ciclo</text>
          <polygon points="195,35 204,45 186,45" fill="${accent}" />
          <text x="195" y="25" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">alegria + dor + acaso</text>

          <rect x="305" y="42" width="305" height="132" rx="12" fill="var(--bg-elevated)" stroke="${accent}" stroke-width="1.8" />
          <text x="325" y="72" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="${accent}">${isAfirm ? "RESPOSTA AFIRMATIVA · GRANDE SIM" : "RESPOSTA REATIVA · RESSENTIMENTO"}</text>
          <text x="325" y="98" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">${isAfirm ? "“Você é um deus e nunca ouvi nada mais divino!”" : "“Prostrar-se ao chão e amaldiçoar o demônio”"}</text>
          <text x="325" y="124" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">${isAfirm ? "Teste existencial: viver cada instante de modo" : "Sintoma niilista: desejar outro mundo além"}</text>
          <text x="325" y="140" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">${isAfirm ? "tão pleno que você desejaria repeti-lo eternamente." : "deste, incapaz de suportar a finitude real."}</text>
        </svg>
      `;
    }

    return `
      <svg viewBox="0 0 640 215" role="img" aria-label="Amor Fati e a Grande Saúde">
        <rect x="28" y="34" width="180" height="148" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
        <text x="118" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="#4c9b9b">§276 · AMOR FATI</text>
        <text x="118" y="94" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">Amar o Necessário</text>
        <text x="118" y="118" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Não apenas suportar o</text>
        <text x="118" y="133" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">destino, mas torná-lo belo</text>
        <text x="118" y="156" text-anchor="middle" font-family="Inter, sans-serif" font-size="9" fill="var(--gold)">“dizer apenas Sim!”</text>

        <path d="M 208 108 L 240 108" stroke="var(--gold)" stroke-width="2" />
        <polygon points="238,103 246,108 238,113" fill="var(--gold)" />

        <rect x="246" y="34" width="160" height="148" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
        <text x="326" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--gold)">§290 · ESTILO</text>
        <text x="326" y="94" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">Dar Estilo ao Caráter</text>
        <text x="326" y="118" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Arte de compor forças e</text>
        <text x="326" y="133" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">fraquezas sob uma lei</text>
        <text x="326" y="156" text-anchor="middle" font-family="Inter, sans-serif" font-size="9" fill="var(--text-muted)">estética própria</text>

        <path d="M 406 108 L 438 108" stroke="var(--gold)" stroke-width="2" />
        <polygon points="436,103 444,108 436,113" fill="var(--gold)" />

        <rect x="444" y="34" width="168" height="148" rx="12" fill="var(--bg-elevated)" stroke="#4c9b9b" stroke-width="1.8" />
        <text x="528" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="#4c9b9b">§382 · SAÚDE</text>
        <text x="528" y="94" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">A Grande Saúde</text>
        <text x="528" y="118" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Saúde que se perde e</text>
        <text x="528" y="133" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">reconquista no risco de</text>
        <text x="528" y="156" text-anchor="middle" font-family="Inter, sans-serif" font-size="9" fill="var(--gold)">novos mares abertos</text>
      </svg>
    `;
  };

  function paint() {
    el.innerHTML = `
      <div class="diagram-card" data-uid="${uid}">
        <div class="diagram-header">
          <div>
            <span class="diagram-eyebrow">A Gaia Ciência · Nietzsche (1882/1887)</span>
            <h3 class="diagram-title">Morte de Deus, Eterno Retorno &amp; Amor Fati</h3>
            <p class="diagram-sub">Alterne entre os três núcleos do livro que prepara diretamente <em>Assim Falou Zaratustra</em>.</p>
          </div>
          <div class="diagram-tabs" role="tablist">
            <button type="button" class="btn btn-sm ${tab === "morte" ? "btn-primary" : "btn-secondary"}" data-tab="morte">§125 Morte de Deus</button>
            <button type="button" class="btn btn-sm ${tab === "retorno" ? "btn-primary" : "btn-secondary"}" data-tab="retorno">§341 Eterno Retorno</button>
            <button type="button" class="btn btn-sm ${tab === "amor" ? "btn-primary" : "btn-secondary"}" data-tab="amor">§276 Amor Fati</button>
          </div>
        </div>
        <div class="diagram-stage">${renderSvg()}</div>
        <div class="diagram-panel">
          ${
            tab === "morte"
              ? `<p style="margin:0;"><strong>§125 → §108:</strong> a morte de Deus não é apenas ateísmo — é a queda do fundamento metafísico da verdade e da moral ocidental. A tarefa filosófica começa ao dissipar as suas <em>sombras</em> (§108).</p>`
              : tab === "retorno"
                ? `<div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem;">
                     <p style="margin:0;"><strong>Teste existencial (§341):</strong> você desejaria esta exata vida de novo, infinitas vezes?</p>
                     <div style="display:flex; gap:0.4rem;">
                       <button type="button" class="btn btn-sm ${erMode === "afirmacao" ? "btn-primary" : "btn-secondary"}" data-er="afirmacao">Afirmação</button>
                       <button type="button" class="btn btn-sm ${erMode === "ressentimento" ? "btn-primary" : "btn-secondary"}" data-er="ressentimento">Ressentimento</button>
                     </div>
                   </div>`
                : `<p style="margin:0;"><strong>Ética da convalescença:</strong> <em>amor fati</em> (§276), dar estilo ao próprio caráter (§290) e conquistar <em>a grande saúde</em> (§382) formam o núcleo afirmativo da edição de 1887.</p>`
          }
        </div>
      </div>
    `;

    el.querySelectorAll("[data-tab]").forEach((btn) =>
      btn.addEventListener("click", () => {
        tab = btn.dataset.tab;
        paint();
      }),
    );
    el.querySelectorAll("[data-er]").forEach((btn) =>
      btn.addEventListener("click", () => {
        erMode = btn.dataset.er;
        paint();
      }),
    );
  }

  paint();
}

// Diagrama Interativo 54: Sexto Empírico — Ceticismo Pirrônico & Tropos de Agripa

let instanceCounter = 0;

const AGRIPPA_MODES = [
  { key: "diaphonia", title: "1. Divergência", gr: "διαφωνία", desc: "Há desacordo insolúvel entre o vulgo e os filósofos — e entre os próprios filósofos — sobre a mesma questão." },
  { key: "regress", title: "2. Regresso ao Infinito", gr: "εἰς ἄπειρον", desc: "O argumento usado para garantir uma tese exige outro argumento de apoio, e este outro, indefinidamente." },
  { key: "relativity", title: "3. Relatividade", gr: "πρός τι", desc: "O objeto sempre aparece em relação ao sujeito que julga e ao contexto — nunca 'em si mesmo'." },
  { key: "hypothesis", title: "4. Hipótese", gr: "ὑπόθεσις", desc: "Para interromper o regresso, o dogmático assume um princípio sem prova — mas o oposto pode ser assumido com igual direito." },
  { key: "circular", title: "5. Circularidade", gr: "διάλληλος", desc: "A prova depende da própria tese que pretendia demonstrar, girando em círculo fechado." },
];

export function mountSextusPyrrhonismDiagram(el) {
  const uid = `sx-${++instanceCounter}`;
  let tab = "ciclo";
  let activeMode = 0;

  function renderSvg() {
    if (tab === "ciclo") {
      return `
        <svg viewBox="0 0 640 205" role="img" aria-label="Ciclo pirrônico: Isostheneia, Epoché e Ataraxia">
          <rect x="24" y="48" width="166" height="108" rx="12" fill="var(--bg-elevated)" stroke="#7a8c60" stroke-width="1.8" />
          <text x="107" y="78" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="#8ea36f">ISOSTHENEIA</text>
          <text x="107" y="102" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Equipolência</text>
          <text x="107" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Igual peso persuasivo</text>
          <text x="107" y="136" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">entre tese e antítese</text>

          <path d="M 192 102 L 234 102" stroke="var(--gold)" stroke-width="2" />
          <polygon points="232,97 240,102 232,107" fill="var(--gold)" />

          <rect x="240" y="48" width="160" height="108" rx="12" fill="var(--bg-elevated)" stroke="var(--gold)" stroke-width="2" />
          <text x="320" y="78" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--gold)">EPOCHÉ</text>
          <text x="320" y="102" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Suspensão do Juízo</text>
          <text x="320" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Não afirmar nem negar</text>
          <text x="320" y="136" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">o que permanece oculto</text>

          <path d="M 402 102 L 444 102" stroke="var(--gold)" stroke-width="2" />
          <polygon points="442,97 450,102 442,107" fill="var(--gold)" />

          <rect x="450" y="48" width="166" height="108" rx="12" fill="var(--bg-elevated)" stroke="#7a8c60" stroke-width="1.8" />
          <text x="533" y="78" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="#8ea36f">ATARAXIA</text>
          <text x="533" y="102" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Imperturbabilidade</text>
          <text x="533" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Serenidade que segue</text>
          <text x="533" y="136" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">como sombra ao corpo</text>
        </svg>
      `;
    }

    if (tab === "agripa") {
      return `
        <svg viewBox="0 0 640 190" role="img" aria-label="Os 5 Tropos de Agripa">
          ${AGRIPPA_MODES.map((m, i) => {
            const x = 18 + i * 124;
            const isAct = i === activeMode;
            return `
              <g class="sx-node" data-idx="${i}" role="button" tabindex="0" aria-label="${m.title}" style="cursor:pointer;">
                <rect x="${x}" y="42" width="112" height="106" rx="11" fill="${isAct ? "rgba(94,107,76,0.28)" : "var(--bg-elevated)"}" stroke="${isAct ? "var(--gold)" : "var(--border-strong)"}" stroke-width="${isAct ? 2.2 : 1.4}" />
                <text x="${x + 56}" y="74" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="${isAct ? "var(--gold)" : "#8ea36f"}">${m.gr}</text>
                <text x="${x + 56}" y="103" text-anchor="middle" font-family="Inter, sans-serif" font-size="10.2" font-weight="700" fill="var(--text)">${m.title}</text>
                <text x="${x + 56}" y="125" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.6" fill="var(--text-muted)">PH I.164–177</text>
              </g>
            `;
          }).join("")}
          <text x="320" y="24" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text-muted)">Clique em cada tropo para explorar a armadilha lógica contra o dogmatismo</text>
        </svg>
      `;
    }

    return `
      <svg viewBox="0 0 640 205" role="img" aria-label="As três atitudes filosóficas segundo Sexto Empírico (PH I.1–4)">
        <rect x="24" y="34" width="180" height="138" rx="12" fill="var(--bg-elevated)" stroke="var(--crimson)" stroke-width="1.6" />
        <text x="114" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--crimson)">DOGMÁTICO</text>
        <text x="114" y="96" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">“Encontrei a verdade”</text>
        <text x="114" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Aristóteles · Epicuro</text>
        <text x="114" y="137" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Estoicos · Dogma positivo</text>

        <rect x="230" y="34" width="180" height="138" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
        <text x="320" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--text-muted)">ACADÊMICO</text>
        <text x="320" y="96" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">“É impossível saber”</text>
        <text x="320" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Clitômaco · Carnéades</text>
        <text x="320" y="137" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Dogma negativo</text>

        <rect x="436" y="34" width="180" height="138" rx="12" fill="rgba(94,107,76,0.2)" stroke="var(--gold)" stroke-width="2" />
        <text x="526" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--gold)">PIRRÔNICO</text>
        <text x="526" y="96" text-anchor="middle" font-family="Inter, sans-serif" font-size="11.5" font-weight="700" fill="var(--text)">“Continuo investigando”</text>
        <text x="526" y="122" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Pirro · Sexto Empírico</text>
        <text x="526" y="137" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">Sképsis aberta &amp; serenidade</text>
      </svg>
    `;
  }

  function paint() {
    const m = AGRIPPA_MODES[activeMode];
    el.innerHTML = `
      <div class="diagram-card" data-uid="${uid}">
        <div class="diagram-header">
          <div>
            <span class="diagram-eyebrow">Hipotiposes Pirrônicas · Sexto Empírico (c. II d.C.)</span>
            <h3 class="diagram-title">Equipolência, Epoché &amp; os Cinco Tropos de Agripa</h3>
            <p class="diagram-sub">A arquitetura terapêutica do ceticismo antigo — da dúvida à imperturbabilidade.</p>
          </div>
          <div class="diagram-tabs" role="tablist">
            <button type="button" class="btn btn-sm ${tab === "ciclo" ? "btn-primary" : "btn-secondary"}" data-tab="ciclo">Ciclo Cético</button>
            <button type="button" class="btn btn-sm ${tab === "agripa" ? "btn-primary" : "btn-secondary"}" data-tab="agripa">5 Tropos</button>
            <button type="button" class="btn btn-sm ${tab === "escolas" ? "btn-primary" : "btn-secondary"}" data-tab="escolas">3 Escolas</button>
          </div>
        </div>
        <div class="diagram-stage">${renderSvg()}</div>
        <div class="diagram-panel">
          ${
            tab === "ciclo"
              ? `<p style="margin:0;"><strong>Terapia do juízo (PH I.8–29):</strong> o cético não nega as aparências do cotidiano — ele apenas suspende a afirmação dogmática sobre essências ocultas, colhendo a <em>ataraxia</em> como efeito colateral.</p>`
              : tab === "agripa"
                ? `<h4 style="margin:0 0 0.25rem;">${m.title} <span style="font-weight:400; color:var(--gold);">(${m.gr})</span></h4><p style="margin:0;">${m.desc}</p>`
                : `<p style="margin:0;"><strong>Abertura do Livro I (PH I.1–4):</strong> apenas o pirrônico evita tanto a afirmação precipitada quanto a negação definitiva, mantendo viva a própria investigação (<em>sképsis</em>).</p>`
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
    el.querySelectorAll(".sx-node").forEach((node) => {
      const select = () => {
        activeMode = Number(node.dataset.idx);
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
  }

  paint();
}

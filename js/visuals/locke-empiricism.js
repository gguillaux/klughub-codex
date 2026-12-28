// Diagrama Interativo: Tábula Rasa & Governo Limitado — John Locke

function renderSvg(mode) {
  if (mode === "mind") {
    return `
      <svg viewBox="0 0 640 210" role="img" aria-label="Fluxo da Tábula Rasa às ideias complexas em Locke" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
        <defs>
          <marker id="locke-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#2e6b8a" />
          </marker>
        </defs>
        <rect x="26" y="68" width="120" height="74" rx="10" fill="var(--bg-elevated)" stroke="#2e6b8a" stroke-width="1.8" />
        <text x="86" y="96" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="#2e6b8a">ORIGEM</text>
        <text x="86" y="114" text-anchor="middle" font-family="var(--font-sans)" font-size="11.5" font-weight="700" fill="var(--text)">Tábula Rasa</text>
        <text x="86" y="129" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Folha em branco</text>

        <rect x="182" y="34" width="136" height="62" rx="9" fill="var(--bg-elevated)" stroke="#2e6b8a" stroke-width="1.6" />
        <text x="250" y="60" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#2e6b8a">Sensação (externa)</text>
        <text x="250" y="77" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">Cor, solidez, som, figura</text>

        <rect x="182" y="114" width="136" height="62" rx="9" fill="var(--bg-elevated)" stroke="#28645d" stroke-width="1.6" />
        <text x="250" y="140" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#28645d">Reflexão (interna)</text>
        <text x="250" y="157" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">Pensar, duvidar, querer</text>

        <rect x="354" y="68" width="118" height="74" rx="10" fill="var(--bg-elevated)" stroke="#9a6d28" stroke-width="1.6" />
        <text x="413" y="96" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#9a6d28">Ideias Simples</text>
        <text x="413" y="114" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Primárias (objeto)</text>
        <text x="413" y="128" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="var(--text-secondary)">Secundárias (sujeito)</text>

        <rect x="504" y="68" width="112" height="74" rx="10" fill="#2e6b8a" />
        <text x="560" y="98" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#fff">Ideias</text>
        <text x="560" y="114" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#fff">Complexas</text>
        <text x="560" y="130" text-anchor="middle" font-family="var(--font-sans)" font-size="9" fill="#e6f0f5">Modos · Substâncias</text>

        <line x1="146" y1="90" x2="180" y2="66" stroke="#2e6b8a" stroke-width="1.6" marker-end="url(#locke-arr)" />
        <line x1="146" y1="120" x2="180" y2="144" stroke="#2e6b8a" stroke-width="1.6" marker-end="url(#locke-arr)" />
        <line x1="318" y1="66" x2="352" y2="94" stroke="#2e6b8a" stroke-width="1.6" marker-end="url(#locke-arr)" />
        <line x1="318" y1="144" x2="352" y2="116" stroke="#2e6b8a" stroke-width="1.6" marker-end="url(#locke-arr)" />
        <line x1="472" y1="105" x2="502" y2="105" stroke="#2e6b8a" stroke-width="1.8" marker-end="url(#locke-arr)" />
      </svg>
    `;
  }
  return `
    <svg viewBox="0 0 640 200" role="img" aria-label="Direitos naturais e separação de poderes em Locke" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <rect x="30" y="28" width="580" height="44" rx="8" fill="var(--bg-elevated)" stroke="#2e6b8a" stroke-width="1.6" />
      <text x="320" y="55" text-anchor="middle" font-family="var(--font-sans)" font-size="11.5" font-weight="700" fill="#2e6b8a">Direitos Naturais (anteriores ao Estado):  VIDA  ·  LIBERDADE  ·  PROPRIEDADE</text>

      <line x1="320" y1="72" x2="320" y2="96" stroke="var(--text-muted)" stroke-width="1.6" />
      <rect x="44" y="96" width="166" height="58" rx="9" fill="var(--bg-elevated)" stroke="#2e6b8a" stroke-width="1.6" />
      <text x="127" y="122" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#2e6b8a">Legislativo</text>
      <text x="127" y="139" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">Leis por consentimento</text>

      <rect x="237" y="96" width="166" height="58" rx="9" fill="var(--bg-elevated)" stroke="#28645d" stroke-width="1.6" />
      <text x="320" y="122" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#28645d">Executivo</text>
      <text x="320" y="139" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">Aplicação das leis</text>

      <rect x="430" y="96" width="166" height="58" rx="9" fill="var(--bg-elevated)" stroke="#9a6d28" stroke-width="1.6" />
      <text x="513" y="122" text-anchor="middle" font-family="var(--font-sans)" font-size="11" font-weight="700" fill="#9a6d28">Federativo</text>
      <text x="513" y="139" text-anchor="middle" font-family="var(--font-sans)" font-size="9.2" fill="var(--text-secondary)">Paz, guerra e tratados</text>

      <text x="320" y="182" text-anchor="middle" font-family="var(--font-mono)" font-size="10" fill="var(--text-secondary)">Abuso de poder → Direito de Resistência  ·  Consciência → Tolerância Religiosa (1689)</text>
    </svg>
  `;
}

export function mountLockeEmpiricismDiagram(container) {
  let mode = "mind";

  function render() {
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">John Locke · 1689</span>
            <h3>${mode === "mind" ? "Da Tábula Rasa às Ideias Complexas" : "Direitos Naturais & Separação de Poderes"}</h3>
          </div>
          <div class="segmented" role="group" aria-label="Modo do diagrama de Locke">
            <button type="button" data-mode="mind" aria-pressed="${mode === "mind"}">Tábula Rasa</button>
            <button type="button" data-mode="state" aria-pressed="${mode === "state"}">Governo Limitado</button>
          </div>
        </div>
        <div class="diagram-body">
          ${renderSvg(mode)}
          ${
            mode === "mind"
              ? `
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(210px, 1fr)); gap:0.65rem;">
                  <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
                    <strong style="display:block; color:var(--text); font-size:0.86rem; margin-bottom:0.2rem;">Qualidades Primárias (no objeto)</strong>
                    <span style="font-size:0.8rem; color:var(--text-secondary);">Solidez, extensão, figura, número e movimento — inseparáveis dos corpos reais.</span>
                  </div>
                  <div style="padding:0.8rem 0.95rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-elevated);">
                    <strong style="display:block; color:var(--text); font-size:0.86rem; margin-bottom:0.2rem;">Qualidades Secundárias (na percepção)</strong>
                    <span style="font-size:0.8rem; color:var(--text-secondary);">Cor, sabor, som, calor e odor — poderes dos corpos de produzir sensações em nós.</span>
                  </div>
                </div>
              `
              : `
                <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); background:var(--bg-subtle); font-size:0.84rem; color:var(--text-secondary); line-height:1.55;">
                  <strong style="color:var(--text);">Freios ao poder:</strong> Poder <strong>Legislativo</strong> (supremo, por consentimento) separado do <strong>Executivo</strong> e do <strong>Federativo</strong>. Se o governo trai a confiança pública, o povo conserva o <strong>direito de resistência</strong>.
                  Na <em>Carta acerca da Tolerância</em>, a consciência religiosa também fica fora do alcance da coerção estatal.
                </div>
              `
          }
        </div>
      </div>
    `;

    container.querySelectorAll("[data-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.dataset.mode;
        render();
      });
    });
  }

  render();
}

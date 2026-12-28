// Diagrama Interativo: O Livro da Natureza & os Dois Sistemas do Mundo — Galileu Galilei

import { escapeHtml } from "../markdown.js";

const VIEWS = {
  copernico: {
    title: "Sistema Copernicano + Telescópio (1610–1632)",
    color: "#2a5c8a",
    points: [
      "As montanhas e crateras da Lua mostram que o céu não é feito de uma substância perfeita e imutável.",
      "Os 4 Planetas Mediceus (luas de Júpiter) provam que nem todos os astros giram em torno da Terra.",
      "A Via Láctea é uma multidão de estrelas invisíveis a olho nu, ampliando radicalmente o cosmos.",
      "O experimento do navio (Giornata seconda) ilustra a relatividade do movimento: não sentimos a rotação da Terra.",
    ],
  },
  ptolomeu: {
    title: "Cosmologia Aristotélico-Ptolemaica (Tradição)",
    color: "#7a5c2e",
    points: [
      "Terra imóvel no centro do universo; Sol, Lua e planetas giram em esferas cristalinas ao seu redor.",
      "Separação rígida entre mundo sublunar (corruptível) e supralunar (eterno, perfeito e circular).",
      "Argumento de autoridade: apelo frequente aos textos de Aristóteles acima da observação direta.",
      "Crítica de Galileu (O Ensaiador, 1623): “O livro da natureza está escrito em língua matemática.”",
    ],
  },
  metodo: {
    title: "O Ciclo do Método Experimental Galileano",
    color: "#28645d",
    points: [
      "1. Sensatas experiências: observação precisa e controlada (telescópio, planos inclinados, pêndulo).",
      "2. Hipótese matemática: abstração de grandezas mensuráveis (tempo, espaço, figura, aceleração).",
      "3. Demonstração necessária: dedução rigorosa de consequências geométricas verificáveis.",
      "4. Teste empírico: refuta ou confirma a hipótese sem recorrer ao argumento de autoridade.",
    ],
  },
};

function renderSvg(tab) {
  if (tab === "copernico") {
    return `
      <svg viewBox="0 0 640 230" role="img" aria-label="Modelo heliocêntrico de Copérnico com luas de Júpiter" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
        <text x="20" y="24" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">HELIOCENTRISMO · OBSERVAÇÃO TELESCÓPICA (1610–1632)</text>
        <circle cx="240" cy="122" r="22" fill="#d99b26" opacity="0.92" />
        <text x="240" y="126" text-anchor="middle" font-family="var(--font-sans)" font-size="10" font-weight="700" fill="#1e2430">Sol</text>
        <ellipse cx="240" cy="122" rx="68" ry="44" fill="none" stroke="#2a5c8a" stroke-width="1.3" stroke-dasharray="4 3" opacity="0.7" />
        <ellipse cx="240" cy="122" rx="112" ry="70" fill="none" stroke="#2a5c8a" stroke-width="1.5" opacity="0.85" />
        <ellipse cx="240" cy="122" rx="176" ry="88" fill="none" stroke="#28645d" stroke-width="1.3" stroke-dasharray="5 3" opacity="0.7" />
        <circle cx="195" cy="86" r="5" fill="#9a6d28" />
        <text x="172" y="79" font-family="var(--font-sans)" font-size="10" fill="var(--text-secondary)">Vênus</text>
        <circle cx="338" cy="89" r="7" fill="#2a5c8a" />
        <circle cx="352" cy="81" r="2.6" fill="var(--text-muted)" />
        <text x="357" y="95" font-family="var(--font-sans)" font-size="10" font-weight="600" fill="#2a5c8a">Terra + Lua</text>
        <!-- Júpiter + 4 Planetas Mediceus -->
        <g transform="translate(490, 122)">
          <rect x="-86" y="-76" width="172" height="152" rx="10" fill="var(--bg-elevated)" stroke="var(--border)" />
          <text x="0" y="-56" text-anchor="middle" font-family="var(--font-mono)" font-size="10" fill="#2a5c8a">SIDEREUS NUNCIUS</text>
          <text x="0" y="-42" text-anchor="middle" font-family="var(--font-sans)" font-size="10" fill="var(--text-muted)">4 Luas de Júpiter (1610)</text>
          <ellipse cx="0" cy="10" rx="64" ry="18" fill="none" stroke="var(--border-strong)" stroke-dasharray="3 2" />
          <ellipse cx="0" cy="10" rx="44" ry="12" fill="none" stroke="var(--border-strong)" stroke-dasharray="3 2" />
          <circle cx="0" cy="10" r="14" fill="#9a6d28" opacity="0.88" />
          <text x="0" y="14" text-anchor="middle" font-family="var(--font-sans)" font-size="8.5" font-weight="700" fill="#fff">Júp.</text>
          <circle cx="-60" cy="10" r="3.4" fill="#2a5c8a" />
          <circle cx="-38" cy="17" r="3.1" fill="#2a5c8a" />
          <circle cx="42" cy="5" r="3.6" fill="#2a5c8a" />
          <circle cx="62" cy="14" r="3" fill="#2a5c8a" />
          <text x="0" y="54" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="var(--text-secondary)">Nem tudo orbita a Terra</text>
        </g>
        <circle cx="64" cy="122" r="8" fill="#9a6d28" />
        <text x="64" y="144" text-anchor="middle" font-family="var(--font-sans)" font-size="9.5" fill="var(--text-secondary)">Júpiter</text>
      </svg>
    `;
  }
  if (tab === "ptolomeu") {
    return `
      <svg viewBox="0 0 640 230" role="img" aria-label="Cosmologia geocêntrica de Ptolomeu com epiciclos" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
        <text x="20" y="24" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">GEOCENTRISMO · ESFERAS CRISTALINAS &amp; EPICICLOS</text>
        <circle cx="240" cy="122" r="88" fill="none" stroke="#7a5c2e" stroke-width="1.2" opacity="0.5" />
        <circle cx="240" cy="122" r="68" fill="none" stroke="#7a5c2e" stroke-width="1.3" stroke-dasharray="4 3" opacity="0.7" />
        <circle cx="240" cy="122" r="46" fill="none" stroke="#7a5c2e" stroke-width="1.2" opacity="0.65" />
        <circle cx="240" cy="122" r="15" fill="#28645d" />
        <text x="240" y="126" text-anchor="middle" font-family="var(--font-sans)" font-size="8.5" font-weight="700" fill="#fff">Terra</text>
        <!-- Epiciclo -->
        <circle cx="308" cy="122" r="20" fill="none" stroke="#9e3b2e" stroke-width="1.4" stroke-dasharray="3 2" />
        <circle cx="322" cy="108" r="5" fill="#9e3b2e" />
        <text x="334" y="106" font-family="var(--font-sans)" font-size="10" font-weight="600" fill="#9e3b2e">Epiciclo planetário</text>
        <circle cx="240" cy="54" r="6.5" fill="#d99b26" />
        <text x="253" y="57" font-family="var(--font-sans)" font-size="10" fill="var(--text-secondary)">Sol móvel</text>
        <g transform="translate(415, 58)">
          <rect x="0" y="0" width="200" height="128" rx="10" fill="var(--bg-elevated)" stroke="var(--border)" />
          <text x="16" y="26" font-family="var(--font-mono)" font-size="10" fill="#7a5c2e">DUAS FÍSICAS RÍGIDAS</text>
          <text x="16" y="50" font-family="var(--font-sans)" font-size="11" font-weight="600" fill="var(--text)">• Sublunar</text>
          <text x="24" y="67" font-family="var(--font-sans)" font-size="10" fill="var(--text-secondary)">Corruptível, movimento reto</text>
          <text x="16" y="92" font-family="var(--font-sans)" font-size="11" font-weight="600" fill="var(--text)">• Supralunar</text>
          <text x="24" y="109" font-family="var(--font-sans)" font-size="10" fill="var(--text-secondary)">Eterno, circular e perfeito</text>
        </g>
      </svg>
    `;
  }
  return `
    <svg viewBox="0 0 640 230" role="img" aria-label="Ciclo do método experimental galileano" style="width:100%;height:auto;display:block;border-radius:var(--radius-sm);background:var(--bg-subtle);border:1px solid var(--border);margin-bottom:0.9rem;">
      <text x="20" y="24" font-family="var(--font-mono)" font-size="11" fill="var(--text-muted)">IL SAGGIATORE (1623) · CICLO MATEMÁTICO-EXPERIMENTAL</text>
      <defs>
        <marker id="gal-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#28645d" />
        </marker>
      </defs>
      <g font-family="var(--font-sans)">
        <rect x="34" y="62" width="130" height="72" rx="10" fill="var(--bg-elevated)" stroke="#2a5c8a" stroke-width="1.8" />
        <text x="99" y="88" text-anchor="middle" font-size="10" font-family="var(--font-mono)" fill="#2a5c8a">PASSO 1</text>
        <text x="99" y="107" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">Observação</text>
        <text x="99" y="122" text-anchor="middle" font-size="9.5" fill="var(--text-secondary)">Sensatas experiências</text>

        <rect x="190" y="62" width="130" height="72" rx="10" fill="var(--bg-elevated)" stroke="#28645d" stroke-width="1.8" />
        <text x="255" y="88" text-anchor="middle" font-size="10" font-family="var(--font-mono)" fill="#28645d">PASSO 2</text>
        <text x="255" y="107" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">Matemática</text>
        <text x="255" y="122" text-anchor="middle" font-size="9.5" fill="var(--text-secondary)">Figura, número, tempo</text>

        <rect x="346" y="62" width="130" height="72" rx="10" fill="var(--bg-elevated)" stroke="#9a6d28" stroke-width="1.8" />
        <text x="411" y="88" text-anchor="middle" font-size="10" font-family="var(--font-mono)" fill="#9a6d28">PASSO 3</text>
        <text x="411" y="107" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">Dedução</text>
        <text x="411" y="122" text-anchor="middle" font-size="9.5" fill="var(--text-secondary)">Previsão verificável</text>

        <rect x="502" y="62" width="108" height="72" rx="10" fill="var(--bg-elevated)" stroke="#2a5c8a" stroke-width="1.8" />
        <text x="556" y="88" text-anchor="middle" font-size="10" font-family="var(--font-mono)" fill="#2a5c8a">PASSO 4</text>
        <text x="556" y="107" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text)">Experimento</text>
        <text x="556" y="122" text-anchor="middle" font-size="9.5" fill="var(--text-secondary)">Prova replicável</text>

        <line x1="164" y1="98" x2="188" y2="98" stroke="#28645d" stroke-width="1.8" marker-end="url(#gal-arrow)" />
        <line x1="320" y1="98" x2="344" y2="98" stroke="#28645d" stroke-width="1.8" marker-end="url(#gal-arrow)" />
        <line x1="476" y1="98" x2="500" y2="98" stroke="#28645d" stroke-width="1.8" marker-end="url(#gal-arrow)" />
        <path d="M 556 134 L 556 176 L 99 176 L 99 138" fill="none" stroke="#28645d" stroke-width="1.5" stroke-dasharray="5 3" marker-end="url(#gal-arrow)" />
        <text x="328" y="196" text-anchor="middle" font-size="10.5" fill="var(--text-secondary)">Revisão contínua da hipótese — sem apelo ao argumento de autoridade (ipse dixit)</text>
      </g>
    </svg>
  `;
}

export function mountGalileoMethodDiagram(container) {
  let tab = "copernico";

  function render() {
    const v = VIEWS[tab];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div class="diagram-title-wrap">
            <span class="badge-eyebrow">Galileu Galilei · 1610 / 1623 / 1632</span>
            <h3>O Livro da Natureza &amp; os Dois Sistemas do Mundo</h3>
          </div>
          <div class="segmented" role="group" aria-label="Comparador de Galileu">
            <button type="button" data-tab="copernico" aria-pressed="${tab === "copernico"}">Copérnico</button>
            <button type="button" data-tab="ptolomeu" aria-pressed="${tab === "ptolomeu"}">Ptolomeu</button>
            <button type="button" data-tab="metodo" aria-pressed="${tab === "metodo"}">Método</button>
          </div>
        </div>
        <div class="diagram-body">
          ${renderSvg(tab)}
          <div style="padding:1rem 1.2rem; border-radius:var(--radius-sm); background:color-mix(in srgb, ${v.color} 10%, var(--bg-subtle)); border-left:3px solid ${v.color};">
            <h4 style="margin:0 0 0.55rem; font-family:var(--font-serif); font-size:1.1rem; color:${v.color};">${escapeHtml(v.title)}</h4>
            <ul style="margin:0; padding-left:1.2rem; display:flex; flex-direction:column; gap:0.4rem; font-size:0.87rem; color:var(--text-secondary); line-height:1.52;">
              ${v.points.map((pt) => `<li>${escapeHtml(pt)}</li>`).join("")}
            </ul>
          </div>
        </div>
      </div>
    `;

    container.querySelectorAll("[data-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        tab = btn.dataset.tab;
        render();
      });
    });
  }

  render();
}

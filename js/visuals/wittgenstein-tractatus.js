// Diagrama Interativo 53: Ludwig Wittgenstein — Tractatus Logico-Philosophicus

let instanceCounter = 0;

const PROPOSITIONS = [
  { num: "1", title: "O Mundo", quote: "“Die Welt ist alles, was der Fall ist.”", desc: "O mundo é a totalidade dos fatos, não das coisas isoladas, situado no espaço lógico." },
  { num: "2", title: "Fatos & Figuras", quote: "“Wir machen uns Bilder der Tatsachen.”", desc: "Os fatos compõem-se de estados de coisas; construímos figuras lógicas (Bilder) da realidade." },
  { num: "3", title: "O Pensamento", quote: "“Das logische Bild der Tatsachen ist der Gedanke.”", desc: "O pensamento é a figuração lógica dos fatos — o elo entre estrutura do mundo e expressão." },
  { num: "4", title: "Proposição & Filosofia", quote: "“Die Philosophie ist keine Lehre, sondern eine Tätigkeit.”", desc: "A filosofia não produz teorias factuais (como a ciência), mas clarifica logicamente os pensamentos (4.112)." },
  { num: "5", title: "Limites da Linguagem", quote: "“Die Grenzen meiner Sprache bedeuten die Grenzen meiner Welt.”", desc: "Toda proposição complexa é função de verdade das elementares; minha linguagem delimita meu mundo (5.6)." },
  { num: "6", title: "Lógica, Ética & Escada", quote: "“Er muss sozusagen die Leiter wegwerfen…”", desc: "A lógica é tautológica; o sentido da vida está fora do mundo. O livro é uma escada a descartar após subir (6.54)." },
  { num: "7", title: "O Silêncio", quote: "“Wovon man nicht sprechen kann, darüber muss man schweigen.”", desc: "Sobre aquilo de que não se pode falar com sentido factual, deve-se calar." },
];

export function mountWittgensteinTractatusDiagram(el) {
  const uid = `wt-${++instanceCounter}`;
  let tab = "arvore";
  let activeProp = 0;

  function renderSvg() {
    if (tab === "arvore") {
      return `
        <svg viewBox="0 0 640 165" role="img" aria-label="As 7 proposições principais do Tractatus Logico-Philosophicus">
          <line x1="48" y1="80" x2="592" y2="80" stroke="var(--border-strong)" stroke-width="2.5" />
          ${PROPOSITIONS.map((p, i) => {
            const x = 58 + i * 87;
            const isAct = i === activeProp;
            return `
              <g class="wt-node" data-idx="${i}" role="button" tabindex="0" aria-label="Proposição ${p.num}: ${p.title}" style="cursor:pointer;">
                <circle cx="${x}" cy="80" r="${isAct ? 21 : 16}" fill="${isAct ? "#3d5a80" : "var(--bg-elevated)"}" stroke="${isAct ? "var(--gold)" : "var(--border-strong)"}" stroke-width="${isAct ? 2.5 : 1.6}" />
                <text x="${x}" y="85" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="${isAct ? 14 : 12}" font-weight="700" fill="${isAct ? "#ffffff" : "var(--text)"}">${p.num}</text>
                <text x="${x}" y="126" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" font-weight="${isAct ? 700 : 500}" fill="${isAct ? "var(--text)" : "var(--text-muted)"}">${p.title.split(" ")[0]}</text>
              </g>
            `;
          }).join("")}
          <text x="320" y="30" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text-muted)">Clique em cada proposição (1 → 7) para percorrer a escada lógica do Tractatus</text>
        </svg>
      `;
    }

    if (tab === "pictorica") {
      return `
        <svg viewBox="0 0 640 205" role="img" aria-label="Teoria Pictórica: isomorfismo entre Mundo e Linguagem">
          <rect x="28" y="38" width="180" height="130" rx="12" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1.6" />
          <text x="118" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="var(--gold)">MUNDO (Fatos)</text>
          <circle cx="88" cy="112" r="14" fill="rgba(61,90,128,0.28)" stroke="#6c91c2" stroke-width="1.6" />
          <circle cx="148" cy="112" r="14" fill="rgba(212,175,55,0.2)" stroke="var(--gold)" stroke-width="1.6" />
          <line x1="102" y1="112" x2="134" y2="112" stroke="var(--text)" stroke-width="2" />
          <text x="88" y="116" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text)">a</text>
          <text x="148" y="116" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="var(--text)">b</text>
          <text x="118" y="149" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">objetos em relação (R)</text>

          <line x1="214" y1="103" x2="426" y2="103" stroke="#6c91c2" stroke-width="2" stroke-dasharray="6 4" />
          <polygon points="216,98 208,103 216,108" fill="#6c91c2" />
          <polygon points="424,98 432,103 424,108" fill="#6c91c2" />
          <rect x="255" y="79" width="130" height="46" rx="8" fill="var(--bg-elevated)" stroke="#6c91c2" stroke-width="1.5" />
          <text x="320" y="99" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#6c91c2">FORMA LÓGICA</text>
          <text x="320" y="114" text-anchor="middle" font-family="Inter, sans-serif" font-size="8.8" fill="var(--text-muted)">estrutura compartilhada</text>

          <rect x="432" y="38" width="180" height="130" rx="12" fill="var(--bg-elevated)" stroke="#6c91c2" stroke-width="1.8" />
          <text x="522" y="66" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="#6c91c2">LINGUAGEM (Proposição)</text>
          <rect x="462" y="97" width="120" height="30" rx="6" fill="rgba(61,90,128,0.22)" stroke="#6c91c2" stroke-width="1.4" />
          <text x="522" y="116" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="var(--text)">“a R b”</text>
          <text x="522" y="149" text-anchor="middle" font-family="Inter, sans-serif" font-size="9.5" fill="var(--text-muted)">nomes articulados em sentido</text>
        </svg>
      `;
    }

    return `
      <svg viewBox="0 0 640 205" role="img" aria-label="Dizer versus Mostrar e o Silêncio Místico">
        <rect x="34" y="30" width="268" height="145" rx="14" fill="var(--bg-elevated)" stroke="#6c91c2" stroke-width="1.8" />
        <text x="168" y="62" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="#6c91c2">O DIZÍVEL (Sagen)</text>
        <text x="168" y="92" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Proposições Factuais</text>
        <text x="168" y="116" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">Ciências naturais · Verdadeiro / Falso</text>
        <text x="168" y="135" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">Tudo o que pode ser dito com clareza</text>
        <text x="168" y="156" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="var(--gold)">(4.111 · 4.116)</text>

        <line x1="320" y1="22" x2="320" y2="184" stroke="var(--gold)" stroke-width="2" stroke-dasharray="6 4" />
        <text x="320" y="196" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" fill="var(--gold)">limite interno da linguagem (5.6)</text>

        <rect x="338" y="30" width="268" height="145" rx="14" fill="var(--bg-elevated)" stroke="var(--gold)" stroke-width="1.8" />
        <text x="472" y="62" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" font-weight="700" fill="var(--gold)">O MOSTRÁVEL (Zeigen)</text>
        <text x="472" y="92" text-anchor="middle" font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="var(--text)">Forma Lógica · Ética · Místico</text>
        <text x="472" y="116" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">O valor e o sentido da vida (6.41)</text>
        <text x="472" y="135" text-anchor="middle" font-family="Inter, sans-serif" font-size="10" fill="var(--text-muted)">Não se diz: mostra-se no silêncio</text>
        <text x="472" y="156" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="var(--gold)">(6.522 · 6.54 · 7)</text>
      </svg>
    `;
  }

  function paint() {
    const p = PROPOSITIONS[activeProp];
    el.innerHTML = `
      <div class="diagram-card" data-uid="${uid}">
        <div class="diagram-header">
          <div>
            <span class="diagram-eyebrow">Tractatus Logico-Philosophicus · Wittgenstein (1921/1922)</span>
            <h3 class="diagram-title">As 7 Proposições, Teoria Pictórica &amp; o Silêncio</h3>
            <p class="diagram-sub">Percorra a arquitetura lógica do livro que redefiniu a filosofia do século XX.</p>
          </div>
          <div class="diagram-tabs" role="tablist">
            <button type="button" class="btn btn-sm ${tab === "arvore" ? "btn-primary" : "btn-secondary"}" data-tab="arvore">7 Proposições</button>
            <button type="button" class="btn btn-sm ${tab === "pictorica" ? "btn-primary" : "btn-secondary"}" data-tab="pictorica">Teoria Pictórica</button>
            <button type="button" class="btn btn-sm ${tab === "dizer" ? "btn-primary" : "btn-secondary"}" data-tab="dizer">Dizer × Mostrar</button>
          </div>
        </div>
        <div class="diagram-stage">${renderSvg()}</div>
        <div class="diagram-panel">
          ${
            tab === "arvore"
              ? `<h4 style="margin:0 0 0.25rem;">Proposição ${p.num} · ${p.title}</h4>
                 <p style="margin:0 0 0.25rem; font-style:italic; color:var(--gold);">${p.quote}</p>
                 <p style="margin:0;">${p.desc}</p>`
              : tab === "pictorica"
                ? `<p style="margin:0;"><strong>Isomorfismo lógico (4.01):</strong> uma proposição só consegue ser verdadeira ou falsa porque compartilha a mesma <em>forma lógica</em> do fato que representa — como uma partitura compartilha a estrutura da música.</p>`
                : `<p style="margin:0;"><strong>A Escada (6.54):</strong> as proposições filosóficas não acrescentam fatos novos; elas esclarecem os limites do sentido até que possamos subir por elas, jogá-las fora e enxergar o mundo corretamente.</p>`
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
    el.querySelectorAll(".wt-node").forEach((node) => {
      const select = () => {
        activeProp = Number(node.dataset.idx);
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

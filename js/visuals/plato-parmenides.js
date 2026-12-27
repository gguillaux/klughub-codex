// Diagrama Interativo: O Terceiro Homem & as 8 Hipóteses do Uno — Parmênides (Platão)

import { escapeHtml } from "../markdown.js";

const HYPOTHESES = [
  { n: "I", cond: "Se o Uno é (absoluto)", subj: "Para o Uno", res: "Não é todo nem partes, não tem limite, lugar, tempo nem nome; é incognoscível." },
  { n: "II", cond: "Se o Uno é (participa do Ser)", subj: "Para o Uno", res: "É todo e partes, igual e desigual, no tempo e fora do tempo; gera a multiplicidade." },
  { n: "III", cond: "Se o Uno é", subj: "Para os Outros", res: "Os outros têm partes, formam um todo limitado e recebem determinações contrárias." },
  { n: "IV", cond: "Se o Uno é (separado)", subj: "Para os Outros", res: "Sem participação no Uno, os outros não são nem um, nem muitos, nem semelhantes." },
  { n: "V", cond: "Se o Uno não é (relativo)", subj: "Para o Uno", res: "Embora não exista, é cognoscível como objeto de discurso e participa do não-ser." },
  { n: "VI", cond: "Se o Uno não é (absoluto)", subj: "Para o Uno", res: "Não tem ser algum, nem repouso, nem movimento, nem conhecimento nem nome." },
  { n: "VII", cond: "Se o Uno não é (relativo)", subj: "Para os Outros", res: "Os outros aparecem como massas múltiplas e ilusórias, como uma pintura vista de longe." },
  { n: "VIII", cond: "Se o Uno não é (absoluto)", subj: "Para os Outros", res: "Sem o Uno, nada sequer pode ser imaginado ou aparecer: os outros não são nada." },
];

export function mountPlatoParmenidesDiagram(container) {
  let regressDepth = 1;
  let activeHyp = 0;

  function renderLevelsSvg() {
    const levels = [];
    for (let i = 0; i < regressDepth; i++) {
      const y = 148 - i * 32;
      const w = Math.max(120, 420 - i * 56);
      const x = (640 - w) / 2;
      const label = i === 0 ? "Coisas grandes sensíveis (múltiplas)" : `Forma de Grandeza ${i === 1 ? "F₁" : i === 2 ? "F₂" : i === 3 ? "F₃" : "F₄"}`;
      const fill = i === 0 ? "var(--bg-subtle)" : i % 2 === 1 ? "rgba(47,95,152,0.16)" : "rgba(158,59,46,0.16)";
      const stroke = i === 0 ? "var(--border-strong)" : i % 2 === 1 ? "#2f5f98" : "#9e3b2e";
      levels.push(`
        <rect x="${x}" y="${y}" width="${w}" height="24" rx="8" fill="${fill}" stroke="${stroke}" stroke-width="1.4"/>
        <text x="320" y="${y + 16}" text-anchor="middle" fill="var(--text)" font-size="11.5" font-weight="600">${label}</text>
      `);
    }
    const infNote =
      regressDepth >= 4
        ? `<text x="320" y="20" text-anchor="middle" fill="#9e3b2e" font-size="12" font-weight="700">… ∞ Regressão infinita: nenhuma Forma permanece única (132b)!</text>`
        : `<text x="320" y="20" text-anchor="middle" fill="var(--text-muted)" font-size="11.5">Clique em "Subir nível" para aplicar a auto-predicação sobre o conjunto anterior</text>`;
    return `<svg viewBox="0 0 640 184" role="img" aria-label="Regressão infinita do Argumento do Terceiro Homem">${infNote}${levels.join("")}</svg>`;
  }

  function render() {
    const h = HYPOTHESES[activeHyp];
    container.innerHTML = `
      <div class="diagram-card">
        <div class="diagram-head">
          <div>
            <span class="diagram-eyebrow">Crítica às Formas &amp; Dialética · Parmênides</span>
            <h3>O Terceiro Homem &amp; as 8 Hipóteses do Uno</h3>
            <p class="diagram-sub">Visualize o regresso infinito (132a–b) e explore a ginástica dialética sobre o Uno (137c–166c).</p>
          </div>
          <div class="segmented" role="group" aria-label="Passos do regresso infinito">
            <button type="button" data-pm-step="-1" ${regressDepth <= 1 ? "disabled" : ""}>− Nível</button>
            <button type="button" data-pm-step="1" ${regressDepth >= 4 ? "disabled" : ""}>+ Subir nível</button>
          </div>
        </div>

        <div style="margin:0.65rem 0 1rem;">${renderLevelsSvg()}</div>

        <div style="border-top:1px solid var(--border); padding-top:0.9rem;">
          <div style="font-family:var(--font-mono); font-size:0.68rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); margin-bottom:0.45rem;">
            Matriz das 8 Hipóteses sobre o Uno (137c–166c)
          </div>
          <div style="display:flex; flex-wrap:wrap; gap:0.35rem; margin-bottom:0.75rem;">
            ${HYPOTHESES.map(
              (item, idx) =>
                `<button type="button" class="btn ${idx === activeHyp ? "btn-primary" : "btn-secondary"} btn-sm" data-pm-hyp="${idx}">H${item.n}</button>`
            ).join("")}
          </div>
          <div style="padding:0.85rem 1rem; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--bg-subtle); font-size:0.88rem; line-height:1.55;">
            <strong style="color:var(--accent);">Hipótese ${escapeHtml(h.n)} · ${escapeHtml(h.cond)}</strong>
            <span style="color:var(--text-muted);"> (${escapeHtml(h.subj)})</span>
            <div style="margin-top:0.3rem; color:var(--text-secondary);">${escapeHtml(h.res)}</div>
          </div>
        </div>
      </div>
    `;
    container.querySelectorAll("[data-pm-step]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const d = Number(btn.dataset.pmStep);
        regressDepth = Math.min(4, Math.max(1, regressDepth + d));
        render();
      });
    });
    container.querySelectorAll("[data-pm-hyp]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeHyp = Number(btn.dataset.pmHyp);
        render();
      });
    });
  }

  render();
}

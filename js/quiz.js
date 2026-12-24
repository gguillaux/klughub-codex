// Mini-revisão didática interativa ao final da aba Estudo & Análise

import { escapeHtml, formatInline } from "./markdown.js";

export function renderWorkQuiz(container, slug, quizzesData) {
  const questions = quizzesData?.works?.[slug];
  if (!Array.isArray(questions) || questions.length === 0) {
    container.innerHTML = "";
    return;
  }

  const answers = new Map();

  function render() {
    let correctCount = 0;
    for (const [qi, chosen] of answers.entries()) {
      if (questions[qi]?.correctIndex === chosen) correctCount++;
    }
    const total = questions.length;
    const allAnswered = answers.size === total;

    container.innerHTML = `
      <section class="quiz-section" aria-label="Mini-revisão didática">
        <div class="quiz-header">
          <div>
            <span class="badge-eyebrow">Mini-revisão didática</span>
            <h2>Teste sua leitura</h2>
          </div>
          <div class="quiz-score" aria-live="polite">
            ${correctCount} / ${total} ${correctCount === 1 ? "acerto" : "acertos"}
          </div>
        </div>

        <div class="quiz-list">
          ${questions
            .map((q, qi) => {
              const hasAnswer = answers.has(qi);
              const chosen = answers.get(qi);
              const isCorrect = hasAnswer && chosen === q.correctIndex;

              return `
                <article class="quiz-question">
                  <div class="quiz-q-title">
                    <span class="quiz-q-num">${qi + 1}</span>
                    <span>${escapeHtml(q.question)}</span>
                  </div>
                  <div class="quiz-options" role="group" aria-label="Opções da pergunta ${qi + 1}">
                    ${q.options
                      .map((opt, oi) => {
                        let cls = "quiz-option";
                        if (hasAnswer) {
                          if (oi === q.correctIndex) cls += " correct";
                          else if (oi === chosen) cls += " wrong";
                        }
                        return `
                          <button
                            type="button"
                            class="${cls}"
                            data-qi="${qi}"
                            data-oi="${oi}"
                            ${hasAnswer ? "disabled" : ""}
                          >
                            <span class="quiz-opt-letter">${String.fromCharCode(65 + oi)}</span>
                            <span>${escapeHtml(opt)}</span>
                          </button>
                        `;
                      })
                      .join("")}
                  </div>
                  ${
                    hasAnswer
                      ? `<div class="quiz-feedback ${isCorrect ? "ok" : "err"}">
                          <strong>${isCorrect ? "Correto!" : "Quase lá — revise o conceito:"}</strong>
                          <div>${formatInline(q.explanation || "")}</div>
                        </div>`
                      : ""
                  }
                </article>
              `;
            })
            .join("")}
        </div>

        ${
          answers.size > 0
            ? `<div class="quiz-footer">
                <span class="quiz-summary">${
                  allAnswered
                    ? correctCount === total
                      ? "Excelente domínio desta obra! Pronto para o próximo texto?"
                      : `Revisão concluída: ${correctCount} de ${total} acertos. Clique nos conceitos destacados para reforçar.`
                    : `${answers.size} de ${total} respondidas.`
                }</span>
                <button type="button" class="btn btn-secondary btn-sm" data-quiz-reset>Refazer revisão</button>
              </div>`
            : ""
        }
      </section>
    `;

    container.querySelectorAll(".quiz-option").forEach((btn) => {
      btn.addEventListener("click", () => {
        const qi = Number(btn.dataset.qi);
        const oi = Number(btn.dataset.oi);
        if (answers.has(qi)) return;
        answers.set(qi, oi);
        render();
      });
    });

    container.querySelector("[data-quiz-reset]")?.addEventListener("click", () => {
      answers.clear();
      render();
    });
  }

  render();
}

// Registro unificado das ilustrações interativas em JavaScript/SVG

import { mountTrialDiagram } from "./trial.js";
import { mountChariotDiagram } from "./chariot.js";
import { mountErosLadderDiagram } from "./eros-ladder.js";
import { mountCaveDiagram } from "./cave.js";
import { mountTripartiteDiagram } from "./tripartite.js";

export const DIAGRAM_MOUNTERS = {
  trial: mountTrialDiagram,
  chariot: mountChariotDiagram,
  "eros-ladder": mountErosLadderDiagram,
  cave: mountCaveDiagram,
  tripartite: mountTripartiteDiagram,
};

export const DIAGRAM_CATALOG = [
  {
    id: "trial",
    title: "Julgamento de Sócrates & Método Elenchus",
    workSlug: "apologia-de-socrates",
    workTitle: "Apologia de Sócrates",
    description: "Fases do julgamento de 399 a.C., gráfico das votações (~280×220 e pena final) e simulador passo a passo do elenchus.",
  },
  {
    id: "eros-ladder",
    title: "Escada de Eros & os Sete Discursos",
    workSlug: "o-banquete",
    workTitle: "O Banquete",
    description: "Os 6 degraus da ascensão ao Belo em Si (Diotima) em SVG interativo e comparador clicável dos 7 oradores da noite.",
  },
  {
    id: "chariot",
    title: "A Biga Alada & o Phármakon da Memória",
    workSlug: "fedro",
    workTitle: "Fedro",
    description: "Simulador com controles deslizantes para Logistikón, Thymós e Epithymía, além da comparação Oralidade vs. Escrita vs. IA.",
  },
  {
    id: "tripartite",
    title: "Alma Tripartite × Pólis & Regimes Políticos",
    workSlug: "a-republica",
    workTitle: "A República",
    description: "Simetria entre partes da alma, classes sociais e virtudes cardeais, mais o ciclo de degeneração dos 5 regimes.",
  },
  {
    id: "cave",
    title: "Alegoria da Caverna & Linha Dividida",
    workSlug: "a-republica",
    workTitle: "A República",
    description: "Mapa interativo dos 4 níveis epistêmicos (Eikasia, Pistis, Dianoia e Noesis) da sombra até a Ideia do Bem.",
  },
];

export function mountDiagram(id, el) {
  const mounter = DIAGRAM_MOUNTERS[id];
  if (!mounter || !el) return false;
  mounter(el);
  return true;
}

export function mountAllDiagramSlots(rootEl) {
  rootEl.querySelectorAll(".diagram-slot[data-diagram]").forEach((slot) => {
    mountDiagram(slot.dataset.diagram, slot);
  });
}

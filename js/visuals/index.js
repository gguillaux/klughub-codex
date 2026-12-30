// Registro unificado das 39 ilustrações interativas em JavaScript/SVG
// (Platão, Aristóteles, Lucrécio, Cícero, Spinoza, Kant, Hegel, Schopenhauer, Nietzsche, Bergson, Schleiermacher, Dilthey, Montaigne, Descartes, Hobbes, Locke, Hume, Maquiavel, Galileu, Estoicos, Medievais, Rousseau & Mill)

import { mountTrialDiagram } from "./trial.js";
import { mountChariotDiagram } from "./chariot.js";
import { mountErosLadderDiagram } from "./eros-ladder.js";
import { mountCaveDiagram } from "./cave.js";
import { mountTripartiteDiagram } from "./tripartite.js";
import { mountApolloDionysusDiagram } from "./apollo-dionysus.js";
import { mountMetamorphosesDiagram } from "./metamorphoses.js";
import { mountGenealogyMoralsDiagram } from "./genealogy-morals.js";
import { mountFreeSpiritDiagram } from "./free-spirit.js";
import { mountMemoryConeDiagram } from "./memory-cone.js";
import { mountComicMechanismDiagram } from "./comic-mechanism.js";
import { mountDureeElanDiagram } from "./duree-elan.js";
import { mountHermeneuticCircleDiagram } from "./hermeneutic-circle.js";
import { mountSchleiermacherIntuitionDiagram } from "./schleiermacher-intuition.js";
import { mountErklarenVerstehenDiagram } from "./erklaren-verstehen.js";
import { mountAristotleGoldenMeanDiagram } from "./aristotle-golden-mean.js";
import { mountAristotleMetaphysicsPoeticsDiagram } from "./aristotle-metaphysics-poetics.js";
import { mountSpinozaSubstanceDiagram } from "./spinoza-substance.js";
import { mountSchopenhauerWillDiagram } from "./schopenhauer-will.js";
import { mountMontaigneBalanceDiagram } from "./montaigne-balance.js";
import { mountDescartesCogitoDiagram } from "./descartes-cogito.js";
import { mountHobbesLeviathanDiagram } from "./hobbes-leviathan.js";
import { mountLockeEmpiricismDiagram } from "./locke-empiricism.js";
import { mountHumeForkDiagram } from "./hume-fork.js";
import { mountMachiavelliVirtuDiagram } from "./machiavelli-virtu.js";
import { mountGalileoMethodDiagram } from "./galileo-method.js";
import { mountPlatoEpistemologyDiagram } from "./plato-epistemology.js";
import { mountPlatoParmenidesDiagram } from "./plato-parmenides.js";
import { mountPlatoCosmosDiagram } from "./plato-cosmos.js";
import { mountKantCritiqueDiagram } from "./kant-critique.js";
import { mountKantEthicsPeaceDiagram } from "./kant-ethics-peace.js";
import { mountHegelPhenomenologyDiagram } from "./hegel-phenomenology.js";
import { mountStoicDichotomyDiagram } from "./stoic-dichotomy.js";
import { mountSenecaTimeDiagram } from "./seneca-time.js";
import { mountMedievalSynthesisDiagram } from "./medieval-synthesis.js";
import { mountRousseauContractDiagram } from "./rousseau-contract.js";
import { mountMillLibertyDiagram } from "./mill-liberty.js";
import { mountLucretiusAtomsDiagram } from "./lucretius-atoms.js";
import { mountCiceroHumanitasDiagram } from "./cicero-humanitas.js";

export const DIAGRAM_MOUNTERS = {
  trial: mountTrialDiagram,
  chariot: mountChariotDiagram,
  "eros-ladder": mountErosLadderDiagram,
  cave: mountCaveDiagram,
  tripartite: mountTripartiteDiagram,
  "apollo-dionysus": mountApolloDionysusDiagram,
  metamorphoses: mountMetamorphosesDiagram,
  "genealogy-morals": mountGenealogyMoralsDiagram,
  "free-spirit": mountFreeSpiritDiagram,
  "memory-cone": mountMemoryConeDiagram,
  "comic-mechanism": mountComicMechanismDiagram,
  "duree-elan": mountDureeElanDiagram,
  "hermeneutic-circle": mountHermeneuticCircleDiagram,
  "intuition-feeling": mountSchleiermacherIntuitionDiagram,
  "erklaren-verstehen": mountErklarenVerstehenDiagram,
  "golden-mean": mountAristotleGoldenMeanDiagram,
  "aristotle-metaphysics-poetics": mountAristotleMetaphysicsPoeticsDiagram,
  "spinoza-substance": mountSpinozaSubstanceDiagram,
  "schopenhauer-will": mountSchopenhauerWillDiagram,
  "montaigne-balance": mountMontaigneBalanceDiagram,
  "descartes-cogito": mountDescartesCogitoDiagram,
  "hobbes-leviathan": mountHobbesLeviathanDiagram,
  "locke-empiricism": mountLockeEmpiricismDiagram,
  "hume-fork": mountHumeForkDiagram,
  "machiavelli-virtu": mountMachiavelliVirtuDiagram,
  "galileo-method": mountGalileoMethodDiagram,
  "plato-epistemology": mountPlatoEpistemologyDiagram,
  "plato-parmenides": mountPlatoParmenidesDiagram,
  "plato-cosmos": mountPlatoCosmosDiagram,
  "kant-critique": mountKantCritiqueDiagram,
  "kant-ethics-peace": mountKantEthicsPeaceDiagram,
  "hegel-phenomenology": mountHegelPhenomenologyDiagram,
  "stoic-dichotomy": mountStoicDichotomyDiagram,
  "seneca-time": mountSenecaTimeDiagram,
  "medieval-synthesis": mountMedievalSynthesisDiagram,
  "rousseau-contract": mountRousseauContractDiagram,
  "mill-liberty": mountMillLibertyDiagram,
  "lucretius-atoms": mountLucretiusAtomsDiagram,
  "cicero-humanitas": mountCiceroHumanitasDiagram,
};

export const DIAGRAM_CATALOG = [
  {
    id: "trial",
    title: "Julgamento de Sócrates & Método Elenchus",
    workSlug: "apologia-de-socrates",
    workTitle: "Platão · Apologia de Sócrates",
    description: "Fases do julgamento de 399 a.C., gráfico das votações (~280×220 e pena final) e simulador passo a passo do elenchus.",
  },
  {
    id: "eros-ladder",
    title: "Escada de Eros & os Sete Discursos",
    workSlug: "o-banquete",
    workTitle: "Platão · O Banquete",
    description: "Os 6 degraus da ascensão ao Belo em Si (Diotima) em SVG interativo e comparador clicável dos 7 oradores da noite.",
  },
  {
    id: "chariot",
    title: "A Biga Alada & o Phármakon da Memória",
    workSlug: "fedro",
    workTitle: "Platão · Fedro",
    description: "Simulador com controles deslizantes para Logistikón, Thymós e Epithymía, além da comparação Oralidade vs. Escrita vs. IA.",
  },
  {
    id: "tripartite",
    title: "Alma Tripartite × Pólis & Regimes Políticos",
    workSlug: "a-republica",
    workTitle: "Platão · A República",
    description: "Simetria entre partes da alma, classes sociais e virtudes cardeais, mais o ciclo de degeneração dos 5 regimes.",
  },
  {
    id: "cave",
    title: "Alegoria da Caverna & Linha Dividida",
    workSlug: "a-republica",
    workTitle: "Platão · A República",
    description: "Mapa interativo clicável dos 4 níveis epistêmicos (Eikasia, Pistis, Dianoia e Noesis) da sombra até a Ideia do Bem.",
  },
  {
    id: "apollo-dionysus",
    title: "A Balança Apolíneo × Dionisíaco",
    workSlug: "o-nascimento-da-tragedia",
    workTitle: "Nietzsche · O Nascimento da Tragédia",
    description: "Simulador de equilíbrio entre forma (Apolo) e êxtase musical (Dioniso) com cenários históricos.",
  },
  {
    id: "free-spirit",
    title: "As Três Fases Filosóficas de Nietzsche",
    workSlug: "humano-demasiado-humano",
    workTitle: "Nietzsche · 1872–1888",
    description: "Linha do tempo interativa ligando as 6 obras de Nietzsche no Codex, da tragédia grega ao Amor Fati.",
  },
  {
    id: "metamorphoses",
    title: "As Três Metamorfoses do Espírito",
    workSlug: "assim-falou-zaratustra",
    workTitle: "Nietzsche · Assim Falou Zaratustra",
    description: "Jornada clicável entre Camelo ('Tu deves'), Leão ('Eu quero') e Criança ('Sagrado dizer-sim').",
  },
  {
    id: "genealogy-morals",
    title: "A Inversão Genealógica dos Valores",
    workSlug: "genealogia-da-moral",
    workTitle: "Nietzsche · Genealogia da Moral",
    description: "Comparador entre moral dos senhores e moral dos escravos (ressentimento), além das 3 dissertações.",
  },
  {
    id: "memory-cone",
    title: "O Cone da Memória (SAB)",
    workSlug: "materia-e-memoria",
    workTitle: "Bergson · Matéria e Memória",
    description: "Simulador do nível de tensão psicológica entre a ação corporal imediata (vértice S) e a memória pura (base AB).",
  },
  {
    id: "comic-mechanism",
    title: "O Mecânico Enxertado sobre o Vivo",
    workSlug: "o-riso",
    workTitle: "Bergson · O Riso",
    description: "Simulador de rigidez e elasticidade com os 5 arquétipos clássicos do cômico segundo Bergson.",
  },
  {
    id: "duree-elan",
    title: "Duração × Relógio & Árvore do Élan Vital",
    workSlug: "a-evolucao-criadora",
    workTitle: "Bergson · A Evolução Criadora",
    description: "Comparação visual entre tempo espacializado (cinematógrafo) e durée, mais as bifurcações evolutivas da vida.",
  },
  {
    id: "hermeneutic-circle",
    title: "Círculo Hermenêutico & Métodos de Tradução",
    workSlug: "hermeneutica-e-traducao",
    workTitle: "Schleiermacher · Hermenêutica",
    description: "Espiral interativa todo–parte (eixos gramatical e psicológico) e espectro entre estrangeirização e domesticação.",
  },
  {
    id: "intuition-feeling",
    title: "Intuição, Sentimento & Individualidade",
    workSlug: "sobre-a-religiao",
    workTitle: "Schleiermacher · Sobre a Religião & Monólogos",
    description: "Triângulo conceitual interativo ligando Anschauung (intuição do Universo), Gefühl (sentimento) e Eigentümlichkeit (individualidade).",
  },
  {
    id: "erklaren-verstehen",
    title: "Erklären × Verstehen & Tríade da Vida",
    workSlug: "construcao-do-mundo-historico",
    workTitle: "Dilthey · Ciências do Espírito",
    description: "Comparador entre ciências naturais e humanas, além do ciclo Erlebnis → Ausdruck → Verstehen.",
  },
  {
    id: "golden-mean",
    title: "Justa Medida (Mesótes) & 6 Regimes Políticos",
    workSlug: "etica-a-nicomaco",
    workTitle: "Aristóteles · Ética & Política",
    description: "Simulador da justa medida entre falta e excesso e tabela comparativa dos regimes retos e desviados.",
  },
  {
    id: "aristotle-metaphysics-poetics",
    title: "As 4 Causas, Motor Imóvel & Arco Trágico",
    workSlug: "metafisica",
    workTitle: "Aristóteles · Metafísica & Poética",
    description: "Causas material, formal, eficiente e final até o Motor Imóvel (Livro Λ) e arco dramático da tragédia (Mímese → Catarse).",
  },
  {
    id: "spinoza-substance",
    title: "Deus sive Natura, Conatus & Liberdade",
    workSlug: "etica-spinoza",
    workTitle: "Spinoza · Ética & TTP",
    description: "Mapa interativo da substância única, paralelismo mente–corpo, conatus e contraste entre superstição e república livre.",
  },
  {
    id: "schopenhauer-will",
    title: "O Pêndulo da Vontade & 3 Pilares da Sabedoria",
    workSlug: "o-mundo-como-vontade-e-representacao",
    workTitle: "Schopenhauer · Vontade & Aforismos",
    description: "Simulador do pêndulo Dor ↔ Tédio (com pausa na contemplação estética) e comparador dos 3 pilares dos Aforismos.",
  },
  {
    id: "montaigne-balance",
    title: 'A Balança "Que Sais-Je?" & Mapa dos Ensaios',
    workSlug: "ensaios-livro-2",
    workTitle: "Montaigne · Ensaios (I–III)",
    description: "Equilíbrio entre dogmatismo, ceticismo pirrônico e sabedoria do ensaio, mais guia clicável dos grandes capítulos.",
  },
  {
    id: "descartes-cogito",
    title: "Escada da Dúvida Hiperbólica, Cogito & 6 Paixões",
    workSlug: "meditacoes-metafisicas",
    workTitle: "Descartes · Método, Meditações & Paixões",
    description: "Passo a passo dos sentidos ao Cogito, dualismo res cogitans × res extensa e as 6 paixões primitivas.",
  },
  {
    id: "hobbes-leviathan",
    title: "Estado de Natureza → Contrato → Leviatã",
    workSlug: "leviata",
    workTitle: "Hobbes · Leviatã & De Cive",
    description: "Simulador das 3 etapas do pacto hobbesiano com indicadores e comparação direta com Locke e Spinoza.",
  },
  {
    id: "locke-empiricism",
    title: "Tábula Rasa & Governo Limitado",
    workSlug: "segundo-tratado-sobre-o-governo",
    workTitle: "Locke · Ensaio, Tratado & Tolerância",
    description: "Sensação e reflexão, qualidades primárias vs. secundárias e separação de poderes sobre direitos naturais.",
  },
  {
    id: "hume-fork",
    title: "A Forquilha de Hume & o Problema da Indução",
    workSlug: "investigacao-entendimento-humano",
    workTitle: "Hume · Investigação, Tratado & Diálogos",
    description: "Classificador interativo entre Relações de Ideias e Questões de Fato e cadeia Impressão → Hábito → Causalidade.",
  },
  {
    id: "machiavelli-virtu",
    title: "A Balança Virtù × Fortuna",
    workSlug: "o-principe",
    workTitle: "Maquiavel · O Príncipe & Arte da Guerra",
    description: "Controles deslizantes para o equilíbrio entre virtù (preparo cívico) e fortuna (força dos tempos).",
  },
  {
    id: "galileo-method",
    title: "O Livro da Natureza & os Dois Sistemas do Mundo",
    workSlug: "dialogo-dois-sistemas",
    workTitle: "Galileu · Sidereus Nuncius & Diálogo",
    description: "Comparador interativo entre Copérnico, Ptolomeu e o ciclo do método experimental galileano.",
  },
  {
    id: "plato-epistemology",
    title: "Phýsis × Nómos, 3 Definições de Epistéme & Medição",
    workSlug: "teeteto",
    workTitle: "Platão · Protágoras, Crátilo & Teeteto",
    description: "Abas interativas sobre linguagem (Crátilo), as três definições de conhecimento (Teeteto) e a ciência da medição (Protágoras).",
  },
  {
    id: "plato-parmenides",
    title: "O Terceiro Homem & as 8 Hipóteses do Uno",
    workSlug: "parmenides",
    workTitle: "Platão · Parmênides",
    description: "Simulador do regresso infinito na crítica às Formas e matriz clicável das oito hipóteses dialéticas sobre o Uno.",
  },
  {
    id: "plato-cosmos",
    title: "Os 5 Sólidos Platônicos, Chóra & Atlântida",
    workSlug: "timeu",
    workTitle: "Platão · Timeu & Crítias",
    description: "Geometria dos quatro elementos e do cosmos no Timeu, além dos anéis concêntricos da Atlântida comparados à Atenas primordial.",
  },
  {
    id: "kant-critique",
    title: "Arquitetura da Razão Pura & Matriz de Juízos",
    workSlug: "critica-da-razao-pura",
    workTitle: "Kant · Crítica da Razão Pura",
    description: "Fluxo interativo da Sensibilidade ao Fenômeno, fronteira do Númeno e matriz 2×2 dos juízos analíticos e sintéticos a priori.",
  },
  {
    id: "kant-ethics-peace",
    title: "Imperativo Categórico, Esclarecimento & Paz Perpétua",
    workSlug: "critica-da-razao-pratica",
    workTitle: "Kant · Ética, Esclarecimento & Paz",
    description: "Teste interativo de máximas pelos filtros morais de Kant, comparação Uso Público × Privado e triângulo dos 3 Artigos Definitivos.",
  },
  {
    id: "hegel-phenomenology",
    title: "Jornada da Consciência & Senhor e Escravo",
    workSlug: "fenomenologia-do-espirito",
    workTitle: "Hegel · Fenomenologia do Espírito",
    description: "Espiral interativa das 6 grandes figuras da Fenomenologia (Aufhebung) e passo a passo da dialética do Senhor e do Escravo.",
  },
  {
    id: "stoic-dichotomy",
    title: "Dicotomia do Controle & Cidadela Interior",
    workSlug: "enquiridio",
    workTitle: "Estoicos · Epicteto & Marco Aurélio",
    description: "Separação interativa entre o que depende de nós e o que foge do controle, além das 3 disciplinas da cidadela interior.",
  },
  {
    id: "seneca-time",
    title: "O Uso do Tempo & As 3 Dimensões em Sêneca",
    workSlug: "sobre-a-brevidade-da-vida",
    workTitle: "Sêneca · Brevidade da Vida & Cartas",
    description: "Simulador visual do tempo vivido × desperdiçado em distrações e análise do passado, presente e futuro.",
  },
  {
    id: "medieval-synthesis",
    title: "O Tempo em Agostinho & Essência/Existência em Tomás",
    workSlug: "confissoes",
    workTitle: "Medieval · Agostinho & Tomás de Aquino",
    description: "Três dimensões da memória e atenção nas Confissões (Livro XI) e composição essência + existência em De ente et essentia.",
  },
  {
    id: "rousseau-contract",
    title: "Vontade Geral × Vontade de Todos & Pacto Social",
    workSlug: "do-contrato-social",
    workTitle: "Rousseau · Do Contrato Social & Desigualdade",
    description: "Comparação entre interesse particular e bem comum e trajetória clicável do estado de natureza ao contrato legítimo.",
  },
  {
    id: "mill-liberty",
    title: "Princípio do Dano & Prazeres Superiores",
    workSlug: "sobre-a-liberdade",
    workTitle: "J. S. Mill · Sobre a Liberdade & Utilitarismo",
    description: "Fronteira interativa entre esfera privada protegida e dano a terceiros, mais a hierarquia qualitativa dos prazeres.",
  },
  {
    id: "lucretius-atoms",
    title: "Átomos, Vazio, Clinamen & Tetrapharmakos",
    workSlug: "sobre-a-natureza-das-coisas",
    workTitle: "Lucrécio · De Rerum Natura",
    description: "Simulador visual entre queda determinista e desvio atômico livre (clinamen), mais os 4 remédios epicuristas.",
  },
  {
    id: "cicero-humanitas",
    title: "Honestum × Utile & As 4 Virtudes Cardeais",
    workSlug: "dos-deveres",
    workTitle: "Cícero · Dos Deveres, Amizade & Velhice",
    description: "Dilemas éticos do Livro III (Mercador de Rodes, Piratas e Anel de Giges) e síntese das 4 virtudes da humanitas romana.",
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

// Registro unificado das 54 ilustrações interativas em JavaScript/SVG com carregamento sob demanda (lazy import)
// (38 filósofos · 107 obras · Platão a Wittgenstein & Sexto Empírico)

export const DIAGRAM_LOADERS = {
  trial: () => import("./trial.js").then((m) => m.mountTrialDiagram),
  chariot: () => import("./chariot.js").then((m) => m.mountChariotDiagram),
  "eros-ladder": () => import("./eros-ladder.js").then((m) => m.mountErosLadderDiagram),
  cave: () => import("./cave.js").then((m) => m.mountCaveDiagram),
  tripartite: () => import("./tripartite.js").then((m) => m.mountTripartiteDiagram),
  "apollo-dionysus": () => import("./apollo-dionysus.js").then((m) => m.mountApolloDionysusDiagram),
  metamorphoses: () => import("./metamorphoses.js").then((m) => m.mountMetamorphosesDiagram),
  "genealogy-morals": () => import("./genealogy-morals.js").then((m) => m.mountGenealogyMoralsDiagram),
  "free-spirit": () => import("./free-spirit.js").then((m) => m.mountFreeSpiritDiagram),
  "nietzsche-gay-science": () =>
    import("./nietzsche-gay-science.js").then((m) => m.mountNietzscheGayScienceDiagram),
  "wittgenstein-tractatus": () =>
    import("./wittgenstein-tractatus.js").then((m) => m.mountWittgensteinTractatusDiagram),
  "sextus-pyrrhonism": () =>
    import("./sextus-pyrrhonism.js").then((m) => m.mountSextusPyrrhonismDiagram),
  "memory-cone": () => import("./memory-cone.js").then((m) => m.mountMemoryConeDiagram),
  "comic-mechanism": () => import("./comic-mechanism.js").then((m) => m.mountComicMechanismDiagram),
  "duree-elan": () => import("./duree-elan.js").then((m) => m.mountDureeElanDiagram),
  "hermeneutic-circle": () => import("./hermeneutic-circle.js").then((m) => m.mountHermeneuticCircleDiagram),
  "intuition-feeling": () => import("./schleiermacher-intuition.js").then((m) => m.mountSchleiermacherIntuitionDiagram),
  "erklaren-verstehen": () => import("./erklaren-verstehen.js").then((m) => m.mountErklarenVerstehenDiagram),
  "golden-mean": () => import("./aristotle-golden-mean.js").then((m) => m.mountAristotleGoldenMeanDiagram),
  "aristotle-metaphysics-poetics": () =>
    import("./aristotle-metaphysics-poetics.js").then((m) => m.mountAristotleMetaphysicsPoeticsDiagram),
  "spinoza-substance": () => import("./spinoza-substance.js").then((m) => m.mountSpinozaSubstanceDiagram),
  "schopenhauer-will": () => import("./schopenhauer-will.js").then((m) => m.mountSchopenhauerWillDiagram),
  "montaigne-balance": () => import("./montaigne-balance.js").then((m) => m.mountMontaigneBalanceDiagram),
  "descartes-cogito": () => import("./descartes-cogito.js").then((m) => m.mountDescartesCogitoDiagram),
  "hobbes-leviathan": () => import("./hobbes-leviathan.js").then((m) => m.mountHobbesLeviathanDiagram),
  "locke-empiricism": () => import("./locke-empiricism.js").then((m) => m.mountLockeEmpiricismDiagram),
  "hume-fork": () => import("./hume-fork.js").then((m) => m.mountHumeForkDiagram),
  "machiavelli-virtu": () => import("./machiavelli-virtu.js").then((m) => m.mountMachiavelliVirtuDiagram),
  "galileo-method": () => import("./galileo-method.js").then((m) => m.mountGalileoMethodDiagram),
  "plato-epistemology": () => import("./plato-epistemology.js").then((m) => m.mountPlatoEpistemologyDiagram),
  "plato-parmenides": () => import("./plato-parmenides.js").then((m) => m.mountPlatoParmenidesDiagram),
  "plato-cosmos": () => import("./plato-cosmos.js").then((m) => m.mountPlatoCosmosDiagram),
  "plato-socratic-ethics": () => import("./plato-socratic-ethics.js").then((m) => m.mountPlatoSocraticEthicsDiagram),
  "kant-critique": () => import("./kant-critique.js").then((m) => m.mountKantCritiqueDiagram),
  "kant-ethics-peace": () => import("./kant-ethics-peace.js").then((m) => m.mountKantEthicsPeaceDiagram),
  "hegel-phenomenology": () => import("./hegel-phenomenology.js").then((m) => m.mountHegelPhenomenologyDiagram),
  "hegel-right-history": () => import("./hegel-right-history.js").then((m) => m.mountHegelRightHistoryDiagram),
  "stoic-dichotomy": () => import("./stoic-dichotomy.js").then((m) => m.mountStoicDichotomyDiagram),
  "seneca-time": () => import("./seneca-time.js").then((m) => m.mountSenecaTimeDiagram),
  "medieval-synthesis": () => import("./medieval-synthesis.js").then((m) => m.mountMedievalSynthesisDiagram),
  "rousseau-contract": () => import("./rousseau-contract.js").then((m) => m.mountRousseauContractDiagram),
  "mill-liberty": () => import("./mill-liberty.js").then((m) => m.mountMillLibertyDiagram),
  "lucretius-atoms": () => import("./lucretius-atoms.js").then((m) => m.mountLucretiusAtomsDiagram),
  "cicero-humanitas": () => import("./cicero-humanitas.js").then((m) => m.mountCiceroHumanitasDiagram),
  "smith-sympathy-wealth": () =>
    import("./smith-sympathy-wealth.js").then((m) => m.mountSmithSympathyWealthDiagram),
  "poincare-conventionalism": () =>
    import("./poincare-conventionalism.js").then((m) => m.mountPoincareConventionalismDiagram),
  "weber-domination-ethics": () =>
    import("./weber-domination-ethics.js").then((m) => m.mountWeberDominationEthicsDiagram),
  "epicurus-tetrapharmakos": () =>
    import("./epicurus-tetrapharmakos.js").then((m) => m.mountEpicurusTetrapharmakosDiagram),
  "pascal-wager-finesse": () =>
    import("./pascal-wager-finesse.js").then((m) => m.mountPascalWagerFinesseDiagram),
  "leibniz-monads": () => import("./leibniz-monads.js").then((m) => m.mountLeibnizMonadsDiagram),
  "bacon-idols": () => import("./bacon-idols.js").then((m) => m.mountBaconIdolsDiagram),
  "marx-alienation-praxis": () => import("./marx-alienation-praxis.js").then((m) => m.mountMarxAlienationPraxisDiagram),
  "kierkegaard-stages": () => import("./kierkegaard-stages.js").then((m) => m.mountKierkegaardStagesDiagram),
  "husserl-epoche-noema": () => import("./husserl-epoche-noema.js").then((m) => m.mountHusserlEpocheNoemaDiagram),
};

const mounterCache = new Map();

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
    description: "Linha do tempo interativa ligando as 7 obras de Nietzsche no Codex, da tragédia grega ao Amor Fati.",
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
    id: "plato-socratic-ethics",
    title: "Tetralogia Socrática, Quadrado do Mênon & Górgias",
    workSlug: "fedon",
    workTitle: "Platão · Eutífron, Críton, Fédon, Mênon & Górgias",
    description: "A sequência dramática do julgamento de Sócrates, a demonstração geométrica interativa da reminiscência e o embate contra Cálicles.",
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
    id: "hegel-right-history",
    title: "Eticidade (Sittlichkeit) & Progresso da Liberdade",
    workSlug: "principios-da-filosofia-do-direito",
    workTitle: "Hegel · Filosofia do Direito & Filosofia da História",
    description: "As três esferas da eticidade (Família, Sociedade Civil, Estado) e o arco histórico da liberdade com a Astúcia da Razão.",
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
  {
    id: "smith-sympathy-wealth",
    title: "Simpatia, Espectador Imparcial & Divisão do Trabalho",
    workSlug: "teoria-dos-sentimentos-morais",
    workTitle: "Adam Smith · Sentimentos Morais & Riqueza das Nações",
    description: "Da simpatia imaginativa e do juiz interior à especialização produtiva, troca voluntária e instituições públicas.",
  },
  {
    id: "poincare-conventionalism",
    title: "Convencionalismo, Hipóteses & Invenção Matemática",
    workSlug: "a-ciencia-e-a-hipotese",
    workTitle: "Henri Poincaré · Ciência, Valor & Método",
    description: "Os 3 níveis das hipóteses científicas (convenções, indiferentes e verificáveis) e o ciclo criativo da descoberta matemática.",
  },
  {
    id: "weber-domination-ethics",
    title: "Tipos de Dominação & Ética da Convicção × Responsabilidade",
    workSlug: "a-politica-como-vocacao",
    workTitle: "Max Weber · Vocação Científica, Política & Ética Protestante",
    description: "Dominação tradicional, carismática e racional-legal, mais a tensão complementar entre convicção e responsabilidade.",
  },
  {
    id: "epicurus-tetrapharmakos",
    title: "Tetrapharmakos & Hierarquia dos Desejos",
    workSlug: "carta-a-meneceu",
    workTitle: "Epicuro · Carta a Meneceu & Máximas Principais",
    description: "Os 4 remédios contra o medo e a distinção entre desejos naturais necessários, moderados e vãos.",
  },
  {
    id: "pascal-wager-finesse",
    title: "Geometria × Finura & Matriz da Aposta de Pascal",
    workSlug: "pensamentos-pascal",
    workTitle: "Blaise Pascal · Pensamentos",
    description: "Razão geométrica versus razões do coração, o caniço pensante e a célebre matriz da Aposta.",
  },
  {
    id: "leibniz-monads",
    title: "Mônadas, Harmonia Preestabelecida & Razão Suficiente",
    workSlug: "monadologia",
    workTitle: "G. W. Leibniz · Monadologia & Discurso de Metafísica",
    description: "Substâncias simples sem janelas, sincronia cósmica e o princípio da razão suficiente.",
  },
  {
    id: "bacon-idols",
    title: "Os 4 Ídolos da Mente & Método Indutivo",
    workSlug: "novum-organum",
    workTitle: "Francis Bacon · Novum Organum & Ensaios",
    description: "Os quatro vieses cognitivos — Tribo, Caverna, Foro e Teatro — que bloqueiam a ciência.",
  },
  {
    id: "marx-alienation-praxis",
    title: "As 4 Dimensões da Alienação & Práxis",
    workSlug: "manuscritos-1844",
    workTitle: "Karl Marx · Manuscritos de 1844 & Teses sobre Feuerbach",
    description: "Estranhamento do produto, da atividade, do ser genérico e do outro, mais a virada prática da Tese XI.",
  },
  {
    id: "kierkegaard-stages",
    title: "Os 3 Estádios da Existência",
    workSlug: "temor-e-tremor",
    workTitle: "Søren Kierkegaard · Ou-Ou & Temor e Tremor",
    description: "A passagem não-lógica do estádio estético ao ético e ao salto de fé religioso.",
  },
  {
    id: "husserl-epoche-noema",
    title: "Epoché, Intencionalidade, Noese & Noema",
    workSlug: "ideias-fenomenologia",
    workTitle: "Edmund Husserl · Ciência Rigorosa & Ideias I",
    description: "Suspensão da atitude natural, ato intencional e sentido visado na fenomenologia pura.",
  },
  {
    id: "nietzsche-gay-science",
    title: "Morte de Deus, Eterno Retorno & Amor Fati",
    workSlug: "a-gaia-ciencia",
    workTitle: "Nietzsche · A Gaia Ciência",
    description: "Os três núcleos da edição de 1887: sombras de Deus (§108/§125), teste do Eterno Retorno (§341) e Grande Saúde (§276/§382).",
  },
  {
    id: "wittgenstein-tractatus",
    title: "As 7 Proposições, Teoria Pictórica & o Silêncio",
    workSlug: "tractatus-logico-philosophicus",
    workTitle: "Wittgenstein · Tractatus Logico-Philosophicus",
    description: "Árvore interativa das proposições 1–7, isomorfismo lógico Mundo ↔ Linguagem e fronteira entre Dizer e Mostrar.",
  },
  {
    id: "sextus-pyrrhonism",
    title: "Equipolência, Epoché & os Cinco Tropos de Agripa",
    workSlug: "hipotiposes-pirronicas",
    workTitle: "Sexto Empírico · Hipotiposes Pirrônicas",
    description: "Ciclo terapêutico Isostheneia → Epoché → Ataraxia, os 5 Tropos de Agripa e as três escolas filosóficas (PH I.1–4).",
  },
];

export async function mountDiagram(id, el) {
  const loader = DIAGRAM_LOADERS[id];
  if (!loader || !el) return false;
  try {
    let mounterPromise = mounterCache.get(id);
    if (!mounterPromise) {
      mounterPromise = loader();
      mounterCache.set(id, mounterPromise);
    }
    const mounter = await mounterPromise;
    if (!mounter || !el.isConnected) return false;
    mounter(el);
    return true;
  } catch (err) {
    mounterCache.delete(id);
    console.error(`Falha ao carregar diagrama "${id}":`, err);
    return false;
  }
}

export function mountAllDiagramSlots(rootEl) {
  const tasks = [];
  rootEl.querySelectorAll(".diagram-slot[data-diagram]").forEach((slot) => {
    tasks.push(mountDiagram(slot.dataset.diagram, slot));
  });
  return Promise.all(tasks);
}

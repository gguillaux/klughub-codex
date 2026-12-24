#!/usr/bin/env python3
"""Gera as 6 edições bilíngues comentadas de Friedrich Nietzsche em data/bilingual/<slug>.json
combinando o texto original em Alemão (extraído literalmente de data/sources/<slug>.json)
com tradução didática por IA em PT-BR e notas analíticas."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"

_CACHE: dict[str, list[str]] = {}


def flat_paras(slug: str) -> list[str]:
    if slug not in _CACHE:
        data = json.loads((SOURCES_DIR / f"{slug}.json").read_text(encoding="utf-8"))
        _CACHE[slug] = [p for s in data["sections"] for p in s["paragraphs"]]
    return _CACHE[slug]


def get_para(slug: str, idx: int) -> str:
    return flat_paras(slug)[idx]


def find_para(slug: str, needle: str) -> str:
    low = needle.lower()
    for p in flat_paras(slug):
        if low in p.lower():
            return p
    raise ValueError(f"[{slug}] Parágrafo não encontrado contendo: {needle!r}")


def meta_base(slug: str, title: str, subtitle: str, source_url: str, source_ref: str, license_str: str) -> dict:
    return {
        "slug": slug,
        "title": title,
        "subtitle": subtitle,
        "originalLang": "de",
        "originalLangName": "Alemão",
        "originalSourceLabel": "Alemão (Original · Domínio Público)",
        "originalSourceUrl": source_url,
        "originalLicense": license_str,
        "translationMethod": (
            "Tradução didática por IA (PT-BR) acompanhada do texto original em Alemão "
            "(domínio público) e notas analíticas"
        ),
        "sourceRef": source_ref,
    }


def build_birth_of_tragedy() -> dict:
    slug = "o-nascimento-da-tragedia"
    d = meta_base(
        slug,
        "O Nascimento da Tragédia",
        "Edição Bilíngue Comentada — Trechos Canônicos (1872)",
        "https://www.gutenberg.org/ebooks/7206",
        "Project Gutenberg #7206 (DE) · Ref. EN #51356",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )
    d["sections"] = [
        {
            "id": "tentativa-autocritica",
            "title": "Tentativa de Autocrítica (1886)",
            "stephanus": "Autocrítica, §1",
            "summary": "Catorze anos após a estreia, Nietzsche relê seu próprio livro e formula a pergunta que atravessa toda a sua obra: para que os gregos precisaram da tragédia?",
            "pairs": [
                {
                    "stephanus": "Autocrítica, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Was auch diesem fragwürdigen Buche zu Grunde liegen mag"),
                    "pt": (
                        "Seja o que for que esteja na base deste livro problemático: deve ter sido uma questão de primeira ordem e grande atrativo — e, além disso, uma questão profundamente pessoal. Prova disso é a época em que nasceu, apesar da qual nasceu: o tempo turbulento da guerra franco-prussiana de 1870/71.\n\n"
                        "Enquanto os trovões da batalha de Wörth ressoavam pela Europa, o pensador e amigo de enigmas, a quem coube a paternidade deste livro, sentou-se num recanto dos Alpes, profundamente absorto e enigmático, e escreveu suas reflexões sobre os gregos.\n\n"
                        "E mais tarde perguntaria com audácia: os próprios gregos, os mais bem-sucedidos, mais belos, mais invejados dos humanos — justamente eles precisavam da tragédia? Mais ainda: da arte? Para que serve a arte grega?"
                    ),
                    "note": "Escrito em 1886 como prefácio tardio, este trecho corrige o entusiasmo wagneriano da juventude mas preserva a intuição central: a arte grega não nasceu da serenidade otimista, e sim da necessidade de transfigurar a dor da existência."
                }
            ],
        },
        {
            "id": "apolineo-dionisiaco",
            "title": "A Dualidade Apolíneo × Dionisíaco",
            "stephanus": "§1",
            "summary": "O conceito fundador da estética nietzschiana: o desenvolvimento da arte depende do embate fecundo entre duas pulsões artísticas da natureza.",
            "pairs": [
                {
                    "stephanus": "§1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "die Fortentwickelung der Kunst an die Duplicität"),
                    "pt": (
                        "Teremos ganho muito para a ciência estética quando chegarmos não apenas à compreensão lógica, mas à certeza imediata da intuição de que o desenvolvimento contínuo da arte está ligado à dualidade do apolíneo e do dionisíaco — de modo semelhante a como a geração depende da dualidade dos sexos, em luta perpétua e apenas periodicamente reconciliada.\n\n"
                        "Tomamos esses nomes emprestados dos gregos, que tornam compreensíveis ao observador perspicaz as profundas doutrinas secretas de sua visão artística não por conceitos, mas nas figuras incisivas de seu mundo de deuses.\n\n"
                        "É por meio de suas duas divindades artísticas, Apolo e Dioniso, que se liga nosso reconhecimento de que no mundo grego subsiste uma enorme oposição — em origem e finalidade — entre a arte figurativa (apolínea) e a arte não figurativa da música (dionisíaca): dois impulsos tão diferentes caminham lado a lado até que, por um milagre metafísico da vontade helênica, aparecem emparelhados e geram a obra igualmente dionisíaca e apolínea da tragédia ática."
                    ),
                    "note": "Nietzsche rompe com a imagem clássica de uma Grécia puramente serena e racional. Apolo simboliza medida, forma, escultura e sonho; Dioniso simboliza música, êxtase, dissolução do eu e embriaguez vital. Use o simulador interativo na aba de estudo!"
                }
            ],
        },
        {
            "id": "socratismo-estetico",
            "title": "Eurípides e o Socratismo Estético",
            "stephanus": "§12",
            "summary": "O ataque frontal de Nietzsche a Sócrates: ao exigir que tudo seja consciente e inteligível, o racionalismo socrático teria matado a tragédia grega.",
            "pairs": [
                {
                    "stephanus": "§12",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "dass es Euripides überhaupt nicht gelungen ist"),
                    "pt": (
                        "Se reconhecemos, portanto, que Eurípides não conseguiu fundar o drama apenas sobre o apolíneo — e que sua tendência antidionisíaca se extraviou num naturalismo antiartístico —, aproximamo-nos agora da essência do socratismo estético.\n\n"
                        "Sua lei suprema soa aproximadamente assim: 'tudo tem de ser inteligível para ser belo' — como sentença paralela à afirmação socrática: 'somente o sabedor é virtuoso'. Com esse cânone em mãos, Eurípides mediu cada elemento da tragédia e o corrigiu segundo esse princípio.\n\n"
                        "O novo prólogo explicativo e o recurso ao deus ex machina substituem o mistério trágico vivo: em vez da tensão entre a dor cósmica dionisíaca e a beleza luminosa apolínea, a cena passa a exigir explicação racional completa."
                    ),
                    "note": "Aqui está a ponte direta entre Platão e Nietzsche no Klughub Codex: o mesmo Sócrates celebrado na Apologia como mártir da razão é diagnosticado por Nietzsche como o ponto de virada que baniu o instinto criador dionisíaco da cultura ocidental."
                }
            ],
        },
    ]
    return d


def build_human_all_too_human() -> dict:
    slug = "humano-demasiado-humano"
    d = meta_base(
        slug,
        "Humano, Demasiado Humano",
        "Edição Bilíngue Comentada — Um Livro para Espíritos Livres (1878)",
        "https://www.gutenberg.org/ebooks/7207",
        "Project Gutenberg #7207 (DE) · Ref. EN #38145",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )
    d["sections"] = [
        {
            "id": "quimica-conceitos",
            "title": "Química dos Conceitos e Sentimentos",
            "stephanus": "§1",
            "summary": "Abertura da fase 'espírito livre': em vez de aceitar origens metafísicas milagrosas, Nietzsche propõe investigar historicamente como valores sublimes brotam de impulsos humanos.",
            "pairs": [
                {
                    "stephanus": "§1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Chemie der Begriffe und Empfindungen."),
                    "pt": (
                        "Química dos conceitos e sentimentos. — Os problemas filosóficos retomam agora, em quase todos os pontos, a mesma forma de pergunta que tinham há dois mil anos: como pode algo nascer de seu oposto — por exemplo, o racional do irracional, o sensível do morto, a lógica da ilógica, a contemplação desinteressada do desejo cobiçoso, o altruísmo do egoísmo, a verdade dos erros?\n\n"
                        "A filosofia metafísica facilitava a tarefa negando que um surgisse do outro e atribuindo às coisas tidas como superiores uma origem milagrosa, diretamente do cerne e da essência da 'coisa em si'.\n\n"
                        "Já a filosofia histórica — que não pode mais ser separada da ciência natural — demonstra que não existem opostos absolutos, mas apenas sublimações: tudo o que precisamos é de uma química das representações e sentimentos morais, religiosos e estéticos."
                    ),
                    "note": "Ruptura radical com Platão e Schopenhauer! Em vez de postular um mundo das Formas separado, Nietzsche propõe uma análise quase científica e histórica da gênese dos valores."
                }
            ],
        },
        {
            "id": "erro-hereditario",
            "title": "O Erro Hereditário dos Filósofos",
            "stephanus": "§2",
            "summary": "A crítica nietzschiana ao essencialismo: não existe um 'ser humano eterno' — tudo o que pensamos e sentimos tornou-se o que é no tempo.",
            "pairs": [
                {
                    "stephanus": "§2",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Erbfehler der Philosophen."),
                    "pt": (
                        "Erro hereditário dos filósofos. — Todos os filósofos padecem do mesmo erro: partem do ser humano atual e acreditam alcançar a meta por meio de uma análise dele. Involuntariamente, paira-lhes diante dos olhos 'o ser humano' como uma verdade eterna, algo constante em meio a todo turbilhão, uma medida segura das coisas.\n\n"
                        "Mas tudo o que o filósofo enuncia sobre o homem não passa, no fundo, de um testemunho sobre o homem de um período muito restrito de tempo. A falta de sentido histórico é o erro hereditário de todos os filósofos.\n\n"
                        "Não existem fatos eternos, assim como não existem verdades absolutas. — Por isso, daqui em diante, faz-se necessário o filosofar histórico e, com ele, a virtude da modéstia."
                    ),
                    "note": "Uma das formulações mais claras do método histórico-genealógico de Nietzsche: desnaturalizar o que parece óbvio e eterno mostrando sua construção no tempo."
                }
            ],
        },
        {
            "id": "o-andarilho",
            "title": "O Andarilho e a Filosofia da Manhã",
            "stephanus": "§638",
            "summary": "A bela conclusão do primeiro volume: quem conquista liberdade da razão vive como um andarilho — não em busca de um destino final único, mas atento às surpresas da estrada.",
            "pairs": [
                {
                    "stephanus": "§638",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Der Wanderer."),
                    "pt": (
                        "O andarilho. — Quem alcançou ao menos em certa medida a liberdade da razão não pode sentir-se sobre a terra senão como um andarilho — embora não como um viajante rumo a um objetivo último, pois este não existe. Mas ele certamente quer observar bem e manter os olhos abertos para tudo o que realmente se passa no mundo.\n\n"
                        "Tal homem passará por noites escuras e horas amargas no deserto; mas então virão as manhãs alegres de outras paragens e de outros dias — quando, ainda sob a bruma matinal, verá as musas passarem dançando pelos montes.\n\n"
                        "E mais tarde, quando passear tranquilamente sob o sol da manhã, cairão ao seu redor todas as boas e claras coisas — presentes daqueles espíritos livres que habitam montanhas, florestas e solidões: eles buscam a filosofia da manhã."
                    ),
                    "note": "A metáfora do 'andarilho' (Wanderer) sintetiza o ethos do espírito livre: abandonar a nostalgia de dogmas definitivos em favor da curiosidade, da leveza e da lucidez experimental."
                }
            ],
        },
    ]
    return d


def build_zarathustra() -> dict:
    slug = "assim-falou-zaratustra"
    d = meta_base(
        slug,
        "Assim Falou Zaratustra",
        "Edição Bilíngue Comentada — Um Livro para Todos e para Ninguém (1883–1885)",
        "https://www.gutenberg.org/ebooks/7205",
        "Project Gutenberg #7205 (DE) · Ref. EN #1998",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )
    d["sections"] = [
        {
            "id": "ubermensch",
            "title": "Prólogo: Eu vos ensino o Além-do-Homem",
            "stephanus": "Prólogo, §3",
            "summary": "Descendo de sua montanha após dez anos de solidão, Zaratustra anuncia na praça do mercado a superação do humano atual.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §3",
                    "speaker": "Zaratustra",
                    "original": find_para(slug, "Ich lehre euch den Übermenschen."),
                    "pt": "Eu vos ensino o Além-do-Homem (Übermensch). O homem é algo que deve ser superado. Que fizestes para superá-lo?",
                    "note": "O termo alemão Übermensch (frequentemente traduzido como 'super-homem' ou 'além-do-homem') nada tem a ver com superioridade biológica ou heróis de quadrinhos: designa um ideal criador de sentido próprio após o ocaso dos valores absolutos tradicionais."
                }
            ],
        },
        {
            "id": "tres-metamorfoses",
            "title": "Das Três Metamorfoses do Espírito",
            "stephanus": "Parte I, §1",
            "summary": "Uma das alegorias mais famosas da filosofia moderna: como o espírito passa do peso do dever (Camelo) para a recusa (Leão) até a criação inocente (Criança).",
            "pairs": [
                {
                    "stephanus": "Parte I, §1",
                    "speaker": "Zaratustra",
                    "original": find_para(slug, "Drei Verwandlungen nenne ich euch des Geistes"),
                    "pt": "Três metamorfoses vos nomeio do espírito: como o espírito se torna camelo, e o camelo leão, e o leão, por fim, criança.",
                    "note": "Veja o diagrama interativo das Três Metamorfoses na aba de estudo! Cada figura representa uma relação com os valores: carregar (Camelo), destruir o 'Tu deves' (Leão) e criar o 'Eu quero' / 'Sagrado dizer-sim' (Criança)."
                },
                {
                    "stephanus": "Parte I, §1",
                    "speaker": "Zaratustra",
                    "original": find_para(slug, "Unschuld ist das Kind und Vergessen"),
                    "pt": "Inocência é a criança, e esquecimento; um novo começo, um jogo, uma roda que gira por si mesma, um primeiro movimento, um sagrado dizer-sim.",
                    "note": "O leão conquista a liberdade ('não'), mas não pode criar novos valores. Apenas a criança — com sua inocência criativa e capacidade de brincar sem ressentimento — inaugura um novo mundo."
                },
            ],
        },
        {
            "id": "desprezadores-corpo",
            "title": "Dos Desprezadores do Corpo",
            "stephanus": "Parte I, §4",
            "summary": "Inversão direta do dualismo platônico: o corpo não é a prisão da alma, mas a própria 'grande razão'.",
            "pairs": [
                {
                    "stephanus": "Parte I, §4",
                    "speaker": "Zaratustra",
                    "original": find_para(slug, "Aber der Erwachte, der Wissende sagt"),
                    "pt": "Mas o desperto, o sabedor, diz: corpo sou eu por inteiro, e nada além disso; e alma é apenas uma palavra para algo no corpo.",
                    "note": "Compare diretamente com o Fedro e A República de Platão: lá a alma imortal conduz o corpo mortal; aqui Zaratustra afirma que a consciência e o 'eu' são instrumentos da grande inteligência fisiológica do corpo."
                }
            ],
        },
        {
            "id": "ultimo-homem",
            "title": "O Último Homem",
            "stephanus": "Prólogo, §5",
            "summary": "A sátira mordaz de Nietzsche ao conformismo confortável que evita todo risco, tragédia e grandeza criadora.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §5",
                    "speaker": "Zaratustra",
                    "original": find_para(slug, "Wir haben das Glück erfunden"),
                    "pt": "“Nós inventamos a felicidade” — dizem os últimos homens, e piscam os olhos.",
                    "note": "O 'último homem' é a figura mais profética de Nietzsche: uma sociedade anestesiada por conforto, entretenimento superficial e aversão a qualquer conflito interior — incapaz de gestar 'uma estrela dançante'."
                }
            ],
        },
    ]
    return d


def build_beyond_good_and_evil() -> dict:
    slug = "alem-do-bem-e-do-mal"
    d = meta_base(
        slug,
        "Além do Bem e do Mal",
        "Edição Bilíngue Comentada — Prelúdio a uma Filosofia do Futuro (1886)",
        "https://www.gutenberg.org/ebooks/7204",
        "Project Gutenberg #7204 (DE) · Ref. EN #4363",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )
    d["sections"] = [
        {
            "id": "vontade-verdade",
            "title": "Os Preconceitos dos Filósofos e a Vontade de Verdade",
            "stephanus": "§1",
            "summary": "A abertura desconcertante: Nietzsche não pergunta apenas 'o que é verdade?', mas o que em nós quer a verdade — e por que não preferimos a incerteza.",
            "pairs": [
                {
                    "stephanus": "§1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Der Wille zur Wahrheit, der uns noch zu manchem Wagnisse"),
                    "pt": (
                        "A vontade de verdade, que ainda nos seduzirá a muitas ousadias — essa célebre veracidade da qual todos os filósofos falaram até agora com reverência —: que perguntas essa vontade de verdade já não nos colocou!\n\n"
                        "Que perguntas estranhas, perversas, problemáticas! É já uma longa história — e, no entanto, parece ter apenas começado. Quem é, propriamente, o que em nós aspira 'à verdade'?\n\n"
                        "Suponhamos que queiramos a verdade: por que não, antes, a não-verdade? E a incerteza? Mesmo a ignorância? O problema do valor da verdade pôs-se diante de nós — ou fomos nós que nos pusemos diante do problema? Quem é aqui Édipo? Quem é a Esfinge?"
                    ),
                    "note": "A pergunta que desmonta dois milênios de dogmatismo: antes de pressupor que a verdade é sempre o bem supremo, é preciso questionar o seu valor para a vida."
                }
            ],
        },
        {
            "id": "abismo",
            "title": "O Aforismo do Abismo",
            "stephanus": "§146",
            "summary": "Um dos aforismos mais citados da história da filosofia sobre o risco psicológico de combater aquilo que desprezamos.",
            "pairs": [
                {
                    "stephanus": "§146",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Wer mit Ungeheuern kämpft"),
                    "pt": "Quem luta com monstros deve acautelar-se para não se tornar também um monstro. E quando olhas por muito tempo para um abismo, o abismo também olha para dentro de ti.",
                    "note": "Uma advertência lúcida contra o fanatismo crítico: enfrentar ilusões, tiranias ou dogmas exige cuidado extremo para não reproduzir a própria lógica destrutiva do adversário."
                }
            ],
        },
        {
            "id": "senhores-escravos",
            "title": "Moral dos Senhores e Moral dos Escravos",
            "stephanus": "§260",
            "summary": "A distinção tipológica que prepara a Genealogia da Moral: duas gramáticas opostas de julgar o valor da ação humana.",
            "pairs": [
                {
                    "stephanus": "§260",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Bei einer Wanderung durch die vielen feineren und gröberen Moralen"),
                    "pt": (
                        "Numa caminhada pelas muitas morais mais sutis e mais grosseiras que até hoje reinaram ou ainda reinam sobre a terra, encontrei certos traços retornando regularmente e ligados entre si: até que enfim se revelaram a mim dois tipos fundamentais — e uma diferença básica saltou aos olhos.\n\n"
                        "Existe uma moral dos senhores e uma moral dos escravos; acrescento imediatamente que, em todas as culturas superiores e mais mescladas, aparecem também tentativas de mediação entre ambas, e com maior frequência a sua confusão e mútuo mal-entendido.\n\n"
                        "Na primeira, os valores nascem da afirmação orgulhosa da própria plenitude (bom = nobre; ruim = vulgar). Na segunda, nascem do olhar ressentido e defensivo contra o forte (mau = perigoso/poderoso; bom = inofensivo/paciente)."
                    ),
                    "note": "Nietzsche não faz apologia política literal da escravidão nem da aristocracia de sangue: ele descreve duas atitudes psicológicas perante a vida — a afirmação criadora ativa e a reação defensiva passiva."
                }
            ],
        },
    ]
    return d


def build_genealogy() -> dict:
    slug = "genealogia-da-moral"
    d = meta_base(
        slug,
        "Genealogia da Moral",
        "Edição Bilíngue Comentada — Uma Polêmica (1887)",
        "https://www.nietzschesource.org/eKGWB/GM",
        "Nietzsche Source (eKGWB/GM · DE) & Ref. EN Gutenberg #52319",
        "Domínio Público (texto de 1887) · Edição digital Nietzsche Source (eKGWB)",
    )
    d["sections"] = [
        {
            "id": "vorrede",
            "title": "Prólogo: Desconhecemo-nos a nós mesmos",
            "stephanus": "Prólogo, §1",
            "summary": "A abertura brilhante sobre nossa ignorância a respeito do que realmente move nossos juízos morais.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Wir sind uns unbekannt, wir Erkennenden"),
                    "pt": (
                        "Desconhecemo-nos a nós mesmos, nós que buscamos o conhecimento, nós mesmos para nós mesmos: isso tem sua boa razão. Nunca nos procuramos — como haveria de acontecer que um dia nos encontrássemos?\n\n"
                        "Com razão se disse: 'onde está o vosso tesouro, aí está também o vosso coração'. Nosso tesouro está onde se encontram as colmeias do nosso conhecimento: vivemos como abelhas recolhendo mel para o espírito.\n\n"
                        "Por isso, permanecemos necessariamente estranhos a nós mesmos, não nos compreendemos, temos de nos confundir com outros — para nós vale para sempre a sentença: 'Cada um é para si mesmo o mais distante'."
                    ),
                    "note": "Uma inversão irônica do 'Conhece-te a ti mesmo' socrático: nossa atenção voltada para o mundo e para os valores herdados frequentemente esconde os impulsos inconscientes que operam dentro de nós."
                }
            ],
        },
        {
            "id": "ressentimento",
            "title": "Dissertação I: A Rebelião Escrava e o Ressentimento",
            "stephanus": "Dissertação I, §10",
            "summary": "O coração da Primeira Dissertação: como o ressentimento torna-se criador de valores invertendo o par 'bom/ruim' em 'bom/mau'.",
            "pairs": [
                {
                    "stephanus": "Dissertação I, §10",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Der Sklavenaufstand in der Moral beginnt damit"),
                    "pt": (
                        "A rebelião escrava na moral começa quando o próprio ressentimento se torna criador e gera valores: o ressentimento daqueles seres aos quais a verdadeira reação — a do ato — é negada, e que se indenizam apenas por uma vingança imaginária.\n\n"
                        "Enquanto toda moral nobre brota de um triunfante dizer-sim a si mesma, a moral escrava diz desde logo 'não' a um 'fora', a um 'outro', a um 'não-eu': e esse 'não' é o seu ato criador.\n\n"
                        "Essa inversão do olhar que avalia — esse direcionamento necessário para fora em vez de para si — pertence exatamente ao ressentimento: para nascer, a moral escrava precisa sempre primeiro de um mundo oposto e exterior; precisa, falando fisiologicamente, de estímulos externos para poder sequer agir — sua ação é, no fundo, reação."
                    ),
                    "note": "O conceito de Ressentimento (em francês mesmo no texto alemão!) é uma das maiores contribuições da psicologia filosófica: quando não conseguimos agir diretamente, fabricamos uma moral que transforma nossa impotência em 'bondade' e a força alheia em 'maldade'."
                }
            ],
        },
        {
            "id": "animal-prometer",
            "title": "Dissertação II: O Animal que Pode Prometer",
            "stephanus": "Dissertação II, §1",
            "summary": "A investigação da memória moral, da culpa (Schuld, que em alemão significa também 'dívida') e da má consciência.",
            "pairs": [
                {
                    "stephanus": "Dissertação II, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Ein Thier heranzüchten, das versprechen darf"),
                    "pt": (
                        "Criar um animal que tenha o direito de prometer — não é justamente essa a tarefa paradoxal que a natureza se impôs em relação ao ser humano? Não é esse o verdadeiro problema do homem?\n\n"
                        "Para poder prometer o futuro e responder por si mesmo, o ser humano precisou primeiro aprender a se tornar calculável, regular e necessário — não apenas diante dos outros, mas diante de sua própria consciência.\n\n"
                        "O esquecimento ativo é uma força salutar que nos permite viver o presente; a memória moral foi gravada a ferro e fogo na espécie para fundar a responsabilidade social e o indivíduo soberano."
                    ),
                    "note": "Nietzsche faz uma ponte brilhante entre ética, economia e psicologia: a palavra alemã Schuld significa ao mesmo tempo 'culpa' e 'dívida'. A consciência moral nasce da relação credor/devedor!"
                }
            ],
        },
        {
            "id": "ideal-ascetico",
            "title": "Dissertação III: O Que Significam os Ideais Ascéticos?",
            "stephanus": "Dissertação III, §28",
            "summary": "O desfecho magistral do livro: por que o ser humano se apega até mesmo ao sofrimento e ao nada — desde que receba um sentido.",
            "pairs": [
                {
                    "us": True,
                    "stephanus": "Dissertação III, §28",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Sieht man vom asketischen Ideale ab"),
                    "pt": (
                        "Se abstrairmos do ideal ascético, o ser humano — o animal homem — não teve até agora sentido algum. Sua existência na terra não continha finalidade alguma; 'para que o homem, afinal?' era uma pergunta sem resposta.\n\n"
                        "O sofrimento em si não era o grande problema do homem, mas sim o fato de faltar resposta ao grito da pergunta: 'para que sofrer?'. O ideal ascético ofereceu um sentido — mesmo que fosse um sentido voltado contra a própria vida terrena.\n\n"
                        "Pois a vontade humana tem horror ao vácuo: ela precisa de uma meta — e, para dizê-lo ainda no final como disse no início: o homem prefere querer o nada a não querer."
                    ),
                    "note": "Uma das frases mais penetrantes de toda a filosofia moderna: o niilismo passivo é mais insuportável do que a dor. O ideal ascético venceu historicamente porque salvou a vontade humana da falta de propósito — ainda que cobrando o preço da negação do corpo e dos instintos."
                }
            ],
        },
    ]
    # Remove chave auxiliar acidental
    d["sections"][3]["pairs"][0].pop("us", None)
    return d


def build_ecce_homo() -> dict:
    slug = "ecce-homo"
    d = meta_base(
        slug,
        "Ecce Homo",
        "Edição Bilíngue Comentada — Como se Torna o que se É (1888)",
        "https://www.gutenberg.org/ebooks/7202",
        "Project Gutenberg #7202 (DE) · Ref. EN #52190",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )
    d["sections"] = [
        {
            "id": "vorwort",
            "title": "Prólogo: Não me confundais!",
            "stephanus": "Prólogo, §1",
            "summary": "Escrito poucos meses antes do colapso de 1889, Ecce Homo é uma autobiografia filosófica audaciosa, irônica e dramática.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "In Voraussicht, dass ich über Kurzem"),
                    "pt": (
                        "Prevendo que em breve terei de apresentar à humanidade a mais pesada exigência que já lhe foi feita, parece-me indispensável dizer quem eu sou. No fundo, já deveriam sabê-lo: pois não me deixei 'sem testemunho'.\n\n"
                        "A desproporção, porém, entre a grandeza da minha tarefa e a pequenez dos meus contemporâneos manifestou-se no fato de que não me ouviram — nem sequer me viram. Vivo sobre o meu próprio crédito; talvez seja apenas um preconceito que eu viva?\n\n"
                        "Por isso, em meio a uma época de falsidades, o orgulho dos meus instintos me impele a dizer com clareza: Ouvi-me! Pois eu sou este e aquele. Sobretudo, não me confundais!"
                    ),
                    "note": "Ecce Homo tem uma tensão literária única: mistura autoironia teatral ('Por que escrevo livros tão bons') com lucidez crítica sobre o próprio impacto histórico."
                }
            ],
        },
        {
            "id": "amor-fati",
            "title": "Por Que Sou Tão Inteligente: Amor Fati",
            "stephanus": "Inteligente, §10",
            "summary": "A fórmula máxima de afirmação da existência em Nietzsche: não apenas suportar o necessário, mas amá-lo.",
            "pairs": [
                {
                    "stephanus": "Inteligente, §10",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Meine Formel für die Grösse am Menschen"),
                    "pt": (
                        "A minha fórmula para a grandeza no ser humano é o amor fati: nada querer de diferente, nem para a frente, nem para trás, nem por toda a eternidade.\n\n"
                        "Não apenas suportar o necessário, menos ainda ocultá-lo — todo idealismo é mendacidade diante do necessário —, mas amá-lo."
                    ),
                    "note": "Atenção: o trecho completo de Ecce Homo aborda também nutrição, clima e recreação; aqui isolamos a célebre definição final de Amor Fati (em latim no original!), que resume a ética nietzschiana da aceitação afirmativa do destino."
                }
            ],
        },
        {
            "id": "destino",
            "title": "Por Que Sou Um Destino",
            "stephanus": "Destino, §1",
            "summary": "O capítulo derradeiro em que Nietzsche se vê como dinamite cultural e divisor de águas da história ocidental.",
            "pairs": [
                {
                    "stephanus": "Destino, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Ich kenne mein Loos."),
                    "pt": (
                        "Conheço o meu destino. Um dia se ligará ao meu nome a lembrança de algo monstruoso — de uma crise como jamais houve sobre a terra, da mais profunda colisão de consciência, de uma decisão conjurada contra tudo o que até então fora acreditado, exigido e santificado.\n\n"
                        "Eu não sou um homem; sou dinamite. — E, com tudo isso, nada há em mim de fundador de religiões: as religiões são assunto da plebe; preciso lavar as mãos depois de ter contato com pessoas religiosas.\n\n"
                        "Não quero 'crentes', creio que sou malicioso demais para isso; não creio em mim mesmo. Tenho um medo terrível de que um dia me declarem santo. Não quero ser santo — antes ser um bufão."
                    ),
                    "note": "Ironia trágica e fascinante: um autor que se declarava 'dinamite' e implorava 'não quero crentes, tenho medo de ser declarado santo' — avisando o leitor moderno contra leituras dogmáticas ou fanáticas de sua obra."
                }
            ],
        },
    ]
    # Para Amor Fati usamos recorte exato do final de Klug §10 para corresponder fielmente ao PT-BR
    amorfati_full = find_para(slug, "Meine Formel für die Grösse am Menschen")
    start_af = amorfati_full.find("Meine Formel für die Grösse")
    if start_af != -1:
        d["sections"][1]["pairs"][0]["original"] = amorfati_full[start_af:].strip()
    return d


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        build_birth_of_tragedy,
        build_human_all_too_human,
        build_zarathustra,
        build_beyond_good_and_evil,
        build_genealogy,
        build_ecce_homo,
    ]
    for b in builders:
        data = b()
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name}: {len(data['sections'])} seções, {total} pares bilíngues (Alemão + PT-BR)")


if __name__ == "__main__":
    main()

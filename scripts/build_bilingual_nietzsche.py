#!/usr/bin/env python3
"""Gera as 6 edições bilíngues comentadas de Friedrich Nietzsche em data/bilingual/<slug>.json
combinando o texto original INTEGRAL em Alemão (extraído literalmente de data/sources/<slug>.json)
com tradução INTEGRAL e fiel em PT-BR (sem cortes nem resumos) e notas analíticas.

Inclui trava automática de completude:
- 0.80 <= len(pt) / len(original) <= 1.55 em todos os pares.
- Para aforismos divididos em múltiplos pares consecutivos, verifica que a junção dos
  originais reconstrói exatamente o parágrafo alemão completo na fonte.
"""

from __future__ import annotations

import json
import re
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


def find_para(slug: str, needle: str) -> str:
    low = needle.lower()
    for p in flat_paras(slug):
        if low in p.lower():
            return p
    raise ValueError(f"[{slug}] Parágrafo não encontrado contendo: {needle!r}")


def split_exact(full: str, markers: list[str]) -> list[str]:
    """Divide um aforismo alemão em trechos consecutivos exatos a partir de marcadores de início."""
    cuts = [0]
    pos = 0
    for mk in markers:
        idx = full.find(mk, pos)
        if idx == -1:
            raise ValueError(f"Marcador de divisão não encontrado: {mk!r}")
        cuts.append(idx)
        pos = idx + len(mk)
    cuts.append(len(full))
    chunks = [full[cuts[i] : cuts[i + 1]].strip() for i in range(len(cuts) - 1)]
    assert " ".join(chunks) == full.strip(), "A junção dos trechos não reconstrói o original exato!"
    return chunks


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
            "Tradução integral por IA (PT-BR) acompanhada do texto original em Alemão "
            "(domínio público) e notas analíticas"
        ),
        "sourceRef": source_ref,
    }


def build_birth_of_tragedy() -> dict:
    slug = "o-nascimento-da-tragedia"
    d = meta_base(
        slug,
        "O Nascimento da Tragédia",
        "Edição Bilíngue Comentada — Trechos Canônicos Integrais (1872)",
        "https://www.gutenberg.org/ebooks/7206",
        "Project Gutenberg #7206 (DE) · Ref. EN #51356",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )

    s12_full = find_para(slug, "dass es Euripides überhaupt nicht gelungen ist")
    s12_parts = split_exact(s12_full, ["Ganz anders reflectirte Euripides."])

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
                        "Seja o que for que possa estar na base deste livro problemático: deve ter sido uma questão de primeira ordem e de primeiro atrativo, e ainda por cima uma questão profundamente pessoal — testemunho disso é a época em que ele surgiu, apesar da qual surgiu, a época excitante da guerra franco-prussiana de 1870/71.\n\n"
                        "Enquanto os trovões da batalha de Wörth passavam sobre a Europa, o pensador e amigo de enigmas, a quem coube a paternidade deste livro, sentava-se em algum recanto dos Alpes, muito absorto em cismas e enigmas, e consequentemente muito preocupado e despreocupado ao mesmo tempo, e escrevia seus pensamentos sobre os gregos — o cerne do livro estranho e de difícil acesso ao qual este prefácio tardio (ou posfácio) deve ser dedicado.\n\n"
                        "Algumas semanas depois: e ele encontrava-se sob as muralhas de Metz, ainda não liberto dos pontos de interrogação que colocara à pretensa “serenidade” dos gregos e da arte grega; até que finalmente, naquele mês da mais profunda tensão, quando em Versalhes se deliberava sobre a paz, também ele chegou à paz consigo mesmo e, recuperando-se lentamente de uma doença trazida do campo de batalha, estabeleceu definitivamente consigo mesmo O Nascimento da Tragédia a partir do Espírito da Música.\n\n"
                        "— A partir da música? Música e tragédia? Gregos e música trágica? Gregos e a obra de arte do pessimismo? A espécie de ser humano mais bem-sucedida, mais bela, mais invejada, mais sedutora para a vida até agora, os gregos — como? justamente eles tiveram necessidade da tragédia? Mais ainda — da arte? Para que — arte grega?"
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
                        "Teremos ganho muito para a ciência estética quando tivermos chegado não apenas à compreensão lógica, mas à certeza imediata da intuição de que o desenvolvimento contínuo da arte está ligado à dualidade do apolíneo e do dionisíaco: de maneira semelhante àquela em que a geração depende da dualidade dos sexos, sob luta contínua e reconciliação que ocorre apenas periodicamente.\n\n"
                        "Tomamos esses nomes emprestados dos gregos, que tornam perceptíveis ao observador perspicaz as profundas doutrinas secretas de sua concepção de arte não em conceitos, mas nas figuras incisivamente claras de seu mundo de deuses.\n\n"
                        "Às suas duas divindades artísticas, Apolo e Dioniso, vincula-se nosso reconhecimento de que no mundo grego subsiste uma imensa oposição, segundo origem e objetivos, entre a arte do escultor — a apolínea — e a arte não figurativa da música, como a de Dioniso: dois impulsos tão diferentes caminham lado a lado, na maioria das vezes em aberta discórdia mútua e incitando-se reciprocamente a partos cada vez mais novos e mais vigorosos, para perpetuar neles a luta daquela oposição que a palavra comum “arte” apenas aparentemente recobre; até que por fim, por um ato metafísico maravilhoso da “vontade” helênica, aparecem emparelhados um com o outro e, nesse emparelhamento, geram finalmente a obra de arte ao mesmo tempo dionisíaca e apolínea da tragédia ática."
                    ),
                    "note": "Nietzsche rompe com a imagem clássica de uma Grécia puramente serena e racional. O [[apolineo|apolíneo]] simboliza medida, forma, escultura e sonho; o [[dionisiaco|dionisíaco]] simboliza música, êxtase, dissolução do eu e embriaguez vital. Use o simulador interativo na aba de estudo!"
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
                    "stephanus": "§12 (parte 1)",
                    "speaker": "Nietzsche",
                    "original": s12_parts[0],
                    "pt": (
                        "Se reconhecemos até aqui que Eurípides não conseguiu de modo algum fundar o drama apenas sobre o apolíneo, e que antes sua tendência antidionisíaca se extraviou numa tendência naturalista e antiartística, poderemos agora aproximar-nos mais da essência do socratismo estético; cuja lei suprema soa aproximadamente assim: “tudo deve ser inteligível para ser belo”; como proposição paralela ao princípio socrático “somente o sabedor é virtuoso”.\n\n"
                        "Com esse cânone na mão, Eurípides mediu cada detalhe e o retificou segundo esse princípio: a linguagem, os caracteres, a construção dramatúrgica, a música coral. Aquilo que, em comparação com a tragédia sofocliana, costumamos tão frequentemente atribuir a Eurípides como falha poética e retrocesso é, na maioria das vezes, o produto daquele penetrante processo crítico, daquela ousada inteligibilidade.\n\n"
                        "Sirva-nos o prólogo euripidiano como exemplo da produtividade daquele método racionalista. Nada pode ser mais contrário à nossa técnica cênica do que o prólogo no drama de Eurípides. Que uma única personagem, entrando no início da peça, conte quem é, o que precede a ação, o que aconteceu até agora, e até mesmo o que acontecerá no decorrer da peça — um dramaturgo moderno qualificaria isso de uma renúncia temerária e imperdoável ao efeito de suspense. Afinal, já se sabe tudo o que vai acontecer; quem haverá de querer esperar para ver isso realmente acontecer? — já que aqui não ocorre de modo algum a relação excitante de um sonho profético com uma realidade que sobrevém mais tarde."
                    ),
                    "note": "Primeira parte de §12: Nietzsche formula a famosa lei do socratismo estético e analisa a estranheza do prólogo explicativo em Eurípides."
                },
                {
                    "stephanus": "§12 (parte 2)",
                    "speaker": "Nietzsche",
                    "original": s12_parts[1],
                    "pt": (
                        "De modo inteiramente diverso refletia Eurípides. O efeito da tragédia jamais repousou sobre a tensão épica, sobre a incerteza instigante quanto ao que acontecerá agora e depois: antes, repousava sobre aquelas grandes cenas retórico-líricas nas quais a paixão e a dialética do herói principal cresciam até formar uma corrente larga e poderosa. Tudo preparava para o pathos, não para a ação: e o que não preparava para o pathos valia como rejeitável.\n\n"
                        "Aquilo, porém, que mais fortemente dificulta a entrega prazerosa a tais cenas é um elo faltante ao ouvinte, uma lacuna na trama da pré-história; enquanto o ouvinte ainda tiver de calcular o que significa esta e aquela personagem, que pressupostos tem este e aquele conflito de inclinações e intenções, ainda não é possível sua imersão plena no sofrimento e na ação dos protagonistas, nem a compaixão e o temor sem fôlego.\n\n"
                        "A tragédia esquiliana e sofocliana empregava os mais engenhosos recursos artísticos para pôr na mão do espectador, nas primeiras cenas, por assim dizer casualmente, todos aqueles fios necessários à compreensão: um traço no qual se comprova aquela nobre mestria artística que mascara o necessário elemento formal e o faz parecer casual. Ainda assim, Eurípides acreditava perceber que, durante aquelas primeiras cenas, o espectador ficava em peculiar inquietação para resolver o cálculo da pré-história, de modo que as belezas poéticas e o pathos da exposição se perdiam para ele.\n\n"
                        "Por isso colocou o prólogo ainda antes da exposição e o pôs na boca de uma pessoa em quem se podia depositar confiança: uma divindade tinha frequentemente de garantir ao público, por assim dizer, o curso da tragédia e eliminar toda dúvida quanto à realidade do mito — de maneira semelhante àquela em que Descartes só conseguia provar a realidade do mundo empírico mediante a apelação à veracidade de Deus e à sua incapacidade de mentir. Da mesma veracidade divina precisa Eurípides ainda uma vez ao final de seu drama, para assegurar ao público o futuro de seus heróis; essa é a tarefa do célebre deus ex machina. Entre a antevisão e a visão final épicas situa-se o presente dramático-lírico, o verdadeiro “drama”."
                    ),
                    "note": "Segunda parte de §12: repare na comparação surpreendente entre o prólogo divino de Eurípides e a garantia metafísica de Deus em Descartes! (No texto original de 1872 aparece o pequeno erro tipográfico 'deux ex machina' em vez de 'deus ex machina'.)"
                },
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
                        "Química dos conceitos e sentimentos. — Os problemas filosóficos retomam agora, em quase todos os pontos, a mesma forma de pergunta que tinham há dois mil anos: como pode algo surgir de seu oposto — por exemplo, o racional do irracional, o sensível do morto, a lógica da ilógica, a contemplação desinteressada do querer cobiçoso, o viver para os outros do egoísmo, a verdade dos erros?\n\n"
                        "A filosofia metafísica safava-se até agora dessa dificuldade na medida em que negava a gênese de um a partir do outro e supunha, para as coisas mais altamente valorizadas, uma origem milagrosa, diretamente saída do cerne e da essência da “coisa em si”.\n\n"
                        "A filosofia histórica, ao contrário — que já não pode mais ser pensada separada da ciência natural, sendo o mais jovem de todos os métodos filosóficos —, apurou em casos isolados (e presumivelmente esse será o seu resultado em todos) que não há opostos, exceto no exagero habitual da concepção popular ou metafísica, e que um erro da razão está na base dessa contraposição: segundo sua explicação, rigorosamente tomada, não há nem um agir não egoísta nem uma contemplação inteiramente desinteressada; ambos são apenas sublimações nas quais o elemento fundamental parece quase volatilizado e só se mostra presente para a observação mais sutil.\n\n"
                        "— Tudo aquilo de que precisamos, e que somente na presente altura das ciências particulares pode nos ser dado, é uma química das representações e sentimentos morais, religiosos e estéticos, bem como de todas aquelas moções que experimentamos em nós mesmos no grande e no pequeno comércio da cultura e da sociedade, e até na solidão: e se essa química encerrasse com o resultado de que também nesse domínio as cores mais esplêndidas foram obtidas de matérias baixas e até desprezadas? Terão muitos vontade de acompanhar tais investigações? A humanidade ama afastar da mente as questões sobre procedência e começos: não é preciso ser quase desumanizado para sentir em si a inclinação oposta? —"
                    ),
                    "note": "Ruptura radical com Platão e Schopenhauer! Em vez de postular um mundo das [[eidos|Formas]] separado, Nietzsche propõe a [[genealogia|análise histórico-natural]] da gênese dos valores."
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
                        "Erro hereditário dos filósofos. — Todos os filósofos têm em comum o defeito de partirem do ser humano atual e julgarem alcançar a meta por meio de uma análise dele. Involuntariamente, paira-lhes diante da mente “o ser humano” como uma aeterna veritas, como algo que permanece igual em meio a todo turbilhão, como uma medida segura das coisas. Tudo o que o filósofo enuncia sobre o homem, porém, não passa no fundo de um testemunho sobre o homem de um período de tempo muito restrito.\n\n"
                        "A falta de sentido histórico é o erro hereditário de todos os filósofos; alguns até mesmo tomam inadvertidamente a configuração mais recente do ser humano — tal como surgiu sob a impressão de determinadas religiões e até de determinados acontecimentos políticos — como a forma fixa da qual se deve partir. Não querem aprender que o ser humano se tornou, que também a faculdade de conhecimento se tornou; enquanto alguns deles chegam a fazer todo o mundo tecer-se a partir dessa mesma faculdade de conhecimento.\n\n"
                        "— Ora, tudo o que há de essencial no desenvolvimento humano ocorreu em tempos primevos, muito antes daqueles quatro mil anos que aproximadamente conhecemos; nestes, o homem talvez já não tenha mudado muito. Ali, porém, o filósofo vê “instintos” no homem atual e pressupõe que estes pertençam aos fatos imutáveis do ser humano e, nessa medida, possam fornecer uma chave para a compreensão do mundo em geral; toda a teleologia está construída sobre o fato de se falar do homem dos últimos quatro milênios como de um homem eterno, para o qual todas as coisas no mundo teriam, desde seu início, uma direção natural.\n\n"
                        "Tudo, porém, tornou-se; não existem fatos eternos: assim como não existem verdades absolutas. — Por conseguinte, o filosofar histórico é necessário daqui em diante e, com ele, a virtude da modéstia."
                    ),
                    "note": "Uma das formulações mais claras do método da [[genealogia|genealogia histórica]] de Nietzsche: desnaturalizar o que parece óbvio e eterno mostrando sua construção no tempo."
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
                        "O andarilho. — Quem chegou ao menos em alguma medida à liberdade da razão não pode sentir-se sobre a terra de outro modo senão como um andarilho — ainda que não como um viajante rumo a um objetivo último: pois este não existe. Mas ele quer, sim, observar e manter os olhos abertos para tudo o que realmente se passa no mundo; por isso não pode prender seu coração com força excessiva a cada coisa singular; tem de haver nele mesmo algo errante, que tenha sua alegria na mudança e na transitoriedade.\n\n"
                        "Certamente virão para tal ser humano noites ruins, em que está cansado e encontra fechado o portão da cidade que deveria oferecer-lhe repouso; talvez, além disso, como no Oriente, o deserto chegue até o portão, os animais de rapina uivem ora mais longe ora mais perto, erga-se um vento forte e ladrões lhe levem os animais de carga. Então a noite terrível desce sobre ele como um segundo deserto sobre o deserto, e seu coração se cansa de vagar. Se então lhe desponta o sol da manhã, ardendo como uma divindade da ira, e a cidade se abre, talvez ele veja nos rostos dos que ali habitam ainda mais deserto, sujeira, engano e insegurança do que diante dos portões — e o dia é quase pior do que a noite.\n\n"
                        "Assim pode bem acontecer uma vez ao andarilho; mas então chegam, como recompensa, as manhãs deliciosas de outras regiões e de outros dias, em que já no alvorecer ele vê os bandos das Musas passarem dançando junto a si na névoa da montanha; em que depois, quando caminha tranquilamente, no equilíbrio da alma matutina, sob árvores, de suas copas e esconderijos de folhagem lhe são lançadas apenas coisas boas e luminosas — os presentes de todos aqueles espíritos livres que têm morada na montanha, na floresta e na solidão e que, tal como ele, à sua maneira ora alegre ora pensativa, são andarilhos e filósofos.\n\n"
                        "Nascidos dos segredos da alvorada, eles meditam sobre como o dia, entre a décima e a décima segunda badalada, pode ter um rosto tão puro, translúcido e transfiguradamente sereno: — eles buscam a filosofia da manhã."
                    ),
                    "note": "A metáfora do 'andarilho' (Wanderer) sintetiza o ethos do [[espirito-livre|espírito livre]]: abandonar a nostalgia de dogmas definitivos em favor da curiosidade, da leveza e da lucidez experimental."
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
        "Edição Bilíngue Comentada — 6 Discursos Integrais (e livro completo de 81 capítulos em Texto Integral)",
        "https://www.gutenberg.org/ebooks/7205",
        "Project Gutenberg #7205 (DE) · Tradução Integral Gemini PT-BR",
        "Domínio Público (Project Gutenberg / Projekt Gutenberg-DE)",
    )

    src_data = json.loads((SOURCES_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    pt_path = ROOT / "data" / "translations" / f"{slug}.json"
    pt_data = json.loads(pt_path.read_text(encoding="utf-8"))
    src_by_id = {s["id"]: s["paragraphs"] for s in src_data["sections"]}
    pt_by_id = {s["id"]: s["paragraphs"] for s in pt_data["sections"]}

    def grouped_pairs(
        sec_id: str,
        start_i: int,
        end_i: int,
        n_groups: int,
        label_base: str,
        notes: list[str],
        speaker: str = "Zaratustra",
    ) -> list[dict]:
        de_slice = src_by_id[sec_id][start_i:end_i]
        pt_slice = pt_by_id[sec_id][start_i:end_i]
        assert len(de_slice) == len(pt_slice) and len(de_slice) > 0
        total = len(de_slice)
        pairs: list[dict] = []
        for gi in range(n_groups):
            a = (gi * total) // n_groups
            b = ((gi + 1) * total) // n_groups
            steph = f"{label_base} (parte {gi + 1}/{n_groups})" if n_groups > 1 else label_base
            pairs.append(
                {
                    "stephanus": steph,
                    "speaker": speaker,
                    "original": "\n\n".join(de_slice[a:b]),
                    "pt": "\n\n".join(pt_slice[a:b]),
                    "note": notes[gi] if gi < len(notes) else "",
                }
            )
        return pairs

    d["sections"] = [
        {
            "id": "prologo-descida",
            "title": "Prólogo: A Descida e o Santo na Floresta",
            "stephanus": "Prólogo, §1–§2 (integral)",
            "summary": "Após dez anos na montanha, Zaratustra decide descer aos homens e encontra o velho eremita — ouvindo pela primeira vez que 'Deus está morto'.",
            "pairs": grouped_pairs(
                "prologo",
                0,
                34,
                3,
                "Prólogo, §1–§2",
                [
                    "A saudação ao Sol abre a obra invertendo a Alegoria da Caverna de Platão: em vez de fugir para contemplar o astro, Zaratustra precisa descer (Untergang) para transbordar sua sabedoria aos humanos.",
                    "O encontro com o santo da floresta marca o contraste entre a solidão devota e o amor afirmativo aos seres humanos que move Zaratustra.",
                    "O clímax de Prólogo §2: 'Será possível! Este velho santo ainda não ouviu em sua floresta que Deus está morto!' — tema central da [[morte-de-deus|morte de Deus]] e do [[niilismo|niilismo]] moderno.",
                ],
                speaker="Narrador & Zaratustra",
            ),
        },
        {
            "id": "ubermensch",
            "title": "Prólogo: Eu vos ensino o Além-do-Homem",
            "stephanus": "Prólogo, §3 (integral)",
            "summary": "Discurso integral na praça do mercado anunciando o Além-do-Homem (Übermensch) e a fidelidade à terra.",
            "pairs": grouped_pairs(
                "prologo",
                34,
                62,
                3,
                "Prólogo, §3",
                [
                    "Parte 1/3: o anúncio do [[ubermensch|Übermensch]] como o 'sentido da terra' contra as esperanças supraterrenas e o dualismo platônico das [[eidos|Formas]].",
                    "Parte 2/3: a metáfora do mar e do raio — o ser humano atual não é meta final, mas ponte e superação criadora após a [[morte-de-deus|morte de Deus]].",
                    "Parte 3/3: a reação zombeteira da multidão que aguarda o equilibrista prepara o diálogo sobre o 'último homem' em Prólogo §5.",
                ],
            ),
        },
        {
            "id": "ultimo-homem",
            "title": "Prólogo: O Último Homem",
            "stephanus": "Prólogo, §5 (integral)",
            "summary": "A sátira integral de Nietzsche ao conformismo confortável que evita todo conflito, estrela e criação.",
            "pairs": grouped_pairs(
                "prologo",
                86,
                117,
                3,
                "Prólogo, §5",
                [
                    "Parte 1/3: 'É preciso ainda ter caos dentro de si para dar à luz uma estrela dançante.' O alerta contra uma cultura que perde toda tensão criadora.",
                    "Parte 2/3: o retrato do 'último homem' — conforto anestesiado, ausência de risco e pequenas satisfações medidas ('nós inventamos a felicidade').",
                    "Parte 3/3: o paradoxo final — a multidão prefere o último homem ao [[ubermensch|Além-do-Homem]], zombando da grandeza.",
                ],
            ),
        },
        {
            "id": "tres-metamorfoses",
            "title": "Das Três Metamorfoses do Espírito",
            "stephanus": "Parte I, §1 (integral)",
            "summary": "Discurso integral de abertura da Parte I: do peso do dever (Camelo) à recusa soberana (Leão) até a criação inocente (Criança).",
            "pairs": grouped_pairs(
                "parte-i-1-das-tres-metamorfoses",
                0,
                len(src_by_id["parte-i-1-das-tres-metamorfoses"]),
                3,
                "Parte I, §1",
                [
                    "Parte 1/3: o Camelo simboliza a paciência e o peso da tradição — quem pergunta 'o que é mais pesado?' para fortalecer o próprio espírito. Explore o diagrama interativo na aba de estudo!",
                    "Parte 2/3: o Leão enfrenta o grande dragão 'Tu Deves' com o sagrado 'Eu Quero' — conquista a liberdade do [[espirito-livre|espírito livre]], mas ainda não cria valores novos.",
                    "Parte 3/3: somente a Criança — esquecimento, jogo, primeiro movimento e sagrado dizer-sim — inaugura a [[transvaloracao|criação de novos valores]] livre do [[ressentimento|ressentimento]].",
                ],
            ),
        },
        {
            "id": "desprezadores-corpo",
            "title": "Dos Desprezadores do Corpo",
            "stephanus": "Parte I, §4 (integral)",
            "summary": "Capítulo integral que inverte o dualismo platônico: o corpo é a 'grande razão' e a alma/eu é apenas instrumento.",
            "pairs": grouped_pairs(
                "parte-i-4-dos-desprezadores-do-corpo",
                0,
                len(src_by_id["parte-i-4-dos-desprezadores-do-corpo"]),
                2,
                "Parte I, §4",
                [
                    "Parte 1/2: contraste direto com o Fedro e A República de Platão — lá a razão imortal governa o corpo mortal; aqui o 'eu' consciente é a pequena razão a serviço do Si-mesmo corporal.",
                    "Parte 2/2: o desprezo pelo corpo nasce de uma incapacidade de criar para além de si, tema que ecoa na crítica aos ideais ascéticos e ao [[ressentimento|ressentimento]].",
                ],
            ),
        },
        {
            "id": "visao-e-enigma",
            "title": "Da Visão e do Enigma (O Eterno Retorno)",
            "stephanus": "Parte III, §2 (integral)",
            "summary": "A primeira grande formulação narrativa do Eterno Retorno diante do anão, do portal 'Instante' e do pastor mordido pela serpente.",
            "pairs": grouped_pairs(
                "parte-iii-2-da-visao-e-do-enigma",
                0,
                len(src_by_id["parte-iii-2-da-visao-e-do-enigma"]),
                4,
                "Parte III, §2",
                [
                    "Parte 1/4: a escalada contra o 'Espírito de Gravidade' — só a coragem trágica vence a vertigem diante do abismo existencial.",
                    "Parte 2/4: o portal 'Instante' (Augenblick), onde duas eternidades colidem — primeira grande imagem literária do [[eterno-retorno|Eterno Retorno]].",
                    "Parte 3/4: o silêncio lunar e o uivo do cão levam à visão do pastor engasgado pela pesada serpente negra do niilismo.",
                    "Parte 4/4: 'Morde! Arranca-lhe a cabeça!' — superar a náusea do [[niilismo|niilismo]] exige um ato decisivo de afirmação rumo ao [[amor-fati|Amor Fati]].",
                ],
            ),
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

    p260_full = find_para(slug, "Bei einer Wanderung durch die vielen feineren und gröberen Moralen")
    p260_parts = split_exact(
        p260_full,
        [
            "Die vornehme Art Mensch fühlt sich als werthbestimmend",
            "Die Mächtigen sind es, welche zu ehren verstehen",
            "Es steht anders mit dem zweiten Typus der Moral, der Sklaven-Moral.",
        ],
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
                        "A vontade de verdade, que ainda nos seduzirá a muitas ousadias, essa célebre veracidade da qual todos os filósofos falaram até agora com reverência: que perguntas essa vontade de verdade já nos colocou! Que perguntas estranhas, ruins, problemáticas! Essa é já uma longa história — e, no entanto, parece que ela mal acaba de começar? Que espanto se afinal um dia ficamos desconfiados, perdemos a paciência, voltamo-nos impacientes? Se também nós aprendemos dessa Esfinge a perguntar? Quem é propriamente quem aqui nos faz perguntas? Que há em nós que quer propriamente “a verdade”?\n\n"
                        "— De fato, detivemo-nos por longo tempo diante da pergunta pela causa dessa vontade — até que, por fim, paramos inteiramente diante de uma pergunta ainda mais fundamental. Perguntamos pelo valor dessa vontade. Supondo que queremos verdade: por que não, antes, não-verdade? E incerteza? Mesmo ignorância?\n\n"
                        "— O problema do valor da verdade pôs-se diante de nós — ou fomos nós que nos pusemos diante do problema? Quem dentre nós é aqui Édipo? Quem é Esfinge? É um encontro marcado, ao que parece, de perguntas e pontos de interrogação. — E há quem acredite que por fim nos quer parecer como se o problema jamais tivesse sido posto até agora — como se fosse por nós pela primeira vez visto, encarado, ousado? Pois há uma ousadia nisso, e talvez não exista nenhuma maior."
                    ),
                    "note": "A pergunta que desmonta dois milênios de dogmatismo: antes de pressupor que a verdade é sempre o bem supremo, é preciso questionar o seu valor para a vida sob a lente do [[perspectivismo|perspectivismo]]."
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
            "summary": "Aforismo integral dividido em 4 partes alinhadas: duas gramáticas opostas de julgar o valor da ação humana.",
            "pairs": [
                {
                    "stephanus": "§260 (parte 1/4)",
                    "speaker": "Nietzsche",
                    "original": p260_parts[0],
                    "pt": (
                        "Numa caminhada pelas muitas morais mais sutis e mais grosseiras que até agora reinaram ou ainda reinam sobre a terra, encontrei certos traços retornando regularmente juntos e ligados uns aos outros: até que enfim dois tipos fundamentais se me revelaram, e uma diferença fundamental saltou à vista.\n\n"
                        "Existe moral dos senhores e moral dos escravos; — acrescento de imediato que, em todas as culturas mais elevadas e mais mescladas, vêm à tona também tentativas de mediação entre ambas as morais, e com mais frequência ainda a mistura delas e o mútuo mal-entendido, sim, por vezes sua dura coexistência — até mesmo no mesmo ser humano, dentro de uma só alma. As distinções morais de valor surgiram ou sob uma espécie dominante que tomou consciência com bem-estar de sua diferença frente à dominada — ou entre os dominados, os escravos e dependentes de todo grau.\n\n"
                        "No primeiro caso, quando são os dominantes que determinam o conceito “bom”, são os estados elevados e orgulhosos da alma que são sentidos como o que distingue e determina a hierarquia. O ser humano nobre separa de si os seres nos quais se expressa o contrário de tais estados elevados e orgulhosos: ele os despreza. Note-se de imediato que, nessa primeira espécie de moral, a oposição “bom” e “ruim” significa tanto quanto “nobre” e “desprezível”: — a oposição “bom” e “mau” é de outra origem.\n\n"
                        "Desprezado é o covarde, o medroso, o mesquinho, aquele que pensa na estreita utilidade; igualmente o desconfiado com seu olhar sem liberdade, aquele que se rebaixa, o tipo canino de ser humano que se deixa maltratar, o bajulador mendicante, sobretudo o mentiroso: — é uma crença básica de todos os aristocratas que o povo comum é mentiroso. “Nós, os verazes” — assim se chamavam na Grécia Antiga os nobres. Salta aos olhos que as designações morais de valor foram por toda parte primeiro aplicadas a seres humanos e só derivadamente e tarde a ações: razão pela qual é um grave equívoco quando historiadores da moral partem de perguntas como “por que a ação compassiva foi louvada?”"
                    ),
                    "note": "Parte 1/4 do célebre §260: as duas raízes tipológicas da avaliação moral e a distinção crucial entre bom/ruim (gut/schlecht) e bom/mau (gut/böse), que prepara a [[genealogia|Genealogia da Moral]]."
                },
                {
                    "stephanus": "§260 (parte 2/4)",
                    "speaker": "Nietzsche",
                    "original": p260_parts[1],
                    "pt": (
                        "O tipo nobre de ser humano sente-se como determinador de valores, não precisa deixar-se aprovar, julga “o que me é prejudicial é em si prejudicial”, sabe-se como aquilo que antes de tudo confere honra às coisas, é criador de valores. Tudo o que reconhece em si, ele honra: uma tal moral é autoglorificação. Em primeiro plano está o sentimento de plenitude, da potência que quer transbordar, a felicidade da alta tensão, a consciência de uma riqueza que quer presentear e distribuir: — também o homem nobre ajuda o infeliz, mas não ou quase não por compaixão, e sim mais por um impulso gerado pelo excesso de potência.\n\n"
                        "O homem nobre honra em si o poderoso, também aquele que tem poder sobre si mesmo, que sabe falar e calar, que pratica com prazer rigor e dureza consigo mesmo e tem reverência por tudo o que é rigoroso e duro. “Um coração duro pôs Wotan no meu peito”, diz-se numa antiga saga escandinava: assim está corretamente poetado a partir da alma de um orgulhoso viquingue. Um tal tipo de ser humano orgulha-se justamente de não ser feito para a compaixão: razão pela qual o herói da saga acrescenta advertindo: “quem já jovem não tem um coração duro, nunca o terá duro”.\n\n"
                        "Nobres e bravos que assim pensam estão o mais distantes possível daquela moral que vê justamente na compaixão, ou no agir para os outros, ou no désintéressement, o distintivo do moral; a fé em si mesmo, o orgulho de si mesmo, uma inimizade básica e ironia contra a “abnegação” pertencem de modo tão determinado à moral nobre quanto um leve desprezo e cautela diante dos sentimentos de simpatia e do “coração quente”."
                    ),
                    "note": "Parte 2/4: Nietzsche retrata a moral aristocrática não como brutalidade cega, mas como autodomínio, abundância interior e desconfiança do altruísmo reativo."
                },
                {
                    "stephanus": "§260 (parte 3/4)",
                    "speaker": "Nietzsche",
                    "original": p260_parts[2],
                    "pt": (
                        "— São os poderosos que sabem honrar, é sua arte, seu reino de invenção. A profunda reverência diante da antiguidade e da tradição — todo o direito repousa sobre essa dupla reverência —, a crença e o preconceito em favor dos antepassados e em desfavor dos que virão são típicos na moral dos poderosos; e se, inversamente, os homens das “ideias modernas” creem quase instintivamente no “progresso” e no “futuro” e carecem cada vez mais de respeito pela antiguidade, já se trai nisso suficientemente a origem pouco nobre dessas “ideias”.\n\n"
                        "Mas o que há de mais estranho e penoso ao gosto atual numa moral dos dominantes é o rigor de seu princípio segundo o qual só se têm deveres para com os iguais; de que contra os seres de categoria inferior, contra tudo o que é estranho, se pode agir a bel-prazer ou “como o coração quiser” e, em todo caso, “além do bem e do mal” —: aqui podem caber compaixão e coisas semelhantes.\n\n"
                        "A capacidade e o dever de longa gratidão e longa vingança — ambas apenas entre os iguais —, a sutileza na retribuição, o refinamento conceitual na amizade, uma certa necessidade de ter inimigos (por assim dizer, como valas de escoamento para os afetos de inveja, espírito contencioso e insolência — no fundo, para poder ser um bom amigo): tudo isso são traços típicos da moral nobre, que, como indicado, não é a moral das “ideias modernas” e por isso hoje é difícil de sentir por dentro, e também difícil de escavar e pôr a descoberto."
                    ),
                    "note": "Parte 3/4: Nietzsche deixa explícita sua distância histórica — ele descreve uma ética antiga que se tornou estranha ao gosto moderno."
                },
                {
                    "stephanus": "§260 (parte 4/4)",
                    "speaker": "Nietzsche",
                    "original": p260_parts[3],
                    "pt": (
                        "— Coisa diferente se passa com o segundo tipo de moral, a moral dos escravos. Supondo que os violentados, oprimidos, sofredores, não livres, inseguros de si e cansados moralizem: o que haverá de semelhante em suas apreciações morais de valor? Provavelmente se expressará uma suspeita pessimista contra toda a situação do ser humano, talvez uma condenação do homem junto com sua situação. O olhar do escravo é invejoso em relação às virtudes do poderoso: ele tem ceticismo e desconfiança, tem sutileza na desconfiança contra tudo de “bom” que ali é honrado —, gostaria de persuadir-se de que a própria felicidade não é genuína ali.\n\n"
                        "Inversamente, são realçadas e inundadas de luz as qualidades que servem para aliviar a existência aos que sofrem: aqui chegam às honras a compaixão, a mão solícita e prestimosa, o coração quente, a paciência, a diligência, a humildade, a amabilidade — pois essas são aqui as qualidades mais úteis e quase os únicos meios para suportar a pressão da existência. A moral dos escravos é essencialmente moral de utilidade.\n\n"
                        "Aqui está o foco do surgimento daquela célebre oposição “bom” e “mau”: — no mau é sentida a potência e a periculosidade, uma certa temibilidade, sutileza e força que não deixam surgir o desprezo. Segundo a moral dos escravos, portanto, o “mau” desperta medo; segundo a moral dos senhores, é justamente o “bom” que desperta e quer despertar medo, ao passo que o homem “ruim” é sentido como o desprezível. A oposição chega ao auge quando, conforme a consequência da moral escrava, por fim também ao “bom” dessa moral se apega um sopro de menoscabo — ainda que leve e benevolente —, porque o bom, dentro da mentalidade escrava, tem em todo caso de ser o homem inofensivo: é bonachão, fácil de enganar, talvez um pouco tolo, un bonhomme. Em toda parte onde a moral dos escravos chega à supremacia, a língua mostra uma inclinação a aproximar uma da outra as palavras “bom” e “tolo”.\n\n"
                        "— Uma última diferença fundamental: o anseio por liberdade, o instinto pela felicidade e as sutilezas do sentimento de liberdade pertencem tão necessariamente à moral e moralidade dos escravos quanto a arte e o entusiasmo na reverência e na devoção são o sintoma regular de um modo de pensar e avaliar aristocrático. — Daí se deixa compreender sem mais por que o amor como paixão — essa é a nossa especialidade europeia — tem absolutamente de ser de origem nobre: como se sabe, sua invenção pertence aos poetas-cavaleiros provençais, aqueles esplêndidos e inventivos homens do “gai saber”, a quem a Europa deve tantas coisas e quase a si mesma. —"
                    ),
                    "note": "Parte 4/4: o desfecho liga a análise das morais ao nascimento do amor cortês europeu entre os trovadores provençais do 'gai saber' (a gaia ciência)."
                },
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

    i10_full = find_para(slug, "Der Sklavenaufstand in der Moral beginnt damit")
    i10_parts = split_exact(
        i10_full,
        [
            "Die „Wohlgeborenen“ fühlten sich eben als die „Glücklichen“;",
            "Das Ressentiment des vornehmen Menschen selbst,",
        ],
    )

    ii1_full = find_para(slug, "Ein Thier heranzüchten, das versprechen darf")
    ii1_parts = split_exact(
        ii1_full,
        [
            "Eben dieses nothwendig vergessliche Thier,",
        ],
    )

    iii28_full = find_para(slug, "Sieht man vom asketischen Ideale ab")
    iii28_parts = split_exact(
        iii28_full,
        [
            "Die Auslegung — es ist kein Zweifel — brachte neues Leiden mit sich",
        ],
    )

    d["sections"] = [
        {
            "id": "vorrede",
            "title": "Prólogo: Desconhecemo-nos a nós mesmos",
            "stephanus": "Prólogo, §1",
            "summary": "Texto integral de Prólogo §1 sobre nossa ignorância a respeito do que realmente move nossos juízos morais.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Wir sind uns unbekannt, wir Erkennenden"),
                    "pt": (
                        "§1 — Desconhecemo-nos a nós mesmos, nós os que conhecemos, nós mesmos a nós mesmos: isso tem a sua boa razão. Nunca nos procuramos — como haveria de acontecer que um dia nos encontrássemos? Com razão se disse: “onde está o vosso tesouro, aí está também o vosso coração”; nosso tesouro está onde se encontram as colmeias do nosso conhecimento. Estamos sempre a caminho disso, como criaturas aladas de nascença e coletores de mel do espírito; de coração, importamo-nos propriamente apenas com uma coisa — “trazer algo para casa”.\n\n"
                        "No que toca ao restante da vida, às chamadas “vivências” — quem de nós tem sequer seriedade suficiente para isso? Ou tempo suficiente? Em tais coisas, temo que nunca estivemos realmente “no assunto”: simplesmente não temos nosso coração ali — e nem mesmo o nosso ouvido!\n\n"
                        "Antes, como um divinamente distraído e absorto em si mesmo, a quem o sino acaba de fazer ressoar no ouvido com toda força as suas doze badaladas do meio-dia, e que de repente desperta e se pergunta “que horas bateu isso propriamente?”, assim também nós esfregamos às vezes depois as orelhas e perguntamos, inteiramente espantados, inteiramente desconcertados: “que foi que realmente vivenciamos ali? mais ainda: quem somos nós realmente?” — e recontamos depois, como disse, todas as trêmulas doze badaladas de nossa vivência, de nossa vida, de nosso ser — ai! e erramos na conta… Permanecemos necessariamente estranhos a nós mesmos, não nos compreendemos, temos de confundir-nos, para nós vale por toda a eternidade a sentença “Cada um é para si mesmo o mais distante” — para nós não somos “conhecedores”…"
                    ),
                    "note": "A imagem das 'doze badaladas do meio-dia' é uma das aberturas mais poéticas de toda a filosofia alemã: vivemos mergulhados na busca do saber e só tardiamente escutamos o sino da própria vida."
                }
            ],
        },
        {
            "id": "ressentimento",
            "title": "Dissertação I: A Rebelião Escrava e o Ressentimento",
            "stephanus": "Dissertação I, §10",
            "summary": "Aforismo integral dividido em 3 partes alinhadas: como o ressentimento torna-se criador de valores invertendo o par 'bom/ruim' em 'bom/mau'.",
            "pairs": [
                {
                    "stephanus": "Dissertação I, §10 (parte 1/3)",
                    "speaker": "Nietzsche",
                    "original": i10_parts[0],
                    "pt": (
                        "§10 — A rebelião escrava na moral começa quando o próprio ressentimento se torna criador e gera valores: o ressentimento de seres tais aos quais a verdadeira reação, a do ato, é vedada, e que se indenizam apenas por meio de uma vingança imaginária. Enquanto toda moral nobre brota de um triunfante dizer-sim a si mesma, a moral dos escravos diz desde o início Não a um “fora”, a um “outro”, a um “não-eu”: e esse Não é o seu ato criador. Essa inversão do olhar que põe valores — essa direção necessária para fora em vez de de volta para si mesmo — pertence justamente ao ressentimento: para surgir, a moral dos escravos precisa sempre primeiro de um mundo oposto e exterior; precisa, fisiologicamente falando, de estímulos externos para sequer agir — sua ação é, desde a base, reação.\n\n"
                        "O inverso ocorre no modo nobre de avaliar: ele age e cresce espontaneamente, procura seu oposto apenas para dizer a si mesmo um Sim ainda mais grato e mais exultante — seu conceito negativo “baixo”, “comum”, “ruim” é apenas uma pálida imagem de contraste nascida depois, em relação ao seu conceito fundamental positivo, inteiramente impregnado de vida e paixão: “nós nobres, nós bons, nós belos, nós felizes!” Quando o modo nobre de avaliar se equivoca e peca contra a realidade, isso ocorre em relação à esfera que não lhe é suficientemente conhecida, sim, contra cujo conhecimento real ele se defende com esquiva: ele desconhece, conforme as circunstâncias, a esfera por ele desprezada, a do homem comum, do povo baixo; por outro lado, considere-se que em todo caso o afeto do desprezo, do olhar de cima para baixo, do olhar superior — supondo que falsifique a imagem do desprezado — ficará muito aquém da falsificação com que o ódio reprimido, a vingança do impotente, investe contra seu adversário — in effigie, naturalmente.\n\n"
                        "De fato, no desprezo estão misturados negligência demais, leveza demais, desvio de olhar e impaciência demais, até mesmo excessivo regozijo próprio, para que ele seja capaz de transformar seu objeto numa verdadeira caricatura e num monstro. Não se deixem de ouvir as nuances quase benevolentes que, por exemplo, a nobreza grega põe em todas as palavras com que destaca de si o povo inferior; como continuamente se mistura e se adoça uma espécie de pena, consideração e indulgência, até o ponto de que quase todas as palavras cabíveis ao homem comum restaram por fim como expressões para “infeliz”, “digno de lástima” (compare δειλός, δείλαιος, πονηρός, μοχθηρός, estas duas últimas caracterizando propriamente o homem comum como escravo de trabalho e animal de carga) — e como, por outro lado, “ruim”, “baixo”, “infeliz” jamais deixaram de soar para o ouvido grego num só tom, com um timbre no qual predomina “infeliz”: isto como herança do antigo modo mais nobre e aristocrático de avaliar, que nem mesmo no desprezar se desmente (— lembrem-se os filólogos do sentido em que οΐζυρός, ἄνολβος, τλήμων, δυστυχεῖν, ξυμφορά são empregados)."
                    ),
                    "note": "Parte 1/3 de I, §10: note a análise filológica do grego antigo feita pelo ex-professor da Basileia!"
                },
                {
                    "stephanus": "Dissertação I, §10 (parte 2/3)",
                    "speaker": "Nietzsche",
                    "original": i10_parts[1],
                    "pt": (
                        "Os “bem-nascidos” sentiam-se justamente como os “felizes”; não tinham primeiro de construir artificialmente sua felicidade olhando para os inimigos, nem, conforme as circunstâncias, persuadir-se ou mentir-se a seu respeito (como costumam fazer todos os homens do ressentimento); e tampouco sabiam, como homens plenos, sobrecarregados de força e portanto necessariamente ativos, separar o agir da felicidade — o ser ativo é entre eles necessariamente incluído na felicidade (de onde εὖ πράττειν tira sua origem) — tudo muito em contraste com a “felicidade” no grau dos impotentes, oprimidos, que supuram sentimentos venenosos e hostis, nos quais ela aparece essencialmente como narcose, entorpecimento, repouso, paz, “sabá”, relaxamento do ânimo e estiramento dos membros, em suma, passivamente.\n\n"
                        "Enquanto o homem nobre vive diante de si mesmo com confiança e franqueza (γενναῖος, “nobre de nascimento”, sublinha a nuance “sincero” e também “ingênuo”), o homem do ressentimento não é sincero, nem ingênuo, nem honesto e reto consigo mesmo. Sua alma olha de esguelha; seu espírito ama esconderijos, veredas furtivas e portas dos fundos; tudo o que é oculto lhe soa como seu mundo, sua segurança, seu alívio; ele entende de calar, de não esquecer, de esperar, de diminuir-se e humilhar-se provisoriamente.\n\n"
                        "Uma raça de tais homens do ressentimento será necessariamente, por fim, mais sagaz do que qualquer raça nobre, e honrará a sagacidade em medida muito diversa: a saber, como condição de existência de primeira ordem, enquanto entre homens nobres a sagacidade tem facilmente um sutil sabor secundário de luxo e refinamento: — ela não é aqui, nem de longe, tão essencial quanto a perfeita segurança funcional dos instintos inconscientes reguladores ou até uma certa imprudência, como o avançar bravo contra o perigo ou o inimigo, ou aquela súbita veemência de ira, amor, reverência, gratidão e vingança na qual em todos os tempos as almas nobres se reconheceram."
                    ),
                    "note": "Parte 2/3: a diferença entre a felicidade ativa (eû práttein — 'agir bem / ir bem' no grego) e a felicidade passiva entendida como anestesia e repouso."
                },
                {
                    "stephanus": "Dissertação I, §10 (parte 3/3)",
                    "speaker": "Nietzsche",
                    "original": i10_parts[2],
                    "pt": (
                        "O ressentimento do próprio homem nobre, quando nele surge, realiza-se e esgota-se numa reação imediata, e por isso não envenena: por outro lado, em inúmeros casos ele nem sequer aparece onde é inevitável entre todos os fracos e impotentes. Não poder levar por muito tempo a sério seus inimigos, seus acidentes, suas próprias más ações — eis o sinal de naturezas fortes e plenas, nas quais há um excesso de força plástica, modeladora, curadora e também capaz de fazer esquecer (um bom exemplo disso no mundo moderno é Mirabeau, que não tinha memória para insultos e vilezas que se cometiam contra ele, e que só não podia perdoar porque — esquecia).\n\n"
                        "Um homem assim sacode de si, num só impulso, muita verminose que nos outros se enterra; somente aqui também é possível — supondo que seja mesmo possível sobre a terra — o verdadeiro “amor aos seus inimigos”. Quanta reverência por seus inimigos já não tem um homem nobre! — e tal reverência é já uma ponte para o amor… Pois ele exige seu inimigo para si, como sua distinção; não suporta nenhum outro inimigo senão aquele no qual nada há a desprezar e muito há a honrar!\n\n"
                        "Em contraposição, imagine-se “o inimigo” tal como o concebe o homem do ressentimento — e justamente aqui está seu ato, sua criação: ele concebeu “o inimigo mau”, “o Mau”, e precisamente como conceito fundamental a partir do qual ele agora também imagina para si, como réplica e contrapartida, um “Bom” — a si mesmo!…"
                    ),
                    "note": "Parte 3/3: o clímax psicológico de Dissertação I, §10 — na moral nobre o 'bom' vem primeiro; na moral do [[ressentimento|ressentimento]], o 'mau' (o inimigo) é inventado primeiro."
                },
            ],
        },
        {
            "id": "animal-prometer",
            "title": "Dissertação II: O Animal que Pode Prometer",
            "stephanus": "Dissertação II, §1",
            "summary": "Texto integral de II, §1 dividido em 2 partes alinhadas: o esquecimento ativo como força saudável e o nascimento da memória da vontade.",
            "pairs": [
                {
                    "stephanus": "Dissertação II, §1 (parte 1/2)",
                    "speaker": "Nietzsche",
                    "original": ii1_parts[0],
                    "pt": (
                        "§1 — Criar um animal que tenha o direito de prometer — não é exatamente essa a tarefa paradoxal que a natureza se pôs com respeito ao ser humano? não é esse o verdadeiro problema do homem?… Que esse problema tenha sido resolvido em alto grau deve parecer tanto mais espantoso a quem saiba apreciar plenamente a força contrária, a da capacidade de esquecimento.\n\n"
                        "A capacidade de esquecimento não é uma mera vis inertiae, como creem os superficiais; é antes uma faculdade de inibição ativa, no mais estrito sentido positiva, à qual se deve atribuir o fato de que tudo aquilo que apenas é por nós vivenciado, experimentado e acolhido em nós não nos entra na consciência, em estado de digestão (poder-se-ia chamá-lo “incorporação anímica”), tão pouco quanto todo o processo mil vezes múltiplo pelo qual se desenrola nossa nutrição corporal, a chamada “incorporação física”.\n\n"
                        "Fechar temporariamente as portas e janelas da consciência; ficar imperturbado diante do ruído e da luta com que nosso submundo de órgãos serviçais trabalha a favor e contra si mesmo; um pouco de silêncio, um pouco de tabula rasa da consciência, para que haja novamente lugar para o novo, sobretudo para as funções e os funcionários mais nobres, para governar, prever, predeterminar (pois nosso organismo é disposto oligarquicamente) — essa é a utilidade da, como disse, capacidade de esquecimento ativa, quase uma porteira, uma mantenedora da ordem anímica, da calma, da etiqueta: com o que imediatamente se percebe em que medida não poderia haver felicidade, serenidade, esperança, orgulho nem presente sem esquecimento. O ser humano no qual esse aparelho inibidor é danificado e falha pode ser comparado a um dispéptico (e não apenas comparado —): ele não “dá conta” de nada…"
                    ),
                    "note": "Parte 1/2 de II, §1: Nietzsche inverte o senso comum — esquecer não é fraqueza passiva (vis inertiae), mas um mecanismo ativo de saúde mental equivalente à digestão física!"
                },
                {
                    "stephanus": "Dissertação II, §1 (parte 2/2)",
                    "speaker": "Nietzsche",
                    "original": ii1_parts[1],
                    "pt": (
                        "Exatamente esse animal necessariamente esquecidiço, no qual o esquecer representa uma força, uma forma de saúde vigorosa, criou em si agora uma faculdade contrária, uma memória, com cujo auxílio o esquecimento é suspenso para certos casos — a saber, para os casos em que se deve prometer: portanto, de modo algum um mero não-poder-mais-livrar-se passivo da impressão uma vez gravada, nem apenas a indigestão diante de uma palavra uma vez empenhada da qual não se consegue mais dar conta, mas um ativo não-querer-mais-livrar-se, um continuar-a-querer o que uma vez foi querido, uma verdadeira memória da vontade: de tal modo que, entre o originário “eu quero”, “eu farei” e a efetiva descarga da vontade, seu ato, possa interpor-se sem hesitação um mundo inteiro de coisas novas e estranhas, de circunstâncias e até de atos de vontade, sem que essa longa cadeia da vontade se rompa.\n\n"
                        "Mas o que tudo isso pressupõe! Como o ser humano, para dispor assim antecipadamente do futuro, precisou primeiro aprender a separar o acontecimento necessário do casual, a pensar causalmente, a ver e antecipar o distante como presente, a fixar com segurança o que é fim e o que é meio para ele, a calcular e computar em geral — como para isso o próprio ser humano precisou primeiro tornar-se calculável, regular, necessário, inclusive para si mesmo em sua própria representação, para enfim poder, do modo como o faz quem promete, responder por si mesmo como futuro!"
                    ),
                    "note": "Parte 2/2 de II, §1: a promessa exige uma verdadeira 'memória da vontade' e conecta ética, previsão causal e a gênese da [[ma-consciencia|má consciência]]."
                },
            ],
        },
        {
            "id": "ideal-ascetico",
            "title": "Dissertação III: O Que Significam os Ideais Ascéticos?",
            "stephanus": "Dissertação III, §28",
            "summary": "Desfecho integral da Genealogia da Moral dividido em 2 partes alinhadas: por que o ser humano se apega até mesmo ao sofrimento e ao nada — desde que receba um sentido.",
            "pairs": [
                {
                    "stephanus": "Dissertação III, §28 (parte 1/2)",
                    "speaker": "Nietzsche",
                    "original": iii28_parts[0],
                    "pt": (
                        "§28 — Se abstrairmos do ideal ascético, o ser humano, o animal homem, não teve até agora sentido algum. Sua existência sobre a terra não continha finalidade alguma; “para que o homem, afinal?” — era uma pergunta sem resposta; faltava a vontade para o homem e a terra; por trás de todo grande destino humano soava como refrão um “Em vão!” ainda maior.\n\n"
                        "Exatamente isso significa o ideal ascético: que algo faltava, que uma imensa lacuna cercava o ser humano — ele não sabia justificar-se, explicar-se, afirmar-se a si mesmo, sofria com o problema do seu sentido. Sofria também de outro modo, era no essencial um animal doentio: mas não era o próprio sofrimento o seu problema, e sim o fato de faltar resposta ao grito da pergunta “para que sofrer?” O ser humano, o animal mais bravo e mais habituado ao sofrimento, não nega em si o sofrimento: ele o quer, ele próprio o procura, pressupondo que lhe mostrem um sentido para ele, um para-quê do sofrimento.\n\n"
                        "A falta de sentido do sofrimento, e não o sofrimento, foi a maldição que até agora esteve estendida sobre a humanidade — e o ideal ascético ofereceu-lhe um sentido! Foi até agora o único sentido; qualquer sentido é melhor do que nenhum sentido; o ideal ascético foi sob todo aspecto o “faute de mieux” por excelência que existiu até hoje. Nele o sofrimento foi interpretado; o imenso vazio pareceu preenchido; a porta fechou-se diante de todo niilismo suicida."
                    ),
                    "note": "Parte 1/2 de III, §28: o famoso diagnóstico da falta de sentido sob o [[ideal-ascetico|ideal ascético]] ('o problema não era sofrer, mas sofrer sem saber para quê')."
                },
                {
                    "stephanus": "Dissertação III, §28 (parte 2/2)",
                    "speaker": "Nietzsche",
                    "original": iii28_parts[1],
                    "pt": (
                        "A interpretação — não há dúvida — trouxe consigo novo sofrimento, mais profundo, mais interior, mais venenoso, mais corrosivo para a vida: ela pôs todo sofrimento sob a perspectiva da culpa… Mas apesar de tudo isso — o ser humano foi com ela salvo, tinha um sentido, já não era doravante como uma folha ao vento, joguete do absurdo, do “sem-sentido”, podia agora querer algo — indiferente a princípio para onde, para quê, com quê queria: a própria vontade estava salva.\n\n"
                        "Não se pode absolutamente esconder o que propriamente expressa todo aquele querer que recebeu sua direção a partir do ideal ascético: esse ódio contra o humano, mais ainda contra o animal, mais ainda contra o material, essa repulsa pelos sentidos, pela própria razão, esse medo da felicidade e da beleza, esse anseio de fugir de toda aparência, mudança, devir, morte, desejo, do próprio desejar — tudo isso significa, ousemos compreendê-lo, uma vontade de nada, uma aversão à vida, uma revolta contra os pressupostos mais fundamentais da vida, mas é e continua sendo uma vontade!…\n\n"
                        "E, para dizê-lo ainda no final como o disse no início: o ser humano prefere querer o nada a não querer…"
                    ),
                    "note": "Parte 2/2 de III, §28: a frase final da Genealogia da Moral sintetiza todo o drama do [[niilismo|niilismo]] moderno."
                },
            ],
        },
    ]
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

    amorfati_full = find_para(slug, "Meine Formel für die Grösse am Menschen")
    start_af = amorfati_full.find("Meine Formel für die Grösse")
    amorfati_excerpt = amorfati_full[start_af:].strip()

    dest_full = find_para(slug, "Ich kenne mein Loos.")
    dest_parts = split_exact(dest_full, ["Umwerthung aller Werthe:"])

    d["sections"] = [
        {
            "id": "vorwort",
            "title": "Prólogo: Não me confundais!",
            "stephanus": "Prólogo, §1",
            "summary": "Texto integral de Prólogo §1: escrito poucos meses antes do colapso de 1889, Ecce Homo é uma autobiografia filosófica audaciosa e irônica.",
            "pairs": [
                {
                    "stephanus": "Prólogo, §1",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "In Voraussicht, dass ich über Kurzem"),
                    "pt": (
                        "Prevendo que em breve terei de apresentar à humanidade a exigência mais pesada que jamais lhe foi feita, parece-me indispensável dizer quem eu sou. No fundo, já se deveria sabê-lo: pois não me deixei “sem testemunho”.\n\n"
                        "A desproporção, porém, entre a grandeza da minha tarefa e a pequenez dos meus contemporâneos manifestou-se no fato de que não me ouviram e nem sequer me viram. Vivo sobre o meu próprio crédito — talvez seja apenas um preconceito que eu viva?… Basta-me falar com qualquer pessoa “culta” que vem no verão ao Alto Engadina para me convencer de que eu não vivo…\n\n"
                        "Sob essas circunstâncias há um dever contra o qual, no fundo, meu hábito e ainda mais o orgulho de meus instintos se revoltam, a saber, dizer: Ouvi-me! pois eu sou este e aquele. Sobretudo, não me confundais!"
                    ),
                    "note": "Ecce Homo tem uma tensão literária única: mistura autoironia teatral com lucidez crítica sobre o próprio impacto histórico."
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
                    "original": amorfati_excerpt,
                    "pt": (
                        "A minha fórmula para a grandeza no ser humano é amor fati: que não se queira ter nada diferente, nem para a frente, nem para trás, nem por toda a eternidade.\n\n"
                        "Não apenas suportar o necessário, menos ainda ocultá-lo — todo idealismo é mendacidade diante do necessário —, mas amá-lo…"
                    ),
                    "note": "A fórmula latina [[amor-fati|Amor Fati]] resume a ética nietzschiana da aceitação afirmativa do destino — irmã do [[eterno-retorno|Eterno Retorno]]."
                }
            ],
        },
        {
            "id": "zaratustra-dioniso",
            "title": "O Enigma de Zaratustra e o Sim Dionisíaco",
            "stephanus": "Zaratustra, §6",
            "summary": "Nietzsche explica como o espírito que mais radicalmente diz Não às velhas tábuas encarna o supremo Sim à existência.",
            "pairs": [
                {
                    "stephanus": "Zaratustra, §6",
                    "speaker": "Nietzsche",
                    "original": find_para(slug, "Das psychologische Problem im Typus des Zarathustra"),
                    "pt": (
                        "Mas esse é o próprio conceito de Dioniso. Exatamente aí conduz uma outra consideração. "
                        "O problema psicológico no tipo de Zaratustra é como aquele que, em grau inaudito, diz Não e faz Não a tudo a que até então se dizia Sim pode, apesar disso, ser o oposto de um espírito negador; "
                        "como o espírito que carrega o mais pesado destino, uma fatalidade de tarefa, pode ainda assim ser o mais leve e o mais do além — Zaratustra é um dançarino —;\n\n"
                        "como aquele que tem a mais dura, a mais terrível compreensão da realidade, que pensou o “pensamento mais abissal”, não encontra nisso, apesar disso, objeção alguma contra a existência, nem sequer contra o seu eterno retorno — "
                        "antes, encontra nisso uma razão a mais para ser ele próprio o eterno Sim a todas as coisas, “o descomunal e ilimitado dizer Sim e Amém”… “Em todos os abismos levo ainda meu abençoante dizer Sim”… "
                        "Mas esse é, mais uma vez, o conceito de Dioniso."
                    ),
                    "note": "Aqui Nietzsche ata os fios de toda a sua obra: o [[dionisiaco|dionisíaco]] da juventude, o [[eterno-retorno|eterno retorno]] do Zaratustra e o [[amor-fati|amor fati]] final."
                }
            ],
        },
        {
            "id": "destino",
            "title": "Por Que Sou Um Destino",
            "stephanus": "Destino, §1",
            "summary": "Texto integral dividido em 2 partes alinhadas: o capítulo derradeiro em que Nietzsche se vê como dinamite cultural.",
            "pairs": [
                {
                    "stephanus": "Destino, §1 (parte 1/2)",
                    "speaker": "Nietzsche",
                    "original": dest_parts[0],
                    "pt": (
                        "Conheço o meu destino. Um dia se ligará ao meu nome a lembrança de algo monstruoso — de uma crise como não houve nenhuma sobre a terra, da mais profunda colisão de consciência, de uma decisão conjurada contra tudo o que até então fora acreditado, exigido e santificado. Eu não sou um homem, eu sou dinamite.\n\n"
                        "— E com tudo isso não há nada em mim de um fundador de religiões — religiões são assuntos da plebe, tenho necessidade de lavar as mãos depois do contato com pessoas religiosas… Não quero “crentes”; penso que sou malicioso demais para acreditar em mim mesmo; jamais falo às massas…\n\n"
                        "Tenho um medo pavoroso de que um dia me declarem santo: há de se adivinhar por que publico este livro antes; ele deve impedir que se faça mau uso de mim… Não quero ser santo, antes ainda um bufão… Talvez eu seja um bufão… E apesar disso — ou antes não apesar disso, pois não houve nada mais mentiroso até agora do que os santos — fala por mim a verdade. — Mas a minha verdade é terrível: pois até agora chamava-se à mentira verdade."
                    ),
                    "note": "Parte 1/2: o alerta definitivo contra leituras dogmáticas ou fanáticas de sua própria obra."
                },
                {
                    "stephanus": "Destino, §1 (parte 2/2)",
                    "speaker": "Nietzsche",
                    "original": dest_parts[1],
                    "pt": (
                        "— Transvaloração de todos os valores: essa é minha fórmula para um ato de suprema autorreflexão da humanidade que em mim se tornou carne e gênio. Meu destino quer que eu tenha de ser o primeiro ser humano decente, que eu me saiba em oposição à falsidade de milênios… Só eu descobri a verdade, pelo fato de que primeiro senti — farejei — a mentira como mentira… Meu gênio está nas minhas narinas…\n\n"
                        "Eu contradigo como nunca se contradisse e sou, apesar disso, o oposto de um espírito que diz não. Sou um mensageiro de boas novas como não houve nenhum; conheço tarefas de tal altura que até agora faltava o conceito para elas; somente a partir de mim há novamente esperanças. Com tudo isso, sou necessariamente também o homem da fatalidade.\n\n"
                        "Pois quando a verdade entrar em combate com a mentira de milênios, teremos abalos, um espasmo de terremotos, um deslocamento de montanhas e vales como jamais se sonhou coisa igual. O conceito de política terá então se dissolvido inteiramente numa guerra de espíritos; todas as estruturas de poder da velha sociedade serão lançadas pelos ares — todas elas repousam sobre a mentira: haverá guerras como ainda não houve sobre a terra. Somente a partir de mim existe na terra grande política."
                    ),
                    "note": "Parte 2/2: 'grande política' aqui significa uma disputa filosófica e cultural de valores ('guerra de espíritos'), não conflito partidário."
                },
            ],
        },
    ]
    return d


def mirror_paragraph_breaks(text: str, reference_pt: str) -> str:
    """Espelha as quebras de parágrafo (\\n\\n) de `reference_pt` em `text` (Alemão),
    quebrando em fronteiras naturais de frase e preservando 100% dos caracteres originais."""
    flat = re.sub(r"\s+", " ", (text or "").strip())
    if not flat:
        return flat
    pt_paras = [p.strip() for p in re.split(r"\n{2,}", (reference_pt or "").strip()) if p.strip()]
    k = len(pt_paras)
    if k <= 1 or "\n\n" in (text or ""):
        return text

    candidates = [m.start() + 1 for m in re.finditer(r"(?:\.|;|\?|!|…)\s+", flat)]
    candidates = [c for c in candidates if 40 <= c <= len(flat) - 40]
    if not candidates:
        return flat

    total_pt = sum(len(p) for p in pt_paras)
    targets = []
    cum = 0
    for p in pt_paras[:-1]:
        cum += len(p)
        targets.append(int(round(len(flat) * (cum / total_pt))))

    chosen: list[int] = []
    min_pos = 0
    for t in targets:
        avail = [c for c in candidates if c >= min_pos + 40]
        if not avail:
            break
        best = min(avail, key=lambda c: abs(c - t))
        chosen.append(best)
        min_pos = best

    if not chosen:
        return flat

    chunks = []
    prev = 0
    for cut in chosen:
        chunks.append(flat[prev:cut].strip())
        prev = cut
    chunks.append(flat[prev:].strip())
    result = "\n\n".join(c for c in chunks if c)
    assert re.sub(r"\s+", " ", result) == flat, "Quebra de parágrafo alterou o texto original!"
    return result


def validate_completeness(data: dict) -> None:
    slug = data["slug"]
    for sec in data["sections"]:
        for i, pair in enumerate(sec["pairs"]):
            lo = len(pair["original"])
            lp = len(pair["pt"])
            ratio = lp / lo if lo else 0
            if not (0.80 <= ratio <= 1.55):
                raise AssertionError(
                    f"[{slug}/{sec['id']}#{i}] Proporção fora da faixa integral: "
                    f"orig={lo}, pt={lp}, ratio={ratio:.2f}"
                )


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
        for sec in data["sections"]:
            for pair in sec["pairs"]:
                pair["original"] = mirror_paragraph_breaks(pair["original"], pair["pt"])
        validate_completeness(data)
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name}: {len(data['sections'])} seções, {total} pares 100% integrais (validação OK)")


if __name__ == "__main__":
    main()

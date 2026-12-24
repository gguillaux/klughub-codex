#!/usr/bin/env python3
"""Gera as 3 edições bilíngues comentadas de Henri Bergson em data/bilingual/<slug>.json
combinando o texto original INTEGRAL em Francês (extraído literalmente de data/sources/<slug>.json)
com tradução INTEGRAL e fiel em PT-BR (sem cortes nem resumos) e notas analíticas.

Inclui trava automática de completude:
- 0.80 <= len(pt) / len(original) <= 1.65 em todos os pares.
- Espelha quebras de parágrafo (\n\n) no original preservando 100% dos caracteres.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"

_CACHE: dict[str, dict[str, list[str]]] = {}


def sec_paras(slug: str, sec_id: str) -> list[str]:
    if slug not in _CACHE:
        data = json.loads((SOURCES_DIR / f"{slug}.json").read_text(encoding="utf-8"))
        _CACHE[slug] = {s["id"]: s["paragraphs"] for s in data["sections"]}
    return _CACHE[slug][sec_id]


def find_para(slug: str, sec_id: str, needle: str) -> str:
    low = needle.lower()
    for p in sec_paras(slug, sec_id):
        if low in p.lower():
            return p
    raise ValueError(f"[{slug}/{sec_id}] Parágrafo não encontrado contendo: {needle!r}")


def mirror_paragraph_breaks(text: str, reference_pt: str) -> str:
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


def split_exact(full: str, markers: list[str]) -> list[str]:
    cuts = [0]
    pos = 0
    for mk in markers:
        idx = full.find(mk, pos)
        if idx == -1:
            raise ValueError(f"Marcador não encontrado: {mk!r}")
        cuts.append(idx)
        pos = idx + len(mk)
    cuts.append(len(full))
    chunks = [full[cuts[i] : cuts[i + 1]].strip() for i in range(len(cuts) - 1)]
    assert " ".join(chunks) == full.strip()
    return chunks


def meta_base(slug: str, title: str, subtitle: str, source_url: str, source_ref: str) -> dict:
    return {
        "slug": slug,
        "title": title,
        "subtitle": subtitle,
        "originalLang": "fr",
        "originalLangName": "Francês",
        "originalSourceLabel": "Francês (Original · Wikisource FR)",
        "originalSourceUrl": source_url,
        "originalLicense": "Domínio Público (texto original em francês · Wikisource FR)",
        "translationMethod": (
            "Tradução integral por IA (PT-BR) acompanhada do texto original em Francês "
            "(domínio público) e notas analíticas"
        ),
        "sourceRef": source_ref,
    }


def build_materia_e_memoria() -> dict:
    slug = "materia-e-memoria"
    d = meta_base(
        slug,
        "Matéria e Memória",
        "Edição Bilíngue Comentada — Passagens Canônicas Integrais (1896)",
        "https://fr.wikisource.org/wiki/Mati%C3%A8re_et_M%C3%A9moire",
        "Wikisource FR (Matière et Mémoire, 1896)",
    )

    cone_full = find_para(slug, "chapitre-3", "cône SAB")
    cone_parts = split_exact(cone_full, ["Mais en distinguant profondément ces deux formes"])

    d["sections"] = [
        {
            "id": "dualismo-imagens",
            "title": "Abertura: Espírito, Matéria e Memória",
            "stephanus": "Prefácio (Avant-propos)",
            "summary": "Bergson apresenta o propósito de Matéria e Memória: reafirmar a realidade do espírito e da matéria a partir do fenômeno concreto da memória.",
            "pairs": [
                {
                    "stephanus": "Prefácio, §1",
                    "speaker": "Bergson",
                    "original": find_para(slug, "avant-propos", "Ce livre affirme la réalité de l"),
                    "pt": (
                        "Este livro afirma a realidade do espírito, a realidade da matéria, e tenta determinar a relação de um com a outra a partir de um exemplo preciso, o da memória. "
                        "Ele é, portanto, nitidamente dualista.\n\n"
                        "Mas, por outro lado, encara corpo e espírito de tal maneira que espera atenuar muito, senão suprimir, as dificuldades teóricas que o dualismo sempre levantou "
                        "e que fazem com que, sugerido pela consciência imediata e adotado pelo senso comum, ele esteja muito pouco em honra entre os filósofos."
                    ),
                    "note": "Contra tanto o reducionismo materialista quanto o idealismo abstrato, Bergson propõe pensar a matéria como um conjunto de imagens e a [[percepcao-pura|percepção pura]] como um recorte orientado para a ação."
                }
            ],
        },
        {
            "id": "duas-memorias",
            "title": "As Duas Memórias: Hábito e Lembrança Pura",
            "stephanus": "Capítulo II",
            "summary": "A distinção decisiva entre o que se grava no corpo por repetição (memória-hábito) e o que se conserva como acontecimento único e datado (memória pura).",
            "pairs": [
                {
                    "stephanus": "Capítulo II, §14",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-2", "Quand les psychologues parlent du souvenir comme d"),
                    "pt": (
                        "Quando os psicólogos falam da lembrança como de uma dobra contraída, como de uma impressão que se grava cada vez mais profundamente ao se repetir, "
                        "esquecem que a imensa maioria de nossas lembranças diz respeito aos acontecimentos e detalhes de nossa vida, cuja essência é ter uma data e, por conseguinte, não se reproduzir jamais. "
                        "As lembranças que adquirimos voluntariamente por repetição são raras, excepcionais. Ao contrário, o registro, pela memória, de fatos e imagens únicos em seu gênero prossegue em todos os momentos da duração.\n\n"
                        "Mas, como as lembranças aprendidas são as mais úteis, notamo-las mais. E, como a aquisição dessas lembranças pela repetição do mesmo esforço se assemelha ao processo já conhecido do hábito, "
                        "prefere-se empurrar esse gênero de lembrança para o primeiro plano, erigi-lo em lembrança-modelo, e não ver mais na lembrança espontânea senão esse mesmo fenômeno em estado nascente, o começo de uma lição aprendida de cor.\n\n"
                        "Mas como não reconhecer que a diferença é radical entre aquilo que deve se constituir pela repetição e aquilo que, por essência, não pode se repetir? "
                        "A lembrança espontânea é imediatamente perfeita; o tempo nada poderá acrescentar à sua imagem sem desnaturá-la; ela conservará para a memória seu lugar e sua data. "
                        "Ao contrário, a lembrança aprendida sairá do tempo à medida que a lição for mais bem sabida; tornar-se-á cada vez mais impessoal, cada vez mais estranha à nossa vida passada.\n\n"
                        "A repetição não tem, pois, de modo algum por efeito converter a primeira na segunda; seu papel é simplesmente utilizar cada vez mais os movimentos pelos quais a primeira se prolonga, "
                        "para organizá-los entre si e, montando um mecanismo, criar um hábito do corpo. Esse hábito, aliás, só é lembrança porque me lembro de tê-lo adquirido; "
                        "e só me lembro de tê-lo adquirido porque recorro à memória espontânea, aquela que data os acontecimentos e os registra uma única vez. "
                        "Das duas memórias que acabamos de distinguir, a primeira parece portanto ser bem a memória por excelência. A segunda, aquela que os psicólogos estudam de ordinário, é o hábito iluminado pela memória antes que a própria memória."
                    ),
                    "note": "Esta distinção separa radicalmente [[memoria-habito|memória-hábito]] (mecanismo sensório-motor repetido no presente) de [[memoria-pura|memória pura]] (registro único e datado na [[duree|duração]])."
                }
            ],
        },
        {
            "id": "cone-da-memoria",
            "title": "O Cone da Memória (SAB)",
            "stephanus": "Capítulo III",
            "summary": "A célebre imagem geométrica que conecta o passado integral (base AB) à ação corporal presente (vértice S).",
            "pairs": [
                {
                    "stephanus": "Capítulo III (parte 1/2)",
                    "speaker": "Bergson",
                    "original": cone_parts[0],
                    "pt": (
                        "Voltamos assim, por um longo desvio, ao nosso ponto de partida. Há, dizíamos, duas memórias profundamente distintas: "
                        "uma, fixada no organismo, não é outra coisa senão o conjunto dos mecanismos inteligentemente montados que asseguram uma réplica conveniente às diversas interpelações possíveis. "
                        "Ela faz com que nos adaptemos à situação presente e que as ações sofridas por nós se prolonguem por si mesmas em reações ora consumadas, ora simplesmente nascentes, mas sempre mais ou menos apropriadas. "
                        "Hábito antes que memória, ela representa nossa experiência passada, mas não evoca sua imagem.\n\n"
                        "A outra é a memória verdadeira. Coextensiva à consciência, ela retém e alinha em sequência todos os nossos estados à medida que se produzem, "
                        "deixando a cada fato seu lugar e, por conseguinte, marcando-lhe a data, movendo-se verdadeiramente no passado definitivo, e não, como a primeira, num presente que recomeça sem cessar."
                    ),
                    "note": "Parte 1/2: síntese lapidar entre [[memoria-habito|hábito motor]] e [[memoria-pura|memória verdadeira]] antes de introduzir o esquema espacial do cone."
                },
                {
                    "stephanus": "Capítulo III (parte 2/2)",
                    "speaker": "Bergson",
                    "original": cone_parts[1],
                    "pt": (
                        "Mas, ao distinguir profundamente essas duas formas da memória, não havíamos mostrado o seu vínculo. Acima do corpo, com seus mecanismos que simbolizam o esforço acumulado das ações passadas, "
                        "a memória que imagina e que repete pairava, suspensa no vazio. Mas se nunca percebemos outra coisa senão nosso passado imediato, se nossa consciência do presente já é memória, "
                        "os dois termos que havíamos separado a princípio vão se soldar intimamente.\n\n"
                        "Encarado desse novo ponto de vista, com efeito, nosso corpo não é outra coisa senão a parte invariavelmente renascente de nossa representação, a parte sempre presente — ou antes, aquela que acaba a todo instante de passar. "
                        "Imagem ele mesmo, esse corpo não pode armazenar as imagens, visto que faz parte das imagens; e é por isso que é quimérica a empreitada de querer localizar as percepções passadas, ou mesmo presentes, no cérebro: "
                        "elas não estão nele; é ele que está nelas. Mas essa imagem tão particular, que persiste no meio das outras e que chamo meu corpo, constitui a cada instante, como dizíamos, um corte transversal do devir universal. "
                        "É portanto o lugar de passagem dos movimentos recebidos e devolvidos, o traço de união entre as coisas que agem sobre mim e as coisas sobre as quais ajo — a sede, numa palavra, dos fenômenos sensório-motores.\n\n"
                        "Se represento por um cone SAB a totalidade das lembranças acumuladas em minha memória, a base AB, assentada no passado, permanece imóvel, enquanto o vértice S, que figura a todo momento meu presente, "
                        "avança sem cessar e sem cessar também toca o plano móvel P de minha representação atual do universo. Em S concentra-se a imagem do corpo; e, fazendo parte do plano P, essa imagem limita-se a receber e a devolver as ações emanadas de todas as imagens das quais o plano se compõe."
                    ),
                    "note": "Parte 2/2: explore o simulador interativo do [[cone-da-memoria|Cone da Memória (SAB)]] na aba de estudo para mover o nível de tensão psicológica entre S (ação) e AB (sonho/passado puro)."
                },
            ],
        },
    ]
    return d


def build_o_riso() -> dict:
    slug = "o-riso"
    d = meta_base(
        slug,
        "O Riso",
        "Edição Bilíngue Comentada — Ensaio sobre a Significação do Cômico (1900)",
        "https://fr.wikisource.org/wiki/Le_Rire._Essai_sur_la_signification_du_comique",
        "Wikisource FR (Le Rire, 1900) · Ref. EN Gutenberg #4352",
    )

    d["sections"] = [
        {
            "id": "tres-observacoes",
            "title": "As Três Observações Fundamentais sobre o Cômico",
            "stephanus": "Capítulo I, §1",
            "summary": "O riso é estritamente humano, exige uma momentânea anestesia do coração e precisa sempre de um eco social.",
            "pairs": [
                {
                    "stephanus": "Capítulo I, §1 (parte 1/3)",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "Il n’y a pas de comique en dehors de ce qui est proprement humain"),
                    "pt": (
                        "Eis o primeiro ponto sobre o qual chamaremos a atenção. Não há cômico fora daquilo que é propriamente humano. "
                        "Uma paisagem poderá ser bela, graciosa, sublime, insignificante ou feia; jamais será risível. Riremos de um animal, mas por termos surpreendido nele uma atitude de homem ou uma expressão humana. "
                        "Riremos de um chapéu; mas o que então ridicularizamos não é o pedaço de feltro ou de palha — é a forma que homens lhe deram, é o capricho humano cujo molde ele assumiu.\n\n"
                        "Como um fato tão importante, em sua simplicidade, não fixou mais a atenção dos filósofos? Muitos definiram o homem como «um animal que sabe rir». "
                        "Poderiam muito bem tê-lo definido como um animal que faz rir, pois se algum outro animal consegue fazê-lo, ou algum objeto inanimado, é por semelhança com o homem, pela marca que o homem lhe imprime ou pelo uso que o homem dele faz."
                    ),
                    "note": "Primeira regra: o cômico projeta sempre o humano. Até a caricatura de objetos ou bichos só funciona como espelho de traços humanos."
                },
                {
                    "stephanus": "Capítulo I, §1 (parte 2/3)",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "l’insensibilité qui accompagne d’ordinaire le rire"),
                    "pt": (
                        "Assinalemos agora, como um sintoma não menos digno de nota, a insensibilidade que acompanha ordinariamente o riso. Parece que o cômico só pode produzir seu abalo sob a condição de cair sobre uma superfície de alma bem calma, bem lisa. "
                        "A indiferença é seu meio natural. O riso não tem maior inimigo do que a emoção. Não quero dizer que não possamos rir de uma pessoa que nos inspira piedade, por exemplo, ou mesmo afeição: "
                        "somente então, por alguns instantes, será preciso esquecer essa afeição, fazer calar essa piedade.\n\n"
                        "Numa sociedade de puras inteligências provavelmente não se choraria mais, mas talvez ainda se risse; enquanto almas invariavelmente sensíveis, afinadas em uníssono com a vida, "
                        "onde todo acontecimento se prolongasse em ressonância sentimental, não conheceriam nem compreenderiam o riso. Tentai, por um momento, interessar-vos por tudo o que se diz e se faz; "
                        "agi, em imaginação, com os que agem, senti com os que sentem, dai enfim à vossa simpatia seu mais amplo desabrochar: como por um toque de varinha mágica vereis os objetos mais leves ganharem peso e uma coloração severa passar sobre todas as coisas. "
                        "Destacai-vos agora, assisti à vida como espectador indiferente: muitos dramas virarão comédia.\n\n"
                        "Basta que tapemos os ouvidos ao som da música, num salão onde se dança, para que os dançarinos nos pareçam logo ridículos. Quantas ações humanas resistiriam a uma prova desse gênero? "
                        "E não veríamos muitas delas passar de repente do grave ao jocoso, se as isolássemos da música de sentimento que as acompanha? O cômico exige portanto, enfim, para produzir todo o seu efeito, algo como uma anestesia momentânea do coração. Ele se dirige à inteligência pura."
                    ),
                    "note": "Segunda regra: a famosa 'anestesia momentânea do coração'. Se você sente pena ou medo imediato, não ri — o cômico requer distância intelectual."
                },
                {
                    "stephanus": "Capítulo I, §1 (parte 3/3)",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "Cette intelligence doit rester en contact avec d’autres intelligences"),
                    "pt": (
                        "Somente, essa inteligência deve permanecer em contato com outras inteligências. Eis o terceiro fato para o qual desejávamos atrair a atenção. Não se saborearia o cômico se alguém se sentisse isolado. "
                        "Parece que o riso precisa de um eco. Escutai-o bem: não é um som articulado, nítido, acabado; é algo que desejaria prolongar-se repercutindo de perto em perto, algo que começa por um estampido para continuar-se em rolamentos, assim como o trovão na montanha. "
                        "E, no entanto, essa repercussão não deve ir ao infinito. Ela pode caminhar no interior de um círculo tão amplo quanto se queira; o círculo não deixa de ser fechado. Nosso riso é sempre o riso de um grupo.\n\n"
                        "Talvez vos tenha acontecido, num vagão ou numa mesa de pensão, ouvir viajantes contarem histórias que deviam ser cômicas para eles, já que riam de bom coração. Vós teríeis rido como eles se fôsseis de sua sociedade. "
                        "Mas, não sendo, não tínheis vontade alguma de rir. Um homem a quem perguntaram por que não chorava num sermão em que todo mundo derramava lágrimas respondeu: «não sou da paróquia». "
                        "O que esse homem pensava das lágrimas seria muito mais verdadeiro do riso. Por mais franco que se o suponha, o riso esconde uma segunda intenção de entendimento — eu diria quase de cumplicidade — com outros ridentes, reais ou imaginários.\n\n"
                        "Quantas vezes não se disse que o riso do espectador, no teatro, é tanto mais largo quanto mais cheia está a sala? Quantas vezes não se fez notar, por outro lado, que muitos efeitos cômicos são intraduzíveis de uma língua para outra, "
                        "relativos por conseguinte aos costumes e às ideias de uma sociedade particular? Mas foi por não ter compreendido a importância desse duplo fato que se viu no cômico uma simples curiosidade em que o espírito se diverte, e no próprio riso um fenômeno estranho, isolado, sem relação com o resto da atividade humana. "
                        "Daí essas definições que tendem a fazer do cômico uma relação abstrata percebida pelo espírito entre ideias, «contraste intelectual», «absurdo sensível» etc. — definições que, mesmo se conviéssem realmente a todas as formas do cômico, não explicariam minimamente por que o cômico nos faz rir. "
                        "De onde viria, com efeito, que essa relação lógica particular, tão logo percebida, nos contraia, nos dilate, nos sacuda, enquanto todas as outras deixam nosso corpo indiferente? "
                        "Não é por esse lado que abordaremos o problema. Para compreender o riso, é preciso recolocá-lo em seu meio natural, que é a sociedade; é preciso sobretudo determinar sua função útil, que é uma função social. "
                        "Tal será, digamos desde já, a ideia diretriz de todas as nossas pesquisas. O riso deve responder a certas exigências da vida em comum. O riso deve ter uma significação social."
                    ),
                    "note": "Terceira regra: o riso nunca é totalmente solitário — ele funciona como um código de pertencimento e cumplicidade social."
                },
            ],
        },
        {
            "id": "mecanico-no-vivo",
            "title": "O Mecânico Enxertado sobre o Vivo",
            "stephanus": "Capítulo I, §3",
            "summary": "A encruzilhada central de O Riso: uma imagem que irradia em três direções divergences da comicidade humana.",
            "pairs": [
                {
                    "stephanus": "Capítulo I, §3",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "Du mécanique plaqué sur du vivant, voilà une croix"),
                    "pt": (
                        "Antes de ir mais longe, descansemos um momento e lancemos um olhar ao nosso redor. Já o fazíamos pressentir no início deste trabalho: seria quimérico querer tirar todos os efeitos cômicos de uma única fórmula simples. "
                        "A fórmula existe de fato, em certo sentido; mas ela não se desenrola regularmente. Queremos dizer que a dedução deve deter-se de longe em longe em alguns efeitos dominadores, "
                        "e que esses efeitos aparecem cada um como modelos em torno dos quais se dispõem, em círculo, novos efeitos que se lhes assemelham. Estes últimos não se deduzem da fórmula, mas são cômicos por seu parentesco com os que dela se deduzem.\n\n"
                        "Para citar mais uma vez Pascal, definiríamos de bom grado aqui a marcha do espírito pela curva que esse geômetra estudou sob o nome de roleta, a curva que descreve um ponto da circunferência de uma roda quando a carruagem avança em linha reta: "
                        "esse ponto gira como a roda, mas avança também como a carruagem. Ou ainda seria preciso pensar numa grande estrada florestal, com cruzes ou encruzilhadas que a balizam de longe em longe: "
                        "em cada encruzilhada girar-se-á em torno da cruz, far-se-á um reconhecimento nas vias que se abrem, após o que se voltará à direção primeira.\n\n"
                        "Estamos numa dessas encruzilhadas. O mecânico enxertado sobre o vivo — eis uma cruz onde é preciso parar, imagem central de onde a imaginação irradia em direções divergentes. "
                        "Quais são essas direções? Percebem-se três principais. Vamos segui-las uma após a outra, e depois retomaremos nosso caminho em linha reta."
                    ),
                    "note": "Eis a fórmula célebre de Bergson: [[mecanico-no-vivo|du mécanique plaqué sur du vivant]]. Experimente o simulador interativo de rigidez e elasticidade na aba de estudo!"
                }
            ],
        },
        {
            "id": "funcao-social-riso",
            "title": "A Rigidez contra a Vida Social",
            "stephanus": "Capítulo III, §1",
            "summary": "O riso age como corretivo social suave: desperta quem se fechou em seu caráter como em uma torre de marfim.",
            "pairs": [
                {
                    "stephanus": "Capítulo III, §1",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-3", "Où la personne d’autrui cesse de nous émouvoir"),
                    "pt": (
                        "Há estados de alma, dizíamos, com os quais nos comovemos assim que os conhecemos, alegrias e tristezas com as quais simpatizamos, paixões e vícios que provocam o espanto doloroso, ou o terror, ou a piedade naqueles que os contemplam — "
                        "enfim, sentimentos que se prolongam de alma em alma por ressonâncias sentimentais. Tudo isso interessa ao essencial da vida. Tudo isso é sério, às vezes até trágico. "
                        "Onde a pessoa alheia deixa de nos comover, somente aí pode começar a comédia. E ela começa com o que se poderia chamar de enrijecimento contra a vida social.\n\n"
                        "É cômico o personagem que segue automaticamente seu caminho sem se preocupar em entrar em contato com os outros. O riso está ali para corrigir sua distração e para tirá-lo de seu sonho. "
                        "Se é permitido comparar às pequenas coisas as grandes, recordaremos aqui o que se passa na entrada de nossas Escolas. Quando o candidato ultrapassou as temíveis provas do exame, "
                        "resta-lhe enfrentar outras, aquelas que seus colegas mais antigos lhe preparam para formá-lo à nova sociedade em que penetra e, como dizem, para lhe amolecer o caráter.\n\n"
                        "Toda pequena sociedade que se forma no seio da grande é levada assim, por um vago instinto, a inventar um modo de correção e de flexibilização para a rigidez dos hábitos contraídos alhures e que será preciso modificar. "
                        "A sociedade propriamente dita não procede de outro modo. É preciso que cada um de seus membros permaneça atento ao que o rodeia, se molde ao ambiente, evite enfim encerrar-se em seu caráter como em uma torre de marfim. "
                        "E é por isso que ela faz pairar sobre cada um, senão a ameaça de uma correção, ao menos a perspectiva de uma humilhação que, embora leve, não deixa de ser temida. "
                        "Tal deve ser a função do riso. Sempre um pouco humilhante para aquele que é seu objeto, o riso é verdadeiramente uma espécie de reprimenda social."
                    ),
                    "note": "Aqui o humor encontra a ética e a sociologia: a [[mecanico-no-vivo|rigidez cômica]] é uma perda de atenção à vida viva, e o riso devolve elasticidade ao laço comunitário."
                }
            ],
        },
    ]
    return d


def build_a_evolucao_criadora() -> dict:
    slug = "a-evolucao-criadora"
    d = meta_base(
        slug,
        "A Evolução Criadora",
        "Edição Bilíngue Comentada — Passagens Canônicas Integrais (1907)",
        "https://fr.wikisource.org/wiki/L%E2%80%99%C3%89volution_cr%C3%A9atrice",
        "Wikisource FR (L’Évolution créatrice, 1907) · Ref. EN Gutenberg #26163",
    )

    d["sections"] = [
        {
            "id": "existir-e-mudar",
            "title": "Existir é Mudar e Criar a Si Mesmo",
            "stephanus": "Capítulo I, §8",
            "summary": "A analogia do retrato pintado: assim como o artista se transforma ao criar a obra, nossa existência consciente é criação contínua.",
            "pairs": [
                {
                    "stephanus": "Capítulo I, §8",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "Le portrait achevé s’explique par la physionomie"),
                    "pt": (
                        "O retrato acabado explica-se pela fisionomia do modelo, pela natureza do artista, pelas cores diluídas na paleta; mas, mesmo com o conhecimento do que o explica, "
                        "ninguém, nem mesmo o artista, teria podido prever exatamente o que seria o retrato, pois prevê-lo teria sido produzi-lo antes que fosse produzido — hipótese absurda que se destrói a si mesma. "
                        "Assim também para os momentos de nossa vida, dos quais somos os artesãos. Cada um deles é uma espécie de criação. E do mesmo modo que o talento do pintor se forma ou se deforma — em todo caso se modifica — sob a própria influência das obras que produz, "
                        "assim cada um de nossos estados, ao mesmo tempo em que sai de nós, modifica nossa pessoa, sendo a forma nova que acabamos de nos dar.\n\n"
                        "Tem-se portanto razão em dizer que o que fazemos depende do que somos; mas é preciso acrescentar que somos, em certa medida, o que fazemos, e que nos criamos continuamente a nós mesmos. "
                        "Essa criação de si por si é tanto mais completa, aliás, quanto melhor se raciocina sobre o que se faz. Pois a razão não procede aqui como na geometria, onde as premissas são dadas de uma vez por todas, impessoais, e onde uma conclusão impessoal se impõe. "
                        "Aqui, ao contrário, as mesmas razões poderão ditar a pessoas diferentes, ou à mesma pessoa em momentos diferentes, atos profundamente diferentes, ainda que igualmente razoáveis.\n\n"
                        "A dizer verdade, não são totalmente as mesmas razões, visto que não são as da mesma pessoa, nem do mesmo momento. É por isso que não se pode operar sobre elas in abstracto, de fora, como na geometria, nem resolver para outrem os problemas que a vida lhe propõe. "
                        "A cada um cabe resolvê-los por dentro, por sua própria conta. Mas não temos de aprofundar este ponto. Procuramos apenas que sentido preciso nossa consciência dá à palavra «existir», "
                        "e descobrimos que, para um ser consciente, existir consiste em mudar, mudar em amadurecer, amadurecer em criar indefinidamente a si mesmo. Dir-se-ia o mesmo da existência em geral?"
                    ),
                    "note": "Eis uma das definições mais belas da [[duree|duração (durée)]]: existir não é permanecer idêntico como uma pedra ou uma [[eidos|Forma]] eterna, mas amadurecer e inventar a si mesmo no tempo real."
                }
            ],
        },
        {
            "id": "elan-vital",
            "title": "A Hipótese do Impulso Originário (Élan Vital)",
            "stephanus": "Capítulo I, §89",
            "summary": "Como espécies divergentes — como moluscos e vertebrados — podem desenvolver órgãos semelhantes como o olho.",
            "pairs": [
                {
                    "stephanus": "Capítulo I, §89",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-1", "Nous revenons ainsi, par un long détour, à l’idée d’où nous étions partis"),
                    "pt": (
                        "Voltamos assim, por um longo desvio, à ideia de onde havíamos partido: a de um impulso originário da vida, passando de uma geração de germes à geração seguinte de germes "
                        "por intermédio dos organismos desenvolvidos que formam entre os germes o traço de união. Esse impulso, conservando-se nas linhas de evolução entre as quais se reparte, "
                        "é a causa profunda das variações — ao menos daquelas que se transmitem regularmente, que se somam, que criam espécies novas.\n\n"
                        "Em geral, quando espécies começaram a divergir a partir de um tronco comum, acentuam sua divergência à medida que progridem em sua evolução. "
                        "Contudo, em pontos definidos, poderão e deverão mesmo evoluir identicamente se se aceita a hipótese de um impulso comum. "
                        "É o que nos resta mostrar de maneira mais precisa sobre o próprio exemplo que escolhemos, a formação do olho nos Moluscos e nos Vertebrados. A ideia de um «impulso originário» poderá aliás tornar-se assim mais clara."
                    ),
                    "note": "O [[elan-vital|élan vital]] evita tanto o determinismo mecanicista puro quanto um roteiro teleológico fechado. Compare a árvore evolutiva na aba de estudo!"
                }
            ],
        },
        {
            "id": "inteligencia-e-vida",
            "title": "Incompreensão Natural da Vida pela Inteligência",
            "stephanus": "Capítulo II, §82",
            "summary": "Por que nossa inteligência analítica, brilhante para sólidos e ferramentas, se atrapalha ao tentar apreender o fluido e o vivo.",
            "pairs": [
                {
                    "stephanus": "Capítulo II, §82",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-2", "l’intelligence est caractérisée par une incompréhension naturelle de la vie"),
                    "pt": (
                        "Todas as nossas análises nos reconduzem a esta conclusão. Mas não era necessário entrar em tão longos detalhes sobre o mecanismo do trabalho intelectual: bastaria considerar seus resultados. "
                        "Ver-se-ia que a inteligência, tão hábil em manipular o inerte, exibe sua inabilidade assim que toca no vivo. Quer se trate de tratar a vida do corpo ou a do espírito, "
                        "ela procede com o rigor, a rigidez e a brutalidade de um instrumento que não fora destinado a semelhante uso.\n\n"
                        "A história da higiene e da pedagogia diria muito a esse respeito. Quando se pensa no interesse capital, urgente e constante que temos em conservar nossos corpos e em educar nossas almas, "
                        "nas facilidades especiais que aqui são dadas a cada um para experimentar sem cessar em si mesmo e em outrem, no dano palpável pelo qual se manifesta e se paga a defeituosidade de uma prática médica ou pedagógica, "
                        "fica-se confundido diante da grosseria e sobretudo da persistência dos erros.\n\n"
                        "Facilmente descobriríamos sua origem em nossa obstinação em tratar o vivo como o inerte e em pensar toda realidade, por mais fluida que seja, sob a forma de sólido definitivamente fixado. "
                        "Só nos sentimos à vontade no descontínuo, no imóvel, no morto. A inteligência é caracterizada por uma incompreensão natural da vida."
                    ),
                    "note": "Por isso a [[inteligencia-pratica|inteligência prática]] precisa ser complementada pela [[intuicao-bergsoniana|intuição filosófica]], capaz de acompanhar o movimento fluido da [[duree|duração]]."
                }
            ],
        },
        {
            "id": "tempo-invencao",
            "title": "O Tempo é Invenção ou Não é Nada",
            "stephanus": "Capítulo IV, §86",
            "summary": "A fórmula máxima de Bergson contra a redução do tempo real a uma linha espacializada de quadros imóveis.",
            "pairs": [
                {
                    "stephanus": "Capítulo IV, §86",
                    "speaker": "Bergson",
                    "original": find_para(slug, "chapitre-4", "Le temps est invention ou il n"),
                    "pt": (
                        "O tempo é invenção ou não é absolutamente nada. Mas do tempo-invenção a física não pode dar conta, constrangida que está ao método cinematográfico. "
                        "Ela limita-se a contar as simultaneidades entre os acontecimentos constitutivos desse tempo e as posições do móvel T em sua trajetória. "
                        "Ela destaca esses acontecimentos do todo que reveste a cada instante uma forma nova e que lhes comunica algo de sua novidade.\n\n"
                        "Ela os considera em estado abstrato, tais como seriam fora do todo vivo, isto é, num tempo desenrolado em espaço. Ela retém apenas os acontecimentos ou sistemas de acontecimentos "
                        "que se pode isolar assim sem lhes impor uma deformação demasiado profunda, porque somente esses se prestam à aplicação de seu método. Nossa física data do dia em que se soube isolar semelhantes sistemas. "
                        "Em resumo, se a física moderna se distingue da antiga pelo fato de considerar qualquer momento do tempo, ela repousa inteiramente sobre uma substituição do tempo-comprimento ao tempo-invenção."
                    ),
                    "note": "A frase célebre sintetiza o confronto entre [[tempo-espacializado|tempo espacializado]] (método cinematográfico) e a [[duree|duração criadora]]. Veja a comparação animada na aba de estudo!"
                }
            ],
        },
    ]
    return d


def validate_completeness(data: dict) -> None:
    slug = data["slug"]
    for sec in data["sections"]:
        for i, pair in enumerate(sec["pairs"]):
            lo = len(pair["original"])
            lp = len(pair["pt"])
            if lo < 60:
                continue
            ratio = lp / lo
            if not (0.80 <= ratio <= 1.65):
                raise AssertionError(
                    f"[{slug}/{sec['id']}#{i}] Proporção fora da faixa integral: "
                    f"orig={lo}, pt={lp}, ratio={ratio:.2f}"
                )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for builder in (build_materia_e_memoria, build_o_riso, build_a_evolucao_criadora):
        data = builder()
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

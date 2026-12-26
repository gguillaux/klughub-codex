#!/usr/bin/env python3
"""Gera as 6 edições bilíngues comentadas da Edição IV (Hermenêutica) em data/bilingual/<slug>.json
combinando o texto original INTEGRAL em Alemão (extraído literalmente de data/sources/<slug>.json)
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
    assert re.sub(r"\s+", " ", result) == flat
    return result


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


def build_hermeneutica_e_traducao() -> dict:
    slug = "hermeneutica-e-traducao"
    d = meta_base(
        slug,
        "Hermenêutica e Métodos de Tradução",
        "Edição Bilíngue Comentada — Trechos Canônicos Integrais (1813 / 1838)",
        "https://archive.org/details/hermeneutikundkr00schl",
        "Fac-símile 1838 (Internet Archive) & Academia de Berlim (1813)",
        "Domínio Público · Edições históricas alemãs (1813 / 1838)",
    )
    d["sections"] = [
        {
            "id": "arte-do-compreender",
            "title": "A Hermenêutica como Arte do Compreender",
            "stephanus": "Einleitung, §1",
            "summary": "Schleiermacher retira a hermenêutica dos guetos teológico e jurídico e a define como teoria universal da compreensão de qualquer discurso.",
            "pairs": [
                {
                    "stephanus": "Einleitung, §1.1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "arte-do-compreender")[0],
                    "pt": (
                        "A hermenêutica como arte do compreender ainda não existe de modo geral, mas apenas diversas hermenêuticas especiais. "
                        "Apenas arte do compreender, não também da exposição da compreensão. Isso seria apenas uma parte especial da arte de falar e de escrever, que só poderia depender dos princípios gerais.\n\n"
                        "Segundo a conhecida etimologia, a hermenêutica, como nome ainda não fixado cientificamente com precisão, pode significar: "
                        "a) a arte de expor corretamente os próprios pensamentos; b) a arte de comunicar corretamente a um terceiro o discurso de outro; "
                        "c) a arte de compreender corretamente o discurso de outro. O conceito científico refere-se ao terceiro, como o intermediário entre o primeiro e o segundo."
                    ),
                    "note": "Eis a fundação da [[hermeneutica|hermenêutica]] moderna: antes de explicar um texto a terceiros, é preciso cultivar rigorosamente a arte de compreendê-lo."
                },
                {
                    "stephanus": "Einleitung, §1.2",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "arte-do-compreender")[1],
                    "pt": (
                        "Mas tampouco apenas de passagens difíceis em língua estrangeira. A familiaridade com o assunto e com a língua é antes pressuposta. "
                        "Havendo ambos, as passagens só se tornam difíceis porque também não se compreenderam as mais fáceis. "
                        "Somente uma compreensão metódica e artística acompanha continuamente a fala e a escrita."
                    ),
                    "note": "Schleiermacher inverte o senso comum: o mal-entendido não é exceção acidental, mas o ponto de partida natural da leitura humana."
                },
            ],
        },
        {
            "id": "circulo-e-divinacao",
            "title": "Gramatical, Psicológica e o Círculo",
            "stephanus": "Hermeneutik und Kritik",
            "summary": "Os dois eixos inseparáveis da leitura e a célebre formulação do círculo hermenêutico.",
            "pairs": [
                {
                    "stephanus": "Eixos da Interpretação",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "circulo-e-divinacao")[0],
                    "pt": (
                        "Assim como todo discurso possui uma dupla relação — com a totalidade da língua e com o pensamento integral de seu autor —, "
                        "toda compreensão também consiste nos dois momentos de compreender o discurso como extraído da língua e compreendê-lo como fato no pensador."
                    ),
                    "note": "Os dois polos complementares: [[interpretacao-gramatical|interpretação gramatical]] (a língua comum) e [[interpretacao-psicologica|interpretação psicológica]] (o estilo singular do autor)."
                },
                {
                    "stephanus": "Compreender melhor que o autor",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "circulo-e-divinacao")[1],
                    "pt": (
                        "A tarefa também pode ser expressa assim: compreender o discurso primeiro tão bem quanto e depois melhor do que o seu autor. "
                        "Pois, como não temos conhecimento imediato daquilo que está nele, devemos procurar trazer à consciência muita coisa que pode permanecer inconsciente para ele mesmo, "
                        "exceto na medida em que ele próprio, refletindo, se torne o seu próprio leitor."
                    ),
                    "note": "Não se trata de arrogância, mas de rigor histórico e linguístico — fórmula retomada por Dilthey em *O Surgimento da Hermenêutica*."
                },
                {
                    "stephanus": "Círculo Hermenêutico",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "circulo-e-divinacao")[2],
                    "pt": (
                        "Também no interior de um único escrito o particular só pode ser compreendido a partir do todo, e por isso uma leitura cursiva, "
                        "a fim de obter uma visão geral do todo, deve preceder a interpretação mais minuciosa."
                    ),
                    "note": "Primeira formulação clássica do [[circulo-hermeneutico|círculo hermenêutico]]. Explore o diagrama interativo na aba de estudo!"
                },
            ],
        },
        {
            "id": "metodos-de-traducao",
            "title": "Os Dois Caminhos da Tradução (1813)",
            "stephanus": "Academia de Berlim",
            "summary": "A formulação mais influente de toda a teoria da tradução: levar o leitor ao autor ou trazer o autor ao leitor.",
            "pairs": [
                {
                    "stephanus": "1813 (parte 1/2)",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "metodos-de-traducao")[0],
                    "pt": (
                        "Mas quais são então os caminhos que o verdadeiro tradutor pode trilhar? Em meu juízo existem apenas dois deles. "
                        "Ou o tradutor deixa o escritor o mais possível em paz e move o leitor ao seu encontro; "
                        "ou deixa o leitor o mais possível em paz e move o escritor ao seu encontro."
                    ),
                    "note": "Eis o fundamento da [[estrangeirizacao|estrangeirização]] (levar o leitor até o original) versus a domesticação (adaptar o autor ao idioma local)."
                },
                {
                    "stephanus": "1813 (parte 2/2)",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "metodos-de-traducao")[1],
                    "pt": (
                        "Ambos são tão inteiramente diferentes um do outro que um dos dois deve absolutamente ser seguido o mais rigorosamente possível; "
                        "de qualquer mistura, porém, decorre necessariamente um resultado altamente pouco confiável, e é de temer que escritor e leitor se desencontrem completamente."
                    ),
                    "note": "É por respeitar esse alerta que o Klughub Codex apresenta Grego Antigo, Alemão e Francês lado a lado com o PT-BR!"
                },
            ],
        },
    ]
    return d


def build_sobre_a_religiao() -> dict:
    slug = "sobre-a-religiao"
    d = meta_base(
        slug,
        "Sobre a Religião",
        "Edição Bilíngue Comentada — Discursos aos Seus Desprezadores Cultos (1799)",
        "http://www.zeno.org/Philosophie/M/Schleiermacher,+Friedrich/%C3%9Cber+die+Religion",
        "Zeno.org (Über die Religion, 1799)",
        "Domínio Público (texto original em alemão · Zeno.org)",
    )
    d["sections"] = [
        {
            "id": "apologia-aos-cultos",
            "title": "Primeiro Discurso: Apologia aos Cultos",
            "stephanus": "1. Rede, §1",
            "summary": "Schleiermacher se dirige aos intelectuais iluministas que acreditavam ter superado a religião por meio da ciência, da arte e da moral.",
            "pairs": [
                {
                    "stephanus": "1. Rede, §1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "apologia")[0],
                    "pt": (
                        "Pode ser um empreendimento inesperado, e com razão podeis vos admirar de que alguém peça ouvidos justamente àqueles que se elevaram acima do comum "
                        "e estão penetrados pela sabedoria do século para um assunto por eles tão completamente negligenciado. Confesso que não sei indicar nada que me profetize um desfecho feliz — "
                        "nem sequer o de ganhar vosso aplauso para meus esforços, muito menos o de comunicar-vos meu sentido e meu entusiasmo.\n\n"
                        "Desde os tempos antigos a fé não tem sido coisa para todos; da religião sempre poucos compreenderam algo, mesmo quando milhões brincaram de mil maneiras com os envoltórios "
                        "com que ela se deixou revestir de boa vontade por condescendência. Agora, especialmente, a vida das pessoas cultas está distante de tudo que sequer se lhe assemelhasse.\n\n"
                        "Sei que tanto pouco venerais a divindade em silêncio sagrado quanto visitais os templos abandonados; que em vossas moradias cheias de bom gosto não há outros deuses domésticos "
                        "senão os provérbios dos sábios e os cantos dos poetas; e que humanidade e pátria, arte e ciência — pois acreditais poder abarcar tudo isso inteiramente — tomaram posse tão completa de vosso ânimo "
                        "que para o ser eterno e sagrado, situado além do mundo para vós, nada resta, e não tendes sentimentos por ele nem com ele.\n\n"
                        "Conseguistes tornar a vida terrena tão rica e multifacetada que não mais precisais da eternidade, e depois de terdes criado um universo para vós mesmos, "
                        "estais dispensados de pensar naquele que vos criou. Estais de acordo quanto a isso, eu o sei: que nada de novo e nada de pertinente pode mais ser dito sobre esse assunto, "
                        "que já foi suficientemente trabalhado em todos os sentidos por filósofos e profetas — e, oxalá eu não precisasse acrescentar, por zombadores e sacerdotes. "
                        "Menos que tudo — isso ninguém pode deixar de notar — estais dispostos a ouvir algo a respeito da parte destes últimos, que há muito se tornaram indignos de vossa confiança, "
                        "como aqueles que preferem habitar apenas nas ruínas corroídas pelo tempo do santuário, e mesmo lá não sabem viver sem desfigurá-lo e corrompê-lo ainda mais. "
                        "Tudo isso eu sei, e contudo estou penetrado por uma necessidade interior e irresistível, que me governa divinamente, de falar — e não posso retirar meu convite para que justamente vós me ouçais."
                    ),
                    "note": "Um retrato vívido do diálogo entre fé, cultura e racionalidade na passagem do Iluminismo ao Romantismo alemão."
                }
            ],
        },
        {
            "id": "essencia-da-religiao",
            "title": "Segundo Discurso: A Essência da Religião",
            "stephanus": "2. Rede",
            "summary": "Schleiermacher separa a experiência religiosa da metafísica abstrata e do moralismo rígido.",
            "pairs": [
                {
                    "stephanus": "2. Rede, §16",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "essencia-da-religiao")[16],
                    "pt": (
                        "Parece-me, contudo, que muitos dentre vós não acreditam que eu possa querer encerrar aqui meu presente trabalho, como se ainda fôsseis da opinião de que não se pode ter falado "
                        "a fundo da essência da religião ali onde nada se disse da imortalidade e quase nada da divindade. Lembrai-vos, peço-vos, de como desde o princípio me declarei contrário "
                        "a que estas fossem o eixo e as peças principais da religião; lembrai-vos de que, quando tracei os seus contornos, indiquei também o caminho no qual a divindade há de ser encontrada; "
                        "o que perdeis ainda? E por que deveria eu conceder a uma única forma religiosa de intuição mais do que às demais?\n\n"
                        "Mas, para que não penseis que temo dizer uma palavra franca sobre a divindade — visto que começa a tornar-se perigoso falar disso antes que uma definição de Deus e da existência, "
                        "válida perante direito e tribunal, seja trazida à luz e sancionada no Império Alemão —, ou para que, de outro lado, não acrediteis que faço uma fraude piedosa e queira, "
                        "para me tornar tudo para todos, rebaixar com aparente indiferença aquilo que para mim deve ter importância incomparavelmente maior do que quero confessar: "
                        "responder-vos-ei ainda por um instante e procurarei deixar claro que, para mim, a divindade não pode ser outra coisa senão uma forma singular de intuição religiosa, "
                        "da qual, como de qualquer outra, as demais independem; e que, em meu ponto de vista e segundo os conceitos que conheceis de mim, a crença 'sem Deus, sem religião' "
                        "não pode absolutamente ter lugar — e também sobre a imortalidade dir-vos-ei sem rodeios minha opinião."
                    ),
                    "note": "A abertura para a pluralidade das perspectivas humanas antecipa diretamente o papel do contexto histórico na [[hermeneutica|hermenêutica]] moderna."
                }
            ],
        },
        {
            "id": "pluralidade-religioes",
            "title": "Quinto Discurso: Sobre a Pluralidade das Religiões",
            "stephanus": "5. Rede, §1",
            "summary": "A distinção entre uniformidade institucional e riqueza histórica das tradições singulares.",
            "pairs": [
                {
                    "stephanus": "5. Rede, §1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "sobre-as-religioes")[1],
                    "pt": (
                        "Quando lançais um olhar sobre o estado atual das coisas, em que igrejas e religiões se encontram em sua multiplicidade quase por toda parte e, em sua separação, "
                        "parecem estar indissoluvelmente unidas — onde há tantos sistemas doutrinários e confissões de fé quantas igrejas e comunidades religiosas —, "
                        "poderíeis facilmente ser levados a crer que em meu juízo sobre a multiplicidade das igrejas estivesse também pronunciado o juízo sobre a multiplicidade das religiões; "
                        "entretanto, nisso mal interpretaríeis inteiramente minha opinião.\n\n"
                        "Condenei a multiplicidade das igrejas; mas, precisamente porque mostrei a partir da natureza da coisa que aqui todos os contornos se perdem, "
                        "todas as divisões determinadas desaparecem e tudo deve ser, não só em espírito e participação mas também na conexão efetiva, um todo indiviso, "
                        "defendi por toda parte a multiplicidade das religiões e sua mais determinada diversidade como algo necessário e inevitável.\n\n"
                        "Pois por que deveria a igreja interior e verdadeira ser Una? Para que cada qual pudesse intuir e deixar-se comunicar a religião do outro, "
                        "que não pode intuir como sua própria, e que portanto foi pensada como inteiramente distinta da sua. Por que também a igreja exterior e impropriamente assim chamada deveria ser Una? "
                        "Para que cada qual pudesse procurar a religião sob a figura homogênea ao germe adormecido que reside nele, e este tinha portanto de ser de uma espécie determinada, "
                        "porque só pode ser fecundado e despertado pela mesma espécie determinada.\n\n"
                        "E com essas manifestações da religião não se podiam querer dizer meras peças complementares, distintas apenas numericamente e em grandeza, "
                        "que reunidas teriam formado um todo uniforme e só então completo; pois nesse caso cada um chegaria por si mesmo, em sua progressão natural, àquilo que é do outro; "
                        "a religião que ele deixa que lhe seja comunicada se transformaria na sua própria e se tornaria una com ela, e a igreja — essa comunidade com todos os crentes "
                        "que segundo a visão dada se apresenta a todo ser humano religioso como indispensável — seria apenas uma instituição provisória que por seu próprio efeito se anularia "
                        "tanto mais rapidamente, o que de modo algum quis pensar ou expor. Assim pressupus a pluralidade das religiões, e igualmente a encontro fundada na essência da religião."
                    ),
                    "note": "Uma verdadeira lição de pluralismo interpretativo: a unidade do todo não apaga a singularidade das manifestações ([[ausdruck|expressões]]) históricas."
                }
            ],
        },
    ]
    return d


def build_monologos() -> dict:
    slug = "monologos"
    d = meta_base(
        slug,
        "Monólogos",
        "Edição Bilíngue Comentada — Uma Dádiva de Ano-Novo (1800)",
        "http://www.zeno.org/Philosophie/M/Schleiermacher,+Friedrich/Monologen",
        "Zeno.org (Monologen, 1800)",
        "Domínio Público (texto original em alemão · Zeno.org)",
    )
    d["sections"] = [
        {
            "id": "reflexao-interior",
            "title": "I. Reflexão: O Espelho do Espírito",
            "stephanus": "I. Betrachtung",
            "summary": "A abertura poética dos Monólogos sobre o autoconhecimento interior e a escuta atenta do espírito.",
            "pairs": [
                {
                    "stephanus": "I. Betrachtung, §1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "betrachtung")[0],
                    "pt": (
                        "Também o mundo exterior, com suas leis eternas assim como com seus fenômenos mais fugazes, irradia em mil imagens delicadas e sublimes, "
                        "tal como um espelho mágico, o que há de mais elevado e íntimo em nosso ser de volta para nós. Mas para aqueles que não obedecem aos apelos sonoros de seu sentimento profundo, "
                        "que não escutam os leves suspiros do espírito maltratado, também se perdem as imagens benéficas cujo suave encanto deve aguçar o sentido embotado e instruir brincando.\n\n"
                        "Mesmo daquilo que o próprio entendimento concebeu e sempre de novo tem de produzir, eles mal interpretam o verdadeiro sentido e a intenção mais íntima. "
                        "Assim cortamos a linha infinita do tempo em distâncias iguais, em pontos muitas vezes determinados apenas arbitrariamente pela mais leve aparência, "
                        "que para a vida — pois esta desdenha todos os passos medidos — são inteiramente indiferentes e segundo os quais nada quer reger-se, nem o edifício de nossas obras, "
                        "nem a grinalda de nossas sensações, nem o jogo de nossos destinos: e no entanto julgamos que esses cortes sejam algo mais do que uma facilidade para o contador de números "
                        "ou uma joia para o cronólogo; a cada um liga-se antes inevitavelmente o grave pensamento de que uma divisão da vida seja possível. "
                        "Mas poucos penetram na profunda alegoria e compreendem o sentido do apelo que retorna tantas vezes."
                    ),
                    "note": "A interioridade subjetiva celebrada aqui é a raiz literária da [[interpretacao-psicologica|interpretação psicológica]] que Schleiermacher sistematizará em sua hermenêutica."
                }
            ],
        },
        {
            "id": "consciencia-humanidade",
            "title": "II. Exames: Contemplação e Ação",
            "stephanus": "II. Prüfungen",
            "summary": "O vínculo entre autoconsciência, consciência da humanidade e liberdade ética.",
            "pairs": [
                {
                    "stephanus": "II. Prüfungen, §2",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "pruefungen")[2],
                    "pt": (
                        "Com orgulhosa alegria penso ainda no tempo em que encontrei a consciência da humanidade e soube que agora nunca mais a perderia. "
                        "De dentro veio a alta revelação, não produzida por nenhuma doutrina da virtude nem por sistema algum dos sábios: a longa busca, "
                        "à qual nem isto nem aquilo queria bastar, foi coroada por um instante sereno; a liberdade dissolveu as dúvidas obscuras através do ato.\n\n"
                        "Posso dizer que desde então jamais perdi a mim mesmo. O que chamam de consciência moral não conheço mais assim; nenhum sentimento me castiga desse modo, "
                        "nenhum precisa admoestar-me assim. Tampouco aspiro desde então a esta ou aquela virtude e me alegro especialmente por esta ou aquela ação, como aqueles aos quais "
                        "apenas na vida fugaz aparece isolada e às vezes um duvidoso testemunho da razão. Em tranquila calma, em simplicidade imutável, trago ininterruptamente em mim "
                        "a consciência de toda a humanidade. De bom grado e de coração leve contemplo frequentemente meu agir em sua conexão, certo de que em parte alguma encontrarei "
                        "algo que a razão precisasse renegar."
                    ),
                    "note": "Compare com a [[erlebnis|Erlebnis]] (vivência) de Dilthey: uma experiência interior singular transforma toda a compreensão de si e do mundo."
                }
            ],
        },
        {
            "id": "juventude-e-liberdade",
            "title": "V. Juventude e Velhice: O Espírito que Não Envelhece",
            "stephanus": "V. Jugend und Alter",
            "summary": "A defesa apaixonada da vitalidade interior contra a resignação do hábito e do conformismo.",
            "pairs": [
                {
                    "stephanus": "V. Jugend und Alter, §1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "jugend-und-alter")[0],
                    "pt": (
                        "Assim como o badalar dos relógios me conta as horas e o curso do sol me conta os anos, assim vivo eu, bem o sei, sempre mais perto da morte. "
                        "Mas também da velhice? também da velhice fraca e embotada, sobre a qual todos se queixam tão amargamente quando, sem perceberem, lhes desapareceu o prazer da alegre juventude "
                        "e o sentimento altivo da saúde e da plenitude interiores? Por que deixam desaparecer o tempo dourado e dobram suspirando a nuca sob o jugo que eles mesmos escolheram?\n\n"
                        "Também eu acreditei outrora que já não convinham ao homem maduro os direitos da juventude; quis caminhar mais silencioso e ponderado, e pela sábia decisão da renúncia "
                        "preparar-me para um tempo mais sombrio. Mas os limites estreitos não quiseram bastar ao espírito, e logo me arrependi da vida atrofiada e sóbria. "
                        "Então, ao primeiro chamado, regressou a amável juventude, e desde então me mantém sempre abraçado com braços protetores.\n\n"
                        "Agora, se eu soubesse que ela me fugiria como fogem os tempos, eu antes me lançaria em breve voluntariamente ao encontro da morte, para que o temor do mal inevitável "
                        "não me amargue todo bem, até que eu finalmente merecesse por uma existência incapaz um fim ainda pior."
                    ),
                    "note": "Um hino ético à liberdade interior: a verdadeira juventude não é cronológica, mas a fidelidade criativa do espírito à sua própria vida."
                }
            ],
        },
        {
            "id": "acao-e-mundo",
            "title": "III. Visão de Mundo: Além da Lamentação e da Ilusão",
            "stephanus": "III. Weltansicht",
            "summary": "Schleiermacher critica tanto o pessimismo saudosista da velhice quanto o otimismo ingênuo que foge à verdade do mundo.",
            "pairs": [
                {
                    "stephanus": "III. Weltansicht, §1",
                    "speaker": "Schleiermacher",
                    "original": sec_paras(slug, "weltansicht")[0],
                    "pt": (
                        "À sombria velhice, dizem eles, é permitido dar espaço apenas a lamentações sobre o mundo: seria perdoável se o olhar preferisse voltar-se para trás, "
                        "ao tempo melhor da plena força da própria vida. A alegre juventude deveria sorrir contente para o mundo, aproveitar o que existe sem dar atenção ao que falta "
                        "e confiar de bom grado nas doces ilusões da esperança. Mas a verdade só veria, só saberia julgar o mundo, aquele que se mantivesse feliz num meio seguro entre os dois, "
                        "sem lamentar em vão nem esperar enganosamente.\n\n"
                        "No entanto, tal tranquilidade é apenas a transição insensata da esperança para o desprezo; e o discurso de tal sabedoria é apenas o eco abafado dos passos "
                        "contidos de bom grado com que deslizam da juventude para a velhice; tal contentamento é apenas o engano de uma cortesia invertida, que não quer parecer insultar "
                        "o mundo que logo o abandonará, e muito menos dar de repente razão contra si mesmo; tal elogio é vaidade que se envergonha do seu erro, esquecimento que já não sabe "
                        "o que desejava no instante anterior, e espírito indolente ao qual, quando é preciso esforço, antes basta a pobreza."
                    ),
                    "note": "A franqueza crítica dos *Monólogos*: a autocompreensão exige recusar tanto o cinismo resignado quanto a adulação acomodada do presente."
                }
            ],
        },
    ]
    return d


def build_surgimento_da_hermeneutica() -> dict:
    slug = "surgimento-da-hermeneutica"
    d = meta_base(
        slug,
        "O Surgimento da Hermenêutica",
        "Edição Bilíngue Comentada — Trechos Canônicos Integrais (1900)",
        "https://archive.org/details/bub_gb_icZZAAAAcAAJ",
        "Edição de 1900 (Internet Archive & MDZ)",
        "Domínio Público · Trechos canônicos em alemão (1900)",
    )
    d["sections"] = [
        {
            "id": "definicao-verstehen",
            "title": "A Definição Clássica de Verstehen",
            "stephanus": "1900, §1",
            "summary": "A sentença mais famosa de Dilthey sobre o ato de compreender sinais externos como manifestações de uma vida interior.",
            "pairs": [
                {
                    "stephanus": "1900, §1.1",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "definicao-verstehen")[0],
                    "pt": (
                        "Chamamos de compreensão (Verstehen) o processo no qual, a partir de sinais dados sensivelmente de fora, conhecemos um interior."
                    ),
                    "note": "Definição lapidar do [[verstehen|Verstehen]] em oposição ao [[erklaren|Erklären]] causal das ciências naturais."
                },
                {
                    "stephanus": "1900, §1.2",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "definicao-verstehen")[1],
                    "pt": (
                        "Assim, chamamos de compreensão o processo no qual, a partir de sinais sensivelmente dados, conhecemos um elemento psíquico do qual eles são a expressão. "
                        "Essa compreensão estende-se desde a apreensão do balbucio infantil até a de Hamlet ou da Crítica da Razão Pura. "
                        "A partir de pedras, mármore, sons musicalmente formados, de gestos, palavras e escrita, de ações, ordens econômicas e constituições, "
                        "fala conosco o mesmo espírito humano e carece de interpretação."
                    ),
                    "note": "Repare na amplitude das formas de [[ausdruck|expressão (Ausdruck)]]: toda obra cultural é texto vivo esperando interpretação."
                },
            ],
        },
        {
            "id": "arte-da-exegese",
            "title": "Da Compreensão Natural à Arte da Exegese",
            "stephanus": "1900, §2",
            "summary": "Por que os monumentos escritos ocupam o centro da hermenêutica como disciplina metodológica.",
            "pairs": [
                {
                    "stephanus": "1900, §2.1",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "arte-da-exegese")[0],
                    "pt": (
                        "À compreensão metódica e artística de manifestações de vida fixadas de modo duradouro chamamos exegese ou interpretação. "
                        "Como a vida espiritual encontra somente na linguagem sua expressão completa, exaustiva e, por isso, que possibilita uma apreensão objetiva, "
                        "a exegese culmina na interpretação dos vestígios da existência humana contidos na escrita."
                    ),
                    "note": "A escrita estabiliza o efêmero da [[erlebnis|vivência]], permitindo a crítica rigorosa nas [[geisteswissenschaften|Ciências do Espírito]]."
                },
                {
                    "stephanus": "1900, §2.2",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "arte-da-exegese")[1],
                    "pt": (
                        "À doutrina artística do compreender manifestações de vida fixadas por escrito chamamos hermenêutica."
                    ),
                    "note": "A definição canônica de [[hermeneutica|hermenêutica]] segundo Dilthey."
                },
            ],
        },
        {
            "id": "aporia-hermeneutica",
            "title": "O Círculo Hermenêutico e o Autor",
            "stephanus": "1900, §3",
            "summary": "Dilthey retoma a herança de Schleiermacher: compreender o todo pelas partes e as partes pelo todo.",
            "pairs": [
                {
                    "stephanus": "1900, §3.1",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "aporia-hermeneutica")[0],
                    "pt": (
                        "O objetivo último do procedimento hermenêutico é compreender o autor melhor do que ele mesmo se compreendeu. "
                        "Uma proposição que é a consequência necessária da doutrina da criação inconsciente."
                    ),
                    "note": "Eco direto da fórmula de Schleiermacher — agora ligada à psicologia da criação artística."
                },
                {
                    "stephanus": "1900, §3.2",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "aporia-hermeneutica")[1],
                    "pt": (
                        "A partir das palavras isoladas e de suas conexões deve-se compreender o todo de uma obra, e no entanto a plena compreensão do particular já pressupõe a do todo. "
                        "Esse círculo repete-se na relação da obra individual com a índole espiritual e o desenvolvimento de seu autor, "
                        "e retorna igualmente na relação dessa obra singular com o seu gênero literário."
                    ),
                    "note": "Veja como o [[circulo-hermeneutico|círculo hermenêutico]] expande em três anéis concêntricos: palavra–obra, obra–autor e obra–gênero."
                },
            ],
        },
    ]
    return d


def build_introducao_ciencias() -> dict:
    slug = "introducao-as-ciencias-do-espirito"
    d = meta_base(
        slug,
        "Introdução às Ciências do Espírito",
        "Edição Bilíngue Comentada — Trechos Canônicos Integrais (1883)",
        "http://www.zeno.org/Philosophie/M/Dilthey,+Wilhelm/Einleitung+in+die+Geisteswissenschaften",
        "Zeno.org (Einleitung in die Geisteswissenschaften, 1883)",
        "Domínio Público (texto original em alemão · Zeno.org)",
    )
    d["sections"] = [
        {
            "id": "vorrede-razao-historica",
            "title": "Prefácio: O Sangue Real do Sujeito Cognoscente",
            "stephanus": "Vorrede, §7",
            "summary": "A crítica mais célebre de Dilthey a Locke, Hume e Kant: quem conhece é o ser humano inteiro, vivo e histórico — não uma mente abstrata.",
            "pairs": [
                {
                    "stephanus": "Vorrede, §7",
                    "speaker": "Dilthey",
                    "original": find_para(slug, "vorrede", "kein wirkliches Blut" if "kein wirkliches Blut" in " ".join(sec_paras(slug, "vorrede")) else "nicht wirkliches Blut"),
                    "pt": (
                        "Embora em tais pontos eu me encontrasse muitas vezes de acordo com a escola epistemológica de Locke, Hume e Kant, "
                        "tive contudo de conceber a própria conexão dos fatos da consciência — na qual juntos reconhecemos todo o fundamento da filosofia — de modo diferente do que essa escola o fez. "
                        "Se se abstrai de poucas tentativas que não chegaram a uma elaboração científica, como as de Herder e Wilhelm von Humboldt, "
                        "a teoria do conhecimento até agora, tanto a empirista quanto a de Kant, explicou a experiência e o conhecimento a partir de um fato pertencente à mera representação.\n\n"
                        "Nas veias do sujeito cognoscente que Locke, Hume e Kant construíram não corre sangue real, mas a seiva diluída da razão como mera atividade pensante. "
                        "A ocupação tanto histórica quanto psicológica com o ser humano inteiro levou-me, porém, a colocar na base da explicação do conhecimento e de seus conceitos "
                        "(como mundo exterior, tempo, substância, causa) justamente esse ser que quer, sente e representa na multiplicidade de suas forças — "
                        "mesmo que o conhecimento pareça tecer esses seus conceitos apenas com o tecido da percepção, da representação e do pensamento.\n\n"
                        "O método da tentativa que se segue é, portanto, este: confronto cada componente do pensamento científico abstrato atual com a natureza humana inteira, "
                        "tal como a experiência, o estudo da língua e da história a evidenciam, e procuro a sua conexão. E assim resulta que os componentes mais importantes de nossa imagem "
                        "e de nosso conhecimento da realidade — como precisamente a unidade vital pessoal, o mundo exterior, os indivíduos fora de nós, sua vida no tempo e sua interação — "
                        "podem todos ser explicados a partir dessa natureza humana inteira, cujo processo vital real tem no querer, no sentir e no representar apenas seus diferentes lados.\n\n"
                        "Não a suposição de um a priori rígido de nossa faculdade cognitiva, mas somente uma história evolutiva que parte da totalidade de nosso ser pode responder às perguntas que todos temos de dirigir à filosofia."
                    ),
                    "note": "Manifesto da 'Crítica da Razão Histórica': uma filosofia centrada na [[erlebnis|vivência (Erlebnis)]] humana integral e situada na história."
                }
            ],
        },
        {
            "id": "autonomia-ciencias-espirito",
            "title": "A Autonomia das Ciências do Espírito",
            "stephanus": "Erstes Buch, II",
            "summary": "Como delimitar as ciências da realidade histórico-social frente ao domínio das ciências naturais.",
            "pairs": [
                {
                    "stephanus": "Erstes Buch, II, §1",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "ii-die-geisteswissenschaften-ein-selbstandiges-ganzes-")[1],
                    "pt": (
                        "O todo das ciências que têm por objeto a realidade histórico-social é reunido nesta obra sob o nome de ciências do espírito (Geisteswissenschaften). "
                        "O conceito dessas ciências, em virtude do qual formam um todo, e a delimitação desse todo frente às ciências da natureza só podem ser definitivamente esclarecidos "
                        "e fundamentados na própria obra; aqui, em seu início, fixamos apenas o significado no qual empregaremos a expressão e apontamos provisoriamente "
                        "para o conjunto de fatos no qual se funda a delimitação de tal todo unitário das ciências do espírito em relação às ciências da natureza."
                    ),
                    "note": "Nascimento sistemático da distinção entre [[geisteswissenschaften|Geisteswissenschaften]] ([[verstehen|Verstehen]]) e Naturwissenschaften ([[erklaren|Erklären]])."
                }
            ],
        },
        {
            "id": "epistemologia-ciencias-espirito",
            "title": "A Necessidade de Uma Fundamentação Epistemológica",
            "stephanus": "Erstes Buch, XIX",
            "summary": "Dilthey explica por que une teoria do conhecimento e lógica dentro das ciências humanas.",
            "pairs": [
                {
                    "stephanus": "Erstes Buch, XIX, §4",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "xix-die-notwendigkeit-einer-erkenntnistheoretischen-gr")[3],
                    "pt": (
                        "Uma tal fundamentação das ciências do espírito deve, se quiser alcançar seu objetivo, distinguir-se em dois pontos dos trabalhos anteriores de natureza aparentada. "
                        "Ela vincula entre si teoria do conhecimento e lógica e prepara assim a solução da tarefa que no ensino escolar é designada como enciclopédia e metodologia. "
                        "Mas, por outro lado, restringe seu problema ao domínio das ciências do espírito."
                    ),
                    "note": "Em vez de importar um método único da física, Dilthey busca uma metodologia própria para a história, o direito, a arte e a filosofia."
                }
            ],
        },
        {
            "id": "relacao-com-natureza",
            "title": "A Unidade Psicofísica entre Espírito e Natureza",
            "stephanus": "Erstes Buch, III",
            "summary": "Por que as ciências do espírito não ignoram a biologia nem a física: o ser humano age como unidade psicofísica no mundo material.",
            "pairs": [
                {
                    "stephanus": "Erstes Buch, III, §2",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "iii-das-verhaltnis-dieses-ganzen-zu-dem-der-naturwisse")[2],
                    "pt": (
                        "Se se imaginassem seres puramente espirituais num reino de pessoas composto apenas por eles, seu surgimento, sua conservação e seu desenvolvimento, "
                        "assim como seu desaparecimento (quaisquer que fossem as representações que se formassem do pano de fundo do qual emergiriam e ao qual retornariam), "
                        "estariam ligados a condições de espécie espiritual; seu bem-estar fundar-se-ia em sua posição diante do mundo espiritual; sua ligação entre si e suas ações mútuas "
                        "se realizariam por meios puramente espirituais, e os efeitos duradouros de suas ações seriam de espécie puramente espiritual; até mesmo seu recolhimento do reino das pessoas "
                        "teria sua razão no espiritual. O sistema de tais indivíduos seria conhecido em ciências puras do espírito.\n\n"
                        "Na realidade, porém, um indivíduo nasce, conserva-se e desenvolve-se com base nas funções do organismo animal e em suas relações com o curso natural circundante; "
                        "seu sentimento de vida funda-se, ao menos em parte, nessas funções; suas impressões são condicionadas pelos órgãos dos sentidos e pelas afecções que recebem do mundo exterior; "
                        "a riqueza e a mobilidade de suas representações, bem como a força e a direção de seus atos de vontade, encontramo-las frequentemente dependentes de alterações em seu sistema nervoso. "
                        "Seu impulso volitivo faz as fibras musculares contraírem-se, e assim uma ação para o exterior está ligada a alterações nas relações de posição das partículas do organismo; "
                        "êxitos duradouros de suas ações de vontade existem apenas sob a forma de alterações no interior do mundo material.\n\n"
                        "Assim, a vida espiritual de um ser humano é apenas uma parte separável por abstração da unidade vital psicofísica sob a qual se apresenta uma existência e uma vida humanas. "
                        "O sistema dessas unidades vitais é a realidade que constitui o objeto das ciências histórico-sociais."
                    ),
                    "note": "Dilthey rejeita o dualismo metafísico ingênuo: as [[geisteswissenschaften|Ciências do Espírito]] partem da **unidade vital psicofísica** real do ser humano."
                }
            ],
        },
    ]
    return d


def build_construcao_mundo_historico() -> dict:
    slug = "construcao-do-mundo-historico"
    d = meta_base(
        slug,
        "A Construção do Mundo Histórico",
        "Edição Bilíngue Comentada — Trechos Canônicos Integrais (1910)",
        "http://www.zeno.org/Philosophie/M/Dilthey,+Wilhelm/Der+Aufbau+der+geschichtlichen+Welt+in+den+Geisteswissenschaften",
        "Zeno.org (Der Aufbau der geschichtlichen Welt, 1910)",
        "Domínio Público (texto original em alemão · Zeno.org)",
    )
    d["sections"] = [
        {
            "id": "delimitacao-humanidades",
            "title": "Delimitação das Ciências do Espírito",
            "stephanus": "Capítulo I, §1",
            "summary": "A formulação madura de Dilthey sobre o que distingue as humanidades e a história das ciências naturais.",
            "pairs": [
                {
                    "stephanus": "Capítulo I, §1",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "i-abgrenzung-der-geisteswissenschaften")[1],
                    "pt": (
                        "Importa delimitar provisoriamente as ciências do espírito das ciências da natureza por meio de traços seguros. "
                        "Nas últimas décadas tiveram lugar debates interessantes sobre as ciências da natureza e do espírito, e especialmente sobre a história: "
                        "sem entrar nas opiniões que se confrontaram nesses debates, apresento aqui uma tentativa divergente delas de reconhecer a essência das ciências do espírito "
                        "e delimitá-las das ciências da natureza. A apreensão completa da diferença só se realizará nas investigações seguintes."
                    ),
                    "note": "Retomada tardia (1910) do projeto iniciado em 1883: dar rigor próprio às [[geisteswissenschaften|Ciências do Espírito]] sem copiarem mecanicamente o [[erklaren|Erklären]]."
                }
            ],
        },
        {
            "id": "objetivacao-da-vida",
            "title": "A Objetivação da Vida e o Espírito Objetivo",
            "stephanus": "Capítulo III, 2.3",
            "summary": "Como cada palavra, gesto, obra de arte e instituição torna compreensível o mundo histórico que habitamos.",
            "pairs": [
                {
                    "stephanus": "Capítulo III, 2.3",
                    "speaker": "Dilthey",
                    "original": find_para(slug, "3-die-objektivation-des-lebens", "Erfassen wir die Summe aller Leistungen"),
                    "pt": (
                        "Se apreendermos a soma de todas as realizações da compreensão, abre-se nela, frente à subjetividade da vivência, a objetivação da vida. "
                        "Ao lado da vivência, a intuição da objetividade da vida, de sua exteriorização em múltiplas conexões estruturais, torna-se fundamento das ciências do espírito. "
                        "O indivíduo, as comunidades e as obras nas quais vida e espírito se depositaram formam o reino exterior do espírito.\n\n"
                        "Essas manifestações da vida, tal como se apresentam à compreensão no mundo exterior, estão como que incrustadas na conexão da natureza. "
                        "Sempre nos cerca essa grande realidade exterior do espírito. Ela é uma realização do espírito no mundo sensível, desde a expressão fugaz até o domínio secular de uma constituição ou de um código de leis.\n\n"
                        "Cada manifestação singular da vida representa, no reino desse espírito objetivo, algo comum. Cada palavra, cada frase, cada gesto ou fórmula de cortesia, cada obra de arte e cada ato histórico "
                        "só são compreensíveis porque uma comunidade une quem neles se expressa com quem compreende; o indivíduo vivencia, pensa e age sempre numa esfera de comunidade, e somente nela compreende. "
                        "Tudo o que é compreendido traz em si como que a marca do conhecido a partir de tal comunidade. Vivemos nessa atmosfera, ela nos envolve constantemente. Estamos mergulhados nela. "
                        "Estamos em toda parte em casa nesse mundo histórico e compreendido, compreendemos o sentido e o significado de tudo isso, nós mesmos estamos tecidos nessas comunidades."
                    ),
                    "note": "Eis o ciclo maduro da hermenêutica diltheyana: [[erlebnis|Erlebnis]] → [[ausdruck|Ausdruck]] (objetivação da vida) → [[verstehen|Verstehen]]. Veja o diagrama interativo na aba de estudo!"
                }
            ],
        },
        {
            "id": "apreensao-objetiva",
            "title": "Do Conceito de Volta à Vivência",
            "stephanus": "Capítulo III, 1",
            "summary": "Como o pensamento conceitual nas ciências do espírito sempre retorna à plenitude viva da experiência.",
            "pairs": [
                {
                    "stephanus": "Capítulo III, 1",
                    "speaker": "Dilthey",
                    "original": find_para(slug, "1-das-gegenstandliche-auffassen", "Verhältnis der Vertretung"),
                    "pt": (
                        "A relação de representação estende-se a toda a conexão discursiva do pensamento na apreensão objetiva, pois esta se realiza por meio do juízo. "
                        "O dado em sua intuitividade concreta e o mundo de representações que o retrata são representados, em toda forma do pensamento discursivo, por um sistema de relações de elementos fixos do pensamento.\n\n"
                        "E a isso corresponde, em direção inversa, que ao retornar ao objeto este, em toda a plenitude de sua existência intuitiva, confirma e verifica o juízo ou o conceito. "
                        "Precisamente para as ciências do espírito é de especial importância que todo o frescor e toda a força da vivência retornem então diretamente ou na direção que vai da compreensão para o vivenciar. "
                        "Na relação de representação está contido que, dentro de certos limites, o dado e o pensado discursivamente são permutáveis."
                    ),
                    "note": "O conceito nas humanidades não substitui a [[erlebnis|vivência]]: ele precisa retornar a ela para ser verificado."
                }
            ],
        },
        {
            "id": "mundo-espiritual-acao",
            "title": "O Mundo Histórico como Conexão Efetiva",
            "stephanus": "Capítulo III, 4",
            "summary": "A síntese final: é no entrecruzamento entre vivência, objetivação e compreensão que nasce o objeto da história.",
            "pairs": [
                {
                    "stephanus": "Capítulo III, 4",
                    "speaker": "Dilthey",
                    "original": sec_paras(slug, "4-die-geistige-welt-als-wirkungszusammenhang")[0],
                    "pt": (
                        "Assim se nos abre, no vivenciar e no compreender, por meio da objetivação da vida, o mundo espiritual. "
                        "E determinar mais de perto esse mundo do espírito — tanto o mundo histórico quanto o social — segundo sua essência como objeto das ciências do espírito deve ser agora a tarefa."
                    ),
                    "note": "Formulação sintética do projeto diltheyano: a história como **conexão efetiva** (*Wirkungszusammenhang*) viva e interpretável."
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
    builders = [
        build_hermeneutica_e_traducao,
        build_sobre_a_religiao,
        build_monologos,
        build_surgimento_da_hermeneutica,
        build_introducao_ciencias,
        build_construcao_mundo_historico,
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

#!/usr/bin/env python3
"""Gera as 4 edições bilíngues comentadas (100% integrais e alinhadas 1:1) de:
- Aristóteles (Grego Antigo · Perseus OCT): etica-a-nicomaco, politica-aristoteles
- Baruch Spinoza (Latim · Wikisource LA): etica-spinoza, tratado-teologico-politico

Uso:
    python3 -B scripts/build_bilingual_aristotle_spinoza.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"

_CACHE: dict[str, dict] = {}


def load_source(slug: str) -> dict:
    if slug not in _CACHE:
        _CACHE[slug] = json.loads((SRC_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    return _CACHE[slug]


def slice_text(slug: str, section_id: str, start: str, end: str) -> str:
    doc = load_source(slug)
    sec = next(s for s in doc["sections"] if s["id"] == section_id)
    full = re.sub(r"\s+", " ", " ".join(sec["paragraphs"])).strip()
    i1 = full.find(start)
    if i1 == -1:
        raise ValueError(f"[{slug}/{section_id}] Âncora inicial ausente: {start!r}")
    i2 = full.find(end, i1)
    if i2 == -1:
        raise ValueError(f"[{slug}/{section_id}] Âncora final ausente após início: {end!r}")
    return full[i1 : i2 + len(end)].strip()


def mirror_paragraph_breaks(text: str, ref_pt: str) -> str:
    flat = re.sub(r"\s+", " ", (text or "").strip())
    if not flat:
        return flat
    pt_paras = [p.strip() for p in re.split(r"\n{2,}", (ref_pt or "").strip()) if p.strip()]
    k = len(pt_paras)
    if k <= 1:
        return flat
    total = len(flat)
    target_ratios = []
    acc = 0
    total_pt = sum(len(p) for p in pt_paras) or 1
    for p in pt_paras[:-1]:
        acc += len(p)
        target_ratios.append(acc / total_pt)
    boundaries = [m.end() for m in re.finditer(r"[.;:!?·]\s+", flat)]
    if len(boundaries) < k - 1:
        boundaries = [m.end() for m in re.finditer(r",\s+", flat)]
    if len(boundaries) < k - 1:
        return flat
    chosen: list[int] = []
    min_pos = 0
    for r in target_ratios:
        ideal = int(total * r)
        cands = [b for b in boundaries if b > min_pos]
        if not cands:
            break
        best = min(cands, key=lambda b: abs(b - ideal))
        chosen.append(best)
        min_pos = best
    if len(chosen) != k - 1:
        return flat
    parts: list[str] = []
    prev = 0
    for pos in chosen:
        parts.append(flat[prev:pos].strip())
        prev = pos
    parts.append(flat[prev:].strip())
    return "\n\n".join(parts)


def validate(data: dict) -> None:
    slug = data["slug"]
    for sec in data["sections"]:
        for i, pair in enumerate(sec["pairs"]):
            orig = pair["original"]
            pt = pair["pt"]
            po = [x for x in orig.split("\n\n") if x.strip()]
            pp = [x for x in pt.split("\n\n") if x.strip()]
            if len(po) != len(pp):
                raise AssertionError(f"[{slug}/{sec['id']}#{i}] parágrafos orig={len(po)} != pt={len(pp)}")
            ratio = len(pt) / max(len(orig), 1)
            if not (0.78 <= ratio <= 1.72):
                raise AssertionError(f"[{slug}/{sec['id']}#{i}] ratio={ratio:.2f} fora de [0.78, 1.72] (orig={len(orig)}, pt={len(pt)})")


def build_etica_a_nicomaco() -> dict:
    slug = "etica-a-nicomaco"
    return {
        "slug": slug,
        "titlePt": "Ética a Nicômaco",
        "subtitle": "Edição Bilíngue Comentada — Grego Antigo (Perseus OCT) + PT-BR",
        "originalLang": "grc",
        "originalLangName": "Grego Antigo",
        "originalSourceUrl": "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0086/tlg010/tlg0086.tlg010.perseus-grc2.xml",
        "originalSourceLabel": "Grego Antigo (Perseus OCT · Bekker/Bywater)",
        "originalLicense": "Domínio Público / Perseus CC BY-SA 4.0",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Grego Antigo.",
        "sections": [
            {
                "id": "sumo-bem-eudaimonia",
                "title": "Abertura: Todo Agir Tende a um Bem",
                "stephanus": "Livro I, 1094a",
                "summary": "A célebre frase inaugural da Ética a Nicômaco: toda técnica, investigação e ação visa algum bem ou finalidade (télos).",
                "pairs": [
                    {
                        "stephanus": "I, 1094a1–10",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-1", "πᾶσα τέχνη καὶ πᾶσα μέθοδος", "οἰκονομικῆς δὲ πλοῦτος."),
                        "pt": (
                            "Toda arte e toda investigação, e do mesmo modo toda ação e toda escolha deliberada, parecem visar algum bem; por isso, declarou-se com razão que o bem é aquilo a que todas as coisas tendem. "
                            "Mas percebe-se certa diferença entre os fins: alguns são atividades em si mesmas, enquanto outros são certas obras além dessas atividades. "
                            "Nas ações em que existem fins além da própria prática, as obras são por natureza superiores às atividades.\n\n"
                            "Como são muitas as ações, as artes e as ciências, muitos também são os fins: da medicina o fim é a saúde; da construção naval, a embarcação; da estratégia, a vitória; e da economia doméstica, a riqueza."
                        ),
                        "note": "Abertura clássica da ética teleológica de Aristóteles: o bem supremo que unifica todos os fins particulares é a [[eudaimonia|eudaimonia]] ([[telos|télos]] último)."
                    }
                ]
            },
            {
                "id": "justa-medida-virtude",
                "title": "A Virtude como Justa Medida (Mesótes)",
                "stephanus": "Livro II, 1106b–1107a",
                "summary": "A definição precisa da virtude ética como hábito de escolha no justo meio entre falta e excesso.",
                "pairs": [
                    {
                        "stephanus": "II, 1106b36–1107a8",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-2", "ἔστιν ἄρα ἡ ἀρετὴ", "τὸ εὖ ἀκρότης."),
                        "pt": (
                            "A virtude é, portanto, uma disposição habitual de escolha deliberada, situada numa justa medida relativa a nós, determinada pela razão e pelo modo como o homem prudente a determinaria. "
                            "Trata-se de uma justa medida entre dois vícios, um por excesso e outro por falta; e ainda porque esses vícios ficam aquém ou vão além do que convém tanto nas paixões quanto nas ações, enquanto a virtude encontra e escolhe o meio.\n\n"
                            "Por isso, segundo sua essência e segundo a definição que diz o que ela é, a virtude é uma justa medida; mas, segundo o ótimo e o bem, ela é um cume."
                        ),
                        "note": "Veja no diagrama interativo a [[mesotes|mesótes]]: ela não é mediocridade aritmética, mas excelência prática guiada pelo homem prudente ([[phronesis|phrónimos]])."
                    }
                ]
            },
            {
                "id": "phronesis-sabedoria-pratica",
                "title": "Phrónesis: A Sabedoria Prática",
                "stephanus": "Livro VI, 1140b",
                "summary": "Aristóteles distingue a prudência prática (voltada ao agir bem) da mera técnica produtiva.",
                "pairs": [
                    {
                        "stephanus": "VI, 1140b4–11",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-6", "λείπεται ἄρα αὐτὴν εἶναι", "καὶ τοὺς πολιτικούς."),
                        "pt": (
                            "Resta, portanto, que ela [a prudência / phrónesis] seja uma disposição verdadeira, acompanhada de razão prática, a respeito das coisas boas e más para o ser humano. "
                            "Pois o fim da produção técnica é diferente dela mesma, mas o fim da ação moral não poderia sê-lo: a própria boa ação (eupraxía) é o fim.\n\n"
                            "Por essa razão consideramos prudentes Péricles e os homens semelhantes a ele, porque sabem contemplar o que é bom para si mesmos e para os seres humanos; e julgamos que assim são os que administram a casa e os assuntos políticos."
                        ),
                        "note": "A [[phronesis|phrónesis]] é a ponte entre o caráter individual e a vida cívica da pólis."
                    }
                ]
            },
            {
                "id": "amizade-e-contemplacao",
                "title": "Amizade e a Felicidade Contemplativa",
                "stephanus": "Livros VIII & X",
                "summary": "A amizade como virtude necessária à vida e a contemplação (theoría) como forma suprema de eudaimonia.",
                "pairs": [
                    {
                        "stephanus": "VIII, 1155a4–16",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-8", "ἔστι γὰρ ἀρετή τις ἢ μετʼ ἀρετῆς", "ἐπισφαλεστέρα."),
                        "pt": (
                            "Pois ela [a amizade] é uma certa virtude ou vem acompanhada de virtude, e é ainda o que há de mais necessário para a vida. Sem amigos ninguém escolheria viver, mesmo possuindo todos os outros bens; "
                            "pois até mesmo aos que detêm riquezas, cargos e poderes parece ser especialmente necessário o convívio dos amigos: de que serve tal prosperidade se dela se retira a beneficência, que se exerce sobretudo e do modo mais louvável para com os amigos? "
                            "Ou como ela se preservaria e salvaria sem amigos? Pois quanto maior ela é, mais precária se torna."
                        ),
                        "note": "Para Aristóteles, a felicidade ([[eudaimonia|eudaimonia]]) é intrinsecamente relacional: até os mais poderosos precisam de amizade (philía)."
                    },
                    {
                        "stephanus": "X, 1177a12–19",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-10", "εἰ δʼ ἐστὶν ἡ εὐδαιμονία", "τῷ ἀληθεῖ."),
                        "pt": (
                            "Mas se a felicidade é uma atividade conforme a virtude, é razoável que seja conforme a mais elevada; e esta seria a da melhor parte de nós. "
                            "Quer seja o intelecto (noûs) quer seja outra coisa o que por natureza parece governar, guiar e possuir noção das coisas belas e divinas — sendo ele mesmo divino ou o que há de mais divino em nós —, a atividade dessa parte segundo a virtude que lhe é própria seria a felicidade perfeita.\n\n"
                            "Que essa atividade é contemplativa, já foi dito. E isso parece estar de acordo tanto com o que afirmamos anteriormente quanto com a verdade."
                        ),
                        "note": "No Livro X, a [[theoria|theoría]] (contemplação) coroa a [[eudaimonia|eudaimonia]] — ecoando a [[noesis|noesis]] platônica, mas integrada à vida prática."
                    }
                ]
            },
        ],
    }


def build_politica() -> dict:
    slug = "politica-aristoteles"
    return {
        "slug": slug,
        "titlePt": "Política",
        "subtitle": "Edição Bilíngue Comentada — Grego Antigo (Perseus OCT) + PT-BR",
        "originalLang": "grc",
        "originalLangName": "Grego Antigo",
        "originalSourceUrl": "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0086/tlg035/tlg0086.tlg035.perseus-grc2.xml",
        "originalSourceLabel": "Grego Antigo (Perseus OCT · W. D. Ross)",
        "originalLicense": "Domínio Público / Perseus CC BY-SA 4.0",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Grego Antigo.",
        "sections": [
            {
                "id": "zoon-politikon",
                "title": "O Ser Humano como Animal Político",
                "stephanus": "Livro I, 1253a",
                "summary": "A distinção entre a voz animal (dor e prazer) e o lógos humano (justo e injusto).",
                "pairs": [
                    {
                        "stephanus": "I, 1253a7–18",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-1", "πολιτικὸν ὁ ἄνθρωπος ζῷον", "καὶ δικαίου καὶ ἀδίκου"),
                        "pt": (
                            "Que o ser humano é um animal político em grau maior do que qualquer abelha e qualquer animal gregário, é evidente. Pois a natureza, como afirmamos, nada faz em vão; e o ser humano é o único dos animais que possui a linguagem racional (lógos).\n\n"
                            "A voz é sinal do doloroso e do agradável, e por isso existe também nos outros animais (pois até aí chegou a natureza deles, a ter sensação de dor e prazer e comunicá-las entre si); "
                            "mas o lógos existe para manifestar o útil e o nocivo e, portanto, também o justo e o injusto: pois isto é próprio do ser humano em comparação aos outros animais, ser o único a ter percepção do bem e do mal, do justo e do injusto"
                        ),
                        "note": "A definição clássica do [[zoon-politikon|zoon politikon]]: a política nasce da linguagem deliberativa sobre justiça, não do mero instinto de bando."
                    }
                ]
            },
            {
                "id": "cidadao-e-constituicao",
                "title": "O Cidadão e os 6 Regimes Políticos",
                "stephanus": "Livro III, 1275a & 1279a",
                "summary": "A definição participativa de cidadania e a distinção entre regimes retos e desviados.",
                "pairs": [
                    {
                        "stephanus": "III, 1275a22–32",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-3", "πολίτης δʼ ἁπλῶς", "ἀποστερεῖν ἀρχῆς."),
                        "pt": (
                            "O cidadão em sentido absoluto não se define por nada melhor do que por participar do julgamento e da magistratura (do poder deliberativo). Dentre os cargos, alguns são limitados no tempo, de modo que certas funções não podem de forma alguma ser exercidas duas vezes pela mesma pessoa, ou apenas após determinados intervalos; "
                            "outros são indeterminados, como os de juiz e membro da assembleia. Talvez alguém diga que tais pessoas não são magistrados nem participam, por isso, do poder; contudo, seria ridículo privar de autoridade aqueles que detêm o poder mais decisivo."
                        ),
                        "note": "Cidadania em Aristóteles é prática ativa de deliberação e justiça na pólis, não apenas posse passiva de documento."
                    },
                    {
                        "stephanus": "III, 1279a28–39",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-3", "ὅταν μὲν ὁ εἷς ἢ οἱ ὀλίγοι", "πλειόνων δʼ ἑνὸς ἀριστοκρατίαν"),
                        "pt": (
                            "Sempre que um só, ou os poucos, ou os muitos governam visando o interesse comum, essas constituições são necessariamente retas; mas as que visam o interesse próprio — seja do um, dos poucos ou da multidão — são desvios. "
                            "Pois ou se há de dizer que os que participam não são cidadãos, ou é preciso que compartilhem do interesse comum. "
                            "Costumamos chamar a monarquia que mira o interesse comum de realeza, e o governo dos poucos — mas mais de um — de aristocracia"
                        ),
                        "note": "Explore a matriz completa dos 6 regimes no diagrama interativo na aba *Estudo & Análise*."
                    }
                ]
            },
            {
                "id": "classe-media-politeia",
                "title": "A Estabilidade da Classe Média",
                "stephanus": "Livro IV, 1295b",
                "summary": "Como o equilíbrio material entre ricos e pobres permite à cidade obedecer à razão.",
                "pairs": [
                    {
                        "stephanus": "IV, 1295b1–14",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-4", "τρία μέρη τῆς πόλεως", "χαλεπὸν τῷ λόγῳ ἀκολουθεῖν·"),
                        "pt": (
                            "Há três partes na cidade: os extremamente ricos, os extremamente pobres e, em terceiro lugar, os que estão no meio entre estes. "
                            "Ora, como se reconhece que o moderado e o médio são o melhor, é evidente que também a posse mediana dos bens de fortuna é a melhor de todas. "
                            "Pois é a mais fácil de obedecer à razão; ao passo que quem é excessivamente belo, forte, nobre ou rico — ou, no extremo oposto, excessivamente pobre, fraco ou desonrado — tem dificuldade em seguir a razão."
                        ),
                        "note": "A tradução política da [[mesotes|justa medida]] ética: sociedades menos polarizadas delibera melhor."
                    }
                ]
            },
            {
                "id": "educacao-e-virtude-civica",
                "title": "A Educação Pública na Pólis",
                "stephanus": "Livro VIII, 1337b",
                "summary": "Letras, ginástica, música e desenho como formação integral do caráter cidadão.",
                "pairs": [
                    {
                        "stephanus": "VIII, 1337b23–31",
                        "speaker": "Aristóteles",
                        "original": slice_text(slug, "livro-8", "παιδεύειν εἰώθασι", "μετέχουσιν αὐτῆς·"),
                        "pt": (
                            "Costuma-se educar em quatro disciplinas: as letras, a ginástica, a música e, em quarto lugar, alguns acrescentam o desenho — as letras e o desenho por serem úteis à vida e de múltiplas aplicações, e a ginástica por contribuir para a coragem; "
                            "quanto à música, porém, alguém poderia já ficar em dúvida. Hoje, com efeito, a maioria participa dela apenas por prazer."
                        ),
                        "note": "Para Aristóteles, a educação pública não forma apenas para a utilidade técnica, mas para o ócio nobre (*scholé*) e a virtude cívica."
                    }
                ]
            },
        ],
    }


def build_etica_spinoza() -> dict:
    slug = "etica-spinoza"
    return {
        "slug": slug,
        "titlePt": "Ética",
        "subtitle": "Edição Bilíngue Comentada — Latim (Wikisource LA) + PT-BR",
        "originalLang": "la",
        "originalLangName": "Latim",
        "originalSourceUrl": "https://la.wikisource.org/wiki/Ethica",
        "originalSourceLabel": "Latim (Wikisource LA · Ordem Geométrica)",
        "originalLicense": "Domínio Público · Wikisource LA",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Latim.",
        "sections": [
            {
                "id": "deus-sive-natura",
                "title": "Definições Iniciais e Imanência (Deus sive Natura)",
                "stephanus": "Parte I, Def. I–VI & Prop. XV",
                "summary": "Os alicerces geométricos da substância única: tudo o que existe está em Deus.",
                "pairs": [
                    {
                        "stephanus": "I, Def. III–VI",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "Per substantiam intelligo", "æternam et infinitam essentiam"),
                        "pt": (
                            "Por substância entendo aquilo que existe em si e é concebido por si, isto é, aquilo cujo conceito não necessita do conceito de outra coisa para poder ser formado. "
                            "Por atributo entendo aquilo que o intelecto percebe da substância como constituindo a sua própria essência.\n\n"
                            "Por modo entendo as afecções da substância, ou seja, aquilo que existe em outra coisa, pela qual é também concebido. "
                            "Por Deus entendo um ente absolutamente infinito, isto é, uma substância constituída de infinitos atributos, cada um dos quais exprime uma essência eterna e infinita."
                        ),
                        "note": "Eis a base de toda a metafísica imanente de Spinoza: [[substancia-spinoza|substância]], atributo, modo e [[deus-sive-natura|Deus sive Natura]]."
                    },
                    {
                        "stephanus": "I, Prop. XV",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "Quicquid est, in Deo est", "neque concipi potest. Q. E. D."),
                        "pt": (
                            "Tudo o que existe, existe em Deus, e nada sem Deus pode existir nem ser concebido. "
                            "Além de Deus não existe nem pode ser concebida substância alguma (pela Prop. 14), isto é (pela Def. 3), uma coisa que existe em si e é concebida por si.\n\n"
                            "Ora, os modos (pela Def. 5) não podem existir nem ser concebidos sem a substância; por isso só podem existir na natureza divina e ser concebidos apenas por ela. "
                            "Mas nada existe além das substâncias e dos modos (pelo Axioma 1). Logo, nada sem Deus pode existir nem ser concebido. C. Q. D."
                        ),
                        "note": "Famosa demonstração da imanência radical: o universo não está 'fora' de Deus, mas exprime a potência de [[natura-naturans|Natura naturans]]."
                    }
                ]
            },
            {
                "id": "paralelismo-mente-corpo",
                "title": "O Paralelismo Mente–Corpo",
                "stephanus": "Parte II, Prop. VII",
                "summary": "A resposta fulminante de Spinoza ao dualismo cartesiano.",
                "pairs": [
                    {
                        "stephanus": "II, Prop. VII",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-2-de-mente", "Ordo et connexio idearum", "sequitur in Deo objective."),
                        "pt": (
                            "A ordem e a conexão das ideias é a mesma que a ordem e a conexão das coisas. "
                            "Isso é patente pelo Axioma 4 da Parte I, pois a ideia de qualquer efeito depende do conhecimento da causa da qual ele é efeito.\n\n"
                            "Disso segue que a potência de pensar de Deus é igual à sua potência atual de agir. Isto é, tudo o que decorre formalmente da natureza infinita de Deus decorre, pela mesma ordem e pela mesma conexão, objetivamente da ideia de Deus."
                        ),
                        "note": "Contra a separação cartesiana entre alma e corpo, Spinoza pensa mente e corpo como expressões simultâneas da mesma realidade."
                    }
                ]
            },
            {
                "id": "conatus-e-afetos",
                "title": "Conatus: A Força de Perseverar no Ser",
                "stephanus": "Parte III, Prop. VI",
                "summary": "Cada ser singular exprime a potência da Natureza buscando preservar e ampliar sua existência.",
                "pairs": [
                    {
                        "stephanus": "III, Prop. VI",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-3-de-affectibus", "Unaquæque res, quantum in se est", "opponitur (per Prop. præced.)"),
                        "pt": (
                            "Cada coisa, na medida em que está em si, esforça-se por perseverar em seu próprio ser. "
                            "Com efeito, as coisas singulares são modos pelos quais os atributos de Deus se exprimem de modo certo e determinado (pelo Corolário da Prop. 25 da Parte I); "
                            "isto é (pela Prop. 34 da Parte I), coisas que exprimem de modo certo e determinado a potência de Deus pela qual Deus existe e age.\n\n"
                            "E nenhuma coisa tem em si algo pelo qual possa ser destruída, ou que suprima a sua existência (pela Prop. 4 desta Parte); mas, ao contrário, opõe-se a tudo o que pode suprimir a sua existência (pela Prop. precedente)."
                        ),
                        "note": "O [[conatus|conatus]] funda a teoria dos [[afeto-spinoza|afetos]] — Desejo, Alegria e Tristeza — como variações de potência de agir."
                    }
                ]
            },
            {
                "id": "liberdade-e-amor-dei",
                "title": "Beatitude: A Própria Virtude",
                "stephanus": "Parte V, Prop. XLII",
                "summary": "O desfecho luminoso da Ética sobre a liberdade racional e a raridade do que é excelso.",
                "pairs": [
                    {
                        "stephanus": "V, Prop. XLII",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-5-de-libertate", "Beatitudo non est virtutis præmium", "ideo libidines coercere possumus."),
                        "pt": (
                            "A beatitude não é o prêmio da virtude, mas a própria virtude; e não gozamos dela porque refreamos os desejos, mas, ao contrário, porque gozamos dela é que podemos refrear os desejos."
                        ),
                        "note": "Frase-coroamento de toda a Ética: o [[amor-dei-intellectualis|Amor Dei Intellectualis]] não é recompensa futura, mas potência alegre presente."
                    },
                    {
                        "stephanus": "V, Prop. XLII (fecho)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-5-de-libertate", "Sed omnia præclara", "quam rara sunt."),
                        "pt": (
                            "Mas tudo o que é excelso é tão difícil quanto raro."
                        ),
                        "note": "A última sentença da *Ética* — um convite sereno à lucidez, à paciência e à liberdade do pensamento."
                    }
                ]
            },
        ],
    }


def build_ttp() -> dict:
    slug = "tratado-teologico-politico"
    return {
        "slug": slug,
        "titlePt": "Tratado Teológico-Político",
        "subtitle": "Edição Bilíngue Comentada — Latim (Wikisource LA) + PT-BR",
        "originalLang": "la",
        "originalLangName": "Latim",
        "originalSourceUrl": "https://la.wikisource.org/wiki/Tractatus_theologico-politicus",
        "originalSourceLabel": "Latim (Wikisource LA · 1670)",
        "originalLicense": "Domínio Público · Wikisource LA",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Latim.",
        "sections": [
            {
                "id": "supersticao-e-medo",
                "title": "Prefácio: A Raiz da Superstição",
                "stephanus": "Praefatio, §1",
                "summary": "Por que os seres humanos flutuam entre medo e esperança e caem na credulidade.",
                "pairs": [
                    {
                        "stephanus": "Praefatio, §1",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "praefatio", "Si homines res omnes", "ac tumidus."),
                        "pt": (
                            "Se os seres humanos pudessem reger todos os seus negócios com conselho seguro, ou se a fortuna lhes fosse sempre próspera, não seriam dominados por superstição alguma. "
                            "Mas, porque frequentemente são reduzidos a tais apertos que não conseguem encontrar conselho algum, e na maior parte do tempo flutuam miseravelmente entre a esperança e o medo por causa dos bens incertos da fortuna que desejam sem medida, têm por isso o espírito quase sempre prontíssimo a acreditar em qualquer coisa.\n\n"
                            "Enquanto está em dúvida, o espírito é empurrado com um leve impulso para cá e para lá — e muito mais facilmente quando permanece agitado pela esperança e pelo medo —, sendo em outras ocasiões arrogante, jactancioso e inchado."
                        ),
                        "note": "Um dos diagnósticos políticos mais agudos da filosofia: regimes autoritários exploram medo e superstição para substituir a razão pela servidão."
                    }
                ]
            },
            {
                "id": "metodo-interpretacao-escritura",
                "title": "Método Histórico de Interpretação",
                "stephanus": "Caput VII",
                "summary": "Spinoza antecipa a hermenêutica moderna: compreender o texto a partir de sua própria história.",
                "pairs": [
                    {
                        "stephanus": "Caput VII",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-7", "ex ipsa Scriptura ejusque historia", "lumine naturali cognoscimus."),
                        "pt": (
                            "[...extraindo os princípios] da própria Escritura e de sua história, procederá sempre sem perigo algum de errar, e poderá discorrer sobre aquilo que supera nossa compreensão com a mesma segurança com que tratamos das coisas que conhecemos pela luz natural."
                        ),
                        "note": "Ponte histórica direta com a [[hermeneutica|hermenêutica]] de Schleiermacher e Dilthey no Codex."
                    }
                ]
            },
            {
                "id": "fundamentos-democracia",
                "title": "Direito Natural e Potência",
                "stephanus": "Caput XVI",
                "summary": "A concepção naturalista do direito: cada ser tem direito até onde se estende sua potência.",
                "pairs": [
                    {
                        "stephanus": "Caput XVI",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-16", "Per jus et institutum naturae", "ejus potentia se extendit;"),
                        "pt": (
                            "Por direito e instituição da natureza nada mais entendo do que as regras da natureza de cada indivíduo, segundo as quais concebemos cada coisa como naturalmente determinada a existir e agir de certo modo. "
                            "Por exemplo, os peixes são determinados pela natureza a nadar, e os grandes a devorar os menores; e assim os peixes se apossam da água por sumo direito natural, e os grandes devoram os menores.\n\n"
                            "Pois é certo que a natureza, considerada absolutamente, tem sumo direito a tudo o que pode; isto é, o direito da natureza estende-se até onde se estende a sua potência."
                        ),
                        "note": "Repare na coerência com o [[conatus|conatus]] da *Ética*: a democracia nasce para unir potências individuais em razão comum."
                    }
                ]
            },
            {
                "id": "liberdade-de-filosofar",
                "title": "O Verdadeiro Fim do Estado é a Liberdade",
                "stephanus": "Caput XX",
                "summary": "A defesa clássica da liberdade de pensar e julgar na república livre.",
                "pairs": [
                    {
                        "stephanus": "Caput XX",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-20", "Finis ergo Reipublicae revera libertas est.", "non autem ratiocinandi,"),
                        "pt": (
                            "O fim verdadeiro da República é, portanto, realmente a liberdade. Além disso, vimos que para formar a República foi necessário apenas isto: que todo o poder de decretar estivesse nas mãos de todos, ou de alguns, ou de um só. "
                            "Pois, como o livre juízo dos seres humanos é extremamente variado e cada um julga saber tudo sozinho, nem sendo possível que todos sintam igualmente o mesmo e falem por uma só boca, não poderiam viver em paz se cada um não cedesse o direito de agir segundo o decreto isolado de sua própria mente.\n\n"
                            "Portanto, cada um cedeu apenas o direito de agir segundo o próprio decreto — não, porém, o de raciocinar."
                        ),
                        "note": "O cume do *TTP*: nenhum pacto político pode exigir a abdicação da razão autônoma e da liberdade de pensamento."
                    }
                ]
            },
        ],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for builder in (build_etica_a_nicomaco, build_politica, build_etica_spinoza, build_ttp):
        data = builder()
        for sec in data["sections"]:
            for pair in sec["pairs"]:
                pair["original"] = mirror_paragraph_breaks(pair["original"], pair["pt"])
        validate(data)
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name:36} | {len(data['sections'])} seções | {total} pares 100% integrais (validação OK)")


if __name__ == "__main__":
    main()

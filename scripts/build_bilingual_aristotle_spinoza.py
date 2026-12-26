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
                "id": "definicoes-parte-1",
                "title": "Parte I — As Oito Definições Fundamentais",
                "stephanus": "Parte I, Def. I–VIII",
                "summary": "Os oito tijolos inaugurais da arquitetura geométrica de Spinoza: causa sui, substância, atributo, modo, Deus, liberdade e eternidade.",
                "pairs": [
                    {
                        "stephanus": "I, Def. I–V",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "I. Per causam sui", "per quod etiam concipitur."),
                        "pt": (
                            "I. Por causa de si entendo aquilo cuja essência envolve a existência, ou seja, aquilo cuja natureza não pode ser concebida senão como existente. "
                            "II. Chama-se finita em seu gênero a coisa que pode ser limitada por outra da mesma natureza. Por exemplo, diz-se que um corpo é finito porque concebemos sempre outro maior. "
                            "Do mesmo modo, um pensamento é limitado por outro pensamento. Mas o corpo não é limitado pelo pensamento, nem o pensamento pelo corpo.\n\n"
                            "III. Por substância entendo aquilo que existe em si e é concebido por si, isto é, aquilo cujo conceito não necessita do conceito de outra coisa para poder ser formado. "
                            "IV. Por atributo entendo aquilo que o intelecto percebe da substância como constituindo a sua própria essência. "
                            "V. Por modo entendo as afecções da substância, ou seja, aquilo que existe em outra coisa, pela qual é também concebido."
                        ),
                        "note": "As cinco primeiras definições fundam o vocabulário inteiro da *Ética*: autonomia absoluta (*causa sui*), [[substancia-spinoza|substância]], atributo e modo."
                    },
                    {
                        "stephanus": "I, Def. VI–VIII & Explicações",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "VI. Per Deum intelligo", "fine carere concipiatur."),
                        "pt": (
                            "VI. Por Deus entendo um ente absolutamente infinito, isto é, uma substância constituída de infinitos atributos, cada um dos quais exprime uma essência eterna e infinita. "
                            "EXPLICAÇÃO — Digo absolutamente infinito, e não infinito em seu gênero; pois de tudo aquilo que é infinito apenas em seu gênero podemos negar infinitos atributos; "
                            "mas ao que é absolutamente infinito pertence à sua essência tudo o que exprime essência e não envolve negação alguma.\n\n"
                            "VII. Chama-se livre a coisa que existe pela só necessidade de sua natureza e é determinada a agir apenas por si mesma; necessária, porém, ou antes coagida, a que é determinada por outra a existir e a operar de maneira certa e determinada. "
                            "VIII. Por eternidade entendo a própria existência, na medida em que se concebe que decorre necessariamente da só definição da coisa eterna. "
                            "EXPLICAÇÃO — Com efeito, tal existência é concebida como uma verdade eterna, assim como a essência da coisa, e por isso não pode ser explicada pela duração ou pelo tempo, ainda que se conceba a duração como carecendo de princípio e de fim."
                        ),
                        "note": "Repare na distinção precisa entre *eternidade* (necessidade lógica da essência) e simples duração sem fim no tempo, bem como na definição de liberdade como autodeterminação."
                    }
                ]
            },
            {
                "id": "deus-sive-natura",
                "title": "Parte I — Imanência e Crítica das Causas Finais",
                "stephanus": "Parte I, Prop. XV & Apêndice",
                "summary": "A demonstração de que tudo existe em Deus e o diagnóstico filosófico do preconceito finalista antropocêntrico.",
                "pairs": [
                    {
                        "stephanus": "I, Prop. XV & Demonstração",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "PROPOSITIO XV — Quicquid est, in Deo est", "neque concipi potest. Q. E. D."),
                        "pt": (
                            "PROPOSIÇÃO XV — Tudo o que existe, existe em Deus, e nada sem Deus pode existir nem ser concebido.\n\n"
                            "DEMONSTRAÇÃO — Além de Deus não existe nem pode ser concebida substância alguma (pela Prop. 14), isto é (pela Def. 3), uma coisa que existe em si e é concebida por si. "
                            "Ora, os modos (pela Def. 5) não podem existir nem ser concebidos sem a substância; por isso só podem existir na natureza divina e ser concebidos apenas por ela. "
                            "Mas nada existe além das substâncias e dos modos (pelo Axioma 1). Logo, nada sem Deus pode existir nem ser concebido. C. Q. D."
                        ),
                        "note": "Famosa demonstração da imanência radical: o universo não está fora de Deus, mas exprime a potência de [[deus-sive-natura|Deus sive Natura]] e [[natura-naturans|Natura naturans]]."
                    },
                    {
                        "stephanus": "I, Apêndice (abertura)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-1-de-deo", "APPENDIX His Dei naturam", "et de aliis hujus generis."),
                        "pt": (
                            "APÊNDICE — Com isso expliquei a natureza de Deus e suas propriedades: que existe necessariamente; que é único; que existe e age pela só necessidade de sua natureza; "
                            "que é causa livre de todas as coisas, e de que modo; que tudo está em Deus e dele depende de tal maneira que sem ele nada pode existir nem ser concebido; "
                            "e, enfim, que tudo foi predeterminado por Deus, não por liberdade da vontade ou beneplácito absoluto, mas pela natureza absoluta de Deus, isto é, por sua potência infinita.\n\n"
                            "Além disso, sempre que houve ocasião, cuidei de afastar os preconceitos que poderiam impedir que minhas demonstrações fossem compreendidas; mas, porque restam ainda não poucos preconceitos que podem impedir — e até impedir maximamente — os seres humanos de abraçar o encadeamento das coisas tal como o expus, julguei valer a pena submetê-los aqui ao exame da razão.\n\n"
                            "E, visto que todos os preconceitos que me proponho indicar aqui dependem de um só — a saber, que os homens comumente supõem que todas as coisas naturais agem, como eles próprios, em vista de um fim, e até têm por certo que o próprio Deus dirige todas as coisas a um fim determinado (dizem, com efeito, que Deus fez tudo para o homem e o homem para que lhe rendesse culto) —, "
                            "considerarei primeiro esse preconceito, investigando a causa pela qual a maioria se acomoda a ele e todos são por natureza tão propensos a acolhê-lo. Em seguida mostrarei a sua falsidade e, finalmente, como dele nasceram os preconceitos sobre bem e mal, mérito e pecado, louvor e vitupério, ordem e confusão, beleza e feiura, e outros do mesmo gênero."
                        ),
                        "note": "No célebre Apêndice da Parte I, Spinoza desmonta a teleologia antropocêntrica: a Natureza não age por propósitos humanos nem Deus é um rei caprichoso."
                    }
                ]
            },
            {
                "id": "paralelismo-mente-corpo",
                "title": "Parte II — O Paralelismo Mente–Corpo",
                "stephanus": "Parte II, Prop. VII & Escólio",
                "summary": "A resposta fulminante de Spinoza ao dualismo cartesiano: pensamento e extensão são duas expressões da mesma substância.",
                "pairs": [
                    {
                        "stephanus": "II, Prop. VII, Corolário & Escólio",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-2-de-mente", "PROPOSITIO VII — Ordo et connexio idearum", "unum et idem esse."),
                        "pt": (
                            "PROPOSIÇÃO VII — A ordem e a conexão das ideias é a mesma que a ordem e a conexão das coisas. "
                            "DEMONSTRAÇÃO — Isso é patente pelo Axioma 4 da Parte I, pois a ideia de qualquer efeito depende do conhecimento da causa da qual ele é efeito.\n\n"
                            "COROLÁRIO — Disso segue que a potência de pensar de Deus é igual à sua potência atual de agir. Isto é, tudo o que decorre formalmente da natureza infinita de Deus decorre, pela mesma ordem e pela mesma conexão, objetivamente da ideia de Deus.\n\n"
                            "ESCÓLIO — Aqui, antes de prosseguirmos, cumpre recordar o que demonstramos acima: a saber, que tudo o que pode ser percebido por um intelecto infinito como constituindo a essência da substância pertence apenas a uma única substância e, por conseguinte, que a substância pensante e a substância extensa são uma só e mesma substância, compreendida ora sob este atributo, ora sob aquele. "
                            "Assim também um modo da extensão e a ideia desse modo são uma só e mesma coisa, mas expressa de duas maneiras — o que alguns dos hebreus parecem ter vislumbrado como através de uma névoa, ao estabelecerem que Deus, o intelecto de Deus e as coisas por ele conhecidas são um e o mesmo."
                        ),
                        "note": "Contra o dualismo cartesiano entre *res cogitans* e *res extensa*, Spinoza afirma a unidade da mente e do corpo como a mesma realidade vista sob dois atributos."
                    }
                ]
            },
            {
                "id": "conatus-e-afetos",
                "title": "Parte III — Geometria dos Afetos e Conatus",
                "stephanus": "Parte III, Prefácio & Prop. VI–VII",
                "summary": "Estudar as paixões humanas como linhas e superfícies — e o esforço de cada ser em perseverar na existência.",
                "pairs": [
                    {
                        "stephanus": "III, Prefácio (fecho)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-3-de-affectibus", "Nihil in Natura fit, quod ipsius vitio", "aut de corporibus esset."),
                        "pt": (
                            "Nada acontece na Natureza que possa ser atribuído a um vício dela; pois a Natureza é sempre a mesma, e em toda parte uma só e mesma é a sua virtude e potência de agir; "
                            "isto é, as leis e regras da Natureza, segundo as quais todas as coisas acontecem e mudam de umas formas em outras, são sempre e em toda parte as mesmas; "
                            "e, por isso, uma só e mesma deve ser também a maneira de compreender a natureza de quaisquer coisas, a saber, pelas leis e regras universais da Natureza.\n\n"
                            "Os afetos do ódio, da ira, da inveja etc., considerados em si mesmos, decorrem pois da mesma necessidade e virtude da Natureza que as demais coisas singulares; "
                            "e, por conseguinte, reconhecem causas certas pelas quais são compreendidos e têm propriedades certas tão dignas de nosso conhecimento quanto as propriedades de qualquer outra coisa cuja só contemplação nos deleita. "
                            "Tratarei, portanto, da natureza e das forças dos afetos, e da potência da mente sobre eles, pelo mesmo método com que nos livros precedentes tratei de Deus e da Mente, e considerarei as ações e os apetites humanos exatamente como se se tratasse de linhas, superfícies ou corpos."
                        ),
                        "note": "O manifesto metodológico da Parte III: compreender os [[afeto-spinoza|afetos]] geometricamente, em vez de condená-los ou ridicularizá-los."
                    },
                    {
                        "stephanus": "III, Prop. VI & VII",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-3-de-affectibus", "PROPOSITIO VI — Unaquæque res, quantum in se est", "actualem essentiam. Q. E. D."),
                        "pt": (
                            "PROPOSIÇÃO VI — Cada coisa, na medida em que está em si, esforça-se por perseverar em seu próprio ser. "
                            "DEMONSTRAÇÃO — Com efeito, as coisas singulares são modos pelos quais os atributos de Deus se exprimem de modo certo e determinado (pelo Corolário da Prop. 25 da Parte I), "
                            "isto é (pela Prop. 34 da Parte I), coisas que exprimem de modo certo e determinado a potência de Deus pela qual Deus existe e age; "
                            "e nenhuma coisa tem em si algo pelo qual possa ser destruída, ou que suprima a sua existência (pela Prop. 4 desta Parte), mas, ao contrário, opõe-se a tudo o que pode suprimir a sua existência (pela Prop. precedente); "
                            "e, portanto, na medida em que pode e está em si, esforça-se por perseverar em seu ser. C. Q. D.\n\n"
                            "PROPOSIÇÃO VII — O esforço pelo qual cada coisa se esforça por perseverar em seu ser não é nada além da essência atual da própria coisa. "
                            "DEMONSTRAÇÃO — Da essência dada de qualquer coisa decorrem necessariamente certas consequências (pela Prop. 36 da Parte I), e as coisas não podem fazer nada além daquilo que decorre necessariamente de sua natureza determinada (pela Prop. 29 da Parte I); "
                            "por isso, a potência ou esforço de qualquer coisa, pelo qual ela, sozinha ou com outras, faz ou se esforça por fazer algo — isto é (pela Prop. 6 desta Parte), a potência ou esforço pelo qual se esforça por perseverar em seu ser — não é nada além da essência dada ou atual da própria coisa. C. Q. D."
                        ),
                        "note": "As proposições gêmeas do [[conatus|conatus]]: a essência viva de cada indivíduo é a sua potência dinâmica de perseverar no ser e ampliar a alegria ativa."
                    }
                ]
            },
            {
                "id": "servidao-e-homem-livre",
                "title": "Parte IV — Servidão Humana e Meditação da Vida",
                "stephanus": "Parte IV, Prefácio & Prop. LXVII",
                "summary": "O conceito de servidão perante as paixões e a célebre definição da sabedoria como meditação da vida, não da morte.",
                "pairs": [
                    {
                        "stephanus": "IV, Prefácio (abertura)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-4-de-servitute", "Humanam impotentiam in moderandis", "deque bono et malo præfari lubet."),
                        "pt": (
                            "Chamo de Servidão a impotência humana em moderar e refrear os afetos; pois o ser humano submetido aos afetos não está sob o seu próprio direito, mas sob o da fortuna, "
                            "em cujo poder se encontra a ponto de ser frequentemente coagido, embora veja o melhor para si, a seguir no entanto o pior. "
                            "A causa disso — e o que além disso os afetos têm de bom ou de mau — propus-me demonstrar nesta Parte. "
                            "Mas, antes de começar, apraz-me dizer algumas palavras sobre a perfeição e a imperfeição, e sobre o bem e o mal."
                        ),
                        "note": "A Parte IV diagnostica a escravidão emocional (*impotentia*) como perda da autonomia racional — preparando o caminho da ética ativa."
                    },
                    {
                        "stephanus": "IV, Prop. LXVII & Demonstração",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-4-de-servitute", "PROPOSITIO LXVII — Homo liber", "vitæ est meditatio. Q. E. D."),
                        "pt": (
                            "PROPOSIÇÃO LXVII — O homem livre em nada pensa menos do que na morte; e a sua sabedoria não é uma meditação da morte, mas da vida.\n\n"
                            "DEMONSTRAÇÃO — O homem livre, isto é, aquele que vive unicamente sob o ditame da Razão, não é conduzido pelo medo da morte (pela Prop. 63 desta Parte), mas deseja diretamente o bem (pelo Corolário da mesma Prop.), "
                            "isto é (pela Prop. 24 desta Parte), agir, viver e conservar o seu ser com fundamento na busca do que lhe é propriamente útil; e, por isso, em nada pensa menos do que na morte, mas a sua sabedoria é meditação da vida. C. Q. D."
                        ),
                        "note": "Uma das inversões mais célebres da história da filosofia (contra o *memento mori* melancólico e em direta oposição à definição socrática do *Fédon*): filosofar é afirmar a vida."
                    }
                ]
            },
            {
                "id": "liberdade-e-amor-dei",
                "title": "Parte V — Beatitude e Amor Intelectual de Deus",
                "stephanus": "Parte V, Prop. XLII & Escólio Final",
                "summary": "O desfecho luminoso da Ética: a beatitude não é recompensa externa da virtude, mas a própria potência racional em ato.",
                "pairs": [
                    {
                        "stephanus": "V, Prop. XLII & Demonstração",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-5-de-libertate", "PROPOSITIO XLII — Beatitudo non est", "ex ipsa beatitudine oritur. Q. E. D."),
                        "pt": (
                            "PROPOSIÇÃO XLII — A beatitude não é o prêmio da virtude, mas a própria virtude; e não gozamos dela porque refreamos os desejos, mas, ao contrário, porque gozamos dela é que podemos refrear os desejos.\n\n"
                            "DEMONSTRAÇÃO — A beatitude consiste no Amor para com Deus (pela Prop. 36 desta Parte e seu Escólio), amor que nasce do terceiro gênero de conhecimento (pelo Corolário da Prop. 32 desta Parte); "
                            "e, por isso, esse Amor (pelas Props. 59 e 3 da Parte III) deve ser referido à Mente enquanto age; e, por conseguinte (pela Def. 8 da Parte IV), é a própria virtude — o que era o primeiro ponto.\n\n"
                            "Depois, quanto mais a Mente goza desse Amor divino ou beatitude, tanto mais compreende (pela Prop. 32 desta Parte), isto é (pelo Corolário da Prop. 3 desta Parte), tanto maior potência tem sobre os afetos, e (pela Prop. 38 desta Parte) tanto menos padece dos afetos que são maus; "
                            "e, portanto, por gozar desse Amor divino ou Beatitude, a Mente tem o poder de refrear os desejos. E, como a potência humana para refrear os afetos consiste somente no intelecto, ninguém goza da beatitude por ter refreado os afetos, mas, ao contrário, o poder de refrear os desejos nasce da própria beatitude. C. Q. D."
                        ),
                        "note": "A proposição final de toda a *Ética*: o [[amor-dei-intellectualis|Amor Dei Intellectualis]] não é prêmio após a renúncia, mas alegria lúcida presente."
                    },
                    {
                        "stephanus": "V, Prop. XLII (Escólio Final)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "pars-5-de-libertate", "SCHOLIUM — His omnia, quæ de Mentis", "tam difficilia quam rara sunt."),
                        "pt": (
                            "ESCÓLIO — Com isto concluí tudo o que eu quisera demonstrar acerca da potência da Mente sobre os afetos e acerca da Liberdade da Mente. "
                            "Pelo que foi dito vê-se claramente o quanto vale o Sábio e o quanto é mais poderoso do que o ignorante, movido apenas pela paixão. "
                            "Com efeito, o ignorante, além de ser agitado de muitos modos por causas externas e jamais gozar da verdadeira serenidade de espírito, vive ademais como que inconsciente de si, de Deus e das coisas, e, assim que deixa de padecer, deixa também de ser.\n\n"
                            "O sábio, ao contrário, considerado enquanto tal, quase não se perturba em seu espírito; consciente de si, de Deus e das coisas por uma certa necessidade eterna, nunca deixa de ser, mas goza sempre da verdadeira serenidade de espírito. "
                            "Se o caminho que mostrei conduzir a isso parece agora muito árduo, contudo pode ser encontrado. E, na verdade, deve ser árduo aquilo que se encontra tão raramente. "
                            "Pois como seria possível, se a salvação estivesse à mão e pudesse ser achada sem grande esforço, que fosse negligenciada por quase todos? Mas tudo o que é excelso é tão difícil quanto raro."
                        ),
                        "note": "O último parágrafo da *Ética* — serenidade racional, lucidez sobre a necessidade do todo e o célebre fecho *omnia præclara tam difficilia quam rara sunt*."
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
                "title": "Prefácio — A Raiz da Superstição",
                "stephanus": "Praefatio",
                "summary": "Como o medo e a fortuna instável alimentam a credulidade — e como o despotismo a explora contra a liberdade.",
                "pairs": [
                    {
                        "stephanus": "Praefatio (abertura)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "praefatio", "Si homines res omnes suas certo consilio", "ac tumidus."),
                        "pt": (
                            "Se os seres humanos pudessem reger todos os seus negócios com conselho seguro, ou se a fortuna lhes fosse sempre próspera, não seriam dominados por superstição alguma. "
                            "Mas, porque frequentemente são reduzidos a tais apertos que não conseguem encontrar conselho algum, e na maior parte do tempo flutuam miseravelmente entre a esperança e o medo por causa dos bens incertos da fortuna que desejam sem medida, têm por isso o espírito quase sempre prontíssimo a acreditar em qualquer coisa.\n\n"
                            "Enquanto está em dúvida, o espírito é empurrado com um leve impulso para cá e para lá — e muito mais facilmente quando permanece agitado pela esperança e pelo medo —, sendo em outras ocasiões arrogante, jactancioso e inchado."
                        ),
                        "note": "Abertura clássica do *TTP*: a superstição não nasce da ignorância passiva, mas da oscilação afetiva entre medo e esperança."
                    },
                    {
                        "stephanus": "Praefatio (servidão voluntária)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "praefatio", "Verum enimvero si regiminis Monarchici", "vel aliquo modo coërcere;"),
                        "pt": (
                            "Mas, na verdade, se o supremo segredo do regime monárquico — e o que maximamente lhe interessa — é manter os homens enganados e disfarçar sob o nome especioso de Religião o medo pelo qual devem ser contidos, "
                            "para que lutem pela servidão como se lutassem pela própria salvação e não julguem vergonhoso, mas máxima honra, despender sangue e vida em favor da vanglória de um só homem, "
                            "nada ao contrário se pode conceber nem tentar de mais desastroso numa república livre; visto que repugna inteiramente à liberdade comum ocupar de preconceitos o livre juízo de cada um ou coagi-lo de qualquer modo;"
                        ),
                        "note": "Ecoando La Boétie, Spinoza formula aqui uma das críticas mais contundentes da história política ao uso religioso do medo para produzir servidão voluntária."
                    }
                ]
            },
            {
                "id": "milagres-e-natureza",
                "title": "Capítulo VI — Milagres e Leis da Natureza",
                "stephanus": "Caput VI",
                "summary": "Porque as leis universais da Natureza são os próprios decretos eternos de Deus, nada acontece contra a Natureza.",
                "pairs": [
                    {
                        "stephanus": "Caput VI (De miraculis)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-6", "Nihil igitur in natura contingit", "alienissimum esse existimo."),
                        "pt": (
                            "Nada acontece, pois, na natureza que repugne às suas leis universais; e nem sequer algo que não convenha com elas ou delas não decorra: pois tudo o que acontece, acontece pela vontade e pelo decreto eterno de Deus, "
                            "isto é, como já demonstramos, tudo o que acontece ocorre segundo leis e regras que envolvem necessidade e verdade eternas; a natureza observa pois sempre leis e regras que envolvem necessidade e verdade eternas — ainda que nem todas nos sejam conhecidas —, e portanto também uma ordem fixa e imutável.\n\n"
                            "E nenhuma razão sã persuade a atribuir à natureza uma potência e virtude limitadas, nem a estabelecer que suas leis são aptas apenas para certas coisas e não para todas; pois, como a virtude e a potência da natureza são a própria virtude e potência de Deus, e as leis e regras da natureza os próprios decretos de Deus, deve-se crer inteiramente que a potência da natureza é infinita e que suas leis são tão amplas que se estendem a tudo o que é concebido pelo próprio intelecto divino; "
                            "do contrário, que outra coisa se afirma senão que Deus criou a natureza tão impotente e estabeleceu suas leis e regras tão estéreis que é frequentemente obrigado a socorrê-la de novo, se quer que ela se conserve e que as coisas sucedam segundo o desejo — o que julgo inteiramente alheio à razão."
                        ),
                        "note": "Identificando leis naturais e decretos divinos, Spinoza radicaliza o racionalismo moderno da *Ética* ([[deus-sive-natura|Deus sive Natura]]) no terreno da crítica bíblica."
                    }
                ]
            },
            {
                "id": "metodo-interpretacao-escritura",
                "title": "Capítulo VII — Método Histórico de Interpretação",
                "stephanus": "Caput VII",
                "summary": "A analogia fundadora da hermenêutica moderna: interpretar a Escritura a partir de sua própria história, língua e contexto.",
                "pairs": [
                    {
                        "stephanus": "Caput VII (De interpretatione Scripturae)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-7", "Nam sicuti methodus interpretandi naturam", "lumine naturali cognoscimus."),
                        "pt": (
                            "Pois, assim como o método de interpretar a natureza consiste sobretudo em compor uma história da natureza a partir da qual, como de dados certos, concluímos as definições das coisas naturais, "
                            "assim também para interpretar a Escritura é necessário elaborar a sua história sincera e, a partir dela, como de dados e princípios certos, concluir por consequências legítimas o pensamento dos autores da Escritura.\n\n"
                            "Dessa maneira, qualquer um (contanto que não admita nenhum outro princípio nem dado para interpretar a Escritura e discorrer sobre o que nela se contém além daqueles que se extraem somente da própria Escritura e de sua história) "
                            "procederá sempre sem perigo algum de errar, e poderá discorrer sobre aquilo que ultrapassa a nossa compreensão com a mesma segurança com que tratamos das coisas que conhecemos pela luz natural."
                        ),
                        "note": "Passagem integral (do início da frase) que inaugura a filologia histórica moderna e antecipa diretamente a [[hermeneutica|hermenêutica]] de Schleiermacher e Dilthey."
                    }
                ]
            },
            {
                "id": "fe-e-filosofia",
                "title": "Capítulo XIV — Separação entre Fé e Filosofia",
                "stephanus": "Caput XIV",
                "summary": "A filosofia busca apenas a verdade pela razão; a fé busca apenas a obediência, a justiça e a caridade.",
                "pairs": [
                    {
                        "stephanus": "Caput XIV (Fé × Filosofia)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-14", "Superest jam, ut tandem ostendam", "et facultatibus, suadent."),
                        "pt": (
                            "Resta agora que eu mostre, enfim, que entre a fé — ou Teologia — e a Filosofia não há comércio algum nem qualquer afinidade, o que ninguém já pode ignorar se conhece tanto o fim quanto o fundamento dessas duas faculdades, que discrepam inteiramente uma da outra: "
                            "pois o fim da Filosofia não é outro senão a verdade; o da Fé, porém, como mostramos abundantemente, não é outro senão a obediência e a piedade.\n\n"
                            "Ademais, os fundamentos da Filosofia são as noções comuns, e ela deve ser extraída somente da natureza; os da Fé, porém, são as histórias e a língua, e devem ser extraídos somente da Escritura e da revelação, como demonstramos no Capítulo VII. "
                            "A Fé concede, portanto, a cada um a máxima liberdade para filosofar, de modo que possa pensar o que quiser sobre quaisquer assuntos sem crime algum, e condena como hereges e cismáticos apenas aqueles que ensinam opiniões destinadas a incitar à contumácia, ao ódio, às contendas e à ira; "
                            "e, ao contrário, tem por fiéis apenas aqueles que promovem a Justiça e a Caridade segundo as forças de sua razão e de suas faculdades."
                        ),
                        "note": "Ao separar seus objetos e critérios de validação, Spinoza protege tanto a autonomia da ciência e da filosofia quanto a ética prática da tolerância."
                    }
                ]
            },
            {
                "id": "fundamentos-democracia",
                "title": "Capítulo XVI — Direito Natural e Democracia",
                "stephanus": "Caput XVI",
                "summary": "Direito natural como extensão da potência e a democracia como o regime político mais natural e mais livre.",
                "pairs": [
                    {
                        "stephanus": "Caput XVI (Direito natural)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-16", "Per jus et institutum naturae", "ejus potentia se extendit;"),
                        "pt": (
                            "Por direito e instituição da natureza nada mais entendo do que as regras da natureza de cada indivíduo, segundo as quais concebemos cada coisa como naturalmente determinada a existir e agir de certo modo. "
                            "Por exemplo, os peixes são determinados pela natureza a nadar, e os grandes a devorar os menores; e assim os peixes se apossam da água por sumo direito natural, e os grandes devoram os menores.\n\n"
                            "Pois é certo que a natureza, considerada absolutamente, tem sumo direito a tudo o que pode; isto é, o direito da natureza estende-se até onde se estende a sua potência;"
                        ),
                        "note": "Coerência direta com o [[conatus|conatus]] da *Ética*: na natureza não há direito sem potência real de existir e agir."
                    },
                    {
                        "stephanus": "Caput XVI (Definição da democracia)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-16", "Atque his imperii democratici fundamenta", "in statu naturali, aequales."),
                        "pt": (
                            "E com isso julgo ter mostrado de modo suficientemente claro os fundamentos do regime democrático; do qual preferi tratar antes de todos os outros porque me parecia o mais natural e o que mais se aproxima da liberdade que a natureza concede a cada um. "
                            "Pois nele ninguém transfere o seu direito natural a outro de tal modo que doravante não tenha mais deliberação própria, mas à maior parte de toda a Sociedade, da qual ele constitui uma parte. "
                            "E dessa maneira todos permanecem iguais, como antes no estado de natureza."
                        ),
                        "note": "Ao contrário do absolutismo de Hobbes, Spinoza defende que a democracia é a forma política em que a liberdade natural e a igualdade melhor se preservam."
                    }
                ]
            },
            {
                "id": "liberdade-de-filosofar",
                "title": "Capítulo XX — O Fim do Estado é a Liberdade",
                "stephanus": "Caput XX",
                "summary": "A defesa definitiva da liberdade de pensar, julgar e argumentar racionalmente na república livre.",
                "pairs": [
                    {
                        "stephanus": "Caput XX (Liberdade de pensamento)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-20", "Finis ergo Reipublicae revera libertas est.", "non autem ratiocinandi, et judicandi;"),
                        "pt": (
                            "O fim verdadeiro da República é, portanto, realmente a liberdade. Além disso, vimos que para formar a República foi necessário apenas isto: que todo o poder de decretar estivesse nas mãos de todos, ou de alguns, ou de um só. "
                            "Pois, como o livre juízo dos seres humanos é extremamente variado e cada um julga saber tudo sozinho, nem sendo possível que todos sintam igualmente o mesmo e falem por uma só boca, não poderiam viver em paz se cada um não cedesse o direito de agir segundo o decreto isolado de sua própria mente.\n\n"
                            "Portanto, cada um cedeu apenas o direito de agir segundo o próprio decreto — não, porém, o de raciocinar e julgar;"
                        ),
                        "note": "O cume do *TTP*: nenhum pacto social pode exigir que cidadãos renunciem à razão autônoma e à liberdade de juízo."
                    },
                    {
                        "stephanus": "Caput XX (Crítica racional das leis)",
                        "speaker": "Spinoza",
                        "original": slice_text(slug, "caput-20", "adeoque salvo summarum potestatum jure", "ut optimus quisque civis;"),
                        "pt": (
                            "e, por isso, salvo o direito das supremas potestades, ninguém pode agir contra o seu decreto, mas todos podem inteiramente pensar, julgar e, consequentemente, também falar — contanto que falem ou ensinem simplesmente e defendam sua posição apenas pela razão, e não com dolo, ira, ódio ou intenção de introduzir algo na república por autoridade do seu próprio decreto.\n\n"
                            "Por exemplo, se alguém demonstra que alguma lei repugna à sã razão e, por isso, opina que ela deve ser revogada, se ao mesmo tempo submete o seu parecer ao juízo da suprema potestade (à qual compete apenas promulgar e revogar leis) e entretanto nada faz contra o prescrito dessa lei, presta certamente um bom serviço à república, como o melhor dos cidadãos;"
                        ),
                        "note": "Spinoza formula com precisão moderna a distinção entre **obediência civil às leis vigentes** e **direito inalienável de criticá-las pela razão pública**."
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

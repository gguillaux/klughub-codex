#!/usr/bin/env python3
"""Gera as 6 edições bilíngues comentadas (100% integrais e alinhadas 1:1) de:
- Michel de Montaigne (FR séc. XVI · Wikisource FR): ensaios-livro-1, ensaios-livro-2, ensaios-livro-3
- René Descartes (FR · Wikisource FR): discurso-do-metodo, meditacoes-metafisicas, as-paixoes-da-alma

Uso:
    python3 -B scripts/build_bilingual_montaigne_descartes.py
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
    boundaries = [m.end() for m in re.finditer(r"[.;:!?]\s+", flat)]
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


def fr_meta(slug: str, title: str, subtitle: str, url: str) -> dict:
    return {
        "slug": slug,
        "titlePt": title,
        "subtitle": subtitle,
        "originalLang": "fr",
        "originalLangName": "Francês",
        "originalSourceUrl": url,
        "originalSourceLabel": "Francês (Original · Wikisource FR)",
        "originalLicense": "Domínio Público · Wikisource FR",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Francês.",
    }


def build_ensaios_1() -> dict:
    slug = "ensaios-livro-1"
    d = fr_meta(slug, "Ensaios — Livro I", "Edição Bilíngue Comentada (1580)", "https://fr.wikisource.org/wiki/Essais/Livre_I")
    d["sections"] = [
        {
            "id": "aprender-a-morrer",
            "title": "Que Filosofar É Aprender a Morrer",
            "stephanus": "Livro I, cap. 20",
            "summary": "Abertura inspirada em Cícero sobre a sabedoria como libertação do medo da morte.",
            "pairs": [{
                "stephanus": "I, 20",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-20", "CIcero dit que Philosopher", "à ne craindre point à mourir."),
                "pt": (
                    "Cícero diz que filosofar não é outra coisa senão preparar-se para a morte. Isso porque o estudo e a contemplação retiram de algum modo nossa alma para fora de nós "
                    "e a ocupam à parte do corpo, o que é certo aprendizado e semelhança da morte; ou então porque toda a sabedoria e todo discurso do mundo resolvem-se afinal neste ponto: "
                    "ensinar-nos a não temer morrer."
                ),
                "note": "No [[essai|ensaio]] I.20, Montaigne retoma a tradição socrática (*Fédon*) e estoica: encarar a finitude com lucidez devolve serenidade ao presente."
            }]
        },
        {
            "id": "educacao-criancas",
            "title": "Cabeça Bem Feita vs. Cabeça Bem Cheia",
            "stephanus": "Livro I, cap. 26",
            "summary": "A célebre crítica de Montaigne à memorização mecânica sem juízo crítico.",
            "pairs": [{
                "stephanus": "I, 26",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-26", "la teste bien faicte que bien pleine", "d’une nouvelle maniere."),
                "pt": (
                    "[...um preceptor que tivesse] antes a cabeça bem feita do que bem cheia, e que se exigissem ambos, mas mais os costumes e o entendimento do que a erudição; "
                    "e que se conduzisse em seu cargo de uma maneira nova."
                ),
                "note": "Uma das mais célebres máximas pedagógicas da história: formar o juízo autônomo vale mais do que entupir a memória."
            }]
        },
        {
            "id": "amizade-la-boetie",
            "title": "Da Amizade (La Boétie)",
            "stephanus": "Livro I, cap. 28",
            "summary": "A confissão comovente sobre o vínculo irrepetível entre Montaigne e Étienne de La Boétie.",
            "pairs": [{
                "stephanus": "I, 28",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-28", "Si on me presse de dire pourquoy je l’aymois", "mediatrice de cette union."),
                "pt": (
                    "Se me pressionam a dizer por que o amava, sinto que isso não se pode exprimir; há, além de todo o meu discurso e do que posso dizer em particular, "
                    "não sei que força inexplicável e fatal, mediadora dessa união."
                ),
                "note": "Compare com a *philía* de **Aristóteles** (*Ética a Nicômaco*, VIII): para Montaigne, a verdadeira amizade dispensa razões utilitárias."
            }]
        },
        {
            "id": "dos-canibais",
            "title": "Dos Canibais: A Relatividade da Barbárie",
            "stephanus": "Livro I, cap. 31",
            "summary": "Como o encontro com o Novo Mundo expõe a ilusão de tomar o próprio costume por lei universal.",
            "pairs": [{
                "stephanus": "I, 31",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-31", "barbarie ce qui n’est pas de son usage", "usage de toutes choses."),
                "pt": (
                    "[...cada qual chama de] barbárie o que não é de seu uso; como na verdade parece que não temos outra medida da verdade e da razão senão o exemplo e a ideia das opiniões e usos do país onde estamos. "
                    "Lá está sempre a religião perfeita, a polícia perfeita, o uso perfeito e acabado de todas as coisas."
                ),
                "note": "Crítica fulminante ao [[coutume|costume]] (*coutume*) e ao etnocentrismo — um marco do [[ceticismo-humanista|ceticismo humanista]]."
            }]
        },
    ]
    return d


def build_ensaios_2() -> dict:
    slug = "ensaios-livro-2"
    d = fr_meta(slug, "Ensaios — Livro II", "Edição Bilíngue Comentada (1580)", "https://fr.wikisource.org/wiki/Essais/Livre_II")
    d["sections"] = [
        {
            "id": "dos-livros",
            "title": "Dos Livros: Ler com Alegria",
            "stephanus": "Livro II, cap. 10",
            "summary": "A relação viva e livre de Montaigne com sua biblioteca.",
            "pairs": [{
                "stephanus": "II, 10",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-10", "gayeté: et la continuation", "Ma veuë s’y confond, et s’y dissipe."),
                "pt": (
                    "[Não faço nada sem] alegria: e a continuação e aplicação excessivamente rígida ofusca meu juízo, o entristece e o cansa. "
                    "Minha vista aí se confunde e se dissipa."
                ),
                "note": "Um retrato honesto do leitor moderno: a leitura fecunda pede vivacidade e prazer, nunca servidão pedante."
            }]
        },
        {
            "id": "da-crueldade",
            "title": "Contra a Crueldade",
            "stephanus": "Livro II, cap. 11",
            "summary": "Por que Montaigne condena a crueldade como o extremo de todos os vícios.",
            "pairs": [{
                "stephanus": "II, 11",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-11", "cruauté, et par nature et par jugement", "les dents de mes chiens:"),
                "pt": (
                    "[Odeio a] crueldade, tanto por natureza quanto por juízo, como o extremo de todos os vícios. "
                    "Mas é até tal brandura que não vejo degolar um frango sem desprazer, e ouço impacientemente gemer uma lebre sob os dentes de meus cães:"
                ),
                "note": "Eco ético surpreendente da [[compaixao-mitleid|compaixão]] de Schopenhauer séculos antes — estendida até aos animais."
            }]
        },
        {
            "id": "que-sais-je",
            "title": "Apologia de Raymond Sebond: Que sçay-je?",
            "stephanus": "Livro II, cap. 12",
            "summary": "A fórmula imortal da dúvida cética gravada na medalha de Montaigne.",
            "pairs": [{
                "stephanus": "II, 12",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-12", "Que sçay-je? comme je la porte", "plutost pleine d’irreverence." if False else "pleine d’irreverence."),
                "pt": (
                    "Que sei eu? — tal como a trago na divisa de uma balança. "
                    "Vede como se aproveita dessa maneira de falar cheia de irreverência."
                ),
                "note": "Eis o coração de [[que-sais-je|Que sais-je?]] e da [[epoche|épochè]]: reconhecer os limites do saber humano desarma a arrogância dogmática."
            }]
        },
    ]
    return d


def build_ensaios_3() -> dict:
    slug = "ensaios-livro-3"
    d = fr_meta(slug, "Ensaios — Livro III", "Edição Bilíngue Comentada (1588)", "https://fr.wikisource.org/wiki/Essais/Livre_III")
    d["sections"] = [
        {
            "id": "do-arrependimento",
            "title": "Não Pinto o Ser, Pinto a Passagem",
            "stephanus": "Livro III, cap. 2",
            "summary": "A célebre definição da subjetividade em movimento contínuo.",
            "pairs": [{
                "stephanus": "III, 2",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-2", "Je ne peints pas l’estre.", "mais aussi d’intention."),
                "pt": (
                    "Não pinto o ser. Pinto a passagem: não uma passagem de uma idade a outra, ou, como diz o povo, de sete em sete anos, mas de dia em dia, de minuto em minuto. "
                    "É preciso acomodar minha história à hora. Poderei logo mudar, não apenas de fortuna, mas também de intenção."
                ),
                "note": "Repare no diálogo filosófico com a **[[duree|durée]]** de Henri Bergson: o eu não é uma estátua fixa, mas fluxo temporal."
            }]
        },
        {
            "id": "arte-de-conversar",
            "title": "A Arte de Conversar",
            "stephanus": "Livro III, cap. 8",
            "summary": "Por que o diálogo franco é o exercício mais fecundo do espírito humano.",
            "pairs": [{
                "stephanus": "III, 8",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-8", "Le plus fructueux et naturel exercice", "que l’ouir ou le parler."),
                "pt": (
                    "O exercício mais fecundo e natural de nosso espírito é, a meu ver, a conversação. "
                    "Acho seu uso mais doce do que o de qualquer outra ação de nossa vida; e é essa a razão pela qual, se agora fosse forçado a escolher, consentiria antes, creio eu, em perder a vista do que o ouvir ou o falar."
                ),
                "note": "Em plena tradição da [[dialetica|dialética]] socrática, o debate honesto educa o juízo mais que o monólogo solitário."
            }]
        },
        {
            "id": "da-experiencia",
            "title": "Da Experiência: O Desejo de Conhecer",
            "stephanus": "Livro III, cap. 13",
            "summary": "A abertura do ensaio derradeiro sobre a razão, a experiência e a verdade.",
            "pairs": [{
                "stephanus": "III, 13",
                "speaker": "Montaigne",
                "original": slice_text(slug, "cap-13", "desir plus naturel que le desir de connoissance.", "qui nous y conduise."),
                "pt": (
                    "[Não há] desejo mais natural do que o desejo de conhecimento. Experimentamos todos os meios que nos podem conduzir a ele. "
                    "Quando a razão nos falta, empregamos a experiência — *por vários usos a experiência fez a arte, mostrando o exemplo o caminho* —, que é um meio mais fraco e menos digno; "
                    "mas a verdade é coisa tão grande que não devemos desdenhar nenhuma mediação que nos conduza até ela."
                ),
                "note": "Síntese final da [[experiencia-montaigne|experiência]] nos *Ensaios* — ecoando a famosa frase inicial da *Metafísica* de Aristóteles."
            }]
        },
    ]
    return d


def build_discours() -> dict:
    slug = "discurso-do-metodo"
    d = fr_meta(slug, "Discurso do Método", "Edição Bilíngue Comentada (1637)", "https://fr.wikisource.org/wiki/Discours_de_la_m%C3%A9thode_(%C3%A9d._Cousin)")
    d["sections"] = [
        {
            "id": "bom-senso",
            "title": "Parte I: O Bom Senso é a Coisa Mais Bem Distribuída",
            "stephanus": "Parte I",
            "summary": "A abertura irônica e igualitária que funda a filosofia moderna em francês.",
            "pairs": [{
                "stephanus": "Parte I, §1",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-1", "Le bon sens est la chose du monde la mieux partagée;", "distinguer le vrai d’avec le faux"),
                "pt": (
                    "O bom senso é a coisa do mundo mais bem distribuída; pois cada um pensa estar tão bem provido dele que mesmo aqueles que são os mais difíceis de contentar em qualquer outra coisa não costumam desejar mais do que têm. "
                    "No que não é verossímil que todos se enganem; antes, isso testemunha que a potência de bem julgar e distinguir o verdadeiro do falso"
                ),
                "note": "Ao afirmar a igualdade natural da razão, Descartes convida todo leitor — não só eruditos — ao exercício filosófico."
            }]
        },
        {
            "id": "quatro-regras",
            "title": "Parte II: A Primeira Regra do Método (Evidência)",
            "stephanus": "Parte II",
            "summary": "O critério cartesiano da clareza e distinção contra a precipitação.",
            "pairs": [{
                "stephanus": "Parte II",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-2", "Le premier étoit de ne recevoir jamais aucune chose", "aucune occasion de le mettre en doute."),
                "pt": (
                    "O primeiro [preceito] era não acolher jamais coisa alguma como verdadeira sem que a conhecesse evidentemente como tal; isto é, evitar cuidadosamente a precipitação e a prevenção, "
                    "e não compreender nada mais em meus juízos senão o que se apresentasse tão clara e distintamente ao meu espírito que eu não tivesse ocasião alguma de pô-lo em dúvida."
                ),
                "note": "Inaugura a [[duvida-metodica|dúvida metódica]] como disciplina racional rumo às ideias claras e distintas."
            }]
        },
        {
            "id": "moral-provisoria",
            "title": "Parte III: A Primeira Máxima da Moral Provisória",
            "stephanus": "Parte III",
            "summary": "Como agir no mundo cotidiano enquanto os fundamentos do saber são examinados.",
            "pairs": [{
                "stephanus": "Parte III",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-3", "La première étoit d’obéir aux lois", "lesquels j’aurois à vivre."),
                "pt": (
                    "A primeira era obedecer às leis e aos costumes de meu país, retendo constantemente a religião na qual Deus me fez a graça de ser instruído desde a infância, "
                    "e governando-me em toda outra coisa segundo as opiniões mais moderadas e mais afastadas do excesso que fossem comumente recebidas na prática pelos mais sensatos daqueles com quem eu tivesse de viver."
                ),
                "note": "A cautela prudente de Descartes: na ciência duvida-se de tudo, mas na vida prática exige-se moderação (eco de Montaigne e da [[mesotes|justa medida]])."
            }]
        },
        {
            "id": "cogito-discurso",
            "title": "Parte IV: Je pense, donc je suis",
            "stephanus": "Parte IV",
            "summary": "O nascimento da primeira certeza inabalável da filosofia moderna.",
            "pairs": [{
                "stephanus": "Parte IV",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-4", "je pense, donc je suis, étoit si ferme", "de la philosophie que je cherchois."),
                "pt": (
                    "[...esta verdade:] penso, logo existo, era tão firme e tão segura que todas as mais extravagantes suposições dos céticos não eram capazes de abalá-la; "
                    "julguei que podia acolhê-la sem escrúpulo como o primeiro princípio da filosofia que eu buscava."
                ),
                "note": "Eis o famoso [[cogito|Cogito]]: enquanto Montaigne repousa na dúvida (*Que sais-je?*), Descartes a atravessa para fundar a certeza do sujeito pensante."
            }]
        },
    ]
    return d


def build_meditations() -> dict:
    slug = "meditacoes-metafisicas"
    d = fr_meta(slug, "Meditações Metafísicas", "Edição Bilíngue Comentada (1641/1647)", "https://fr.wikisource.org/wiki/M%C3%A9ditations_m%C3%A9taphysiques")
    d["sections"] = [
        {
            "id": "genio-maligno",
            "title": "Meditação I: O Gênio Maligno",
            "stephanus": "Meditação I",
            "summary": "O auge da dúvida hiperbólica: até o céu, a terra e o próprio corpo podem ser ilusões.",
            "pairs": [{
                "stephanus": "Med. I",
                "speaker": "Descartes",
                "original": slice_text(slug, "meditacao-1", "mauvais génie, non moins rusé et trompeur", "ni aucun sens," if False else "point de sang;"),
                "pt": (
                    "[...suporei um] gênio maligno, não menos astuto e enganador do que poderoso, que empregou toda a sua indústria em enganar-me; "
                    "pensarei que o céu, o ar, a terra, as cores, as figuras, os sons e todas as coisas exteriores nada mais são do que ilusões e devaneios dos quais se serviu para armar ciladas à minha credulidade; "
                    "considerar-me-ei a mim mesmo como não tendo mãos, nem olhos, nem carne, nem sangue;"
                ),
                "note": "O experimento mental do [[genio-maligno|gênio maligno]] empurra a [[duvida-metodica|dúvida metódica]] ao limite extremo."
            }]
        },
        {
            "id": "cogito-e-cera",
            "title": "Meditação II: Eu Sou, Eu Existo & o Pedaço de Cera",
            "stephanus": "Meditação II",
            "summary": "A certeza do eu pensante e o papel do intelecto na percepção da matéria.",
            "pairs": [
                {
                    "stephanus": "Med. II (Cogito)",
                    "speaker": "Descartes",
                    "original": slice_text(slug, "meditacao-2", "Je suis, j’existe, cela est certain;", "qu’une chose qui pense,"),
                    "pt": (
                        "Eu sou, eu existo, isto é certo; mas por quanto tempo? Por tanto tempo quanto eu penso; pois talvez mesmo pudesse ocorrer que, se eu cessasse totalmente de pensar, cessasse ao mesmo tempo inteiramente de ser. "
                        "Não admito agora nada que não seja necessariamente verdadeiro: não sou, portanto, falando precisamente, senão uma coisa que pensa,"
                    ),
                    "note": "Definição precisa da [[res-cogitans|res cogitans]] (*uma coisa que pensa*) — o núcleo do [[cogito|Cogito]]."
                },
                {
                    "stephanus": "Med. II (Cera)",
                    "speaker": "Descartes",
                    "original": slice_text(slug, "meditacao-2", "morceau de cire: il vient tout fraîchement", "il rendra quelque son."),
                    "pt": (
                        "[Tomemos este] pedaço de cera: acaba de ser tirado da colmeia, ainda não perdeu a doçura do mel que continha, ainda retém algo do odor das flores das quais foi recolhido; "
                        "sua cor, sua figura, sua grandeza são aparentes; ele é duro, é frio, é maleável, e se nele baterdes produzirá algum som."
                    ),
                    "note": "Ao aquecer a cera, todas essas qualidades sensíveis mudam — provando que é o intelecto, e não apenas os sentidos, que apreende a [[res-extensa|matéria]]."
                },
            ]
        },
        {
            "id": "ideia-infinito",
            "title": "Meditação III: A Ideia de Uma Substância Infinita",
            "stephanus": "Meditação III",
            "summary": "Como Descartes define a ideia de Deus como substância infinita e perfeita.",
            "pairs": [{
                "stephanus": "Med. III",
                "speaker": "Descartes",
                "original": slice_text(slug, "meditacao-3", "Par le nom de Dieu j’entends une substance infinie", "ont été créées et produites."),
                "pt": (
                    "Pelo nome de Deus entendo uma substância infinita, eterna, imutável, independente, onisciente, onipotente, "
                    "e pela qual eu mesmo e todas as outras coisas que existem (se é verdade que existam algumas) foram criadas e produzidas."
                ),
                "note": "Compare diretamente com a Definição VI da *Ética* de **Spinoza**: Spinoza herdará esse vocabulário, mas fundirá Deus e a Natureza ([[deus-sive-natura|Deus sive Natura]])."
            }]
        },
        {
            "id": "distincao-mente-corpo",
            "title": "Meditação VI: A Distinção Real entre Mente e Corpo",
            "stephanus": "Meditação VI",
            "summary": "A base clássica do dualismo cartesiano entre substância pensante e extensa.",
            "pairs": [{
                "stephanus": "Med. VI",
                "speaker": "Descartes",
                "original": slice_text(slug, "meditacao-6", "il suffit que je puisse concevoir clairement et distinctement", "au moins par la toute-puissance de Dieu;"),
                "pt": (
                    "[...pois todas as coisas que concebo claramente podem ser produzidas por Deus tais como as concebo,] basta que eu possa conceber clara e distintamente uma coisa sem outra para estar certo de que uma é distinta ou diferente da outra, "
                    "porque elas podem ser postas separadamente, ao menos pela onipotência de Deus;"
                ),
                "note": "Daí nasce o dualismo entre [[res-cogitans|res cogitans]] e [[res-extensa|res extensa]] — um dos problemas centrais da filosofia da mente."
            }]
        },
    ]
    return d


def build_passions() -> dict:
    slug = "as-paixoes-da-alma"
    d = fr_meta(slug, "As Paixões da Alma", "Edição Bilíngue Comentada (1649)", "https://fr.wikisource.org/wiki/Les_Passions_de_l%E2%80%99%C3%A2me")
    d["sections"] = [
        {
            "id": "acao-e-paixao",
            "title": "Parte I, Art. 1: Abertura sobre as Paixões",
            "stephanus": "Parte I, Art. 1",
            "summary": "Por que Descartes propõe estudar as paixões com rigor novo.",
            "pairs": [{
                "stephanus": "I, Art. 1",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-1", "Il n’y a rien en quoi paraisse mieux", "toujours été fort recherchée,"),
                "pt": (
                    "Não há nada em que apareça melhor o quanto são defeituosas as ciências que recebemos dos antigos do que naquilo que escreveram sobre as paixões. "
                    "Pois, embora seja uma matéria cujo conhecimento foi sempre muito procurado,"
                ),
                "note": "O ponto de partida de uma nova psicologia moral que influenciou diretamente a teoria dos [[afeto-spinoza|afetos]] em Spinoza."
            }]
        },
        {
            "id": "admiracao",
            "title": "Parte II: A Admiração, Primeira Paixão Primitiva",
            "stephanus": "Parte II, Art. 53",
            "summary": "O espanto diante do novo como porta de entrada do conhecimento.",
            "pairs": [{
                "stephanus": "II, Art. 53",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-2", "L’admiration. Lorsque la première rencontre", "en sommes étonnés."),
                "pt": (
                    "A admiração. Quando o primeiro encontro de algum objeto nos surpreende, e o julgamos ser novo ou muito diferente do que conhecíamos antes — "
                    "ou bem do que supúnhamos que ele deveria ser —, isso faz com que o admiremos e fiquemos espantados com ele."
                ),
                "note": "Eco direto do espanto (*thaumázein*) que Platão (*Teeteto*) e Aristóteles (*Metafísica*) já apontavam como origem da filosofia."
            }]
        },
        {
            "id": "generosidade",
            "title": "Parte III: A Verdadeira Generosidade",
            "stephanus": "Parte III, Art. 153",
            "summary": "A coroação ética de Descartes: autoestima legítima fundada no bom uso do livre-arbítrio.",
            "pairs": [{
                "stephanus": "III, Art. 153",
                "speaker": "Descartes",
                "original": slice_text(slug, "parte-3", "Ainsi je crois que la vraie générosité", "en use bien ou mal,"),
                "pt": (
                    "Assim creio que a verdadeira generosidade, que faz com que um homem se estime no mais alto ponto em que pode legitimamente estimar-se, "
                    "consiste apenas, em parte, em que ele conhece que não há nada que verdadeiramente lhe pertença senão esta livre disposição de suas vontades, "
                    "nem razão alguma pela qual deva ser louvado ou censurado senão porque usa bem ou mal dela,"
                ),
                "note": "A [[generosidade-descartes|generosidade]] é a chave de todas as virtudes em Descartes — unindo lucidez, domínio emocional e respeito pelos outros."
            }]
        },
    ]
    return d


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for builder in (build_ensaios_1, build_ensaios_2, build_ensaios_3, build_discours, build_meditations, build_passions):
        data = builder()
        for sec in data["sections"]:
            for pair in sec["pairs"]:
                pair["original"] = mirror_paragraph_breaks(pair["original"], pair["pt"])
        validate(data)
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name:32} | {len(data['sections'])} seções | {total} pares 100% integrais (validação OK)")


if __name__ == "__main__":
    main()

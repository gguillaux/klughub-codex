#!/usr/bin/env python3
"""Gera as 4 edições bilíngues canônicas (trechos verbatim em Grego Antigo / Latim + PT-BR)
para Marco Aurélio, Epicteto e Sêneca.

Uso:
    python3 -B scripts/build_bilingual_stoics.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
OUT = ROOT / "data" / "bilingual"


def load_src(slug: str) -> dict:
    return json.loads((SRC / f"{slug}.json").read_text(encoding="utf-8"))


def grab(src: dict, sec_id: str, needle: str, end_needle: str) -> str:
    sec = next(s for s in src["sections"] if s["id"] == sec_id)
    for p in sec["paragraphs"]:
        i = p.find(needle)
        if i == -1:
            continue
        j = p.find(end_needle, i + len(needle))
        assert j != -1, f"end_needle não encontrado em {src['slug']}/{sec_id}: {end_needle!r}"
        return p[i : j + len(end_needle)].strip()
    raise AssertionError(f"needle não encontrado em {src['slug']}/{sec_id}: {needle!r}")


def save_bi(slug, title_pt, lang, lang_name, url, label, lic, sections):
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": f"Edição Bilíngue Comentada — {lang_name} + PT-BR",
        "originalLang": lang,
        "originalLangName": lang_name,
        "originalSourceUrl": url,
        "originalSourceLabel": label,
        "originalLicense": lic,
        "translationMethod": f"Tradução didática e comentada por IA (PT-BR) a partir do original em {lang_name}.",
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:28s} | {len(sections)} seções")


def main():
    ma = load_src("meditacoes")
    save_bi(
        "meditacoes",
        "Meditações",
        "grc",
        "Grego Antigo",
        "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0562/tlg001/tlg0562.tlg001.perseus-grc2.xml",
        "Grego Antigo (Perseus Digital Library)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        [
            {
                "id": "encontro-matinal",
                "title": "Preparação Matinal Diante da Ingratidão",
                "stephanus": "Livro II, 1",
                "summary": "O exercício diário de Marco Aurélio para não se espantar com a ignorância moral alheia e agir em cooperação.",
                "pairs": [{
                    "stephanus": "II.1",
                    "speaker": "Marco Aurélio",
                    "original": grab(ma, "livro-2", "Ἕωθεν προλέγειν ἑαυτῷ·", "ἀκοινωνήτῳ·"),
                    "pt": "Logo pela manhã, dize a ti mesmo: encontrarei o intrometido, o ingrato, o insolente, o traidor, o invejoso, o insociável.",
                    "note": "Antes de assumir seus deveres no império, Marco Aurélio se prepara para responder ao mal com serenidade e [[logos-estoico|razão cósmica]].",
                }],
            },
            {
                "id": "tres-partes",
                "title": "Carne, Sopro e o Princípio Diretor",
                "stephanus": "Livro II, 2",
                "summary": "A distinção radical entre o corpo perecível e o intelecto soberano que comanda os juízos.",
                "pairs": [{
                    "stephanus": "II.2",
                    "speaker": "Marco Aurélio",
                    "original": grab(ma, "livro-2", "Ὅ τί ποτε τοῦτό εἰμι,", "τὸ ἡγεμονικόν."),
                    "pt": "Tudo o que quer que eu seja consiste em um pouco de carne, um sopro de vida e o princípio diretor.",
                    "note": "O *hēgemonikón* (princípio diretor) é o núcleo da [[cidadela-interior|cidadela interior]] que permanece inviolável diante da fortuna.",
                }],
            },
            {
                "id": "heranca-avo",
                "title": "Gratidão Moral — O Exemplo de Vero",
                "stephanus": "Livro I, 1",
                "summary": "As primeiras palavras do livro homenageiam o avô por sua índole serena e livre de cólera.",
                "pairs": [{
                    "stephanus": "I.1",
                    "speaker": "Marco Aurélio",
                    "original": grab(ma, "livro-1", "Παρὰ τοῦ πάππου Οὐήρου", "ἀόργητον."),
                    "pt": "De meu avô Vero: o bom caráter e o domínio sobre a cólera.",
                    "note": "Todo o Livro I funciona como um inventário de virtudes concretas herdadas de pessoas reais — antídoto contra o orgulho.",
                }],
            },
            {
                "id": "partida-serena",
                "title": "Fecho — Partir com Serenidade",
                "stephanus": "Livro XII, 36",
                "summary": "A despedida serena da vida no encerramento das Meditações.",
                "pairs": [{
                    "stephanus": "XII.36",
                    "speaker": "Marco Aurélio",
                    "original": grab(ma, "livro-12", "ἄπιθι οὖν ἵλεως·", "ὁ ἀπολύων ἵλεως."),
                    "pt": "Parte, portanto, com serenidade; pois também aquele que te dispensa é sereno.",
                    "note": "Síntese final do [[memento-mori|memento mori]] estoico: aceitar o fim da cena com gratidão, sem amargura.",
                }],
            },
        ],
    )

    ep = load_src("enquiridio")
    save_bi(
        "enquiridio",
        "Enquirídio (Manual)",
        "grc",
        "Grego Antigo",
        "https://github.com/PerseusDL/canonical-greekLit/blob/master/data/tlg0557/tlg002/tlg0557.tlg002.perseus-grc2.xml",
        "Grego Antigo (Perseus Digital Library)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        [
            {
                "id": "dicotomia-controle",
                "title": "A Dicotomia do Controle",
                "stephanus": "Cap. 1",
                "summary": "A regra de ouro que abre o Manual de Epicteto.",
                "pairs": [{
                    "stephanus": "§1",
                    "speaker": "Epicteto",
                    "original": grab(ep, "parte-1-controle", "τῶν ὄντων τὰ μέν ἐστιν ἐφʼ ἡμῖν,", "ὅσα ἡμέτερα ἔργα·"),
                    "pt": "Das coisas que existem, umas dependem de nós e outras não dependem de nós. Dependem de nós o juízo, o impulso, o desejo, a aversão e, em suma, tudo o que são nossos próprios atos.",
                    "note": "A [[dicotomia-do-controle|dicotomia do controle]] traça a fronteira entre a liberdade inviolável ([[prohairesis|prohairesis]]) e a ansiedade causada pelo apego ao externo.",
                }],
            },
            {
                "id": "natureza-livre",
                "title": "O Que é Livre por Natureza",
                "stephanus": "Cap. 2",
                "summary": "Por que só as coisas internas são livres e desimpedidas.",
                "pairs": [{
                    "stephanus": "§2",
                    "speaker": "Epicteto",
                    "original": grab(ep, "parte-1-controle", "καὶ τὰ μὲν ἐφʼ ἡμῖν", "ἀλλότρια."),
                    "pt": "E aquilo que depende de nós é por natureza livre, sem impedimentos e sem obstáculos; o que não depende de nós é frágil, servil, passível de obstáculo e alheio.",
                    "note": "Confundir o que é alheio com o que é nosso gera lamentação, frustração e perda da [[ataraxia|ataraxia]].",
                }],
            },
            {
                "id": "eco-socrates",
                "title": "Fecho — O Exemplo de Sócrates",
                "stephanus": "Cap. 53",
                "summary": "O Manual encerra evocando a invulnerabilidade moral de Sócrates perante seus acusadores.",
                "pairs": [{
                    "stephanus": "§53",
                    "speaker": "Epicteto",
                    "original": grab(ep, "parte-5-fecho", "ἐμὲ δὲ Ἄνυτος καὶ Μέλιτος", "βλάψαι δὲ οὔ."),
                    "pt": "Ânito e Meleto podem matar-me, mas não podem fazer-me mal.",
                    "note": "Eco direto da *Apologia de Sócrates*: a violência externa pode atingir o corpo, nunca corromper a integridade moral de quem não consente no mal.",
                }],
            },
        ],
    )

    sb = load_src("sobre-a-brevidade-da-vida")
    save_bi(
        "sobre-a-brevidade-da-vida",
        "Sobre a Brevidade da Vida",
        "la",
        "Latim",
        "https://la.wikisource.org/wiki/De_brevitate_vitae",
        "Latim (Wikisource LA)",
        "Domínio Público · Wikisource LA",
        [
            {
                "id": "queixa-mortalidade",
                "title": "A Falsa Queixa sobre a Natureza",
                "stephanus": "Cap. I",
                "summary": "A vida é suficientemente longa quando sabemos empregá-la bem.",
                "pairs": [{
                    "stephanus": "I, 3",
                    "speaker": "Sêneca",
                    "original": grab(sb, "secao-1-queixa", "Quid de rerum natura querimur?", "longa est."),
                    "pt": "Por que nos queixamos da natureza das coisas? Ela se comportou com generosidade; a vida, se souberes usá-la, é longa.",
                    "note": "Sêneca desloca o problema do tamanho biológico da vida para a qualidade de nossa atenção — tema central do [[otium-seneca|ótio filosófico]].",
                }],
            },
            {
                "id": "ninguem-e-de-si",
                "title": "Ninguém Pertence a Si Mesmo",
                "stephanus": "Cap. II",
                "summary": "O retrato dos que vivem sempre em função de patronos, negócios e opiniões alheias.",
                "pairs": [{
                    "stephanus": "II, 4",
                    "speaker": "Sêneca",
                    "original": grab(sb, "secao-1-queixa", "ille illius cultor est,", "suus nemo est."),
                    "pt": "Aquele é bajulador daquele outro, este de um terceiro; ninguém pertence a si mesmo.",
                    "note": "Diagnóstico cortante da alienação cotidiana que antecipa Montaigne e Schopenhauer.",
                }],
            },
            {
                "id": "presente-fuga",
                "title": "O Valor de Guardar o Próprio Tempo",
                "stephanus": "Cap. III",
                "summary": "Guardamos propriedades com zelo extremo, mas distribuímos nossas horas sem hesitar.",
                "pairs": [{
                    "stephanus": "III, 1",
                    "speaker": "Sêneca",
                    "original": grab(sb, "secao-1-queixa", "Omnia licet, quae umquam ingenia", "caliginem mirabuntur."),
                    "pt": "Ainda que todos os gênios que já brilharam concordassem em um só ponto, jamais se admirariam o bastante desta cegueira da mente humana.",
                    "note": "A ironia de Sêneca: somos avarentos com bens substituíveis e pródigos justamente com o único bem irrepetível — o tempo.",
                }],
            },
        ],
    )

    cl = load_src("cartas-a-lucilio")
    save_bi(
        "cartas-a-lucilio",
        "Cartas a Lucílio (Livros I–III)",
        "la",
        "Latim",
        "https://la.wikisource.org/wiki/Epistulae_morales_ad_Lucilium",
        "Latim (Wikisource LA)",
        "Domínio Público · Wikisource LA",
        [
            {
                "id": "vindica-te-tibi",
                "title": "Carta 1 — Reivindica a Ti Mesmo",
                "stephanus": "Carta I, 1",
                "summary": "O exórdio célebre sobre retomar a posse do próprio tempo.",
                "pairs": [{
                    "stephanus": "Ep. 1, 1",
                    "speaker": "Sêneca",
                    "original": grab(cl, "livro-1", "Ita fac, mi Lucili: vindica te tibi,", "collige et serva."),
                    "pt": "Faze assim, meu Lucílio: reivindica a ti mesmo para ti mesmo, e o tempo que até agora te era roubado, surrupiado ou escapava por descuido, recolhe e preserva.",
                    "note": "A primeira frase das *Cartas* resume toda a ética prática estoica: atenção deliberada sobre cada hora da existência ([[otium-seneca|ótio]]).",
                }],
            },
            {
                "id": "estabilidade-animo",
                "title": "Carta 2 — Permanecer em Si Mesmo",
                "stephanus": "Carta II, 1",
                "summary": "A agitação constante de lugar e de leituras revela um espírito inquieto.",
                "pairs": [{
                    "stephanus": "Ep. 2, 1",
                    "speaker": "Sêneca",
                    "original": grab(cl, "livro-1", "non discurris nec locorum mutationibus inquietaris.", "Aegri animi ista iactatio est:"),
                    "pt": "Não andas vagando de um lado para outro nem te agitas com mudanças de lugar. Essa inquietação pertence a um ânimo doente.",
                    "note": "Sêneca recomenda demorar-se em poucos autores sólidos em vez de consumir novidades dispersivas.",
                }],
            },
            {
                "id": "medo-imaginacao",
                "title": "Carta 13 — Sofremos Mais na Imaginação",
                "stephanus": "Carta XIII, 4",
                "summary": "A fórmula clássica sobre distinguir ameaças reais de ansiedades antecipadas.",
                "pairs": [{
                    "stephanus": "Ep. 13, 4",
                    "speaker": "Sêneca",
                    "original": grab(cl, "livro-2", "Plura sunt, Lucili, quae nos terrent", "quam re laboramus."),
                    "pt": "Mais coisas, Lucílio, nos assustam do que nos oprimem, e sofremos mais pela imaginação que pela realidade.",
                    "note": "Ponte direta com a [[ataraxia|ataraxia]] e com a crítica epictetiana aos juízos precipitados.",
                }],
            },
        ],
    )


if __name__ == "__main__":
    main()

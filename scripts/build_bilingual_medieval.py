#!/usr/bin/env python3
"""Gera as 2 edições bilíngues canônicas (Latim verbatim + PT-BR) de Santo Agostinho e Tomás de Aquino.

Uso:
    python3 -B scripts/build_bilingual_medieval.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
OUT = ROOT / "data" / "bilingual"


def load_src(slug): return json.loads((SRC / f"{slug}.json").read_text(encoding="utf-8"))


def grab(src, sec_id, needle, end_needle):
    sec = next(s for s in src["sections"] if s["id"] == sec_id)
    for p in sec["paragraphs"]:
        i = p.find(needle)
        if i == -1: continue
        j = p.find(end_needle, i + len(needle))
        assert j != -1, f"end_needle missing in {src['slug']}/{sec_id}: {end_needle!r}"
        return p[i : j + len(end_needle)].strip()
    raise AssertionError(f"needle missing in {src['slug']}/{sec_id}: {needle!r}")


def save_bi(slug, title_pt, url, sections):
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": "Edição Bilíngue Comentada — Latim + PT-BR",
        "originalLang": "la",
        "originalLangName": "Latim",
        "originalSourceUrl": url,
        "originalSourceLabel": "Latim (Wikisource LA)",
        "originalLicense": "Domínio Público · Wikisource LA",
        "translationMethod": "Tradução didática e comentada por IA (PT-BR) a partir do original em Latim.",
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:28s} | {len(sections)} seções")


def main():
    ag = load_src("confissoes")
    save_bi("confissoes", "Confissões", "https://la.wikisource.org/wiki/Confessiones", [
        {
            "id": "coracao-inquieto",
            "title": "A Inquietação do Coração",
            "stephanus": "Livro I, 1",
            "summary": "A abertura célebre das Confissões sobre a inquietação existencial do ser humano.",
            "pairs": [{
                "stephanus": "I, 1",
                "speaker": "Agostinho",
                "original": grab(ag, "livro-1", "fecisti nos ad te", "requiescat in te."),
                "pt": "Fizeste-nos para ti, e inquieto está o nosso coração enquanto não repousa em ti.",
                "note": "Esta abertura inaugura a tradição da [[interioridade-agostiniana|interioridade]] ocidental: o autoconhecimento passa pelo exame dos afetos e do desejo.",
            }],
        },
        {
            "id": "palacios-memoria",
            "title": "Os Campos e Palácios da Memória",
            "stephanus": "Livro X, 8",
            "summary": "A memória descrita como vasto arquivo interior onde habita a própria identidade.",
            "pairs": [{
                "stephanus": "X, 8",
                "speaker": "Agostinho",
                "original": grab(ag, "livro-10", "et venio in campos et lata praetoria memoriae,", "invectarum."),
                "pt": "E chego aos campos e amplos palácios da memória, onde se encontram tesouros de inumeráveis imagens trazidas de toda sorte de coisas percebidas pelos sentidos.",
                "note": "O Livro X antecipa a fenomenologia moderna da consciência e dialoga diretamente com a memória-cone de Henri Bergson.",
            }],
        },
        {
            "id": "enigma-tempo",
            "title": "Que é, pois, o Tempo?",
            "stephanus": "Livro XI, 14",
            "summary": "O paradoxo célebre sobre nossa intimidade cotidiana com o tempo e a dificuldade de defini-lo.",
            "pairs": [{
                "stephanus": "XI, 14",
                "speaker": "Agostinho",
                "original": grab(ag, "livro-11", "quid est ergo tempus?", "nescio."),
                "pt": "Que é, pois, o tempo? Se ninguém me pergunta, eu sei; mas se quero explicar a quem pergunta, não sei.",
                "note": "Daí nasce a teoria da [[distentio-animi|distentio animi]]: passado, presente e futuro medem-se na alma como memória, atenção e expectativa.",
            }],
        },
    ])

    aq = load_src("o-ente-e-a-essencia")
    save_bi("o-ente-e-a-essencia", "O Ente e a Essência", "https://la.wikisource.org/wiki/De_ente_et_essentia", [
        {
            "id": "prologo-pequeno-erro",
            "title": "Um Pequeno Erro no Princípio",
            "stephanus": "Prólogo",
            "summary": "A advertência que justifica a precisão rigorosa dos conceitos de ente e essência.",
            "pairs": [{
                "stephanus": "Prooemium",
                "speaker": "Tomás de Aquino",
                "original": grab(aq, "parte-1-ente", "Quia parvus error in principio", "in principio suae metaphysicae,"),
                "pt": "Porque um pequeno erro no princípio é grande no fim, segundo o Filósofo no primeiro livro de Sobre o Céu e o Mundo, e ente e essência são o que primeiro o intelecto concebe, como diz Avicena no início de sua Metafísica...",
                "note": "Tomás une a autoridade de Aristóteles (*o Filósofo*) ao filósofo persa Avicena, preparando a distinção entre [[essencia-e-existencia|essência e existência]].",
            }],
        },
        {
            "id": "essencia-e-existencia",
            "title": "A Distinção Real entre Essência e Existência",
            "stephanus": "Cap. IV–V",
            "summary": "Como o que algo é se distingue do fato efetivo de que existe.",
            "pairs": [{
                "stephanus": "Cap. IV",
                "speaker": "Tomás de Aquino",
                "original": grab(aq, "parte-3-ser", "Quicquid enim non est de intellectu", "intelligi potest."),
                "pt": "Tudo aquilo que não pertence à inteligibilidade da essência ou quididade advém de fora e forma composição com a essência, porque nenhuma essência pode ser compreendida sem aquilo que constitui suas partes.",
                "note": "Nessa tese central do tomismo, os seres finitos compõem-se de essência ([[ato-e-potencia-tomista|potência]]) e ato de existir (*esse*); só em Deus coincidem ([[analogia-do-ente|analogia do ente]]).",
            }],
        },
    ])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Gera as 4 edições bilíngues canônicas (Latim verbatim + PT-BR) de Lucrécio e Cícero.

Uso:
    python3 -B scripts/build_bilingual_roman_classics.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
OUT = ROOT / "data" / "bilingual"


def load_src(slug):
    return json.loads((SRC / f"{slug}.json").read_text(encoding="utf-8"))


def grab(src, sec_id, needle, end_needle):
    sec = next(s for s in src["sections"] if s["id"] == sec_id)
    for p in sec["paragraphs"]:
        i = p.find(needle)
        if i == -1:
            continue
        j = p.find(end_needle, i + len(needle))
        assert j != -1, f"end_needle missing in {src['slug']}/{sec_id}: {end_needle!r}"
        return p[i : j + len(end_needle)].strip()
    raise AssertionError(f"needle missing in {src['slug']}/{sec_id}: {needle!r}")


def save_bi(slug, title_pt, url, source_label, sections):
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": "Edição Bilíngue Comentada — Latim + PT-BR",
        "originalLang": "la",
        "originalLangName": "Latim",
        "originalSourceUrl": url,
        "originalSourceLabel": source_label,
        "originalLicense": "CC BY-SA 4.0 · Perseus Digital Library",
        "translationMethod": "Tradução didática e comentada por IA (PT-BR) a partir do original em Latim.",
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:32s} | {len(sections)} seções")


def main():
    drn = load_src("sobre-a-natureza-das-coisas")
    save_bi(
        "sobre-a-natureza-das-coisas",
        "Sobre a Natureza das Coisas",
        "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0550/phi001/phi0550.phi001.perseus-lat1.xml",
        "Latim (Perseus · phi0550)",
        [
            {
                "id": "hino-a-venus",
                "title": "Hino a Vênus (Abertura)",
                "stephanus": "I, 1–5",
                "summary": "A invocação solene à força criadora da natureza no pórtico do poema.",
                "pairs": [{
                    "stephanus": "I, 1–5",
                    "speaker": "Lucrécio",
                    "original": grab(drn, "livro-1", "Aeneadum genetrix,", "lumina solis:"),
                    "pt": "Mãe dos descendentes de Eneias, deleite dos homens e dos deuses, nutriz Vênus, que sob os astros deslizantes do céu povoas o mar navegável e as terras férteis, pois por ti toda espécie de ser vivo é concebida e ergue-se para contemplar a luz do sol:",
                    "note": "Lucrécio abre seu tratado [[atomismo-epicurista|materialista]] com uma invocação luminosa à força geradora da própria natureza."
                }],
            },
            {
                "id": "desvio-clinamen",
                "title": "O Mínimo Desvio dos Átomos (Clinamen)",
                "stephanus": "II, 292–293",
                "summary": "Como uma mínima inclinação espontânea rompe o determinismo absoluto.",
                "pairs": [{
                    "stephanus": "II, 292–293",
                    "speaker": "Lucrécio",
                    "original": grab(drn, "livro-2", "id facit exiguum clinamen", "nec tempore certo."),
                    "pt": "isso é produzido por um pequeníssimo desvio dos átomos, em região do espaço não determinada e em tempo não determinado.",
                    "note": "O [[clinamen|clinamen]] abre espaço simultaneamente à formação de todos os mundos e à liberdade da vontade humana."
                }],
            },
            {
                "id": "morte-nada-para-nos",
                "title": "A Morte Não é Nada para Nós",
                "stephanus": "III, 830–831",
                "summary": "O núcleo terapêutico do Livro III contra o temor do além.",
                "pairs": [{
                    "stephanus": "III, 830–831",
                    "speaker": "Lucrécio",
                    "original": grab(drn, "livro-3", "Nil igitur mors est ad nos", "mortalis habetur."),
                    "pt": "Portanto, a morte não é nada para nós nem nos atinge minimamente, visto que a natureza da alma é mortal.",
                    "note": "Eco direto do [[tetrapharmakos|tetrapharmakos]] de Epicuro: dissipando o medo da morte, resta-nos viver o presente com [[voluptas-epicurista|serenidade]]."
                }],
            },
        ],
    )

    off = load_src("dos-deveres")
    save_bi(
        "dos-deveres",
        "Dos Deveres",
        "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0474/phi055/phi0474.phi055.perseus-lat2.xml",
        "Latim (Perseus · phi0474.phi055)",
        [
            {
                "id": "nao-nascemos-para-nos",
                "title": "Não Nascemos Apenas para Nós Mesmos",
                "stephanus": "Livro I, §22",
                "summary": "A vocação social e cívica da justiça romana.",
                "pairs": [{
                    "stephanus": "I, 22",
                    "speaker": "Cícero",
                    "original": grab(off, "livro-1", "non nobis solum nati sumus", "partem amici,"),
                    "pt": "não nascemos apenas para nós mesmos: de nosso nascimento, uma parte a pátria reivindica, outra os amigos,",
                    "note": "Essa divisa resume a ética da [[humanitas|humanitas]] romana e da justiça voltada ao bem comum."
                }],
            },
            {
                "id": "honesto-e-util",
                "title": "Quando o Honesto e o Útil Parecem Colidir",
                "stephanus": "Livro III, §7",
                "summary": "A apresentação do grande problema moral do terceiro livro.",
                "pairs": [{
                    "stephanus": "III, 7",
                    "speaker": "Cícero",
                    "original": grab(off, "livro-3", "si id, quod speciem haberet honesti,", "discerni oporteret,"),
                    "pt": "se aquilo que possui a aparência do honesto entrasse em conflito com o que parece útil, de que modo conviria discerni-los,",
                    "note": "Para Cícero, o conflito entre [[honestum-e-utile|honestum e utile]] é sempre apenas aparente: nada desonesto pode ser realmente útil."
                }],
            },
        ],
    )

    ami = load_src("sobre-a-amizade")
    save_bi(
        "sobre-a-amizade",
        "Sobre a Amizade",
        "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0474/phi052/phi0474.phi052.perseus-lat2.xml",
        "Latim (Perseus · phi0474.phi052)",
        [
            {
                "id": "dialogo-lelio",
                "title": "Memória do Diálogo sobre a Amizade",
                "stephanus": "§3",
                "summary": "Como Cícero compõe a conversa de Lélio após a morte de Cipião Africano.",
                "pairs": [{
                    "stephanus": "§3",
                    "speaker": "Cícero",
                    "original": grab(ami, "parte-1", "eius disputationis sententias", "arbitratu meo;"),
                    "pt": "Os pensamentos dessa discussão confiei à memória e os expus neste livro conforme meu próprio juízo;",
                    "note": "A [[amicitia-virtude|amizade]] ciceroniana une memória afetiva, retidão moral e diálogo vivo."
                }],
            },
        ],
    )

    sen = load_src("sobre-a-velhice")
    save_bi(
        "sobre-a-velhice",
        "Sobre a Velhice",
        "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0474/phi051/phi0474.phi051.perseus-lat2.xml",
        "Latim (Perseus · phi0474.phi051)",
        [
            {
                "id": "paradoxo-velhice",
                "title": "Todos Desejam Alcançá-la e Depois a Acusam",
                "stephanus": "§4",
                "summary": "A ironia de Catão diante da incoerência humana frente ao tempo.",
                "pairs": [{
                    "stephanus": "§4",
                    "speaker": "Catão",
                    "original": grab(sen, "parte-1", "senectus, quam ut adipiscantur", "atque perversitas."),
                    "pt": "a velhice, que todos desejam alcançar, mas que todos acusam depois de alcançá-la; tamanho é o desvario e a incoerência da tolice.",
                    "note": "Na ótica da [[humanitas|humanitas]], aceitar o ritmo natural da vida é condição da sabedoria serena."
                }],
            },
            {
                "id": "breve-resto-vida",
                "title": "Nem Ambicionar Demais nem Abandonar Sem Causa",
                "stephanus": "§72",
                "summary": "A medida justa com que o sábio acolhe os anos finais.",
                "pairs": [{
                    "stephanus": "§72",
                    "speaker": "Catão",
                    "original": grab(sen, "parte-4", "breve vitae reliquum", "deserendum sit;"),
                    "pt": "o breve resto da vida não deve ser nem cobiçado avidamente pelos velhos nem abandonado sem motivo;",
                    "note": "A serenidade ciceroniana dialoga diretamente com a ética do tempo em Sêneca."
                }],
            },
        ],
    )


if __name__ == "__main__":
    main()

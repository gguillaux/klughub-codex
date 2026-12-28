#!/usr/bin/env python3
"""Re-segmenta as 4 obras monumentais ainda não traduzidas para navegação por
capítulos reais, melhor performance de leitura e checkpoint granular na tradução:
- leviata (Hobbes): Introdução + 47 capítulos reais + Revisão e Conclusão (49 seções)
- ensaio-entendimento-humano (Locke): separa o Livro III (que estava dentro de livro-4!)
  e organiza os Livros I–IV em 16 seções equilibradas
- tratado-natureza-humana (Hume): Introdução + 10 Partes reais (Livros I–III) + Apêndice (12 seções)
- dialogo-dois-sistemas (Galileu): Dedicatória, Leitor + 4 Jornadas subdivididas (11 seções)

Idempotente: só re-segmenta se a obra ainda estiver no formato original de poucas seções.
Atualiza data/catalog.json com structureLabel e wordCountEn exatos.

Uso:
    python3 -B scripts/resegment_giant_sources.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
CATALOG_PATH = ROOT / "data" / "catalog.json"

LEVIATA_TITLES_PT: dict[int, tuple[str, str]] = {
    1: ("Do Sentido", "Of Sense"),
    2: ("Da Imaginação", "Of Imagination"),
    3: ("Da Consequência ou Encadeamento das Imaginações", "Of the Consequence or Trayne of Imaginations"),
    4: ("Da Linguagem", "Of Speech"),
    5: ("Da Razão e da Ciência", "Of Reason, and Science"),
    6: ("Dos Princípios Interiores dos Movimentos Voluntários", "Of the Interiour Beginnings of Voluntary Motions"),
    7: ("Dos Fins ou Resoluções do Discurso", "Of the Ends or Resolutions of Discourse"),
    8: ("Das Virtudes Intelectuais e seus Defeitos Contrários", "Of the Vertues Commonly Called Intellectual"),
    9: ("Dos Diversos Assuntos do Conhecimento", "Of the Severall Subjects of Knowledge"),
    10: ("Do Poder, Valor, Dignidade, Honra e Merecimento", "Of Power, Worth, Dignity, Honour and Worthiness"),
    11: ("Da Diferença dos Costumes", "Of the Difference of Manners"),
    12: ("Da Religião", "Of Religion"),
    13: ("Da Condição Natural da Humanidade", "Of the Naturall Condition of Mankind"),
    14: ("Da Primeira e Segunda Leis Naturais e dos Contratos", "Of the First and Second Naturall Lawes, and of Contracts"),
    15: ("De Outras Leis da Natureza", "Of Other Lawes of Nature"),
    16: ("De Pessoas, Autores e Coisas Personificadas", "Of Persons, Authors, and Things Personated"),
    17: ("Das Causas, Geração e Definição de um Estado", "Of the Causes, Generation, and Definition of a Common-Wealth"),
    18: ("Dos Direitos dos Soberanos por Instituição", "Of the Rights of Soveraignes by Institution"),
    19: ("Das Diversas Espécies de Estado e da Sucessão Soberana", "Of the Severall Kinds of Common-Wealth by Institution"),
    20: ("Do Domínio Paternal e Despótico", "Of Dominion Paternall and Despoticall"),
    21: ("Da Liberdade dos Súditos", "Of the Liberty of Subjects"),
    22: ("Dos Sistemas Súditos, Políticos e Privados", "Of Systemes Subject, Politicall, and Private"),
    23: ("Dos Ministros Públicos do Poder Soberano", "Of the Publique Ministers of Soveraign Power"),
    24: ("Da Nutrição e Procriação de um Estado", "Of the Nutrition, and Procreation of a Common-Wealth"),
    25: ("Do Conselho", "Of Counsell"),
    26: ("Das Leis Civis", "Of Civill Lawes"),
    27: ("Dos Crimes, Escusas e Atenuações", "Of Crimes, Excuses, and Extenuations"),
    28: ("Dos Castigos e Recompensas", "Of Punishments, and Rewards"),
    29: ("Do que Enfraquece ou Dissolve um Estado", "Of Those Things That Weaken a Common-Wealth"),
    30: ("Do Ofício do Representante Soberano", "Of the Office of the Soveraign Representative"),
    31: ("Do Reino de Deus pela Natureza", "Of the Kingdome of God by Nature"),
    32: ("Dos Princípios da Política Cristã", "Of the Principles of Christian Politiques"),
    33: ("Dos Livros da Sagrada Escritura", "Of the Books of Holy Scripture"),
    34: ("Da Significação de Espírito, Anjo e Inspiração", "Of the Signification of Spirit, Angel, and Inspiration"),
    35: ("Da Significação de Reino de Deus, Santo e Sacramento", "Of Kingdome of God, of Holy, Sacred, and Sacrament"),
    36: ("Da Palavra de Deus e dos Profetas", "Of the Word of God, and of Prophets"),
    37: ("Dos Milagres e do Seu Uso", "Of Miracles, and Their Use"),
    38: ("Vida Eterna, Inferno, Salvação e Redenção", "Of Eternall Life, Hell, Salvation, and Redemption"),
    39: ("Da Significação da Palavra Igreja", "Of the Signification of the Word Church"),
    40: ("Dos Direitos do Reino de Deus em Abraão, Moisés e Israel", "Of the Rights of the Kingdome of God"),
    41: ("Do Ofício do Nosso Bendito Salvador", "Of the Office of Our Blessed Saviour"),
    42: ("Do Poder Eclesiástico", "Of Power Ecclesiasticall"),
    43: ("Do que É Necessário para Entrar no Reino dos Céus", "Of Reception into the Kingdome of Heaven"),
    44: ("Das Trevas Espirituais pela Má Interpretação da Escritura", "Of Spirituall Darknesse from Misinterpretation"),
    45: ("Da Demonologia e Relíquias dos Gentios", "Of Daemonology, and Other Reliques"),
    46: ("Das Trevas Vindas da Vã Filosofia", "Of Darknesse from Vain Philosophy"),
    47: ("Do Benefício Proveniente Dessas Trevas", "Of the Benefit from Such Darknesse"),
}

ROMAN_MAP = {
    "I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10,
    "XI": 11, "XII": 12, "XIII": 13, "XIV": 14, "XV": 15, "XVI": 16, "XVII": 17, "XVIII": 18, "XIX": 19, "XX": 20,
    "XXI": 21, "XXII": 22, "XXIII": 23, "XXIV": 24, "XXV": 25, "XXVI": 26, "XXVII": 27, "XXVIII": 28, "XXIX": 29, "XXX": 30,
    "XXXI": 31, "XXXII": 32, "XXXIII": 33, "XXXIV": 34, "XXXV": 35, "XXXVI": 36, "XXXVII": 37, "XXXVIII": 38, "XXXIX": 39, "XL": 40,
    "XLI": 41, "XLII": 42, "XLIII": 43, "XLIV": 44, "XLV": 45, "XLVI": 46, "XLVII": 47,
}


def save_source(doc: dict) -> None:
    wc = sum(len(p.split()) for s in doc["sections"] for p in s["paragraphs"])
    doc["wordCount"] = wc
    doc["sectionCount"] = len(doc["sections"])
    path = SOURCES_DIR / f"{doc['slug']}.json"
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in doc["sections"])
    print(f"✓ {doc['slug']:30} | {len(doc['sections']):2} seções | {total_p:4}p | {wc:7}w")


def resegment_leviata() -> tuple[int, str] | None:
    doc = json.loads((SOURCES_DIR / "leviata.json").read_text(encoding="utf-8"))
    if len(doc["sections"]) >= 45:
        print("• leviata já segmentado.")
        return None
    old_words = sum(len(p.split()) for s in doc["sections"] for p in s["paragraphs"])
    new_sections = [doc["sections"][0]]  # introducao

    for sec in doc["sections"][1:5]:
        paras = sec["paragraphs"]
        starts: list[tuple[int, int]] = []
        for i, p in enumerate(paras):
            m = re.match(r"^CHAPTER\s+([IVXLC]+)\b", p.strip(), re.I)
            if m and len(p) < 160:
                num = ROMAN_MAP.get(m.group(1).upper())
                if num:
                    starts.append((i, num))
        assert starts, f"Nenhum capítulo encontrado em {sec['id']}"
        prefix = paras[: starts[0][0]]
        for idx, (s_i, ch_num) in enumerate(starts):
            e_i = starts[idx + 1][0] if idx + 1 < len(starts) else len(paras)
            chunk = list(paras[s_i:e_i])
            if idx == 0 and prefix:
                chunk = prefix + chunk
            title_pt, title_en = LEVIATA_TITLES_PT[ch_num]
            new_sections.append({
                "id": f"cap-{ch_num}",
                "title": f"Capítulo {ch_num} — {title_pt}",
                "subtitle": f"Chapter {ch_num} · {title_en}",
                "paragraphs": chunk,
            })

    new_sections.append(doc["sections"][5])  # review-and-conclusion
    new_words = sum(len(p.split()) for s in new_sections for p in s["paragraphs"])
    assert new_words == old_words, f"Divergência de palavras em leviata: {new_words} vs {old_words}"
    doc["sections"] = new_sections
    save_source(doc)
    return doc["wordCount"], "Introdução + 47 Capítulos + Conclusão"


def slice_by_indices(paras: list[str], markers: list[tuple[int, str, str, str]]) -> list[dict]:
    """markers: [(start_idx, id, title_pt, subtitle_en), ...]"""
    out = []
    for i, (si, sid, title, sub) in enumerate(markers):
        ei = markers[i + 1][0] if i + 1 < len(markers) else len(paras)
        chunk = paras[si:ei]
        assert chunk, f"Seção vazia {sid}"
        out.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": chunk})
    return out


def resegment_locke() -> tuple[int, str] | None:
    doc = json.loads((SOURCES_DIR / "ensaio-entendimento-humano.json").read_text(encoding="utf-8"))
    if len(doc["sections"]) >= 12:
        print("• ensaio-entendimento-humano já segmentado.")
        return None
    old_words = sum(len(p.split()) for s in doc["sections"] for p in s["paragraphs"])
    l1 = doc["sections"][0]["paragraphs"]
    l2 = doc["sections"][1]["paragraphs"]
    l3_toc = doc["sections"][2]["paragraphs"]  # apenas 2 linhas de sumário
    l4_raw = doc["sections"][3]["paragraphs"]

    # Separa l4_raw: [0..1] é cabeçalho Book IV; [2..561] é na verdade o LIVRO III (Of Words); [562..] é LIVRO IV!
    assert l4_raw[2].strip().startswith("BOOK III"), f"Esperado BOOK III em l4[2], achado: {l4_raw[2]!r}"
    assert l4_raw[562].strip().startswith("CHAPTER I."), f"Esperado BOOK IV CHAPTER I em l4[562], achado: {l4_raw[562]!r}"

    l3_body = l3_toc + l4_raw[2:562]
    l4_body = l4_raw[0:2] + l4_raw[562:]

    new_sections: list[dict] = []
    # Livro I (237p)
    new_sections.append({
        "id": "livro-1",
        "title": "Livro I — Contra as Ideias Inatas",
        "subtitle": "Book I · Neither Principles nor Ideas Are Innate (Caps. I–IV)",
        "paragraphs": l1,
    })
    # Livro II (1318p -> 8 blocos nos limites exatos dos capítulos)
    new_sections.extend(slice_by_indices(l2, [
        (0, "livro-2-caps-1-8", "Livro II, Caps. I–VIII — Origem das Ideias e Qualidades", "Book II, Ch. I–VIII · Simple Ideas & Primary/Secondary Qualities"),
        (196, "livro-2-caps-9-12", "Livro II, Caps. IX–XII — Percepção, Retenção e Ideias Complexas", "Book II, Ch. IX–XII · Perception, Retention & Complex Ideas"),
        (318, "livro-2-caps-13-16", "Livro II, Caps. XIII–XVI — Espaço, Duração e Número", "Book II, Ch. XIII–XVI · Space, Duration & Number"),
        (519, "livro-2-caps-17-20", "Livro II, Caps. XVII–XX — Infinito, Pensamento, Prazer e Dor", "Book II, Ch. XVII–XX · Infinity, Thinking, Pleasure & Pain"),
        (639, "livro-2-cap-21", "Livro II, Cap. XXI — Da Potência e da Liberdade", "Book II, Ch. XXI · Of Power"),
        (823, "livro-2-caps-22-26", "Livro II, Caps. XXII–XXVI — Substância, Relação e Causa", "Book II, Ch. XXII–XXVI · Mixed Modes, Substances & Cause"),
        (993, "livro-2-caps-27-28", "Livro II, Caps. XXVII–XXVIII — Identidade Pessoal e Relações Morais", "Book II, Ch. XXVII–XXVIII · Identity, Diversity & Moral Relations"),
        (1128, "livro-2-caps-29-33", "Livro II, Caps. XXIX–XXXIII — Ideias Claras, Verdade e Associação", "Book II, Ch. XXIX–XXXIII · Clarity, Adequacy & Association of Ideas"),
    ]))
    # Livro III — Das Palavras (resgatado de dentro de livro-4!)
    # Offset +2 por causa de l3_toc[0..1]
    new_sections.extend(slice_by_indices(l3_body, [
        (0, "livro-3-caps-1-5", "Livro III, Caps. I–V — Da Linguagem e dos Termos Gerais", "Book III, Ch. I–V · Of Words, General Terms & Simple Ideas"),
        (179, "livro-3-cap-6", "Livro III, Cap. VI — Dos Nomes das Substâncias", "Book III, Ch. VI · Of the Names of Substances"),
        (310, "livro-3-caps-7-11", "Livro III, Caps. VII–XI — Imperfeições, Abusos e Remédios das Palavras", "Book III, Ch. VII–XI · Imperfection, Abuse & Remedies of Words"),
    ]))
    # Livro IV — Do Conhecimento e da Probabilidade
    # Offset: l4_raw[0:2] tem 2 itens, depois l4_raw[562..] mapeia para idx - 560
    new_sections.extend(slice_by_indices(l4_body, [
        (0, "livro-4-caps-1-4", "Livro IV, Caps. I–IV — Graus e Realidade do Conhecimento", "Book IV, Ch. I–IV · Degrees, Extent & Reality of Knowledge"),
        (214, "livro-4-caps-5-10", "Livro IV, Caps. V–X — Verdade, Máximas e Existência de Deus", "Book IV, Ch. V–X · Truth, Maxims & Existence of God"),
        (442, "livro-4-caps-11-16", "Livro IV, Caps. XI–XVI — Existência Exterior, Julgamento e Probabilidade", "Book IV, Ch. XI–XVI · Judgment, Probability & Degrees of Assent"),
        (596, "livro-4-caps-17-21", "Livro IV, Caps. XVII–XXI — Razão, Fé e Divisão das Ciências", "Book IV, Ch. XVII–XXI · Reason, Faith & Division of the Sciences"),
    ]))

    new_words = sum(len(p.split()) for s in new_sections for p in s["paragraphs"])
    assert new_words == old_words, f"Divergência de palavras em Locke: {new_words} vs {old_words}"
    doc["sections"] = new_sections
    save_source(doc)
    return doc["wordCount"], "4 Livros (15 Seções)"


def resegment_hume_treatise() -> tuple[int, str] | None:
    doc = json.loads((SOURCES_DIR / "tratado-natureza-humana.json").read_text(encoding="utf-8"))
    if len(doc["sections"]) >= 10:
        print("• tratado-natureza-humana já segmentado.")
        return None
    old_words = sum(len(p.split()) for s in doc["sections"] for p in s["paragraphs"])
    intro = doc["sections"][0]
    b1 = doc["sections"][1]["paragraphs"]
    b2 = doc["sections"][2]["paragraphs"]
    b3 = doc["sections"][3]["paragraphs"]
    app = doc["sections"][4]

    new_sections = [intro]
    new_sections.extend(slice_by_indices(b1, [
        (0, "livro-1-parte-1", "Livro I, Parte I — Das Ideias, Sua Origem e Composição", "Book I, Part I · Of Ideas, Their Origin & Abstraction"),
        (73, "livro-1-parte-2", "Livro I, Parte II — Das Ideias de Espaço e Tempo", "Book I, Part II · Of the Ideas of Space and Time"),
        (200, "livro-1-parte-3", "Livro I, Parte III — Do Conhecimento e da Probabilidade", "Book I, Part III · Of Knowledge and Probability (Causality)"),
        (501, "livro-1-parte-4", "Livro I, Parte IV — Do Ceticismo e da Identidade Pessoal", "Book I, Part IV · Of the Sceptical and Other Systems"),
    ]))
    new_sections.extend(slice_by_indices(b2, [
        (0, "livro-2-parte-1", "Livro II, Parte I — Do Orgulho e da Humildade", "Book II, Part I · Of Pride and Humility"),
        (141, "livro-2-parte-2", "Livro II, Parte II — Do Amor e do Ódio", "Book II, Part II · Of Love and Hatred"),
        (325, "livro-2-parte-3", "Livro II, Parte III — Da Vontade e das Paixões Diretas", "Book II, Part III · Of the Will and Direct Passions"),
    ]))
    new_sections.extend(slice_by_indices(b3, [
        (0, "livro-3-parte-1", "Livro III, Parte I — Da Virtude e do Vício em Geral", "Book III, Part I · Of Virtue and Vice in General"),
        (62, "livro-3-parte-2", "Livro III, Parte II — Da Justiça e da Injustiça", "Book III, Part II · Of Justice and Injustice"),
        (295, "livro-3-parte-3", "Livro III, Parte III — Das Outras Virtudes e Vícios", "Book III, Part III · Of the Other Virtues and Vices"),
    ]))
    new_sections.append(app)

    new_words = sum(len(p.split()) for s in new_sections for p in s["paragraphs"])
    assert new_words == old_words, f"Divergência de palavras em Hume: {new_words} vs {old_words}"
    doc["sections"] = new_sections
    save_source(doc)
    return doc["wordCount"], "Introdução + 3 Livros (10 Partes) + Apêndice"


def split_even(paras: list[str], parts: int, base_id: str, base_title: str, base_sub: str) -> list[dict]:
    n = len(paras)
    step = (n + parts - 1) // parts
    out = []
    for k in range(parts):
        chunk = paras[k * step : min(n, (k + 1) * step)]
        if not chunk:
            continue
        out.append({
            "id": f"{base_id}-p{k+1}",
            "title": f"{base_title} (Parte {k+1}/{parts})",
            "subtitle": f"{base_sub} · Parte {k+1}",
            "paragraphs": chunk,
        })
    return out


def resegment_galileo_dialogue() -> tuple[int, str] | None:
    doc = json.loads((SOURCES_DIR / "dialogo-dois-sistemas.json").read_text(encoding="utf-8"))
    if len(doc["sections"]) >= 10:
        print("• dialogo-dois-sistemas já segmentado.")
        return None
    old_words = sum(len(p.split()) for s in doc["sections"] for p in s["paragraphs"])
    new_sections = [doc["sections"][0], doc["sections"][1]]  # dedica, leitor
    g1, g2, g3, g4 = doc["sections"][2:6]
    new_sections.extend(split_even(g1["paragraphs"], 2, "giornata-1", "Jornada I — Física Celeste e Terrestre", "Giornata prima"))
    new_sections.extend(split_even(g2["paragraphs"], 4, "giornata-2", "Jornada II — Movimento Diurno e o Navio", "Giornata seconda"))
    new_sections.extend(split_even(g3["paragraphs"], 2, "giornata-3", "Jornada III — Movimento Anual da Terra", "Giornata terza"))
    new_sections.append(g4)  # Jornada IV (121p)

    new_words = sum(len(p.split()) for s in new_sections for p in s["paragraphs"])
    assert new_words == old_words, f"Divergência de palavras em Galileu: {new_words} vs {old_words}"
    doc["sections"] = new_sections
    save_source(doc)
    return doc["wordCount"], "Prefácio + 4 Jornadas (11 Seções)"


def main() -> None:
    updates = {}
    for slug, fn in [
        ("leviata", resegment_leviata),
        ("ensaio-entendimento-humano", resegment_locke),
        ("tratado-natureza-humana", resegment_hume_treatise),
        ("dialogo-dois-sistemas", resegment_galileo_dialogue),
    ]:
        res = fn()
        if res is not None:
            updates[slug] = res

    if updates:
        cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for w in cat["works"]:
            if w["slug"] in updates:
                wc, label = updates[w["slug"]]
                w["wordCountEn"] = wc
                w["structureLabel"] = label
        CATALOG_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("✓ data/catalog.json atualizado para:", list(updates.keys()))


if __name__ == "__main__":
    main()

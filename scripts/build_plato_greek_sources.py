#!/usr/bin/env python3
"""Reconstrói os 4 arquivos de Texto Integral de Platão em data/sources/<slug>.json
diretamente em Grego Antigo politônico (John Burnet / Oxford Classical Texts)
a partir dos XMLs TEI da Perseus Digital Library já presentes em .cache/perseus/.

Não altera data/bilingual/*.json nem data/translations/*.json.
Uso:
    python3 -B scripts/build_plato_greek_sources.py
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "perseus"
OUT_DIR = ROOT / "data" / "sources"
CATALOG_PATH = ROOT / "data" / "catalog.json"

NS_URI = "http://www.tei-c.org/ns/1.0"
NS = {"t": NS_URI}


def local_tag(elem: ET.Element) -> str:
    return elem.tag.split("}")[-1]


def clean_greek(text: str) -> str:
    s = re.sub(r"\s+", " ", text).strip()
    s = re.sub(r"\s+([,.;:·])", r"\1", s)
    s = re.sub(r"\[\s+", "[", s)
    s = re.sub(r"\s+\]", "]", s)
    return s


def extract_section_paragraphs(divs: list[ET.Element], min_words: int = 45, max_words: int = 230) -> list[str]:
    """Extrai parágrafos legíveis em grego antigo preservando marcadores Stephanus [17a]
    e rótulos de interlocutor (<label>), mesclando fragmentos muito curtos."""
    raw_chunks: list[str] = []
    cur_parts: list[str] = []
    cur_marker: str | None = None

    def flush_chunk() -> None:
        nonlocal cur_parts, cur_marker
        text = clean_greek(" ".join(cur_parts))
        if text:
            if cur_marker:
                raw_chunks.append(f"[{cur_marker}] {text}")
            else:
                raw_chunks.append(text)
        cur_parts = []
        cur_marker = None

    def walk(elem: ET.Element) -> None:
        nonlocal cur_marker
        tag = local_tag(elem)
        if tag in ("note", "head", "bibl"):
            return
        if tag == "milestone":
            unit = elem.attrib.get("unit")
            n = elem.attrib.get("n", "").strip()
            if unit == "section" and n:
                if cur_parts:
                    flush_chunk()
                cur_marker = n
            return
        if tag == "label":
            lbl = clean_greek("".join(elem.itertext()))
            if lbl:
                cur_parts.append(lbl)
            return
        if tag == "said":
            if cur_parts:
                flush_chunk()
            if elem.text:
                cur_parts.append(elem.text)
            for child in elem:
                walk(child)
                if child.tail:
                    cur_parts.append(child.tail)
            if cur_parts:
                flush_chunk()
            return

        if elem.text:
            cur_parts.append(elem.text)
        for child in elem:
            walk(child)
            if child.tail:
                cur_parts.append(child.tail)

    for d in divs:
        walk(d)
    if cur_parts:
        flush_chunk()

    # Normaliza espaços e descarta artefatos vazios
    chunks = [c for c in (clean_greek(x) for x in raw_chunks) if c and not re.fullmatch(r"\[\d+[a-e]?\]", c)]

    # Agrupa fragmentos curtos em parágrafos equilibrados (~45–230 palavras)
    merged: list[str] = []
    for c in chunks:
        wc = len(c.split())
        if not merged:
            merged.append(c)
            continue
        prev_wc = len(merged[-1].split())
        # Se o chunk é fala curta de diálogo ou o parágrafo anterior é curto, junta até ~max_words
        if (prev_wc < min_words or wc < 28) and (prev_wc + wc <= max_words):
            merged[-1] = f"{merged[-1]} {c}"
        else:
            merged.append(c)

    return merged


def split_greek_long(text: str, max_words: int = 220) -> list[str]:
    words = text.split()
    if len(words) <= max_words:
        return [text] if text else []
    sents = re.split(r"(?<=[.;·?!])\s+", text)
    out: list[str] = []
    buf: list[str] = []
    buf_wc = 0
    for s in sents:
        s = s.strip()
        if not s:
            continue
        swc = len(s.split())
        if buf and buf_wc + swc > max_words:
            out.append(" ".join(buf))
            buf = [s]
            buf_wc = swc
        else:
            buf.append(s)
            buf_wc += swc
    if buf:
        out.append(" ".join(buf))
    return out


def extract_section_paragraphs_v2(
    divs: list[ET.Element], min_words: int = 50, max_words: int = 220
) -> list[str]:
    """Extrator editorial v2 para Platão:
    - NUNCA quebra parágrafo em <milestone unit='section'> (mantém [17c] INLINE na frase!)
    - Quebra apenas em trocas de interlocutor (<said>) e blocos <p>
    - Preserva <label> ou atributo who='#Nome' na troca de falante
    - Divide monólogos longos apenas em fins de sentença grega (., ;, ·)
    """
    raw_turns: list[str] = []
    cur_parts: list[str] = []
    last_who: str | None = None

    def flush_turn() -> None:
        nonlocal cur_parts
        text = clean_greek(" ".join(cur_parts))
        cur_parts = []
        if text and not re.fullmatch(r"\[\d+[a-e]?\]", text):
            raw_turns.append(text)

    def walk(elem: ET.Element, inside_said: bool = False) -> None:
        nonlocal last_who
        tag = local_tag(elem)
        if tag in ("note", "head", "bibl"):
            return
        if tag == "milestone":
            if elem.attrib.get("unit") == "section":
                n = elem.attrib.get("n", "").strip()
                if n:
                    cur_parts.append(f"[{n}]")
            return
        if tag == "label":
            lbl = clean_greek("".join(elem.itertext()))
            if lbl:
                cur_parts.append(lbl)
            return
        if tag == "said":
            flush_turn()
            who_raw = (elem.attrib.get("who") or "").lstrip("#").strip()
            has_child_label = any(local_tag(c) == "label" for c in elem.iter())
            if who_raw and not has_child_label and who_raw != last_who:
                # Só adiciona rótulo se for um nome grego simples (ex.: Σωκράτης)
                cur_parts.append(f"{who_raw}:")
            if who_raw:
                last_who = who_raw
            if elem.text:
                cur_parts.append(elem.text)
            for child in elem:
                walk(child, True)
                if child.tail:
                    cur_parts.append(child.tail)
            flush_turn()
            return
        if tag == "p" and not inside_said:
            flush_turn()
            if elem.text:
                cur_parts.append(elem.text)
            for child in elem:
                walk(child, False)
                if child.tail:
                    cur_parts.append(child.tail)
            flush_turn()
            return

        if elem.text:
            cur_parts.append(elem.text)
        for child in elem:
            walk(child, inside_said)
            if child.tail:
                cur_parts.append(child.tail)

    for d in divs:
        walk(d, False)
    flush_turn()

    # Primeiro divide monólogos muito longos apenas em fins de sentença
    turns: list[str] = []
    for t in raw_turns:
        turns.extend(split_greek_long(t, max_words=max_words))

    # Mescla apenas trocas muito curtas (<35 palavras) sem quebrar parágrafos completos
    merged: list[str] = []
    for t in turns:
        wc = len(t.split())
        if not merged:
            merged.append(t)
            continue
        prev_wc = len(merged[-1].split())
        if (prev_wc < min_words or wc < 35) and (prev_wc + wc <= min(max_words, 185)):
            merged[-1] = f"{merged[-1]} {t}"
        else:
            merged.append(t)

    # Limpa espaço duplo e garante marcadores inline limpos
    return [clean_greek(p) for p in merged if p.strip()]


def parse_stephanus_grouped_v2(
    xml_path: Path, groups: list[tuple[str, str, str, int, int]]
) -> list[dict]:
    root = ET.parse(xml_path).getroot()
    body = root.find(".//t:body", NS)
    if body is None:
        raise ValueError(f"<body> ausente em {xml_path}")

    section_divs: dict[int, list[ET.Element]] = {}
    for d in body.findall(".//t:div", NS):
        if d.attrib.get("type") == "textpart" and d.attrib.get("subtype") == "section":
            n = d.attrib.get("n", "")
            if n.isdigit():
                section_divs.setdefault(int(n), []).append(d)

    sections: list[dict] = []
    for sid, title, subtitle, start_n, end_n in groups:
        divs: list[ET.Element] = []
        for n in sorted(section_divs):
            if start_n <= n <= end_n:
                divs.extend(section_divs[n])
        if not divs:
            raise ValueError(f"Nenhum div encontrado para {sid} ({start_n}..{end_n}) em {xml_path}")
        paras = extract_section_paragraphs_v2(divs)
        sections.append({"id": sid, "title": title, "subtitle": subtitle, "paragraphs": paras})
    return sections


def parse_republic_books_v2(xml_path: Path) -> list[dict]:
    root = ET.parse(xml_path).getroot()
    body = root.find(".//t:body", NS)
    if body is None:
        raise ValueError(f"<body> ausente em {xml_path}")

    roman = {
        1: "I", 2: "II", 3: "III", 4: "IV", 5: "V",
        6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X",
    }
    subtitles = {
        1: "O que é a justiça? Céfalo, Polemarco e Trasímaco (327a–354c)",
        2: "Anel de Giges e a fundação da cidade ideal (357a–383c)",
        3: "Educação dos guardiões, música e o mito dos metais (386a–417b)",
        4: "As quatro virtudes e a alma tripartite (419a–445e)",
        5: "Comunidade dos guardiões e o rei-filósofo (449a–480a)",
        6: "Natureza do filósofo, o Sol e a Linha Dividida (484a–511e)",
        7: "Alegoria da Caverna e o currículo dialético (514a–541b)",
        8: "As quatro constituições degeneradas (543a–569c)",
        9: "A alma tirânica e a felicidade do justo (571a–592b)",
        10: "Crítica à poesia mimética e o Mito de Er (595a–621d)",
    }

    sections: list[dict] = []
    for d in body.findall(".//t:div", NS):
        if d.attrib.get("type") == "textpart" and d.attrib.get("subtype") == "book":
            n_str = d.attrib.get("n", "")
            if not n_str.isdigit():
                continue
            n = int(n_str)
            paras = extract_section_paragraphs_v2([d], min_words=55, max_words=230)
            sections.append(
                {
                    "id": f"livro-{n}",
                    "title": f"Livro {roman.get(n, str(n))}",
                    "subtitle": subtitles.get(n, f"Livro {n} da República"),
                    "paragraphs": paras,
                }
            )
    if len(sections) != 10:
        raise ValueError(f"Esperados 10 livros em A República, encontrados {len(sections)}")
    return sections


def parse_stephanus_grouped(xml_path: Path, groups: list[tuple[str, str, str, int, int]]) -> list[dict]:
    root = ET.parse(xml_path).getroot()
    body = root.find(".//t:body", NS)
    if body is None:
        raise ValueError(f"<body> ausente em {xml_path}")

    section_divs: dict[int, list[ET.Element]] = {}
    for d in body.findall(".//t:div", NS):
        if d.attrib.get("type") == "textpart" and d.attrib.get("subtype") == "section":
            n = d.attrib.get("n", "")
            if n.isdigit():
                section_divs.setdefault(int(n), []).append(d)

    sections: list[dict] = []
    for sid, title, subtitle, start_n, end_n in groups:
        divs: list[ET.Element] = []
        for n in sorted(section_divs):
            if start_n <= n <= end_n:
                divs.extend(section_divs[n])
        if not divs:
            raise ValueError(f"Nenhum div encontrado para {sid} ({start_n}..{end_n}) em {xml_path}")
        paras = extract_section_paragraphs(divs)
        sections.append(
            {
                "id": sid,
                "title": title,
                "subtitle": subtitle,
                "paragraphs": paras,
            }
        )
    return sections


def parse_republic_books(xml_path: Path) -> list[dict]:
    root = ET.parse(xml_path).getroot()
    body = root.find(".//t:body", NS)
    if body is None:
        raise ValueError(f"<body> ausente em {xml_path}")

    roman = {
        1: "I", 2: "II", 3: "III", 4: "IV", 5: "V",
        6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X",
    }
    subtitles = {
        1: "O que é a justiça? Céfalo, Polemarco e Trasímaco (327a–354c)",
        2: "Anel de Giges e a fundação da cidade ideal (357a–383c)",
        3: "Educação dos guardiões, música e o mito dos metais (386a–417b)",
        4: "As quatro virtudes e a alma tripartite (419a–445e)",
        5: "Comunidade dos guardiões e o rei-filósofo (449a–480a)",
        6: "Natureza do filósofo, o Sol e a Linha Dividida (484a–511e)",
        7: "Alegoria da Caverna e o currículo dialético (514a–541b)",
        8: "As quatro constituições degeneradas (543a–569c)",
        9: "A alma tirânica e a felicidade do justo (571a–592b)",
        10: "Crítica à poesia mimética e o Mito de Er (595a–621d)",
    }

    sections: list[dict] = []
    for d in body.findall(".//t:div", NS):
        if d.attrib.get("type") == "textpart" and d.attrib.get("subtype") == "book":
            n_str = d.attrib.get("n", "")
            if not n_str.isdigit():
                continue
            n = int(n_str)
            paras = extract_section_paragraphs([d], min_words=55, max_words=240)
            sections.append(
                {
                    "id": f"livro-{n}",
                    "title": f"Livro {roman.get(n, str(n))}",
                    "subtitle": subtitles.get(n, f"Livro {n} da República"),
                    "paragraphs": paras,
                }
            )
    if len(sections) != 10:
        raise ValueError(f"Esperados 10 livros em A República, encontrados {len(sections)}")
    return sections


def main() -> None:
    specs = [
        {
            "slug": "apologia-de-socrates",
            "titlePt": "Apologia de Sócrates",
            "titleOriginal": "Ἀπολογία Σωκράτους (Apology)",
            "xml": "tlg0059.tlg002.perseus-grc2.xml",
            "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg002.perseus-grc2.html",
            "gutenbergId": 1656,
            "gutenbergUrl": "https://www.gutenberg.org/ebooks/1656",
            "groups": [
                ("discurso-1-exordio-acusacoes", "Discurso I (Parte 1) — Exórdio e Acusações Antigas", "17a–24b · Defesa inicial e o Oráculo de Delfos", 17, 23),
                ("discurso-1-meleto", "Discurso I (Parte 2) — Interrogatório de Meleto", "24a–28a · Elenchus contra as acusações formais", 24, 27),
                ("discurso-1-missao", "Discurso I (Parte 3) — A Missão Filosófica de Sócrates", "28a–35d · O tavão de Atenas e o daimonion", 28, 34),
                ("discurso-2-contraproposta", "Discurso II — Contraproposta após o Veredicto", "35a–38b · A vida não examinada não vale ser vivida", 35, 37),
                ("discurso-3-palavras-finais", "Discurso III — Palavras Finais aos Juízes", "38a–42a · Reflexão sobre a morte e a justiça", 38, 42),
            ],
        },
        {
            "slug": "o-banquete",
            "titlePt": "O Banquete",
            "titleOriginal": "Συμπόσιον (Symposium)",
            "xml": "tlg0059.tlg011.perseus-grc2.xml",
            "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg011.perseus-grc2.html",
            "gutenbergId": 1600,
            "gutenbergUrl": "https://www.gutenberg.org/ebooks/1600",
            "groups": [
                ("prologo", "Prólogo e Chegada ao Banquete", "172a–177e · Narrativa de Apolodoro e tema de Eros", 172, 177),
                ("discurso-fedro", "Discurso de Fedro", "178a–180b · Eros como o deus mais antigo", 178, 179),
                ("discurso-pausanias", "Discurso de Pausânias", "180a–185c · Eros celeste e Eros vulgar", 180, 184),
                ("discurso-eriximaco", "Discurso de Erixímaco", "185a–188e · Harmonia cósmica e medicina", 185, 188),
                ("discurso-aristofanes", "Discurso de Aristófanes — O Mito dos Andróginos", "189a–193e · A busca pela metade perdida", 189, 193),
                ("discurso-agatao", "Discurso de Agatão", "194a–197e · Elogio poético da beleza de Eros", 194, 197),
                ("socrates-diotima", "Sócrates e a Escada de Diotima", "198a–212c · Poros, Pênia e a Beleza em Si", 198, 211),
                ("alcibiades-epilogo", "Entrada de Alcibíades e Epílogo", "212a–223d · O sileno Sócrates e o amanhecer", 212, 223),
            ],
        },
        {
            "slug": "fedro",
            "titlePt": "Fedro",
            "titleOriginal": "Φαῖδρος (Phaedrus)",
            "xml": "tlg0059.tlg012.perseus-grc2.xml",
            "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg012.perseus-grc2.html",
            "gutenbergId": 1636,
            "gutenbergUrl": "https://www.gutenberg.org/ebooks/1636",
            "groups": [
                ("ilisso-e-lisias", "Encontro às Margens do Ilisso e Discurso de Lísias", "227a–234c · Cenário pastoral e crítica ao amante", 227, 234),
                ("primeiro-discurso-socrates", "Primeiro Discurso de Sócrates", "235a–241d · Desejo racional vs. paixão desmedida", 235, 241),
                ("palinodia-biga-alada", "A Palinódia — Loucura Divina e o Mito da Biga Alada", "242a–257b · Alma imortal, asas e reminiscência", 242, 256),
                ("retorica-e-dialetica", "Retórica, Verdade e Método Dialético", "257a–274b · Coleção, divisão e psicagogia", 257, 273),
                ("mito-theuth-epilogo", "O Mito de Theuth, a Escrita e a Oração Final", "274a–279c · Phármakon da escrita e prece a Pã", 274, 279),
            ],
        },
        {
            "slug": "a-republica",
            "titlePt": "A República",
            "titleOriginal": "Πολιτεία (Republic)",
            "xml": "tlg0059.tlg030.perseus-grc2.xml",
            "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg030.perseus-grc2.html",
            "gutenbergId": 1497,
            "gutenbergUrl": "https://www.gutenberg.org/ebooks/1497",
            "books": True,
        },
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    word_counts: dict[str, int] = {}

    for spec in specs:
        xml_path = CACHE_DIR / spec["xml"]
        if not xml_path.exists():
            raise FileNotFoundError(f"XML não encontrado em {xml_path}")
        if spec.get("books"):
            sections = parse_republic_books(xml_path)
        else:
            sections = parse_stephanus_grouped(xml_path, spec["groups"])

        wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
        total_p = sum(len(s["paragraphs"]) for s in sections)
        word_counts[spec["slug"]] = wc

        payload = {
            "slug": spec["slug"],
            "titlePt": spec["titlePt"],
            "titleOriginal": spec["titleOriginal"],
            "language": "grc",
            "translator": "John Burnet (Oxford Classical Texts)",
            "license": "Perseus Digital Library · CC BY-SA 4.0",
            "sourceUrl": spec["sourceUrl"],
            "greekSourceUrl": spec["sourceUrl"],
            "englishRefUrl": spec["gutenbergUrl"],
            "gutenbergId": spec["gutenbergId"],
            "wordCount": wc,
            "sectionCount": len(sections),
            "sections": sections,
        }
        out_path = OUT_DIR / f"{spec['slug']}.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"✓ {spec['slug']:22} | grc | {len(sections):2} seções | {total_p:4} parágrafos | {wc:6} palavras")

    # Sincroniza wordCountEn no catalog.json para estatísticas fiéis na Home
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for w in cat["works"]:
        if w["slug"] in word_counts:
            w["wordCountEn"] = word_counts[w["slug"]]
    CATALOG_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("✓ data/catalog.json sincronizado com as contagens em Grego Antigo.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Extrai o texto integral em grego politônico (domínio público) das Hipotiposes Pirrônicas
(Πυρρώνειοι ὑποτυπώσεις / Outlines of Pyrrhonism) de Sexto Empírico a partir do TEI XML
de OpenGreekAndLatin/First1KGreek (tlg0544.tlg001.1st1K-grc1.xml).

Saída: data/sources/hipotiposes-pirronicas.json (9 seções canônicas, Livros I–III).
"""

from __future__ import annotations

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "sextus"
XML_PATH = CACHE / "sextus_ph.xml"
OUT_PATH = ROOT / "data" / "sources" / "hipotiposes-pirronicas.json"
SRC_URL = "https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data/tlg0544/tlg001/tlg0544.tlg001.1st1K-grc1.xml"

NS = {"tei": "http://www.tei-c.org/ns/1.0"}
SKIP_TAGS = {"note", "pb", "bibl", "app", "rdg", "head", "gap", "del"}

SECTION_DEFS = [
    ("1", 1, 35, "livro-1-principios", "Livro I (1–35) — Natureza do Ceticismo, Epoché e Ataraxia", "PH I.1–35"),
    ("1", 36, 163, "livro-1-dez-tropos", "Livro I (36–163) — Os Dez Tropos de Enesidemo", "PH I.36–163"),
    ("1", 164, 241, "livro-1-agripa-e-escolas", "Livro I (164–241) — Os Cinco Tropos de Agripa e as Escolas", "PH I.164–241"),
    ("2", 1, 96, "livro-2-criterio-e-verdade", "Livro II (1–96) — O Critério de Verdade e a Verdade", "PH II.1–96"),
    ("2", 97, 204, "livro-2-signos-e-silogismo", "Livro II (97–204) — Signos, Demonstração e Silogismos", "PH II.97–204"),
    ("2", 205, 259, "livro-2-sofismas-e-definicoes", "Livro II (205–259) — Indução, Definições e Sofismas", "PH II.205–259"),
    ("3", 1, 118, "livro-3-causa-e-fisica", "Livro III (1–118) — Deus, Causa, Corpo e Movimento", "PH III.1–118"),
    ("3", 119, 167, "livro-3-tempo-e-mudanca", "Livro III (119–167) — Lugar, Tempo, Número e Devir", "PH III.119–167"),
    ("3", 168, 281, "livro-3-etica-e-vida", "Livro III (168–281) — Bem, Mal, Arte de Viver e Prudência Cética", "PH III.168–281"),
]


def ensure_xml() -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    if not XML_PATH.exists() or XML_PATH.stat().st_size < 10000:
        req = urllib.request.Request(SRC_URL, headers={"User-Agent": "Mozilla/5.0"})
        XML_PATH.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return XML_PATH


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_clean_text(elem: ET.Element) -> str:
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        if local_tag(node.tag) in SKIP_TAGS:
            return
        if node.text:
            parts.append(node.text)
        for child in node:
            walk(child)
            if child.tail:
                parts.append(child.tail)

    walk(elem)
    txt = "".join(parts)
    txt = txt.replace("\ufffd", "").replace("\xa0", " ")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def split_long(p: str, max_chars: int = 1800) -> list[str]:
    p = re.sub(r"\s+", " ", p).replace("\ufffd", "").strip()
    if len(p) <= max_chars:
        return [p] if p else []
    sents = re.split(r"(?<=[.;·!?])\s+", p)
    out: list[str] = []
    buf = ""
    for s in sents:
        if not s:
            continue
        if len(s) > max_chars:
            for pt in re.split(r"(?<=,)\s+", s):
                if not buf:
                    buf = pt
                elif len(buf) + 1 + len(pt) <= max_chars:
                    buf += " " + pt
                else:
                    out.append(buf)
                    buf = pt
            continue
        if not buf:
            buf = s
        elif len(buf) + 1 + len(s) <= max_chars:
            buf += " " + s
        else:
            out.append(buf)
            buf = s
    if buf:
        out.append(buf)
    return out


def main() -> None:
    xml_file = ensure_xml()
    root = ET.parse(xml_file).getroot()

    by_book: dict[str, list[tuple[int, str]]] = {"1": [], "2": [], "3": []}
    for book_el in root.findall(".//tei:div[@subtype='book']", NS):
        bn = book_el.attrib.get("n", "")
        if bn not in by_book:
            continue
        for sec_el in book_el.findall(".//tei:div[@subtype='section']", NS):
            sn = sec_el.attrib.get("n", "")
            if not sn.isdigit():
                continue
            txt = extract_clean_text(sec_el)
            if not txt:
                continue
            by_book[bn].append((int(sn), f"[{bn}.{sn}] {txt}"))

    sections = []
    for bn, lo, hi, sid, title, label in SECTION_DEFS:
        items = [t for n, t in by_book[bn] if lo <= n <= hi]
        # Group into readable paragraphs (~1-3 sections per paragraph, <= 1800c)
        paras: list[str] = []
        buf = ""
        for item in items:
            if len(item) > 1800:
                if buf:
                    paras.append(buf)
                    buf = ""
                paras.extend(split_long(item, max_chars=1800))
            elif not buf:
                buf = item
            elif len(buf) + 1 + len(item) <= 1350:
                buf += " " + item
            else:
                paras.append(buf)
                buf = item
        if buf:
            paras.append(buf)

        if not paras:
            raise RuntimeError(f"Seção vazia: {sid}")
        sections.append(
            {
                "id": sid,
                "title": title,
                "sectionLabel": label,
                "paragraphs": paras,
            }
        )

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    total_words = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    max_len = max(len(p) for s in sections for p in s["paragraphs"])
    all_text = "\n".join(p for s in sections for p in s["paragraphs"])
    for needle in ("[1.1]", "[1.8]", "[1.25]", "[1.164]", "[2.1]", "[3.1]"):
        assert needle in all_text, f"Seção essencial ausente: {needle}"
    assert "\ufffd" not in all_text, "Caractere inválido \\ufffd"

    data = {
        "slug": "hipotiposes-pirronicas",
        "titlePt": "Hipotiposes Pirrônicas",
        "titleOriginal": "Πυρρώνειοι ὑποτυπώσεις (Outlines of Pyrrhonism)",
        "author": "Sexto Empírico",
        "language": "grc",
        "translator": "Original em Grego Antigo (Mutschmann / First1KGreek)",
        "license": "Public Domain (OpenGreekAndLatin / First1KGreek · CC BY-SA 4.0)",
        "sourceUrl": SRC_URL,
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"🎉 Salvo {OUT_PATH.relative_to(ROOT)}: {len(sections)} seções, {total_paras} parágrafos, {total_words:,} palavras, max_p={max_len}c")
    for s in sections:
        wc = sum(len(p.split()) for p in s["paragraphs"])
        print(f"  • {s['id']:30s} | {len(s['paragraphs']):3d}p | {wc:5,}w")


if __name__ == "__main__":
    main()

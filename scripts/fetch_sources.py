#!/usr/bin/env python3
"""Baixa e estrutura textos em domínio público do Project Gutenberg para o Klughub Codex.

Uso:
    python3 scripts/fetch_sources.py
    python3 scripts/fetch_sources.py --only apologia-de-socrates fedro
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sources"

# Obras ativas (Platão — traduções em domínio público de Benjamin Jowett)
WORKS: dict[str, dict] = {
    "apologia-de-socrates": {
        "titlePt": "Apologia de Sócrates",
        "titleOriginal": "Ἀπολογία Σωκράτους (Apology)",
        "author": "Platão",
        "gutenbergId": 1656,
        "greekSourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg002.perseus-grc2.html",
        "greekAltUrl": "https://github.com/jtauber/plato-texts",
        "translator": "Benjamin Jowett",
        "startMarker": "APOLOGY",
        "startOccurrence": 2,
        "hasBooks": False,
        "sectionSize": 18,
    },
    "fedro": {
        "titlePt": "Fedro",
        "titleOriginal": "Φαῖδρος (Phaedrus)",
        "author": "Platão",
        "gutenbergId": 1636,
        "greekSourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg012.perseus-grc2.html",
        "greekAltUrl": "https://github.com/jtauber/plato-texts",
        "translator": "Benjamin Jowett",
        "startMarker": "PHAEDRUS",
        "startOccurrence": 2,
        "hasBooks": False,
        "sectionSize": 22,
    },
    "o-banquete": {
        "titlePt": "O Banquete",
        "titleOriginal": "Συμπόσιον (Symposium)",
        "author": "Platão",
        "gutenbergId": 1600,
        "greekSourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg011.perseus-grc2.html",
        "greekAltUrl": "https://github.com/jtauber/plato-texts",
        "translator": "Benjamin Jowett",
        "startMarker": "SYMPOSIUM",
        "startOccurrence": 2,
        "hasBooks": False,
        "sectionSize": 22,
    },
    "a-republica": {
        "titlePt": "A República",
        "titleOriginal": "Πολιτεία (The Republic)",
        "author": "Platão",
        "gutenbergId": 1497,
        "greekSourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg030.perseus-grc2.html",
        "greekAltUrl": "https://github.com/jtauber/plato-texts",
        "translator": "Benjamin Jowett",
        "startMarker": "THE REPUBLIC.",
        "startOccurrence": 2,
        "hasBooks": True,
        "sectionSize": 0,
    },
}

# Catálogo preparado para a próxima expansão do Klughub Codex (Friedrich Nietzsche):
# Descomente e ajuste startMarker/hasBooks ao ativar Nietzsche na wiki.
FUTURE_NIETZSCHE_WORKS: dict[str, dict] = {
    "assim-falou-zaratustra": {
        "titlePt": "Assim Falou Zaratustra",
        "titleOriginal": "Also sprach Zarathustra (Thus Spoke Zarathustra)",
        "author": "Friedrich Nietzsche",
        "gutenbergId": 1998,
        "translator": "Thomas Common",
    },
    "o-nascimento-da-tragedia": {
        "titlePt": "O Nascimento da Tragédia",
        "titleOriginal": "Die Geburt der Tragödie (The Birth of Tragedy)",
        "author": "Friedrich Nietzsche",
        "gutenbergId": 51356,
        "translator": "Wm. A. Haussmann",
    },
    "alem-do-bem-e-do-mal": {
        "titlePt": "Além do Bem e do Mal",
        "titleOriginal": "Jenseits von Gut und Böse (Beyond Good and Evil)",
        "author": "Friedrich Nietzsche",
        "gutenbergId": 4363,
        "translator": "Helen Zimmern",
    },
}

ROMAN_TO_LABEL = {
    "I": "Livro I",
    "II": "Livro II",
    "III": "Livro III",
    "IV": "Livro IV",
    "V": "Livro V",
    "VI": "Livro VI",
    "VII": "Livro VII",
    "VIII": "Livro VIII",
    "IX": "Livro IX",
    "X": "Livro X",
}

BOOK_DESCRIPTIONS = {
    "I": "Definições de justiça: Céfalo, Polemarco e Trasímaco",
    "II": "O Anel de Giges e a fundação da cidade justa",
    "III": "Educação dos guardiões, música, ginástica e o mito dos metais",
    "IV": "As quatro virtudes e a alma tripartite",
    "V": "Igualdade dos guardiões, família comum e o filósofo-rei",
    "VI": "A natureza do filósofo, o Sol e a Linha Dividida",
    "VII": "A Alegoria da Caverna e a dialética",
    "VIII": "A degeneração dos regimes políticos",
    "IX": "O tirano e as provas da superioridade da vida justa",
    "X": "Crítica à poesia mimética e o Mito de Er",
}


def download_gutenberg(gutenberg_id: int) -> str:
    url = f"https://www.gutenberg.org/cache/epub/{gutenberg_id}/pg{gutenberg_id}.txt"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "KlughubCodex/1.0 (educational philosophy wiki)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8-sig")


def extract_dialogue_body(raw_text: str, start_marker: str, start_occurrence: int) -> str:
    lines = raw_text.replace("\r\n", "\n").replace("\r", "\n").splitlines()

    start_idx = None
    seen = 0
    for i, line in enumerate(lines):
        if line.strip() == start_marker:
            seen += 1
            if seen == start_occurrence:
                start_idx = i + 1
                break

    if start_idx is None:
        raise ValueError(
            f"Marcador de início {start_marker!r} (ocorrência {start_occurrence}) não encontrado."
        )

    end_idx = len(lines)
    for i in range(start_idx, len(lines)):
        if "*** END OF THE PROJECT GUTENBERG EBOOK" in lines[i]:
            end_idx = i
            break

    return "\n".join(lines[start_idx:end_idx]).strip()


def normalize_paragraphs(block: str) -> list[str]:
    raw_paras = re.split(r"\n\s*\n+", block.strip())
    paragraphs: list[str] = []
    for para in raw_paras:
        cleaned = re.sub(r"\s+", " ", para).strip()
        if not cleaned:
            continue
        # Ignora linhas decorativas residuais
        if re.fullmatch(r"[-_*=]+", cleaned):
            continue
        paragraphs.append(cleaned)
    return paragraphs


def split_republic_books(body: str) -> list[dict]:
    book_pattern = re.compile(r"(?m)^\s*BOOK\s+(I|II|III|IV|V|VI|VII|VIII|IX|X)\.\s*$")
    matches = list(book_pattern.finditer(body))
    if len(matches) != 10:
        raise ValueError(f"Esperava 10 livros em A República, encontrei {len(matches)}.")

    sections: list[dict] = []
    preamble = body[: matches[0].start()].strip()
    if preamble:
        preamble_paras = normalize_paragraphs(preamble)
        if preamble_paras:
            sections.append(
                {
                    "id": "personagens",
                    "title": "Personagens e Cenário",
                    "subtitle": "Nota introdutória do diálogo",
                    "paragraphs": preamble_paras,
                }
            )

    for idx, match in enumerate(matches):
        roman = match.group(1)
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        paras = normalize_paragraphs(body[start:end])
        sections.append(
            {
                "id": f"livro-{idx + 1}",
                "title": ROMAN_TO_LABEL[roman],
                "subtitle": BOOK_DESCRIPTIONS.get(roman, ""),
                "paragraphs": paras,
            }
        )

    return sections


def split_into_sections(paragraphs: list[str], section_size: int) -> list[dict]:
    sections: list[dict] = []
    total = len(paragraphs)
    for start in range(0, total, section_size):
        chunk = paragraphs[start : start + section_size]
        part_num = (start // section_size) + 1
        end_p = start + len(chunk)
        sections.append(
            {
                "id": f"secao-{part_num}",
                "title": f"Seção {part_num}",
                "subtitle": f"Parágrafos {start + 1}–{end_p} de {total}",
                "paragraphs": chunk,
            }
        )
    return sections


def build_source_payload(slug: str, meta: dict) -> dict:
    raw = download_gutenberg(meta["gutenbergId"])
    body = extract_dialogue_body(raw, meta["startMarker"], meta["startOccurrence"])

    if meta["hasBooks"]:
        sections = split_republic_books(body)
    else:
        paragraphs = normalize_paragraphs(body)
        sections = split_into_sections(paragraphs, meta["sectionSize"])

    total_paragraphs = sum(len(s["paragraphs"]) for s in sections)
    word_count = sum(len(p.split()) for s in sections for p in s["paragraphs"])

    return {
        "slug": slug,
        "titlePt": meta["titlePt"],
        "titleOriginal": meta["titleOriginal"],
        "author": meta["author"],
        "language": "en",
        "translator": meta["translator"],
        "license": "Public Domain (Project Gutenberg)",
        "gutenbergId": meta["gutenbergId"],
        "gutenbergUrl": f"https://www.gutenberg.org/ebooks/{meta['gutenbergId']}",
        "gutenbergTextUrl": f"https://www.gutenberg.org/cache/epub/{meta['gutenbergId']}/pg{meta['gutenbergId']}.txt",
        "greekSourceUrl": meta["greekSourceUrl"],
        "greekAltUrl": meta["greekAltUrl"],
        "wordCount": word_count,
        "paragraphCount": total_paragraphs,
        "sectionCount": len(sections),
        "sections": sections,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Baixa textos de Platão do Project Gutenberg.")
    parser.add_argument(
        "--only",
        nargs="*",
        choices=list(WORKS.keys()),
        help="Slugs específicos para baixar (padrão: todos).",
    )
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = args.only if args.only else list(WORKS.keys())

    for slug in targets:
        print(f"→ Baixando {slug} (Gutenberg #{WORKS[slug]['gutenbergId']})...")
        payload = build_source_payload(slug, WORKS[slug])
        out_path = OUT_DIR / f"{slug}.json"
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(
            f"  ✓ {out_path.name}: {payload['sectionCount']} seções, "
            f"{payload['paragraphCount']} parágrafos, {payload['wordCount']:,} palavras"
        )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Baixa e estrutura as 6 obras de Friedrich Nietzsche no original em Alemão (Domínio Público).

Fontes:
- Project Gutenberg (#7206, #7207, #7205, #7204, #7202)
- Nietzsche Source / eKGWB (Zur Genealogie der Moral, 1887)

Uso:
    python3 -B scripts/fetch_nietzsche.py
"""

from __future__ import annotations

import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sources"
CACHE_DIR = ROOT / ".cache" / "nietzsche"

GUTENBERG_WORKS: dict[str, dict] = {
    "o-nascimento-da-tragedia": {
        "titlePt": "O Nascimento da Tragédia",
        "titleOriginal": "Die Geburt der Tragödie (1872)",
        "gutenbergId": 7206,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/51356",
        "sectionSize": 18,
    },
    "humano-demasiado-humano": {
        "titlePt": "Humano, Demasiado Humano",
        "titleOriginal": "Menschliches, Allzumenschliches (1878)",
        "gutenbergId": 7207,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/38145",
        "sectionSize": 25,
    },
    "assim-falou-zaratustra": {
        "titlePt": "Assim Falou Zaratustra",
        "titleOriginal": "Also sprach Zarathustra (1883–1885)",
        "gutenbergId": 7205,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/1998",
        "sectionSize": 32,
    },
    "alem-do-bem-e-do-mal": {
        "titlePt": "Além do Bem e do Mal",
        "titleOriginal": "Jenseits von Gut und Böse (1886)",
        "gutenbergId": 7204,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/4363",
        "sectionSize": 22,
    },
    "ecce-homo": {
        "titlePt": "Ecce Homo",
        "titleOriginal": "Ecce homo: Wie man wird, was man ist (1888)",
        "gutenbergId": 7202,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/52190",
        "sectionSize": 18,
    },
}


def download(url: str, cache_name: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / cache_name
    if not cached.exists():
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "KlughubCodex/1.0 (educational philosophy wiki)"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            cached.write_bytes(resp.read())
    return cached.read_bytes().decode("utf-8-sig", errors="replace")


def extract_gutenberg_body(raw: str) -> list[str]:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.splitlines()

    start_idx = 0
    for i, line in enumerate(lines):
        if "*** START OF THE PROJECT GUTENBERG EBOOK" in line:
            start_idx = i + 1
            break

    end_idx = len(lines)
    for i in range(start_idx, len(lines)):
        if "*** END OF THE PROJECT GUTENBERG EBOOK" in line_or(lines, i):
            end_idx = i
            break

    body = "\n".join(lines[start_idx:end_idx])
    raw_paras = re.split(r"\n\s*\n+", body)
    paragraphs: list[str] = []
    for p in raw_paras:
        cleaned = re.sub(r"\s+", " ", p).strip()
        if not cleaned:
            continue
        low = cleaned.lower()
        # Remove notas de origem do Projekt Gutenberg-DE
        if "this text has been derived from html files" in low:
            continue
        if "prepared by juergen@redestb.es" in low:
            continue
        if re.fullmatch(r"[-_*=]+", cleaned):
            continue
        if cleaned == "cover":
            continue
        paragraphs.append(cleaned)
    return paragraphs


def line_or(lines: list[str], i: int) -> str:
    return lines[i]


def chunk_sections(paragraphs: list[str], size: int, label_prefix: str = "Seção") -> list[dict]:
    sections: list[dict] = []
    total = len(paragraphs)
    for start in range(0, total, size):
        chunk = paragraphs[start : start + size]
        num = (start // size) + 1
        end_p = start + len(chunk)
        sections.append(
            {
                "id": f"secao-{num}",
                "title": f"{label_prefix} {num}",
                "subtitle": f"Parágrafos {start + 1}–{end_p} de {total}",
                "paragraphs": chunk,
            }
        )
    return sections


def build_gutenberg_work(slug: str, meta: dict) -> dict:
    gid = meta["gutenbergId"]
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    raw = download(url, f"pg{gid}.txt")
    paragraphs = extract_gutenberg_body(raw)
    sections = chunk_sections(paragraphs, meta["sectionSize"])
    word_count = sum(len(p.split()) for p in paragraphs)
    return {
        "slug": slug,
        "titlePt": meta["titlePt"],
        "titleOriginal": meta["titleOriginal"],
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão",
        "license": "Public Domain (Project Gutenberg / Projekt Gutenberg-DE)",
        "gutenbergId": gid,
        "gutenbergUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "sourceUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "englishRefUrl": meta["englishRefUrl"],
        "wordCount": word_count,
        "paragraphCount": len(paragraphs),
        "sectionCount": len(sections),
        "sections": sections,
    }


class SimpleBlockParser(HTMLParser):
    """Extrai headings e parágrafos limpos do HTML da Nietzsche Source (eKGWB/GM)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self._capture_tag: str | None = None
        self._skip_depth = 0
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in ("script", "style", "nav", "header", "footer"):
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return
        if tag in ("h1", "h2", "h3", "h4", "p", "div"):
            attr_dict = dict(attrs)
            cls = attr_dict.get("class", "")
            if tag == "div" and not any(k in cls for k in ("p", "text", "para")):
                return
            self._flush()
            self._capture_tag = tag
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "nav", "header", "footer") and self._skip_depth > 0:
            self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            return
        if tag == self._capture_tag:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0 or not self._capture_tag:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._capture_tag:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if text and "_#_eKGWB" not in text:
            self.blocks.append((self._capture_tag, text))
        self._capture_tag = None
        self._buf = []


def build_genealogy() -> dict:
    url = "http://www.nietzschesource.org/texts/eKGWB/GM"
    html = download(url, "eKGWB_GM.html")

    parser = SimpleBlockParser()
    parser.feed(html)

    # Localiza o início real de "Vorrede." e separa nas 4 partes canônicas
    markers = [
        ("vorrede", "Vorrede (Prólogo)", "Origem dos preconceitos morais e a pergunta pelos valores", lambda t: t == "Vorrede."),
        ("dissertacao-1", "Primeira Dissertação", "„Gut und Böse“, „Gut und Schlecht“", lambda t: "Erste Abhandlung" in t),
        ("dissertacao-2", "Segunda Dissertação", "„Schuld“, „Schlechtes Gewissen“ und Verwandtes", lambda t: "Zweite Abhandlung" in t),
        ("dissertacao-3", "Terceira Dissertação", "Was bedeuten asketische Ideale?", lambda t: "Dritte Abhandlung" in t),
    ]

    found: list[tuple[int, str, str, str]] = []
    for key, title, subtitle, pred in markers:
        idx = next((i for i, (tag, txt) in enumerate(parser.blocks) if tag in ("h1", "h2", "h3", "h4") and pred(txt)), None)
        if idx is not None:
            found.append((idx, key, title, subtitle))

    if len(found) != 4:
        # Fallback: usa parágrafos longos agrupados caso headings variem
        paras = [txt for tag, txt in parser.blocks if tag == "p" and len(txt) > 3]
        sections = chunk_sections(paras, 22, "Seção")
    else:
        found.sort(key=lambda x: x[0])
        sections = []
        for fi, (start_i, key, title, subtitle) in enumerate(found):
            end_i = found[fi + 1][0] if fi + 1 < len(found) else len(parser.blocks)
            paras: list[str] = []
            for tag, txt in parser.blocks[start_i + 1 : end_i]:
                if tag in ("h1", "h2", "h3", "h4") and re.fullmatch(r"\d+\.", txt):
                    paras.append(f"§{txt[:-1]}")
                elif tag == "p" and len(txt) > 1:
                    paras.append(txt)
            # Junta marcador §N com o primeiro parágrafo seguinte se curto
            merged: list[str] = []
            i = 0
            while i < len(paras):
                if re.fullmatch(r"§\d+", paras[i]) and i + 1 < len(paras):
                    merged.append(f"{paras[i]} — {paras[i + 1]}")
                    i += 2
                else:
                    merged.append(paras[i])
                    i += 1
            sections.append(
                {
                    "id": key,
                    "title": title,
                    "subtitle": subtitle,
                    "paragraphs": merged,
                }
            )

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    word_count = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "genealogia-da-moral",
        "titlePt": "Genealogia da Moral",
        "titleOriginal": "Zur Genealogie der Moral (1887)",
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão (eKGWB / Colli-Montinari)",
        "license": "Domínio Público (texto de 1887) · Edição digital Nietzsche Source (eKGWB)",
        "gutenbergId": None,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/52319",
        "sourceUrl": "https://www.nietzschesource.org/eKGWB/GM",
        "englishRefUrl": "https://www.gutenberg.org/ebooks/52319",
        "wordCount": word_count,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, meta in GUTENBERG_WORKS.items():
        print(f"→ Baixando {slug} (Gutenberg #{meta['gutenbergId']}, Alemão)...")
        payload = build_gutenberg_work(slug, meta)
        out = OUT_DIR / f"{slug}.json"
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  ✓ {out.name}: {payload['sectionCount']} seções, {payload['paragraphCount']} parágrafos, {payload['wordCount']:,} palavras")

    print("→ Baixando genealogia-da-moral (Nietzsche Source eKGWB/GM, Alemão)...")
    gm = build_genealogy()
    out_gm = OUT_DIR / "genealogia-da-moral.json"
    out_gm.write_text(json.dumps(gm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  ✓ {out_gm.name}: {gm['sectionCount']} seções, {gm['paragraphCount']} parágrafos, {gm['wordCount']:,} palavras")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Extrai o texto integral alemão (domínio público) do Tractatus Logico-Philosophicus
(Logisch-philosophische Abhandlung, 1921/1922) de Ludwig Wittgenstein a partir da
edição acadêmica paralela de Kevin C. Klement (https://people.umass.edu/klement/tlp/tlp.html).

Extrai APENAS a coluna alemã (<td class="ger">) + Prefácio alemão (Vorwort),
preservando a numeração canônica hierárquica (1, 1.1, 2.01, ..., 7).

Saída: data/sources/tractatus-logico-philosophicus.json (8 seções: Prefácio + 1..7).
"""

from __future__ import annotations

import html as html_mod
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "wittgenstein"
HTML_PATH = CACHE / "tlp.html"
OUT_PATH = ROOT / "data" / "sources" / "tractatus-logico-philosophicus.json"
SRC_URL = "https://people.umass.edu/klement/tlp/tlp.html"

SECTION_META = {
    "1": ("proposicao-1", "1 — O Mundo como Totalidade dos Fatos", "Proposições 1–1.21"),
    "2": ("proposicao-2", "2 — Estados de Coisas e Figuras", "Proposições 2–2.225"),
    "3": ("proposicao-3", "3 — O Pensamento e a Proposição", "Proposições 3–3.5"),
    "4": ("proposicao-4", "4 — Proposição, Sentido e Filosofia", "Proposições 4–4.53"),
    "5": ("proposicao-5", "5 — Funções de Verdade e Limites da Linguagem", "Proposições 5–5.641"),
    "6": ("proposicao-6", "6 — Forma Geral, Lógica, Ética e o Místico", "Proposições 6–6.54"),
    "7": ("proposicao-7", "7 — Sobre Aquilo de Que Não Se Pode Falar", "Proposição 7"),
}


def fetch_html() -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    if not HTML_PATH.exists() or HTML_PATH.stat().st_size < 100000:
        req = urllib.request.Request(SRC_URL, headers={"User-Agent": "Mozilla/5.0"})
        HTML_PATH.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return HTML_PATH.read_text(encoding="utf-8", errors="replace")


def clean_inline(raw: str) -> str:
    # Remove footnote marker links like <a href="#fn1" id="fn1marker">*</a>
    s = re.sub(r'<a[^>]*id="fn[^"]*marker"[^>]*>.*?</a>', "", raw, flags=re.I | re.S)
    # Replace embedded diagram objects/images with descriptive bracketed labels
    s = re.sub(
        r'<img[^>]*alt="([^"]+)"[^>]*>',
        lambda m: f" [Diagrama: {m.group(1)}] ",
        s,
        flags=re.I,
    )
    s = re.sub(r"<object[^>]*>.*?</object>", "", s, flags=re.I | re.S)
    # Handle <span class="overlined">x</span> -> x̄ using combining overline where short
    s = re.sub(
        r'<span[^>]*class="overlined"[^>]*>(.*?)</span>',
        lambda m: re.sub(r"<[^>]+>", "", m.group(1)).strip() + "\u0304",
        s,
        flags=re.I | re.S,
    )
    # Handle subscripts/superscripts cleanly
    s = re.sub(r"<sub>(.*?)</sub>", r"_\1", s, flags=re.I | re.S)
    s = re.sub(r"<sup>(.*?)</sup>", r"^\1", s, flags=re.I | re.S)
    # Handle breaks inside truth tables or multi-line propositions
    s = re.sub(r"<br\s*/?>", " / ", s, flags=re.I)
    s = re.sub(r"</?(?:tr|div|p|li)[^>]*>", " ", s, flags=re.I)
    s = re.sub(r"</td>\s*<td[^>]*>", " | ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html_mod.unescape(s)
    s = s.replace("\xa0", " ").replace("\ufffd", "")
    # Clean stray whitespace & repeated slashes
    s = re.sub(r"(?:\s*/\s*)+", " / ", s)
    s = re.sub(r"[ \t\r\n]+", " ", s).strip()
    s = re.sub(r"^/\s*|\s*/$", "", s).strip()
    return s


def extract_preface(page_html: str) -> list[str]:
    m = re.search(r'<table[^>]*class="prefacetable"[^>]*>(.*?)</table>', page_html, flags=re.I | re.S)
    if not m:
        raise RuntimeError("Tabela prefacetable não encontrada")
    paras: list[str] = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), flags=re.I | re.S):
        mg = re.search(r'<td[^>]*class="gerpref"[^>]*>(.*?)</td>', row, flags=re.I | re.S)
        if not mg:
            continue
        t = clean_inline(mg.group(1))
        if t:
            paras.append(t)
    return paras


def extract_propositions(page_html: str) -> dict[str, list[str]]:
    buckets: dict[str, list[str]] = {str(i): [] for i in range(1, 8)}
    rows = re.findall(r'<tr[^>]*class="tlpdepth\d+"[^>]*>(.*?)</tr>', page_html, flags=re.I | re.S)
    current_num: str | None = None
    current_major = "1"

    for row in rows:
        mp = re.search(r'<td[^>]*class="pnum"[^>]*id="p([^"]+)"', row, flags=re.I)
        mg = re.search(r'<td[^>]*class="ger"[^>]*>(.*?)</td>', row, flags=re.I | re.S)
        if not mg:
            continue
        text = clean_inline(mg.group(1))
        if not text:
            continue

        if mp:
            pnum = mp.group(1).strip()
            major = pnum[0]
            if major in buckets:
                current_major = major
                current_num = pnum
            buckets[current_major].append(f"{pnum} — {text}")
        else:
            # Continuation paragraph of the previous proposition (merge cleanly if short, or append)
            if buckets[current_major]:
                prev = buckets[current_major][-1]
                if len(prev) + 1 + len(text) <= 1800:
                    buckets[current_major][-1] = f"{prev} {text}"
                else:
                    buckets[current_major].append(text)
            else:
                buckets[current_major].append(text)
    return buckets


def main() -> None:
    page_html = fetch_html()
    preface = extract_preface(page_html)
    props = extract_propositions(page_html)

    sections = [
        {
            "id": "prefacio",
            "title": "Prefácio (Vorwort)",
            "sectionLabel": "Vorwort (Viena, 1918)",
            "paragraphs": preface,
        }
    ]
    for major in [str(i) for i in range(1, 8)]:
        sid, title, label = SECTION_META[major]
        sections.append(
            {
                "id": sid,
                "title": title,
                "sectionLabel": label,
                "paragraphs": props[major],
            }
        )

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    total_words = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    max_len = max(len(p) for s in sections for p in s["paragraphs"])

    # Sanity checks
    all_text = "\n".join(p for s in sections for p in s["paragraphs"])
    for needle in ("1 — Die Welt ist alles", "4.01 —", "5.6 —", "6.54 —", "7 — Wovon man nicht sprechen kann"):
        assert needle in all_text, f"Proposição essencial ausente: {needle}"
    assert "\ufffd" not in all_text, "Caractere inválido \\ufffd encontrado"

    out = {
        "slug": "tractatus-logico-philosophicus",
        "titlePt": "Tractatus Logico-Philosophicus",
        "titleOriginal": "Logisch-philosophische Abhandlung (1921/1922)",
        "author": "Ludwig Wittgenstein",
        "language": "de",
        "translator": "Original em Alemão",
        "license": "Public Domain (Logisch-philosophische Abhandlung, 1921 · via Klement)",
        "sourceUrl": SRC_URL,
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"🎉 Salvo {OUT_PATH.relative_to(ROOT)}: {len(sections)} seções, {total_paras} parágrafos, {total_words:,} palavras, max_p={max_len}c")
    for s in sections:
        wc = sum(len(p.split()) for p in s["paragraphs"])
        print(f"  • {s['id']:16s} | {len(s['paragraphs']):3d}p | {wc:5,}w")


if __name__ == "__main__":
    main()

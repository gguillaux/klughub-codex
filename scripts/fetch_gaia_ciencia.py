#!/usr/bin/env python3
"""Baixa e estrutura a edição completa de 1887 de Die fröhliche Wissenschaft (A Gaia Ciência)
de Friedrich Nietzsche a partir de Zeno.org (domínio público, alemão original).

Saída: data/sources/a-gaia-ciencia.json (8 seções canônicas, 383 aforismos + prefácio + poemas).

Uso:
    python3 -B scripts/fetch_gaia_ciencia.py
"""

from __future__ import annotations

import concurrent.futures
import html as html_mod
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "gaia-ciencia"
OUT_PATH = ROOT / "data" / "sources" / "a-gaia-ciencia.json"
BASE = "http://www.zeno.org"
INDEX_URL = "http://www.zeno.org/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational philosophy wiki)"

BOOK_DEFS = [
    {
        "id": "prefacio-1887",
        "title": "Prefácio à Segunda Edição (1886/1887)",
        "sectionLabel": "Mote & Prefácio",
        "paths": [
            "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/%5BMotto%5D",
            "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Vorrede+zur+zweiten+Ausgabe",
        ],
        "crawl": False,
    },
    {
        "id": "preludio-em-rimas",
        "title": "Prelúdio em Rimas — \"Brincadeira, Astúcia e Vingança\"",
        "sectionLabel": "Scherz, List und Rache (63 poemas)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/%C2%BBScherz,+List+und+Rache%C2%AB.+Vorspiel+in+deutschen+Reimen",
        "crawl": True,
        "poem": True,
    },
    {
        "id": "livro-1",
        "title": "Livro Primeiro (§1–§56)",
        "sectionLabel": "Erstes Buch (§1–§56)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Erstes+Buch",
        "crawl": True,
        "poem": False,
    },
    {
        "id": "livro-2",
        "title": "Livro Segundo (§57–§107)",
        "sectionLabel": "Zweites Buch (§57–§107)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Zweites+Buch",
        "crawl": True,
        "poem": False,
    },
    {
        "id": "livro-3",
        "title": "Livro Terceiro (§108–§275)",
        "sectionLabel": "Drittes Buch (§108–§275)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Drittes+Buch",
        "crawl": True,
        "poem": False,
    },
    {
        "id": "livro-4-sanctus-januarius",
        "title": "Livro Quarto — Sanctus Januarius (§276–§342)",
        "sectionLabel": "Viertes Buch (§276–§342)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Viertes+Buch.+Sanctus+Januarius",
        "crawl": True,
        "poem": False,
    },
    {
        "id": "livro-5-nos-os-destemidos",
        "title": "Livro Quinto — Nós, os Destemidos (§343–§383)",
        "sectionLabel": "Fünftes Buch (§343–§383)",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/F%C3%BCnftes+Buch.+Wir+Furchtlosen",
        "crawl": True,
        "poem": False,
    },
    {
        "id": "apendice-cancoes-principe-passaro-livre",
        "title": "Apêndice — Canções do Príncipe Pássaro-Livre",
        "sectionLabel": "Lieder des Prinzen Vogelfrei",
        "index": "/Philosophie/M/Nietzsche,+Friedrich/Die+fr%C3%B6hliche+Wissenschaft/Anhang.+Lieder+des+Prinzen+Vogelfrei",
        "crawl": True,
        "poem": True,
    },
]


def _cache_key(path: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", urllib.parse.unquote(path)).strip("_")
    return safe[-140:] + ".html"


def fetch_html(path: str, force: bool = False) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / _cache_key(path)
    if not force and p.exists() and p.stat().st_size > 200:
        return p.read_bytes().decode("latin-1", errors="replace")
    url = BASE + path
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=30).read()
            p.write_bytes(raw)
            time.sleep(0.1)
            return raw.decode("latin-1", errors="replace")
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Falha ao baixar {url}: {last_err}")


def clean_text(raw_html: str) -> str:
    # Remove Zeno page-number anchors like <a class="zenoTXKonk" ...>[126]</a>
    s = re.sub(r'<a[^>]*class="zenoTXKonk"[^>]*>.*?</a>', " ", raw_html, flags=re.I | re.S)
    # Remove HTML tags
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html_mod.unescape(s)
    s = s.replace("\xa0", " ").replace("\ufffd", "")
    # Normalize dash & whitespace
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\s*\n\s*", " / ", s) if "\n" in s.strip() else s
    return re.sub(r"\s+", " ", s).strip()


def split_long(p: str, max_chars: int = 1800) -> list[str]:
    p = re.sub(r"\s+", " ", p).replace("\ufffd", "").strip()
    if len(p) <= max_chars:
        return [p] if p else []
    sents = re.split(r"(?<=[.!?…])\s+", p)
    out: list[str] = []
    buf = ""
    for s in sents:
        if not s:
            continue
        if len(s) > max_chars:
            parts = re.split(r"(?<=[;:,])\s+", s)
            for pt in parts:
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


def extract_main_div(page_html: str) -> str:
    m = re.search(
        r'<div[^>]*class="zenoCOMain"[^>]*>(.*?)(?:</div>\s*<div[^>]*class="zenoCO|<!--\s*end\s*content|<div[^>]*id="zenoCO)',
        page_html,
        flags=re.I | re.S,
    )
    if m:
        return m.group(1)
    # Fallback: take until first footer div
    m2 = re.search(r'<div[^>]*class="zenoCOMain"[^>]*>(.*)', page_html, flags=re.I | re.S)
    return m2.group(1) if m2 else ""


def parse_subpage(page_html: str, is_poem: bool = False) -> list[str]:
    main = extract_main_div(page_html)
    if not main:
        return []
    # Cut trailing footnote/navigation blocks if any
    main = re.split(r'<div[^>]*class="zenoCOFoot|<div[^>]*class="zenoTXFoot', main, maxsplit=1)[0]

    headings = [clean_text(h) for h in re.findall(r"<h[345][^>]*>(.*?)</h[345]>", main, flags=re.I | re.S)]
    headings = [h for h in headings if h]
    raw_ps = re.findall(r"<p[^>]*>(.*?)</p>", main, flags=re.I | re.S)
    ps = [clean_text(p) for p in raw_ps]
    ps = [p for p in ps if p]

    if not ps:
        return []

    if is_poem:
        prefix = ""
        if headings:
            if len(headings) >= 2 and headings[0].isdigit():
                prefix = f"§{headings[0]} — {headings[1]}: "
            elif headings[0].isdigit():
                prefix = f"§{headings[0]}: "
            else:
                prefix = f"{' — '.join(headings)}: "
        joined = " / ".join(ps)
        return split_long(prefix + joined, max_chars=1800)

    # Prose aphorism (or preface)
    num_prefix = ""
    if headings:
        if headings[0].isdigit():
            num_prefix = f"§{headings[0]} — "
        elif headings[0].lower().startswith("vorrede") or headings[0].lower().startswith("motto"):
            num_prefix = ""
        elif len(headings) >= 2 and headings[0].isdigit():
            num_prefix = f"§{headings[0]} — "

    out: list[str] = []
    for idx, p in enumerate(ps):
        # Skip duplicate number-only line if present
        if p.isdigit():
            continue
        if idx == 0 and num_prefix and not p.startswith(f"§{headings[0]}"):
            p = num_prefix + p
        out.extend(split_long(p, max_chars=1800))
    return out


def discover_child_links(index_path: str) -> list[str]:
    page_html = fetch_html(index_path)
    main = extract_main_div(page_html)
    prefix = index_path.rstrip("/") + "/"
    seen: set[str] = set()
    ordered: list[str] = []
    for href in re.findall(r'href="([^"]+)"', main, flags=re.I):
        if not href.startswith(prefix):
            continue
        clean_href = href.split("#")[0]
        if clean_href in seen or clean_href == index_path:
            continue
        seen.add(clean_href)
        ordered.append(clean_href)
    return ordered


def main() -> None:
    sections = []
    total_words = 0
    total_paras = 0

    for bdef in BOOK_DEFS:
        if bdef["crawl"]:
            links = discover_child_links(bdef["index"])
            print(f"→ {bdef['id']}: {len(links)} subpáginas encontradas", flush=True)
        else:
            links = bdef["paths"]
            print(f"→ {bdef['id']}: {len(links)} páginas diretas", flush=True)

        # Fetch in parallel while preserving exact order
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            pages = list(ex.map(fetch_html, links))

        paras: list[str] = []
        for path, pg_html in zip(links, pages):
            m_num = re.match(r"^(\d+)\.", urllib.parse.unquote(path.split("/")[-1]))
            extracted = parse_subpage(pg_html, is_poem=bdef.get("poem", False))
            if m_num and extracted and not extracted[0].startswith(f"§{m_num.group(1)} "):
                print(f"  ↻ Divergência em §{m_num.group(1)}, rebaixando {urllib.parse.unquote(path.split('/')[-1])}", flush=True)
                pg_html = fetch_html(path, force=True)
                extracted = parse_subpage(pg_html, is_poem=bdef.get("poem", False))
            if not extracted:
                print(f"  ⚠ Página sem parágrafos: {urllib.parse.unquote(path)}", flush=True)
            paras.extend(extracted)

        sec_words = sum(len(p.split()) for p in paras)
        total_words += sec_words
        total_paras += len(paras)
        print(f"  ✓ {bdef['id']}: {len(paras)} parágrafos, {sec_words:,} palavras", flush=True)
        sections.append(
            {
                "id": bdef["id"],
                "title": bdef["title"],
                "sectionLabel": bdef["sectionLabel"],
                "paragraphs": paras,
            }
        )

    # Sanity checks
    all_text = "\n".join(p for s in sections for p in s["paragraphs"])
    for key in ("§108 —", "§125 —", "§276 —", "§341 —", "§383 —"):
        assert key in all_text, f"Aforismo essencial ausente: {key}"
    assert "\ufffd" not in all_text, "Detectado caractere inválido \\ufffd"

    # Verify unique sequential aphorisms
    for sid, lo, hi in [
        ("preludio-em-rimas", 1, 63),
        ("livro-1", 1, 56),
        ("livro-2", 57, 107),
        ("livro-3", 108, 275),
        ("livro-4-sanctus-januarius", 276, 342),
        ("livro-5-nos-os-destemidos", 343, 383),
    ]:
        sec = next(s for s in sections if s["id"] == sid)
        nums = [int(x) for x in re.findall(r"^§(\d+) —", "\n".join(sec["paragraphs"]), flags=re.M)]
        missing = sorted(set(range(lo, hi + 1)) - set(nums))
        assert not missing and len(nums) == len(set(nums)), f"Aforismos inválidos em {sid}: missing={missing}, count={len(nums)}, unique={len(set(nums))}"

    data = {
        "slug": "a-gaia-ciencia",
        "titlePt": "A Gaia Ciência",
        "titleOriginal": "Die fröhliche Wissenschaft (1882/1887)",
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão",
        "license": "Public Domain (Zeno.org · Nietzsche, Werke Bd. 2)",
        "sourceUrl": INDEX_URL,
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    max_len = max(len(p) for s in sections for p in s["paragraphs"])
    print(f"\n🎉 Salvo {OUT_PATH.relative_to(ROOT)}: {len(sections)} seções, {total_paras} parágrafos, {total_words:,} palavras, max_p={max_len}c")


if __name__ == "__main__":
    main()

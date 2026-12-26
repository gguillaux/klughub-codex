#!/usr/bin/env python3
"""Baixa e estrutura as 2 obras de Arthur Schopenhauer em Alemão original:
- o-mundo-como-vontade-e-representacao (Die Welt als Wille und Vorstellung, Vol. I — Zeno.org)
- aforismos-para-a-sabedoria-de-vida (Aphorismen zur Lebensweisheit — Project Gutenberg #47406)

Uso:
    python3 -B scripts/fetch_schopenhauer.py
"""

from __future__ import annotations

import html as html_mod
import json
import re
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "schopenhauer"
OUT_DIR = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (educational philosophy wiki)"


def fetch_zeno_html(url: str, cache_name: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cpath = CACHE_DIR / cache_name
    if cpath.exists() and cpath.stat().st_size > 300:
        return cpath.read_text(encoding="utf-8")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=25).read()
    text = raw.decode("cp1252", errors="replace")
    cpath.write_text(text, encoding="utf-8")
    time.sleep(0.35)
    return text


class ZenoBodyExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "noscript", "form", "nav", "header", "footer"}
    BLOCK_TAGS = {"p", "h1", "h2", "h3", "h4", "blockquote"}

    def __init__(self) -> None:
        super().__init__()
        self.in_main = False
        self._main_depth = 0
        self._skip_depth = 0
        self._capture: str | None = None
        self._buf: list[str] = []
        self.paras: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = ad.get("class", "")
        if not self.in_main and tag == "div" and "zenoCOMain" in cls:
            self.in_main = True
            self._main_depth = 1
            return
        if not self.in_main:
            return
        if tag == "div":
            self._main_depth += 1
        if self._skip_depth > 0 or tag in self.SKIP_TAGS or "zenoCO" in cls and "zenoCOMain" not in cls and "zenoCOText" not in cls:
            if tag in ("script", "style", "div", "table", "ul", "form", "nav", "header", "footer"):
                self._skip_depth += 1
            return
        if tag in self.BLOCK_TAGS:
            self._flush()
            self._capture = tag
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if not self.in_main:
            return
        if self._skip_depth > 0:
            if tag in ("script", "style", "div", "table", "ul", "form", "nav", "header", "footer"):
                self._skip_depth -= 1
            return
        if tag == self._capture:
            self._flush()
        if tag == "div":
            self._main_depth -= 1
            if self._main_depth <= 0:
                self.in_main = False

    def handle_data(self, data: str) -> None:
        if not self.in_main or self._skip_depth > 0 or not self._capture:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._capture:
            return
        txt = html_mod.unescape("".join(self._buf))
        txt = re.sub(r"\u00a0", " ", txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        self._capture = None
        self._buf = []
        if not txt or len(txt) < 12:
            return
        if txt.startswith(("Zeno.org", "«", "»", "Volltextsuche", "Bibliothek")):
            return
        self.paras.append(txt)


def extract_zeno_paragraphs(html_str: str) -> list[str]:
    p = ZenoBodyExtractor()
    p.feed(html_str)
    p._flush()
    if p.paras:
        return p.paras
    # Fallback simples caso div zenoCOMain varie
    body = re.sub(r"<(script|style).*?</\1>", "", html_str, flags=re.S | re.I)
    out = []
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", body, flags=re.S | re.I):
        clean = re.sub(r"<[^>]+>", " ", m.group(1))
        clean = re.sub(r"\s+", " ", html_mod.unescape(clean)).strip()
        if len(clean) >= 20 and "Zeno.org" not in clean:
            out.append(clean)
    return out


def build_die_welt() -> dict:
    base = "http://www.zeno.org/Philosophie/M/Schopenhauer,+Arthur/Die+Welt+als+Wille+und+Vorstellung/Erster+Band"
    pages = [
        ("vorreden", "Vorreden (Prefácios)", "Prefácios às edições de 1818, 1844 e 1859", f"{base}/%5BVorreden%5D", "zeno_vorreden.html"),
        ("erstes-buch", "Erstes Buch — Die Welt als Vorstellung", "O mundo como representação (§§1–16)", f"{base}/Erstes+Buch", "zeno_buch1.html"),
        ("zweites-buch", "Zweites Buch — Die Welt als Wille", "O mundo como vontade (§§17–29)", f"{base}/Zweites+Buch", "zeno_buch2.html"),
        ("drittes-buch", "Drittes Buch — Die Platonische Idee / Kunst", "A arte e o objeto da contemplação (§§30–52)", f"{base}/Drittes+Buch", "zeno_buch3.html"),
        ("viertes-buch", "Viertes Buch — Bejahung und Verneinung des Willens", "Ética, dor, tédio, compaixão e negação da vontade (§§53–71)", f"{base}/Viertes+Buch", "zeno_buch4.html"),
        ("kritik-kant", "Anhang — Kritik der Kantischen Philosophie", "Apêndice: crítica da filosofia kantiana", f"{base}/Anhang.+Kritik+der+Kantischen+Philosophie", "zeno_kant.html"),
    ]
    sections = []
    for sid, title, sub, url, cname in pages:
        html_str = fetch_zeno_html(url, cname)
        paras = extract_zeno_paragraphs(html_str)
        sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": paras})
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "o-mundo-como-vontade-e-representacao",
        "titlePt": "O Mundo como Vontade e Representação (Vol. I)",
        "titleOriginal": "Die Welt als Wille und Vorstellung, Erster Band (1819)",
        "language": "de",
        "translator": "Arthur Schopenhauer (original em alemão)",
        "license": "Domínio Público · Zeno.org",
        "sourceUrl": base,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }


def build_aphorismen() -> dict:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    gpath = CACHE_DIR / "pg47406.txt"
    if not gpath.exists():
        gbytes = urllib.request.urlopen(
            urllib.request.Request("https://www.gutenberg.org/cache/epub/47406/pg47406.txt", headers={"User-Agent": UA}),
            timeout=25,
        ).read()
        gpath.write_bytes(gbytes)
    raw = gpath.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")

    start_m = re.search(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK.*?\n", raw)
    end_m = re.search(r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK", raw)
    body = raw[start_m.end() if start_m else 0 : end_m.start() if end_m else len(raw)]

    # Split into blank-line paragraphs starting from real "Einleitung."
    raw_paras = [re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n{2,}", body) if b.strip()]
    start_idx = next(i for i, p in enumerate(raw_paras) if p == "Einleitung.")
    paras = raw_paras[start_idx:]

    markers = [
        ("einleitung", "Einleitung (Introdução)", "O conceito de eudemonologia", lambda p: p == "Einleitung."),
        ("kap-1-grundeinteilung", "Kapitel I · Grundeinteilung", "O que se é, o que se tem e o que se representa", lambda p: p.startswith("Kapitel I.")),
        ("kap-2-was-einer-ist", "Kapitel II · Von dem, was einer ist", "Personalidade, saúde, serenidade e espírito", lambda p: p.startswith("Kapitel II.")),
        ("kap-3-was-einer-hat", "Kapitel III · Von dem, was einer hat", "Bens materiais e seus limites", lambda p: p.startswith("Kapitel III.")),
        ("kap-4-was-einer-vorstellt", "Kapitel IV · Von dem, was einer vorstellt", "Opinião alheia, honra, orgulho e fama", lambda p: p.startswith("Kapitel IV.")),
        ("kap-5-paraenesen", "Kapitel V · Paränesen und Maximen", "Máximas práticas sobre solidão, prudência e vida", lambda p: p.startswith("Kapitel V.")),
        ("kap-6-lebensalter", "Kapitel VI · Vom Unterschiede der Lebensalter", "Diferenças entre juventude, maturidade e velhice", lambda p: p.startswith("Kapitel VI.")),
    ]

    found = []
    search_from = 0
    for sid, title, sub, pred in markers:
        idx = next((i for i in range(search_from, len(paras)) if pred(paras[i])), None)
        if idx is None:
            raise ValueError(f"Marcador ausente em pg47406: {sid}")
        found.append((idx, sid, title, sub))
        search_from = idx + 1

    sections = []
    for k, (si, sid, title, sub) in enumerate(found):
        ei = found[k + 1][0] if k + 1 < len(found) else len(paras)
        sec_paras = [p for p in paras[si:ei] if p and not re.fullmatch(r"[-=*_]+", p)]
        sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": sec_paras})

    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "aforismos-para-a-sabedoria-de-vida",
        "titlePt": "Aforismos para a Sabedoria de Vida",
        "titleOriginal": "Aphorismen zur Lebensweisheit (1851)",
        "language": "de",
        "translator": "Arthur Schopenhauer (original em alemão)",
        "license": "Domínio Público · Project Gutenberg #47406",
        "sourceUrl": "https://www.gutenberg.org/ebooks/47406",
        "gutenbergId": 47406,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/47406",
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }


def save(doc: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{doc['slug']}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in doc["sections"])
    has_bad = any("\ufffd" in p for s in doc["sections"] for p in s["paragraphs"])
    print(f"✓ {out.name:42} | {len(doc['sections'])} seções | {total_p:4}p | {doc['wordCount']:6}w | bad={has_bad}")


def main() -> None:
    print("→ Baixando Die Welt als Wille und Vorstellung Vol. I (Zeno.org)...")
    save(build_die_welt())
    print("→ Estruturando Aphorismen zur Lebensweisheit (Gutenberg #47406)...")
    save(build_aphorismen())


if __name__ == "__main__":
    main()

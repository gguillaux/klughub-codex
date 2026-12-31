#!/usr/bin/env python3
"""Baixa e estrutura as duas novas obras canônicas de Hegel (v60):
- principios-da-filosofia-do-direito (Grundlinien der Philosophie des Rechts, 1821 · zeno.org DE)
- licoes-filosofia-da-historia (Vorlesungen über die Philosophie der Geschichte, 1837 · projekt-gutenberg.org DE)

Uso:
    python3 -B scripts/fetch_hegel_expansion.py
"""

from __future__ import annotations

import html as html_mod
import json
import re
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "hegel-expansion"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational philosophy wiki)"


def fetch_bytes(url: str, name: str, timeout: int = 45) -> bytes:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 200:
        return p.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=timeout).read()
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(2.5 * (attempt + 1))
            else:
                raise RuntimeError(f"Falha ao baixar {url}: {e}") from e
    p.write_bytes(raw)
    time.sleep(0.25)
    return raw


def split_long(p: str, max_chars: int = 1800) -> list[str]:
    p = re.sub(r"\s+", " ", p).replace("\ufffd", "").strip()
    if len(p) <= max_chars:
        return [p] if p else []
    sents = re.split(r"(?<=[.!?;:])\s+", p)
    out, buf = [], ""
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


class ZenoExtractor(HTMLParser):
    def __init__(self, min_len: int = 16) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip: list[str] = []
        self._in_main = False
        self._in_p = False
        self._buf: list[str] = []
        self._min_len = min_len

    def _flush(self) -> None:
        if self._buf:
            t = re.sub(r"\s+", " ", "".join(self._buf)).replace("\ufffd", "").strip()
            t = re.sub(r"\[\d+\]", "", t).strip()
            if len(t) >= self._min_len and not t.startswith("Quelle:"):
                self.paragraphs.extend(split_long(t))
            self._buf = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())
        if tag == "div" and ("zenoCOMain" in cls or ad.get("id") == "zenoCOMain"):
            self._in_main = True
        if self._skip:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if (
            tag in ("script", "style", "noscript", "sup", "table", "form")
            or bool(cls & {"zenoCONav", "zenoPL", "zenoTXPage", "zenoTXFn", "zenoFooter", "breadcrumb", "zenoSR"})
            or (tag == "a" and bool(cls & {"zenoTXLinkInt", "zenoTXLinkExt"}))
        ):
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if tag in ("p", "h2", "h3", "h4"):
            self._flush()
            self._in_p = True

    def handle_endtag(self, tag: str) -> None:
        if self._skip:
            if self._skip and self._skip[-1] == tag:
                self._skip.pop()
            elif tag in self._skip:
                while self._skip and self._skip.pop() != tag:
                    pass
            return
        if tag in ("p", "h2", "h3", "h4") and self._in_p:
            self._flush()
            self._in_p = False

    def handle_data(self, data: str) -> None:
        if not self._skip and self._in_main and self._in_p:
            self._buf.append(data)


def zeno_paras(url: str, cache_name: str, min_len: int = 16) -> list[str]:
    html_str = fetch_bytes(url, cache_name).decode("cp1252", errors="replace")
    for marker in ('<div class="zenoCOFooter">', '<div class="zenoLSInnerProduct', '<div class="zenoCOFoot'):
        if marker in html_str:
            html_str = html_str.split(marker, 1)[0]
    html_str = re.sub(r'<div[^>]*class="[^"]*zenoTXFn[^"]*"[^>]*>.*?</div>', " ", html_str, flags=re.S | re.I)
    html_str = re.sub(
        r'<p[^>]*>\s*<a[^>]*href="[^"]*#N\d+"[^>]*class="zenoTXLinkInt"[^>]*>\d+</a>.*?</p>',
        " ",
        html_str,
        flags=re.S | re.I,
    )
    html_str = re.sub(r'<p[^>]*>\s*<a[^>]*name="F\d+"[^>]*>.*?</a>.*?</p>', " ", html_str, flags=re.S | re.I)
    ex = ZenoExtractor(min_len=min_len)
    ex.feed(html_str)
    ex._flush()
    out = []
    for p in ex.paragraphs:
        if re.match(r"^(Fußnoten|Anmerkungen)\s*$", p, flags=re.I):
            break
        if re.search(r"Seiten,\s*\d+[.,]\d+\s*Euro", p, flags=re.I):
            continue
        if "zeno.org" in p.lower() or "lizenz:" in p.lower():
            continue
        if p in ("Georg Wilhelm Friedrich Hegel", "Grundlinien der Philosophie des Rechts"):
            continue
        out.append(p)
    return out


class WrapperParas(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip: list[str] = []
        self._in_p = False
        self._buf: list[str] = []

    def _flush(self) -> None:
        if self._buf:
            t = re.sub(r"\s+", " ", "".join(self._buf)).replace("\u00a0", " ").replace("\ufffd", "").strip()
            t = re.sub(r"\[\d+\]", "", t).strip()
            # Filter tiny greetings/markers
            if len(t) >= 18 and t not in ("M. h. H.",):
                self.paragraphs.extend(split_long(t))
            self._buf = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if self._skip:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if tag in ("script", "style", "noscript", "sup", "nav", "button", "svg"):
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if tag in ("p", "h2", "h3", "h4"):
            self._flush()
            self._in_p = True

    def handle_endtag(self, tag: str) -> None:
        if self._skip:
            if self._skip and self._skip[-1] == tag:
                self._skip.pop()
            elif tag in self._skip:
                while self._skip and self._skip.pop() != tag:
                    pass
            return
        if tag in ("p", "h2", "h3", "h4") and self._in_p:
            self._flush()
            self._in_p = False

    def handle_data(self, data: str) -> None:
        if not self._skip and self._in_p:
            self._buf.append(data)


def extract_pg_de_chapter(ch_num: int) -> list[str]:
    base = "https://projekt-gutenberg.org/authors/georg-wilhelm-friedrich-hegel/books/vorlesungen-ueber-die-philosophie-der-geschichte"
    url = base if ch_num == 1 else f"{base}/chapter/{ch_num}"
    html_str = fetch_bytes(url, f"pgde_hegel_hist_ch{ch_num:02d}.html").decode("utf-8", errors="replace")
    marker = '<div class="book-reader__chapter-content-wrapper">'
    idx = html_str.find(marker)
    if idx < 0:
        raise RuntimeError(f"Wrapper não encontrado no capítulo {ch_num}")
    sub = html_str[idx + len(marker) :]
    # Cut cleanly before chapter navigation / reader controls / footer
    for end_m in (
        'class="book-reader__reading-mode',
        'class="book-reader__chapter-navigation"',
        'class="book-reader__nav',
        'class="book-reader__chapter-footer"',
        'id="chapter-navigation"',
        "<!-- /.book-reader__chapter-content-wrapper -->",
        "</main>",
        "<footer",
    ):
        pos = sub.find(end_m)
        if pos > 0:
            sub = sub[:pos]
    # Also stop at matching outer closing div if found by regex of trailing nav/button
    sub = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:footnote|pagination|reader__controls|share)[^\"']*[\"'][^>]*>.*?</div>", " ", sub, flags=re.S | re.I)
    ex = WrapperParas()
    ex.feed(sub)
    ex._flush()
    out = []
    for p in ex.paragraphs:
        if any(bad in p.lower() for bad in ("projekt gutenberg", "projekt-gutenberg", "nächstes kapitel", "vorheriges kapitel", "lesemodus")):
            continue
        out.append(p)
    return out


def write_source(
    slug: str,
    title_pt: str,
    title_orig: str,
    lang: str,
    translator: str,
    license_str: str,
    source_url: str,
    sections: list[dict],
) -> dict:
    clean_sections = []
    for s in sections:
        ps = [p.replace("\ufffd", "").strip() for p in s["paragraphs"] if p and p.strip()]
        if not ps:
            continue
        clean_sections.append(
            {
                "id": s["id"],
                "title": s["title"],
                "originalTitle": s["originalTitle"],
                "paragraphs": ps,
            }
        )
    wc = sum(len(p.split()) for s in clean_sections for p in s["paragraphs"])
    pc = sum(len(s["paragraphs"]) for s in clean_sections)
    obj = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": lang,
        "translator": translator,
        "license": license_str,
        "sourceUrl": source_url,
        "wordCount": wc,
        "sectionCount": len(clean_sections),
        "sections": clean_sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{slug}.json"
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:36s} | {lang} | {len(clean_sections):2d} seções | {pc:4d}p | {wc:7,d}w")
    return obj


def zeno_collect_leaves(url: str, depth: int = 0) -> list[str]:
    """Percorre recursivamente subpáginas de um capítulo Zeno.org em ordem de leitura."""
    from urllib.parse import urlparse
    import hashlib
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
    cache_name = f"zeno_hr_{key}.html"
    html_str = fetch_bytes(url, cache_name).decode("cp1252", errors="replace")
    main = html_str.split('<div class="zenoCOMain">', 1)[-1].split('<div class="zenoCOFooter">', 1)[0] if '<div class="zenoCOMain">' in html_str else html_str
    cur_path = urlparse(url).path.rstrip("/")
    children: list[str] = []
    seen: set[str] = set()
    if depth < 4:
        for h in re.findall(r'<a[^>]+href="([^"]+)"', main):
            if "#" in h or not h.startswith(cur_path + "/"):
                continue
            full = "http://www.zeno.org" + h
            if full not in seen:
                seen.add(full)
                children.append(full)
    if children:
        out: list[str] = []
        for ch in children:
            out.extend(zeno_collect_leaves(ch, depth + 1))
        return out
    return zeno_paras(url, cache_name)


def build_rechts():
    base = "http://www.zeno.org/Philosophie/M/Hegel,+Georg+Wilhelm+Friedrich/Grundlinien+der+Philosophie+des+Rechts"
    groups = [
        (
            "prefacio-intro",
            "Prefácio e Introdução (A Coruja de Minerva)",
            "Vorrede, Einleitung und Einteilung",
            [f"{base}/Vorrede", f"{base}/Einleitung", f"{base}/Einteilung"],
        ),
        (
            "parte-1-direito-abstrato",
            "Parte I — O Direito Abstrato (Propriedade, Contrato, Injusto)",
            "Erster Teil — Das abstrakte Recht",
            [f"{base}/Erster+Teil.+Das+abstrakte+Recht"],
        ),
        (
            "parte-2-moralidade",
            "Parte II — A Moralidade (Moralität)",
            "Zweiter Teil — Die Moralität",
            [f"{base}/Zweiter+Teil.+Die+Moralit%C3%A4t"],
        ),
        (
            "parte-3-familia-sociedade",
            "Parte III — Eticidade: Família e Sociedade Civil",
            "Dritter Teil — Die Sittlichkeit (Familie & bürgerliche Gesellschaft)",
            [
                f"{base}/Dritter+Teil.+Die+Sittlichkeit/%5BDie+Sittlichkeit%5D",
                f"{base}/Dritter+Teil.+Die+Sittlichkeit/Erster+Abschnitt.+Die+Familie",
                f"{base}/Dritter+Teil.+Die+Sittlichkeit/Zweiter+Abschnitt.+Die+b%C3%BCrgerliche+Gesellschaft",
            ],
        ),
        (
            "parte-3-estado",
            "Parte III — O Estado e a História Mundial",
            "Dritter Teil — Der Staat",
            [f"{base}/Dritter+Teil.+Die+Sittlichkeit/Dritter+Abschnitt.+Der+Staat"],
        ),
    ]
    sections = []
    seen_all: set[str] = set()
    for sid, tpt, torig, roots in groups:
        ps: list[str] = []
        for u in roots:
            for p in zeno_collect_leaves(u):
                if p not in seen_all:
                    seen_all.add(p)
                    ps.append(p)
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})

    write_source(
        "principios-da-filosofia-do-direito",
        "Princípios da Filosofia do Direito",
        "Grundlinien der Philosophie des Rechts",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        base,
        sections,
    )


def build_geschichte():
    base = "https://projekt-gutenberg.org/authors/georg-wilhelm-friedrich-hegel/books/vorlesungen-ueber-die-philosophie-der-geschichte"
    groups = [
        ("intro", "Introdução — A Razão na História", "Einleitung", range(1, 4)),
        ("parte-1", "Parte I — O Mundo Oriental", "Die orientalische Welt", range(4, 17)),
        ("parte-2", "Parte II — O Mundo Grego", "Die griechische Welt", range(17, 29)),
        ("parte-3", "Parte III — O Mundo Romano", "Die römische Welt", range(29, 38)),
        ("parte-4", "Parte IV — O Mundo Germânico", "Die germanische Welt", range(38, 52)),
    ]
    sections = []
    seen_hist: set[str] = set()
    for sid, tpt, torig, rng in groups:
        ps: list[str] = []
        for ch in rng:
            for p in extract_pg_de_chapter(ch):
                if p not in seen_hist:
                    seen_hist.add(p)
                    ps.append(p)
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})

    write_source(
        "licoes-filosofia-da-historia",
        "Lições sobre a Filosofia da História",
        "Vorlesungen über die Philosophie der Geschichte",
        "de",
        "Projekt Gutenberg-DE (Original em Alemão)",
        "Domínio Público · Projekt Gutenberg-DE",
        base,
        sections,
    )


def main():
    import sys
    if "--only-rechts" in sys.argv:
        build_rechts()
        return
    build_rechts()
    build_geschichte()


if __name__ == "__main__":
    main()

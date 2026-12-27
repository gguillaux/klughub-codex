#!/usr/bin/env python3
"""Baixa e estrutura 'Il Saggiatore' (O Ensaiador, 1623) de Galileu Galilei
a partir da Edizione Nazionale Antonio Favaro na Wikisource IT:
https://it.wikisource.org/wiki/Il_Saggiatore_(Favaro)

Grava data/sources/o-ensaiador.json agrupado em 8 seções temáticas com
títulos em PT-BR e subtítulos originais em italiano.

Uso:
    python3 -B scripts/fetch_il_saggiatore.py
"""

from __future__ import annotations

import html as html_mod
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "il_saggiatore"
OUT_PATH = ROOT / "data" / "sources" / "o-ensaiador.json"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"

SECTIONS: list[tuple[str, str, str, list[str]]] = [
    (
        "dedica-prefazione",
        "Dedicatória e Prefácio — A Origem da Polêmica",
        "Dedica al Papa Urbano VIII e Prefazione a Virginio Cesarini",
        ["Dedica", "Prefazione"],
    ),
    (
        "caps-1-6",
        "Seções I–VI — O Livro da Natureza em Linguagem Matemática",
        "Capitoli I–VI · Contro la Libra Astronomica di Lotario Sarsi",
        [str(i) for i in range(1, 7)],
    ),
    (
        "caps-7-14",
        "Seções VII–XIV — Os Três Cometas de 1618 e o Telescópio",
        "Capitoli VII–XIV · Le comete del 1618 e gli argomenti ottici",
        [str(i) for i in range(7, 15)],
    ),
    (
        "caps-15-23",
        "Seções XV–XXIII — Paralaxe, Aparência Óptica e Crítica à Autoridade",
        "Capitoli XV–XXIII · Parallasse, refrazione e autorità degli antichi",
        [str(i) for i in range(15, 24)],
    ),
    (
        "caps-24-32",
        "Seções XXIV–XXXII — O Fogo, o Atrito e os Experimentos",
        "Capitoli XXIV–XXXII · Esperienze fisiche e moto dei corpi",
        [str(i) for i in range(24, 33)],
    ),
    (
        "caps-33-41",
        "Seções XXXIII–XLI — A Fábula dos Sons e os Limites do Saber",
        "Capitoli XXXIII–XLI · La favola dell’uomo curioso e la natura del sapere",
        [str(i) for i in range(33, 42)],
    ),
    (
        "caps-42-48",
        "Seções XLII–XLVIII — Calor, Átomos e Qualidades Primárias e Secundárias",
        "Capitoli XLII–XLVIII · Qualità geometriche e sensazioni soggettive",
        [str(i) for i in range(42, 49)],
    ),
    (
        "caps-49-53",
        "Seções XLIX–LIII — Conclusão da Balança de Ensaio",
        "Capitoli XLIX–LIII · Conclusione dell’esame della Libra",
        [str(i) for i in range(49, 54)],
    ),
]


def clean_text(text: str) -> str:
    s = html_mod.unescape(text)
    s = s.replace("\u00a0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s


def split_long_paragraph(text: str, max_words: int = 220, threshold_words: int = 260) -> list[str]:
    if len(text.split()) <= threshold_words:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-ZÀÈÉÌÒÙ«“\"‘(])", text)
    if len(sentences) <= 1:
        return [text]
    chunks: list[str] = []
    cur: list[str] = []
    cur_words = 0
    for sent in sentences:
        sw = len(sent.split())
        if cur and cur_words + sw > max_words:
            chunks.append(" ".join(cur))
            cur = [sent]
            cur_words = sw
        else:
            cur.append(sent)
            cur_words += sw
    if cur:
        chunks.append(" ".join(cur))
    return chunks


class ItalianWsExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "table", "sup", "nav", "header", "footer"}
    SKIP_IDS = {"ws-data", "headertemplate", "footertemplate"}
    SKIP_CLASSES = (
        "mw-editsection",
        "noprint",
        "ws-noexport",
        "toc",
        "navbox",
        "headertemplate",
        "footertemplate",
        "reference",
        "mw-empty-elt",
        "pagenum",
        "numeroriga",
        "Riga",
    )
    VOID_TAGS = {"br", "hr", "img", "meta", "link", "input"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._skip_stack: list[str] = []
        self._in_p = 0
        self._buf: list[str] = []

    def _flush(self) -> None:
        txt = clean_text("".join(self._buf))
        self._buf = []
        if not txt or len(txt) < 12:
            return
        if any(bad in txt for bad in ("Wikisource", "CC BY-SA", "←", "→", "Esportato da Wikisource")):
            return
        if re.match(r"^(Indice|Capitolo\s+[IVXLC]+|\[?\d+\]?\.?)\s*$", txt, re.I):
            return
        self.blocks.append(txt)

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = ad.get("class", "")
        style = ad.get("style", "").lower()
        typeof = ad.get("typeof", "")
        elem_id = ad.get("id", "")
        is_void = tag in self.VOID_TAGS

        if self._skip_stack:
            if not is_void:
                self._skip_stack.append(tag)
            return

        if (
            tag in self.SKIP_TAGS
            or elem_id in self.SKIP_IDS
            or "mw:Extension/ref" in typeof
            or any(sc in cls for sc in self.SKIP_CLASSES)
            or "display:none" in style
        ):
            if not is_void:
                self._skip_stack.append(tag)
            return

        if tag == "p":
            if self._in_p == 0:
                self._buf = []
            self._in_p += 1
            return

        if is_void and tag == "br" and self._in_p > 0:
            self._buf.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if self._skip_stack[-1] == tag:
                self._skip_stack.pop()
            elif tag in self._skip_stack:
                while self._skip_stack and self._skip_stack.pop() != tag:
                    pass
            return

        if tag == "p" and self._in_p > 0:
            self._in_p -= 1
            if self._in_p == 0:
                self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_stack or self._in_p == 0:
            return
        self._buf.append(data)

    def finalize(self) -> None:
        if self._buf:
            self._flush()


def fetch_subpage(subpage: str) -> list[str]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", subpage)
    cpath = CACHE_DIR / f"{safe_name}.html"
    if cpath.exists() and cpath.stat().st_size > 200:
        html_str = cpath.read_text(encoding="utf-8")
    else:
        page_title = f"Il Saggiatore (Favaro)/{subpage}"
        enc = urllib.parse.quote(page_title, safe="")
        url = f"https://it.wikisource.org/api/rest_v1/page/html/{enc}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        backoffs = [4, 10, 20, 40]
        html_str = ""
        last_err: Exception | None = None
        for attempt in range(len(backoffs) + 1):
            try:
                raw = urllib.request.urlopen(req, timeout=30).read()
                html_str = raw.decode("utf-8", errors="replace")
                cpath.write_text(html_str, encoding="utf-8")
                time.sleep(0.85)
                break
            except urllib.error.HTTPError as exc:
                last_err = exc
                if exc.code in (429, 500, 502, 503, 504) and attempt < len(backoffs):
                    wait = backoffs[attempt]
                    print(f"  ⏳ HTTP {exc.code} em {subpage}, aguardando {wait}s…", flush=True)
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"Falha HTTP {exc.code} em {page_title}: {exc}") from exc
            except Exception as exc:
                last_err = exc
                if attempt < len(backoffs):
                    wait = backoffs[attempt]
                    print(f"  ⏳ Erro {type(exc).__name__} em {subpage}, aguardando {wait}s…", flush=True)
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"Falha em {page_title}: {last_err}") from exc

    parser = ItalianWsExtractor()
    parser.feed(html_str)
    parser.finalize()
    out: list[str] = []
    for b in parser.blocks:
        out.extend(split_long_paragraph(b, max_words=220, threshold_words=260))
    return out


def main() -> None:
    sections_out = []
    for sid, title_pt, subtitle_it, subpages in SECTIONS:
        paras: list[str] = []
        for sp in subpages:
            sp_paras = fetch_subpage(sp)
            if not sp_paras:
                print(f"  ⚠ Subpágina vazia: {sp}", flush=True)
                continue
            label = (
                "Dedicatória"
                if sp == "Dedica"
                else "Prefácio"
                if sp == "Prefazione"
                else f"Seção {sp}"
            )
            sp_paras[0] = f"[{label}] {sp_paras[0]}"
            paras.extend(sp_paras)
        print(f"  ✓ {sid:20} | {len(subpages):2} subpágs | {len(paras):3}p | {sum(len(x.split()) for x in paras):6}w", flush=True)
        sections_out.append(
            {
                "id": sid,
                "title": title_pt,
                "subtitle": subtitle_it,
                "paragraphs": paras,
            }
        )

    wc = sum(len(p.split()) for s in sections_out for p in s["paragraphs"])
    doc = {
        "slug": "o-ensaiador",
        "titlePt": "O Ensaiador",
        "titleOriginal": "Il Saggiatore (1623 · Edizione Nazionale Favaro)",
        "language": "it",
        "translator": "Galileu Galilei (original em italiano · Edizione Nazionale Favaro)",
        "license": "Domínio Público · Wikisource IT (Edizione Nazionale Favaro)",
        "sourceUrl": "https://it.wikisource.org/wiki/Il_Saggiatore_(Favaro)",
        "wordCount": wc,
        "sectionCount": len(sections_out),
        "sections": sections_out,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in sections_out)
    has_bad = any("\ufffd" in p for s in sections_out for p in s["paragraphs"])
    print(f"✓ {OUT_PATH.name} | {len(sections_out)} seções | {total_p}p | {wc}w | bad={has_bad}")


if __name__ == "__main__":
    main()

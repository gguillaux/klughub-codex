#!/usr/bin/env python3
"""Baixa e estrutura as 4 fontes primárias de Aristóteles (Grego Antigo · Perseus OCT)
e Baruch Spinoza (Latim · Wikisource LA) em data/sources/<slug>.json.

Uso:
    python3 -B scripts/fetch_aristotle_spinoza.py
"""

from __future__ import annotations

import hashlib
import html as html_mod
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "aristotle_spinoza"
OUT_DIR = ROOT / "data" / "sources"
NS = {"t": "http://www.tei-c.org/ns/1.0"}
UA = "KlughubCodex/1.0 (educational philosophy wiki)"


def download_bytes(url: str, cache_name: str) -> bytes:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cpath = CACHE_DIR / cache_name
    if cpath.exists() and cpath.stat().st_size > 200:
        return cpath.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last_err: Exception | None = None
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
            cpath.write_bytes(data)
            time.sleep(1.2)
            return data
        except Exception as exc:
            last_err = exc
            time.sleep(2.5 * attempt)
    raise RuntimeError(f"Falha ao baixar {url}: {last_err}")


def clean_text(text: str) -> str:
    s = html_mod.unescape(text)
    s = re.sub(r"\u00a0", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:·!?])", r"\1", s)
    return s


def local_tag(elem: ET.Element) -> str:
    return elem.tag.split("}")[-1]


def extract_aristotle_book_paras(book_div: ET.Element, min_words: int = 45, max_words: int = 230) -> list[str]:
    raw_chunks: list[str] = []
    cur_parts: list[str] = []
    cur_marker: str | None = None

    def flush() -> None:
        nonlocal cur_parts, cur_marker
        txt = clean_text(" ".join(cur_parts))
        if txt:
            raw_chunks.append(f"[{cur_marker}] {txt}" if cur_marker else txt)
        cur_parts = []
        cur_marker = None

    def walk(elem: ET.Element) -> None:
        nonlocal cur_marker
        tag = local_tag(elem)
        if tag in ("note", "head", "bibl"):
            return
        if tag == "milestone":
            unit = elem.attrib.get("unit", "")
            n = elem.attrib.get("n", "").strip()
            if unit in ("section", "bekker") and n:
                if cur_parts:
                    flush()
                cur_marker = n
            return
        if tag == "p":
            if cur_parts:
                flush()
            if elem.text:
                cur_parts.append(elem.text)
            for child in elem:
                walk(child)
                if child.tail:
                    cur_parts.append(child.tail)
            if cur_parts:
                flush()
            return
        if elem.text:
            cur_parts.append(elem.text)
        for child in elem:
            walk(child)
            if child.tail:
                cur_parts.append(child.tail)

    walk(book_div)
    if cur_parts:
        flush()

    chunks = [c for c in raw_chunks if c and not re.fullmatch(r"\[\d+[a-z]?\]", c)]
    merged: list[str] = []
    for c in chunks:
        wc = len(c.split())
        if not merged:
            merged.append(c)
            continue
        prev_wc = len(merged[-1].split())
        if (prev_wc < min_words or wc < 28) and (prev_wc + wc <= max_words):
            merged[-1] = f"{merged[-1]} {c}"
        else:
            merged.append(c)
    return merged


def parse_aristotle_work(
    slug: str,
    title_pt: str,
    title_orig: str,
    xml_url: str,
    cache_name: str,
    book_subtitles: dict[int, str],
) -> dict:
    raw = download_bytes(xml_url, cache_name)
    root = ET.fromstring(raw)
    body = root.find(".//t:body", NS)
    if body is None:
        raise ValueError(f"<body> não encontrado em {cache_name}")

    roman = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X"}
    sections: list[dict] = []
    for d in body.findall(".//t:div", NS):
        if d.attrib.get("type") == "textpart" and d.attrib.get("subtype") == "book":
            n_str = d.attrib.get("n", "")
            if not n_str.isdigit():
                continue
            n = int(n_str)
            paras = extract_aristotle_book_paras(d)
            if not paras:
                continue
            sections.append(
                {
                    "id": f"livro-{n}",
                    "title": f"Livro {roman.get(n, str(n))}",
                    "subtitle": book_subtitles.get(n, f"Livro {n}"),
                    "paragraphs": paras,
                }
            )

    if not sections:
        raise ValueError(f"Nenhum livro encontrado em {cache_name}")
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": "grc",
        "translator": "Immanuel Bekker / John Bywater / W. D. Ross (Perseus OCT)",
        "license": "Perseus Digital Library · CC BY-SA 4.0",
        "sourceUrl": xml_url,
        "greekSourceUrl": xml_url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }


class EthicaHtmlExtractor(HTMLParser):
    """Extrai 100% do texto latino de Spinoza (inclusive cabeçalhos geométricos em
    <div class="centertext"> e prosa solta em <span>/<i> fora de <p>)."""

    SKIP_TAGS = {"script", "style", "table", "sup", "nav"}
    SKIP_CLASSES = (
        "mw-editsection",
        "ws-noexport",
        "noprint",
        "toc",
        "navbox",
        "header-bar",
        "footertemplate",
        "printfooter",
        "pagenum",
        "catlinks",
        "references",
        "mw-references-wrap",
    )
    BREAK_TAGS = {"p", "div", "h1", "h2", "h3", "h4", "li", "blockquote", "br", "hr"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._skip_stack: list[str] = []
        self._buf: list[str] = []
        self._in_output = False
        self._output_depth = 0
        self._in_centertext = 0

    def _is_skipped_class(self, cls: str) -> bool:
        if not cls:
            return False
        tokens = set(cls.split())
        return any(sc in tokens for sc in self.SKIP_CLASSES)

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = ad.get("class", "")
        if self._skip_stack:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return
        if not self._in_output:
            if tag == "div" and "mw-parser-output" in cls.split():
                self._in_output = True
                self._output_depth = 1
            return
        if tag in self.SKIP_TAGS or self._is_skipped_class(cls):
            self._flush()
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return
        if tag == "div":
            self._output_depth += 1
            if "centertext" in cls.split():
                self._flush()
                self._in_centertext += 1
                return
        if tag in self.BREAK_TAGS:
            self._flush()

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if self._skip_stack[-1] == tag:
                self._skip_stack.pop()
            elif tag in self._skip_stack:
                while self._skip_stack and self._skip_stack.pop() != tag:
                    pass
            return
        if not self._in_output:
            return
        if tag in self.BREAK_TAGS:
            self._flush()
        if tag == "div":
            if self._in_centertext > 0:
                self._in_centertext -= 1
            self._output_depth -= 1
            if self._output_depth <= 0:
                self._flush()
                self._in_output = False

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not self._in_output:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._buf:
            return
        raw = "".join(self._buf)
        self._buf = []
        txt = clean_text(raw)
        if not txt or len(txt) < 2:
            return
        # Normaliza pequenos erros de OCR do Wikisource LA
        txt = re.sub(r"\bPROPOSITXO\b", "PROPOSITIO", txt)
        txt = re.sub(r"\bPRÆFATiO\b", "PRÆFATIO", txt)
        # Remove artefatos comuns de navegação/notas francesas Wikisource
        if "Wikisource" in txt or "CC BY-SA" in txt or "←" in txt or "→" in txt:
            return
        if txt.startswith("↑"):
            return
        if re.fullmatch(r"(Index|FINIS(\s+[A-ZÆŒ]+)*|Finis\s+(Secundæ|Tertiæ|Quartæ|Quintæ|Primæ)\s+Partis)", txt):
            return
        self.blocks.append(txt)


def wikisource_api(params: dict) -> dict:
    url = "https://la.wikisource.org/w/api.php?" + urllib.parse.urlencode({"format": "json", **params})
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    raw = download_bytes(url, f"ws_{digest}.json")
    return json.loads(raw.decode("utf-8"))


_MAJOR_ETHICA_HEAD = re.compile(
    r"^(PRÆFATIO|PRAEFATIO|DEFINITIONES|AXIOMATA|AXIOMA|POSTULATA|APPENDIX|"
    r"AFFECTUUM\s+DEFINITIONES|AFFECTUUM\s+GENERALIS\s+DEFINITIO|"
    r"PARS\s+(?:PRIMA|SECUNDA|TERTIA|QUARTA|QUINTA)|DE\s+DEO|"
    r"DE\s+NATURA\s+ET\s+ORIGINE\s+MENTIS|DE\s+ORIGINE\s+ET\s+NATURA\s+AFFECTUUM|"
    r"DE\s+SERVITUTE\s+HUMANA|SEU\s+DE\s+AFFECTUUM\s+VIRIBUS|"
    r"DE\s+POTENTIA\s+INTELLECTUS|SEU\s+DE\s+LIBERTATE\s+HUMANA|ETHICES)$",
    re.I,
)

_INLINE_ETHICA_HEAD = re.compile(
    r"^(PROPOSITIO\s+[IVXLC]+|DEMONSTRATIO|ALITER|COROLLARIUM(?:\s+[IVXLC0-9]+)?|"
    r"SCHOLIUM(?:\s+[IVXLC0-9]+)?|EXPLICATIO|LEMMA(?:\s+[IVXLC0-9]+)?|"
    r"AXIOMA(?:\s+[IVXLC0-9]+)?|POSTULATUM(?:\s+[IVXLC0-9]+)?|DEFINITIO(?:\s+[IVXLC0-9]+)?)\.?$",
    re.I,
)


def fetch_wikisource_page_paras(page_title: str) -> list[str]:
    data = wikisource_api({"action": "parse", "page": page_title, "prop": "text"})
    html_str = data["parse"]["text"]["*"]
    parser = EthicaHtmlExtractor()
    parser.feed(html_str)
    parser._flush()

    blocks = parser.blocks
    merged: list[str] = []
    i = 0
    while i < len(blocks):
        cur = blocks[i]
        cur_clean = cur.rstrip(".")
        if (
            i + 1 < len(blocks)
            and _INLINE_ETHICA_HEAD.fullmatch(cur_clean)
            and not _MAJOR_ETHICA_HEAD.fullmatch(blocks[i + 1].rstrip("."))
            and not _INLINE_ETHICA_HEAD.fullmatch(blocks[i + 1].rstrip("."))
        ):
            nxt = blocks[i + 1]
            # Evita juntar "DEFINITIO I" se for só marcador isolado; une com " — "
            merged.append(f"{cur_clean} — {nxt}")
            i += 2
        elif (
            i + 1 < len(blocks)
            and _INLINE_ETHICA_HEAD.fullmatch(cur_clean)
            and _INLINE_ETHICA_HEAD.fullmatch(blocks[i + 1].rstrip("."))
        ):
            # Ex: PROPOSITIO I seguido de DEMONSTRATIO (raro) ou mantém separado
            merged.append(cur_clean)
            i += 1
        elif (
            merged
            and cur in (",", ";", ".", ":", "?", "!")
        ):
            merged[-1] = f"{merged[-1]}{cur}"
            i += 1
        elif (
            merged
            and re.match(r"^(?:[a-zæœ]|[.,;:!?)\]])", cur)
            and len(cur) < 120
            and not _MAJOR_ETHICA_HEAD.fullmatch(merged[-1].rstrip("."))
        ):
            # Fragmento solto partido por <span>/<i>/pagenum no HTML (ex: "patet etiam ex Defin. 3")
            sep = "" if cur[0] in ".,;:!?)]" else " "
            merged[-1] = f"{merged[-1]}{sep}{cur}"
            i += 1
        else:
            merged.append(cur)
            i += 1
    return merged


def roman_to_int(r: str) -> int:
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    total = 0
    prev = 0
    for ch in reversed(r.upper()):
        v = vals.get(ch, 0)
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    return total


def build_spinoza_ethica() -> dict:
    pages = [
        ("pars-1-de-deo", "Pars I — De Deo", "De Deus, substância, atributos e necessidade eterna", "Ethica/Pars prima - De Deo"),
        ("pars-2-de-mente", "Pars II — De Natura et Origine Mentis", "Da mente, das ideias e do paralelismo mente–corpo", "Ethica/Pars secunda - De natura et origine mentis"),
        ("pars-3-de-affectibus", "Pars III — De Origine et Natura Affectuum", "Do conatus e da origem geométrica dos afetos", "Ethica/Pars tertia - De origine et natura affectuum"),
        ("pars-4-de-servitute", "Pars IV — De Servitute Humana", "Da força dos afetos e da servidão humana", "Ethica/Pars quarta - De servitute humana seu de affectuum viribus"),
        ("pars-5-de-libertate", "Pars V — De Potentia Intellectus", "Da potência do intelecto e da liberdade humana", "Ethica/Pars quinta - De potentia intellectus seu de libertate humana"),
    ]
    sections = []
    for sid, title, sub, ws_page in pages:
        paras = fetch_wikisource_page_paras(ws_page)
        sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": paras})
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "etica-spinoza",
        "titlePt": "Ética",
        "titleOriginal": "Ethica, ordine geometrico demonstrata (1677)",
        "language": "la",
        "translator": "Baruch Spinoza (texto original em latim)",
        "license": "Domínio Público · Wikisource LA",
        "sourceUrl": "https://la.wikisource.org/wiki/Ethica",
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }


def _strip_wiki_inline(txt: str) -> str:
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    txt = re.sub(r"<noinclude>.*?</noinclude>", "", txt, flags=re.S | re.I)
    txt = re.sub(r"</?(?:onlyinclude|includeonly|center|span|div|small|big|font|p|br|sup|sub|u|i|b)[^>]*>", " ", txt, flags=re.I)
    for _ in range(6):
        next_txt = re.sub(r"\{\{[^{}]*\}\}", "", txt)
        if next_txt == txt:
            break
        txt = next_txt
    txt = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"\[\[([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"'{2,5}", "", txt)
    txt = re.sub(r"^=+\s*(.*?)\s*=+$", r"\1", txt, flags=re.M)
    txt = re.sub(r"__[A-Z_]+__", "", txt)
    return clean_text(txt)


def _convert_wikitable_to_text(match: re.Match) -> str:
    body = match.group(0)
    lines = []
    cur_cells: list[str] = []
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line.startswith("{|") or line.startswith("|}"):
            if cur_cells:
                joined = " — ".join(c for c in cur_cells if c)
                if joined:
                    lines.append(joined)
                cur_cells = []
            continue
        if line.startswith("|-"):
            if cur_cells:
                joined = " — ".join(c for c in cur_cells if c)
                if joined:
                    lines.append(joined)
                cur_cells = []
            continue
        if line.startswith(("|", "!")):
            content = line[1:].strip()
            for cell in re.split(r"\|\||!!", content):
                # Descarta atributos de estilo wiki tipo width="90%" |
                if "|" in cell:
                    parts = cell.split("|", 1)
                    if re.search(r"(?:width|align|border|style|colspan|rowspan|valign|class)\s*=", parts[0], re.I):
                        cell = parts[1]
                cleaned = _strip_wiki_inline(cell)
                if cleaned:
                    cur_cells.append(cleaned)
    if cur_cells:
        joined = " — ".join(c for c in cur_cells if c)
        if joined:
            lines.append(joined)
    if not lines:
        return "\n\n"
    return "\n\n" + "\n\n".join(lines) + "\n\n"


_LATIN_ABBREVS = (
    "cap", "ex", "gr", "v", "vv", "p", "pp", "reg", "sam", "paral", "deut",
    "num", "gen", "exod", "lev", "jos", "jud", "c", "lib", "etc", "seq",
    "sqq", "sc", "vid", "cf", "i.e", "e.g", "adnot", "art", "prop", "def",
    "defin", "schol", "coroll", "dem", "esa", "jer", "ezech", "dan", "mat",
    "matt", "joh", "rom", "cor", "gal", "ephes", "phil", "heb", "petr",
    "jac", "prov", "eccl", "ps", "psalm", "chron", "esdr", "nehem",
)


def _is_latin_abbrev_end(text_before: str) -> bool:
    m = re.search(r"([A-Za-z]+|\b[IVXLC]{1,4}|[0-9]{1,2})\.$", text_before.strip())
    if not m:
        return False
    tok = m.group(1)
    if tok.lower() in _LATIN_ABBREVS:
        return True
    if len(tok) == 1 and tok.isalpha():
        return True
    if re.fullmatch(r"[IVXLC]+", tok):
        return True
    return False


def split_long_latin_para(para: str, target_words: int = 180, max_words: int = 260) -> list[str]:
    """Divide parágrafos latinos muito longos (>280w) em finais de frase seguros,
    preservando 100% das palavras exatamente."""
    if len(para.split()) <= 280:
        return [para]
    # Encontra posições candidatas de fim de frase
    candidates: list[int] = []
    for m in re.finditer(r"([.?!])\s+(?=[A-ZÆŒ])", para):
        before = para[: m.start() + 1]
        if m.group(1) == "." and _is_latin_abbrev_end(before):
            continue
        candidates.append(m.end())
    if not candidates:
        return [para]

    sentences: list[str] = []
    prev = 0
    for pos in candidates:
        seg = para[prev:pos].strip()
        if seg:
            sentences.append(seg)
        prev = pos
    tail = para[prev:].strip()
    if tail:
        sentences.append(tail)

    chunks: list[str] = []
    cur: list[str] = []
    cur_wc = 0
    for s in sentences:
        sw = len(s.split())
        if cur and cur_wc >= target_words and (cur_wc + sw > target_words + 20 or cur_wc >= max_words - 40):
            chunks.append(" ".join(cur))
            cur = [s]
            cur_wc = sw
        elif cur and cur_wc + sw > max_words:
            chunks.append(" ".join(cur))
            cur = [s]
            cur_wc = sw
        else:
            cur.append(s)
            cur_wc += sw
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def wikitext_to_paras(wikitext: str, chapter_label: str = "", adnotationes_out: list[str] | None = None) -> list[str]:
    """Converte wikitext do Wikisource LA em parágrafos latinos limpos, preservando
    wikitables (como cronologias do Caput IX) e coletando <ref> (Adnotationes)."""
    txt = wikitext
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    txt = re.sub(r"<noinclude>.*?</noinclude>", "", txt, flags=re.S | re.I)

    # Coleta <ref>...</ref> (Adnotationes autógrafas de Spinoza) antes de limpar
    def _handle_ref(m: re.Match) -> str:
        inner = m.group(1)
        cleaned = _strip_wiki_inline(inner)
        if not cleaned:
            return " "
        adn_m = re.search(r"Adnot(?:atio)?\.?\s*(\d+)", cleaned, re.I)
        if adnotationes_out is not None:
            # Remove prefixo duplicado tipo "Cf. Adnot. 1. — " se já vier com "Adnotatio 1"
            body = re.sub(r"^Cf\.\s*Adnot\.\s*\d+\.?\s*[—–-]?\s*", "", cleaned, flags=re.I).strip()
            if adn_m and not re.match(r"^Adnotatio\s+\d+", body, re.I):
                body = f"Adnotatio {adn_m.group(1)} — {body}"
            elif not adn_m and chapter_label:
                body = f"[{chapter_label}] {body}"
            adnotationes_out.append(body)
        if adn_m:
            return f" [Adnot. {adn_m.group(1)}]"
        return " "

    txt = re.sub(r"<ref[^>]*>(.*?)</ref>", _handle_ref, txt, flags=re.S | re.I)
    txt = re.sub(r"<ref[^>]*/?>", " ", txt, flags=re.I)

    # Converte wikitables em linhas de texto legíveis
    txt = re.sub(r"\{\|.*?\|\}", _convert_wikitable_to_text, txt, flags=re.S)

    txt = re.sub(r"</?(?:onlyinclude|includeonly|center|span|div|small|big|font|p|br)[^>]*>", "\n\n", txt, flags=re.I)
    # Remove templates {{...}} de forma iterativa (de dentro para fora)
    for _ in range(6):
        next_txt = re.sub(r"\{\{[^{}]*\}\}", "", txt)
        if next_txt == txt:
            break
        txt = next_txt
    # Desembrulha links [[alvo|texto]] -> texto ou [[texto]] -> texto
    txt = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"\[\[([^\]]+)\]\]", r"\1", txt)
    # Remove marcações de itálico/negrito e cabeçalhos wiki
    txt = re.sub(r"'{2,5}", "", txt)
    txt = re.sub(r"^=+\s*(.*?)\s*=+$", r"\1", txt, flags=re.M)
    txt = re.sub(r"__[A-Z_]+__", "", txt)
    txt = re.sub(r"^\s*[:*#]+\s*", "", txt, flags=re.M)

    paras: list[str] = []
    for block in re.split(r"\n{2,}", txt):
        cleaned = clean_text(block)
        if not cleaned or len(cleaned) < 2:
            continue
        if cleaned.startswith(("__", "{|", "|}", "|", "!")):
            continue
        # Ignora linhas curtíssimas isoladas que não sejam títulos ou dados tabulares
        if len(cleaned) < 12 and " — " not in cleaned and not re.fullmatch(r"(Annos|[0-9]+)", cleaned):
            continue
        for chunk in split_long_latin_para(cleaned):
            paras.append(chunk)
    return paras


def build_spinoza_ttp() -> dict:
    roman_order = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]
    titles = ["Tractatus theologico-politicus/Praefatio"] + [f"Tractatus theologico-politicus/Caput {r}" for r in roman_order]
    url = "https://la.wikisource.org/w/api.php?" + urllib.parse.urlencode(
        {
            "format": "json",
            "action": "query",
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "titles": "|".join(titles),
        }
    )
    req = urllib.request.Request(url, headers={"User-Agent": "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"})
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / "spinoza_ttp_batch.json"
    if not cache_file.exists():
        cache_file.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    data = json.loads(cache_file.read_text(encoding="utf-8"))
    by_title = {}
    for page in data["query"]["pages"].values():
        t = page.get("title", "")
        revs = page.get("revisions") or []
        if revs:
            by_title[t] = revs[0].get("slots", {}).get("main", {}).get("*", "")

    cap_subtitles = {
        "I": "De Prophetia (Da profecia)",
        "II": "De Prophetis (Dos profetas)",
        "III": "De Hebraeorum vocatione (Da vocação dos hebreus)",
        "IV": "De lege divina (Da lei divina)",
        "V": "De caeremoniis (Das cerimônias e das histórias sagradas)",
        "VI": "De miraculis (Dos milagres)",
        "VII": "De interpretatione Scripturae (Da interpretação da Escritura)",
        "VIII": "Dos livros do Antigo Testamento",
        "IX": "Notas históricas sobre os livros bíblicos",
        "X": "Continuação do exame histórico dos livros",
        "XI": "Da função dos apóstolos",
        "XII": "Do verdadeiro original da lei divina",
        "XIII": "O que a Escritura ensina: obediência e justiça",
        "XIV": "O que é a fé e a separação entre fé e filosofia",
        "XV": "Nem a teologia serve à razão nem a razão à teologia",
        "XVI": "De fundamentis reipublicae (Direito natural e democracia)",
        "XVII": "Das leis da república dos hebreus",
        "XVIII": "Lições políticas da história dos hebreus",
        "XIX": "O direito em matéria sagrada pertence ao poder soberano",
        "XX": "Liberdade de pensar e expressar na república livre",
    }

    adnotationes: list[str] = []
    sections = []
    pref_wt = by_title.get("Tractatus theologico-politicus/Praefatio", "")
    if pref_wt:
        pp = wikitext_to_paras(pref_wt, chapter_label="Praefatio", adnotationes_out=adnotationes)
        if pp:
            sections.append(
                {
                    "id": "praefatio",
                    "title": "Praefatio (Prefácio)",
                    "subtitle": "Do medo, da superstição e do propósito da obra",
                    "paragraphs": pp,
                }
            )
    for rom in roman_order:
        wt = by_title.get(f"Tractatus theologico-politicus/Caput {rom}", "")
        if not wt:
            continue
        paras = wikitext_to_paras(wt, chapter_label=f"Caput {rom}", adnotationes_out=adnotationes)
        if not paras:
            continue
        sections.append(
            {
                "id": f"caput-{roman_to_int(rom)}",
                "title": f"Caput {rom}",
                "subtitle": cap_subtitles.get(rom, f"Capítulo {rom}"),
                "paragraphs": paras,
            }
        )

    if adnotationes:
        adn_paras: list[str] = []
        for a in adnotationes:
            for chunk in split_long_latin_para(a):
                adn_paras.append(chunk)
        sections.append(
            {
                "id": "adnotationes",
                "title": "Adnotationes",
                "subtitle": "Anotações autógrafas de Spinoza ao Tratado Teológico-Político",
                "paragraphs": adn_paras,
            }
        )

    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "tratado-teologico-politico",
        "titlePt": "Tratado Teológico-Político",
        "titleOriginal": "Tractatus theologico-politicus (1670)",
        "language": "la",
        "translator": "Baruch Spinoza (texto original em latim)",
        "license": "Domínio Público · Wikisource LA",
        "sourceUrl": "https://la.wikisource.org/wiki/Tractatus_theologico-politicus",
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
    print(f"✓ {out.name:36} | {doc['language']:3} | {len(doc['sections']):2} seções | {total_p:4}p | {doc['wordCount']:6}w | bad={has_bad}")


def main() -> None:
    print("→ Aristóteles · Ética a Nicômaco (Perseus OCT, Grego Antigo)...")
    save(
        parse_aristotle_work(
            "etica-a-nicomaco",
            "Ética a Nicômaco",
            "Ἠθικὰ Νικομάχεια (Nicomachean Ethics)",
            "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg010/tlg0086.tlg010.perseus-grc2.xml",
            "aristotle_en.xml",
            {
                1: "O sumo bem e a eudaimonia (1094a–1103a)",
                2: "A virtude ética e a justa medida — mesótes (1103a–1109b)",
                3: "Ação voluntária, escolha, coragem e temperança (1109b–1119b)",
                4: "Generosidade, magnanimidade e virtudes sociais (1119b–1128b)",
                5: "A justiça distributiva, corretiva e a equidade (1129a–1138b)",
                6: "As virtudes intelectuais e a phrónesis (1138b–1145a)",
                7: "Incontinência (akrasía) e prazer (1145a–1154b)",
                8: "A amizade (philía) e suas três espécies (1155a–1163b)",
                9: "Reciprocidade, amor próprio e necessidade dos amigos (1163b–1172a)",
                10: "Prazer, contemplação (theoría) e passagem à Política (1172a–1181b)",
            },
        )
    )

    print("→ Aristóteles · Política (Perseus OCT, Grego Antigo)...")
    save(
        parse_aristotle_work(
            "politica-aristoteles",
            "Política",
            "Πολιτικά (Politics)",
            "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg035/tlg0086.tlg035.perseus-grc2.xml",
            "aristotle_pol.xml",
            {
                1: "A pólis, o zoon politikon e a economia doméstica (1252a–1260b)",
                2: "Crítica às constituições ideais de Platão e outros (1260b–1274b)",
                3: "Definição de cidadão e classificação dos regimes (1274b–1288b)",
                4: "Espécies de democracia, oligarquia e a politeia da classe média (1288b–1301a)",
                5: "Causas das revoluções (stásis) e preservação dos regimes (1301a–1316b)",
                6: "Organização prática das democracias e oligarquias (1316b–1323a)",
                7: "A melhor constituição e o fim da cidade feliz (1323a–1337a)",
                8: "Educação pública, ginástica e música na pólis (1337a–1342b)",
            },
        )
    )

    print("→ Spinoza · Ética (Wikisource LA, Latim)...")
    save(build_spinoza_ethica())

    print("→ Spinoza · Tratado Teológico-Político (Wikisource LA, Latim)...")
    save(build_spinoza_ttp())


if __name__ == "__main__":
    main()

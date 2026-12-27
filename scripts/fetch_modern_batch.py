#!/usr/bin/env python3
"""Baixa e estrutura as 12 fontes primárias dos 5 filósofos promovidos da pipeline:
- Thomas Hobbes (EN): leviata (Gutenberg #3207), do-cidadao (Wikisource EN)
- John Locke (EN): segundo-tratado-sobre-o-governo (#7370), ensaio-entendimento-humano (#10615+#10616), carta-acerca-da-tolerancia (Wikisource EN)
- David Hume (EN): investigacao-entendimento-humano (#9662), tratado-natureza-humana (#4705), dialogos-religiao-natural (#4583)
- Nicolau Maquiavel (IT): o-principe (Wikisource IT), a-arte-da-guerra (Wikisource IT)
- Galileu Galilei (LA/IT): o-mensageiro-das-estrelas (Wikisource LA), dialogo-dois-sistemas (Wikisource IT)

Uso:
    python3 -B scripts/fetch_modern_batch.py
"""

from __future__ import annotations

import hashlib
import html as html_mod
import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "modern_batch"
OUT_DIR = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"


def clean_text(text: str) -> str:
    s = html_mod.unescape(text)
    s = re.sub(r"\u00a0", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s


def split_long_para(para: str, target_words: int = 190, max_words: int = 280) -> list[str]:
    if len(para.split()) <= max_words:
        return [para]
    candidates = [m.end() for m in re.finditer(r"([.?!])\s+(?=[A-ZÀ-ÖØ-Ý«“\"])", para)]
    if not candidates:
        return [para]
    sents: list[str] = []
    prev = 0
    for pos in candidates:
        seg = para[prev:pos].strip()
        if seg:
            sents.append(seg)
        prev = pos
    tail = para[prev:].strip()
    if tail:
        sents.append(tail)

    chunks: list[str] = []
    cur: list[str] = []
    cw = 0
    for s in sents:
        sw = len(s.split())
        if cur and cw >= target_words and cw + sw > max_words:
            chunks.append(" ".join(cur))
            cur = [s]
            cw = sw
        elif cur and cw + sw > max_words + 60:
            chunks.append(" ".join(cur))
            cur = [s]
            cw = sw
        else:
            cur.append(s)
            cw += sw
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def download_cached(url: str, cache_name: str, delay: float = 0.35) -> bytes:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cpath = CACHE_DIR / cache_name
    if cpath.exists() and cpath.stat().st_size > 200:
        return cpath.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last_err: Exception | None = None
    for attempt in range(1, 5):
        try:
            with urllib.request.urlopen(req, timeout=35) as resp:
                data = resp.read()
            cpath.write_bytes(data)
            if delay > 0:
                time.sleep(delay)
            return data
        except Exception as exc:
            last_err = exc
            time.sleep(2.0 * attempt)
    raise RuntimeError(f"Falha ao baixar {url}: {last_err}")


def fetch_gutenberg_body(gid: int) -> str:
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    raw = download_cached(url, f"pg{gid}.txt", delay=0.5)
    txt = raw.decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    m_start = re.search(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", txt, re.I)
    if m_start:
        txt = txt[m_start.end() :]
    m_end = re.search(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", txt, re.I)
    if m_end:
        txt = txt[: m_end.start()]
    return txt.strip()


def text_to_paras(block: str, min_len: int = 8) -> list[str]:
    paras: list[str] = []
    for raw_p in re.split(r"\n\s*\n+", block):
        # Remove linhas puramente decorativas / ilustrações
        lines = [ln.strip() for ln in raw_p.splitlines() if ln.strip()]
        if not lines:
            continue
        p = clean_text(" ".join(lines))
        if len(p) < min_len:
            continue
        if p.startswith(("Produced by", "Transcriber's Note", "Transcribed from", "E-text prepared")):
            continue
        if re.fullmatch(r"[-_=*#.\s]+", p):
            continue
        if re.fullmatch(r"\[?\d+\]?", p):
            continue
        for ch in split_long_para(p):
            paras.append(ch)
    return paras


def slice_by_markers(text: str, markers: list[tuple[str, str, str, str]], search_from_marker: str | None = None) -> list[dict]:
    """Segmenta texto Gutenberg usando regex de início de seção (em ordem)."""
    base_pos = 0
    if search_from_marker:
        mb = re.search(search_from_marker, text, re.I | re.M)
        if mb:
            base_pos = mb.start()

    positions: list[tuple[int, str, str, str]] = []
    cur = base_pos
    for sid, title, subtitle, pat in markers:
        m = re.search(pat, text[cur:], re.M)
        if not m:
            m = re.search(pat, text[cur:], re.M | re.I)
        if not m:
            raise ValueError(f"Marcador não encontrado após pos {cur}: {sid} ({pat})")
        pos = cur + m.start()
        positions.append((pos, sid, title, subtitle))
        cur = pos + max(1, len(m.group(0)))

    sections: list[dict] = []
    for idx, (pos, sid, title, subtitle) in enumerate(positions):
        end = positions[idx + 1][0] if idx + 1 < len(positions) else len(text)
        paras = text_to_paras(text[pos:end])
        if paras:
            sections.append({"id": sid, "title": title, "subtitle": subtitle, "paragraphs": paras})
    return sections


class ParsoidHtmlExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "table", "sup", "nav", "header", "footer"}
    SKIP_CLASSES = (
        "mw-editsection",
        "ws-noexport",
        "noprint",
        "toc",
        "navbox",
        "headertemplate",
        "footertemplate",
        "reference",
        "mw-empty-elt",
        "bandeau-niveau-information",
        "numerotation",
        "pagenum",
        "prp-pagequality",
        "mw-references-wrap",
        "printfooter",
        "catlinks",
    )
    BLOCK_TAGS = {"p", "h2", "h3", "h4"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._skip_stack: list[str] = []
        self._capture: str | None = None
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = ad.get("class", "")
        typeof = ad.get("typeof", "")
        is_void = tag in ("br", "hr", "img", "meta", "link", "input")

        if self._skip_stack:
            if not is_void:
                self._skip_stack.append(tag)
            return

        if (
            tag in self.SKIP_TAGS
            or "mw:Extension/ref" in typeof
            or any(sc in cls for sc in self.SKIP_CLASSES)
            or "display:none" in ad.get("style", "").lower()
            or "display: none" in ad.get("style", "").lower()
        ):
            if not is_void:
                self._skip_stack.append(tag)
            return

        if tag in self.BLOCK_TAGS:
            self._flush()
            self._capture = tag
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if self._skip_stack[-1] == tag:
                self._skip_stack.pop()
            elif tag in self._skip_stack:
                while self._skip_stack and self._skip_stack.pop() != tag:
                    pass
            return
        if tag == self._capture:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not self._capture:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._capture:
            return
        txt = clean_text("".join(self._buf))
        self._capture = None
        self._buf = []
        if not txt or len(txt) < 12:
            return
        if txt.startswith("↑"):
            return
        if any(bad in txt for bad in ("Wikisource", "CC BY-SA", "←", "→", "Public domain", "pubblico dominio")):
            return
        if re.fullmatch(r"(Table des matières|Index|Contents|Indice|Capitolo\s+[IVXLC0-9]+|Libro\s+\w+)", txt, re.I):
            return
        for ch in split_long_para(txt):
            self.blocks.append(ch)


def fetch_ws_rest_paras(lang: str, page_title: str) -> list[str]:
    digest = hashlib.sha1(f"{lang}:{page_title}".encode("utf-8")).hexdigest()[:16]
    enc = urllib.parse.quote(page_title.replace(" ", "_"), safe="")
    url = f"https://{lang}.wikisource.org/api/rest_v1/page/html/{enc}"
    raw = download_cached(url, f"ws_{lang}_{digest}.html", delay=0.35)
    html_str = raw.decode("utf-8", errors="replace")
    parser = ParsoidHtmlExtractor()
    parser.feed(html_str)
    parser._flush()
    return parser.blocks


def ws_list_subpages(lang: str, title: str) -> list[str]:
    api = f"https://{lang}.wikisource.org/w/api.php?" + urllib.parse.urlencode(
        {"format": "json", "action": "query", "titles": title, "prop": "links", "pllimit": 100}
    )
    digest = hashlib.sha1(api.encode("utf-8")).hexdigest()[:12]
    data = json.loads(download_cached(api, f"links_{lang}_{digest}.json", delay=0.25).decode("utf-8"))
    page = next(iter(data["query"]["pages"].values()))
    prefix = page.get("title", title) + "/"
    return [l["title"] for l in page.get("links", []) if l["title"].startswith(prefix)]


def save(doc: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{doc['slug']}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in doc["sections"])
    has_bad = any("\ufffd" in p for s in doc["sections"] for p in s["paragraphs"])
    print(f"✓ {out.name:38} | {doc['language']:3} | {len(doc['sections']):2} seções | {total_p:4}p | {doc['wordCount']:6}w | bad={has_bad}")


def make_doc(slug: str, title_pt: str, title_orig: str, lang: str, translator: str, license_str: str, source_url: str, sections: list[dict], gutenberg_id: int | None = None) -> dict:
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": lang,
        "translator": translator,
        "license": license_str,
        "sourceUrl": source_url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    if gutenberg_id:
        doc["gutenbergId"] = gutenberg_id
        doc["gutenbergUrl"] = f"https://www.gutenberg.org/ebooks/{gutenberg_id}"
    return doc


# ---------- 1. HOBBES ----------
def build_leviata() -> dict:
    txt = fetch_gutenberg_body(3207)
    sections = slice_by_markers(
        txt,
        [
            ("introducao", "Introduction", "O Estado como Homem Artificial", r"^THE INTRODUCTION\s*$"),
            ("parte-1-of-man", "Part I — Of Man", "Sensação, paixões, estado de natureza e leis naturais", r"^PART I\.?\s*\n+OF MAN\s*$"),
            ("parte-2-of-commonwealth", "Part II — Of Commonwealth", "Contrato social, soberania e liberdade dos súditos", r"^PART II\.?\s*\n+OF COMMON-?WEALTH\s*$"),
            ("parte-3-christian-commonwealth", "Part III — Of a Christian Commonwealth", "Igreja, Escritura e autoridade soberana", r"^PART III\.?\s*\n+OF A CHRISTIAN COMMON-?WEALTH\s*$"),
            ("parte-4-kingdom-of-darkness", "Part IV — Of the Kingdom of Darkness", "Crítica à escolástica e aos erros teológicos", r"^PART IV\.?\s*\n+OF THE KINGDOME OF DARKNESSE\s*$"),
            ("review-and-conclusion", "A Review, and Conclusion", "Síntese e justificação do contrato civil", r"^A REVIEW,?\s+AND CONCLUSION\s*$"),
        ],
        search_from_marker=r"^THE INTRODUCTION\s*$",
    )
    return make_doc(
        "leviata",
        "Leviatã",
        "Leviathan, or The Matter, Forme and Power of a Common-Wealth (1651)",
        "en",
        "Thomas Hobbes (texto original em inglês, 1651)",
        "Domínio Público · Project Gutenberg #3207",
        "https://www.gutenberg.org/ebooks/3207",
        sections,
        gutenberg_id=3207,
    )


def build_do_cidadao() -> dict:
    base = "Philosophicall Rudiments Concerning Government and Society"
    subs = ws_list_subpages("en", base)
    # Ordena: Authors Preface + Chapter I..XVIII
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII"]
    ch_subs = {
        "I": "Do estado dos homens fora da sociedade civil",
        "II": "Da lei de natureza acerca dos contratos",
        "III": "Das demais leis de natureza",
        "IV": "Que a lei de natureza é lei divina",
        "V": "Das causas e da geração de uma cidade",
        "VI": "Do direito do soberano sobre os súditos",
        "VII": "Das três espécies de governo",
        "VIII": "Do direito dos senhores sobre os servos",
        "IX": "Do direito dos pais sobre os filhos",
        "X": "Comparação entre os três regimes de governo",
        "XI": "Passagens da Escritura sobre o direito do governo",
        "XII": "Das causas internas que dissolvem uma cidade",
        "XIII": "Dos deveres daqueles que exercem o poder supremo",
        "XIV": "Das leis e dos pecados",
        "XV": "Do reino de Deus pela natureza",
        "XVI": "Do reino de Deus pelo antigo pacto",
        "XVII": "Do reino de Deus pelo novo pacto",
        "XVIII": "Do que é necessário para entrar no Reino dos Céus",
    }
    sections = []
    pref_title = f"{base}/Authors Preface"
    if pref_title in subs:
        pp = fetch_ws_rest_paras("en", pref_title)
        if pp:
            sections.append({"id": "prefacio", "title": "Author's Preface", "subtitle": "A célebre máxima homo homini lupus e o método civil", "paragraphs": pp})
    for idx, r in enumerate(roman, 1):
        t = f"{base}/Chapter {r}"
        if t not in subs:
            continue
        pp = fetch_ws_rest_paras("en", t)
        if pp:
            sections.append({"id": f"cap-{idx}", "title": f"Chapter {r}", "subtitle": ch_subs.get(r, ""), "paragraphs": pp})
    return make_doc(
        "do-cidadao",
        "Do Cidadão",
        "De Cive / Philosophicall Rudiments Concerning Government and Society (1642/1651)",
        "en",
        "Thomas Hobbes (tradução inglesa histórica em domínio público)",
        "Domínio Público · Wikisource EN",
        "https://en.wikisource.org/wiki/Philosophicall_Rudiments_Concerning_Government_and_Society",
        sections,
    )


# ---------- 2. LOCKE ----------
def build_segundo_tratado() -> dict:
    txt = fetch_gutenberg_body(7370)
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX"]
    subs = {
        "I": "Introdução e crítica a Filmer",
        "II": "Do estado de natureza",
        "III": "Do estado de guerra",
        "IV": "Da escravidão",
        "V": "Da propriedade e do trabalho",
        "VI": "Do poder paterno",
        "VII": "Da sociedade política ou civil",
        "VIII": "Do início das sociedades políticas",
        "IX": "Dos fins da sociedade política e do governo",
        "X": "Das formas de comunidade política",
        "XI": "Da extensão do poder legislativo",
        "XII": "Dos poderes legislativo, executivo e federativo",
        "XIII": "Da subordinação dos poderes",
        "XIV": "Da prerrogativa",
        "XV": "Dos poderes paterno, político e despótico",
        "XVI": "Da conquista",
        "XVII": "Da usurpação",
        "XVIII": "Da tirania",
        "XIX": "Da dissolução do governo",
    }
    # Pula sumário inicial buscando o início do corpo (CHAPTER I. após "SECOND TREATISE OF GOVERNMENT")
    m_start = re.search(r"SECOND TREATISE OF GOVERNMENT", txt)
    body = txt[m_start.start() :] if m_start else txt
    markers = [(f"cap-{i}", f"Chapter {r}", subs[r], rf"^CHAPTER\.\s*{r}\.\s*$") for i, r in enumerate(roman, 1)]
    sections = slice_by_markers(body, markers)
    return make_doc(
        "segundo-tratado-sobre-o-governo",
        "Segundo Tratado sobre o Governo Civil",
        "Second Treatise of Government (1689)",
        "en",
        "John Locke (texto original em inglês, 1689)",
        "Domínio Público · Project Gutenberg #7370",
        "https://www.gutenberg.org/ebooks/7370",
        sections,
        gutenberg_id=7370,
    )


def build_ensaio_locke() -> dict:
    t1 = fetch_gutenberg_body(10615)
    t2 = fetch_gutenberg_body(10616)
    m_b1 = list(re.finditer(r"^BOOK I\s+NEITHER PRINCIPLES NOR IDEAS ARE INNATE\s*$", t1, re.M))
    start_1 = m_b1[-1].start() if m_b1 else 0
    s1 = slice_by_markers(
        t1[start_1:],
        [
            ("livro-1", "Book I — Neither Principles nor Ideas Are Innate", "Introdução e crítica às ideias inatas", r"^BOOK I\s+NEITHER PRINCIPLES NOR IDEAS ARE INNATE\s*$"),
            ("livro-2", "Book II — Of Ideas", "Tábula rasa, sensação, reflexão, qualidades e identidade", r"^BOOK II\s+OF IDEAS\s*$"),
        ],
    )
    m_b3 = list(re.finditer(r"^BOOK III\.\s+OF WORDS\.\s*$", t2, re.M))
    start_2 = m_b3[-1].start() if m_b3 else 0
    s2 = slice_by_markers(
        t2[start_2:],
        [
            ("livro-3", "Book III — Of Words", "Linguagem, ideias gerais e abuso das palavras", r"^BOOK III\.\s+OF WORDS\.\s*$"),
            ("livro-4", "Book IV — Of Knowledge and Probability", "Graus do conhecimento, razão e fé", r"^BOOK IV\.\s+OF KNOWLEDGE AND PROBABILITY\.\s*$"),
        ],
    )
    return make_doc(
        "ensaio-entendimento-humano",
        "Ensaio acerca do Entendimento Humano",
        "An Essay Concerning Human Understanding (1689)",
        "en",
        "John Locke (texto original em inglês, 1689)",
        "Domínio Público · Project Gutenberg #10615 / #10616",
        "https://www.gutenberg.org/ebooks/10615",
        s1 + s2,
        gutenberg_id=10615,
    )


def build_carta_tolerancia() -> dict:
    paras = fetch_ws_rest_paras("en", "A Letter Concerning Toleration")
    # Remove cabeçalhos vazios/redundantes e divide em 4 partes naturais proporcionais por argumento
    clean_p = [p for p in paras if len(p) > 20]
    n = len(clean_p)
    cuts = [0, n // 4, n // 2, (3 * n) // 4, n]
    labels = [
        ("parte-1", "Parte I — Separação entre Igreja e Estado", "Fronteiras entre a magistratura civil e a salvação da alma"),
        ("parte-2", "Parte II — O que é uma Igreja Livre", "Associação voluntária e limites da disciplina espiritual"),
        ("parte-3", "Parte III — Deveres de Tolerância e Paz Civil", "Reciprocidade entre religiões e inutilidade da coerção"),
        ("parte-4", "Parte IV — Limites da Tolerância e Conclusão", "Autoridade civil, liberdade de consciência e concórdia"),
    ]
    sections = [
        {"id": sid, "title": title, "subtitle": sub, "paragraphs": clean_p[cuts[i] : cuts[i + 1]]}
        for i, (sid, title, sub) in enumerate(labels)
    ]
    return make_doc(
        "carta-acerca-da-tolerancia",
        "Carta acerca da Tolerância",
        "A Letter Concerning Toleration (1689)",
        "en",
        "John Locke / trad. William Popple (1689)",
        "Domínio Público · Wikisource EN",
        "https://en.wikisource.org/wiki/A_Letter_Concerning_Toleration",
        sections,
    )


# ---------- 3. HUME ----------
def build_investigacao_hume() -> dict:
    txt = fetch_gutenberg_body(9662)
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
    subs = {
        "I": "Das diferentes espécies de filosofia",
        "II": "Da origem das ideias (impressões × ideias)",
        "III": "Da associação de ideias",
        "IV": "Dúvidas céticas (Forquilha de Hume)",
        "V": "Solução cética (hábito e costume)",
        "VI": "Da probabilidade",
        "VII": "Da ideia de conexão necessária",
        "VIII": "Da liberdade e da necessidade",
        "IX": "Da razão dos animais",
        "X": "Dos milagres",
        "XI": "Da providência particular e de um estado futuro",
        "XII": "Da filosofia acadêmica ou cética",
    }
    # Começa após a lista de conteúdo procurando "SECTION I.\n\nOF THE DIFFERENT SPECIES"
    m_start = re.search(r"SECTION I\.?\s*\n+OF THE DIFFERENT SPECIES", txt, re.I)
    body = txt[m_start.start() :] if m_start else txt
    markers = [(f"sec-{i}", f"Section {r}", subs[r], rf"^SECTION {r}\.?\s*$") for i, r in enumerate(roman, 1)]
    sections = slice_by_markers(body, markers)
    return make_doc(
        "investigacao-entendimento-humano",
        "Investigação sobre o Entendimento Humano",
        "An Enquiry Concerning Human Understanding (1748)",
        "en",
        "David Hume (texto original em inglês, 1748)",
        "Domínio Público · Project Gutenberg #9662",
        "https://www.gutenberg.org/ebooks/9662",
        sections,
        gutenberg_id=9662,
    )


def build_tratado_hume() -> dict:
    txt = fetch_gutenberg_body(4705)
    # Remove TOC inicial indo até o segundo "INTRODUCTION" ou "BOOK I" seguido de texto
    m_intro = list(re.finditer(r"^INTRODUCTION\.?\s*$", txt, re.M))
    start_pos = m_intro[-1].start() if m_intro else 0
    body = txt[start_pos:]
    sections = slice_by_markers(
        body,
        [
            ("introducao", "Introduction", "O projeto de uma ciência da natureza humana", r"^INTRODUCTION\.?\s*$"),
            ("livro-1", "Book I — Of the Understanding", "Impressões, causalidade, ceticismo e identidade pessoal", r"^BOOK I\.\s+OF THE UNDERSTANDING\s*$"),
            ("livro-2", "Book II — Of the Passions", "Orgulho, humildade, simpatia e a razão escrava das paixões", r"^BOOK II\s+OF THE PASSIONS\s*$"),
            ("livro-3", "Book III — Of Morals", "Sentimento moral, virtude, justiça e a guilhotina ser/dever-ser", r"^BOOK III\s+OF MORALS\s*$"),
            ("apendice", "Appendix", "Revisão célebre sobre a identidade pessoal (feixe de percepções)", r"^\s*APPENDIX\s*$"),
        ],
    )
    return make_doc(
        "tratado-natureza-humana",
        "Tratado da Natureza Humana",
        "A Treatise of Human Nature (1739–1740)",
        "en",
        "David Hume (texto original em inglês, 1739–1740)",
        "Domínio Público · Project Gutenberg #4705",
        "https://www.gutenberg.org/ebooks/4705",
        sections,
        gutenberg_id=4705,
    )


def build_dialogos_hume() -> dict:
    txt = fetch_gutenberg_body(4583)
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
    m_start = re.search(r"^PAMPHILUS TO HERMIPPUS\s*$", txt, re.M)
    body = txt[m_start.start() :] if m_start else txt
    markers = [("intro", "Pamphilus to Hermippus", "Abertura dos Diálogos", r"^PAMPHILUS TO HERMIPPUS\s*$")] + [
        (f"parte-{i}", f"Part {r}", f"Diálogos sobre a Religião Natural — Parte {r}", rf"^PART {i}\s*$")
        for i, r in enumerate(roman, 1)
    ]
    sections = slice_by_markers(body, markers)
    return make_doc(
        "dialogos-religiao-natural",
        "Diálogos sobre a Religião Natural",
        "Dialogues Concerning Natural Religion (1779)",
        "en",
        "David Hume (texto original em inglês, 1779)",
        "Domínio Público · Project Gutenberg #4583",
        "https://www.gutenberg.org/ebooks/4583",
        sections,
        gutenberg_id=4583,
    )


# ---------- 4. MAQUIAVEL ----------
def build_o_principe() -> dict:
    base = "Il Principe"
    subs = ws_list_subpages("it", base)
    roman = [
        "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
        "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX",
        "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI",
    ]
    ch_subs = {
        "I": "Quantas espécies de principados existem",
        "VI": "Dos principados novos adquiridos com armas próprias e virtù",
        "XV": "A verità effettuale contra repúblicas imaginadas",
        "XVII": "Da crueldade e da clemência: ser temido ou amado",
        "XVIII": "A raposa e o leão: como os príncipes devem manter a palavra",
        "XXV": "Quanto pode a fortuna nas coisas humanas e como resistir-lhe",
        "XXVI": "Exortação a libertar a Itália dos bárbaros",
    }
    sections = []
    # Verifica se há dedicatória
    for s in subs:
        if "dedica" in s.lower() or "magnific" in s.lower():
            pp = fetch_ws_rest_paras("it", s)
            if pp:
                sections.append({"id": "dedica", "title": "Dedica", "subtitle": "A Lorenzo de' Medici", "paragraphs": pp})
            break
    for idx, r in enumerate(roman, 1):
        t = f"{base}/Capitolo {r}"
        if t not in subs:
            continue
        pp = fetch_ws_rest_paras("it", t)
        if pp:
            sections.append({"id": f"cap-{idx}", "title": f"Capitolo {r}", "subtitle": ch_subs.get(r, f"O Príncipe — Capítulo {r}"), "paragraphs": pp})
    return make_doc(
        "o-principe",
        "O Príncipe",
        "Il Principe (1513/1532)",
        "it",
        "Nicolau Maquiavel (texto original em italiano)",
        "Domínio Público · Wikisource IT",
        "https://it.wikisource.org/wiki/Il_Principe",
        sections,
    )


def build_a_arte_da_guerra() -> dict:
    base = "Dell'arte della guerra"
    parts = [
        ("proemio", "Proemio", "O vínculo entre a vida civil e a defesa armada da república", f"{base}/Proemio"),
        ("livro-1", "Libro primo", "Escolha dos soldados e milícias próprias", f"{base}/Libro primo"),
        ("livro-2", "Libro secondo", "Armamento, infantaria e disciplina", f"{base}/Libro secondo"),
        ("livro-3", "Libro terzo", "Ordem de batalha e combate", f"{base}/Libro terzo"),
        ("livro-4", "Libro quarto", "Estratégia e terreno", f"{base}/Libro quarto"),
        ("livro-5", "Libro quinto", "Marcha e logística", f"{base}/Libro quinto"),
        ("livro-6", "Libro sesto", "Acampamento e fortificação", f"{base}/Libro sesto"),
        ("livro-7", "Libro settimo", "Defesa de cidades e regras gerais", f"{base}/Libro settimo"),
    ]
    sections = []
    for sid, title, sub, ws_t in parts:
        pp = fetch_ws_rest_paras("it", ws_t)
        if pp:
            sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": pp})
    return make_doc(
        "a-arte-da-guerra",
        "A Arte da Guerra",
        "Dell'arte della guerra (1521)",
        "it",
        "Nicolau Maquiavel (texto original em italiano)",
        "Domínio Público · Wikisource IT",
        "https://it.wikisource.org/wiki/Dell%27arte_della_guerra",
        sections,
    )


# ---------- 5. GALILEU ----------
def build_sidereus_nuncius() -> dict:
    paras = fetch_ws_rest_paras("la", "Sidereus Nuncius")
    clean_p = [p for p in paras if len(p) > 20]
    n = len(clean_p)
    # Tenta dividir por marcos latinos ou partes equilibradas reais
    cuts = [0, max(1, n // 4), max(2, n // 2), max(3, (3 * n) // 4), n]
    labels = [
        ("parte-1", "Praefatio & Introductio", "Dedicatória a Cosimo II de' Medici e construção do telescópio"),
        ("parte-2", "De Superficie Lunae", "Montanhas, vales e crateras na superfície lunar"),
        ("parte-3", "De Stellis Fixis & Via Lactea", "A infinidade de estrelas invisíveis a olho nu"),
        ("parte-4", "De Sideribus Mediceis", "Descoberta dos quatro satélites de Júpiter (Planetas Mediceus)"),
    ]
    sections = [
        {"id": sid, "title": title, "subtitle": sub, "paragraphs": clean_p[cuts[i] : cuts[i + 1]]}
        for i, (sid, title, sub) in enumerate(labels)
    ]
    return make_doc(
        "o-mensageiro-das-estrelas",
        "O Mensageiro das Estrelas",
        "Sidereus Nuncius (1610)",
        "la",
        "Galileu Galilei (texto original em latim, 1610)",
        "Domínio Público · Wikisource LA",
        "https://la.wikisource.org/wiki/Sidereus_Nuncius",
        sections,
    )


def build_dialogo_galileu() -> dict:
    base = "Dialogo sopra i due massimi sistemi del mondo tolemaico e copernicano"
    parts = [
        ("dedica", "Dedica", "A Ferdinando II de' Medici", f"{base}/Dedica"),
        ("leitor", "Al discreto lettore", "Prefácio de Galileu ao leitor atento", f"{base}/Al discreto lettore"),
        ("giornata-1", "Giornata prima", "Crítica à divisão aristotélica entre céu e Terra", f"{base}/Giornata prima"),
        ("giornata-2", "Giornata seconda", "Rotação da Terra e relatividade galilaica (o navio)", f"{base}/Giornata seconda"),
        ("giornata-3", "Giornata terza", "Movimento anual da Terra e argumentos astronômicos", f"{base}/Giornata terza"),
        ("giornata-4", "Giornata quarta", "A teoria das marés como prova do sistema copernicano", f"{base}/Giornata quarta"),
    ]
    sections = []
    for sid, title, sub, ws_t in parts:
        pp = fetch_ws_rest_paras("it", ws_t)
        if pp:
            sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": pp})
    return make_doc(
        "dialogo-dois-sistemas",
        "Diálogo sobre os Dois Máximos Sistemas do Mundo",
        "Dialogo sopra i due massimi sistemi del mondo (1632)",
        "it",
        "Galileu Galilei (texto original em italiano, 1632)",
        "Domínio Público · Wikisource IT",
        "https://it.wikisource.org/wiki/Dialogo_sopra_i_due_massimi_sistemi_del_mondo_tolemaico_e_copernicano",
        sections,
    )


def main() -> None:
    builders = [
        build_leviata,
        build_do_cidadao,
        build_segundo_tratado,
        build_ensaio_locke,
        build_carta_tolerancia,
        build_investigacao_hume,
        build_tratado_hume,
        build_dialogos_hume,
        build_o_principe,
        build_a_arte_da_guerra,
        build_sidereus_nuncius,
        build_dialogo_galileu,
    ]
    for fn in builders:
        print(f"→ {fn.__name__}...")
        doc = fn()
        save(doc)


if __name__ == "__main__":
    main()

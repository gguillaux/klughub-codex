#!/usr/bin/env python3
"""Baixa e estrutura as 6 obras francesas de Michel de Montaigne e René Descartes
via Wikisource FR REST HTML (`/api/rest_v1/page/html/...`, que já resolve transclusões `<pages>`):
- Descartes: discurso-do-metodo (6 partes), meditacoes-metafisicas (6 meditações), as-paixoes-da-alma (3 partes)
- Montaigne: ensaios-livro-1, ensaios-livro-2, ensaios-livro-3 (capítulos canônicos integrais; Livro III completo)

Uso:
    python3 -B scripts/fetch_montaigne_descartes.py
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
CACHE_DIR = ROOT / ".cache" / "montaigne_descartes"
OUT_DIR = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"


def clean_text(text: str) -> str:
    s = html_mod.unescape(text)
    s = re.sub(r"\u00a0", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s


class ParsoidHtmlExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "table", "sup", "nav", "header", "footer"}
    SKIP_CLASSES = ("mw-editsection", "ws-noexport", "noprint", "toc", "navbox", "headertemplate", "footertemplate", "reference", "mw-empty-elt", "bandeau-niveau-information", "numerotation")
    BLOCK_TAGS = {"p", "h2", "h3", "h4"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._skip_depth = 0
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
            or ad.get("style", "").lower().find("display:none") >= 0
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
        if not txt or len(txt) < 15:
            return
        if any(bad in txt for bad in ("Wikisource", "CC BY-SA", "←", "→", "Exporté de Wikisource")):
            return
        if re.match(r"^(Table des matières|Index|Livre\s+[IVX]+|Tome\s+[IVX]+)\s*$", txt, re.I):
            return
        self.blocks.append(txt)


def fetch_rest_html_paras(page_title: str) -> list[str]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha1(page_title.encode("utf-8")).hexdigest()[:16]
    cpath = CACHE_DIR / f"rest_{digest}.html"
    if cpath.exists() and cpath.stat().st_size > 200:
        html_str = cpath.read_text(encoding="utf-8")
    else:
        enc = urllib.parse.quote(page_title, safe="")
        url = f"https://fr.wikisource.org/api/rest_v1/page/html/{enc}"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        last_err: Exception | None = None
        html_str = ""
        for attempt in range(1, 5):
            try:
                raw = urllib.request.urlopen(req, timeout=30).read()
                html_str = raw.decode("utf-8", errors="replace")
                cpath.write_text(html_str, encoding="utf-8")
                time.sleep(0.35)
                break
            except Exception as exc:
                last_err = exc
                time.sleep(2.0 * attempt)
        if not html_str:
            raise RuntimeError(f"Falha em {page_title}: {last_err}")

    parser = ParsoidHtmlExtractor()
    parser.feed(html_str)
    parser._flush()
    return parser.blocks


def save(doc: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{doc['slug']}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in doc["sections"])
    has_bad = any("\ufffd" in p for s in doc["sections"] for p in s["paragraphs"])
    print(f"✓ {out.name:34} | {len(doc['sections']):2} seções | {total_p:4}p | {doc['wordCount']:6}w | bad={has_bad}")


def build_from_parts(slug: str, title_pt: str, title_orig: str, translator: str, source_url: str, parts: list[tuple[str, str, str, str]]) -> dict:
    sections = []
    for sid, title, sub, ws_t in parts:
        paras = fetch_rest_html_paras(ws_t)
        if not paras:
            print(f"  ⚠ Vazio: {ws_t}")
            continue
        sections.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": paras})
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": "fr",
        "translator": translator,
        "license": "Domínio Público · Wikisource FR",
        "sourceUrl": source_url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }


def main() -> None:
    print("→ Descartes · Discurso do Método (Wikisource FR REST)...")
    save(build_from_parts(
        "discurso-do-metodo",
        "Discurso do Método",
        "Discours de la méthode (1637)",
        "René Descartes (original em francês · éd. Cousin)",
        "https://fr.wikisource.org/wiki/Discours_de_la_m%C3%A9thode_(%C3%A9d._Cousin)",
        [
            ("parte-1", "Première partie", "O bom senso e o itinerário intelectual de Descartes", "Discours de la méthode (éd. Cousin)/Première partie"),
            ("parte-2", "Deuxième partie", "As quatro regras do método", "Discours de la méthode (éd. Cousin)/Deuxième partie"),
            ("parte-3", "Troisième partie", "A moral provisória", "Discours de la méthode (éd. Cousin)/Troisième partie"),
            ("parte-4", "Quatrième partie", "Dúvida, Cogito e existência de Deus", "Discours de la méthode (éd. Cousin)/Quatrième partie"),
            ("parte-5", "Cinquième partie", "Física e o corpo como máquina", "Discours de la méthode (éd. Cousin)/Cinquième partie"),
            ("parte-6", "Sixième partie", "Condições para o progresso da ciência", "Discours de la méthode (éd. Cousin)/Sixième partie"),
        ],
    ))

    print("→ Descartes · Meditações Metafísicas (Wikisource FR REST)...")
    save(build_from_parts(
        "meditacoes-metafisicas",
        "Meditações Metafísicas",
        "Méditations métaphysiques (1641)",
        "René Descartes (trad. francesa autorizada · Duc de Luynes)",
        "https://fr.wikisource.org/wiki/M%C3%A9ditations_m%C3%A9taphysiques",
        [
            ("meditacao-1", "Méditation première", "Das coisas que se podem pôr em dúvida (gênio maligno)", "Méditations métaphysiques/Méditation première"),
            ("meditacao-2", "Méditation seconde", "Do espírito humano (Cogito e o pedaço de cera)", "Méditations métaphysiques/Méditation seconde"),
            ("meditacao-3", "Méditation troisième", "Da existência de Deus", "Méditations métaphysiques/Méditation troisième"),
            ("meditacao-4", "Méditation quatrième", "Do verdadeiro e do falso", "Méditations métaphysiques/Méditation quatrième"),
            ("meditacao-5", "Méditation cinquième", "Da essência das coisas materiais", "Méditations métaphysiques/Méditation cinquième"),
            ("meditacao-6", "Méditation sixième", "Da distinção real entre mente e corpo", "Méditations métaphysiques/Méditation sixième"),
        ],
    ))

    print("→ Descartes · As Paixões da Alma (Wikisource FR REST)...")
    save(build_from_parts(
        "as-paixoes-da-alma",
        "As Paixões da Alma",
        "Les Passions de l’âme (1649)",
        "René Descartes (original em francês)",
        "https://fr.wikisource.org/wiki/Les_Passions_de_l%E2%80%99%C3%A2me",
        [
            ("parte-1", "Première partie", "Das paixões em geral e da natureza humana", "Les Passions de l’âme/Première partie"),
            ("parte-2", "Seconde partie", "As seis paixões primitivas", "Les Passions de l’âme/Seconde partie"),
            ("parte-3", "Troisième partie", "As paixões particulares e a generosidade", "Les Passions de l’âme/Troisième partie"),
        ],
    ))

    print("→ Montaigne · Ensaios Livro I (capítulos canônicos)...")
    save(build_from_parts(
        "ensaios-livro-1",
        "Ensaios — Livro I",
        "Essais, Livre I (1580)",
        "Michel de Montaigne (original em francês)",
        "https://fr.wikisource.org/wiki/Essais/Livre_I",
        [
            ("cap-20", "Chapitre 20 · Que philosopher c’est apprendre à mourir", "Que filosofar é aprender a morrer", "Essais/Livre I/Chapitre 20"),
            ("cap-23", "Chapitre 23 · De la coutume", "Da força do costume", "Essais/Livre I/Chapitre 23"),
            ("cap-26", "Chapitre 26 · De l’institution des enfants", "Da educação das crianças", "Essais/Livre I/Chapitre 26"),
            ("cap-28", "Chapitre 28 · De l’amitié", "Da amizade (La Boétie)", "Essais/Livre I/Chapitre 28"),
            ("cap-31", "Chapitre 31 · Des cannibales", "Dos canibais e do Novo Mundo", "Essais/Livre I/Chapitre 31"),
            ("cap-39", "Chapitre 39 · De la solitude", "Da solidão", "Essais/Livre I/Chapitre 39"),
        ],
    ))

    print("→ Montaigne · Ensaios Livro II (capítulos canônicos)...")
    save(build_from_parts(
        "ensaios-livro-2",
        "Ensaios — Livro II",
        "Essais, Livre II (1580)",
        "Michel de Montaigne (original em francês)",
        "https://fr.wikisource.org/wiki/Essais/Livre_II",
        [
            ("cap-10", "Chapitre 10 · Des livres", "Dos livros e da leitura", "Essais/Livre II/Chapitre 10"),
            ("cap-11", "Chapitre 11 · De la cruauté", "Da crueldade e da compaixão", "Essais/Livre II/Chapitre 11"),
            ("cap-12", "Chapitre 12 · Apologie de Raimond Sebond", "O manifesto cético ('Que sais-je?')", "Essais/Livre II/Chapitre 12"),
            ("cap-17", "Chapitre 17 · De la présomption", "Da presunção e do autorretrato", "Essais/Livre II/Chapitre 17"),
            ("cap-18", "Chapitre 18 · Du démentir", "Do desmentir e da verdade no ensaio", "Essais/Livre II/Chapitre 18"),
        ],
    ))

    print("→ Montaigne · Ensaios Livro III (13 capítulos completos)...")
    l3_titles = {
        1: "De l’utile et de l’honnête",
        2: "Du repentir",
        3: "De trois commerces",
        4: "De la diversion",
        5: "Sur des vers de Virgile",
        6: "Des coches",
        7: "De l’incommodité de la grandeur",
        8: "De l’art de conférer",
        9: "De la vanité",
        10: "De ménager sa volonté",
        11: "Des boiteux",
        12: "De la physionomie",
        13: "De l’expérience",
    }
    save(build_from_parts(
        "ensaios-livro-3",
        "Ensaios — Livro III",
        "Essais, Livre III (1588)",
        "Michel de Montaigne (original em francês)",
        "https://fr.wikisource.org/wiki/Essais/Livre_III",
        [(f"cap-{n}", f"Chapitre {n} · {t}", t, f"Essais/Livre III/Chapitre {n}") for n, t in l3_titles.items()],
    ))


if __name__ == "__main__":
    main()

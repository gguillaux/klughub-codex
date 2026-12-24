#!/usr/bin/env python3
"""Baixa e estrutura as 3 obras principais de Henri Bergson no original em Francês
(Domínio Público via French Wikisource API).

Obras:
- Matière et Mémoire (1896) -> data/sources/materia-e-memoria.json
- Le Rire. Essai sur la signification du comique (1900) -> data/sources/o-riso.json
- L’Évolution créatrice (1907) -> data/sources/a-evolucao-criadora.json

Uso:
    python3 -B scripts/fetch_bergson.py
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sources"
CACHE_DIR = ROOT / ".cache" / "bergson"

WORKS = [
    {
        "slug": "materia-e-memoria",
        "titlePt": "Matéria e Memória",
        "titleOriginal": "Matière et Mémoire (1896)",
        "sourceUrl": "https://fr.wikisource.org/wiki/Mati%C3%A8re_et_M%C3%A9moire",
        "englishRefUrl": None,
        "chapters": [
            ("avant-propos", "Prefácio (Avant-propos)", "Avant-propos", "Matière et Mémoire/Avant-propos"),
            ("chapitre-1", "Capítulo I — Da Seleção das Imagens", "Chapitre I", "Matière et Mémoire/Chapitre I"),
            ("chapitre-2", "Capítulo II — Do Reconhecimento das Imagens", "Chapitre II", "Matière et Mémoire/Chapitre II"),
            ("chapitre-3", "Capítulo III — Da Sobrevivência das Imagens", "Chapitre III", "Matière et Mémoire/Chapitre III"),
            ("chapitre-4", "Capítulo IV — Da Delimitação e Fixação das Imagens", "Chapitre IV", "Matière et Mémoire/Chapitre IV"),
            ("resume-conclusion", "Resumo e Conclusão", "Résumé et conclusion", "Matière et Mémoire/Résumé et conclusion"),
        ],
    },
    {
        "slug": "o-riso",
        "titlePt": "O Riso",
        "titleOriginal": "Le Rire. Essai sur la signification du comique (1900)",
        "sourceUrl": "https://fr.wikisource.org/wiki/Le_Rire._Essai_sur_la_signification_du_comique",
        "englishRefUrl": "https://www.gutenberg.org/ebooks/4352",
        "chapters": [
            ("preface", "Prefácio", "Préface", "Le Rire. Essai sur la signification du comique/Préface"),
            ("chapitre-1", "Capítulo I — Do Cômico em Geral", "Chapitre I", "Le Rire. Essai sur la signification du comique/Chapitre I"),
            ("chapitre-2", "Capítulo II — O Cômico de Situações e de Palavras", "Chapitre II", "Le Rire. Essai sur la signification du comique/Chapitre II"),
            ("chapitre-3", "Capítulo III — O Cômico de Caráter", "Chapitre III", "Le Rire. Essai sur la signification du comique/Chapitre III"),
            ("appendice", "Apêndice", "Appendice", "Le Rire. Essai sur la signification du comique/Appendice"),
        ],
    },
    {
        "slug": "a-evolucao-criadora",
        "titlePt": "A Evolução Criadora",
        "titleOriginal": "L’Évolution créatrice (1907)",
        "sourceUrl": "https://fr.wikisource.org/wiki/L%E2%80%99%C3%89volution_cr%C3%A9atrice",
        "englishRefUrl": "https://www.gutenberg.org/ebooks/26163",
        "chapters": [
            ("introduction", "Introdução", "Introduction", "L’Évolution créatrice/Introduction"),
            ("chapitre-1", "Capítulo I — Da Evolução da Vida: Mecanismo e Finalidade", "Chapitre I", "L’Évolution créatrice/Chapitre I"),
            ("chapitre-2", "Capítulo II — As Direções Divergentes da Evolução da Vida", "Chapitre II", "L’Évolution créatrice/Chapitre II"),
            ("chapitre-3", "Capítulo III — Da Significação da Vida", "Chapitre III", "L’Évolution créatrice/Chapitre III"),
            ("chapitre-4", "Capítulo IV — O Mecanismo Cinematográfico do Pensamento", "Chapitre IV", "L’Évolution créatrice/Chapitre IV"),
        ],
    },
]


class WikisourceParagraphExtractor(HTMLParser):
    """Extrai apenas parágrafos <p> limpos de HTML retornado pela API parse da Wikisource FR."""

    SKIP_CLASSES = {
        "ws-noexport",
        "headertemplate",
        "noprint",
        "pagenum",
        "reference",
        "references",
        "ambox",
        "navbox",
        "mw-editsection",
        "mw-empty-elt",
        "catlinks",
        "table-matieres",
        "ws-summary",
        "footer",
        "bandeau",
        "footertemplate",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip_stack: list[str] = []
        self._in_p = False
        self._buf: list[str] = []

    def _should_skip(self, tag: str, attr_dict: dict[str, str]) -> bool:
        if tag in ("style", "script", "noscript", "sup", "ol", "table", "figure", "figcaption"):
            return True
        cls = set((attr_dict.get("class") or "").split())
        if cls & self.SKIP_CLASSES:
            return True
        if attr_dict.get("role") in ("navigation", "note"):
            return True
        return False

    def handle_starttag(self, tag: str, attrs) -> None:
        attr_dict = dict(attrs)
        if self._skip_stack:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return
        if self._should_skip(tag, attr_dict):
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return
        if tag == "p":
            self._flush()
            self._in_p = True
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if tag in self._skip_stack:
                # Fecha até o topo correspondente
                while self._skip_stack:
                    top = self._skip_stack.pop()
                    if top == tag:
                        break
            return
        if tag == "p" and self._in_p:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not self._in_p:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._in_p:
            return
        raw = "".join(self._buf)
        # Normaliza espaços e remove marcadores residuais de nota [1] / [a]
        text = raw.replace("\u00a0", " ")
        text = re.sub(r"\[\s*\d+\s*\]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        # Espaços tipográficos franceses antes de pontuação dupla
        text = re.sub(r"\s+([,;:.])", r"\1", text)
        if len(text) >= 20:
            low = text.lower()
            if not any(
                junk in low
                for junk in (
                    "wikisource",
                    "télécharger",
                    "exportation",
                    "fac-similé",
                    "table des matières",
                    "modifier le code",
                )
            ):
                self.paragraphs.append(text)
        self._in_p = False
        self._buf = []


def fetch_page_html(slug: str, sec_id: str, page_title: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{slug}__{sec_id}.html"
    if cache_file.exists():
        return cache_file.read_text(encoding="utf-8")

    params = urllib.parse.urlencode(
        {
            "action": "parse",
            "page": page_title,
            "prop": "text",
            "format": "json",
            "redirects": "1",
        }
    )
    url = f"https://fr.wikisource.org/w/api.php?{params}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "KlughubCodex/1.0 (educational philosophy wiki; https://github.com/gguillaux/klughub-codex)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "error" in payload:
        raise RuntimeError(f"Wikisource API error for {page_title!r}: {payload['error']}")
    html = payload["parse"]["text"]["*"]
    cache_file.write_text(html, encoding="utf-8")
    time.sleep(0.25)
    return html


def build_work(spec: dict) -> dict:
    sections: list[dict] = []
    for sec_id, title_pt, subtitle_fr, page_title in spec["chapters"]:
        html = fetch_page_html(spec["slug"], sec_id, page_title)
        ext = WikisourceParagraphExtractor()
        ext.feed(html)
        paras = ext.paragraphs
        if not paras:
            raise ValueError(f"Nenhum parágrafo extraído de {page_title!r}")
        sections.append(
            {
                "id": sec_id,
                "title": title_pt,
                "subtitle": subtitle_fr,
                "paragraphs": paras,
            }
        )
        print(f"    · {sec_id}: {len(paras)} parágrafos, {sum(len(p.split()) for p in paras):,} palavras")

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    total_words = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": spec["slug"],
        "titlePt": spec["titlePt"],
        "titleOriginal": spec["titleOriginal"],
        "author": "Henri Bergson",
        "language": "fr",
        "translator": "Original em Francês (Wikisource FR)",
        "license": "Domínio Público (texto original em francês · Wikisource FR)",
        "gutenbergId": None,
        "gutenbergUrl": spec["englishRefUrl"],
        "sourceUrl": spec["sourceUrl"],
        "englishRefUrl": spec["englishRefUrl"],
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in WORKS:
        print(f"→ Baixando {spec['slug']} (Wikisource FR)...")
        data = build_work(spec)
        out = OUT_DIR / f"{spec['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"  ✓ {out.name}: {data['sectionCount']} seções, "
            f"{data['paragraphCount']} parágrafos, {data['wordCount']:,} palavras"
        )


if __name__ == "__main__":
    main()

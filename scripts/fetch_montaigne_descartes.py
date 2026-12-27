#!/usr/bin/env python3
"""Baixa e estrutura as 6 obras francesas de Michel de Montaigne e René Descartes
via Wikisource FR REST HTML (`/api/rest_v1/page/html/...`, que já resolve transclusões `<pages>`):
- Descartes: discurso-do-metodo (6 partes), meditacoes-metafisicas (6 meditações), as-paixoes-da-alma (3 partes)
- Montaigne: ensaios-livro-1, ensaios-livro-2, ensaios-livro-3 (capítulos canônicos integrais; Livro III completo)

Uso:
    python3 -B scripts/fetch_montaigne_descartes.py
"""

from __future__ import annotations

import argparse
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


def split_long_paragraph(text: str, max_words: int = 220, threshold_words: int = 260) -> list[str]:
    if len(text.split()) <= threshold_words:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-ZÀÂÄÆÇÉÈÊËÎÏÔŒÙÛÜ«“\"‘(])", text)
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


def strip_leading_chapter_header(blocks: list[str]) -> list[str]:
    """Remove o cabeçalho corrido repetido no topo de alguns capítulos do Wikisource FR."""
    out = list(blocks)
    while out:
        head = out[0].strip()
        if re.search(r"\bChap\.\s*[IVXLC\d]+\.?\s*$", head, re.I) and len(head) <= 160:
            out.pop(0)
            continue
        if re.match(r"^\d{1,2}\s+[A-ZÀ-Ü]", head) and len(head) <= 120:
            out.pop(0)
            continue
        if re.match(r"^Chapitre\s+\d+\s*[:.]", head, re.I) and len(head) <= 120:
            out.pop(0)
            continue
        if re.match(r"^AU\s+LECTEUR\.?$", head, re.I):
            out.pop(0)
            continue
        break
    return out


class ParsoidHtmlExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "table", "sup", "nav", "header", "footer"}
    SKIP_IDS = {"ws-data", "headertemplate", "footertemplate"}
    SKIP_CLASSES = (
        "mw-editsection",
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
    )
    BLOCK_TAGS = {"p", "h2", "h3", "h4"}
    VOID_TAGS = {"br", "hr", "img", "meta", "link", "input"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[str] = []
        self._skip_stack: list[str] = []
        # Each entry: [is_block, tag, buf_or_None]
        self._open_stack: list[list] = []

    def _current_buf(self) -> list[str] | None:
        for entry in reversed(self._open_stack):
            if entry[0]:
                return entry[2]
        return None

    def _emit_text(self, raw: str) -> None:
        txt = clean_text(raw)
        if not txt or len(txt) < 15:
            return
        if any(bad in txt for bad in ("Wikisource", "CC BY-SA", "←", "→", "Exporté de Wikisource")):
            return
        if re.match(r"^(Table des matières|Index|Livre\s+[IVX]+|Tome\s+[IVX]+)\s*$", txt, re.I):
            return
        if txt.startswith('",{"template":'):
            return
        self.blocks.append(txt)

    def _flush_top_block_in_place(self) -> None:
        for entry in reversed(self._open_stack):
            if entry[0]:
                if entry[2]:
                    self._emit_text("".join(entry[2]))
                    entry[2] = []
                break

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = ad.get("class", "")
        style = ad.get("style", "").lower()
        typeof = ad.get("typeof", "")
        data_mw = ad.get("data-mw", "")
        elem_id = ad.get("id", "")
        is_void = tag in self.VOID_TAGS

        if self._skip_stack:
            if not is_void:
                self._skip_stack.append(tag)
            return

        # Não ignorar <span class="ws-noexport"> que envolve as camadas B/C (OptionText) de Montaigne!
        is_noexport_ui = ("ws-noexport" in cls) and (
            tag != "span" or "Modèle:Option" in data_mw or "pagenum" in cls
        )
        if (
            tag in self.SKIP_TAGS
            or elem_id in self.SKIP_IDS
            or is_noexport_ui
            or "mw:Extension/ref" in typeof
            or any(sc in cls for sc in self.SKIP_CLASSES)
            or "display:none" in style
        ):
            if not is_void:
                self._skip_stack.append(tag)
            return

        is_verse_div = tag == "div" and (
            "poem" in cls or re.search(r"text-align\s*:\s*center", style) is not None
        )
        if tag in self.BLOCK_TAGS or is_verse_div:
            self._flush_top_block_in_place()
            if not is_void:
                self._open_stack.append([True, tag, []])
            return

        if is_void and tag == "br":
            buf = self._current_buf()
            if buf is not None:
                buf.append(" ")
            return

        if not is_void and self._current_buf() is not None:
            self._open_stack.append([False, tag, None])

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if self._skip_stack[-1] == tag:
                self._skip_stack.pop()
            elif tag in self._skip_stack:
                while self._skip_stack and self._skip_stack.pop() != tag:
                    pass
            return

        # Encontra a tag correspondente mais recente na pilha
        match_idx = -1
        for i in range(len(self._open_stack) - 1, -1, -1):
            if self._open_stack[i][1] == tag:
                match_idx = i
                break
        if match_idx < 0:
            return
        while len(self._open_stack) > match_idx:
            is_block, _t, buf = self._open_stack.pop()
            if is_block and buf:
                self._emit_text("".join(buf))

    def handle_data(self, data: str) -> None:
        if self._skip_stack:
            return
        buf = self._current_buf()
        if buf is not None:
            buf.append(data)

    def finalize(self) -> None:
        while self._open_stack:
            is_block, _t, buf = self._open_stack.pop()
            if is_block and buf:
                self._emit_text("".join(buf))


def fetch_rest_html_paras(page_title: str, *, split_long: bool = False, strip_header: bool = False) -> list[str]:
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
                time.sleep(0.55)
                break
            except Exception as exc:
                last_err = exc
                time.sleep(3.0 * attempt)
        if not html_str:
            raise RuntimeError(f"Falha em {page_title}: {last_err}")

    parser = ParsoidHtmlExtractor()
    parser.feed(html_str)
    parser.finalize()
    blocks = parser.blocks
    if strip_header:
        blocks = strip_leading_chapter_header(blocks)
    if split_long:
        out: list[str] = []
        for b in blocks:
            out.extend(split_long_paragraph(b, max_words=220, threshold_words=260))
        blocks = out
    return blocks


def save(doc: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{doc['slug']}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_p = sum(len(s["paragraphs"]) for s in doc["sections"])
    has_bad = any("\ufffd" in p for s in doc["sections"] for p in s["paragraphs"])
    print(f"✓ {out.name:34} | {len(doc['sections']):2} seções | {total_p:4}p | {doc['wordCount']:6}w | bad={has_bad}")


def build_from_parts(
    slug: str,
    title_pt: str,
    title_orig: str,
    translator: str,
    source_url: str,
    parts: list[tuple[str, str, str, str]],
    *,
    split_long: bool = False,
    strip_header: bool = False,
) -> dict:
    sections = []
    for sid, title, sub, ws_t in parts:
        paras = fetch_rest_html_paras(ws_t, split_long=split_long, strip_header=strip_header)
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


LIVRE_I_PARTS: list[tuple[str, str, str, str]] = [
    ("au-lecteur", "Ao Leitor (Prefácio)", "Au lecteur", "Essais/Au lecteur"),
    ("cap-1", "Capítulo 1 — Por Diversos Meios Chega-se ao Mesmo Fim", "Par divers moyens l’on arrive à pareille fin", "Essais/Livre I/Chapitre 1"),
    ("cap-2", "Capítulo 2 — Da Tristeza", "De la tristesse", "Essais/Livre I/Chapitre 2"),
    ("cap-3", "Capítulo 3 — Nossos Afetos Vão Além de Nós", "Nos affections s’emportent au delà de nous", "Essais/Livre I/Chapitre 3"),
    ("cap-4", "Capítulo 4 — Como a Alma Descarrega Suas Paixões sobre Objetos Falsos", "Comme l’âme descharge ses passions sur des objects faux", "Essais/Livre I/Chapitre 4"),
    ("cap-5", "Capítulo 5 — Se o Chefe de uma Praça Sitiada Deve Sair para Parlamentar", "Si le chef d’une place assiegée doit sortir pour parlementer", "Essais/Livre I/Chapitre 5"),
    ("cap-6", "Capítulo 6 — A Hora das Negociações É Perigosa", "L’heure des parlemens dangereuse", "Essais/Livre I/Chapitre 6"),
    ("cap-7", "Capítulo 7 — Que a Intenção Julga Nossas Ações", "Que l’intention juge nos actions", "Essais/Livre I/Chapitre 7"),
    ("cap-8", "Capítulo 8 — Da Ociosidade", "De l’oisiveté", "Essais/Livre I/Chapitre 8"),
    ("cap-9", "Capítulo 9 — Dos Mentirosos", "Des menteurs", "Essais/Livre I/Chapitre 9"),
    ("cap-10", "Capítulo 10 — Do Falar Rápido ou Tardio", "Du parler prompt ou tardif", "Essais/Livre I/Chapitre 10"),
    ("cap-11", "Capítulo 11 — Dos Prognósticos", "Des prognostications", "Essais/Livre I/Chapitre 11"),
    ("cap-12", "Capítulo 12 — Da Constância", "De la constance", "Essais/Livre I/Chapitre 12"),
    ("cap-13", "Capítulo 13 — Cerimonial do Encontro dos Reis", "Cerimonie de l’entreveue des Roys", "Essais/Livre I/Chapitre 13"),
    ("cap-14", "Capítulo 14 — Que o Gosto dos Bens e dos Males Depende da Opinião", "Que le goust des biens et des maux depend de l’opinion", "Essais/Livre I/Chapitre 14"),
    ("cap-15", "Capítulo 15 — É-se Punido por Obstinar-se numa Praça Sem Razão", "On est puny pour s’opiniastrer à une place sans raison", "Essais/Livre I/Chapitre 15"),
    ("cap-16", "Capítulo 16 — Da Punição da Covardia", "De la punition de la couardise", "Essais/Livre I/Chapitre 16"),
    ("cap-17", "Capítulo 17 — Um Traço de Alguns Embaixadores", "Un traict de quelques Ambassadeurs", "Essais/Livre I/Chapitre 17"),
    ("cap-18", "Capítulo 18 — Do Medo", "De la peur", "Essais/Livre I/Chapitre 18"),
    ("cap-19", "Capítulo 19 — Não Se Deve Julgar Nossa Felicidade Senão Após a Morte", "Qu’il ne faut juger de nostre heur qu’apres la mort", "Essais/Livre I/Chapitre 19"),
    ("cap-20", "Capítulo 20 — Que Filosofar É Aprender a Morrer", "Que philosopher c’est apprendre à mourir", "Essais/Livre I/Chapitre 20"),
    ("cap-21", "Capítulo 21 — Da Força da Imaginação", "De la force de l’imagination", "Essais/Livre I/Chapitre 21"),
    ("cap-22", "Capítulo 22 — O Lucro de Um É o Prejuízo de Outro", "Le profit de l’un est dommage de l’autre", "Essais/Livre I/Chapitre 22"),
    ("cap-23", "Capítulo 23 — Da Força do Costume", "De la coustume et de ne changer aisément une loy receue", "Essais/Livre I/Chapitre 23"),
    ("cap-24", "Capítulo 24 — Diversos Desfechos do Mesmo Conselho", "Divers evenemens de mesme conseil", "Essais/Livre I/Chapitre 24"),
    ("cap-25", "Capítulo 25 — Do Pedantismo", "Du pedantisme", "Essais/Livre I/Chapitre 25"),
    ("cap-26", "Capítulo 26 — Da Educação das Crianças", "De l’institution des enfans", "Essais/Livre I/Chapitre 26"),
    ("cap-27", "Capítulo 27 — É Loucura Medir o Verdadeiro e o Falso por Nossa Capacidade", "C’est folie de rapporter le vray et le faux à nostre suffisance", "Essais/Livre I/Chapitre 27"),
    ("cap-28", "Capítulo 28 — Da Amizade", "De l’amitié", "Essais/Livre I/Chapitre 28"),
    ("cap-29", "Capítulo 29 — Vinte e Nove Sonetos de Étienne de La Boétie", "Vingt et neuf sonnets d’Estienne de La Boetie", "Essais/Livre I/Chapitre 29"),
    ("cap-30", "Capítulo 30 — Da Moderação", "De la moderation", "Essais/Livre I/Chapitre 30"),
    ("cap-31", "Capítulo 31 — Dos Canibais", "Des cannibales", "Essais/Livre I/Chapitre 31"),
    ("cap-32", "Capítulo 32 — Deve-se Julgar com Sobriedade as Ordenanças Divinas", "Qu’il faut sobrement se mesler de juger des ordonnances divines", "Essais/Livre I/Chapitre 32"),
    ("cap-33", "Capítulo 33 — Fugir das Volúpias ao Preço da Vida", "De fuir les voluptez au pris de la vie", "Essais/Livre I/Chapitre 33"),
    ("cap-34", "Capítulo 34 — A Fortuna Encontra-se Frequentemente no Caminho da Razão", "La fortune se rencontre souvent au train de la raison", "Essais/Livre I/Chapitre 34"),
    ("cap-35", "Capítulo 35 — De um Defeito de Nossas Administrações", "D’un defaut de nos polices", "Essais/Livre I/Chapitre 35"),
    ("cap-36", "Capítulo 36 — Do Costume de Vestir-se", "De l’usage de se vestir", "Essais/Livre I/Chapitre 36"),
    ("cap-37", "Capítulo 37 — Do Jovem Catão", "Du jeune Caton", "Essais/Livre I/Chapitre 37"),
    ("cap-38", "Capítulo 38 — Como Choramos e Rimos da Mesma Coisa", "Comme nous pleurons et rions d’une mesme chose", "Essais/Livre I/Chapitre 38"),
    ("cap-39", "Capítulo 39 — Da Solidão", "De la solitude", "Essais/Livre I/Chapitre 39"),
    ("cap-40", "Capítulo 40 — Consideração sobre Cícero", "Consideration sur Cicéron", "Essais/Livre I/Chapitre 40"),
    ("cap-41", "Capítulo 41 — De Não Comunicar Sua Glória", "De ne communiquer sa gloire", "Essais/Livre I/Chapitre 41"),
    ("cap-42", "Capítulo 42 — Da Desigualdade Que Há Entre Nós", "De l’inegalité qui est entre nous", "Essais/Livre I/Chapitre 42"),
    ("cap-43", "Capítulo 43 — Das Leis Suntuárias", "Des loix somptuaires", "Essais/Livre I/Chapitre 43"),
    ("cap-44", "Capítulo 44 — Do Dormir", "Du dormir", "Essais/Livre I/Chapitre 44"),
    ("cap-45", "Capítulo 45 — Da Batalha de Dreux", "De la bataille de Dreux", "Essais/Livre I/Chapitre 45"),
    ("cap-46", "Capítulo 46 — Dos Nomes", "Des noms", "Essais/Livre I/Chapitre 46"),
    ("cap-47", "Capítulo 47 — Da Incerteza de Nosso Julgamento", "De l’incertitude de nostre jugement", "Essais/Livre I/Chapitre 47"),
    ("cap-48", "Capítulo 48 — Dos Corcéis", "Des destriers", "Essais/Livre I/Chapitre 48"),
    ("cap-49", "Capítulo 49 — Dos Costumes Antigos", "Des coustumes anciennes", "Essais/Livre I/Chapitre 49"),
    ("cap-50", "Capítulo 50 — De Demócrito e Heráclito", "De Democritus et Heraclitus", "Essais/Livre I/Chapitre 50"),
    ("cap-51", "Capítulo 51 — Da Vaidade das Palavras", "De la vanité des parolles", "Essais/Livre I/Chapitre 51"),
    ("cap-52", "Capítulo 52 — Da Parcimônia dos Antigos", "De la parsimonie des anciens", "Essais/Livre I/Chapitre 52"),
    ("cap-53", "Capítulo 53 — De uma Palavra de César", "D’un mot de Cæsar", "Essais/Livre I/Chapitre 53"),
    ("cap-54", "Capítulo 54 — Das Vãs Sutilezas", "Des vaines subtilitez", "Essais/Livre I/Chapitre 54"),
    ("cap-55", "Capítulo 55 — Dos Odores", "Des senteurs", "Essais/Livre I/Chapitre 55"),
    ("cap-56", "Capítulo 56 — Das Preces", "Des prieres", "Essais/Livre I/Chapitre 56"),
    ("cap-57", "Capítulo 57 — Da Idade", "De l’aage", "Essais/Livre I/Chapitre 57"),
]


LIVRE_II_PARTS: list[tuple[str, str, str, str]] = [
    ("cap-1", "Capítulo 1 — Da Inconstância de Nossas Ações", "De l’inconstance de nos actions", "Essais/Livre II/Chapitre 1"),
    ("cap-2", "Capítulo 2 — Da Embriaguez", "De l’ivrognerie", "Essais/Livre II/Chapitre 2"),
    ("cap-3", "Capítulo 3 — Costume da Ilha de Ceos", "Coustume de l’isle de Cea", "Essais/Livre II/Chapitre 3"),
    ("cap-4", "Capítulo 4 — Para Amanhã os Negócios", "À demain les affaires", "Essais/Livre II/Chapitre 4"),
    ("cap-5", "Capítulo 5 — Da Consciência", "De la conscience", "Essais/Livre II/Chapitre 5"),
    ("cap-6", "Capítulo 6 — Do Exercício", "De l’exercitation", "Essais/Livre II/Chapitre 6"),
    ("cap-7", "Capítulo 7 — Das Recompensas de Honra", "Des recompenses d’honneur", "Essais/Livre II/Chapitre 7"),
    ("cap-8", "Capítulo 8 — Da Afeição dos Pais pelos Filhos", "De l’affection des peres aux enfans", "Essais/Livre II/Chapitre 8"),
    ("cap-9", "Capítulo 9 — Das Armas dos Partos", "Des armes des Parthes", "Essais/Livre II/Chapitre 9"),
    ("cap-10", "Capítulo 10 — Dos Livros", "Des livres", "Essais/Livre II/Chapitre 10"),
    ("cap-11", "Capítulo 11 — Da Crueldade", "De la cruauté", "Essais/Livre II/Chapitre 11"),
    ("cap-12", "Capítulo 12 — Apologia de Raymond Sebond", "Apologie de Raimond Sebond ('Que sais-je?')", "Essais/Livre II/Chapitre 12"),
    ("cap-13", "Capítulo 13 — De Julgar a Morte de Outrem", "De juger de la mort d’autruy", "Essais/Livre II/Chapitre 13"),
    ("cap-14", "Capítulo 14 — Como Nosso Espírito se Embaraça a Si Mesmo", "Comme nostre esprit s’empesche soy-mesmes", "Essais/Livre II/Chapitre 14"),
    ("cap-15", "Capítulo 15 — Que Nosso Desejo Cresce pela Dificuldade", "Que nostre desir s’accroist par la malaisance", "Essais/Livre II/Chapitre 15"),
    ("cap-16", "Capítulo 16 — Da Glória", "De la gloire", "Essais/Livre II/Chapitre 16"),
    ("cap-17", "Capítulo 17 — Da Presunção", "De la présomption", "Essais/Livre II/Chapitre 17"),
    ("cap-18", "Capítulo 18 — Do Desmentir", "Du démentir", "Essais/Livre II/Chapitre 18"),
    ("cap-19", "Capítulo 19 — Da Liberdade de Consciência", "De la liberté de conscience", "Essais/Livre II/Chapitre 19"),
    ("cap-20", "Capítulo 20 — Não Provamos Nada Puro", "Nous ne goustons rien de pur", "Essais/Livre II/Chapitre 20"),
    ("cap-21", "Capítulo 21 — Contra a Preguiça", "Contre la faineantise", "Essais/Livre II/Chapitre 21"),
    ("cap-22", "Capítulo 22 — Dos Correios", "Des postes", "Essais/Livre II/Chapitre 22"),
    ("cap-23", "Capítulo 23 — Dos Maus Meios Empregados para Bom Fim", "Des mauvais moyens employez à bonne fin", "Essais/Livre II/Chapitre 23"),
    ("cap-24", "Capítulo 24 — Da Grandeza Romana", "De la grandeur Romaine", "Essais/Livre II/Chapitre 24"),
    ("cap-25", "Capítulo 25 — De Não Fingir Estar Doente", "De ne contrefaire le malade", "Essais/Livre II/Chapitre 25"),
    ("cap-26", "Capítulo 26 — Dos Polegares", "Des pouces", "Essais/Livre II/Chapitre 26"),
    ("cap-27", "Capítulo 27 — A Covardia É Mãe da Crueldade", "Couardise mere de cruauté", "Essais/Livre II/Chapitre 27"),
    ("cap-28", "Capítulo 28 — Todas as Coisas Têm Sua Estação", "Toutes choses ont leur saison", "Essais/Livre II/Chapitre 28"),
    ("cap-29", "Capítulo 29 — Da Virtude", "De la vertu", "Essais/Livre II/Chapitre 29"),
    ("cap-30", "Capítulo 30 — De uma Criança Monstruosa", "D’un enfant monstrueux", "Essais/Livre II/Chapitre 30"),
    ("cap-31", "Capítulo 31 — Da Cólera", "De la colere", "Essais/Livre II/Chapitre 31"),
    ("cap-32", "Capítulo 32 — Defesa de Sêneca e de Plutarco", "Defense de Seneque et de Plutarque", "Essais/Livre II/Chapitre 32"),
    ("cap-33", "Capítulo 33 — A História de Espurina", "L’histoire de Spurina", "Essais/Livre II/Chapitre 33"),
    ("cap-34", "Capítulo 34 — Observações sobre os Meios de Fazer a Guerra de Júlio César", "Observations sur les moyens de faire la guerre de Julius Cæsar", "Essais/Livre II/Chapitre 34"),
    ("cap-35", "Capítulo 35 — De Três Boas Mulheres", "De trois bonnes femmes", "Essais/Livre II/Chapitre 35"),
    ("cap-36", "Capítulo 36 — Dos Homens Mais Excelentes", "Des plus excellens hommes", "Essais/Livre II/Chapitre 36"),
    ("cap-37", "Capítulo 37 — Da Semelhança dos Filhos aos Pais", "De la ressemblance des enfans aux peres", "Essais/Livre II/Chapitre 37"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Reconstrói apenas um slug específico (ex.: ensaios-livro-1)")
    args = ap.parse_args()
    only = args.only

    if not only or only == "discurso-do-metodo":
        print("→ Descartes · Discurso do Método (Wikisource FR REST)...")
        save(build_from_parts(
            "discurso-do-metodo",
            "Discurso do Método",
            "Discours de la méthode (1637)",
            "René Descartes (original em francês · éd. Cousin)",
            "https://fr.wikisource.org/wiki/Discours_de_la_m%C3%A9thode_(%C3%A9d._Cousin)",
            [
                ("parte-1", "Primeira Parte", "O bom senso e o itinerário intelectual de Descartes", "Discours de la méthode (éd. Cousin)/Première partie"),
                ("parte-2", "Segunda Parte", "As quatro regras do método", "Discours de la méthode (éd. Cousin)/Deuxième partie"),
                ("parte-3", "Terceira Parte", "A moral provisória", "Discours de la méthode (éd. Cousin)/Troisième partie"),
                ("parte-4", "Quarta Parte", "Dúvida, Cogito e existência de Deus", "Discours de la méthode (éd. Cousin)/Quatrième partie"),
                ("parte-5", "Quinta Parte", "Física e o corpo como máquina", "Discours de la méthode (éd. Cousin)/Cinquième partie"),
                ("parte-6", "Sexta Parte", "Condições para o progresso da ciência", "Discours de la méthode (éd. Cousin)/Sixième partie"),
            ],
        ))

    if not only or only == "meditacoes-metafisicas":
        print("→ Descartes · Meditações Metafísicas (Wikisource FR REST)...")
        save(build_from_parts(
            "meditacoes-metafisicas",
            "Meditações Metafísicas",
            "Méditations métaphysiques (1641)",
            "René Descartes (trad. francesa autorizada · Duc de Luynes)",
            "https://fr.wikisource.org/wiki/M%C3%A9ditations_m%C3%A9taphysiques",
            [
                ("meditacao-1", "Primeira Meditação", "Das coisas que se podem pôr em dúvida (gênio maligno)", "Méditations métaphysiques/Méditation première"),
                ("meditacao-2", "Segunda Meditação", "Do espírito humano (Cogito e o pedaço de cera)", "Méditations métaphysiques/Méditation seconde"),
                ("meditacao-3", "Terceira Meditação", "Da existência de Deus", "Méditations métaphysiques/Méditation troisième"),
                ("meditacao-4", "Quarta Meditação", "Do verdadeiro e do falso", "Méditations métaphysiques/Méditation quatrième"),
                ("meditacao-5", "Quinta Meditação", "Da essência das coisas materiais", "Méditations métaphysiques/Méditation cinquième"),
                ("meditacao-6", "Sexta Meditação", "Da distinção real entre mente e corpo", "Méditations métaphysiques/Méditation sixième"),
            ],
        ))

    if not only or only == "as-paixoes-da-alma":
        print("→ Descartes · As Paixões da Alma (Wikisource FR REST)...")
        save(build_from_parts(
            "as-paixoes-da-alma",
            "As Paixões da Alma",
            "Les Passions de l’âme (1649)",
            "René Descartes (original em francês)",
            "https://fr.wikisource.org/wiki/Les_Passions_de_l%E2%80%99%C3%A2me",
            [
                ("parte-1", "Primeira Parte", "Das paixões em geral e da natureza humana", "Les Passions de l’âme/Première partie"),
                ("parte-2", "Segunda Parte", "As seis paixões primitivas", "Les Passions de l’âme/Seconde partie"),
                ("parte-3", "Terceira Parte", "As paixões particulares e a generosidade", "Les Passions de l’âme/Troisième partie"),
            ],
        ))

    if not only or only == "ensaios-livro-1":
        print("→ Montaigne · Ensaios Livro I (Ao Leitor + 57 capítulos completos)...")
        save(build_from_parts(
            "ensaios-livro-1",
            "Ensaios — Livro I",
            "Essais, Livre I (1580–1595 · Exemplaire de Bordeaux)",
            "Michel de Montaigne (original em francês · camadas A/B/C)",
            "https://fr.wikisource.org/wiki/Essais/Livre_I",
            LIVRE_I_PARTS,
            split_long=True,
            strip_header=True,
        ))

    if not only or only == "ensaios-livro-2":
        print("→ Montaigne · Ensaios Livro II (37 capítulos completos, preservando os 5 já traduzidos)...")
        preserved: dict[str, list[str]] = {}
        existing_l2 = OUT_DIR / "ensaios-livro-2.json"
        if existing_l2.exists():
            prev_l2 = json.loads(existing_l2.read_text(encoding="utf-8"))
            for sec in prev_l2.get("sections", []):
                if sec.get("id") in ("cap-10", "cap-11", "cap-12", "cap-17", "cap-18"):
                    preserved[sec["id"]] = sec["paragraphs"]
        sections_l2 = []
        for sid, title, sub, ws_t in LIVRE_II_PARTS:
            if sid in preserved:
                paras = preserved[sid]
            else:
                paras = fetch_rest_html_paras(ws_t, split_long=True, strip_header=True)
            if not paras:
                print(f"  ⚠ Vazio: {ws_t}")
                continue
            sections_l2.append({"id": sid, "title": title, "subtitle": sub, "paragraphs": paras})
        wc_l2 = sum(len(p.split()) for s in sections_l2 for p in s["paragraphs"])
        save({
            "slug": "ensaios-livro-2",
            "titlePt": "Ensaios — Livro II",
            "titleOriginal": "Essais, Livre II (1580–1595 · Exemplaire de Bordeaux)",
            "language": "fr",
            "translator": "Michel de Montaigne (original em francês · camadas A/B/C)",
            "license": "Domínio Público · Wikisource FR",
            "sourceUrl": "https://fr.wikisource.org/wiki/Essais/Livre_II",
            "wordCount": wc_l2,
            "sectionCount": len(sections_l2),
            "sections": sections_l2,
        })

    if not only or only == "ensaios-livro-3":
        print("→ Montaigne · Ensaios Livro III (13 capítulos completos)...")
        l3_parts = [
            ("cap-1", "Capítulo 1 — Do Útil e do Honesto", "De l’utile et de l’honnête", "Essais/Livre III/Chapitre 1"),
            ("cap-2", "Capítulo 2 — Do Arrependimento", "Du repentir", "Essais/Livre III/Chapitre 2"),
            ("cap-3", "Capítulo 3 — De Três Comércios", "De trois commerces", "Essais/Livre III/Chapitre 3"),
            ("cap-4", "Capítulo 4 — Da Diversão", "De la diversion", "Essais/Livre III/Chapitre 4"),
            ("cap-5", "Capítulo 5 — Sobre Versos de Virgílio", "Sur des vers de Virgile", "Essais/Livre III/Chapitre 5"),
            ("cap-6", "Capítulo 6 — Dos Coches", "Des coches", "Essais/Livre III/Chapitre 6"),
            ("cap-7", "Capítulo 7 — Da Incomodidade da Grandeza", "De l’incommodité de la grandeur", "Essais/Livre III/Chapitre 7"),
            ("cap-8", "Capítulo 8 — Da Arte de Conversar", "De l’art de conférer", "Essais/Livre III/Chapitre 8"),
            ("cap-9", "Capítulo 9 — Da Vaidade", "De la vanité", "Essais/Livre III/Chapitre 9"),
            ("cap-10", "Capítulo 10 — De Poupar a Própria Vontade", "De ménager sa volonté", "Essais/Livre III/Chapitre 10"),
            ("cap-11", "Capítulo 11 — Dos Coxos", "Des boiteux", "Essais/Livre III/Chapitre 11"),
            ("cap-12", "Capítulo 12 — Da Fisionomia", "De la physionomie", "Essais/Livre III/Chapitre 12"),
            ("cap-13", "Capítulo 13 — Da Experiência", "De l’expérience", "Essais/Livre III/Chapitre 13"),
        ]
        save(build_from_parts(
            "ensaios-livro-3",
            "Ensaios — Livro III",
            "Essais, Livre III (1588)",
            "Michel de Montaigne (original em francês)",
            "https://fr.wikisource.org/wiki/Essais/Livre_III",
            l3_parts,
        ))


if __name__ == "__main__":
    main()

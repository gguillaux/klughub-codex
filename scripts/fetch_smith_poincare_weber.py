#!/usr/bin/env python3
"""Baixa e estrutura as 8 fontes originais de Adam Smith (EN), Henri Poincaré (FR) e Max Weber (DE):
- Adam Smith (Project Gutenberg):
  - teoria-dos-sentimentos-morais (The Theory of Moral Sentiments, 1759 · PG #67363)
  - a-riqueza-das-nacoes (The Wealth of Nations, 1776 · PG #3300)
- Henri Poincaré (fr.wikisource.org):
  - a-ciencia-e-a-hipotese (La Science et l'Hypothèse, 1902)
  - o-valor-da-ciencia (La Valeur de la Science, 1905)
  - ciencia-e-metodo (Science et méthode, 1908)
- Max Weber (zeno.org):
  - a-ciencia-como-vocacao (Wissenschaft als Beruf, 1919)
  - a-politica-como-vocacao (Politik als Beruf, 1919)
  - a-etica-protestante (Die protestantische Ethik und der Geist des Kapitalismus, 1904-1905/1920)

Uso:
    python3 -B scripts/fetch_smith_poincare_weber.py
"""

from __future__ import annotations

import hashlib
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
CACHE = ROOT / ".cache" / "smith-poincare-weber"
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
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 3:
                time.sleep(3 * (attempt + 1))
            else:
                raise
    p.write_bytes(raw)
    time.sleep(0.35)
    return raw


def fetch_text(url: str, name: str) -> str:
    raw = fetch_bytes(url, name)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def fetch_ws_fr(title: str) -> str:
    key = hashlib.sha1(title.encode("utf-8")).hexdigest()[:12]
    api = (
        "https://fr.wikisource.org/w/api.php?action=parse&page="
        + urllib.parse.quote(title)
        + "&prop=text&format=json&redirects=1"
    )
    raw = fetch_text(api, f"frws_{key}.json")
    d = json.loads(raw)
    if "error" in d:
        raise RuntimeError(f"fr.wikisource {title} -> {d['error']}")
    return d["parse"]["text"]["*"]


def clean_html(s: str) -> str:
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<sup[^>]*class=[\"'][^\"']*reference[^\"']*[\"'][^>]*>.*?</sup>", "", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_mod.unescape(s)
    s = re.sub(r"\[\d+\]", "", s)
    s = s.replace("\u00a0", " ").replace("\ufffd", "")
    return re.sub(r"\s+", " ", s).strip()


def ws_paras(html_str: str) -> list[str]:
    html_str = re.sub(
        r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport)[^\"']*[\"'][^>]*>.*?</table>",
        " ",
        html_str,
        flags=re.S | re.I,
    )
    html_str = re.sub(
        r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint|reflist|mw-references-wrap)[^\"']*[\"'][^>]*>.*?</div>",
        " ",
        html_str,
        flags=re.S | re.I,
    )
    out = []
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I):
        t = clean_html(m.group(1))
        # Remove MediaWiki heading markers ("== Le cantorisme. ==")
        if re.fullmatch(r"==+\s*[^=]+?\s*==+", t):
            continue
        t = re.sub(r"^==+\s*([^=]+?)\s*==+\s*", r"\1 — ", t)
        t = t.replace("c onsidérations", "considérations")
        if len(t) < 20:
            continue
        if "wikisource" in t.lower():
            continue
        out.extend(split_long(t))
    return out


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
            # hard split on comma/space if single sentence is massive
            parts = re.split(r"(?<=,)\s+", s)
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


def strip_gutenberg(txt: str) -> str:
    txt = txt.replace("\r\n", "\n").replace("\r", "\n").replace("\ufffd", "")
    m1 = re.search(r"^\s*\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*", txt, flags=re.I | re.M)
    if m1:
        txt = txt[m1.end():]
    m2 = re.search(r"^\s*\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", txt, flags=re.I | re.M)
    if m2:
        txt = txt[:m2.start()]
    return txt.strip()


def clean_pg_block(block: str) -> list[str]:
    out = []
    for raw_p in re.split(r"\n\s*\n", block):
        # Skip ASCII table separator lines or footnote rulers
        lines = [ln.strip() for ln in raw_p.splitlines() if ln.strip()]
        if not lines:
            continue
        # Remove Gutenberg [Illustration] markers or underscores
        joined = " ".join(lines)
        joined = re.sub(r"\[Illustration[^\]]*\]", "", joined)
        joined = joined.replace("_", "").replace("\ufffd", "")
        joined = re.sub(r"\s+", " ", joined).strip()
        if len(joined) < 12:
            continue
        # Skip pure dot-leader table of contents entries
        if re.search(r"\.{5,}", joined):
            continue
        if re.fullmatch(r"[-=*_\s\d.,;:£sd]+", joined):
            continue
        out.extend(split_long(joined))
    return out


def chunk_paragraphs(paras: list[str], n_chunks: int, titles: list[tuple[str, str, str]]) -> list[dict]:
    """Divide uma lista de parágrafos em exatamente n_chunks seções equilibradas."""
    total = len(paras)
    sections = []
    for i in range(n_chunks):
        start = (i * total) // n_chunks
        end = ((i + 1) * total) // n_chunks
        sid, title_pt, orig_title = titles[i]
        sections.append({
            "id": sid,
            "title": title_pt,
            "originalTitle": orig_title,
            "paragraphs": paras[start:end],
        })
    return sections


def write_source(slug: str, title_pt: str, title_orig: str, lang: str, translator: str, license_str: str, source_url: str, sections: list[dict]) -> dict:
    # Filter empty sections & ensure no \ufffd
    clean_sections = []
    for s in sections:
        ps = [p.replace("\ufffd", "").strip() for p in s["paragraphs"] if p and p.strip()]
        if not ps:
            continue
        clean_sections.append({
            "id": s["id"],
            "title": s["title"],
            "originalTitle": s["originalTitle"],
            "paragraphs": ps,
        })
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
    print(f"✓ {slug:32s} | {lang} | {len(clean_sections):2d} seções | {pc:4d}p | {wc:7,d}w")
    return obj


# ---------------------------------------------------------------------------
# 1. ADAM SMITH (Project Gutenberg — EN)
# ---------------------------------------------------------------------------
def build_moral_sentiments():
    url = "https://www.gutenberg.org/cache/epub/67363/pg67363.txt"
    txt = strip_gutenberg(fetch_text(url, "pg67363_tms.txt"))
    # Skip frontmatter & TOC: find the real body start right before "How selfish soever man may be supposed"
    body_idx = txt.find("How selfish soever man may be supposed")
    if body_idx > 0:
        # Step back to include "PART I." heading cleanly if nearby
        p1_idx = txt.rfind("PART I.", 0, body_idx)
        txt = txt[p1_idx if p1_idx >= 0 and body_idx - p1_idx < 400 else body_idx:]
    matches = list(re.finditer(r"^\s*PART\s+(I|II|III|IV|V|VI|VII)\.\s*$", txt, flags=re.M))
    if len(matches) < 7:
        matches = list(re.finditer(r"^\s*PART\s+(I|II|III|IV|V|VI|VII)\b", txt, flags=re.M))
    # Keep first strictly increasing occurrence of each PART I..VII in body
    starts_by_roman = {}
    cursor = 0
    romans = ["I", "II", "III", "IV", "V", "VI", "VII"]
    for r in romans:
        for m in matches:
            if m.group(1) == r and m.start() >= cursor:
                starts_by_roman[r] = m.start()
                cursor = m.start() + 10
                break
    starts = [starts_by_roman[r] for r in romans if r in starts_by_roman]
    meta = [
        ("parte-1", "Parte I — Da Propriedade da Ação e da Simpatia", "Part I — Of the Propriety of Action"),
        ("parte-2", "Parte II — Do Mérito e do Demérito", "Part II — Of Merit and Demerit"),
        ("parte-3", "Parte III — Do Juízo sobre Nós Mesmos e do Dever", "Part III — Of the Foundation of our Judgments"),
        ("parte-4", "Parte IV — Do Efeito da Utilidade sobre a Aprovação", "Part IV — Of the Effect of Utility"),
        ("parte-5", "Parte V — Da Influência do Costume e da Moda", "Part V — Of the Influence of Custom and Fashion"),
        ("parte-6", "Parte VI — Do Caráter da Virtude", "Part VI — Of the Character of Virtue"),
        ("parte-7", "Parte VII — Dos Sistemas de Filosofia Moral", "Part VII — Of Systems of Moral Philosophy"),
    ]
    sections = []
    if len(starts) == 7 and starts == sorted(starts):
        for i, (sid, tpt, torig) in enumerate(meta):
            s_pos = starts[i]
            e_pos = starts[i + 1] if i + 1 < len(starts) else len(txt)
            ps = clean_pg_block(txt[s_pos:e_pos])
            sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    else:
        ps = clean_pg_block(txt)
        sections = chunk_paragraphs(ps, 7, meta)
    write_source(
        "teoria-dos-sentimentos-morais",
        "A Teoria dos Sentimentos Morais",
        "The Theory of Moral Sentiments",
        "en",
        "Project Gutenberg #67363 (Original em Inglês)",
        "Domínio Público · Project Gutenberg",
        "https://www.gutenberg.org/ebooks/67363",
        sections,
    )


def build_wealth_of_nations():
    url = "https://www.gutenberg.org/cache/epub/3300/pg3300.txt"
    txt = strip_gutenberg(fetch_text(url, "pg3300_wn.txt"))
    # Find body start: "INTRODUCTION AND PLAN OF THE WORK." (second occurrence if TOC exists)
    intro_ms = list(re.finditer(r"INTRODUCTION AND PLAN OF THE WORK\.?", txt))
    body_start = intro_ms[-1].start() if intro_ms else 0
    txt_body = txt[body_start:]

    # Split on BOOK I..V markers (last occurrences in order)
    book_re = re.compile(r"^\s*BOOK\s+(I|II|III|IV|V)\.?\s*$", flags=re.M)
    bmatches = list(book_re.finditer(txt_body))
    if len(bmatches) < 5:
        book_re = re.compile(r"^\s*BOOK\s+(I|II|III|IV|V)\b", flags=re.M)
        bmatches = list(book_re.finditer(txt_body))
    # Pick first occurrence after intro for each I..V strictly increasing
    book_starts = {}
    cursor = 0
    for r in ["I", "II", "III", "IV", "V"]:
        for m in bmatches:
            if m.group(1) == r and m.start() >= cursor:
                book_starts[r] = m.start()
                cursor = m.start() + 10
                break

    # Stop before APPENDIX if very end (keep body clean, or include appendix inside Book V)
    book_defs = [
        ("intro", "Introdução e Plano da Obra", "Introduction and Plan of the Work", 0, book_starts["I"], 1),
        ("livro-1", "Livro I — Da Divisão do Trabalho, Valor e Rendimentos", "Book I — Of the Causes of Improvement in Labour", book_starts["I"], book_starts["II"], 4),
        ("livro-2", "Livro II — Da Natureza, Acumulação e Emprego do Capital", "Book II — Of the Nature, Accumulation, and Employment of Stock", book_starts["II"], book_starts["III"], 2),
        ("livro-3", "Livro III — Do Progresso da Opulência nas Nações", "Book III — Of the Different Progress of Opulence", book_starts["III"], book_starts["IV"], 1),
        ("livro-4", "Livro IV — Dos Sistemas de Economia Política", "Book IV — Of Systems of Political Economy", book_starts["IV"], book_starts["V"], 4),
        ("livro-5", "Livro V — Da Receita do Soberano ou da República", "Book V — Of the Revenue of the Sovereign or Commonwealth", book_starts["V"], len(txt_body), 4),
    ]
    sections = []
    for base_id, tpt, torig, st, en, n_parts in book_defs:
        ps = clean_pg_block(txt_body[st:en])
        if n_parts == 1:
            sections.append({"id": base_id, "title": tpt, "originalTitle": torig, "paragraphs": ps})
        else:
            titles = [
                (f"{base_id}-parte-{k+1}", f"{tpt} (Parte {k+1}/{n_parts})", f"{torig} (Part {k+1}/{n_parts})")
                for k in range(n_parts)
            ]
            sections.extend(chunk_paragraphs(ps, n_parts, titles))

    write_source(
        "a-riqueza-das-nacoes",
        "A Riqueza das Nações",
        "An Inquiry into the Nature and Causes of the Wealth of Nations",
        "en",
        "Project Gutenberg #3300 (Original em Inglês)",
        "Domínio Público · Project Gutenberg",
        "https://www.gutenberg.org/ebooks/3300",
        sections,
    )


# ---------------------------------------------------------------------------
# 2. HENRI POINCARÉ (fr.wikisource.org — FR)
# ---------------------------------------------------------------------------
def build_science_hypothese():
    chapters = [
        ("intro", "Introdução", "Introduction", "La Science et l’Hypothèse/Introduction"),
        ("cap-01", "Cap. I — Sobre a Natureza do Raciocínio Matemático", "Chapitre I — Sur la nature du raisonnement mathématique", "La Science et l’Hypothèse/Chapitre 1"),
        ("cap-02", "Cap. II — A Grandeza Matemática e a Experiência", "Chapitre II — La grandeur mathématique et l'expérience", "La Science et l’Hypothèse/Chapitre 2"),
        ("cap-03", "Cap. III — As Geometrias Não-Euclidianas", "Chapitre III — Les géométries non euclidiennes", "La Science et l’Hypothèse/Chapitre 3"),
        ("cap-04", "Cap. IV — O Espaço e a Geometria", "Chapitre IV — L'espace et la géométrie", "La Science et l’Hypothèse/Chapitre 4"),
        ("cap-05", "Cap. V — A Experiência e a Geometria", "Chapitre V — L'expérience et la géométrie", "La Science et l’Hypothèse/Chapitre 5"),
        ("cap-06", "Cap. VI — A Mecânica Clássica", "Chapitre VI — La mécanique classique", "La Science et l’Hypothèse/Chapitre 6"),
        ("cap-07", "Cap. VII — O Movimento Relativo e o Movimento Absoluto", "Chapitre VII — Le mouvement relatif et le mouvement absolu", "La Science et l’Hypothèse/Chapitre 7"),
        ("cap-08", "Cap. VIII — Energia e Termodinâmica", "Chapitre VIII — Énergie et thermodynamique", "La Science et l’Hypothèse/Chapitre 8"),
        ("cap-09", "Cap. IX — As Hipóteses na Física", "Chapitre IX — Les hypothèses en physique", "La Science et l’Hypothèse/Chapitre 9"),
        ("cap-10", "Cap. X — As Teorias da Física Moderna", "Chapitre X — Les théories de la physique moderne", "La Science et l’Hypothèse/Chapitre 10"),
        ("cap-11", "Cap. XI — O Cálculo das Probabilidades", "Chapitre XI — Le calcul des probabilités", "La Science et l’Hypothèse/Chapitre 11"),
        ("cap-12", "Cap. XII — A Óptica e a Eletricidade", "Chapitre XII — L'optique et l'électricité", "La Science et l’Hypothèse/Chapitre 12"),
        ("cap-13", "Cap. XIII — A Eletrodinâmica", "Chapitre XIII — L'électrodynamique", "La Science et l’Hypothèse/Chapitre 13"),
        ("cap-14", "Cap. XIV — O Fim da Matéria", "Chapitre XIV — La fin de la matière", "La Science et l’Hypothèse/Chapitre 14"),
    ]
    sections = []
    for sid, tpt, torig, ws_title in chapters:
        ps = ws_paras(fetch_ws_fr(ws_title))
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "a-ciencia-e-a-hipotese",
        "A Ciência e a Hipótese",
        "La Science et l'Hypothèse",
        "fr",
        "Wikisource FR (Original em Francês)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/La_Science_et_l%E2%80%99Hypoth%C3%A8se",
        sections,
    )


def build_valeur_science():
    chapters = [
        ("intro", "Introdução", "Introduction", "La Valeur de la Science/Introduction"),
        ("cap-01", "Cap. I — A Intuição e a Lógica em Matemática", "Chapitre I — L’intuition et la logique en mathématiques", "La Valeur de la Science/Chapitre premier. L’intuition et la logique en mathématiques"),
        ("cap-02", "Cap. II — A Medida do Tempo", "Chapitre II — La mesure du temps", "La Valeur de la Science/Chapitre II. La mesure du temps"),
        ("cap-03", "Cap. III — A Noção de Espaço", "Chapitre III — La notion d’espace", "La Valeur de la Science/Chapitre III. La notion d’espace"),
        ("cap-04", "Cap. IV — O Espaço e suas Três Dimensões", "Chapitre IV — L’espace et ses trois dimensions", "La Valeur de la Science/Chapitre IV. L’espace et ses trois dimensions"),
        ("cap-05", "Cap. V — A Análise e a Física", "Chapitre V — L’analyse et la physique", "La Valeur de la Science/Chapitre V. L’analyse et la physique"),
        ("cap-06", "Cap. VI — A Astronomia", "Chapitre VI — L’astronomie", "La Valeur de la Science/Chapitre VI. L’astronomie"),
        ("cap-07", "Cap. VII — A História da Física Matemática", "Chapitre VII — L’histoire de la physique mathématique", "La Valeur de la Science/Chapitre VII. L’histoire de la physique mathématique"),
        ("cap-08", "Cap. VIII — A Crise Atual da Física Matemática", "Chapitre VIII — La crise actuelle de la physique mathématique", "La Valeur de la Science/Chapitre VIII. La crise actuelle de la physique mathématique"),
        ("cap-09", "Cap. IX — O Futuro da Física Matemática", "Chapitre IX — L’avenir de la physique mathématique", "La Valeur de la Science/Chapitre IX. L’avenir de la physique mathématique"),
        ("cap-10", "Cap. X — A Ciência é Artificial?", "Chapitre X — La science est-elle artificielle ?", "La Valeur de la Science/Chapitre X. La science est-elle artificielle ?"),
        ("cap-11", "Cap. XI — A Ciência e a Realidade", "Chapitre XI — La science et la réalité", "La Valeur de la Science/Chapitre XI. La science et la réalité"),
    ]
    sections = []
    for sid, tpt, torig, ws_title in chapters:
        ps = ws_paras(fetch_ws_fr(ws_title))
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "o-valor-da-ciencia",
        "O Valor da Ciência",
        "La Valeur de la Science",
        "fr",
        "Wikisource FR (Original em Francês)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/La_Valeur_de_la_Science",
        sections,
    )


def extract_uqac_science_methode_tail() -> dict[str, list[str]]:
    import subprocess
    pdf = CACHE / "science_et_methode_uqac.pdf"
    if not pdf.exists():
        fetch_bytes(
            "https://classiques.uqam.ca/classiques/poincare_henri/Science_et_methode/Science_et_methode.pdf",
            "science_et_methode_uqac.pdf",
        )
    txt_file = CACHE / "science_et_methode_uqac.txt"
    if txt_file.exists():
        txt = txt_file.read_text(encoding="utf-8")
    else:
        txt = subprocess.check_output(["pdftotext", str(pdf), "-"]).decode("utf-8", errors="replace")
        txt_file.write_text(txt, encoding="utf-8")

    # Localizar os 6 cortes finais após o sumário (@10000+)
    body = txt
    def find_after(needle: str, start: int) -> int:
        idx = body.find(needle, start)
        if idx < 0:
            raise RuntimeError(f"Marcador não encontrado no PDF UQAC: {needle!r} após {start}")
        return idx

    p_l3_1 = 305824
    # Confirmar que começa com Chapitre I após LIVRE III
    if "Chapitre I" not in body[p_l3_1 - 5 : p_l3_1 + 30]:
        p_l3_1 = find_after("LA MÉCANIQUE ET LE RADIUM", 300000) - 20
    p_l3_2 = find_after("\nChapitre II", p_l3_1 + 1000)
    p_l3_3 = find_after("\nChapitre III", p_l3_2 + 1000)
    p_l4_1 = find_after("\nChapitre I", p_l3_3 + 1000)
    p_l4_2 = find_after("\nChapitre II", p_l4_1 + 1000)
    p_conc = find_after("\nConclusions générales", p_l4_2 + 1000)

    def clean_chunk(raw_chunk: str, drop_first_heading_lines: int = 3) -> list[str]:
        # Remove form-feeds and UQAC page headers/footers
        lines = []
        for ln in raw_chunk.replace("\x0c", "\n").splitlines():
            s = ln.strip()
            if re.match(r"^Henri Poincaré,\s*Science et méthode", s, flags=re.I):
                continue
            if re.match(r"^\d{1,3}$", s):
                continue
            if re.match(r"^Ret[ou]+r à la table des matières", s, flags=re.I):
                continue
            lines.append(ln)
        joined = "\n".join(lines)
        # Remove trailing "Fin du texte" / copyright footer if present
        joined = re.sub(r"\n\s*Fin du texte.*$", "", joined, flags=re.S | re.I)
        paras = []
        raw_ps = re.split(r"\n\s*\n+", joined)
        for i, rp in enumerate(raw_ps):
            # Clean hyphenation at line breaks
            t = re.sub(r"-\s*\n\s*", "", rp)
            t = re.sub(r"\s+", " ", t).replace("\ufffd", "").strip()
            if i < drop_first_heading_lines and len(t) < 90 and (
                t.startswith("Chapitre") or t.isupper() or t.startswith("Conclusions générales") or "Retour" in t
            ):
                continue
            if len(t) < 20:
                continue
            paras.extend(split_long(t))
        return paras

    return {
        "l3-s1": clean_chunk(body[p_l3_1:p_l3_2]),
        "l3-s2": clean_chunk(body[p_l3_2:p_l3_3]),
        "l3-s3": clean_chunk(body[p_l3_3:p_l4_1]),
        "l4-s1": clean_chunk(body[p_l4_1:p_l4_2]),
        "l4-s2": clean_chunk(body[p_l4_2:p_conc]),
        "conclusoes": clean_chunk(body[p_conc:]),
    }


def build_science_methode():
    ws_chapters = [
        ("intro", "Introdução", "Introduction", "Science et méthode/Introduction"),
        ("l1-s1", "Livro I, § I — A Escolha dos Fatos", "Livre I, § I — Le choix des faits", "Science et méthode/Livre premier, § I"),
        ("l1-s2", "Livro I, § II — O Futuro da Matemática", "Livre I, § II — L'avenir des mathématiques", "Science et méthode/Livre premier, § II"),
        ("l1-s3", "Livro I, § III — A Invenção Matemática", "Livre I, § III — L'invention mathématique", "Science et méthode/Livre premier, § III"),
        ("l1-s4", "Livro I, § IV — O Acaso", "Livre I, § IV — Le hasard", "Science et méthode/Livre premier, § IV"),
        ("l2-s1", "Livro II, § I — A Relatividade do Espaço", "Livre II, § I — La relativité de l'espace", "Science et méthode/Livre II, § I"),
        ("l2-s2", "Livro II, § II — As Definições Matemáticas e o Ensino", "Livre II, § II — Les définitions mathématiques et l'enseignement", "Science et méthode/Livre II, § II"),
        ("l2-s3", "Livro II, § III — As Matemáticas e a Lógica", "Livre II, § III — Les mathématiques et la logique", "Science et méthode/Livre II, § III"),
        ("l2-s4", "Livro II, § IV — As Novas Lógicas", "Livre II, § IV — Les logiques nouvelles", "Science et méthode/Livre II, § IV"),
        ("l2-s5", "Livro II, § V — Os Últimos Esforços dos Logisticistas", "Livre II, § V — Les derniers efforts des logisticiens", "Science et méthode/Livre II, § V"),
    ]
    sections = []
    for sid, tpt, torig, ws_title in ws_chapters:
        ps = ws_paras(fetch_ws_fr(ws_title))
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})

    uqac_tail = extract_uqac_science_methode_tail()
    tail_defs = [
        ("l3-s1", "Livro III, § I — A Mecânica e o Rádio", "Livre III, § I — La mécanique et le radium"),
        ("l3-s2", "Livro III, § II — Mecânica e Óptica", "Livre III, § II — Mécanique et optique"),
        ("l3-s3", "Livro III, § III — A Nova Mecânica e a Astronomia", "Livre III, § III — La nouvelle mécanique et l'astronomie"),
        ("l4-s1", "Livro IV, § I — A Via Láctea e a Teoria dos Gases", "Livre IV, § I — La Voie lactée et la théorie des gaz"),
        ("l4-s2", "Livro IV, § II — A Geodésia Francesa", "Livre IV, § II — La géodésie française"),
        ("conclusoes", "Conclusões Gerais", "Conclusions générales"),
    ]
    for sid, tpt, torig in tail_defs:
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": uqac_tail[sid]})

    write_source(
        "ciencia-e-metodo",
        "Ciência e Método",
        "Science et méthode",
        "fr",
        "Wikisource FR (Livros I–II) + Les Classiques des sciences sociales / UQAC (Livros III–IV)",
        "Domínio Público · Wikisource FR / UQAC",
        "https://fr.wikisource.org/wiki/Science_et_m%C3%A9thode",
        sections,
    )


# ---------------------------------------------------------------------------
# 3. MAX WEBER (zeno.org — DE)
# ---------------------------------------------------------------------------
class ZenoExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip: list[str] = []
        self._in_main = False
        self._in_p = False
        self._buf: list[str] = []

    def _flush(self) -> None:
        if self._buf:
            t = re.sub(r"\s+", " ", "".join(self._buf)).replace("\ufffd", "").strip()
            t = re.sub(r"\[\d+\]", "", t).strip()
            if len(t) >= 20 and not t.startswith("Quelle:"):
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
        if tag in ("script", "style", "noscript", "sup", "table", "form") or bool(
            cls & {"zenoCONav", "zenoPL", "zenoTXPage", "zenoTXFn", "zenoFooter", "breadcrumb", "zenoSR"}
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


def zeno_paras(url: str, cache_name: str) -> list[str]:
    html_str = fetch_text(url, cache_name)
    # Cut strictly before Zeno.org footer & promo ads ("200 Seiten, 9.80 Euro")
    for marker in ('<div class="zenoCOFooter">', '<div class="zenoLSInnerProduct', '<div class="zenoCOFoot'):
        if marker in html_str:
            html_str = html_str.split(marker, 1)[0]
    # Remove footnote div blocks and inline Zeno footnote paragraphs (<a ...#N123 class="zenoTXLinkInt">123</a>)
    html_str = re.sub(r'<div[^>]*class="[^"]*zenoTXFn[^"]*"[^>]*>.*?</div>', " ", html_str, flags=re.S | re.I)
    html_str = re.sub(
        r'<p[^>]*>\s*<a[^>]*href="[^"]*#N\d+"[^>]*class="zenoTXLinkInt"[^>]*>\d+</a>.*?</p>',
        " ",
        html_str,
        flags=re.S | re.I,
    )
    html_str = re.sub(
        r'<p[^>]*>\s*<a[^>]*name="F\d+"[^>]*>.*?</a>.*?</p>',
        " ",
        html_str,
        flags=re.S | re.I,
    )
    ex = ZenoExtractor()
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
        out.append(p)
    return out


def build_weber_wissenschaft():
    url = "http://www.zeno.org/Soziologie/M/Weber,+Max/Schriften+zur+Wissenschaftslehre/Wissenschaft+als+Beruf"
    ps = zeno_paras(url, "zeno_weber_wissenschaft.html")
    titles = [
        ("parte-1", "Parte I — Condições Materiais e a Vocação Científica", "Teil I — Äußere Bedingungen und wissenschaftliche Berufung"),
        ("parte-2", "Parte II — Progresso Técnico e Desencantamento do Mundo", "Teil II — Fortschritt und Entzauberung der Welt"),
        ("parte-3", "Parte III — Neutralidade Axiológica e Clareza Intelectual", "Teil III — Werturteilsfreiheit und intellektuelle Redlichkeit"),
    ]
    sections = chunk_paragraphs(ps, 3, titles)
    write_source(
        "a-ciencia-como-vocacao",
        "A Ciência como Vocação",
        "Wissenschaft als Beruf",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        url,
        sections,
    )


def build_weber_politik():
    url = "http://www.zeno.org/Soziologie/M/Weber,+Max/Schriften+zur+Politik/Politik+als+Beruf"
    ps = zeno_paras(url, "zeno_weber_politik.html")
    titles = [
        ("parte-1", "Parte I — O Estado, o Monopólio da Força e os Tipos de Dominação", "Teil I — Staat, Gewaltmonopol und Legitimitätsgründe"),
        ("parte-2", "Parte II — Políticos Ocasionais, Burocracia e Liderança", "Teil II — Berufspolitiker, Beamtentum und Führertum"),
        ("parte-3", "Parte III — Partidos Modernos e a Máquina Política", "Teil III — Parteiorganisation und politische Maschine"),
        ("parte-4", "Parte IV — Ética da Convicção × Ética da Responsabilidade", "Teil IV — Gesinnungsethik und Verantwortungsethik"),
    ]
    sections = chunk_paragraphs(ps, 4, titles)
    write_source(
        "a-politica-como-vocacao",
        "A Política como Vocação",
        "Politik als Beruf",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        url,
        sections,
    )


def build_weber_ethik():
    base = "http://www.zeno.org/Soziologie/M/Weber,+Max/Schriften+zur+Religionssoziologie/Die+protestantische+Ethik+und+der+Geist+des+Kapitalismus"
    pages = [
        ("cap-1-1", "Cap. I, 1 — Confissão Religiosa e Estratificação Social", "I.1 — Konfession und soziale Schichtung", f"{base}/I.+Das+Problem/1.+Konfession+und+soziale+Schichtung"),
        ("cap-1-2", "Cap. I, 2 — O «Espírito» do Capitalismo", "I.2 — Der »Geist« des Kapitalismus", f"{base}/I.+Das+Problem/2.+Der+%C2%BBGeist%C2%AB+des+Kapitalismus"),
        ("cap-1-3", "Cap. I, 3 — A Concepção de Vocação em Lutero", "I.3 — Luthers Berufskonzeption. Aufgabe der Untersuchung", f"{base}/I.+Das+Problem/3.+Luthers+Berufskonzeption.+Aufgabe+der+Untersuchung"),
        ("cap-2-1", "Cap. II, 1 — Os Fundamentos Religiosos da Ascese Intramundana", "II.1 — Die religiösen Grundlagen der innerweltlichen Askese", f"{base}/II.+Die+Berufsethik+des+asketischen+Protestantismus/1.+Die+religi%C3%B6sen+Grundlagen+der+innerweltlichen+Askese"),
        ("cap-2-2", "Cap. II, 2 — Ascese e Espírito Capitalista", "II.2 — Askese und kapitalistischer Geist", f"{base}/II.+Die+Berufsethik+des+asketischen+Protestantismus/2.+Askese+und+kapitalistischer+Geist"),
    ]
    sections = []
    for sid, tpt, torig, url in pages:
        ps = zeno_paras(url, f"zeno_weber_ethik_{sid}.html")
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "a-etica-protestante",
        "A Ética Protestante e o Espírito do Capitalismo",
        "Die protestantische Ethik und der Geist des Kapitalismus",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        base,
        sections,
    )


def main() -> None:
    print("=== Extraindo 8 obras: Adam Smith (EN), Henri Poincaré (FR), Max Weber (DE) ===")
    build_moral_sentiments()
    build_wealth_of_nations()
    build_science_hypothese()
    build_valeur_science()
    build_science_methode()
    build_weber_wissenschaft()
    build_weber_politik()
    build_weber_ethik()
    print("=== Concluído! ===")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Baixa e estrutura as 4 obras de Rousseau (FR, Wikisource) e J. S. Mill (EN, Project Gutenberg):
- do-contrato-social (Du contrat social, 1762 · fr.wikisource.org)
- discurso-sobre-a-desigualdade (Discours sur l'inégalité, 1755 · fr.wikisource.org)
- sobre-a-liberdade (On Liberty, 1859 · PG #34901)
- utilitarismo (Utilitarianism, 1861 · PG #11224)

Uso:
    python3 -B scripts/fetch_rousseau_mill.py
"""

from __future__ import annotations

import html as html_mod
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "rousseau-mill"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational wiki)"


def fetch_url(url: str, name: str, timeout: int = 40) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 200:
        return p.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(4 * (attempt + 1))
            else:
                raise
    p.write_text(raw, encoding="utf-8")
    time.sleep(0.8)
    return raw


def fetch_ws_fr(title: str, name: str) -> str:
    api = f"https://fr.wikisource.org/w/api.php?action=parse&page={urllib.parse.quote(title)}&prop=text&format=json&redirects=1"
    raw = fetch_url(api, name)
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
    html_str = re.sub(r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport)[^\"']*[\"'][^>]*>.*?</table>", " ", html_str, flags=re.S | re.I)
    html_str = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint|reflist|mw-references-wrap)[^\"']*[\"'][^>]*>.*?</div>", " ", html_str, flags=re.S | re.I)
    paras = []
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I):
        t = clean_html(m.group(1))
        if len(t) < 25:
            continue
        if "wikisource" in t.lower():
            continue
        paras.append(t)
    return paras


def split_long(p: str, max_chars: int = 1900) -> list[str]:
    if len(p) <= max_chars:
        return [p]
    sents = re.split(r"(?<=[.!?;])\s+", p)
    out, buf = [], ""
    for s in sents:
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


def strip_pg(raw: str) -> str:
    m1 = re.search(r"\*\*\* START OF (?:THE )?PROJECT GUTENBERG EBOOK .*?\*\*\*", raw, re.I)
    m2 = re.search(r"\*\*\* END OF (?:THE )?PROJECT GUTENBERG EBOOK .*?\*\*\*", raw, re.I)
    return raw[m1.end() if m1 else 0 : m2.start() if m2 else len(raw)].replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")


def pg_lines_to_paras(lines: list[str]) -> list[str]:
    blocks, cur = [], []
    for l in lines:
        s = l.strip()
        if not s:
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if re.fullmatch(r"[-_=*·\s]{3,}", s):
            continue
        cur.append(s)
    if cur:
        blocks.append(cur)
    paras = []
    for b in blocks:
        t = " ".join(b)
        t = re.sub(r"</?(?:i|b|em|strong|sup|sub|p|br|span|div)\b[^>]*>", "", t, flags=re.I)
        t = re.sub(r"(?<!\w)_([^_\n]+?)_(?!\w)", r"\1", t)
        t = t.replace("\ufffd", "")
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) < 15:
            continue
        if re.fullmatch(r"\[\d+\].*", t) and len(t) < 40:
            continue
        paras.extend(split_long(t))
    return paras


def save_source(slug, title_pt, title_orig, lang, translator, lic, url, sections):
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": lang,
        "translator": translator,
        "license": lic,
        "sourceUrl": url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    np = sum(len(s["paragraphs"]) for s in sections)
    print(f"✓ {slug:30s} | {len(sections):2d} seções | {np:4d}p | {wc:6,d} palavras")


def build_contrat():
    h = fetch_ws_fr("Du contrat social/Édition 1762/Texte entier", "contrat_social.json")
    # Split HTML into 4 Books using Livre headings if present
    parts = re.split(r"<h[123][^>]*>\s*(?:<span[^>]*>)?\s*LIVRE\s+(?:PREMIER|I|SECOND|II|TROISI[ÈE]ME|III|QUATRI[ÈE]ME|IV)\b.*?<\/h[123]>", h, flags=re.S | re.I)
    if len(parts) >= 5:
        book_chunks = parts[1:5]
        book_meta = [
            ("livro-1", "Livro I — O Pacto Social e a Soberania", "Du contrat social · Livre I"),
            ("livro-2", "Livro II — A Vontade Geral e a Lei", "Du contrat social · Livre II"),
            ("livro-3", "Livro III — Formas de Governo", "Du contrat social · Livre III"),
            ("livro-4", "Livro IV — Instituições e Religião Civil", "Du contrat social · Livre IV"),
        ]
        sections = []
        for (sid, t, sub), ch in zip(book_meta, book_chunks):
            ps = [x for p in ws_paras(ch) for x in split_long(p)]
            if ps:
                sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": ps})
    else:
        all_p = [x for p in ws_paras(h) for x in split_long(p)]
        n = len(all_p)
        cuts = [0, n // 4, n // 2, (3 * n) // 4, n]
        book_meta = [
            ("livro-1", "Livro I — O Pacto Social e a Soberania", "Du contrat social · Livre I"),
            ("livro-2", "Livro II — A Vontade Geral e a Lei", "Du contrat social · Livre II"),
            ("livro-3", "Livro III — Formas de Governo", "Du contrat social · Livre III"),
            ("livro-4", "Livro IV — Instituições e Religião Civil", "Du contrat social · Livre IV"),
        ]
        sections = [{"id": sid, "title": t, "subtitle": sub, "paragraphs": all_p[cuts[i]:cuts[i+1]]} for i, (sid, t, sub) in enumerate(book_meta)]
    save_source(
        "do-contrato-social",
        "Do Contrato Social",
        "Du contrat social (1762)",
        "fr",
        "Jean-Jacques Rousseau (francês · Wikisource FR)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/Du_contrat_social/Édition_1762",
        sections,
    )


def build_desigualdade():
    base = "Discours sur l’origine et les fondements de l’inégalité parmi les hommes"
    specs = [
        ("preface", "Prefácio — Conhece-te a Ti Mesmo", "Préface (1755)", f"{base}/Préface"),
        ("parte-1", "Primeira Parte — O Homem no Estado de Natureza", "Première partie", f"{base}/Première partie"),
        ("parte-2", "Segunda Parte — A Origem da Propriedade e da Desigualdade", "Seconde partie", f"{base}/Seconde partie"),
    ]
    sections = []
    for sid, t, sub, page in specs:
        h = fetch_ws_fr(page, f"ineg_{sid}.json")
        ps = [x for p in ws_paras(h) for x in split_long(p)]
        assert len(ps) >= 3, f"Inegalite {sid} vazio: {len(ps)}"
        sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": ps})
    save_source(
        "discurso-sobre-a-desigualdade",
        "Discurso sobre a Desigualdade",
        "Discours sur l’origine et les fondements de l’inégalité (1755)",
        "fr",
        "Jean-Jacques Rousseau (francês · Wikisource FR)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/Discours_sur_l’origine_et_les_fondements_de_l’inégalité_parmi_les_hommes",
        sections,
    )


def build_on_liberty():
    raw = strip_pg(fetch_url("https://www.gutenberg.org/cache/epub/34901/pg34901.txt", "pg34901.txt"))
    lines = raw.splitlines()
    hits = [i for i, l in enumerate(lines) if re.match(r"^(?:CHAPTER\s+[IVX]+\.?|I\.\s+INTRODUCTORY|II\.\s+OF THE LIBERTY|III\.\s+OF INDIVIDUALITY|IV\.\s+OF THE LIMITS|V\.\s+APPLICATIONS)", l.strip(), re.I)]
    # Take the body occurrences (skip TOC if duplicated)
    ch_starts = []
    for pat in [
        r"^CHAPTER I\.", r"^CHAPTER II\.", r"^CHAPTER III\.", r"^CHAPTER IV\.", r"^CHAPTER V\."
    ]:
        matches = [i for i, l in enumerate(lines) if re.match(pat, l.strip(), re.I)]
        if matches:
            ch_starts.append(matches[-1])
    if len(ch_starts) < 5:
        ch_starts = []
        for pat in [r"^I\.\s*INTRODUCTORY", r"^II\.\s*OF THE LIBERTY", r"^III\.\s*OF INDIVIDUALITY", r"^IV\.\s*OF THE LIMITS", r"^V\.\s*APPLICATIONS"]:
            matches = [i for i, l in enumerate(lines) if re.match(pat, l.strip(), re.I)]
            if matches:
                ch_starts.append(matches[-1])
    ch_starts.append(len(lines))
    meta = [
        ("cap-1-intro", "Cap. I — Introdução e o Princípio do Dano", "Chapter I · Introductory"),
        ("cap-2-pensamento", "Cap. II — Liberdade de Pensamento e Discussão", "Chapter II · Of the Liberty of Thought and Discussion"),
        ("cap-3-individualidade", "Cap. III — A Individualidade como Elemento do Bem-Estar", "Chapter III · Of Individuality"),
        ("cap-4-limites", "Cap. IV — Os Limites da Autoridade da Sociedade", "Chapter IV · Of the Limits to the Authority of Society"),
        ("cap-5-aplicacoes", "Cap. V — Aplicações Práticas", "Chapter V · Applications"),
    ]
    assert len(ch_starts) == 6, f"Capítulos de On Liberty não encontrados: {ch_starts}"
    sections = []
    for i, (sid, t, sub) in enumerate(meta):
        ps = pg_lines_to_paras(lines[ch_starts[i] + 1 : ch_starts[i + 1]])
        assert ps, f"Vazio: {sid}"
        sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": ps})
    save_source(
        "sobre-a-liberdade",
        "Sobre a Liberdade",
        "On Liberty (1859)",
        "en",
        "John Stuart Mill (inglês · Project Gutenberg #34901)",
        "Domínio Público · Project Gutenberg #34901",
        "https://www.gutenberg.org/ebooks/34901",
        sections,
    )


def build_utilitarianism():
    raw = strip_pg(fetch_url("https://www.gutenberg.org/cache/epub/11224/pg11224.txt", "pg11224.txt"))
    lines = raw.splitlines()
    ch_starts = []
    for pat in [r"^CHAPTER I\b", r"^CHAPTER II\b", r"^CHAPTER III\b", r"^CHAPTER IV\b", r"^CHAPTER V\b"]:
        matches = [i for i, l in enumerate(lines) if re.match(pat, l.strip(), re.I)]
        if matches:
            ch_starts.append(matches[-1])
    ch_starts.append(len(lines))
    meta = [
        ("cap-1-observacoes", "Cap. I — Observações Gerais", "Chapter I · General Remarks"),
        ("cap-2-definicao", "Cap. II — O Que é o Utilitarismo", "Chapter II · What Utilitarianism Is"),
        ("cap-3-sancao", "Cap. III — Da Sanção Última do Princípio de Utilidade", "Chapter III · Of the Ultimate Sanction"),
        ("cap-4-prova", "Cap. IV — Que Espécie de Prova Admite o Princípio", "Chapter IV · Of What Sort of Proof"),
        ("cap-5-justica", "Cap. V — A Relação entre Justiça e Utilidade", "Chapter V · On the Connexion Between Justice and Utility"),
    ]
    assert len(ch_starts) == 6, f"Capítulos de Utilitarianism não encontrados: {ch_starts}"
    sections = []
    for i, (sid, t, sub) in enumerate(meta):
        ps = pg_lines_to_paras(lines[ch_starts[i] + 1 : ch_starts[i + 1]])
        assert ps, f"Vazio: {sid}"
        sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": ps})
    save_source(
        "utilitarismo",
        "Utilitarismo",
        "Utilitarianism (1861)",
        "en",
        "John Stuart Mill (inglês · Project Gutenberg #11224)",
        "Domínio Público · Project Gutenberg #11224",
        "https://www.gutenberg.org/ebooks/11224",
        sections,
    )


def main():
    build_contrat()
    build_desigualdade()
    build_on_liberty()
    build_utilitarianism()


if __name__ == "__main__":
    main()

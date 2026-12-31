#!/usr/bin/env python3
"""Baixa e estrutura as 7 fontes originais do Lote A (v58):
- Epicuro (el.wikisource.org — grc):
  - carta-a-meneceu (Επιστολή προς Μενοικέα)
  - maximas-principais (Κύριαι Δόξαι)
- Blaise Pascal (fr.wikisource.org — fr):
  - pensamentos-pascal (Pensées, éd. Brunschvicg, Sections I–XIV)
- Gottfried Wilhelm Leibniz (fr.wikisource.org — fr):
  - monadologia (Monadologie, éd. Gerhardt 1885)
  - discurso-de-metafisica (Discours de métaphysique)
- Francis Bacon (Project Gutenberg — en):
  - novum-organum (PG #45988)
  - ensaios-bacon (PG #575)

Uso:
    python3 -B scripts/fetch_lote_a_classics.py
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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "lote-a-classics"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational philosophy wiki)"


def fetch_bytes(url: str, name: str, timeout: int = 45) -> bytes:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 150:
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


def fetch_ws(lang: str, title: str) -> str:
    key = hashlib.sha1(f"{lang}:{title}".encode("utf-8")).hexdigest()[:14]
    api = (
        f"https://{lang}.wikisource.org/w/api.php?action=parse&page="
        + urllib.parse.quote(title)
        + "&prop=text&format=json&redirects=1"
    )
    raw = fetch_text(api, f"ws_{lang}_{key}.json")
    d = json.loads(raw)
    if "error" in d:
        raise RuntimeError(f"{lang}.wikisource {title} -> {d['error']}")
    return d["parse"]["text"]["*"]


def split_long(p: str, max_chars: int = 1800) -> list[str]:
    p = re.sub(r"\s+", " ", p).replace("\ufffd", "").strip()
    if len(p) <= max_chars:
        return [p] if p else []
    sents = re.split(r"(?<=[.!?;:·])\s+", p)
    out, buf = [], ""
    for s in sents:
        if not s:
            continue
        if len(s) > max_chars:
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


def clean_html_text(s: str) -> str:
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<sup[^>]*class=[\"'][^\"']*reference[^\"']*[\"'][^>]*>.*?</sup>", "", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_mod.unescape(s)
    s = re.sub(r"\[\d+\]", "", s)
    s = s.replace("\u00a0", " ").replace("\ufffd", "")
    # Remove MediaWiki == headings ==
    s = re.sub(r"==+\s*([^=]+?)\s*==+", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def ws_paras(html_str: str, min_len: int = 18) -> list[str]:
    html_str = re.sub(
        r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport)[^\"']*[\"'][^>]*>.*?</table>",
        " ",
        html_str,
        flags=re.S | re.I,
    )
    html_str = re.sub(
        r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint|reflist|mw-references-wrap|footnoterule)[^\"']*[\"'][^>]*>.*?</div>",
        " ",
        html_str,
        flags=re.S | re.I,
    )
    # Remove references <ol class="references">
    html_str = re.sub(r"<ol[^>]*class=[\"'][^\"']*references[^\"']*[\"'][^>]*>.*?</ol>", " ", html_str, flags=re.S | re.I)
    out = []
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I):
        t = clean_html_text(m.group(1))
        if len(t) < min_len:
            continue
        low = t.lower()
        if "wikisource" in low or "βικιθήκη" in low:
            continue
        out.extend(split_long(t))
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
        lines = [ln.strip() for ln in raw_p.splitlines() if ln.strip()]
        if not lines:
            continue
        joined = " ".join(lines)
        joined = re.sub(r"\[Illustration[^\]]*\]", "", joined)
        joined = joined.replace("_", "").replace("\ufffd", "")
        joined = re.sub(r"</?(?:i|b|em|strong|p|br|span|div)(?:\s*/?>|\s+[^>]*>)", "", joined, flags=re.I)
        joined = re.sub(r"\s+", " ", joined).strip()
        if len(joined) < 12:
            continue
        if re.search(r"\.{5,}", joined):
            continue
        if re.fullmatch(r"[-=*_\s\d.,;:£sd]+", joined):
            continue
        if re.search(r"(?:Transcriber['’]s note|Produced by|END OF THE PROJECT GUTENBERG)", joined, flags=re.I):
            continue
        out.extend(split_long(joined))
    return out


def chunk_paragraphs(paras: list[str], titles: list[tuple[str, str, str]]) -> list[dict]:
    n = len(titles)
    total = len(paras)
    secs = []
    for i, (sid, tpt, torig) in enumerate(titles):
        st = (i * total) // n
        en = ((i + 1) * total) // n
        secs.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": paras[st:en]})
    return secs


def write_source(slug: str, title_pt: str, title_orig: str, lang: str, translator: str, license_str: str, source_url: str, sections: list[dict]) -> None:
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
    (OUT / f"{slug}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:28s} | {lang:3s} | {len(clean_sections):2d} seções | {pc:4d}p | {wc:7,d}w")


# ---------------------------------------------------------------------------
# 1. EPICURO (el.wikisource.org — GRC)
# ---------------------------------------------------------------------------
def build_epicuro():
    # Carta a Meneceu
    html_m = fetch_ws("el", "Επιστολή προς Μενοικέα")
    ps_m = ws_paras(html_m, min_len=25)
    # Trim trailing Diogenes Laertius citation if very short
    titles_m = [
        ("parte-1", "§§122–126 — Filosofia, Deuses e Indiferença à Morte", "§§122–126 — Φιλοσοφία, θεοί καὶ θάνατος"),
        ("parte-2", "§§127–131 — Os Desejos e o Prazer como Ausência de Dor", "§§127–131 — Ἐπιθυμίαι καὶ ἡδονή"),
        ("parte-3", "§§132–135 — Prudência, Destino e Vida Bem-Aventurada", "§§132–135 — Φρόνησις καὶ εὐδαιμονία"),
    ]
    write_source(
        "carta-a-meneceu",
        "Carta a Meneceu",
        "Ἐπιστολὴ πρὸς Μενοικέα",
        "grc",
        "Wikisource EL (Grego Antigo · Diógenes Laércio X)",
        "Domínio Público · Wikisource EL",
        "https://el.wikisource.org/wiki/%CE%95%CF%80%CE%B9%CF%83%CF%84%CE%BF%CE%BB%CE%AE_%CF%80%CF%81%CE%BF%CF%82_%CE%9C%CE%B5%CE%BD%CE%BF%CE%B9%CE%BA%CE%AD%CE%B1",
        chunk_paragraphs(ps_m, titles_m),
    )

    # Máximas Principais (40 máximas)
    html_k = fetch_ws("el", "Κύριαι Δόξαι")
    ps_k = ws_paras(html_k, min_len=16)
    # Also capture <li> items if Wikisource uses lists for the 40 maxims
    if len(ps_k) < 20:
        ps_k = []
        for m in re.finditer(r"<(?:p|li)[^>]*>(.*?)</(?:p|li)>", html_k, flags=re.S | re.I):
            t = clean_html_text(m.group(1))
            if len(t) >= 20 and "βικιθήκη" not in t.lower() and "wikisource" not in t.lower():
                ps_k.extend(split_long(t))
    titles_k = [
        ("maximas-1-10", "Máximas I–X — Tetrapharmakos e Medida do Prazer", "Κύριαι Δόξαι I–X"),
        ("maximas-11-20", "Máximas XI–XX — Ciência da Natureza e Limites", "Κύριαι Δόξαι XI–XX"),
        ("maximas-21-30", "Máximas XXI–XXX — Amizade e Classificação dos Desejos", "Κύριαι Δόξαι XXI–XXX"),
        ("maximas-31-40", "Máximas XXXI–XL — Justiça Natural e Convívio Seguro", "Κύριαι Δόξαι XXXI–XL"),
    ]
    write_source(
        "maximas-principais",
        "Máximas Principais",
        "Κύριαι Δόξαι",
        "grc",
        "Wikisource EL (Grego Antigo · Diógenes Laércio X)",
        "Domínio Público · Wikisource EL",
        "https://el.wikisource.org/wiki/%CE%9A%CF%8D%CF%81%CE%B9%CE%B1%CE%B9_%CE%94%CF%8C%CE%BE%CE%B1%CE%B9",
        chunk_paragraphs(ps_k, titles_k),
    )


# ---------------------------------------------------------------------------
# 2. BLAISE PASCAL (fr.wikisource.org — FR)
# ---------------------------------------------------------------------------
def build_pascal():
    defs = [
        ("sec-01", "Seção I — Espírito de Geometria e Espírito de Finura", "Section I — Pensées sur l'esprit et sur le style", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section I"),
        ("sec-02-1", "Seção II (Parte 1) — Miséria do Homem sem Deus", "Section II-1 — Misère de l'homme sans Dieu", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section II-1"),
        ("sec-02-2", "Seção II (Parte 2) — Divertimento e Imaginação", "Section II-2 — Divertissement et imagination", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section II-2"),
        ("sec-03", "Seção III — Da Necessidade da Aposta", "Section III — De la nécessité du pari", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section III"),
        ("sec-04", "Seção IV — Dos Meios de Crer", "Section IV — Des moyens de croire", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section IV"),
        ("sec-05", "Seção V — Justiça e Razão dos Efeitos", "Section V — La justice et la raison des effets", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section V"),
        ("sec-06", "Seção VI — Os Filósofos e o Caniço Pensante", "Section VI — Les philosophes", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section VI"),
        ("sec-07", "Seção VII — A Moral e a Doutrina", "Section VII — La morale et la doctrine", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section VII"),
        ("sec-08", "Seção VIII — Os Fundamentos da Religião Cristã", "Section VIII — Les fondements de la religion", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section VIII"),
        ("sec-09", "Seção IX — A Perpetuidade", "Section IX — La perpétuité", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section IX"),
        ("sec-10", "Seção X — As Figuras", "Section X — Les figuratifs", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section X"),
        ("sec-11", "Seção XI — As Profecias", "Section XI — Les prophéties", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section XI"),
        ("sec-12", "Seção XII — Provas de Jesus Cristo", "Section XII — Preuves de Jésus-Christ", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section XII"),
        ("sec-13", "Seção XIII — Os Milagres", "Section XIII — Les miracles", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section XIII"),
        ("sec-14", "Seção XIV — Fragmentos Polêmicos e Finais", "Section XIV — Fragments polémiques", "Pensées (Pascal, éd. Brunschvicg)/Pensées/Section XIV"),
    ]
    secs = []
    for sid, tpt, torig, ws_title in defs:
        ps = ws_paras(fetch_ws("fr", ws_title), min_len=20)
        secs.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "pensamentos-pascal",
        "Pensamentos",
        "Pensées",
        "fr",
        "Wikisource FR (Edição Brunschvicg)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/Pens%C3%A9es_(Pascal,_%C3%A9d._Brunschvicg)",
        secs,
    )


# ---------------------------------------------------------------------------
# 3. GOTTFRIED WILHELM LEIBNIZ (fr.wikisource.org — FR)
# ---------------------------------------------------------------------------
def build_leibniz():
    ps_mon = ws_paras(fetch_ws("fr", "Monadologie (Édition Gerhardt, 1885)"), min_len=15)
    titles_mon = [
        ("parte-1", "§§1–30 — Substâncias Simples, Percepção e Apercepção", "§§1–30 — Les monades simples"),
        ("parte-2", "§§31–60 — Razão Suficiente, Deus e Melhor dos Mundos", "§§31–60 — Raison suffisante et mondes possibles"),
        ("parte-3", "§§61–90 — Harmonia Preestabelecida e Cidade de Deus", "§§61–90 — Harmonie préétablie"),
    ]
    write_source(
        "monadologia",
        "Monadologia",
        "La Monadologie",
        "fr",
        "Wikisource FR (Edição Gerhardt, 1885)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/Monadologie_(%C3%89dition_Gerhardt,_1885)",
        chunk_paragraphs(ps_mon, titles_mon),
    )

    ps_disc = ws_paras(fetch_ws("fr", "Discours de métaphysique"), min_len=20)
    titles_disc = [
        ("parte-1", "§§1–13 — Perfeição Divina e Noção de Substância Individual", "§§1–13 — Substance individuelle"),
        ("parte-2", "§§14–25 — Expressão, Força e Crítica às Ideias Claras", "§§14–25 — Force et idées"),
        ("parte-3", "§§26–37 — Almas, Liberdade e Harmonia dos Espíritos", "§§26–37 — Esprits et grâce"),
    ]
    write_source(
        "discurso-de-metafisica",
        "Discurso de Metafísica",
        "Discours de métaphysique",
        "fr",
        "Wikisource FR (Original em Francês)",
        "Domínio Público · Wikisource FR",
        "https://fr.wikisource.org/wiki/Discours_de_m%C3%A9taphysique",
        chunk_paragraphs(ps_disc, titles_disc),
    )


# ---------------------------------------------------------------------------
# 4. FRANCIS BACON (Project Gutenberg — EN)
# ---------------------------------------------------------------------------
def build_bacon():
    # Novum Organum (PG #45988)
    raw_no = strip_gutenberg(fetch_text("https://www.gutenberg.org/cache/epub/45988/pg45988.txt", "pg45988_novum.txt"))
    # Start at Book I / Preface or "FRANCIS OF VERULAM"
    st_no = raw_no.find("BOOK I.")
    if st_no < 0:
        st_no = raw_no.find("APHORISMS")
    if st_no > 0:
        # Step back to include preface if "PREFACE" appears cleanly
        pf = raw_no.rfind("PREFACE", 0, st_no)
        raw_no = raw_no[pf if pf >= 0 and st_no - pf < 15000 else st_no:]
    ps_no = clean_pg_block(raw_no)
    titles_no = [
        ("parte-1", "Livro I (Parte 1) — Aforismos e Crítica à Filosofia Antiga", "Book I (Part 1) — Aphorisms"),
        ("parte-2", "Livro I (Parte 2) — Os 4 Ídolos da Mente", "Book I (Part 2) — The Four Idols"),
        ("parte-3", "Livro I (Parte 3) — Falsas Filosofias e Esperança da Ciência", "Book I (Part 3) — Signs and Causes"),
        ("parte-4", "Livro II (Parte 1) — Tábuas de Presença, Ausência e Graus", "Book II (Part 1) — Tables of Discovery"),
        ("parte-5", "Livro II (Parte 2) — Instâncias Prerrogativas e Indução", "Book II (Part 2) — Prerogative Instances"),
    ]
    write_source(
        "novum-organum",
        "Novum Organum",
        "Novum Organum",
        "en",
        "Project Gutenberg #45988 (Tradução clássica EN em domínio público)",
        "Domínio Público · Project Gutenberg",
        "https://www.gutenberg.org/ebooks/45988",
        chunk_paragraphs(ps_no, titles_no),
    )

    # Essays (PG #575)
    raw_es = strip_gutenberg(fetch_text("https://www.gutenberg.org/cache/epub/575/pg575.txt", "pg575_essays.txt"))
    # Skip frontmatter TOC: jump to first body essay "I. OF TRUTH" (last occurrence)
    m_truth = list(re.finditer(r"(?:I\.|1\.)\s+OF TRUTH", raw_es, flags=re.I))
    if m_truth:
        raw_es = raw_es[m_truth[-1].start():]
    ps_es = clean_pg_block(raw_es)
    titles_es = [
        ("parte-1", "Ensaios I–XV — Verdade, Morte, Vingança e Adversidade", "Essays I–XV"),
        ("parte-2", "Ensaios XVI–XXX — Ateísmo, Superstição, Sabedoria e Saúde", "Essays XVI–XXX"),
        ("parte-3", "Ensaios XXXI–XLIV — Suspeita, Discurso, Natureza e Fortuna", "Essays XXXI–XLIV"),
        ("parte-4", "Ensaios XLV–LVIII — Edifícios, Jardins, Estudos e Vicissitudes", "Essays XLV–LVIII"),
    ]
    write_source(
        "ensaios-bacon",
        "Ensaios",
        "Essays or Counsels, Civil and Moral",
        "en",
        "Project Gutenberg #575 (Original em Inglês)",
        "Domínio Público · Project Gutenberg",
        "https://www.gutenberg.org/ebooks/575",
        chunk_paragraphs(ps_es, titles_es),
    )


def main() -> None:
    print("=== Extraindo 7 obras do Lote A (v58): Epicuro, Pascal, Leibniz, Bacon ===")
    build_epicuro()
    build_pascal()
    build_leibniz()
    build_bacon()
    print("=== Lote A concluído! ===")


if __name__ == "__main__":
    main()

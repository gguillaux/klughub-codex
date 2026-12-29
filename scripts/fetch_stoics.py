#!/usr/bin/env python3
"""Baixa e estrutura as 4 obras estoicas (Grego Antigo & Latim) em data/sources/<slug>.json:
- meditacoes (Marco Aurélio · Perseus tlg0562.tlg001.perseus-grc2.xml · 12 Livros)
- enquiridio (Epicteto · Perseus tlg0557.tlg002.perseus-grc2.xml · 53 capítulos em 6 seções)
- sobre-a-brevidade-da-vida (Sêneca · la.wikisource.org/wiki/De_brevitate_vitae)
- cartas-a-lucilio (Sêneca · la.wikisource.org/wiki/Epistulae_morales_ad_Lucilium/Liber_I..III)

Uso:
    python3 -B scripts/fetch_stoics.py
"""

from __future__ import annotations

import html as html_mod
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "stoics"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (educational philosophy wiki)"


def fetch(url: str, name: str, timeout: int = 30) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 200:
        return p.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", errors="replace")
    p.write_text(raw, encoding="utf-8")
    time.sleep(0.3)
    return raw


def fetch_ws_html(lang: str, title: str, cache_name: str) -> str:
    api = (
        f"https://{lang}.wikisource.org/w/api.php?action=parse"
        f"&page={urllib.parse.quote(title)}&prop=text&format=json&redirects=1"
    )
    raw = fetch(api, cache_name)
    data = json.loads(raw)
    if "error" in data:
        raise RuntimeError(f"Wikisource {lang}:{title} -> {data['error']}")
    return data["parse"]["text"]["*"]


def clean_text(s: str) -> str:
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<sup[^>]*class=[\"'][^\"']*reference[^\"']*[\"'][^>]*>.*?</sup>", "", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_mod.unescape(s)
    s = re.sub(r"\[\d+\]", "", s)
    s = s.replace("\u00a0", " ").replace("\ufffd", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def ws_html_to_paras(html_str: str) -> list[str]:
    # Strip navboxes, header templates, TOC, footnotes lists
    html_str = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:ws-noexport|noprint|mw-heading|toc|header|navbox|reflist|prp-pages-output)[^\"']*[\"'][^>]*>", lambda m: m.group(0), html_str)
    html_str = re.sub(r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport)[^\"']*[\"'][^>]*>.*?</table>", " ", html_str, flags=re.S | re.I)
    html_str = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint)[^\"']*[\"'][^>]*>.*?</div>", " ", html_str, flags=re.S | re.I)
    blocks = re.findall(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I)
    paras = []
    for b in blocks:
        t = clean_text(b)
        if len(t) < 20:
            continue
        if re.match(r"^(?:Ad |De |Liber |Epistula |←|→|«|»)", t) and len(t) < 55:
            continue
        if "wikisource" in t.lower() or "categoria:" in t.lower():
            continue
        paras.append(t)
    return paras


def xml_local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_node_text(el: ET.Element) -> str:
    parts = []
    def walk(node):
        tag = xml_local(node.tag)
        if tag in ("note", "bibl", "head", "gap", "del"):
            return
        if node.text:
            parts.append(node.text)
        for ch in node:
            walk(ch)
            if ch.tail:
                parts.append(ch.tail)
    walk(el)
    txt = " ".join(parts)
    txt = txt.replace("\u00a0", " ").replace("\ufffd", "")
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def split_long(p: str, max_chars: int = 1900) -> list[str]:
    if len(p) <= max_chars:
        return [p]
    sents = re.split(r"(?<=[.!?;·])\s+", p)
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
    print(f"✓ {slug:28s} | {len(sections):2d} seções | {np:4d}p | {wc:6,d} palavras")


def build_meditacoes():
    url = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0562/tlg001/tlg0562.tlg001.perseus-grc2.xml"
    xml_txt = fetch(url, "marcus_aurelius.xml")
    root = ET.fromstring(xml_txt)
    book_titles = [
        ("livro-1", "Livro I — Dívidas e Exemplos Morais", "Τὰ εἰς ἑαυτόν · Αʹ"),
        ("livro-2", "Livro II — À Margem do Rio Granua", "Τὰ εἰς ἑαυτόν · Βʹ"),
        ("livro-3", "Livro III — Em Carnunto: A Cidade Interior", "Τὰ εἰς ἑαυτόν · Γʹ"),
        ("livro-4", "Livro IV — O Retiro na Própria Alma", "Τὰ εἰς ἑαυτόν · Δʹ"),
        ("livro-5", "Livro V — Acordar para o Dever Humano", "Τὰ εἰς ἑαυτόν · Εʹ"),
        ("livro-6", "Livro VI — A Razão Cósmica e a Justiça", "Τὰ εἰς ἑαυτόν · ΣΤʹ"),
        ("livro-7", "Livro VII — Equilíbrio Diante da Mudança", "Τὰ εἰς ἑαυτόν · Ζʹ"),
        ("livro-8", "Livro VIII — A Cidadela do Intelecto", "Τὰ εἰς ἑαυτόν · Ηʹ"),
        ("livro-9", "Livro IX — A Verdade como Lei da Natureza", "Τὰ εἰς ἑαυτόν · Θʹ"),
        ("livro-10", "Livro X — Aceitar o Destino com Serenidade", "Τὰ εἰς ἑαυτόν · Ιʹ"),
        ("livro-11", "Livro XI — Notas Sobre a Alma Racional", "Τὰ εἰς ἑαυτόν · ΙΑʹ"),
        ("livro-12", "Livro XII — O Breve Instante Presente", "Τὰ εἰς ἑαυτόν · ΙΒʹ"),
    ]
    sections = []
    for el in root.iter():
        if xml_local(el.tag) == "div" and el.get("subtype") == "book":
            n = int(el.get("n", "0"))
            if not (1 <= n <= 12):
                continue
            sid, t, sub = book_titles[n - 1]
            paras = []
            for ch in el.iter():
                if xml_local(ch.tag) == "div" and ch.get("subtype") == "chapter":
                    cn = ch.get("n", "")
                    txt = extract_node_text(ch)
                    if txt:
                        pref = f"[{n}.{cn}] {txt}" if cn else txt
                        paras.extend(split_long(pref))
            if not paras:
                txt = extract_node_text(el)
                if txt:
                    paras.extend(split_long(txt))
            assert paras, f"Livro vazio em Meditações: {n}"
            sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": paras})
    save_source(
        "meditacoes",
        "Meditações",
        "Τὰ εἰς ἑαυτόν (Ta eis heauton, c. 170–180 d.C.)",
        "grc",
        "Marco Aurélio (grego antigo · Perseus Digital Library)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        url,
        sections,
    )


def build_enquiridio():
    url = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0557/tlg002/tlg0557.tlg002.perseus-grc2.xml"
    xml_txt = fetch(url, "epictetus_ench.xml")
    root = ET.fromstring(xml_txt)
    chaps = []
    for el in root.iter():
        if xml_local(el.tag) == "div" and el.get("subtype") in ("chapter", "section"):
            n = el.get("n", "")
            if not n.isdigit():
                continue
            txt = extract_node_text(el)
            if txt:
                chaps.append((int(n), txt))
    # Deduplicate by chapter num keeping first
    seen = {}
    for n, t in chaps:
        if n not in seen:
            seen[n] = t
    ordered = sorted(seen.items())
    groups = [
        ("parte-1-controle", "Capítulos 1–10 — O Que Depende de Nós", "Ἐγχειρίδιον · κεφ. αʹ–ιʹ", 1, 10),
        ("parte-2-juizos", "Capítulos 11–21 — Juízos, Desejos e Serenidade", "Ἐγχειρίδιον · κεφ. ιαʹ–καʹ", 11, 21),
        ("parte-3-vocacao", "Capítulos 22–31 — Filosofia Prática e Dever Cívico", "Ἐγχειρίδιον · κεφ. κβʹ–λαʹ", 22, 31),
        ("parte-4-conduta", "Capítulos 32–42 — Prudência, Relações e Austeridade", "Ἐγχειρίδιον · κεφ. λβʹ–μβʹ", 32, 42),
        ("parte-5-fecho", "Capítulos 43–53 — O Sábio e as Máximas Finais", "Ἐγχειρίδιον · κεφ. μγʹ–νγʹ", 43, 53),
    ]
    sections = []
    for sid, t, sub, lo, hi in groups:
        paras = []
        for n, txt in ordered:
            if lo <= n <= hi:
                paras.extend(split_long(f"[{n}] {txt}"))
        assert paras, f"Seção vazia em Enquirídio: {sid}"
        sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": paras})
    save_source(
        "enquiridio",
        "Enquirídio (Manual)",
        "Ἐγχειρίδιον (Encheiridion, c. 125 d.C.)",
        "grc",
        "Epicteto (comp. Arriano · Perseus Digital Library)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        url,
        sections,
    )


def build_brevidade():
    html_str = fetch_ws_html("la", "De_brevitate_vitae", "seneca_brevitate.json")
    # Try subpages if main page is just an index
    paras = ws_html_to_paras(html_str)
    if len(paras) < 10:
        # Fetch chapters 1..20 subpages if needed
        all_p = []
        for i in range(1, 21):
            try:
                ch_html = fetch_ws_html("la", f"De_brevitate_vitae/{i}", f"seneca_brev_{i}.json")
                cp = ws_html_to_paras(ch_html)
                if cp:
                    all_p.append((i, cp))
            except Exception:
                pass
        if all_p:
            paras = [f"[{i}] " + " ".join(cp) for i, cp in all_p]
    assert len(paras) >= 10, f"De brevitate vitae muito curto: {len(paras)}p"
    # Partition evenly into 4 logical sections
    n = len(paras)
    cuts = [0, n // 4, n // 2, (3 * n) // 4, n]
    meta = [
        ("secao-1-queixa", "Parte I — A Falsa Queixa sobre a Brevidade", "De brevitate vitae · I–V"),
        ("secao-2-ocupados", "Parte II — A Vida dos Ocupados e o Tempo Perdido", "De brevitate vitae · VI–X"),
        ("secao-3-presente", "Parte III — Posse do Presente e Ócio Filosófico", "De brevitate vitae · XI–XV"),
        ("secao-4-liberdade", "Parte IV — A Verdadeira Liberdade do Sábio", "De brevitate vitae · XVI–XX"),
    ]
    sections = []
    for idx, (sid, t, sub) in enumerate(meta):
        chunk = [x for p in paras[cuts[idx] : cuts[idx + 1]] for x in split_long(p)]
        if chunk:
            sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": chunk})
    save_source(
        "sobre-a-brevidade-da-vida",
        "Sobre a Brevidade da Vida",
        "De brevitate vitae (c. 49 d.C.)",
        "la",
        "Lúcio Aneu Sêneca (latim · Wikisource LA)",
        "Domínio Público · Wikisource LA",
        "https://la.wikisource.org/wiki/De_brevitate_vitae",
        sections,
    )


def build_cartas():
    # Fetch Books I, II, III (Epistulae 1–29) from Latin Wikisource
    books = [
        ("livro-1", "Livro I — Cartas 1 a 12 (O Valor do Tempo)", "Epistulae morales · Liber I", "Epistulae_morales_ad_Lucilium/Liber_I"),
        ("livro-2", "Livro II — Cartas 13 a 21 (Fortaleza e Independência)", "Epistulae morales · Liber II", "Epistulae_morales_ad_Lucilium/Liber_II"),
        ("livro-3", "Livro III — Cartas 22 a 29 (Liberdade e Serenidade)", "Epistulae morales · Liber III", "Epistulae_morales_ad_Lucilium/Liber_III"),
    ]
    sections = []
    for sid, t, sub, ws_title in books:
        html_str = fetch_ws_html("la", ws_title, f"seneca_{sid}.json")
        paras = [x for p in ws_html_to_paras(html_str) for x in split_long(p)]
        assert len(paras) >= 5, f"Cartas a Lucílio {sid} curto demais: {len(paras)}p"
        sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": paras})
    save_source(
        "cartas-a-lucilio",
        "Cartas a Lucílio (Livros I–III)",
        "Epistulae morales ad Lucilium (Livros I–III, Cartas 1–29)",
        "la",
        "Lúcio Aneu Sêneca (latim · Wikisource LA)",
        "Domínio Público · Wikisource LA",
        "https://la.wikisource.org/wiki/Epistulae_morales_ad_Lucilium",
        sections,
    )


def main():
    build_meditacoes()
    build_enquiridio()
    build_brevidade()
    build_cartas()


if __name__ == "__main__":
    main()

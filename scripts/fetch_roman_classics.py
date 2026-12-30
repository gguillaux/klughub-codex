#!/usr/bin/env python3
"""Baixa e estrutura os clássicos latinos de Lucrécio e Cícero (Perseus canonical-latinLit) em data/sources/:
- sobre-a-natureza-das-coisas (Lucrécio · De Rerum Natura · 6 Livros em blocos poéticos)
- dos-deveres (Cícero · De Officiis · 3 Livros)
- sobre-a-amizade (Cícero · Laelius de Amicitia · 4 seções)
- sobre-a-velhice (Cícero · Cato Maior de Senectute · 4 seções)

Uso:
    python3 -B scripts/fetch_roman_classics.py
"""

from __future__ import annotations

import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "roman_classics"
OUT = ROOT / "data" / "sources"
BASE = "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"
NS = {"t": "http://www.tei-c.org/ns/1.0"}


def fetch(url: str, name: str) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 200:
        return p.read_text(encoding="utf-8", errors="replace")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=35).read().decode("utf-8", errors="replace")
    p.write_text(raw, encoding="utf-8")
    time.sleep(0.25)
    return raw


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_text(el: ET.Element) -> str:
    parts = []
    def walk(node):
        t = local_tag(node.tag)
        if t in ("note", "bibl", "head", "gap", "del", "add"):
            return
        if node.text:
            parts.append(node.text)
        for ch in node:
            walk(ch)
            if ch.tail:
                parts.append(ch.tail)
    walk(el)
    txt = " ".join(parts).replace("\u00a0", " ").replace("\ufffd", "")
    txt = re.sub(r"\s+", " ", txt).strip()
    txt = re.sub(r"\s+([,.;:!?])", r"\1", txt)
    return txt


def split_long(p: str, max_chars: int = 1850) -> list[str]:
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


def save_source(slug, title_pt, title_orig, translator, url, sections):
    sections = [s for s in sections if s["paragraphs"]]
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": "la",
        "translator": translator,
        "license": "CC BY-SA 4.0 · Perseus Digital Library",
        "sourceUrl": url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    np = sum(len(s["paragraphs"]) for s in sections)
    print(f"✓ {slug:32s} | {len(sections):2d} seções | {np:4d}p | {wc:6,d} palavras")


def build_lucretius():
    url = f"{BASE}/phi0550/phi001/phi0550.phi001.perseus-lat1.xml"
    root = ET.fromstring(fetch(url, "lucretius_drn.xml"))
    roman = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V", "6": "VI"}
    titles = {
        "1": ("livro-1", "Livro I — Hino a Vênus, Átomos e Vazio", "Liber I"),
        "2": ("livro-2", "Livro II — Movimento Atômico, Clinamen e Mundos", "Liber II"),
        "3": ("livro-3", "Livro III — Natureza da Alma e Fim do Medo da Morte", "Liber III"),
        "4": ("livro-4", "Livro IV — Simulacros, Sentidos e Paixão", "Liber IV"),
        "5": ("livro-5", "Livro V — Cosmologia, Origem da Vida e Civilização", "Liber V"),
        "6": ("livro-6", "Livro VI — Fenômenos Naturais e a Peste de Atenas", "Liber VI"),
    }
    sections = []
    for bk in root.findall(".//t:div[@subtype='book']", NS):
        bn = bk.attrib.get("n", "1")
        sid, title, orig = titles.get(bn, (f"livro-{bn}", f"Livro {bn}", f"Liber {bn}"))
        lines = []
        for idx, l in enumerate(bk.findall(".//t:l", NS), 1):
            txt = extract_text(l)
            if txt:
                lnum = l.attrib.get("n")
                num = int(lnum) if lnum and lnum.isdigit() else idx
                lines.append((num, txt))
        # Group into crisp poetic stanzas of 16 lines
        paras = []
        step = 16
        for i in range(0, len(lines), step):
            chunk = lines[i : i + step]
            start_n, end_n = chunk[0][0], chunk[-1][0]
            block = " ".join(t for _, t in chunk)
            paras.append(f"[{roman.get(bn, bn)}, {start_n}–{end_n}] {block}")
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": paras})
    save_source(
        "sobre-a-natureza-das-coisas",
        "Sobre a Natureza das Coisas",
        "De Rerum Natura",
        "William Ellery Leonard / Perseus Digital Library (Latim)",
        url,
        sections,
    )


def build_de_officiis():
    url = f"{BASE}/phi0474/phi055/phi0474.phi055.perseus-lat2.xml"
    root = ET.fromstring(fetch(url, "cicero_de_officiis.xml"))
    titles = {
        "1": ("livro-1", "Livro I — O Honesto (Honestum) e as Quatro Virtudes", "Liber I"),
        "2": ("livro-2", "Livro II — O Útil (Utile), Glória e Beneficência", "Liber II"),
        "3": ("livro-3", "Livro III — Conflito Aparente entre Honesto e Útil", "Liber III"),
    }
    sections = []
    for bk in root.findall(".//t:div[@subtype='book']", NS):
        bn = bk.attrib.get("n", "1")
        sid, title, orig = titles.get(bn, (f"livro-{bn}", f"Livro {bn}", f"Liber {bn}"))
        paras = []
        secs = bk.findall(".//t:div[@subtype='section']", NS)
        if secs:
            for sc in secs:
                sn = sc.attrib.get("n", "")
                txt = extract_text(sc)
                if len(txt) >= 15:
                    if sn:
                        txt = f"[{sn}] {txt}"
                    paras.extend(split_long(txt, 1850))
        else:
            for p in bk.findall(".//t:p", NS):
                txt = extract_text(p)
                if len(txt) >= 15:
                    paras.extend(split_long(txt, 1850))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": paras})
    save_source(
        "dos-deveres",
        "Dos Deveres",
        "De Officiis",
        "Walter Miller / Perseus Digital Library (Latim)",
        url,
        sections,
    )


def build_cicero_grouped(slug, title_pt, title_orig, path_suffix, cache_name, ranges):
    url = f"{BASE}/{path_suffix}"
    root = ET.fromstring(fetch(url, cache_name))
    secs = []
    for sc in root.findall(".//t:div[@subtype='section']", NS):
        sn = sc.attrib.get("n", "")
        num = int(sn) if sn.isdigit() else len(secs) + 1
        txt = extract_text(sc)
        if len(txt) >= 15:
            secs.append((num, f"[{num}] {txt}"))
    sections = []
    for sid, title, orig, a, b in ranges:
        ps = []
        for num, txt in secs:
            if a <= num <= b:
                ps.extend(split_long(txt, 1850))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        slug,
        title_pt,
        title_orig,
        "Perseus Digital Library (Latim)",
        url,
        sections,
    )


def main():
    print("→ Baixando clássicos latinos de Lucrécio e Cícero (Perseus)…")
    build_lucretius()
    build_de_officiis()
    build_cicero_grouped(
        "sobre-a-amizade",
        "Sobre a Amizade",
        "Laelius de Amicitia",
        "phi0474/phi052/phi0474.phi052.perseus-lat2.xml",
        "cicero_amicitia.xml",
        [
            ("parte-1", "§§1–25 — Encontro, Memória de Cipião e Louvor da Amizade", "§§1–25", 1, 25),
            ("parte-2", "§§26–55 — Origem Natural, Virtude e Limites Éticos", "§§26–55", 26, 55),
            ("parte-3", "§§56–80 — Deveres, Sinceridade e Constância", "§§56–80", 56, 80),
            ("parte-4", "§§81–104 — Adulação, Verdade e Imortalidade do Afeto", "§§81–104", 81, 200),
        ],
    )
    build_cicero_grouped(
        "sobre-a-velhice",
        "Sobre a Velhice",
        "Cato Maior de Senectute",
        "phi0474/phi051/phi0474.phi051.perseus-lat2.xml",
        "cicero_senectute.xml",
        [
            ("parte-1", "§§1–26 — Apresentação e Defesa da Sabedoria na Velhice", "§§1–26", 1, 26),
            ("parte-2", "§§27–50 — Força, Saúde e Prazeres Moderados", "§§27–50", 27, 50),
            ("parte-3", "§§51–66 — Agricultura, Autoridade e Respeito Cívico", "§§51–66", 51, 66),
            ("parte-4", "§§67–85 — Serenidade Diante da Morte e Esperança na Alma", "§§67–85", 67, 200),
        ],
    )


if __name__ == "__main__":
    main()

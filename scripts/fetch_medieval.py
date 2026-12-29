#!/usr/bin/env python3
"""Baixa e estrutura as 2 obras medievais em Latim (Wikisource LA) em data/sources/<slug>.json:
- confissoes (Santo Agostinho · 13 Livros completos)
- o-ente-e-a-essencia (Tomás de Aquino · Prólogo + 6 Capítulos)

Uso:
    python3 -B scripts/fetch_medieval.py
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
CACHE = ROOT / ".cache" / "medieval"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (educational philosophy wiki)"


def fetch_ws_html(title: str, cache_name: str) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / cache_name
    if p.exists() and p.stat().st_size > 200:
        data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        return data["parse"]["text"]["*"]
    api = (
        f"https://la.wikisource.org/w/api.php?action=parse"
        f"&page={urllib.parse.quote(title)}&prop=text&format=json&redirects=1"
    )
    req = urllib.request.Request(api, headers={"User-Agent": "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational wiki)"})
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                wait = 4 * (attempt + 1)
                print(f"  ⏳ Wikisource 429 em {title}, aguardando {wait}s…")
                time.sleep(wait)
            else:
                raise
    data = json.loads(raw)
    if "error" in data:
        raise RuntimeError(f"Wikisource LA:{title} -> {data['error']}")
    p.write_text(raw, encoding="utf-8")
    time.sleep(1.5)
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
    html_str = re.sub(r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport)[^\"']*[\"'][^>]*>.*?</table>", " ", html_str, flags=re.S | re.I)
    html_str = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint)[^\"']*[\"'][^>]*>.*?</div>", " ", html_str, flags=re.S | re.I)
    blocks = re.findall(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I)
    paras = []
    for b in blocks:
        t = clean_text(b)
        if len(t) < 25:
            continue
        if "wikisource" in t.lower() or "categoria:" in t.lower():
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


def save_source(slug, title_pt, title_orig, translator, url, sections):
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": "la",
        "translator": translator,
        "license": "Domínio Público · Wikisource LA",
        "sourceUrl": url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    np = sum(len(s["paragraphs"]) for s in sections)
    print(f"✓ {slug:28s} | {len(sections):2d} seções | {np:4d}p | {wc:6,d} palavras")


def build_confissoes():
    roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII"]
    ws_names = [
        "Liber Primus", "Liber Secundus", "Liber Tertius", "Liber Quartus",
        "Liber Quintus", "Liber Sextus", "Liber Septimus", "Liber Octavus",
        "Liber Nonus", "Liber Decimus", "Liber Undecimus", "Liber Duodecimus",
        "Liber Tertius Decimus",
    ]
    titles = [
        "Livro I — Infância e Inquietação do Coração",
        "Livro II — Juventude e o Roubo das Peras",
        "Livro III — Cartago e o Amor pela Sabedoria",
        "Livro IV — Amizade, Perda e a Beleza Fugaz",
        "Livro V — Roma, Milão e o Encontro com Ambrósio",
        "Livro VI — Busca da Verdade e Inquietude",
        "Livro VII — O Problema do Mal e os Platônicos",
        "Livro VIII — A Conversão no Jardim (Tolle, lege!)",
        "Livro IX — Batismo e a Morte de Mônica",
        "Livro X — Os Palácios da Memória",
        "Livro XI — O Enigma do Tempo (Distentio Animi)",
        "Livro XII — Céu, Terra e Interpretação do Gênesis",
        "Livro XIII — A Criação e o Repouso Eterno",
    ]
    sections = []
    for i, (r, wsn) in enumerate(zip(roman, ws_names), 1):
        h = fetch_ws_html(f"Confessiones/{wsn}", f"conf_{r}.json")
        paras = [x for p in ws_html_to_paras(h) for x in split_long(p)]
        assert len(paras) >= 5, f"Confessiones {wsn} vazio: {len(paras)}"
        sections.append({"id": f"livro-{i}", "title": titles[i - 1], "subtitle": f"Confessiones · Liber {r}", "paragraphs": paras})
    save_source(
        "confissoes",
        "Confissões",
        "Confessiones (c. 397–400 d.C.)",
        "Santo Agostinho (latim · Wikisource LA)",
        "https://la.wikisource.org/wiki/Confessiones",
        sections,
    )


def build_aquino():
    h = fetch_ws_html("De_ente_et_essentia", "aquino_de_ente.json")
    paras = [x for p in ws_html_to_paras(h) for x in split_long(p)]
    if len(paras) < 8:
        # Fallback: inspect if subpages exist
        raise RuntimeError(f"De ente et essentia curto demais: {len(paras)}p")
    n = len(paras)
    cuts = [0, max(1, n // 4), max(2, n // 2), max(3, (3 * n) // 4), n]
    meta = [
        ("parte-1-ente", "Prólogo e Cap. I–II — Ente, Essência e Substâncias Compostas", "De ente et essentia · Prooemium & Cap. I–II"),
        ("parte-2-definicao", "Cap. III–IV — Essência nas Espécies e Substâncias Separadas", "De ente et essentia · Cap. III–IV"),
        ("parte-3-ser", "Cap. V — Distinção Real entre Essência e Existência (Esse)", "De ente et essentia · Cap. V"),
        ("parte-4-acidentes", "Cap. VI — Essência nos Acidentes e Conclusão", "De ente et essentia · Cap. VI"),
    ]
    sections = []
    for idx, (sid, t, sub) in enumerate(meta):
        chunk = paras[cuts[idx] : cuts[idx + 1]]
        if chunk:
            sections.append({"id": sid, "title": t, "subtitle": sub, "paragraphs": chunk})
    save_source(
        "o-ente-e-a-essencia",
        "O Ente e a Essência",
        "De ente et essentia (c. 1252–1256)",
        "Tomás de Aquino (latim · Wikisource LA)",
        "https://la.wikisource.org/wiki/De_ente_et_essentia",
        sections,
    )


def main():
    build_confissoes()
    build_aquino()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Baixa os 5 diálogos de Platão da Prioridade 1 em Grego Antigo politônico
(John Burnet / Perseus OCT via classicaholic/Plato) e gera data/sources/<slug>.json
usando o novo extrator v2 (Stephanus INLINE, quebras apenas em <said>/<p>/sentenças!):
- eutifron (tlg001, 2a–16a)
- criton   (tlg003, 43a–54e)
- fedon    (tlg004, 57a–118a)
- gorgias  (tlg023, 447a–527e)
- menon    (tlg024, 70a–100b)

Uso:
    python3 -B scripts/fetch_plato_priority1.py
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_plato_greek_sources import parse_stephanus_grouped_v2  # noqa: E402

CACHE_DIR = ROOT / ".cache" / "perseus"
OUT_DIR = ROOT / "data" / "sources"
RAW_BASE = "https://raw.githubusercontent.com/classicaholic/Plato/main/xml"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational philosophy wiki)"

SPECS = [
    {
        "slug": "eutifron",
        "titlePt": "Eutífron",
        "titleOriginal": "Εὐθύφρων (Euthyphro)",
        "xml": "tlg0059.tlg001.perseus-grc1.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/xml/tlg0059.tlg001.perseus-grc1.xml",
        "gutenbergId": 1642,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/1642",
        "groups": [
            ("prologo-acusacao", "Prólogo e Acusação", "2a–5c · O encontro no pórtico do Arconte Rei", 2, 5),
            ("dilema-piedade", "Definições da Piedade e o Dilema de Eutífron", "6a–11e · O piedoso é amado pelos deuses porque é piedoso?", 6, 11),
            ("justica-aporia", "Piedade como Justiça e Aporia Final", "12a–16a · O cuidado com os deuses e a fuga de Eutífron", 12, 16),
        ],
    },
    {
        "slug": "criton",
        "titlePt": "Críton",
        "titleOriginal": "Κρίτων (Crito)",
        "xml": "tlg0059.tlg003.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/xml/tlg0059.tlg003.perseus-grc2.xml",
        "gutenbergId": 1657,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/1657",
        "groups": [
            ("proposta-fuga", "A Proposta de Fuga na Prisão", "43a–46a · O sonho de Sócrates e o apelo de Críton", 43, 45),
            ("nao-retribuir-injustica", "Nunca Retribuir Injustiça com Injustiça", "46a–49e · A opinião da maioria vs. a razão reta", 46, 49),
            ("prosopopeia-leis", "A Prosopopeia das Leis de Atenas", "50a–54e · O pacto cívico com a pólis", 50, 54),
        ],
    },
    {
        "slug": "fedon",
        "titlePt": "Fédon",
        "titleOriginal": "Φαίδων (Phaedo)",
        "xml": "tlg0059.tlg004.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/xml/tlg0059.tlg004.perseus-grc2.xml",
        "gutenbergId": 1658,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/1658",
        "groups": [
            ("prologo-morrer", "Prólogo e a Filosofia como Exercício para Morrer", "57a–69e · Narrativa de Fédon e o desapego ao corpo", 57, 69),
            ("contrarios-reminiscencia", "Argumento dos Contrários e Reminiscência", "70a–77e · Ciclos do vir-a-ser e conhecimento a priori", 70, 77),
            ("afinidade-objecoes", "Afinidade e as Objeções de Símias e Cebes", "78a–95e · A alma como harmonia ou como manto tecido?", 78, 95),
            ("segunda-navegacao", "A Segunda Navegação e a Teoria das Formas", "96a–107b · Causas inteligíveis e a prova final da alma", 96, 107),
            ("mito-terra-verdadeira", "O Mito da Terra Verdadeira", "107b–114e · Destino das almas e geografia ética", 108, 114),
            ("morte-de-socrates", "A Morte de Sócrates", "115a–118a · A taça de cicuta e o galo a Asclépio", 115, 118),
        ],
    },
    {
        "slug": "gorgias",
        "titlePt": "Górgias",
        "titleOriginal": "Γοργίας (Gorgias)",
        "xml": "tlg0059.tlg023.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/xml/tlg0059.tlg023.perseus-grc2.xml",
        "gutenbergId": 1672,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/1672",
        "groups": [
            ("dialogo-gorgias", "Prólogo e Diálogo com Górgias sobre a Retórica", "447a–461b · A retórica é arte ou lisonja persuasiva?", 447, 460),
            ("dialogo-polo", "Diálogo com Polo: Sofrer ou Cometer Injustiça", "461b–481b · As 4 artes e o paradoxo da tirania", 461, 480),
            ("calicles-physis-nomos", "Entrada de Cálicles: Phýsis contra Nómos", "481b–499b · O direito do mais forte e o tonel furado", 481, 499),
            ("hedonismo-politica", "Hedonismo, Temperança e a Verdadeira Política", "499b–522e · Ordem da alma contra a demagogia", 500, 522),
            ("mito-julgamento", "O Mito do Julgamento das Almas Nuas", "523a–527e · Conclusão ética do diálogo", 523, 527),
        ],
    },
    {
        "slug": "menon",
        "titlePt": "Mênon",
        "titleOriginal": "Μένων (Meno)",
        "xml": "tlg0059.tlg024.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/xml/tlg0059.tlg024.perseus-grc2.xml",
        "gutenbergId": 1643,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/1643",
        "groups": [
            ("o-que-e-virtude", "O Que É a Virtude? A Busca pela Definição", "70a–79e · Do enxame de abelhas à essência una", 70, 79),
            ("paradoxo-reminiscencia", "Paradoxo de Mênon e Experimento da Reminiscência", "80a–86c · A lição geométrica com o escravo", 80, 86),
            ("hipotese-anito", "Virtude É Conhecimento? O Embate com Ânito", "86c–95a · Os sofistas e os estadistas atenienses", 87, 94),
            ("opiniao-verdadeira", "Opinião Verdadeira contra Conhecimento e Conclusão", "95a–100b · As estátuas de Dédalo e o dom divino", 95, 100),
        ],
    },
]


def download_xml(name: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dest = CACHE_DIR / name
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    url = f"{RAW_BASE}/{name}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=45).read()
    dest.write_bytes(raw)
    time.sleep(0.25)
    return dest


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in SPECS:
        xml_path = download_xml(spec["xml"])
        sections = parse_stephanus_grouped_v2(xml_path, spec["groups"])
        wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
        ps = [p for s in sections for p in s["paragraphs"]]
        # Verify mid-sentence starts
        lower_st = sum(1 for p in ps if re.match(r"^(?:\[\d+[a-e]\]\s*)?[α-ωἀ-ῷ]", p))
        payload = {
            "slug": spec["slug"],
            "titlePt": spec["titlePt"],
            "titleOriginal": spec["titleOriginal"],
            "language": "grc",
            "translator": "John Burnet (Oxford Classical Texts)",
            "license": "Perseus Digital Library · CC BY-SA 4.0",
            "sourceUrl": spec["sourceUrl"],
            "greekSourceUrl": spec["sourceUrl"],
            "englishRefUrl": spec["gutenbergUrl"],
            "gutenbergId": spec["gutenbergId"],
            "wordCount": wc,
            "sectionCount": len(sections),
            "sections": sections,
        }
        (OUT_DIR / f"{spec['slug']}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"✓ {spec['slug']:12s} | grc | {len(sections)}s | {len(ps):3d}p | {wc:6,d}w | lowerStart={lower_st}/{len(ps)}"
        )


if __name__ == "__main__":
    main()

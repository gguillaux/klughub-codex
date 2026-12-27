#!/usr/bin/env python3
"""Baixa os 6 diálogos de Platão em Grego Antigo politônico (John Burnet / Perseus OCT)
do repositório classicaholic/Plato e gera data/sources/<slug>.json:
- protagoras (tlg022, 309a–362a)
- cratilo (tlg005, 383a–440e)
- parmenides (tlg009, 126a–166c)
- teeteto (tlg006, 142a–210d)
- timeu (tlg031, 17a–92c)
- critias (tlg032, 106a–121c)

Uso:
    python3 -B scripts/fetch_plato_expansion.py
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_plato_greek_sources import parse_stephanus_grouped  # noqa: E402

CACHE_DIR = ROOT / ".cache" / "perseus"
OUT_DIR = ROOT / "data" / "sources"
RAW_BASE = "https://raw.githubusercontent.com/classicaholic/Plato/main/xml"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"


def download_xml(filename: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / filename
    if path.exists() and path.stat().st_size > 10_000:
        return path
    url = f"{RAW_BASE}/{filename}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            raw = urllib.request.urlopen(req, timeout=30).read()
            path.write_bytes(raw)
            time.sleep(0.25)
            return path
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * attempt)
    raise RuntimeError(f"Falha ao baixar {filename}: {last_err}")


SPECS = [
    {
        "slug": "protagoras",
        "titlePt": "Protágoras",
        "titleOriginal": "Πρωταγόρας (Protagoras)",
        "xml": "tlg0059.tlg022.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg022.perseus-grc2.html",
        "groups": [
            ("prologo-calias", "Prólogo e Chegada à Casa de Cálias", "309a–316e · O perigo de entregar a alma ao sofista", 309, 316),
            ("mito-prometeu", "O Grande Discurso de Protágoras e o Mito de Prometeu", "317a–328d · Aidós, Díke e o ensino da virtude cívica", 317, 328),
            ("unidade-virtudes", "A Unidade das Virtudes e a Crise do Diálogo", "329a–338e · Sabedoria, temperança, justiça e piedade", 329, 338),
            ("poema-simonides", "Exegese do Poema de Simônides", "339a–348e · Ser bom vs. tornar-se bom", 339, 348),
            ("ciencia-medicao", "Coragem, Ciência da Medição e Inversão Final", "349a–362a · A acrasia e a virtude como saber", 349, 362),
        ],
    },
    {
        "slug": "cratilo",
        "titlePt": "Crátilo",
        "titleOriginal": "Κρατύλος (Cratylus)",
        "xml": "tlg0059.tlg005.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg005.perseus-grc2.html",
        "groups": [
            ("physis-vs-nomos", "Natureza (Phýsis) vs. Convenção (Nómos) dos Nomes", "383a–390e · Hermógenes, Crátilo e o nome como instrumento", 383, 390),
            ("etimologias-deuses", "As Etimologias — Heróis, Deuses e Almas", "391a–408e · Homero, etimologia e o panteão grego", 391, 408),
            ("etimologias-cosmos", "Etimologias do Cosmos, das Virtudes e do Fluxo", "409a–421e · Sabedoria, justiça e o devir heraclítico", 409, 421),
            ("nomes-primitivos", "Nomes Primitivos e Imitação Fonética", "422a–427e · Sons, letras e mímese na linguagem", 422, 427),
            ("interrogatorio-cratilo", "Interrogatório de Crátilo e Limites do Fluxo", "428a–440e · Convenção, erro e necessidade das Formas", 428, 440),
        ],
    },
    {
        "slug": "parmenides",
        "titlePt": "Parmênides",
        "titleOriginal": "Παρμενίδης (Parmenides)",
        "xml": "tlg0059.tlg009.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg009.perseus-grc2.html",
        "groups": [
            ("prologo-zenao", "Prólogo, Paradoxos de Zenão e a Hipótese das Formas", "126a–129e · O encontro do jovem Sócrates com Parmênides", 126, 129),
            ("aporias-participacao", "Aporias da Participação e o Terceiro Homem", "130a–136e · Crítica à teoria das Formas e método dialético", 130, 136),
            ("hipoteses-1-2", "Hipóteses I e II — Se o Uno É", "137a–155e · Unidade absoluta vs. unidade participante do Ser", 137, 155),
            ("instante-hipoteses-3-4", "O Instante (Exaíphnes) e Hipóteses III–IV — Os Outros", "156a–159e · Transição temporal e os múltiplos", 156, 159),
            ("hipoteses-5-8", "Hipóteses V a VIII — Se o Uno Não É", "160a–166c · Consequências dialéticas para o Uno e os outros", 160, 166),
        ],
    },
    {
        "slug": "teeteto",
        "titlePt": "Teeteto",
        "titleOriginal": "Θεαίτητος (Theaetetus)",
        "xml": "tlg0059.tlg006.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg006.perseus-grc2.html",
        "groups": [
            ("prologo-maieutica", "Prólogo e a Arte da Maiêutica", "142a–150e · Sócrates como parteiro de ideias", 142, 150),
            ("percepcao-protagoras", "Primeira Definição — Conhecimento É Percepção", "151a–168e · Protágoras, Heráclito e o fluxo sensível", 151, 168),
            ("refutacao-digressao", "Refutação de Protágoras e Digressão do Filósofo", "169a–186e · Autorrefutação, Tales e a alma diante do ser", 169, 186),
            ("opiniao-verdadeira", "Segunda Definição — Opinião Verdadeira e o Enigma do Erro", "187a–200e · O bloco de cera e o pombal da memória", 187, 200),
            ("opiniao-com-logos", "Terceira Definição — Opinião Verdadeira com Lógos", "201a–210d · Os três sentidos de lógos e o desfecho aporético", 201, 210),
        ],
    },
    {
        "slug": "timeu",
        "titlePt": "Timeu",
        "titleOriginal": "Τίμαιος (Timaeus)",
        "xml": "tlg0059.tlg031.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg031.perseus-grc2.html",
        "groups": [
            ("prologo-solon", "Prólogo — A Cidade Ideal e o Relato de Sólon", "17a–26e · A memória do Egito e a guerra contra a Atlântida", 17, 26),
            ("obras-razao-demiurgo", "As Obras da Razão — O Demiurgo e a Alma do Mundo", "27a–47e · Modelo eterno, tempo móvel e harmonia cósmica", 27, 47),
            ("chora-solidos", "As Obras da Necessidade — A Chóra e os Sólidos Platônicos", "48a–68e · O receptáculo, triângulos elementares e sensações", 48, 68),
            ("razao-necessidade-corpo", "Cooperação de Razão e Necessidade — Corpo e Alma Mortal", "69a–81e · Anatomia teleológica e fisiologia humana", 69, 81),
            ("doencas-epilogo", "Doenças do Corpo e da Alma e Epílogo Cósmico", "82a–92c · Desequilíbrio, educação e o cosmos como deus visível", 82, 92),
        ],
    },
    {
        "slug": "critias",
        "titlePt": "Crítias",
        "titleOriginal": "Κριτίας (Critias)",
        "xml": "tlg0059.tlg032.perseus-grc2.xml",
        "sourceUrl": "https://github.com/classicaholic/Plato/blob/main/tlg0059.tlg032.perseus-grc2.html",
        "groups": [
            ("proemio-deuses", "Proêmio — Invocação à Memória e Partilha dos Deuses", "106a–108e · Crítias assume a narrativa após Timeu", 106, 108),
            ("atenas-primordial", "A Atenas Primordial — Geografia, Acrópole e Guardiões", "109a–112e · A cidade antiga e a ordem virtuosa de Atena", 109, 112),
            ("atlantida-posidon", "A Atlântida — Posídon, Clito e os Canais Concêntricos", "113a–117e · Origem mítica e engenharia monumental da ilha", 113, 117),
            ("hybris-zeus", "Riqueza, Leis Sagradas, Hýbris e o Conselho de Zeus", "118a–121c · O declínio moral dos atlantes e o corte final", 118, 121),
        ],
    },
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for spec in SPECS:
        xml_path = download_xml(spec["xml"])
        sections = parse_stephanus_grouped(xml_path, spec["groups"])
        wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
        doc = {
            "slug": spec["slug"],
            "titlePt": spec["titlePt"],
            "titleOriginal": spec["titleOriginal"],
            "language": "grc",
            "translator": "John Burnet (Oxford Classical Texts · Perseus)",
            "license": "CC BY-SA 4.0 · Perseus / classicaholic/Plato",
            "sourceUrl": spec["sourceUrl"],
            "wordCount": wc,
            "sectionCount": len(sections),
            "sections": sections,
        }
        out_path = OUT_DIR / f"{spec['slug']}.json"
        out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tp = sum(len(s["paragraphs"]) for s in sections)
        bad = any("\ufffd" in p for s in sections for p in s["paragraphs"])
        print(f"✓ {out_path.name:20} | {len(sections)} seções | {tp:3}p | {wc:6,}w | bad={bad}")


if __name__ == "__main__":
    main()

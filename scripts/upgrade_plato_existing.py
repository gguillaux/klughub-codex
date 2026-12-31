#!/usr/bin/env python3
"""Reconstrução e retradução atômica (staging em .cache/plato-v2/) dos 10 diálogos
existentes de Platão com:
- Extrator v2 (Stephanus INLINE, quebras apenas em <said>/<p>/sentenças!)
- Diretriz editorial de Platão (tratamento único 'você', terminologia fixa, zero grego no PT-BR)
- Modelo forte (gemini-3-flash-preview → gemini-4-helium → gemini-4-hydrogen → gemini-3.8-flash → gemini-3.7-flash em exit 42 — NUNCA flash-lite nem 2.5-flash!)

Só promove para data/sources/ e data/translations/ quando o diálogo estiver 100% concluído
e passar na verificação estrita de paridade 1:1 e proporção PT/GRC.

Uso:
    python3 -B scripts/upgrade_plato_existing.py
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_plato_greek_sources import parse_republic_books_v2, parse_stephanus_grouped_v2  # noqa: E402

CACHE_XML = ROOT / ".cache" / "perseus"
STAGE = ROOT / ".cache" / "plato-v2"
SRC_DIR = ROOT / "data" / "sources"
TR_DIR = ROOT / "data" / "translations"
CAT_PATH = ROOT / "data" / "catalog.json"

DAILY_EXIT = 42

SPECS = [
    {
        "slug": "critias",
        "xml": "tlg0059.tlg032.perseus-grc2.xml",
        "groups": [
            ("prologo-timeu", "Prólogo e Retomada do Timeu", "106a–108e", 106, 108),
            ("atenas-primordial", "A Atenas Primordial", "109a–112e", 109, 112),
            ("geografia-atlantida", "Origem e Geografia da Atlântida", "113a–116e", 113, 116),
            ("leis-e-hybris", "Leis, Poder e Declínio da Atlântida", "117a–121c", 117, 121),
        ],
    },
    {
        "slug": "apologia-de-socrates",
        "xml": "tlg0059.tlg002.perseus-grc2.xml",
        "groups": [
            ("discurso-1-exordio-acusacoes", "Discurso I (Parte 1) — Exórdio e Acusações Antigas", "17a–24b · Defesa inicial e o Oráculo de Delfos", 17, 23),
            ("discurso-1-meleto", "Discurso I (Parte 2) — Interrogatório de Meleto", "24a–28a · Elenchus contra as acusações formais", 24, 27),
            ("discurso-1-missao", "Discurso I (Parte 3) — A Missão Filosófica de Sócrates", "28a–35d · O tavão de Atenas e o daimonion", 28, 34),
            ("discurso-2-contraproposta", "Discurso II — Contraproposta após o Veredicto", "35a–38b · A vida não examinada não vale ser vivida", 35, 37),
            ("discurso-3-palavras-finais", "Discurso III — Palavras Finais aos Juízes", "38a–42a · Reflexão sobre a morte e a justiça", 38, 42),
        ],
    },
    {
        "slug": "parmenides",
        "xml": "tlg0059.tlg009.perseus-grc2.xml",
        "groups": [
            ("prologo-zenao", "Prólogo, Paradoxos de Zenão e a Hipótese das Formas", "126a–129e", 126, 129),
            ("critica-as-formas", "Crítica às Formas e o Terceiro Homem", "130a–136e", 130, 136),
            ("hipoteses-1-2", "Hipóteses I e II — O Uno Absoluto e o Uno que É", "137a–147b", 137, 146),
            ("hipoteses-2-4", "Hipóteses II (Cont.), III e IV — O Uno e os Outros", "147b–160b", 147, 159),
            ("hipoteses-5-8", "Hipóteses V a VIII — Se o Uno Não É", "160b–166c", 160, 166),
        ],
    },
    {
        "slug": "o-banquete",
        "xml": "tlg0059.tlg011.perseus-grc2.xml",
        "groups": [
            ("prologo", "Prólogo e Chegada ao Banquete", "172a–177e · Narrativa de Apolodoro e tema de Eros", 172, 177),
            ("discurso-fedro", "Discurso de Fedro", "178a–180b · Eros como o deus mais antigo", 178, 179),
            ("discurso-pausanias", "Discurso de Pausânias", "180a–185c · Eros celeste e Eros vulgar", 180, 184),
            ("discurso-eriximaco", "Discurso de Erixímaco", "185a–188e · Harmonia cósmica e medicina", 185, 188),
            ("discurso-aristofanes", "Discurso de Aristófanes — O Mito dos Andróginos", "189a–193e · A busca pela metade perdida", 189, 193),
            ("discurso-agatao", "Discurso de Agatão", "194a–197e · Elogio poético da beleza de Eros", 194, 197),
            ("socrates-diotima", "Sócrates e a Escada de Diotima", "198a–212c · Poros, Pênia e a Beleza em Si", 198, 211),
            ("alcibiades-epilogo", "Entrada de Alcibíades e Epílogo", "212a–223d · O sileno Sócrates e o amanhecer", 212, 223),
        ],
    },
    {
        "slug": "fedro",
        "xml": "tlg0059.tlg012.perseus-grc2.xml",
        "groups": [
            ("ilisso-e-lisias", "Encontro às Margens do Ilisso e Discurso de Lísias", "227a–234c", 227, 234),
            ("primeiro-discurso-socrates", "Primeiro Discurso de Sócrates", "235a–241d", 235, 241),
            ("palinodia-biga-alada", "A Palinódia — Loucura Divina e o Mito da Biga Alada", "242a–257b", 242, 256),
            ("retorica-e-dialetica", "Retórica, Verdade e Método Dialético", "257a–274b", 257, 273),
            ("mito-theuth-epilogo", "O Mito de Theuth, a Escrita e a Oração Final", "274a–279c", 274, 279),
        ],
    },
    {
        "slug": "protagoras",
        "xml": "tlg0059.tlg022.perseus-grc2.xml",
        "groups": [
            ("prologo-hipocrates", "Prólogo e Encontro na Casa de Cálias", "309a–317e", 309, 317),
            ("mito-prometeu", "Mito de Prometeu e Epimeteu", "318a–328d", 318, 328),
            ("unidade-virtudes", "A Unidade das Virtudes e Primeiro Impasse", "328d–338e", 329, 338),
            ("poema-simonides", "Exegese do Poema de Simônides", "338e–348c", 339, 348),
            ("hedonismo-conclusao", "Coragem, Ciência da Medição e Conclusão", "348c–362a", 349, 362),
        ],
    },
    {
        "slug": "cratilo",
        "xml": "tlg0059.tlg005.perseus-grc2.xml",
        "groups": [
            ("physis-vs-nomos", "Natureza (Phýsis) contra Convenção (Nómos)", "383a–390e", 383, 390),
            ("etimologias-deuses", "Etimologias dos Nomes dos Deuses e do Cosmos", "391a–408e", 391, 408),
            ("etimologias-virtudes", "Etimologias das Virtudes e dos Conceitos", "409a–421c", 409, 421),
            ("nomes-primarios", "Nomes Primários, Sílabas e Mímese Sonora", "421c–427d", 422, 427),
            ("critica-cratilo", "Crítica ao Cratilo e Retorno às Formas", "427d–440e", 428, 440),
        ],
    },
    {
        "slug": "teeteto",
        "xml": "tlg0059.tlg006.perseus-grc2.xml",
        "groups": [
            ("prologo-maieutica", "Prólogo e a Arte da Maiêutica", "142a–151d", 142, 151),
            ("percepcao-protagoras", "Conhecimento como Percepção e Protágoras", "151d–172b", 152, 171),
            ("digressao-filosofo", "Digressão do Filósofo e Refutação do Fluxo", "172b–186e", 172, 186),
            ("opiniao-verdadeira", "Segunda Definição — Opinião Verdadeira e o Erro", "187a–201c", 187, 200),
            ("logos-e-aporia", "Terceira Definição — Opinião Verdadeira com Lógos", "201c–210d", 201, 210),
        ],
    },
    {
        "slug": "timeu",
        "xml": "tlg0059.tlg031.perseus-grc2.xml",
        "groups": [
            ("prologo-solon", "Prólogo, Sólon e o Relato da Atlântida", "17a–27b", 17, 26),
            ("demiurgo-cosmos", "O Demiurgo, o Modelo Eterno e a Alma do Mundo", "27c–47e", 27, 47),
            ("necessidade-chora", "Necessidade, o Receptáculo (Chóra) e os Sólidos", "47e–61c", 48, 60),
            ("sensacao-elementos", "Sensações, Física dos Elementos e Fisiologia", "61c–69a", 61, 68),
            ("corpo-alma-destino", "Corpo Humano, Doenças e Harmonia Cósmica", "69a–92c", 69, 92),
        ],
    },
    {
        "slug": "a-republica",
        "xml": "tlg0059.tlg030.perseus-grc2.xml",
        "books": True,
    },
]


def stage_source(spec: dict) -> Path:
    slug = spec["slug"]
    cur = json.loads((SRC_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    xml_path = CACHE_XML / spec["xml"]
    if spec.get("books"):
        sections = parse_republic_books_v2(xml_path)
    else:
        sections = parse_stephanus_grouped_v2(xml_path, spec["groups"])
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    staged = dict(cur)
    staged["wordCount"] = wc
    staged["sectionCount"] = len(sections)
    staged["sections"] = sections
    dest = STAGE / "sources" / f"{slug}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(staged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dest


def verify_pair(src_p: Path, tr_p: Path) -> tuple[bool, str]:
    src = json.loads(src_p.read_text(encoding="utf-8"))
    tr = json.loads(tr_p.read_text(encoding="utf-8"))
    if len(src["sections"]) != len(tr["sections"]):
        return False, "section count mismatch"
    sc, tc = 0, 0
    for ss, ts in zip(src["sections"], tr["sections"]):
        if ss["id"] != ts["id"] or len(ss["paragraphs"]) != len(ts["paragraphs"]):
            return False, f"para count mismatch in {ss['id']}"
        for o, p in zip(ss["paragraphs"], ts["paragraphs"]):
            if not p.strip():
                return False, f"empty translation in {ss['id']}"
            sc += len(o)
            tc += len(p)
    r = tc / max(sc, 1)
    if not (0.75 <= r <= 1.75):
        return False, f"ratio {r:.2f} out of [0.75, 1.75]"
    return True, f"ratio={r:.2f}"


def main() -> None:
    STAGE.mkdir(parents=True, exist_ok=True)
    promoted: list[str] = []
    skipped_already_v2: list[str] = []
    stopped_on: str | None = None

    for spec in SPECS:
        slug = spec["slug"]
        done_marker = STAGE / f"{slug}.promoted"
        if done_marker.exists():
            skipped_already_v2.append(slug)
            continue

        src_p = stage_source(spec)
        tr_p = STAGE / "translations" / f"{slug}.json"
        partial_p = STAGE / f"{slug}-partial.json"

        src_data = json.loads(src_p.read_text(encoding="utf-8"))
        print(f"\n=== [v2] {slug} ({src_data['wordCount']:,}w, {sum(len(s['paragraphs']) for s in src_data['sections'])}p) ===", flush=True)

        success = False
        for model in ("gemini-3-flash-preview", "gemini-4-helium", "gemini-4-hydrogen", "gemini-3.8-flash", "gemini-3.7-flash"):
            cmd = [
                sys.executable, "-B", str(ROOT / "scripts" / "translate_gemini.py"),
                slug,
                "--model", model,
                "--batch-size", "22",
                "--max-batch-words", "1800",
                "--workers", "2",
                "--delay", "3.0",
                "--plato-editorial",
                "--source-file", str(src_p),
                "--output-file", str(tr_p),
                "--partial-file", str(partial_p),
                "--skip-catalog",
            ]
            res = subprocess.run(cmd, cwd=ROOT)
            if res.returncode == 0:
                success = True
                break
            elif res.returncode == DAILY_EXIT:
                print(f"  ⏸ Cota diária atingida em {model} para {slug}.", flush=True)
                continue
            else:
                print(f"  ✗ Erro {res.returncode} em {model} para {slug}.", flush=True)
                break

        if not success:
            stopped_on = slug
            break

        ok, msg = verify_pair(src_p, tr_p)
        if not ok:
            print(f"  ✗ Verificação falhou para {slug}: {msg} — não promovido.", flush=True)
            stopped_on = slug
            break

        # Atomic promote
        shutil.copy2(src_p, SRC_DIR / f"{slug}.json")
        shutil.copy2(tr_p, TR_DIR / f"{slug}.json")
        cat = json.loads(CAT_PATH.read_text(encoding="utf-8"))
        for w in cat["works"]:
            if w["slug"] == slug:
                w["wordCountEn"] = src_data["wordCount"]
        CAT_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done_marker.write_text("ok\n", encoding="utf-8")
        promoted.append(slug)
        print(f"  ✓ PROMOVIDO {slug} ({msg})", flush=True)

    print("\n=== RESUMO UPGRADE PLATÃO v2 ===")
    print(f"Já promovidos antes: {skipped_already_v2}")
    print(f"Promovidos agora ({len(promoted)}): {promoted}")
    if stopped_on:
        print(f"Pausado com segurança em: {stopped_on} (arquivos live intactos!)")


if __name__ == "__main__":
    main()

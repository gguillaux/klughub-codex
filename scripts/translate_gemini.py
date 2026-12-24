#!/usr/bin/env python3
"""Traduz textos integrais de data/sources/<slug>.json para PT-BR usando a API Gemini.

Requer:
    pip install google-genai
    export GEMINI_API_KEY="sua-chave"

Uso:
    python3 scripts/translate_gemini.py apologia-de-socrates
    python3 scripts/translate_gemini.py fedro --model gemini-2.5-flash --max-sections 3

Saída:
    data/translations/<slug>.json  (detectado automaticamente pelo leitor do Klughub Codex)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
TRANSLATIONS_DIR = ROOT / "data" / "translations"
GLOSSARY_PATH = ROOT / "data" / "glossary.json"
CATALOG_PATH = ROOT / "data" / "catalog.json"


def mark_catalog_translated(slug: str) -> None:
    if not CATALOG_PATH.exists():
        return
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    changed = False
    for work in catalog.get("works", []):
        if work.get("slug") == slug and not work.get("hasFullTranslation"):
            work["hasFullTranslation"] = True
            changed = True
    if changed:
        CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  ✓ Atualizado hasFullTranslation=true para {slug} em data/catalog.json")


def load_glossary_prompt() -> str:
    if not GLOSSARY_PATH.exists():
        return ""
    data = json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))
    lines = [
        f"- {t['term']} ({t.get('greek', '')}): {t['short']}"
        for t in data.get("terms", [])
    ]
    return "\n".join(lines[:30])


def translate_paragraphs(
    client,
    model: str,
    title: str,
    section_title: str,
    paragraphs: list[str],
    glossary_notes: str,
    source_lang: str = "en",
) -> list[str]:
    from google.genai import types

    lang_label = "alemão (texto original)" if source_lang == "de" else "inglês (tradução clássica de Benjamin Jowett)"
    numbered = "\n\n".join(f"[{i + 1}] {p}" for i, p in enumerate(paragraphs))
    prompt = f"""Você é um tradutor filosófico especializado em literatura clássica para o projeto Klughub Codex.
Traduza os parágrafos abaixo da obra "{title}" ({section_title}) do {lang_label} para o português do Brasil (PT-BR).

Diretrizes:
1. Preserve o tom filosófico, elegante, claro e didático.
2. Mantenha nomes próprios na forma consagrada em português (Sócrates, Fedro, Lísias, Alcibíades, Diotima, Trasímaco, Glauco, Adimanto etc.).
3. Mantenha consistência terminológica com o glossário do projeto:
{glossary_notes}
4. Retorne EXATAMENTE um JSON com o formato {{"paragraphs": ["...", "..."]}} contendo exatamente {len(paragraphs)} strings na mesma ordem.

Texto original:
{numbered}
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    parsed = json.loads(response.text)
    translated = parsed.get("paragraphs", [])
    if len(translated) != len(paragraphs):
        raise ValueError(
            f"Quantidade divergente de parágrafos na tradução: "
            f"recebido {len(translated)}, esperado {len(paragraphs)}."
        )
    return translated


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Traduz uma obra de data/sources/ para PT-BR com Gemini."
    )
    parser.add_argument("slug", help="Ex.: apologia-de-socrates, fedro, o-banquete, a-republica")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Modelo Gemini a utilizar.")
    parser.add_argument(
        "--max-sections",
        type=int,
        default=0,
        help="Limita a quantidade de seções traduzidas (0 = todas).",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10,
        help="Parágrafos por requisição para evitar truncamento.",
    )
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Erro: defina a variável de ambiente GEMINI_API_KEY.", file=sys.stderr)
        sys.exit(1)

    source_path = SOURCES_DIR / f"{args.slug}.json"
    if not source_path.exists():
        print(f"Erro: fonte não encontrada em {source_path}", file=sys.stderr)
        sys.exit(1)

    try:
        from google import genai
    except ImportError:
        print("Erro: instale o SDK com 'pip install google-genai'.", file=sys.stderr)
        sys.exit(1)

    source = json.loads(source_path.read_text(encoding="utf-8"))
    glossary_notes = load_glossary_prompt()
    client = genai.Client(api_key=api_key)

    TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = TRANSLATIONS_DIR / f"{args.slug}.json"

    existing: dict[str, list[str]] = {}
    if out_path.exists():
        prev = json.loads(out_path.read_text(encoding="utf-8"))
        for sec in prev.get("sections", []):
            existing[sec["id"]] = sec["paragraphs"]

    sections_to_process = source["sections"]
    if args.max_sections > 0:
        sections_to_process = sections_to_process[: args.max_sections]

    output_sections = []
    for sec in sections_to_process:
        sec_id = sec["id"]
        if sec_id in existing and len(existing[sec_id]) == len(sec["paragraphs"]):
            print(f"  ↺ Pulando {sec['title']} (já traduzida)")
            output_sections.append({"id": sec_id, "title": sec["title"], "paragraphs": existing[sec_id]})
            continue

        print(f"→ Traduzindo {sec['title']} ({len(sec['paragraphs'])} parágrafos)...")
        translated_all: list[str] = []
        for i in range(0, len(sec["paragraphs"]), args.batch_size):
            batch = sec["paragraphs"][i : i + args.batch_size]
            translated_batch = translate_paragraphs(
                client=client,
                model=args.model,
                title=source["titlePt"],
                section_title=sec["title"],
                paragraphs=batch,
                glossary_notes=glossary_notes,
                source_lang=source.get("language", "en"),
            )
            translated_all.extend(translated_batch)
            time.sleep(0.4)

        output_sections.append({"id": sec_id, "title": sec["title"], "paragraphs": translated_all})

        result = {
            "slug": source["slug"],
            "titlePt": source["titlePt"],
            "language": "pt-BR",
            "method": "IA Generativa (Google Gemini)",
            "model": args.model,
            "sourceTranslator": source["translator"],
            "sourceUrl": source["gutenbergUrl"],
            "updatedAt": time.strftime("%Y-%m-%d"),
            "sections": output_sections,
        }
        out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  ✓ Salvo progresso em {out_path.name}")

    mark_catalog_translated(args.slug)
    print(f"Concluído: {out_path}")


if __name__ == "__main__":
    main()

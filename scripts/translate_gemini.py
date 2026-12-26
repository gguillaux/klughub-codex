#!/usr/bin/env python3
"""Traduz textos integrais de data/sources/<slug>.json para PT-BR usando a API REST do Gemini
(sem exigir dependências externas além da biblioteca padrão do Python).

Requer:
    export GEMINI_API_KEY="sua-chave"

Uso:
    python3 -B scripts/translate_gemini.py assim-falou-zaratustra
    python3 -B scripts/translate_gemini.py assim-falou-zaratustra --model gemini-2.5-flash --batch-size 25 --workers 6

Saída:
    data/translations/<slug>.json  (detectado automaticamente pelo leitor do Klughub Codex)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
TRANSLATIONS_DIR = ROOT / "data" / "translations"
GLOSSARY_PATH = ROOT / "data" / "glossary.json"
CATALOG_PATH = ROOT / "data" / "catalog.json"

_SAVE_LOCK = threading.Lock()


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
    return "\n".join(lines)


def call_gemini_rest(
    api_key: str,
    model: str,
    prompt: str,
    temperature: float = 0.2,
    json_mode: bool = True,
) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    gen_cfg: dict = {"temperature": temperature}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": gen_cfg,
    }
    if "2.5-flash" in model:
        payload["generationConfig"]["thinkingConfig"] = {"thinkingBudget": 0}

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    last_err: Exception | None = None
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            candidates = body.get("candidates") or []
            if not candidates:
                raise RuntimeError(f"Resposta sem candidates: {body}")
            parts = candidates[0].get("content", {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts).strip()
            if not text:
                raise RuntimeError(f"Resposta vazia: {body}")
            return text
        except urllib.error.HTTPError as e:
            raw_err = e.read().decode("utf-8", errors="replace")
            last_err = RuntimeError(f"HTTP {e.code}: {raw_err[:300]}")
            if e.code in (429, 500, 502, 503, 504):
                wait = min(30.0, 1.5 * (2 ** (attempt - 1)))
                time.sleep(wait)
                continue
            raise last_err
        except Exception as e:
            last_err = e
            wait = min(20.0, 1.2 * (2 ** (attempt - 1)))
            time.sleep(wait)

    raise RuntimeError(f"Falha após tentativas repetidas no Gemini: {last_err}")


def parse_json_paragraphs(raw_text: str) -> list[str]:
    clean = raw_text.strip()
    if clean.startswith("```"):
        clean = re.sub(r"^```(?:json)?\s*", "", clean)
        clean = re.sub(r"\s*```$", "", clean)
    parsed = json.loads(clean)
    if isinstance(parsed, dict):
        return [str(x).strip() for x in parsed.get("paragraphs", [])]
    if isinstance(parsed, list):
        return [str(x).strip() for x in parsed]
    raise ValueError(f"Formato JSON inesperado: {type(parsed)}")


def translate_batch(
    api_key: str,
    model: str,
    title: str,
    section_title: str,
    paragraphs: list[str],
    glossary_notes: str,
    source_lang: str = "de",
) -> list[str]:
    if not paragraphs:
        return []

    lang_label = (
        "grego antigo politônico (edição crítica de John Burnet / Perseus Digital Library)"
        if source_lang == "grc"
        else "latim clássico/moderno (texto original em domínio público)"
        if source_lang == "la"
        else "alemão (texto original em domínio público)"
        if source_lang == "de"
        else "francês (texto original em domínio público)"
        if source_lang == "fr"
        else "inglês (tradução clássica de Benjamin Jowett)"
    )

    items_json = json.dumps(
        [{"i": i + 1, "text": p} for i, p in enumerate(paragraphs)],
        ensure_ascii=False,
    )
    prompt = (
        f"Você é um tradutor literário e filosófico de excelência para o projeto Klughub Codex.\n"
        f'Traduza TODOS os {len(paragraphs)} parágrafos abaixo da obra "{title}" ({section_title}) '
        f"do {lang_label} para o português do Brasil (PT-BR).\n\n"
        f"Regras obrigatórias:\n"
        f"1. Tradução 100% integral, fiel e fluida em português claro e elegante (NUNCA resuma, omita ou funda parágrafos).\n"
        f"2. Preserve o estilo e o rigor filosófico do autor (Platão, Nietzsche, Bergson, Schleiermacher ou Dilthey), removendo apenas marcas tipográficas arcaicas tipo `_palavra_`.\n"
        f"3. Preserve referências Stephanus como '[17a]', '[210e]' ou numerações curtas de seção como '1.', '2.', '§1' exatamente no início do parágrafo correspondente. Se houver siglas gregas de interlocutor (ex.: ΣΩ., ΦΑΙ., ΚΡ., ΑΛ.), traduza-as por extenso (Sócrates:, Fedro:, Críton:, Alcibíades:).\n"
        f"4. Mantenha consistência com o glossário:\n{glossary_notes}\n"
        f'5. Retorne EXATAMENTE um JSON {{"paragraphs": ["...", ...]}} com exatamente {len(paragraphs)} strings na mesma ordem, sem texto extra.\n\n'
        f"Entrada (JSON):\n{items_json}"
    )

    if len(paragraphs) == 1:
        single_prompt = (
            f'Traduza fiel e integralmente o parágrafo abaixo da obra "{title}" ({section_title}) '
            f"do {lang_label} para o português do Brasil (PT-BR). "
            f"Retorne APENAS a tradução em texto simples, sem aspas extras, sem comentários.\n\n"
            f"{paragraphs[0]}"
        )
        translated_one = call_gemini_rest(api_key, model, single_prompt, temperature=0.2, json_mode=False).strip()
        return [translated_one]

    for attempt in range(1, 3):
        try:
            raw = call_gemini_rest(api_key, model, prompt, temperature=0.15 if attempt == 2 else 0.2)
            translated = parse_json_paragraphs(raw)
            if len(translated) == len(paragraphs) and all(
                (t != "" or s.strip() == "") for t, s in zip(translated, paragraphs)
            ):
                return translated
            if attempt == 2:
                raise ValueError(
                    f"Contagem divergente: recebido {len(translated)}, esperado {len(paragraphs)}."
                )
        except Exception as exc:
            if attempt == 2:
                if len(paragraphs) == 1:
                    raise RuntimeError(f"Falha em parágrafo único ({section_title}): {exc}") from exc
                mid = len(paragraphs) // 2
                left = translate_batch(
                    api_key, model, title, section_title, paragraphs[:mid], glossary_notes, source_lang
                )
                right = translate_batch(
                    api_key, model, title, section_title, paragraphs[mid:], glossary_notes, source_lang
                )
                return left + right
    return []


def translate_section(
    sec: dict,
    api_key: str,
    model: str,
    title: str,
    glossary_notes: str,
    source_lang: str,
    batch_size: int,
) -> tuple[str, list[str]]:
    paras = sec["paragraphs"]
    out: list[str] = []
    for i in range(0, len(paras), batch_size):
        batch = paras[i : i + batch_size]
        translated = translate_batch(
            api_key=api_key,
            model=model,
            title=title,
            section_title=sec["title"],
            paragraphs=batch,
            glossary_notes=glossary_notes,
            source_lang=source_lang,
        )
        out.extend(translated)
    return sec["id"], out


def save_progress(out_path: Path, source: dict, model: str, translated_map: dict[str, list[str]]) -> None:
    ordered_sections = []
    for sec in source["sections"]:
        sid = sec["id"]
        if sid in translated_map:
            ordered_sections.append(
                {
                    "id": sid,
                    "title": sec["title"],
                    "subtitle": sec.get("subtitle", ""),
                    "paragraphs": translated_map[sid],
                }
            )
    result = {
        "slug": source["slug"],
        "titlePt": source["titlePt"],
        "language": "pt-BR",
        "method": "IA Generativa (Google Gemini)",
        "model": model,
        "sourceTranslator": source["translator"],
        "sourceUrl": source.get("sourceUrl") or source["gutenbergUrl"],
        "updatedAt": time.strftime("%Y-%m-%d"),
        "sectionCount": len(ordered_sections),
        "paragraphCount": sum(len(s["paragraphs"]) for s in ordered_sections),
        "sections": ordered_sections,
    }
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Traduz uma obra integral de data/sources/ para PT-BR com Gemini."
    )
    parser.add_argument("slug", help="Ex.: assim-falou-zaratustra, genealogia-da-moral")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Modelo Gemini.")
    parser.add_argument("--max-sections", type=int, default=0, help="Limite opcional (0 = todas).")
    parser.add_argument("--batch-size", type=int, default=25, help="Parágrafos por requisição.")
    parser.add_argument("--workers", type=int, default=6, help="Seções em paralelo.")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Erro: defina a variável de ambiente GEMINI_API_KEY.", file=sys.stderr)
        sys.exit(1)

    source_path = SOURCES_DIR / f"{args.slug}.json"
    if not source_path.exists():
        print(f"Erro: fonte não encontrada em {source_path}", file=sys.stderr)
        sys.exit(1)

    source = json.loads(source_path.read_text(encoding="utf-8"))
    glossary_notes = load_glossary_prompt()
    TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = TRANSLATIONS_DIR / f"{args.slug}.json"

    translated_map: dict[str, list[str]] = {}
    if out_path.exists():
        prev = json.loads(out_path.read_text(encoding="utf-8"))
        valid_lens = {s["id"]: len(s["paragraphs"]) for s in source["sections"]}
        for sec in prev.get("sections", []):
            sid = sec["id"]
            if sid in valid_lens and len(sec["paragraphs"]) == valid_lens[sid]:
                translated_map[sid] = sec["paragraphs"]

    targets = source["sections"]
    if args.max_sections > 0:
        targets = targets[: args.max_sections]

    pending = [s for s in targets if s["id"] not in translated_map]
    print(
        f"→ {args.slug}: {len(targets)} seções alvo | "
        f"{len(translated_map)} já prontas | {len(pending)} pendentes "
        f"(model={args.model}, batch={args.batch_size}, workers={args.workers})",
        flush=True,
    )

    if pending:
        done_count = len(targets) - len(pending)
        t0 = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = {
                pool.submit(
                    translate_section,
                    sec,
                    api_key,
                    args.model,
                    source["titlePt"],
                    glossary_notes,
                    source.get("language", "de"),
                    args.batch_size,
                ): sec
                for sec in pending
            }
            for fut in concurrent.futures.as_completed(futs):
                sec = futs[fut]
                sid, pt_paras = fut.result()
                with _SAVE_LOCK:
                    translated_map[sid] = pt_paras
                    done_count += 1
                    save_progress(out_path, source, args.model, translated_map)
                    elapsed = time.time() - t0
                    print(
                        f"  [{done_count:3d}/{len(targets)}] ✓ {sec['title']} "
                        f"({len(pt_paras)} parágrafos) [{elapsed:.1f}s]",
                        flush=True,
                    )

    # Auditoria final de integridade
    total_src_chars = 0
    total_pt_chars = 0
    for sec in targets:
        sid = sec["id"]
        src_p = sec["paragraphs"]
        pt_p = translated_map.get(sid, [])
        assert len(pt_p) == len(src_p), f"Mismatch em {sid}: {len(pt_p)} vs {len(src_p)}"
        for i, (s, p) in enumerate(zip(src_p, pt_p)):
            if s.strip():
                assert p.strip(), f"Parágrafo vazio em {sid}[{i}]"
            total_src_chars += len(s)
            total_pt_chars += len(p)

    ratio = total_pt_chars / max(total_src_chars, 1)
    print(
        f"✓ Auditoria OK: {len(targets)}/{len(targets)} seções, "
        f"{sum(len(translated_map[s['id']]) for s in targets)} parágrafos, "
        f"proporção PT/Orig = {ratio:.2f}",
        flush=True,
    )

    if len(targets) == len(source["sections"]):
        mark_catalog_translated(args.slug)


if __name__ == "__main__":
    main()

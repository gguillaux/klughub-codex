#!/usr/bin/env python3
"""Fila retomável para traduzir todas as obras integrais pendentes do Klughub Codex.

Prioridade:
1. a-republica (já possui 7/10 livros em .cache/a-republica-partial.json, fechando 100% de Platão)
2. Demais livros ordenados por menor número de palavras (maximizando livros completos por cota diária)

Uso:
    python3 -B scripts/translate_all_pending.py
    python3 -B scripts/translate_all_pending.py --model gemini-3.1-flash-lite-preview --delay 1.2 --workers 3
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "catalog.json"
SOURCES_DIR = ROOT / "data" / "sources"
TRANSLATIONS_DIR = ROOT / "data" / "translations"
CACHE_DIR = ROOT / ".cache"

DAILY_QUOTA_EXIT_CODE = 42


def get_pending_queue() -> list[tuple[str, str, int]]:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items: list[tuple[str, str, int]] = []
    for w in cat.get("works", []):
        slug = w["slug"]
        if w.get("isExcerptOnly"):
            continue
        if w.get("hasFullTranslation") and (TRANSLATIONS_DIR / f"{slug}.json").exists():
            continue
        src_p = SOURCES_DIR / f"{slug}.json"
        if not src_p.exists():
            continue
        src = json.loads(src_p.read_text(encoding="utf-8"))
        words = int(src.get("wordCount", 0))
        items.append((slug, f"{w.get('authorName', '')} — {w.get('title', slug)}", words))

    # Prioriza a-republica (7/10 já salvos) e depois menor contagem de palavras
    items.sort(key=lambda r: (0 if r[0] == "a-republica" else 1, r[2]))
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="Traduz todas as obras pendentes do catálogo.")
    parser.add_argument("--model", default="gemini-3.1-flash-lite-preview")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=35)
    parser.add_argument("--max-batch-words", type=int, default=2200)
    parser.add_argument("--delay", type=float, default=1.2)
    args = parser.parse_args()

    queue = get_pending_queue()
    if not queue:
        print("🎉 Todas as obras integrais do catálogo já estão traduzidas!")
        return

    print(f"=== Fila de tradução integral ({len(queue)} obras pendentes) ===", flush=True)
    for i, (slug, label, words) in enumerate(queue, 1):
        partial = CACHE_DIR / f"{slug}-partial.json"
        tag = " [PARCIAL EM CACHE]" if partial.exists() else ""
        print(f"  {i:2d}. {slug:38s} | {words:7,}w | {label}{tag}", flush=True)

    completed: list[str] = []
    quota_stopped_on: str | None = None
    failed: list[tuple[str, int]] = []

    for slug, label, words in queue:
        print(f"\n==================== {slug} ({label}) ====================", flush=True)
        cmd = [
            sys.executable,
            "-B",
            str(ROOT / "scripts" / "translate_gemini.py"),
            slug,
            "--model",
            args.model,
            "--workers",
            str(args.workers),
            "--batch-size",
            str(args.batch_size),
            "--max-batch-words",
            str(args.max_batch_words),
            "--delay",
            str(args.delay),
        ]
        res = subprocess.run(cmd, cwd=ROOT)
        if res.returncode == 0:
            completed.append(slug)
        elif res.returncode == DAILY_QUOTA_EXIT_CODE:
            quota_stopped_on = slug
            break
        else:
            failed.append((slug, res.returncode))
            print(f"⚠ Falha em {slug} (exit={res.returncode}). Seguindo para a próxima obra.", flush=True)
            continue

    remaining = get_pending_queue()
    print("\n==================== RESUMO DA FILA ====================", flush=True)
    print(f"Concluídas nesta rodada ({len(completed)}): {', '.join(completed) if completed else 'nenhuma'}", flush=True)
    if quota_stopped_on:
        print(f"Interrompida por cota diária em: {quota_stopped_on} (progresso salvo em .cache/{quota_stopped_on}-partial.json)", flush=True)
    if failed:
        print(f"Falhas: {failed}", flush=True)
    print(f"Ainda pendentes: {len(remaining)} obras", flush=True)
    for slug, label, words in remaining:
        partial = CACHE_DIR / f"{slug}-partial.json"
        tag = " [PARCIAL]" if partial.exists() else ""
        print(f"  ○ {slug:38s} | {words:7,}w | {label}{tag}", flush=True)


if __name__ == "__main__":
    main()

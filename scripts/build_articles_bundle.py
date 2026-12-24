#!/usr/bin/env python3
"""Empacota todos os artigos Markdown de content/ em data/articles.json.

Usado pelo Klughub Codex como fallback automático caso o fetch() direto de
arquivos .md falhe (ex.: extensões de navegador, proxies ou indisponibilidade temporária).

Uso:
    python3 scripts/build_articles_bundle.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content"
OUT_PATH = ROOT / "data" / "articles.json"


def main() -> None:
    bundle: dict[str, str] = {}
    for md_path in sorted(CONTENT_DIR.rglob("*.md")):
        rel = "./" + md_path.relative_to(ROOT).as_posix()
        bundle[rel] = md_path.read_text(encoding="utf-8")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    size_kb = OUT_PATH.stat().st_size / 1024
    print(f"✓ {OUT_PATH.relative_to(ROOT)}: {len(bundle)} artigos empacotados ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()

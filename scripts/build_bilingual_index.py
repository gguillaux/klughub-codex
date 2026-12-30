#!/usr/bin/env python3
"""Empacota todas as edições bilíngues de data/bilingual/*.json em um único data/bilingual-index.json
para reduzir a busca global (Ctrl+K) de ~83 requisições HTTP para 1 única requisição.

Uso:
    python3 -B scripts/build_bilingual_index.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "catalog.json"
OUT_PATH = ROOT / "data" / "bilingual-index.json"


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    entries = []
    for w in cat.get("works", []):
        bp = ROOT / w["bilingualPath"].lstrip("./")
        if not bp.exists():
            continue
        data = json.loads(bp.read_text(encoding="utf-8"))
        for sec in data.get("sections", []):
            sec_id = sec.get("id", "")
            sec_title = sec.get("title", "")
            sec_st = sec.get("stephanus", "")
            for pair in sec.get("pairs", []):
                pt = (pair.get("pt") or "").strip()
                if not pt:
                    continue
                entries.append({
                    "w": w["slug"],
                    "t": w["title"],
                    "a": w.get("authorName", ""),
                    "s": sec_id,
                    "st": sec_title,
                    "p": pair.get("stephanus") or sec_st,
                    "pt": pt,
                    "n": (pair.get("note") or "").strip(),
                })
    OUT_PATH.write_text(
        json.dumps({"count": len(entries), "entries": entries}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"✓ {OUT_PATH.relative_to(ROOT)}: {len(entries)} trechos PT-BR empacotados ({OUT_PATH.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Gera robots.txt e sitemap.xml estáticos para o Klughub Codex no GitHub Pages.

Uso:
    python3 -B scripts/build_seo.py
"""

from __future__ import annotations

import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://gguillaux.github.io/klughub-codex/"


def main() -> None:
    today = time.strftime("%Y-%m-%d")

    robots = (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {BASE_URL}sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")

    # Nota: rotas com hash (#/...) não são indexadas separadamente pelo Google,
    # mas listamos a URL canônica principal e os arquivos de descoberta reais.
    sitemap_entries = [
        (BASE_URL, "weekly", "1.0"),
        (f"{BASE_URL}manifest.webmanifest", "monthly", "0.2"),
    ]
    cat = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    _ = len(cat["works"])  # garante catálogo válido

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, freq, prio in sitemap_entries:
        lines.extend([
            "  <url>",
            f"    <loc>{loc}</loc>",
            f"    <lastmod>{today}</lastmod>",
            f"    <changefreq>{freq}</changefreq>",
            f"    <priority>{prio}</priority>",
            "  </url>",
        ])
    lines.append("</urlset>\n")
    (ROOT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")
    print(f"✓ Gerados robots.txt e sitemap.xml (lastmod={today})")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Divide proporcionalmente parágrafos gigantes (>2600 chars) em pares (source, translation)
alinhados 1:1, quebrando exclusivamente em limites de sentença e preservando 100% das palavras.

Uso:
    python3 -B scripts/split_giant_paragraphs.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT_PATH = ROOT / "data" / "catalog.json"
SRC_DIR = ROOT / "data" / "sources"
TR_DIR = ROOT / "data" / "translations"

THRESHOLD = 2600
TARGET_CHUNK = 1400
SENT_SPLIT_RE = re.compile(r"(?<=[.!?…»\"'])\s+(?=[A-ZÀ-ÖØ-Ý«\"'\[\(—–-])")
GRC_SENT_SPLIT_RE = re.compile(r"(?<=[.;·!?])\s+(?=[α-ωἀ-ῷΑ-ΩἈ-ῼ\[\(—–-])")
BEKKER_RE = re.compile(r"\s+(?=\[\d{3,4}[ab]\])")
SEMI_SPLIT_RE = re.compile(r"(?<=[;:])\s+")


def boundary_positions(text: str, regex: re.Pattern[str]) -> list[int]:
    return [m.end() for m in regex.finditer(text) if 120 <= m.start() <= len(text) - 120]


def pick_cuts(text: str, k: int, is_greek: bool = False) -> list[int] | None:
    if k < 2:
        return None
    primary_re = GRC_SENT_SPLIT_RE if is_greek else SENT_SPLIT_RE
    pos = boundary_positions(text, primary_re)
    if is_greek:
        bekker = boundary_positions(text, BEKKER_RE)
        if bekker:
            pos = sorted(set(pos + bekker))
    if len(pos) < k - 1:
        pos = sorted(set(pos + boundary_positions(text, SEMI_SPLIT_RE)))
    if len(pos) < k - 1:
        return None
    n = len(text)
    chosen: list[int] = []
    last = 0
    for j in range(1, k):
        target = int(n * j / k)
        cands = [p for p in pos if p > last + 120 and p < n - 120 * (k - j)]
        if not cands:
            return None
        best = min(cands, key=lambda p: abs(p - target))
        chosen.append(best)
        last = best
    return chosen


def slice_by_cuts(text: str, cuts: list[int]) -> list[str]:
    out = []
    prev = 0
    for c in cuts:
        out.append(text[prev:c].strip())
        prev = c
    out.append(text[prev:].strip())
    return out


def try_split_pair(orig: str, pt: str, is_greek: bool = False) -> tuple[list[str], list[str]] | None:
    mx = max(len(orig), len(pt))
    if mx <= THRESHOLD:
        return None
    k_start = max(2, min(20, round(mx / TARGET_CHUNK)))
    for k in range(k_start, 1, -1):
        oc = pick_cuts(orig, k, is_greek=is_greek)
        pc = pick_cuts(pt, k, is_greek=False)
        if not oc or not pc:
            continue
        os_ = slice_by_cuts(orig, oc)
        ps_ = slice_by_cuts(pt, pc)
        if any(len(a) < 80 or len(b) < 60 for a, b in zip(os_, ps_)):
            continue
        ok = True
        for a, b in zip(os_, ps_):
            ratio = len(b) / max(len(a), 1)
            if not (0.55 <= ratio <= 1.75):
                ok = False
                break
        if ok:
            return os_, ps_
    return None


def main() -> None:
    cat = json.loads(CAT_PATH.read_text(encoding="utf-8"))
    total_splits = 0
    total_new_paras = 0
    works_changed = 0
    for w in cat["works"]:
        if not w.get("hasFullTranslation"):
            continue
        slug = w["slug"]
        sp = SRC_DIR / f"{slug}.json"
        tp = TR_DIR / f"{slug}.json"
        if not sp.exists() or not tp.exists():
            continue
        src = json.loads(sp.read_text(encoding="utf-8"))
        tr = json.loads(tp.read_text(encoding="utf-8"))
        changed = False
        work_splits = 0
        old_max = max(max(len(p) for p in s["paragraphs"]) for s in src["sections"])
        for ss, ts in zip(src["sections"], tr["sections"]):
            assert ss["id"] == ts["id"] and len(ss["paragraphs"]) == len(ts["paragraphs"])
            new_s: list[str] = []
            new_t: list[str] = []
            for o, p in zip(ss["paragraphs"], ts["paragraphs"]):
                res = try_split_pair(o, p, is_greek=(src.get("language") == "grc"))
                if res:
                    os_, ps_ = res
                    new_s.extend(os_)
                    new_t.extend(ps_)
                    work_splits += 1
                    total_new_paras += len(os_) - 1
                    changed = True
                else:
                    new_s.append(o)
                    new_t.append(p)
            ss["paragraphs"] = new_s
            ts["paragraphs"] = new_t
        if changed:
            new_max = max(max(len(p) for p in s["paragraphs"]) for s in src["sections"])
            src["wordCount"] = sum(len(p.split()) for s in src["sections"] for p in s["paragraphs"])
            sp.write_text(json.dumps(src, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            tp.write_text(json.dumps(tr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            works_changed += 1
            total_splits += work_splits
            print(f"✓ {slug:38s} | {work_splits:3d} splits | max {old_max:6,d}c → {new_max:5,d}c")
    print(f"\nResumo: {works_changed} obras atualizadas, {total_splits} blocos gigantes divididos (+{total_new_paras} parágrafos).")


if __name__ == "__main__":
    main()

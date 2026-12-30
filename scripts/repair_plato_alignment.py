#!/usr/bin/env python3
"""Reparo cirúrgico 1-a-1 dos parágrafos desalinhados (Stephanus shift / razão extrema) em Platão.

Retraduz estritamente 1 parágrafo por chamada à API Gemini (sem lote), garantindo paridade
exata dos marcadores Stephanus [NNN] entre o original grego e o português.

Uso:
    python3 -B scripts/repair_plato_alignment.py --dry-run
    python3 -B scripts/repair_plato_alignment.py
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "catalog.json"
ST_RE = re.compile(r"\[(\d+[a-e])\]")

MODELS_CASCADE = [
    "gemini-3.1-flash-lite-preview",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
]


def call_gemini(api_key: str, model: str, prompt: str) -> tuple[str | None, str]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 4096,
        },
    }
    if "2.5-flash" in model:
        payload["generationConfig"]["thinkingConfig"] = {"thinkingBudget": 0}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cands = data.get("candidates") or []
        if not cands:
            return None, "EMPTY"
        parts = (cands[0].get("content") or {}).get("parts") or []
        txt = "".join(p.get("text", "") for p in parts).strip()
        if not txt:
            return None, "EMPTY"
        return txt, "OK"
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="ignore")
        if e.code == 429 and ("exceeded your current quota" in raw.lower() or "perday" in raw.lower()):
            return None, "QUOTA"
        if e.code in (429, 500, 502, 503, 504):
            return None, f"TRANSIENT_{e.code}"
        return None, f"HTTP_{e.code}"
    except Exception:
        return None, "TIMEOUT"


def translate_single(api_key: str, work_title: str, orig: str, exhausted: set[str]) -> str | None:
    st_list = ST_RE.findall(orig)
    st_hint = (
        f"ATENÇÃO: preserve EXATAMENTE o(s) marcador(es) Stephanus {st_list} no mesmo ponto do parágrafo em português (jamais invente ou altere números)."
        if st_list
        else "Não acrescente nenhum marcador Stephanus [NNN] inexistente neste parágrafo."
    )
    prompt = (
        f"Você é tradutor erudito de grego antigo para português brasileiro (PT-BR) no projeto Klughub Codex.\n"
        f"Obra: {work_title} (Platão).\n"
        f"Traduza INTEGRALMENTE e com fidelidade literária apenas este único parágrafo grego para PT-BR claro e fluido.\n"
        f"Regras:\n"
        f"- {st_hint}\n"
        f"- Se houver siglas de interlocutor (ΣΩ., ΦΑΙ., ΚΡ., ΑΛ., ΓΛ., ΠΡ., ΘΕΑΙ., ΘΕΟ., ΠΑΡ., etc.), traduza-as por extenso (Sócrates:, Fedro:, etc.).\n"
        f"- Não resuma, não pule frases, não acrescente comentários, notas, aspas envolventes ou markdown (**).\n"
        f"- Devolva APENAS o parágrafo traduzido.\n\n"
        f"TEXTO GREGO:\n{orig}"
    )
    for model in MODELS_CASCADE:
        if model in exhausted:
            continue
        for attempt in range(2):
            txt, status = call_gemini(api_key, model, prompt)
            if status == "OK" and txt:
                # Strip accidental code fences or bold wrappers
                txt = re.sub(r"^```[a-z]*\s*|\s*```$", "", txt.strip())
                txt = re.sub(r"\s+", " ", txt).strip()
                # If source started with [NNN] and model dropped it, enforce prefix
                if st_list and orig.lstrip().startswith(f"[{st_list[0]}]") and not txt.lstrip().startswith(f"[{st_list[0]}]"):
                    txt = f"[{st_list[0]}] {txt}"
                time.sleep(0.35)
                return txt
            if status == "QUOTA":
                exhausted.add(model)
                print(f"  ⚠ Cota diária esgotada em {model}, tentando próximo…", flush=True)
                break
            time.sleep(2.0 * (attempt + 1))
    return None


def find_issues(cat: dict) -> list[tuple[str, str, str, int, str, str]]:
    issues = []
    for w in cat["works"]:
        if w["philosopher"] != "platao" or not w.get("hasFullTranslation"):
            continue
        slug = w["slug"]
        src = json.loads((ROOT / w["sourcePath"].lstrip("./")).read_text(encoding="utf-8"))
        tr = json.loads((ROOT / w["translationPath"].lstrip("./")).read_text(encoding="utf-8"))
        tr_map = {s["id"]: s for s in tr["sections"]}
        for s in src["sections"]:
            sid = s["id"]
            ts = tr_map[sid]
            for i, (op, tp) in enumerate(zip(s["paragraphs"], ts["paragraphs"])):
                ms = ST_RE.findall(op)
                mt = ST_RE.findall(tp)
                reason = None
                if ms and mt and ms[0] != mt[0]:
                    reason = f"STEPH_SHIFT({ms[0]}->{mt[0]})"
                elif ms and not mt:
                    reason = f"STEPH_MISSING({ms[0]})"
                elif len(op) > 150:
                    r = len(tp) / len(op)
                    if r < 0.52 or r > 2.25:
                        reason = f"RATIO({r:.2f})"
                if reason:
                    issues.append((slug, w["title"], sid, i, reason, op))
    return issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    issues = find_issues(cat)
    print(f"→ Encontrados {len(issues)} parágrafos desalinhados/anômalos em Platão:")
    by_work = {}
    for it in issues:
        by_work.setdefault(it[0], []).append(it)
    for slug, items in by_work.items():
        print(f"  {slug:22s}: {len(items):2d} ({', '.join(f'{x[2]}[{x[3]}]:{x[4]}' for x in items[:3])}{'…' if len(items)>3 else ''})")

    if args.dry_run or not issues:
        return

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("✗ GEMINI_API_KEY ausente.", file=sys.stderr)
        sys.exit(1)

    exhausted: set[str] = set()
    fixed = 0
    for slug, items in by_work.items():
        tp_path = ROOT / "data" / "translations" / f"{slug}.json"
        tr_doc = json.loads(tp_path.read_text(encoding="utf-8"))
        tr_map = {s["id"]: s for s in tr_doc["sections"]}
        changed = False
        for _, title, sid, idx, reason, orig in items:
            if len(exhausted) == len(MODELS_CASCADE):
                print("⏸ Todos os modelos atingiram cota diária.", flush=True)
                if changed:
                    tp_path.write_text(json.dumps(tr_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                sys.exit(42)
            print(f"  ↻ {slug}/{sid}[{idx}] ({reason})…", flush=True)
            pt_new = translate_single(api_key, title, orig, exhausted)
            if pt_new:
                tr_map[sid]["paragraphs"][idx] = pt_new
                fixed += 1
                changed = True
                print(f"    ✓ OK ({len(orig)}c → {len(pt_new)}c | st={ST_RE.findall(pt_new)[:2]})", flush=True)
            else:
                print(f"    ✗ Falha ao retraduzir {slug}/{sid}[{idx}]", flush=True)
        if changed:
            tp_path.write_text(json.dumps(tr_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"  💾 Salvo {tp_path.name}", flush=True)

    print(f"✓ Reparo de alinhamento Platão concluído: {fixed}/{len(issues)} corrigidos.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Detector e reparador cirúrgico de parágrafos defeituosos em data/translations/*.json.

Detecta e corrige apenas os parágrafos com:
- CORRUPT: strings de erro vazadas (`["...`, ```` ``` ````, `{"`, `erro de leitura`, `Aqui está`, `Here is`)
- TRUNCATED: `len(orig) > 200` e `len(pt) < 0.35 * len(orig)`
- ECHO: `len(orig) > 250` e `orig.strip()[:60] == pt.strip()[:60]` (exceto bibliografia em `o-riso/preface`)

Também limpa automaticamente o prefixo alemão duplicado em `sobre-a-religiao/igreja-e-sacerdocio` §1.
Tenta múltiplos modelos Gemini em cascata caso algum esteja em HTTP 429 de cota diária.

Uso:
    python3 -B scripts/repair_translations.py --dry-run
    python3 -B scripts/repair_translations.py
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
TRANSLATIONS_DIR = ROOT / "data" / "translations"

MODELS_CASCADE = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-flash",
    "gemini-3-flash-preview",
    "gemini-3.5-flash",
]


def classify_defect(slug: str, sec_id: str, orig: str, pt: str) -> str | None:
    if slug == "o-riso" and sec_id == "preface":
        return None
    if re.search(r'^\s*(\["|```|\{"|Aqui está|Here is)', pt) or "erro de leitura" in pt.lower():
        return "CORRUPT"
    if len(orig) > 200 and len(pt) < 0.35 * len(orig):
        return "TRUNCATED"
    if len(orig) > 250 and orig.strip()[:60] == pt.strip()[:60]:
        return "ECHO"
    return None


def fix_sobre_a_religiao_prefix() -> bool:
    tp = TRANSLATIONS_DIR / "sobre-a-religiao.json"
    sp = ROOT / "data" / "sources" / "sobre-a-religiao.json"
    if not tp.exists() or not sp.exists():
        return False
    tr = json.loads(tp.read_text(encoding="utf-8"))
    src = json.loads(sp.read_text(encoding="utf-8"))
    src_map = {s["id"]: s["paragraphs"] for s in src["sections"]}
    changed = False
    for s in tr["sections"]:
        if s["id"] == "igreja-e-sacerdocio":
            orig0 = src_map[s["id"]][0]
            pt0 = s["paragraphs"][0]
            if pt0.startswith(orig0[:80]) and len(pt0) > len(orig0) + 500:
                idx = pt0.find("Aqueles dentre vós")
                if idx < 0:
                    idx = pt0.find("Aqueles")
                if idx > len(orig0) - 20:
                    s["paragraphs"][0] = pt0[idx:].strip()
                    changed = True
                    print(f"✓ Removido prefixo alemão duplicado em sobre-a-religiao/igreja-e-sacerdocio[0] ({idx} chars)")
    if changed:
        tp.write_text(json.dumps(tr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return changed


def call_gemini(api_key: str, model: str, prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.25},
    }
    if "2.5-flash" in model:
        payload["generationConfig"]["thinkingConfig"] = {"thinkingBudget": 0}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=55) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    cands = body.get("candidates") or []
    if not cands:
        raise RuntimeError(f"Sem candidates ({model})")
    fr = cands[0].get("finishReason", "")
    if fr == "RECITATION":
        raise RuntimeError(f"RECITATION ({model})")
    parts = cands[0].get("content", {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError(f"Resposta vazia ({model}, finishReason={fr})")
    return text


def translate_single(api_key: str, active_models: list[str], title: str, sec_title: str, src_lang: str, orig: str) -> str:
    # Se o parágrafo for gigantesco (>6000 chars), fatia por frases para nunca truncar
    if len(orig) > 6000:
        sents = re.split(r"(?<=[.!?])\s+(?=[A-ZÀÂÄÆÇÉÈÊËÎÏÔŒÙÛÜ«“\"‘(])", orig)
        chunks: list[str] = []
        cur: list[str] = []
        cur_len = 0
        for s in sents:
            if cur and cur_len + len(s) > 4000:
                chunks.append(" ".join(cur))
                cur = [s]
                cur_len = len(s)
            else:
                cur.append(s)
                cur_len += len(s)
        if cur:
            chunks.append(" ".join(cur))
        print(f"    ↪ parágrafo longo ({len(orig)} chars) dividido em {len(chunks)} partes", flush=True)
        return " ".join(
            translate_single(api_key, active_models, title, sec_title, src_lang, ch)
            for ch in chunks
        )

    prompt = (
        f'Você é um tradutor filosófico rigoroso do projeto Klughub Codex.\n'
        f'Traduza INTEGRALMENTE e com fidelidade literária o parágrafo abaixo da obra "{title}" ({sec_title}) '
        f"para o português do Brasil (PT-BR). O texto base é em '{src_lang}', mas pode conter citações em "
        f"latim, grego antigo, francês, italiano, inglês ou alemão — TRADUZA TAMBÉM essas citações para PT-BR "
        f"(NUNCA devolva o parágrafo copiado no idioma original, NUNCA resuma, NUNCA omita frases).\n"
        f"Preserve marcadores iniciais como '[337d]', '[278e]', '[Seção 4]', 'PROPOSITIO —', siglas de diálogo "
        f"(ΣΩ. → Sócrates:, ΦΑΙ. → Fedro:). Retorne APENAS a tradução limpa em texto simples, sem aspas extras, "
        f"sem JSON e sem comentários.\n\n{orig}"
    )

    last_err: Exception | None = None
    for model in list(active_models):
        for attempt in range(2):
            try:
                out = call_gemini(api_key, model, prompt).strip()
                time.sleep(1.5)
                if out and not re.search(r'^\s*(\["|```|\{"|Aqui está|Here is)', out):
                    return out
                raise RuntimeError("Saída malformada")
            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8", errors="replace")
                last_err = RuntimeError(f"HTTP {e.code} ({model}): {raw[:220]}")
                if e.code == 429:
                    if "per day" in raw.lower() or "perday" in raw.lower() or "free_tier_requests" in raw.lower() or "exceeded your current quota" in raw.lower():
                        print(f"    ⏸ Modelo {model} sem cota diária; tentando próximo…", flush=True)
                        if model in active_models:
                            active_models.remove(model)
                        break
                    time.sleep(10)
                    continue
                if e.code == 404:
                    if model in active_models:
                        active_models.remove(model)
                    break
                if e.code in (500, 502, 503, 504) and attempt == 0:
                    time.sleep(6)
                    continue
                break
            except Exception as exc:
                last_err = exc
                if attempt == 0:
                    time.sleep(4)
                    continue
                break
    raise RuntimeError(f"Nenhum modelo conseguiu traduzir: {last_err}")


def scan_defects() -> list[dict]:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    found = []
    for w in cat["works"]:
        slug = w["slug"]
        tp = TRANSLATIONS_DIR / f"{slug}.json"
        if not tp.exists():
            continue
        src = json.loads((ROOT / w["sourcePath"]).read_text(encoding="utf-8"))
        src_map = {s["id"]: s for s in src["sections"]}
        tr = json.loads(tp.read_text(encoding="utf-8"))
        for s in tr["sections"]:
            orig_paras = src_map[s["id"]]["paragraphs"]
            for i, (orig, pt) in enumerate(zip(orig_paras, s["paragraphs"])):
                kind = classify_defect(slug, s["id"], orig, pt)
                if kind:
                    found.append({
                        "slug": slug,
                        "titlePt": w["title"],
                        "srcLang": w.get("sourceLanguage", "en"),
                        "secId": s["id"],
                        "secTitle": s["title"],
                        "idx": i,
                        "kind": kind,
                        "orig": orig,
                        "pt": pt,
                    })
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not args.dry_run:
        fix_sobre_a_religiao_prefix()

    defects = scan_defects()
    print(f"→ Encontrados {len(defects)} parágrafos defeituosos:")
    for d in defects:
        print(f"  [{d['kind']:9}] {d['slug']} / {d['secId']}[{d['idx']}] ({len(d['orig'])}w→{len(d['pt'])}c)")

    if args.dry_run or not defects:
        return 0

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Erro: GEMINI_API_KEY ausente.", file=sys.stderr)
        return 1

    active_models = list(MODELS_CASCADE)
    by_slug: dict[str, list[dict]] = {}
    for d in defects:
        by_slug.setdefault(d["slug"], []).append(d)

    fixed = 0
    failed = 0
    for slug, items in by_slug.items():
        tp = TRANSLATIONS_DIR / f"{slug}.json"
        tr = json.loads(tp.read_text(encoding="utf-8"))
        sec_map = {s["id"]: s for s in tr["sections"]}
        dirty = False
        for d in items:
            if not active_models:
                print("⏸ Todos os modelos da cascata atingiram cota.", flush=True)
                failed += 1
                continue
            print(f"  ↻ {slug}/{d['secId']}[{d['idx']}] ({d['kind']}, {len(d['orig'])} chars)...", flush=True)
            try:
                new_pt = translate_single(api_key, active_models, d["titlePt"], d["secTitle"], d["srcLang"], d["orig"])
                sec_map[d["secId"]]["paragraphs"][d["idx"]] = new_pt
                tp.write_text(json.dumps(tr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                fixed += 1
                print(f"    ✓ OK ({len(d['orig'])} → {len(new_pt)} chars)", flush=True)
            except Exception as exc:
                failed += 1
                print(f"    ✗ FALHOU: {exc}", flush=True)

    print(f"✓ Reparo concluído: {fixed} corrigidos, {failed} pendentes.")
    return 0 if failed == 0 else 42


if __name__ == "__main__":
    raise SystemExit(main())

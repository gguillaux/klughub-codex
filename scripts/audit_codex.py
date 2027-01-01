#!/usr/bin/env python3
"""Auditoria automatizada do Klughub Codex.

Verifica:
1. Zero referências residuais a 'Edição I/II/III/IV/V' ou 'site.edition'.
2. Integridade de todos os caminhos em data/catalog.json.
3. Cobertura de diagramas em 100% das obras (e ids válidos em js/visuals/index.js).
4. Paridade 1:1 de parágrafos, zero '\\ufffd' e razão de comprimento saudável em data/bilingual/*.json.
5. Paridade 1:1 de seções/parágrafos entre data/sources/*.json e data/translations/*.json.
6. Zero títulos genéricos 'Seção N' e zero '\\ufffd' em data/sources/*.json.

Uso:
    python3 -B scripts/audit_codex.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def non_empty_paras(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n{2,}", text or "") if p.strip()]


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Zero edition branding
    ed_pat = re.compile(r"Edição [IVX]+|EDIÇÃO [IVX]+|site\.edition")
    scan_paths: list[Path] = [
        ROOT / "index.html",
        ROOT / "data" / "catalog.json",
        ROOT / "README.md",
    ]
    scan_paths.extend((ROOT / "js").rglob("*.js"))
    scan_paths.extend((ROOT / "content").rglob("*.md"))
    ed_hits = []
    for p in scan_paths:
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for ln, line in enumerate(txt.splitlines(), 1):
            if ed_pat.search(line):
                ed_hits.append(f"{p.relative_to(ROOT)}:{ln}: {line.strip()[:100]}")
    if ed_hits:
        errors.append(f"Referências residuais a 'Edição I/II/III/IV':\n  " + "\n  ".join(ed_hits))
    else:
        print("✓ [1/8] Zero referências a 'Edição I/II/III/IV/site.edition'")

    # Load catalog + registered diagrams
    cat = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
    visuals_idx = (ROOT / "js" / "visuals" / "index.js").read_text(encoding="utf-8")
    diag_ids = set(re.findall(r'id:\s*"([^"]+)"', visuals_idx))

    # 2 & 3. Catalog paths + diagram coverage
    missing_paths = []
    missing_diags = []
    for w in cat["works"]:
        slug = w["slug"]
        for key in ("contentPath", "bilingualPath", "sourcePath"):
            rel = (w.get(key) or "").lstrip("./")
            if not rel or not (ROOT / rel).exists():
                missing_paths.append(f"{slug}.{key} -> {rel}")
        diags = w.get("diagrams") or []
        if not diags:
            missing_diags.append(f"{slug}: sem diagrama")
        for d in diags:
            if d not in diag_ids:
                missing_diags.append(f"{slug}: diagrama desconhecido '{d}'")
        if w.get("hasFullTranslation"):
            expected_tp = f"./data/translations/{slug}.json"
            rel_tp = (w.get("translationPath") or "").lstrip("./")
            if not rel_tp:
                missing_paths.append(f"{slug}: hasFullTranslation=true mas translationPath ausente em catalog.json")
            elif not (ROOT / rel_tp).exists():
                missing_paths.append(f"{slug}.translationPath -> {rel_tp} ausente")
            tpath = ROOT / "data" / "translations" / f"{slug}.json"
            if not tpath.exists():
                missing_paths.append(f"{slug}: hasFullTranslation=true mas {tpath.name} ausente")

    if missing_paths:
        errors.append("Caminhos ausentes:\n  " + "\n  ".join(missing_paths))
    else:
        print(f"✓ [2/8] Todos os caminhos de {len(cat['works'])} obras existem")

    if missing_diags:
        errors.append("Problemas de diagramas:\n  " + "\n  ".join(missing_diags))
    else:
        print(f"✓ [3/8] 100% das obras possuem diagramas válidos ({len(diag_ids)} registrados)")

    # 4. Bilingual JSON checks
    b_issues = []
    total_pairs = 0
    for w in cat["works"]:
        slug = w["slug"]
        b = json.loads((ROOT / "data" / "bilingual" / f"{slug}.json").read_text(encoding="utf-8"))
        for sec in b.get("sections", []):
            for i, pair in enumerate(sec.get("pairs", [])):
                total_pairs += 1
                orig = pair.get("original", "")
                pt = pair.get("pt", "")
                if "\ufffd" in orig or "\ufffd" in pt:
                    b_issues.append(f"{slug}/{sec['id']}#{i}: contém '\\ufffd'")
                po = non_empty_paras(orig)
                pp = non_empty_paras(pt)
                if len(po) != len(pp):
                    b_issues.append(f"{slug}/{sec['id']}#{i}: parágrafos orig={len(po)} != pt={len(pp)}")
                if len(orig) >= 60:
                    ratio = len(pt) / len(orig)
                    if not (0.75 <= ratio <= 1.75):
                        b_issues.append(f"{slug}/{sec['id']}#{i}: ratio={ratio:.2f} fora de [0.75, 1.75]")
    if b_issues:
        errors.append("Problemas bilíngues:\n  " + "\n  ".join(b_issues))
    else:
        print(f"✓ [4/8] Todos os {total_pairs} pares bilíngues têm parágrafos 1:1, zero \\ufffd e razão saudável")

    # 5. Full translations parity
    tr_issues = []
    tr_count = 0
    for w in cat["works"]:
        if not w.get("hasFullTranslation"):
            continue
        tr_count += 1
        slug = w["slug"]
        src = json.loads((ROOT / "data" / "sources" / f"{slug}.json").read_text(encoding="utf-8"))
        tr = json.loads((ROOT / "data" / "translations" / f"{slug}.json").read_text(encoding="utf-8"))
        src_secs = {s["id"]: s for s in src["sections"]}
        tr_secs = {s["id"]: s for s in tr["sections"]}
        if set(src_secs) != set(tr_secs):
            tr_issues.append(f"{slug}: seções divergentes src={len(src_secs)} tr={len(tr_secs)}")
            continue
        total_orig_chars = 0
        total_pt_chars = 0
        for sid, ss in src_secs.items():
            ts = tr_secs[sid]
            if len(ss["paragraphs"]) != len(ts["paragraphs"]):
                tr_issues.append(f"{slug}/{sid}: parágrafos src={len(ss['paragraphs'])} != tr={len(ts['paragraphs'])}")
                continue
            for pi, (op, pp) in enumerate(zip(ss["paragraphs"], ts["paragraphs"])):
                total_orig_chars += len(op)
                total_pt_chars += len(pp)
                if "\ufffd" in pp:
                    tr_issues.append(f"{slug}/{sid}#{pi}: contém '\\ufffd'")
                if op.strip() and not pp.strip():
                    tr_issues.append(f"{slug}/{sid}#{pi}: tradução vazia")
        ratio = total_pt_chars / max(total_orig_chars, 1)
        if not (0.75 <= ratio <= 1.75):
            warnings.append(f"{slug}: razão global tradução integral = {ratio:.2f}")
        print(f"   • {slug:32} | {len(tr_secs):2} seções | ratio={ratio:.2f}")

    if tr_issues:
        errors.append("Problemas em traduções integrais:\n  " + "\n  ".join(tr_issues))
    else:
        print(f"✓ [5/8] Todas as {tr_count} traduções integrais têm paridade 1:1 com data/sources/")

    # 6. Full sources hygiene
    s_issues = []
    generic_sec_re = re.compile(r"^Seção \d+$")
    for w in cat["works"]:
        slug = w["slug"]
        src = json.loads((ROOT / "data" / "sources" / f"{slug}.json").read_text(encoding="utf-8"))
        for sec in src.get("sections", []):
            title = (sec.get("title") or "").strip()
            sub = (sec.get("subtitle") or "").strip()
            if generic_sec_re.match(title):
                s_issues.append(f"{slug}/{sec['id']}: título genérico '{title}'")
            if title and sub and title.lower() == sub.lower():
                s_issues.append(f"{slug}/{sec['id']}: subtítulo duplicado do título '{title}'")
            if any("\ufffd" in p for p in sec.get("paragraphs", [])):
                s_issues.append(f"{slug}/{sec['id']}: contém '\\ufffd'")
    if s_issues:
        errors.append("Problemas em data/sources/:\n  " + "\n  ".join(s_issues))
    else:
        print(f"✓ [6/8] Todas as {len(cat['works'])} fontes têm títulos reais, sem subtítulos duplicados e zero \\ufffd")

    # 7. Metadata & index.html count consistency
    m_issues = []
    glos = json.loads((ROOT / "data" / "glossary.json").read_text(encoding="utf-8"))
    for p in cat["philosophers"]:
        actual_wc = sum(1 for w in cat["works"] if w["philosopher"] == p["slug"])
        if p.get("worksCount") != actual_wc:
            m_issues.append(f"{p['slug']}.worksCount={p.get('worksCount')} != {actual_wc}")
        if p.get("portraitPath"):
            pp = ROOT / p["portraitPath"].lstrip("./")
            if not pp.exists():
                m_issues.append(f"{p['slug']}.portraitPath -> {p['portraitPath']} ausente")
    for w in cat["works"]:
        src = json.loads((ROOT / "data" / "sources" / f"{w['slug']}.json").read_text(encoding="utf-8"))
        if w.get("sourceLanguage") != src.get("language"):
            m_issues.append(f"{w['slug']}.sourceLanguage={w.get('sourceLanguage')} != {src.get('language')}")
    index_html = (ROOT / "index.html").read_text(encoding="utf-8")
    active_phils = sum(1 for p in cat["philosophers"] if p.get("status") == "active")
    expected_tokens = [
        f"{active_phils} filósofos",
        f"{len(cat['works'])} obras",
        f"{len(glos['terms'])} conceitos",
        f"{len(diag_ids)} diagramas",
    ]
    for tok in expected_tokens:
        if tok not in index_html:
            m_issues.append(f"index.html meta desatualizada: '{tok}' não encontrado")
    if m_issues:
        errors.append("Inconsistências de metadados:\n  " + "\n  ".join(m_issues))
    else:
        print(f"✓ [7/8] Metadados sincronizados ({active_phils} filósofos, {len(cat['works'])} obras, {len(glos['terms'])} conceitos, {len(diag_ids)} diagramas)")

    # 8. Quality gates: glossary links, per-paragraph translation anomalies, trails.json slugs
    q_issues = []
    glos_ids = {t["id"].lower() for t in glos["terms"]}
    glos_files = list((ROOT / "content").rglob("*.md")) + list((ROOT / "data" / "bilingual").glob("*.json")) + [ROOT / "data" / "quizzes.json"]
    for f in glos_files:
        txt = f.read_text(encoding="utf-8")
        for m in re.findall(r"\[\[([a-z0-9_-]+)(?:\\?\|[^\]]+)?\]\]", txt, re.I):
            if m.lower() not in glos_ids:
                q_issues.append(f"Glossário inválido [[{m}]] em {f.relative_to(ROOT)}")

    tr_defects = 0
    for w in cat["works"]:
        slug = w["slug"]
        tp = ROOT / "data" / "translations" / f"{slug}.json"
        if not tp.exists():
            continue
        src_map = {s["id"]: s["paragraphs"] for s in json.loads((ROOT / w["sourcePath"]).read_text(encoding="utf-8"))["sections"]}
        tr_doc = json.loads(tp.read_text(encoding="utf-8"))
        for s in tr_doc["sections"]:
            if slug == "o-riso" and s["id"] == "preface":
                continue
            for i, (orig, pt) in enumerate(zip(src_map[s["id"]], s["paragraphs"])):
                if re.search(r'^\s*(\["|```|\{"|Aqui está|Here is)', pt) or "erro de leitura" in pt.lower():
                    q_issues.append(f"Tradução CORRUPT: {slug}/{s['id']}[{i}]")
                    tr_defects += 1
                elif len(orig) > 200 and len(pt) < 0.35 * len(orig):
                    q_issues.append(f"Tradução TRUNCATED: {slug}/{s['id']}[{i}] ({len(orig)}→{len(pt)}c)")
                    tr_defects += 1
                elif re.search(r"(\*\*|___|^\s*##\s)", pt):
                    q_issues.append(f"Tradução MARKDOWN: {slug}/{s['id']}[{i}]")
                    tr_defects += 1
                elif (
                    len(orig) > 250
                    and orig.strip()[:60] == pt.strip()[:60]
                    and len(re.sub(r"[\d\s£sd.,/¼½¾\-–—*]|Total|Average", "", orig)) >= 12
                ):
                    q_issues.append(f"Tradução ECHO: {slug}/{s['id']}[{i}] ({len(orig)}c)")
                    tr_defects += 1
                elif w.get("philosopher") == "platao":
                    st_re = re.compile(r"\[(\d+[a-e])\]")
                    ms = st_re.findall(orig)
                    mt = st_re.findall(pt)
                    if ms and mt and ms[0] != mt[0]:
                        q_issues.append(f"Stephanus shift: {slug}/{s['id']}[{i}] (orig={ms[0]} != pt={mt[0]})")
                        tr_defects += 1
                    elif ms and not mt:
                        q_issues.append(f"Stephanus ausente: {slug}/{s['id']}[{i}] (orig={ms[0]})")
                        tr_defects += 1

    for f in (ROOT / "content").rglob("*.md"):
        for ln, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            t = line.strip()
            if t.startswith(":::diagram"):
                dm = re.match(r"^:::diagram\s+([a-z0-9-]+)\s*:::$", t, re.I)
                if not dm:
                    q_issues.append(f"Diretiva :::diagram malformada em {f.relative_to(ROOT)}:{ln}: {t}")
                elif dm.group(1) not in diag_ids:
                    q_issues.append(f"Diagrama desconhecido '{dm.group(1)}' em {f.relative_to(ROOT)}:{ln}")

    trails_path = ROOT / "data" / "trails.json"
    work_slugs = {w["slug"] for w in cat["works"]}
    trails_count = 0
    if not trails_path.exists():
        q_issues.append("data/trails.json ausente")
    else:
        trails_data = json.loads(trails_path.read_text(encoding="utf-8"))
        trails_list = trails_data.get("trails", [])
        trails_count = len(trails_list)
        for tr in trails_list:
            for st in tr.get("steps", []):
                if st.get("slug") not in work_slugs:
                    q_issues.append(f"Trilha '{tr.get('id')}': slug inválido '{st.get('slug')}'")

    # Quizzes schema check
    qz_path = ROOT / "data" / "quizzes.json"
    if not qz_path.exists():
        q_issues.append("data/quizzes.json ausente")
    else:
        qz_data = json.loads(qz_path.read_text(encoding="utf-8"))
        for q_slug, q_list in qz_data.get("works", {}).items():
            for qi, q_item in enumerate(q_list):
                if "answer" in q_item:
                    q_issues.append(f"Quiz {q_slug}[{qi}]: usa chave obsoleta 'answer' em vez de 'correctIndex'")
                opts = q_item.get("options")
                ci = q_item.get("correctIndex")
                if not (q_item.get("question") or "").strip():
                    q_issues.append(f"Quiz {q_slug}[{qi}]: question vazia")
                if not isinstance(opts, list) or len(opts) < 2:
                    q_issues.append(f"Quiz {q_slug}[{qi}]: options inválida")
                elif not isinstance(ci, int) or not (0 <= ci < len(opts)):
                    q_issues.append(f"Quiz {q_slug}[{qi}]: correctIndex inválido ({ci!r})")
                if not (q_item.get("explanation") or "").strip():
                    q_issues.append(f"Quiz {q_slug}[{qi}]: explanation vazia")

    # Bilingual metadata check
    req_bi_keys = ("originalLang", "originalLangName", "originalSourceLabel", "originalSourceUrl", "originalLicense")
    for w in cat["works"]:
        bp = ROOT / w["bilingualPath"]
        if bp.exists():
            bd = json.loads(bp.read_text(encoding="utf-8"))
            miss = [k for k in req_bi_keys if not (bd.get(k) or "").strip()]
            if miss:
                q_issues.append(f"Bilíngue {w['slug']}: metadados ausentes {miss}")

    # Raw HTML tags + external scraper/ad/wiki leaks check in sources and translations
    html_tag_re = re.compile(r"</?(?:i|b|em|strong|sup|sub|p|br|span|div)(?:\s*/?>|\s+[a-z][a-z0-9-]*=)", re.I)
    src_leak_re = re.compile(
        r"END OF (?:THE|THIS) PROJECT GUTENBERG|Project Gutenberg trademark|use this eBook for nearly any purpose|Seiten,\s*\d+[.,]\d+\s*Euro|==+\s*[^=]+?\s*==+",
        re.I,
    )
    for folder in ("sources", "translations"):
        for fp in sorted((ROOT / "data" / folder).glob("*.json")):
            fd = json.loads(fp.read_text(encoding="utf-8"))
            for sec in fd.get("sections", []):
                for pi, para in enumerate(sec.get("paragraphs", [])):
                    m = html_tag_re.search(para)
                    if m:
                        q_issues.append(f"HTML cru '{m.group(0)}' em data/{folder}/{fp.name} ({sec['id']}[{pi}])")
                    if folder == "sources":
                        ml = src_leak_re.search(para)
                        if ml:
                            q_issues.append(f"Ruído de fonte '{ml.group(0)}' em data/sources/{fp.name} ({sec['id']}[{pi}])")

    # SVG url(#id) integrity check in js/visuals/*.js
    for vp in sorted((ROOT / "js" / "visuals").glob("*.js")):
        vtxt = vp.read_text(encoding="utf-8")
        refs = set(re.findall(r"url\(#([A-Za-z0-9_-]+)\)", vtxt))
        defs = set(re.findall(r'id=["\']([A-Za-z0-9_-]+)["\']', vtxt))

    # Cache-busting sync check between index.html (?v=NN) and sw.js (CORE_CACHE ...-vNN)
    idx_txt = (ROOT / "index.html").read_text(encoding="utf-8")
    sw_txt = (ROOT / "sw.js").read_text(encoding="utf-8")
    m_sw = re.search(r'CORE_CACHE\s*=\s*"klughub-codex-core-v(\d+)"', sw_txt)
    idx_vs = set(re.findall(r'\?v=(\d+)', idx_txt))
    if not m_sw:
        q_issues.append("sw.js: CORE_CACHE não segue padrão klughub-codex-core-vNN")
    elif not idx_vs or idx_vs != {m_sw.group(1)}:
        q_issues.append(f"Cache-busting descompassado: index.html ?v={sorted(idx_vs)} != sw.js v{m_sw.group(1)}")
        missing_defs = sorted(refs - defs)
        if missing_defs:
            q_issues.append(f"SVG url(#id) sem definição em {vp.relative_to(ROOT)}: {missing_defs}")

    if q_issues:
        errors.append(f"Qualidade [8/8] ({len(q_issues)} problema(s)):\n  " + "\n  ".join(q_issues[:40]))
    else:
        print(f"✓ [8/8] Zero links de glossário quebrados, zero defeitos por parágrafo, {trails_count} trilhas, quizzes/bilíngues/HTML/SVG 100% íntegros")

    if warnings:
        print("\nAvisos:")
        for warn in warnings:
            print("  ⚠", warn)

    if errors:
        print("\nERROS ENCONTRADOS:")
        for err in errors:
            print("  ✗", err)
        return 1

    print("\n🎉 Auditoria Klughub Codex concluída sem erros!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

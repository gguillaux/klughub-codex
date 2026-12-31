#!/usr/bin/env python3
"""Traduz textos integrais de data/sources/<slug>.json para PT-BR usando a API REST do Gemini
(sem exigir dependências externas além da biblioteca padrão do Python).

Recursos:
- Batching inteligente por quantidade de parágrafos e palavras (--batch-size / --max-batch-words).
- Checkpoint incremental seguro em .cache/<slug>-partial.json (retomável sem poluir data/translations/).
- Promoção atômica para data/translations/<slug>.json + hasFullTranslation=true somente após 100% concluído e auditado.
- Detecção de cota diária (exit code 42) vs. limite transitório por minuto (backoff suave).

Requer:
    export GEMINI_API_KEY="sua-chave"

Uso:
    python3 -B scripts/translate_gemini.py a-republica
    python3 -B scripts/translate_gemini.py etica-spinoza --model gemini-3.1-flash-lite-preview --batch-size 35 --max-batch-words 2200 --workers 3 --delay 1.2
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
CACHE_DIR = ROOT / ".cache"
GLOSSARY_PATH = ROOT / "data" / "glossary.json"
CATALOG_PATH = ROOT / "data" / "catalog.json"

DAILY_QUOTA_EXIT_CODE = 42
_SAVE_LOCK = threading.Lock()
_RATE_LOCK = threading.Lock()
_LAST_CALL_TS = 0.0
_DAILY_ABORT = threading.Event()


class DailyQuotaExceeded(RuntimeError):
    """Lançada quando a cota diária da API Gemini se esgota."""


class RecitationFiltered(RuntimeError):
    """Lançada quando o filtro RECITATION do Gemini bloqueia uma resposta."""


def _is_daily_quota_error(raw_err: str) -> bool:
    low = raw_err.lower()
    if any(needle in low for needle in ("perminute", "per minute", "per_minute")):
        return False
    return any(
        needle in low
        for needle in (
            "per day",
            "requests per day",
            "perday",
            "per_day",
            "rpd",
        )
    )


def _throttle(delay_sec: float) -> None:
    global _LAST_CALL_TS
    if delay_sec <= 0:
        return
    with _RATE_LOCK:
        now = time.monotonic()
        wait = delay_sec - (now - _LAST_CALL_TS)
        if wait > 0:
            time.sleep(wait)
        _LAST_CALL_TS = time.monotonic()


def mark_catalog_translated(slug: str) -> None:
    if not CATALOG_PATH.exists():
        return
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    changed = False
    for work in catalog.get("works", []):
        if work.get("slug") == slug:
            expected_tp = f"./data/translations/{slug}.json"
            if not work.get("hasFullTranslation"):
                work["hasFullTranslation"] = True
                changed = True
            if work.get("translationPath") != expected_tp:
                work["translationPath"] = expected_tp
                changed = True
    if changed:
        CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  ✓ Atualizado hasFullTranslation=true para {slug} em data/catalog.json", flush=True)


def load_glossary_prompt() -> str:
    if not GLOSSARY_PATH.exists():
        return ""
    data = json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))
    lines = [
        f"- {t['term']} ({t.get('greek', '')}): {t['short']}"
        for t in data.get("terms", [])
    ]
    return "\n".join(lines)


def chunk_paragraphs(
    paragraphs: list[str],
    max_paras: int = 35,
    max_words: int = 2200,
) -> list[list[str]]:
    """Agrupa parágrafos em lotes respeitando limites de quantidade e palavras."""
    chunks: list[list[str]] = []
    cur: list[str] = []
    cur_words = 0
    for p in paragraphs:
        pw = len(p.split())
        if cur and (len(cur) >= max_paras or (cur_words + pw > max_words)):
            chunks.append(cur)
            cur = [p]
            cur_words = pw
        else:
            cur.append(p)
            cur_words += pw
    if cur:
        chunks.append(cur)
    return chunks


def call_gemini_rest(
    api_key: str,
    model: str,
    prompt: str,
    temperature: float = 0.2,
    json_mode: bool = True,
    delay_sec: float = 1.0,
) -> str:
    if _DAILY_ABORT.is_set():
        raise DailyQuotaExceeded("Cota diária já atingida nesta execução.")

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
    elif "helium" in model:
        payload["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "minimal"}
    elif any(tag in model for tag in ("hydrogen", "gemini-3.8-", "gemini-3.7-", "gemini-3.5-", "gemini-3-flash")):
        payload["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "low"}

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    backoff_seq = [8.0, 20.0, 40.0, 65.0]
    last_err: Exception | None = None
    for attempt in range(1, len(backoff_seq) + 2):
        if _DAILY_ABORT.is_set():
            raise DailyQuotaExceeded("Cota diária já atingida nesta execução.")
        _throttle(delay_sec)
        try:
            with urllib.request.urlopen(req, timeout=150) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            candidates = body.get("candidates") or []
            if not candidates:
                raise RuntimeError(f"Resposta sem candidates: {str(body)[:300]}")
            finish_reason = candidates[0].get("finishReason", "")
            if finish_reason == "RECITATION":
                raise RecitationFiltered(f"Filtro RECITATION ({model}) acionado.")
            parts = candidates[0].get("content", {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts).strip()
            if not text:
                raise RuntimeError(f"Resposta vazia (finishReason={finish_reason}): {str(body)[:300]}")
            return text
        except urllib.error.HTTPError as e:
            raw_err = e.read().decode("utf-8", errors="replace")
            last_err = RuntimeError(f"HTTP {e.code}: {raw_err[:350]}")
            if e.code == 429 and _is_daily_quota_error(raw_err):
                _DAILY_ABORT.set()
                raise DailyQuotaExceeded(f"Cota diária excedida ({model}): {raw_err[:300]}") from e
            if e.code in (429, 500, 502, 503, 504) and attempt <= len(backoff_seq):
                wait = backoff_seq[attempt - 1]
                if e.code == 429:
                    m_retry = re.search(r'retry(?:Delay["\']?\s*:\s*["\']?|\s+in\s+)(\d+(?:\.\d+)?)s', raw_err, re.I)
                    if m_retry:
                        wait = min(70.0, max(wait, float(m_retry.group(1)) + 2.0))
                print(f"    ⏳ {model} HTTP {e.code}, aguardando {wait:.0f}s (tentativa {attempt})…", flush=True)
                time.sleep(wait)
                continue
            if e.code == 429:
                _DAILY_ABORT.set()
                raise DailyQuotaExceeded(f"HTTP 429 persistente ({model}): {raw_err[:300]}") from e
            raise last_err
        except (DailyQuotaExceeded, RecitationFiltered):
            raise
        except Exception as e:
            last_err = e
            if attempt <= len(backoff_seq):
                wait = min(30.0, backoff_seq[attempt - 1])
                print(f"    ⏳ Erro transitório ({type(e).__name__}), aguardando {wait:.0f}s…", flush=True)
                time.sleep(wait)
                continue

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


PLATO_SLUGS = {
    "apologia-de-socrates",
    "o-banquete",
    "fedro",
    "a-republica",
    "protagoras",
    "cratilo",
    "parmenides",
    "teeteto",
    "timeu",
    "critias",
    "eutifron",
    "criton",
    "fedon",
    "gorgias",
    "menon",
}

PLATO_EDITORIAL_GUIDE = (
    "DIRETRIZ EDITORIAL OBRIGATÓRIA DE PLATÃO (Klughub Codex):\n"
    "- TRATAMENTO ÚNICO: use consistentemente 'você' / 'vocês' (3ª pessoa do singular/plural) em TODO o diálogo. "
    "PROIBIDO usar 'tu', 'vós', 'teu', 'tua', 'teus', 'tuas', 'dizes', 'fazes', 'sabes', 'podes', 'tens', 'vês', 'ouves', 'vosso'.\n"
    "- ESTILO: português brasileiro contemporâneo, natural, ágil e filosoficamente preciso — preserve a ironia socrática e o ritmo do diálogo.\n"
    "- STEPHANUS INLINE: preserve EXATAMENTE todos os marcadores '[17a]', '[2a]', '[57a]', '[447a]', etc. nas posições correspondentes dentro da frase (nunca omita, nunca invente).\n"
    "- INTERLOCUTORES: traduza rótulos e siglas gregas por extenso (ΣΩ.→Sócrates:, ΕΥΘ.→Eutífron:, ΚΡ.→Críton:, ΦΑΙΔ.→Fédon:, ΕΧ.→Equécrates:, "
    "ΚΕΒ.→Cebes:, ΣΙΜ.→Símias:, ΓΟΡ.→Górgias:, ΠΩΛ.→Polo:, ΚΑΛ.→Cálicles:, ΧΑΙ.→Querefonte:, ΜΕΝ.→Mênon:, ΑΝ.→Ânito:, ΠΑΙ.→Escravo:, "
    "ΘΕΟ.→Teodoro:, ΘΕΑΙ.→Teeteto:, ΕΡΜ.→Hermógenes:, ΚΡΑ.→Crátilo:, ΤΙ.→Timeu:, ΚΡΙ.→Crítias:, ΦΑΙ.→Fedro:, ΓΛ.→Gláucon:, ΑΔ.→Adimanto:, "
    "ΑΛ.→Alcibíades:, ΠΡΩ.→Protágoras:, ΙΠ.→Hípias:). Em falas sem rótulo, use travessão (—).\n"
    "- TERMINOLOGIA FIXA: εἶδος/ἰδέα → Forma/Ideia; ψυχή → alma; πόλις → cidade/pólis; ἀρετή → virtude/excelência; "
    "σωφροσύνη → temperança/moderação; δικαιοσύνη → justiça; ἐπιστήμη → conhecimento/ciência; δόξα → opinião; "
    "ἔλεγχος → refutação; ἀνάμνησις → reminiscência; ὅσιον → piedoso/piedade; ἀνόσιον → ímpio/impiedade.\n"
    "- ZERO GREGO NO PT-BR: nunca deixe palavras em alfabeto grego no texto traduzido (translitere ou traduza)."
)


def translate_batch(
    api_key: str,
    model: str,
    title: str,
    section_title: str,
    paragraphs: list[str],
    glossary_notes: str,
    source_lang: str = "de",
    delay_sec: float = 1.0,
    plato_editorial: bool = False,
) -> list[str]:
    if not paragraphs:
        return []
    if _DAILY_ABORT.is_set():
        raise DailyQuotaExceeded("Cota diária já atingida nesta execução.")

    lang_label = (
        "grego antigo politônico (edição crítica / Perseus Digital Library)"
        if source_lang == "grc"
        else "latim clássico/moderno (texto original em domínio público)"
        if source_lang == "la"
        else "alemão (texto original em domínio público)"
        if source_lang == "de"
        else "francês (texto original em domínio público)"
        if source_lang == "fr"
        else "italiano (texto original em domínio público)"
        if source_lang == "it"
        else "dinamarquês (texto original em domínio público)"
        if source_lang == "da"
        else "inglês (texto original em domínio público)"
    )

    plato_block = f"\n\n{PLATO_EDITORIAL_GUIDE}" if plato_editorial else ""

    if len(paragraphs) == 1:
        single_prompt = (
            f'Traduza fiel e integralmente o parágrafo abaixo da obra "{title}" ({section_title}) '
            f"do {lang_label} para o português do Brasil (PT-BR). "
            f"Preserve marcadores estruturais como '[NNN]', '[1094a]', '[17c]', 'PROPOSITIO XV —', "
            f"'DEMONSTRATIO —', 'SCHOLIUM —', '[Adnot. 1]' nas posições correspondentes. "
            f"Retorne APENAS a tradução em texto simples, sem aspas extras nem comentários.{plato_block}\n\n"
            f"{paragraphs[0]}"
        )
        try:
            translated_one = call_gemini_rest(
                api_key, model, single_prompt, temperature=0.2, json_mode=False, delay_sec=delay_sec
            ).strip()
            return [translated_one]
        except RecitationFiltered:
            rephrase_prompt = (
                f'Faça uma tradução nova, original e em português brasileiro contemporâneo (com redação própria e fiel ao sentido, '
                f'evitando reproduzir literalmente traduções antigas já publicadas) deste trecho em domínio público '
                f'da obra "{title}" ({section_title}), escrito em {lang_label}. '
                f"Retorne APENAS a tradução em texto simples, sem comentários.{plato_block}\n\n"
                f"{paragraphs[0]}"
            )
            translated_one = call_gemini_rest(
                api_key, model, rephrase_prompt, temperature=0.65, json_mode=False, delay_sec=delay_sec
            ).strip()
            return [translated_one]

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
        f"2. Preserve o estilo e o rigor filosófico do autor, removendo apenas marcas tipográficas arcaicas tipo `_palavra_`.\n"
        f"3. Preserve referências e marcadores estruturais EXATAMENTE como aparecem no original (ex.: '[NNN]', '[210e]', '[1094a]', '[Adnot. 1]', 'PROPOSITIO XV —', 'DEMONSTRATIO —', 'SCHOLIUM —', 'COROLLARIUM —', 'EXPLICATIO —' ou numerações curtas de seção '1.', '2.', '§1') — jamais invente ou troque o número do marcador.\n"
        f"4. Mantenha consistência com o glossário:\n{glossary_notes}\n"
        f'5. Retorne EXATAMENTE um JSON {{"paragraphs": ["...", ...]}} com exatamente {len(paragraphs)} strings na mesma ordem, sem texto extra.{plato_block}\n\n'
        f"Entrada (JSON):\n{items_json}"
    )

    for attempt in range(1, 3):
        try:
            raw = call_gemini_rest(
                api_key,
                model,
                prompt,
                temperature=0.15 if attempt == 2 else 0.2,
                json_mode=True,
                delay_sec=delay_sec,
            )
            translated = parse_json_paragraphs(raw)
            if len(translated) == len(paragraphs) and all(
                (t != "" or s.strip() == "") for t, s in zip(translated, paragraphs)
            ):
                return translated
            if attempt == 2:
                raise ValueError(
                    f"Contagem divergente: recebido {len(translated)}, esperado {len(paragraphs)}."
                )
        except DailyQuotaExceeded:
            raise
        except RecitationFiltered:
            print(f"    ↪ RECITATION em lote de {len(paragraphs)}p ({section_title}), dividindo…", flush=True)
            mid = len(paragraphs) // 2
            left = translate_batch(
                api_key, model, title, section_title, paragraphs[:mid], glossary_notes, source_lang, delay_sec, plato_editorial
            )
            right = translate_batch(
                api_key, model, title, section_title, paragraphs[mid:], glossary_notes, source_lang, delay_sec, plato_editorial
            )
            return left + right
        except Exception as exc:
            if attempt == 2:
                if len(paragraphs) <= 1:
                    raise RuntimeError(f"Falha em parágrafo único ({section_title}): {exc}") from exc
                mid = len(paragraphs) // 2
                left = translate_batch(
                    api_key, model, title, section_title, paragraphs[:mid], glossary_notes, source_lang, delay_sec, plato_editorial
                )
                right = translate_batch(
                    api_key, model, title, section_title, paragraphs[mid:], glossary_notes, source_lang, delay_sec, plato_editorial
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
    max_batch_words: int,
    delay_sec: float,
    initial_paras: list[str] | None = None,
    on_batch_done=None,
    plato_editorial: bool = False,
) -> tuple[str, list[str]]:
    paras = sec["paragraphs"]
    out: list[str] = list(initial_paras or [])
    start_idx = len(out)
    if start_idx >= len(paras):
        return sec["id"], out[: len(paras)]
    remaining = paras[start_idx:]
    for batch in chunk_paragraphs(remaining, max_paras=batch_size, max_words=max_batch_words):
        translated = translate_batch(
            api_key=api_key,
            model=model,
            title=title,
            section_title=sec["title"],
            paragraphs=batch,
            glossary_notes=glossary_notes,
            source_lang=source_lang,
            delay_sec=delay_sec,
            plato_editorial=plato_editorial,
        )
        out.extend(translated)
        if on_batch_done is not None:
            on_batch_done(sec["id"], list(out))
    return sec["id"], out


def build_result_doc(
    source: dict,
    model: str,
    translated_map: dict[str, list[str]],
    in_progress: dict[str, list[str]] | None = None,
) -> dict:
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
    doc = {
        "slug": source["slug"],
        "titlePt": source["titlePt"],
        "language": "pt-BR",
        "method": "IA Generativa (Google Gemini)",
        "model": model,
        "sourceTranslator": source["translator"],
        "sourceUrl": source.get("sourceUrl") or source.get("gutenbergUrl", ""),
        "updatedAt": time.strftime("%Y-%m-%d"),
        "sectionCount": len(ordered_sections),
        "paragraphCount": sum(len(s["paragraphs"]) for s in ordered_sections),
        "sections": ordered_sections,
    }
    if in_progress:
        doc["inProgress"] = in_progress
    return doc


def save_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def load_existing_sections(path: Path, valid_lens: dict[str, int]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    if not path.exists():
        return found
    try:
        prev = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return found
    for sec in prev.get("sections", []):
        sid = sec.get("id")
        paras = sec.get("paragraphs")
        if sid in valid_lens and isinstance(paras, list) and len(paras) == valid_lens[sid]:
            if all(isinstance(p, str) for p in paras):
                found[sid] = paras
    return found


def load_in_progress(path: Path, valid_lens: dict[str, int]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    if not path.exists():
        return found
    try:
        prev = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return found
    raw = prev.get("inProgress")
    if not isinstance(raw, dict):
        return found
    for sid, paras in raw.items():
        if sid in valid_lens and isinstance(paras, list) and 0 < len(paras) < valid_lens[sid]:
            if all(isinstance(p, str) for p in paras):
                found[sid] = paras
    return found


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Traduz uma obra integral de data/sources/ para PT-BR com Gemini."
    )
    parser.add_argument("slug", help="Ex.: a-republica, etica-spinoza")
    parser.add_argument("--model", default="gemini-3.1-flash-lite-preview", help="Modelo Gemini.")
    parser.add_argument("--max-sections", type=int, default=0, help="Limite opcional (0 = todas).")
    parser.add_argument("--batch-size", type=int, default=35, help="Máximo de parágrafos por requisição.")
    parser.add_argument("--max-batch-words", type=int, default=2200, help="Máximo de palavras por requisição.")
    parser.add_argument("--workers", type=int, default=3, help="Seções em paralelo.")
    parser.add_argument("--delay", type=float, default=1.0, help="Intervalo mínimo (s) entre requisições.")
    parser.add_argument("--plato-editorial", action="store_true", help="Ativa guia editorial de Platão (você + terminologia fixa).")
    parser.add_argument("--source-file", default="", help="Caminho opcional da fonte JSON (staging).")
    parser.add_argument("--output-file", default="", help="Caminho opcional da saída JSON (staging).")
    parser.add_argument("--partial-file", default="", help="Caminho opcional do checkpoint parcial.")
    parser.add_argument("--skip-catalog", action="store_true", help="Não atualiza data/catalog.json ao concluir.")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Erro: defina a variável de ambiente GEMINI_API_KEY.", file=sys.stderr)
        sys.exit(1)

    source_path = Path(args.source_file) if args.source_file else (SOURCES_DIR / f"{args.slug}.json")
    if not source_path.exists():
        print(f"Erro: fonte não encontrada em {source_path}", file=sys.stderr)
        sys.exit(1)

    source = json.loads(source_path.read_text(encoding="utf-8"))
    plato_editorial = bool(args.plato_editorial or (source.get("language") == "grc" and args.slug in PLATO_SLUGS))
    glossary_notes = load_glossary_prompt()
    TRANSLATIONS_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    out_path = Path(args.output_file) if args.output_file else (TRANSLATIONS_DIR / f"{args.slug}.json")
    partial_path = Path(args.partial_file) if args.partial_file else (CACHE_DIR / f"{args.slug}-partial.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    partial_path.parent.mkdir(parents=True, exist_ok=True)

    valid_lens = {s["id"]: len(s["paragraphs"]) for s in source["sections"]}
    translated_map = load_existing_sections(out_path, valid_lens)
    for sid, paras in load_existing_sections(partial_path, valid_lens).items():
        if sid not in translated_map:
            translated_map[sid] = paras
    in_progress_map: dict[str, list[str]] = {
        sid: paras
        for sid, paras in load_in_progress(partial_path, valid_lens).items()
        if sid not in translated_map
    }

    def save_batch_progress(sid: str, paras_so_far: list[str]) -> None:
        with _SAVE_LOCK:
            if sid in translated_map:
                return
            in_progress_map[sid] = paras_so_far
            save_json_atomic(
                partial_path,
                build_result_doc(source, args.model, translated_map, in_progress_map),
            )

    targets = source["sections"]
    if args.max_sections > 0:
        targets = targets[: args.max_sections]

    pending = [s for s in targets if s["id"] not in translated_map]
    est_reqs = sum(
        len(
            chunk_paragraphs(
                s["paragraphs"][len(in_progress_map.get(s["id"], [])) :],
                max_paras=args.batch_size,
                max_words=args.max_batch_words,
            )
        )
        for s in pending
    )
    resume_note = f" | {len(in_progress_map)} em andamento" if in_progress_map else ""
    print(
        f"→ {args.slug}: {len(targets)} seções alvo | "
        f"{len(translated_map)} já prontas{resume_note} | {len(pending)} pendentes (~{est_reqs} reqs) "
        f"(model={args.model}, batch={args.batch_size}/{args.max_batch_words}w, workers={args.workers}, delay={args.delay}s)",
        flush=True,
    )

    daily_hit: DailyQuotaExceeded | None = None
    if pending:
        done_count = len([s for s in targets if s["id"] in translated_map])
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
                    args.max_batch_words,
                    args.delay,
                    in_progress_map.get(sec["id"]),
                    save_batch_progress,
                    plato_editorial,
                ): sec
                for sec in pending
            }
            for fut in concurrent.futures.as_completed(futs):
                sec = futs[fut]
                try:
                    sid, pt_paras = fut.result()
                except DailyQuotaExceeded as exc:
                    daily_hit = exc
                    continue
                with _SAVE_LOCK:
                    translated_map[sid] = pt_paras
                    in_progress_map.pop(sid, None)
                    done_count += 1
                    save_json_atomic(
                        partial_path,
                        build_result_doc(source, args.model, translated_map, in_progress_map),
                    )
                    elapsed = time.time() - t0
                    print(
                        f"  [{done_count:3d}/{len(targets)}] ✓ {sec['title']} "
                        f"({len(pt_paras)} parágrafos) [{elapsed:.1f}s]",
                        flush=True,
                    )

    if daily_hit is not None:
        done_now = len([s for s in source["sections"] if s["id"] in translated_map])
        partial_p_cnt = sum(len(v) for v in in_progress_map.values())
        extra = f" (+{partial_p_cnt}p parciais em lote)" if partial_p_cnt else ""
        print(
            f"⏸ Cota diária atingida em {args.slug}: {done_now}/{len(source['sections'])} seções{extra} "
            f"salvas com segurança em {partial_path.relative_to(ROOT)}.\n  Detalhe: {daily_hit}",
            flush=True,
        )
        sys.exit(DAILY_QUOTA_EXIT_CODE)

    # Auditoria final de integridade antes de promover para data/translations/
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
    if len(targets) == len(source["sections"]):
        save_json_atomic(out_path, build_result_doc(source, args.model, translated_map))
        if partial_path.exists():
            partial_path.unlink()
        if not args.skip_catalog:
            mark_catalog_translated(args.slug)
    else:
        save_json_atomic(partial_path, build_result_doc(source, args.model, translated_map))

    print(
        f"✓ Auditoria OK: {len(targets)}/{len(targets)} seções, "
        f"{sum(len(translated_map[s['id']]) for s in targets)} parágrafos, "
        f"proporção PT/Orig = {ratio:.2f}",
        flush=True,
    )


if __name__ == "__main__":
    main()

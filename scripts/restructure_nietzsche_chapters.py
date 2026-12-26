#!/usr/bin/env python3
"""Reestrutura os 4 livros de Nietzsche com títulos genéricos ("Seção 1..N") em
capítulos reais em alemão/português a partir dos textos integrais do Gutenberg
já em .cache/nietzsche/, verificando preservação de parágrafos e palavras.

Não toca em assim-falou-zaratustra (81 capítulos já traduzidos!) nem em genealogia-da-moral.
Uso:
    python3 -B scripts/restructure_nietzsche_chapters.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_nietzsche import extract_gutenberg_body  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "nietzsche"
OUT_DIR = ROOT / "data" / "sources"


def split_by_markers(
    paras: list[str],
    markers: list[tuple[str, str, str, callable]],
) -> list[dict]:
    found: list[tuple[int, str, str, str]] = []
    search_from = 0
    for sid, title, subtitle, pred in markers:
        idx = next((i for i in range(search_from, len(paras)) if pred(i, paras[i])), None)
        if idx is None:
            raise ValueError(f"Marcador não encontrado para '{sid}' ({title}) a partir de idx={search_from}")
        found.append((idx, sid, title, subtitle))
        search_from = idx + 1

    sections: list[dict] = []
    for k, (start_i, sid, title, subtitle) in enumerate(found):
        end_i = found[k + 1][0] if k + 1 < len(found) else len(paras)
        chunk = [p.strip() for p in paras[start_i:end_i] if p.strip()]
        # Junta marcadores curtos de número ("1.", "2.", ...) com o parágrafo seguinte quando útil
        merged: list[str] = []
        i = 0
        while i < len(chunk):
            if re.fullmatch(r"\d+\.", chunk[i]) and i + 1 < len(chunk) and not re.fullmatch(r"\d+\.", chunk[i + 1]):
                merged.append(f"§{chunk[i][:-1]} — {chunk[i + 1]}")
                i += 2
            else:
                merged.append(chunk[i])
                i += 1
        sections.append(
            {
                "id": sid,
                "title": title,
                "subtitle": subtitle,
                "paragraphs": merged,
            }
        )
    return sections


def write_source(slug: str, new_sections: list[dict], orig_paras_count: int) -> None:
    path = OUT_DIR / f"{slug}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    old_wc = data.get("wordCount", 0)
    new_wc = sum(len(p.split()) for s in new_sections for p in s["paragraphs"])
    total_p = sum(len(s["paragraphs"]) for s in new_sections)

    # Garante que não perdemos conteúdo substancial (apenas cabeçalho inicial Gutenberg ou junção de "§N —")
    if new_wc < old_wc * 0.96:
        raise RuntimeError(f"[{slug}] Perda de palavras detectada: {old_wc} -> {new_wc}")

    data["sections"] = new_sections
    data["sectionCount"] = len(new_sections)
    data["wordCount"] = new_wc
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:28} | {len(new_sections):2} capítulos reais | {total_p:4}p | {old_wc} -> {new_wc} palavras (raw {orig_paras_count}p)")


def parse_nt() -> None:
    raw = (CACHE_DIR / "pg7206.txt").read_text(encoding="utf-8-sig", errors="replace")
    paras = extract_gutenberg_body(raw)
    markers = [
        ("versuch-einer-selbstkritik", "Versuch einer Selbstkritik (1886)", "Tentativa de autocrítica", lambda i, p: p == "Versuch einer Selbstkritik."),
        ("vorwort-wagner", "Vorwort an Richard Wagner", "Prefácio a Richard Wagner", lambda i, p: p == "Vorwort an Richard Wagner."),
        ("secoes-1-5", "§§1–5 · O Apolíneo e o Dionisíaco", "Origens da tragédia e metafísica de artista", lambda i, p: i > 26 and p == "1."),
        ("secoes-6-10", "§§6–10 · O Coro Trágico e o Mito", "Arquíloco, sátiro dionisíaco e Édipo/Prometeu", lambda i, p: i > 40 and p == "6."),
        ("secoes-11-15", "§§11–15 · Eurípides e o Socratismo Estético", "A morte da tragédia e o homem teórico", lambda i, p: i > 90 and p == "11."),
        ("secoes-16-20", "§§16–20 · Música, Mito e Renascimento Trágico", "O espírito da música e a crítica ao otimismo", lambda i, p: i > 130 and p == "16."),
        ("secoes-21-25", "§§21–25 · Tristão, Ilusão Trágica e Encerramento", "Obra de arte total e justificação estética do mundo", lambda i, p: i > 170 and p == "21."),
    ]
    write_source("o-nascimento-da-tragedia", split_by_markers(paras, markers), len(paras))


def parse_hdh() -> None:
    raw = (CACHE_DIR / "pg7207.txt").read_text(encoding="utf-8-sig", errors="replace")
    paras = extract_gutenberg_body(raw)
    markers = [
        ("vorrede", "Vorrede (Prólogo)", "Aos espíritos livres (1886)", lambda i, p: p == "An Stelle einer Vorrede."),
        ("cap-1-ersten-und-letzten-dingen", "1. Hauptstück · Von den ersten und letzten Dingen", "Das primeiras e últimas coisas (§§1–34)", lambda i, p: p == "Erstes Hauptstück."),
        ("cap-2-moralischen-empfindungen", "2. Hauptstück · Zur Geschichte der moralischen Empfindungen", "História dos sentimentos morais (§§35–107)", lambda i, p: p == "Zweites Hauptstück."),
        ("cap-3-religiose-leben", "3. Hauptstück · Das religiöse Leben", "A vida religiosa (§§108–144)", lambda i, p: p == "Drittes Hauptstück."),
        ("cap-4-kunstler-schriftsteller", "4. Hauptstück · Aus der Seele der Künstler und Schriftsteller", "Da alma dos artistas e escritores (§§145–223)", lambda i, p: p == "Viertes Hauptstück."),
        ("cap-5-hohere-niedere-cultur", "5. Hauptstück · Anzeichen höherer und niederer Cultur", "Sinais de cultura superior e inferior (§§224–291)", lambda i, p: p == "Fünftes Hauptstück."),
        ("cap-6-mensch-im-verkehr", "6. Hauptstück · Der Mensch im Verkehr", "O ser humano em sociedade (§§292–376)", lambda i, p: p == "Sechstes Hauptstück."),
        ("cap-7-weib-und-kind", "7. Hauptstück · Weib und Kind", "Mulher e criança (§§377–437)", lambda i, p: p == "Siebentes Hauptstück."),
        ("cap-8-staat", "8. Hauptstück · Ein Blick auf den Staat", "Um olhar sobre o Estado (§§438–482)", lambda i, p: p == "Achtes Hauptstück."),
        ("cap-9-mensch-mit-sich-allein", "9. Hauptstück · Der Mensch mit sich allein", "O ser humano a sós consigo mesmo (§§483–638)", lambda i, p: p == "Neuntes Hauptstück."),
    ]
    write_source("humano-demasiado-humano", split_by_markers(paras, markers), len(paras))


def parse_abm() -> None:
    raw = (CACHE_DIR / "pg7204.txt").read_text(encoding="utf-8-sig", errors="replace")
    paras = extract_gutenberg_body(raw)
    markers = [
        ("vorrede", "Vorrede (Prólogo)", "Supondo que a verdade seja uma mulher...", lambda i, p: i > 3 and p == "Vorrede."),
        ("cap-1-vorurtheilen", "1. Hauptstück · Von den Vorurtheilen der Philosophen", "Dos preconceitos dos filósofos (§§1–23)", lambda i, p: p == "Erstes Hauptstück:"),
        ("cap-2-freie-geist", "2. Hauptstück · Der freie Geist", "O espírito livre (§§24–44)", lambda i, p: p == "Zweites Hauptstück:"),
        ("cap-3-religiose-wesen", "3. Hauptstück · Das religiöse Wesen", "A natureza religiosa (§§45–62)", lambda i, p: p == "Drittes Hauptstück:"),
        ("cap-4-spruche", "4. Hauptstück · Sprüche und Zwischenspiele", "Máximas e interlúdios (§§63–185)", lambda i, p: p == "Viertes Hauptstück:"),
        ("cap-5-naturgeschichte-moral", "5. Hauptstück · Zur Naturgeschichte der Moral", "Para a história natural da moral (§§186–203)", lambda i, p: p == "Fünftes Hauptstück:"),
        ("cap-6-wir-gelehrten", "6. Hauptstück · Wir Gelehrten", "Nós, eruditos (§§204–213)", lambda i, p: p == "Sechstes Hauptstück:"),
        ("cap-7-unsere-tugenden", "7. Hauptstück · Unsere Tugenden", "Nossas virtudes (§§214–239)", lambda i, p: p == "Siebentes Hauptstück:"),
        ("cap-8-volker-vaterlander", "8. Hauptstück · Völker und Vaterländer", "Povos e pátrias (§§240–256)", lambda i, p: p == "Achtes Hauptstück:"),
        ("cap-9-was-ist-vornehm", "9. Hauptstück · Was ist vornehm?", "O que é nobre? (§§257–296)", lambda i, p: p == "Neuntes Hauptstück:"),
        ("aus-hohen-bergen", "Aus hohen Bergen · Nachgesang", "Dos altos montes (canto final)", lambda i, p: p == "Aus hohen Bergen."),
    ]
    # Note: Vorrede em ABM pode estar sem ponto ou logo antes de "Erstes Hauptstück:"
    try:
        secs = split_by_markers(paras, markers)
    except ValueError:
        markers[0] = ("vorrede", "Vorrede (Prólogo)", "Supondo que a verdade seja uma mulher...", lambda i, p: i > 3 and p.startswith("Vorrede"))
        secs = split_by_markers(paras, markers)
    write_source("alem-do-bem-e-do-mal", secs, len(paras))


def parse_eh() -> None:
    raw = (CACHE_DIR / "pg7202.txt").read_text(encoding="utf-8-sig", errors="replace")
    paras = extract_gutenberg_body(raw)
    markers = [
        ("vorwort", "Vorwort (Prólogo)", "Antes de começar uma grande tarefa", lambda i, p: p == "Vorwort"),
        ("warum-ich-so-weise-bin", "Warum ich so weise bin", "Por que sou tão sábio (§§1–8)", lambda i, p: p == "Warum ich so weise bin."),
        ("warum-ich-so-klug-bin", "Warum ich so klug bin", "Por que sou tão inteligente (§§1–10)", lambda i, p: p == "Warum ich so klug bin."),
        ("warum-ich-so-gute-bucher-schreibe", "Warum ich so gute Bücher schreibe", "Por que escrevo livros tão bons (início e primeiras obras)", lambda i, p: p == "Warum ich so gute Bücher schreibe."),
        ("also-sprach-zarathustra-eh", "Also sprach Zarathustra (sobre Zaratustra)", "Inspiração, eterno retorno e o grande estilo (§§1–8)", lambda i, p: i > 130 and p == "Also sprach Zarathustra."),
        ("ultimas-obras-eh", "Jenseits, Genealogie, Götzen-Dämmerung, Fall Wagner", "As obras finais de transvaloração", lambda i, p: i > 200 and p == "Jenseits von Gut und Böse."),
        ("warum-ich-ein-schicksal-bin", "Warum ich ein Schicksal bin", "Por que sou um destino (§§1–9)", lambda i, p: p == "Warum ich ein Schicksal bin."),
    ]
    write_source("ecce-homo", split_by_markers(paras, markers), len(paras))


def main() -> None:
    parse_nt()
    parse_hdh()
    parse_abm()
    parse_eh()
    print("✓ Todas as 4 obras de Nietzsche reestruturadas por capítulos reais.")


if __name__ == "__main__":
    main()

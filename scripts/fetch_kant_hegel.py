#!/usr/bin/env python3
"""Baixa (ou lê do cache .cache/kant-hegel/) e estrutura as 5 obras alemãs de
Immanuel Kant e G. W. F. Hegel em data/sources/<slug>.json:

Kant:
- o-que-e-esclarecimento (Beantwortung der Frage: Was ist Aufklärung?, 1784 · PG #30821)
- a-paz-perpetua (Zum ewigen Frieden, 1795 · PG #46873)
- critica-da-razao-pratica (Kritik der praktischen Vernunft, 1788 · PG #49543, Akad.-Ausg. Bd. V)
- critica-da-razao-pura (Kritik der reinen Vernunft, 2. Aufl. 1787 — Edição B · PG #6343)

Hegel:
- fenomenologia-do-espirito (Phänomenologie des Geistes, 1807 · PG #6698)

Uso:
    python3 -B scripts/fetch_kant_hegel.py
"""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / ".cache" / "kant-hegel"
OUT_DIR = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (educational philosophy wiki)"


def load_pg(filename: str, pg_id: int) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / filename
    if not path.exists() or path.stat().st_size < 1000:
        url = f"https://www.gutenberg.org/cache/epub/{pg_id}/pg{pg_id}.txt"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        path.write_bytes(urllib.request.urlopen(req, timeout=45).read())
    raw = path.read_text(encoding="utf-8", errors="replace")
    m1 = re.search(r"\*\*\* START OF (?:THE )?PROJECT GUTENBERG EBOOK .*?\*\*\*", raw, re.I)
    m2 = re.search(r"\*\*\* END OF (?:THE )?PROJECT GUTENBERG EBOOK .*?\*\*\*", raw, re.I)
    body = raw[m1.end() if m1 else 0 : m2.start() if m2 else len(raw)]
    return body.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")


def clean_inline(text: str, pg49543: bool = False) -> str:
    # Remove HTML tags if any exist
    text = re.sub(r"</?(?:i|b|em|strong|sup|sub|p|br|span|div|a|h[1-6])\b[^>]*>", "", text, flags=re.I)
    # Remove PG Akademie-Ausgabe markers (pg49543)
    if pg49543:
        text = re.sub(r"\|\d+(?:\.\d+)?\|", "", text)
        text = re.sub(r"#\d+#", "", text)
        text = re.sub(r"\+([^+\n]{1,120})\+", r"\1", text)
    # Remove emphasis markers =word= and _word_
    text = re.sub(r"=([^=\n]+?)=", r"\1", text)
    text = re.sub(r"(?<!\w)_([^_\n]+?)_(?!\w)", r"\1", text)
    text = text.replace("\ufffd", "")
    # Join broken whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_long_paragraph(para: str, max_chars: int = 2100) -> list[str]:
    if len(para) <= max_chars:
        return [para]
    # Split cleanly at sentence boundaries
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ„»(§])", para)
    chunks: list[str] = []
    buf = ""
    for sent in sentences:
        if not buf:
            buf = sent
        elif len(buf) + 1 + len(sent) <= max_chars:
            buf += " " + sent
        else:
            chunks.append(buf.strip())
            buf = sent
    if buf.strip():
        chunks.append(buf.strip())
    # Hard fallback if a single massive sentence exceeds max_chars * 1.4
    final: list[str] = []
    for ch in chunks:
        if len(ch) <= int(max_chars * 1.4):
            final.append(ch)
        else:
            parts = re.split(r"(?<=[;:])\s+", ch)
            sub = ""
            for pt in parts:
                if not sub:
                    sub = pt
                elif len(sub) + 1 + len(pt) <= max_chars:
                    sub += " " + pt
                else:
                    final.append(sub.strip())
                    sub = pt
            if sub.strip():
                final.append(sub.strip())
    return final


def lines_to_paragraphs(lines: list[str], pg49543: bool = False, drop_leading_re: str | None = None) -> list[str]:
    blocks: list[list[str]] = []
    cur: list[str] = []
    for raw in lines:
        s = raw.strip()
        if not s:
            if cur:
                blocks.append(cur)
                cur = []
            continue
        # Skip standalone horizontal rules or illustration markers
        if re.fullmatch(r"[-_=*·\s]{3,}", s):
            continue
        if re.fullmatch(r"\[(?:Illustration|Seite|Abb\.|Anm\.).*?\]", s, re.I):
            continue
        cur.append(s)
    if cur:
        blocks.append(cur)

    paras: list[str] = []
    for blk in blocks:
        # Join lines, de-hyphenating soft line breaks only where unambiguous
        joined = " ".join(blk)
        joined = clean_inline(joined, pg49543=pg49543)
        if not joined or len(joined) < 4:
            continue
        # Filter tiny standalone page numbers
        if re.fullmatch(r"\d{1,4}\.?", joined):
            continue
        # Split oversized paragraphs
        paras.extend(split_long_paragraph(joined))

    if drop_leading_re and paras:
        while paras and re.match(drop_leading_re, paras[0], re.I):
            paras.pop(0)
    return paras


def slice_sections(
    all_lines: list[str],
    specs: list[tuple[str, str, str, int, int]],
    pg49543: bool = False,
) -> list[dict]:
    sections: list[dict] = []
    for sid, title, subtitle, start, end in specs:
        chunk = all_lines[start:end]
        paras = lines_to_paragraphs(chunk, pg49543=pg49543)
        # Drop any leading paragraph duplicating title or subtitle
        norm_t = re.sub(r"[\s.:]+$", "", title).lower()
        norm_s = re.sub(r"[\s.:]+$", "", subtitle).lower()
        while paras and re.sub(r"[\s.:]+$", "", paras[0]).lower() in {norm_t, norm_s, "vorrede", "vorrede zur zweiten auflage", "einleitung"}:
            paras.pop(0)
        assert paras, f"Seção vazia: {sid} ({start}..{end})"
        assert title.lower() != subtitle.lower(), f"Subtítulo igual ao título: {sid}"
        sections.append({
            "id": sid,
            "title": title,
            "subtitle": subtitle,
            "paragraphs": paras,
        })
    return sections


def write_source(slug: str, title_pt: str, title_orig: str, pg_id: int, translator: str, sections: list[dict]) -> None:
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": "de",
        "translator": translator,
        "license": f"Domínio Público · Project Gutenberg #{pg_id}",
        "sourceUrl": f"https://www.gutenberg.org/ebooks/{pg_id}",
        "gutenbergId": pg_id,
        "gutenbergUrl": f"https://www.gutenberg.org/ebooks/{pg_id}",
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{slug}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:28s} | {len(sections):2d} seções | {sum(len(s['paragraphs']) for s in sections):4d} parágrafos | {wc:7,d} palavras")


def build_aufklarung() -> None:
    lines = load_pg("pg30821.txt", 30821).splitlines()
    specs = [
        ("sapere-aude", "Menoridade e Coragem de Pensar (Sapere aude!)", "Selbstverschuldete Unmündigkeit und ihre Ursachen", 31, 93),
        ("uso-publico-privado", "Liberdade: Uso Público e Uso Privado da Razão", "Öffentlicher und Privatgebrauch der Vernunft", 93, 229),
        ("epoca-de-esclarecimento", "Época de Esclarecimento e Dever do Soberano", "Zeitalter der Aufklärung — Königsberg, 1784", 229, 300),
    ]
    sections = slice_sections(lines, specs)
    write_source(
        "o-que-e-esclarecimento",
        "O Que é Esclarecimento?",
        "Beantwortung der Frage: Was ist Aufklärung? (1784)",
        30821,
        "Immanuel Kant (original em alemão · ed. Cassirer)",
        sections,
    )


def build_paz_perpetua() -> None:
    lines = load_pg("pg46873.txt", 46873).splitlines()
    # Clean end before Verbesserungen / errata list
    specs = [
        ("prologo", "Prólogo — Ao Cemitério da Paz Perpétua", "Zum ewigen Frieden · Vorbemerkung", 36, 57),
        ("artigos-preliminares", "Primeira Seção — Os Seis Artigos Preliminares", "Erster Abschnitt: Präliminarartikel", 57, 308),
        ("artigo-definitivo-1", "Segunda Seção — 1º Artigo Definitivo (República)", "Zweiter Abschnitt: Erster Definitivartikel", 308, 563),
        ("artigo-definitivo-2", "2º Artigo Definitivo — Federação de Estados Livres", "Zweiter Definitivartikel: Föderalismus freier Staaten", 563, 733),
        ("artigo-definitivo-3", "3º Artigo Definitivo — Direito Cosmopolita e Hospitalidade", "Dritter Definitivartikel: Weltbürgerrecht", 733, 871),
        ("suplementos", "Suplementos — Garantia da Paz e Artigo Secreto", "Erster und zweiter Zusatz: Garantie der Natur", 871, 1224),
        ("apendice-1", "Apêndice I — Desacordo entre Moral e Política", "Anhang I: Mißhelligkeit zwischen Moral und Politik", 1226, 1693),
        ("apendice-2", "Apêndice II — Acordo entre Política e Moral (Publicidade)", "Anhang II: Transzendentales Prinzip der Publizität", 1693, 1945),
    ]
    sections = slice_sections(lines, specs)
    write_source(
        "a-paz-perpetua",
        "À Paz Perpétua",
        "Zum ewigen Frieden: Ein philosophischer Entwurf (1795)",
        46873,
        "Immanuel Kant (original em alemão)",
        sections,
    )


def build_kpv() -> None:
    lines = load_pg("pg49543.txt", 49543).splitlines()
    specs = [
        ("vorrede", "Prefácio — Razão Prática e Liberdade", "Vorrede (1788)", 153, 644),
        ("einleitung", "Introdução — A Ideia de uma Crítica Prática", "Einleitung", 644, 724),
        ("analitica-principios", "Analítica (Cap. I) — Dos Princípios e do Imperativo Categórico", "Erstes Buch · Erstes Hauptstück: Grundsätze", 740, 2467),
        ("analitica-objeto", "Analítica (Cap. II) — Do Conceito do Objeto (Bem e Mal)", "Erstes Buch · Zweites Hauptstück: Begriff eines Gegenstands", 2467, 3064),
        ("analitica-moveis", "Analítica (Cap. III) — Dos Móbeis da Razão Prática Pura", "Erstes Buch · Drittes Hauptstück: Triebfedern (Achtung)", 3064, 4499),
        ("dialetica-sumo-bem", "Dialética (Cap. I) — Do Sumo Bem e sua Antinomia", "Zweites Buch · Erstes Hauptstück: Dialektik überhaupt", 4504, 4629),
        ("dialetica-postulados", "Dialética (Cap. II) — Imortalidade, Liberdade e Deus", "Zweites Buch · Zweites Hauptstück: Postulate", 4629, 6221),
        ("metodo", "Doutrina do Método da Razão Prática Pura", "Zweiter Teil: Methodenlehre", 6223, 6660),
        ("conclusao", "Conclusão — O Céu Estrelado e a Lei Moral", "Beschluß", 6660, 6746),
    ]
    sections = slice_sections(lines, specs, pg49543=True)
    write_source(
        "critica-da-razao-pratica",
        "Crítica da Razão Prática",
        "Kritik der praktischen Vernunft (1788 · Akad.-Ausg. Bd. V)",
        49543,
        "Immanuel Kant (original em alemão · Akademie-Ausgabe Bd. V)",
        sections,
    )


def build_krv() -> None:
    lines = load_pg("pg6343.txt", 6343).splitlines()
    specs = [
        ("vorrede-b", "Prefácio à 2ª Edição (1787) — A Revolução Copernicana", "Vorrede zur zweiten Auflage (B)", 312, 1108),
        ("einleitung", "Introdução — Juízos Sintéticos a Priori", "Einleitung (I–VII)", 1108, 1797),
        ("estetica-espaco", "Estética Transcendental — O Espaço", "Erster Teil · Erster Abschnitt: Vom Raume", 1797, 2101),
        ("estetica-tempo", "Estética Transcendental — O Tempo e Conclusões", "Erster Teil · Zweiter Abschnitt: Von der Zeit", 2101, 2724),
        ("logica-introducao", "Lógica Transcendental — Introdução", "Zweiter Teil: Idee einer transzendentalen Logik", 2724, 3100),
        ("analitica-guia", "Analítica dos Conceitos (Cap. I) — As Doze Categorias", "Erstes Buch · Erstes Hauptstück: Leitfaden", 3100, 3705),
        ("deducao-transcendental", "Analítica dos Conceitos (Cap. II) — Dedução Transcendental", "Erstes Buch · Zweites Hauptstück: Transzendentale Deduktion", 3705, 4952),
        ("esquematismo", "Analítica dos Princípios (Cap. I) — O Esquematismo", "Zweites Buch · Erstes Hauptstück: Schematismus", 4952, 5361),
        ("principios-entendimento", "Analítica dos Princípios (Cap. II) — Sistema dos Princípios", "Zweites Buch · Zweites Hauptstück: Grundsätze", 5361, 7845),
        ("fenomeno-numeno", "Fenômenos e Númenos (Cap. III)", "Zweites Buch · Drittes Hauptstück: Phaenomena und Noumena", 7845, 8330),
        ("anfibolia", "Apêndice — Anfibolia dos Conceitos de Reflexão", "Anhang: Amphibolie der Reflexionsbegriffe", 8330, 9087),
        ("dialetica-ideias", "Dialética Transcendental — Ilusão e Ideias da Razão", "Zweite Abteilung: Einleitung und Erstes Buch", 9087, 10155),
        ("paralogismos", "Paralogismos da Razão Pura (A Alma)", "Zweites Buch · Erstes Hauptstück: Paralogismen", 10155, 10991),
        ("antinomias", "Antinomias da Razão Pura (O Mundo)", "Zweites Buch · Zweites Hauptstück: Antinomie", 10991, 14735),
        ("ideal-razao-pura", "Ideal da Razão Pura — Crítica às Provas de Deus", "Zweites Buch · Drittes Hauptstück: Das Ideal", 14735, 16505),
        ("apendice-dialetica", "Apêndice à Dialética — Uso Regulativo das Ideias", "Anhang zur transzendentalen Dialektik", 16505, 17938),
        ("metodo-disciplina", "Doutrina do Método — Disciplina da Razão Pura", "Transzendentale Methodenlehre · Erstes Hauptstück", 17938, 19998),
        ("metodo-canone-arquitetonica", "Doutrina do Método — Cânone, Arquitetônica e História", "Kanon, Architektonik und Geschichte der reinen Vernunft", 19998, len(lines)),
    ]
    sections = slice_sections(lines, specs)
    write_source(
        "critica-da-razao-pura",
        "Crítica da Razão Pura",
        "Kritik der reinen Vernunft (2. Aufl., 1787 — Edição B)",
        6343,
        "Immanuel Kant (original em alemão · 2ª ed. 1787 / Edição B)",
        sections,
    )


def build_hegel() -> None:
    lines = load_pg("pg6698.txt", 6698).splitlines()
    # Strip trailing PG-DE ending lines
    while lines and (not lines[-1].strip() or "Ende dieses Projekt Gutenberg" in lines[-1] or "Georg Wilhelm Friedrich Hegel." in lines[-1]):
        lines.pop()
    specs = [
        ("vorrede", "Prefácio — O Verdadeiro é o Todo", "Vorrede (1807)", 152, 1647),
        ("einleitung", "Introdução — A Experiência da Consciência", "Einleitung", 1647, 2073),
        ("certeza-sensivel", "I. A Certeza Sensível (ou o Isto e o Visar)", "Die sinnliche Gewißheit; oder das Diese und das Meinen", 2073, 2436),
        ("percepcao", "II. A Percepção (ou a Coisa e o Engano)", "Die Wahrnehmung; oder das Ding, und die Täuschung", 2436, 2919),
        ("forca-entendimento", "III. Força e Entendimento, Fenômeno e Mundo Suprassensível", "Kraft und Verstand, Erscheinung und übersinnliche Welt", 2919, 3884),
        ("autoconsciencia-intro", "IV. A Verdade da Certeza de Si Mesmo", "Die Wahrheit der Gewißheit seiner selbst", 3884, 4168),
        ("senhor-e-escravo", "IV.A — Independência e Dependência: Senhor e Escravo", "Herrschaft und Knechtschaft", 4168, 4499),
        ("consciencia-infeliz", "IV.B — Estoicismo, Ceticismo e a Consciência Infeliz", "Freiheit des Selbstbewußtseins; das unglückliche Bewußtsein", 4499, 5235),
        ("razao-observadora", "V.A — A Razão Observadora", "Beobachtende Vernunft", 5235, 8030),
        ("razao-ativa", "V.B — A Efetivação da Autoconsciência Racional", "Die Verwirklichung des vernünftigen Selbstbewußtseins", 8030, 9001),
        ("individualidade-real", "V.C — A Individualidade Real em Si e para Si", "Die Individualität, welche sich an und für sich selbst reell ist", 9001, 10042),
        ("espirito-eticidade", "VI.A — O Espírito Verdadeiro: A Eticidade", "Der wahre Geist, die Sittlichkeit", 10042, 11223),
        ("espirito-cultura", "VI.B — O Espírito Alienado de Si Mesmo: A Cultura", "Der sich entfremdete Geist; die Bildung", 11223, 12530),
        ("espirito-esclarecimento", "VI.B.II–III — O Esclarecimento, a Liberdade Absoluta e o Terror", "Die Aufklärung · Die absolute Freiheit und der Schrecken", 12530, 13952),
        ("espirito-moralidade", "VI.C — O Espírito Certo de Si Mesmo: A Moralidade", "Der seiner selbst gewisse Geist. Die Moralität", 13952, 15735),
        ("religiao", "VII. A Religião (Natural, da Arte e Revelada)", "Die Religion", 15735, 18395),
        ("saber-absoluto", "VIII. O Saber Absoluto", "Das absolute Wissen", 18395, len(lines)),
    ]
    sections = slice_sections(lines, specs)
    write_source(
        "fenomenologia-do-espirito",
        "Fenomenologia do Espírito",
        "Phänomenologie des Geistes (1807)",
        6698,
        "Georg Wilhelm Friedrich Hegel (original em alemão)",
        sections,
    )


def main() -> None:
    build_aufklarung()
    build_paz_perpetua()
    build_kpv()
    build_krv()
    build_hegel()


if __name__ == "__main__":
    main()

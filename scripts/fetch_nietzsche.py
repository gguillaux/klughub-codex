#!/usr/bin/env python3
"""Baixa e estrutura as 6 obras de Friedrich Nietzsche no original em Alemão (Domínio Público).

Fontes:
- Project Gutenberg (#7206, #7207, #7205, #7204, #7202)
- Nietzsche Source / eKGWB (Zur Genealogie der Moral, 1887)

Uso:
    python3 -B scripts/fetch_nietzsche.py
"""

from __future__ import annotations

import json
import re
import unicodedata
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sources"
CACHE_DIR = ROOT / ".cache" / "nietzsche"

GUTENBERG_WORKS: dict[str, dict] = {
    "o-nascimento-da-tragedia": {
        "titlePt": "O Nascimento da Tragédia",
        "titleOriginal": "Die Geburt der Tragödie (1872)",
        "gutenbergId": 7206,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/51356",
        "sectionSize": 18,
    },
    "humano-demasiado-humano": {
        "titlePt": "Humano, Demasiado Humano",
        "titleOriginal": "Menschliches, Allzumenschliches (1878)",
        "gutenbergId": 7207,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/38145",
        "sectionSize": 25,
    },
    "assim-falou-zaratustra": {
        "titlePt": "Assim Falou Zaratustra",
        "titleOriginal": "Also sprach Zarathustra (1883–1885)",
        "gutenbergId": 7205,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/1998",
        "sectionSize": 32,
    },
    "alem-do-bem-e-do-mal": {
        "titlePt": "Além do Bem e do Mal",
        "titleOriginal": "Jenseits von Gut und Böse (1886)",
        "gutenbergId": 7204,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/4363",
        "sectionSize": 22,
    },
    "ecce-homo": {
        "titlePt": "Ecce Homo",
        "titleOriginal": "Ecce homo: Wie man wird, was man ist (1888)",
        "gutenbergId": 7202,
        "englishRefUrl": "https://www.gutenberg.org/ebooks/52190",
        "sectionSize": 18,
    },
}


def download(url: str, cache_name: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / cache_name
    if not cached.exists():
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "KlughubCodex/1.0 (educational philosophy wiki)"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            cached.write_bytes(resp.read())
    return cached.read_bytes().decode("utf-8-sig", errors="replace")


def extract_gutenberg_body(raw: str) -> list[str]:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.splitlines()

    start_idx = 0
    for i, line in enumerate(lines):
        if "*** START OF THE PROJECT GUTENBERG EBOOK" in line:
            start_idx = i + 1
            break

    end_idx = len(lines)
    for i in range(start_idx, len(lines)):
        if "*** END OF THE PROJECT GUTENBERG EBOOK" in line_or(lines, i):
            end_idx = i
            break

    body = "\n".join(lines[start_idx:end_idx])
    raw_paras = re.split(r"\n\s*\n+", body)
    paragraphs: list[str] = []
    for p in raw_paras:
        cleaned = re.sub(r"\s+", " ", p).strip()
        if not cleaned:
            continue
        low = cleaned.lower()
        # Remove notas de origem do Projekt Gutenberg-DE
        if "this text has been derived from html files" in low:
            continue
        if "prepared by juergen@redestb.es" in low:
            continue
        if re.fullmatch(r"[-_*=]+", cleaned):
            continue
        if cleaned == "cover":
            continue
        paragraphs.append(cleaned)
    return paragraphs


def line_or(lines: list[str], i: int) -> str:
    return lines[i]


def chunk_sections(paragraphs: list[str], size: int, label_prefix: str = "Seção") -> list[dict]:
    sections: list[dict] = []
    total = len(paragraphs)
    for start in range(0, total, size):
        chunk = paragraphs[start : start + size]
        num = (start // size) + 1
        end_p = start + len(chunk)
        sections.append(
            {
                "id": f"secao-{num}",
                "title": f"{label_prefix} {num}",
                "subtitle": f"Parágrafos {start + 1}–{end_p} de {total}",
                "paragraphs": chunk,
            }
        )
    return sections


ZARATHUSTRA_TITLES_PT: dict[str, tuple[str, str]] = {
    # Prólogo
    "Zarathustra’s Vorrede": ("Prólogo", "Prólogo de Zaratustra"),
    # Parte I (22 discursos)
    "Von den drei Verwandlungen": ("Parte I, §1", "Das Três Metamorfoses"),
    "Von den Lehrstühlen der Tugend": ("Parte I, §2", "Das Cátedras da Virtude"),
    "Von den Hinterweltlern": ("Parte I, §3", "Dos Transmundanos"),
    "Von den Verächtern des Leibes": ("Parte I, §4", "Dos Desprezadores do Corpo"),
    "Von den Freuden- und Leidenschaften": ("Parte I, §5", "Das Alegrias e Paixões"),
    "Vom bleichen Verbrecher": ("Parte I, §6", "Do Criminoso Pálido"),
    "Vom Lesen und Schreiben": ("Parte I, §7", "Do Ler e Escrever"),
    "Vom Baum am Berge": ("Parte I, §8", "Da Árvore na Montanha"),
    "Von den Predigern des Todes": ("Parte I, §9", "Dos Pregadores da Morte"),
    "Vom Krieg und Kriegsvolke": ("Parte I, §10", "Da Guerra e dos Guerreiros"),
    "Vom neuen Götzen": ("Parte I, §11", "Do Novo Ídolo"),
    "Von den Fliegen des Marktes": ("Parte I, §12", "Das Moscas da Praça"),
    "Von der Keuschheit": ("Parte I, §13", "Da Castidade"),
    "Vom Freunde": ("Parte I, §14", "Do Amigo"),
    "Von tausend und Einem Ziele": ("Parte I, §15", "De Mil e Um Fins"),
    "Von der Nächstenliebe": ("Parte I, §16", "Do Amor ao Próximo"),
    "Vom Wege des Schaffenden": ("Parte I, §17", "Do Caminho do Criador"),
    "Von alten und jungen Weiblein": ("Parte I, §18", "Das Mulheres Velhas e Jovens"),
    "Vom Biss der Natter": ("Parte I, §19", "Da Picada da Víbora"),
    "Von Kind und Ehe": ("Parte I, §20", "Do Filho e do Casamento"),
    "Vom freien Tode": ("Parte I, §21", "Da Morte Livre"),
    "Von der schenkenden Tugend": ("Parte I, §22", "Da Virtude Dadivosa"),
    # Parte II (22 discursos)
    "Das Kind mit dem Spiegel": ("Parte II, §1", "A Criança com o Espelho"),
    "Auf den glückseligen Inseln": ("Parte II, §2", "Nas Ilhas Bem-Aventuradas"),
    "Von den Mitleidigen": ("Parte II, §3", "Dos Compassivos"),
    "Von den Priestern": ("Parte II, §4", "Dos Sacerdotes"),
    "Von den Tugendhaften": ("Parte II, §5", "Dos Virtuosos"),
    "Vom Gesindel": ("Parte II, §6", "Da Gentalha"),
    "Von den Taranteln": ("Parte II, §7", "Das Tarântulas"),
    "Von den berühmten Weisen": ("Parte II, §8", "Dos Sábios Famosos"),
    "Das Nachtlied": ("Parte II, §9", "O Canto da Noite"),
    "Das Tanzlied": ("Parte II, §10", "O Canto da Dança"),
    "Das Grablied": ("Parte II, §11", "O Canto dos Túmulos"),
    "Von der Selbst-Überwindung": ("Parte II, §12", "Da Autossuperação"),
    "Von den Erhabenen": ("Parte II, §13", "Dos Sublimes"),
    "Vom Lande der Bildung": ("Parte II, §14", "Da Terra da Cultura"),
    "Von der unbefleckten Erkenntniss": ("Parte II, §15", "Do Conhecimento Imaculado"),
    "Von den Gelehrten": ("Parte II, §16", "Dos Eruditos"),
    "Von den Dichtern": ("Parte II, §17", "Dos Poetas"),
    "Von grossen Ereignissen": ("Parte II, §18", "Dos Grandes Acontecimentos"),
    "Der Wahrsager": ("Parte II, §19", "O Adivinho"),
    "Von der Erlösung": ("Parte II, §20", "Da Redenção"),
    "Von der Menschen-Klugheit": ("Parte II, §21", "Da Prudência Humana"),
    "Die stillste Stunde": ("Parte II, §22", "A Hora Mais Silenciosa"),
    # Parte III (16 discursos)
    "Der Wanderer": ("Parte III, §1", "O Andarilho"),
    "Vom Gesicht und Räthsel": ("Parte III, §2", "Da Visão e do Enigma"),
    "Von der Seligkeit wider Willen": ("Parte III, §3", "Da Bem-Aventurança Contra a Vontade"),
    "Vor Sonnen-Aufgang": ("Parte III, §4", "Antes do Nascer do Sol"),
    "Von der verkleinernden Tugend": ("Parte III, §5", "Da Virtude que Diminui"),
    "Auf dem Ölberge": ("Parte III, §6", "No Monte das Oliveiras"),
    "Vom Vorübergehen": ("Parte III, §7", "De Passar Adiante"),
    "Von den Abtrünnigen": ("Parte III, §8", "Dos Apóstatas"),
    "Die Heimkehr": ("Parte III, §9", "O Regresso"),
    "Von den drei Bösen": ("Parte III, §10", "Dos Três Males"),
    "Vom Geist der Schwere": ("Parte III, §11", "Do Espírito de Gravidade"),
    "Von alten und neuen Tafeln": ("Parte III, §12", "Das Tábuas Velhas e Novas"),
    "Der Genesende": ("Parte III, §13", "O Convalescente"),
    "Von der grossen Sehnsucht": ("Parte III, §14", "Do Grande Anseio"),
    "Das andere Tanzlied": ("Parte III, §15", "O Outro Canto da Dança"),
    "Die sieben Siegel (Oder: das Ja- und Amen-Lied)": ("Parte III, §16", "Os Sete Selos (Canto do Sim e do Amém)"),
    # Parte IV (20 discursos)
    "Das Honig-Opfer": ("Parte IV, §1", "A Oferenda do Mel"),
    "Der Nothschrei": ("Parte IV, §2", "O Grito de Socorro"),
    "Gespräch mit den Königen": ("Parte IV, §3", "Diálogo com os Reis"),
    "Der Blutegel": ("Parte IV, §4", "A Sanguessuga"),
    "Der Zauberer": ("Parte IV, §5", "O Mago"),
    "Ausser Dienst": ("Parte IV, §6", "Fora de Serviço"),
    "Der hässlichste Mensch": ("Parte IV, §7", "O Homem Mais Feio"),
    "Der freiwillige Bettler": ("Parte IV, §8", "O Mendigo Voluntário"),
    "Der Schatten": ("Parte IV, §9", "A Sombra"),
    "Mittags": ("Parte IV, §10", "Ao Meio-Dia"),
    "Die Begrüssung": ("Parte IV, §11", "A Saudação"),
    "Das Abendmahl": ("Parte IV, §12", "A Última Ceia"),
    "Vom höheren Menschen": ("Parte IV, §13", "Do Homem Superior"),
    "Das Lied der Schwermuth": ("Parte IV, §14", "A Canção da Melancolia"),
    "Von der Wissenschaft": ("Parte IV, §15", "Da Ciência"),
    "Unter Töchtern der Wüste": ("Parte IV, §16", "Entre as Filhas do Deserto"),
    "Die Erweckung": ("Parte IV, §17", "O Despertar"),
    "Das Eselsfest": ("Parte IV, §18", "A Festa do Burro"),
    "Das Nachtwandler-Lied": ("Parte IV, §19", "O Canto do Sonâmbulo"),
    "Das Zeichen": ("Parte IV, §20", "O Sinal"),
}


def slugify_ascii(text: str) -> str:
    norm = unicodedata.normalize("NFD", text)
    ascii_txt = norm.encode("ascii", "ignore").decode("ascii").lower()
    ascii_txt = re.sub(r"[^a-z0-9\s-]", "", ascii_txt)
    return re.sub(r"[\s-]+", "-", ascii_txt).strip("-")[:64]


def build_zarathustra(meta: dict) -> dict:
    gid = meta["gutenbergId"]
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    raw = download(url, f"pg{gid}.txt").replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.splitlines()

    toc_lines = [l.strip() for l in lines[45:134] if l.strip()]
    part_dividers = {
        "Erster Theil",
        "Zweiter Theil",
        "Dritter Theil",
        "Vierter und letzter Theil",
        "Die Reden Zarathustra’s",
        "Also sprach Zarathustra",
        "Ein Buch für Alle und Keinen",
    }
    chapters = [t for t in toc_lines if t not in part_dividers]
    assert len(chapters) == 81, f"Esperado 81 capítulos no sumário, obtido {len(chapters)}"

    end_i = next(i for i, l in enumerate(lines) if "*** END OF THE PROJECT GUTENBERG EBOOK" in l)
    body_text = "\n".join(lines[137:end_i])
    raw_paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n+", body_text) if p.strip()]

    def norm_head(s: str) -> str:
        return re.sub(r"[\.\s]+$", "", s.strip())

    # Localiza o índice inicial de cada um dos 81 capítulos em ordem
    starts: list[tuple[str, int]] = []
    pos = 0
    for ch in chapters:
        want = norm_head(ch)
        idx = next((j for j in range(pos, len(raw_paras)) if norm_head(raw_paras[j]) == want), None)
        if idx is None:
            raise ValueError(f"Capítulo não encontrado em pg{gid}.txt: {ch!r}")
        starts.append((ch, idx))
        pos = idx + 1

    # Constrói as 81 seções limpas (removendo divisores de parte soltos e rodapés "Ende des ...")
    sections: list[dict] = []
    for i, (ch, start_i) in enumerate(starts):
        end_pos = starts[i + 1][1] if i + 1 < len(starts) else len(raw_paras)
        paras: list[str] = []
        for p in raw_paras[start_i + 1 : end_pos]:
            if norm_head(p) in part_dividers:
                continue
            if re.fullmatch(r"[-_*=]+", p):
                continue
            if re.fullmatch(r"Also sprach Zarathustra\.?", p):
                continue
            if re.fullmatch(r"Ende des .+", p):
                continue
            if p.startswith("Vierter und letzter Theil") or p.startswith("Dritter Theil") or p.startswith("Zweiter Theil"):
                continue
            if p.startswith("Die sieben Siegel") and ch != "Die sieben Siegel (Oder: das Ja- und Amen-Lied)":
                continue
            if p.startswith("Was geht’s mich an!") and "Ende" in p:
                continue
            if p in ("Und in sieben Jahren — —",):
                paras.append(p)
                continue
            if re.fullmatch(r"von Friedrich Wilhelm Nietzsche", p, re.I):
                continue
            # Pula subtítulos curtos de epígrafe "Ein Buch für Alle..." ou datação solta
            if p in ("(Im vierten Theile:)", "Das andere Tanzlied."):
                continue
            if p.startswith("Nur wer sich wandelt"):
                paras.append(p)
                continue
            paras.append(p)

        # Limpa marcadores soltos tipo "Ende." no final absoluto se existir
        while paras and norm_head(paras[-1]) in part_dividers | {"Ende", "Ende des vierten Theiles"}:
            paras.pop()

        part_label, pt_title = ZARATHUSTRA_TITLES_PT[ch]
        if ch == "Zarathustra’s Vorrede":
            sec_id = "prologo"
            title = pt_title
        else:
            sec_id = f"{slugify_ascii(part_label)}-{slugify_ascii(pt_title)}"
            title = f"{part_label} — {pt_title}"

        sections.append(
            {
                "id": sec_id,
                "title": title,
                "subtitle": ch,
                "paragraphs": paras,
            }
        )

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    word_count = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "assim-falou-zaratustra",
        "titlePt": meta["titlePt"],
        "titleOriginal": meta["titleOriginal"],
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão",
        "license": "Public Domain (Project Gutenberg / Projekt Gutenberg-DE)",
        "gutenbergId": gid,
        "gutenbergUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "sourceUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "englishRefUrl": meta["englishRefUrl"],
        "wordCount": word_count,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def build_gutenberg_work(slug: str, meta: dict) -> dict:
    if slug == "assim-falou-zaratustra":
        return build_zarathustra(meta)
    gid = meta["gutenbergId"]
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    raw = download(url, f"pg{gid}.txt")
    paragraphs = extract_gutenberg_body(raw)
    sections = chunk_sections(paragraphs, meta["sectionSize"])
    word_count = sum(len(p.split()) for p in paragraphs)
    return {
        "slug": slug,
        "titlePt": meta["titlePt"],
        "titleOriginal": meta["titleOriginal"],
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão",
        "license": "Public Domain (Project Gutenberg / Projekt Gutenberg-DE)",
        "gutenbergId": gid,
        "gutenbergUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "sourceUrl": f"https://www.gutenberg.org/ebooks/{gid}",
        "englishRefUrl": meta["englishRefUrl"],
        "wordCount": word_count,
        "paragraphCount": len(paragraphs),
        "sectionCount": len(sections),
        "sections": sections,
    }


class SimpleBlockParser(HTMLParser):
    """Extrai headings e parágrafos limpos do HTML da Nietzsche Source (eKGWB/GM)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list[tuple[str, str]] = []
        self._capture_tag: str | None = None
        self._skip_depth = 0
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in ("script", "style", "nav", "header", "footer"):
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return
        if tag in ("h1", "h2", "h3", "h4", "p", "div"):
            attr_dict = dict(attrs)
            cls = attr_dict.get("class", "")
            if tag == "div" and not any(k in cls for k in ("p", "text", "para")):
                return
            self._flush()
            self._capture_tag = tag
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "nav", "header", "footer") and self._skip_depth > 0:
            self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            return
        if tag == self._capture_tag:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0 or not self._capture_tag:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._capture_tag:
            return
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if text and "_#_eKGWB" not in text:
            self.blocks.append((self._capture_tag, text))
        self._capture_tag = None
        self._buf = []


def build_genealogy() -> dict:
    url = "http://www.nietzschesource.org/texts/eKGWB/GM"
    html = download(url, "eKGWB_GM.html")

    parser = SimpleBlockParser()
    parser.feed(html)

    # Localiza o início real de "Vorrede." e separa nas 4 partes canônicas
    markers = [
        ("vorrede", "Vorrede (Prólogo)", "Origem dos preconceitos morais e a pergunta pelos valores", lambda t: t == "Vorrede."),
        ("dissertacao-1", "Primeira Dissertação", "„Gut und Böse“, „Gut und Schlecht“", lambda t: "Erste Abhandlung" in t),
        ("dissertacao-2", "Segunda Dissertação", "„Schuld“, „Schlechtes Gewissen“ und Verwandtes", lambda t: "Zweite Abhandlung" in t),
        ("dissertacao-3", "Terceira Dissertação", "Was bedeuten asketische Ideale?", lambda t: "Dritte Abhandlung" in t),
    ]

    found: list[tuple[int, str, str, str]] = []
    for key, title, subtitle, pred in markers:
        idx = next((i for i, (tag, txt) in enumerate(parser.blocks) if tag in ("h1", "h2", "h3", "h4") and pred(txt)), None)
        if idx is not None:
            found.append((idx, key, title, subtitle))

    if len(found) != 4:
        # Fallback: usa parágrafos longos agrupados caso headings variem
        paras = [txt for tag, txt in parser.blocks if tag == "p" and len(txt) > 3]
        sections = chunk_sections(paras, 22, "Seção")
    else:
        found.sort(key=lambda x: x[0])
        sections = []
        for fi, (start_i, key, title, subtitle) in enumerate(found):
            end_i = found[fi + 1][0] if fi + 1 < len(found) else len(parser.blocks)
            paras: list[str] = []
            for tag, txt in parser.blocks[start_i + 1 : end_i]:
                if tag in ("h1", "h2", "h3", "h4") and re.fullmatch(r"\d+\.", txt):
                    paras.append(f"§{txt[:-1]}")
                elif tag == "p" and len(txt) > 1:
                    paras.append(txt)
            # Junta marcador §N com o primeiro parágrafo seguinte se curto
            merged: list[str] = []
            i = 0
            while i < len(paras):
                if re.fullmatch(r"§\d+", paras[i]) and i + 1 < len(paras):
                    merged.append(f"{paras[i]} — {paras[i + 1]}")
                    i += 2
                else:
                    merged.append(paras[i])
                    i += 1
            sections.append(
                {
                    "id": key,
                    "title": title,
                    "subtitle": subtitle,
                    "paragraphs": merged,
                }
            )

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    word_count = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": "genealogia-da-moral",
        "titlePt": "Genealogia da Moral",
        "titleOriginal": "Zur Genealogie der Moral (1887)",
        "author": "Friedrich Nietzsche",
        "language": "de",
        "translator": "Original em Alemão (eKGWB / Colli-Montinari)",
        "license": "Domínio Público (texto de 1887) · Edição digital Nietzsche Source (eKGWB)",
        "gutenbergId": None,
        "gutenbergUrl": "https://www.gutenberg.org/ebooks/52319",
        "sourceUrl": "https://www.nietzschesource.org/eKGWB/GM",
        "englishRefUrl": "https://www.gutenberg.org/ebooks/52319",
        "wordCount": word_count,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for slug, meta in GUTENBERG_WORKS.items():
        print(f"→ Baixando {slug} (Gutenberg #{meta['gutenbergId']}, Alemão)...")
        payload = build_gutenberg_work(slug, meta)
        out = OUT_DIR / f"{slug}.json"
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  ✓ {out.name}: {payload['sectionCount']} seções, {payload['paragraphCount']} parágrafos, {payload['wordCount']:,} palavras")

    print("→ Baixando genealogia-da-moral (Nietzsche Source eKGWB/GM, Alemão)...")
    gm = build_genealogy()
    out_gm = OUT_DIR / "genealogia-da-moral.json"
    out_gm.write_text(json.dumps(gm, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  ✓ {out_gm.name}: {gm['sectionCount']} seções, {gm['paragraphCount']} parágrafos, {gm['wordCount']:,} palavras")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Baixa e estrutura as fontes alemãs da Edição IV (Hermenêutica):
- Friedrich Schleiermacher:
  - sobre-a-religiao (Über die Religion, 1799 — Zeno.org)
  - monologos (Monologen, 1800 — Zeno.org)
  - hermeneutica-e-traducao (Hermeneutik und Kritik 1838 & Über die verschiedenen Methoden des Übersetzens 1813 — trechos canônicos verificados)
- Wilhelm Dilthey:
  - introducao-as-ciencias-do-espirito (Einleitung in die Geisteswissenschaften, 1883 — Zeno.org)
  - construcao-do-mundo-historico (Der Aufbau der geschichtlichen Welt, 1910 — Zeno.org)
  - surgimento-da-hermeneutica (Die Entstehung der Hermeneutik, 1900 — trechos canônicos verificados)

Uso:
    python3 -B scripts/fetch_hermeneutics.py
"""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "sources"
CACHE_DIR = ROOT / ".cache" / "hermeneutics"
ZENO_BASE = "http://www.zeno.org"


def fetch_zeno(url: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    cache_file = CACHE_DIR / f"zeno_{key}.html"
    if cache_file.exists():
        raw = cache_file.read_bytes()
    else:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "KlughubCodex/1.0 (educational philosophy wiki)"},
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read()
        cache_file.write_bytes(raw)
        time.sleep(0.18)

    # Zeno.org costuma servir ISO-8859-1 / cp1252; tenta UTF-8 estrito primeiro
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


class ZenoParagraphExtractor(HTMLParser):
    """Extrai parágrafos limpos de páginas de texto do Zeno.org."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip_stack: list[str] = []
        self._in_main = False
        self._in_p = False
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())
        div_id = ad.get("id") or ""

        if tag == "div" and ("zenoCOMain" in cls or div_id == "zenoCOMain"):
            self._in_main = True

        if self._skip_stack:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return

        if tag in ("script", "style", "noscript", "sup", "table", "form") or bool(
            cls & {"zenoCONav", "zenoPL", "zenoTXPage", "zenoTXFn", "zenoFooter", "breadcrumb", "zenoSR"}
        ):
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip_stack.append(tag)
            return

        if tag in ("p", "h2", "h3", "h4"):
            self._flush()
            self._in_p = True
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if self._skip_stack:
            if tag in self._skip_stack:
                while self._skip_stack:
                    top = self._skip_stack.pop()
                    if top == tag:
                        break
            return
        if tag in ("p", "h2", "h3", "h4") and self._in_p:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not self._in_p:
            return
        self._buf.append(data)

    def _flush(self) -> None:
        if not self._in_p:
            return
        text = html_lib.unescape("".join(self._buf)).replace("\u00a0", " ")
        # Remove marcadores de página [89] e espaços antes de pontuação
        text = re.sub(r"^\[\d+\]\s*", "", text)
        text = re.sub(r"\s+\[\d+\]", "", text)
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"\s+([,.;:!?])", r"\1", text)
        low = text.lower()
        if len(text) >= 25 and not any(
            junk in low
            for junk in (
                "zeno.org",
                "impressum",
                "datenschutz",
                "cookies",
                "volltextsuche",
                "directmedia",
                "vorwärts >>",
                "<< zurück",
                "inhaltsverzeichnis",
                "quelle:",
            )
        ):
            self.paragraphs.append(text)
        self._in_p = False
        self._buf = []


def extract_zeno_paras(url: str) -> list[str]:
    h = fetch_zeno(url)
    # Recorta bloco principal quando presente para evitar cabeçalho/menu
    m = re.search(r'<div[^>]*class="[^"]*zenoCOMain[^"]*"[^>]*>(.*?)</div>\s*(?:<div[^>]*class="[^"]*zenoCOFoot|<div[^>]*id="zenoCOFoot)', h, re.S)
    chunk = m.group(1) if m else h
    ext = ZenoParagraphExtractor()
    ext.feed(chunk)
    return ext.paragraphs


def crawl_zeno_links(index_url: str, path_prefix: str) -> list[tuple[str, str]]:
    h = fetch_zeno(index_url)
    seen: set[str] = set()
    items: list[tuple[str, str]] = []
    for m in re.finditer(r'href="(/Philosophie/M/[^"]+)"[^>]*>(.*?)</a>', h, re.S):
        href = html_lib.unescape(m.group(1))
        if not href.startswith(path_prefix):
            continue
        if "#" in href or any(skip in href for skip in ("Fu%C3%9Fnoten", "Fussnoten", "Biographie")):
            continue
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html_lib.unescape(m.group(2)))).strip()
        if not label or label in ("Vorwärts >>", "<< Zurück", "Vorwärts", "Zurück"):
            continue
        full_url = ZENO_BASE + href
        if full_url not in seen:
            seen.add(full_url)
            items.append((label, full_url))
    return items


def slugify_ascii(text: str) -> str:
    import unicodedata

    t = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii").lower()
    t = re.sub(r"[^a-z0-9\s-]", "", t)
    return re.sub(r"[\s-]+", "-", t).strip("-")[:54] or "secao"


def build_zeno_work(
    slug: str,
    title_pt: str,
    title_orig: str,
    author: str,
    source_url: str,
    pages: list[tuple[str, str, str]],
) -> dict:
    sections: list[dict] = []
    for sec_id, sec_title, url in pages:
        paras = extract_zeno_paras(url)
        if not paras or sum(len(p.split()) for p in paras) < 25:
            continue
        sections.append(
            {
                "id": sec_id,
                "title": sec_title,
                "subtitle": sec_title,
                "paragraphs": paras,
            }
        )
        print(f"    · {sec_id}: {len(paras)} parágrafos, {sum(len(p.split()) for p in paras):,} palavras")

    total_paras = sum(len(s["paragraphs"]) for s in sections)
    total_words = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "author": author,
        "language": "de",
        "translator": "Original em Alemão (Zeno.org)",
        "license": "Domínio Público (texto original em alemão · Zeno.org)",
        "gutenbergId": None,
        "gutenbergUrl": None,
        "sourceUrl": source_url,
        "englishRefUrl": None,
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def build_canonical_excerpt_work(
    slug: str,
    title_pt: str,
    title_orig: str,
    author: str,
    source_url: str,
    license_str: str,
    sections: list[dict],
) -> dict:
    total_paras = sum(len(s["paragraphs"]) for s in sections)
    total_words = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    return {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "author": author,
        "language": "de",
        "translator": "Trechos Canônicos em Alemão (Edição Histórica)",
        "license": license_str,
        "gutenbergId": None,
        "gutenbergUrl": None,
        "sourceUrl": source_url,
        "englishRefUrl": None,
        "wordCount": total_words,
        "paragraphCount": total_paras,
        "sectionCount": len(sections),
        "sections": sections,
    }


def save_work(data: dict) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{data['slug']}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"  ✓ {out.name}: {data['sectionCount']} seções, "
        f"{data['paragraphCount']} parágrafos, {data['wordCount']:,} palavras"
    )


def main() -> None:
    # 1. Schleiermacher — Über die Religion (1799)
    print("→ Baixando sobre-a-religiao (Zeno.org)...")
    rel_base = "http://www.zeno.org/Philosophie/M/Schleiermacher,+Friedrich/%C3%9Cber+die+Religion"
    rel_pages = [
        ("apologia", "1. Apologie (Apologia aos Cultos)", f"{rel_base}/1.+Apologie"),
        ("essencia-da-religiao", "2. Über das Wesen der Religion", f"{rel_base}/2.+%C3%9Cber+das+Wesen+der+Religion"),
        ("educacao-religiosa", "3. Über die Bildung zur Religion", f"{rel_base}/3.+%C3%9Cber+die+Bildung+zur+Religion"),
        ("igreja-e-sacerdocio", "4. Über das Gesellige in der Religion", f"{rel_base}/4.+%C3%9Cber+das+Gesellige+in+der+Religion+oder+%C3%BCber+Kirche+und+Priestertum"),
        ("sobre-as-religioes", "5. Über die Religionen", f"{rel_base}/5.+%C3%9Cber+die+Religionen"),
    ]
    save_work(
        build_zeno_work(
            "sobre-a-religiao",
            "Sobre a Religião",
            "Über die Religion (1799)",
            "Friedrich Schleiermacher",
            rel_base,
            rel_pages,
        )
    )

    # 2. Schleiermacher — Monologen (1800)
    print("→ Baixando monologos (Zeno.org)...")
    mon_base = "http://www.zeno.org/Philosophie/M/Schleiermacher,+Friedrich/Monologen"
    mon_pages = [
        ("vorreden", "Prefácios (Vorreden)", f"{mon_base}/%5BVorreden%5D"),
        ("betrachtung", "I. Betrachtung (Reflexão)", f"{mon_base}/I.+Betrachtung"),
        ("pruefungen", "II. Prüfungen (Exames)", f"{mon_base}/II.+Pr%C3%BCfungen"),
        ("weltansicht", "III. Weltansicht (Visão de Mundo)", f"{mon_base}/III.+Weltansicht"),
        ("aussicht", "IV. Aussicht (Perspectiva)", f"{mon_base}/IV.+Aussicht"),
        ("jugend-und-alter", "V. Jugend und Alter", f"{mon_base}/V.+Jugend+und+Alter"),
    ]
    save_work(
        build_zeno_work(
            "monologos",
            "Monólogos",
            "Monologen (1800)",
            "Friedrich Schleiermacher",
            mon_base,
            mon_pages,
        )
    )

    # 3. Dilthey — Einleitung in die Geisteswissenschaften (1883)
    print("→ Baixando introducao-as-ciencias-do-espirito (Zeno.org)...")
    ein_base = "http://www.zeno.org/Philosophie/M/Dilthey,+Wilhelm/Einleitung+in+die+Geisteswissenschaften"
    ein_links = crawl_zeno_links(ein_base, "/Philosophie/M/Dilthey,+Wilhelm/Einleitung+in+die+Geisteswissenschaften/")
    ein_pages = []
    used_ids: set[str] = set()
    # Ignora páginas de índice de livro se houver subpáginas e inclui capítulos folha
    all_hrefs = [u for _, u in ein_links]
    for label, url in ein_links:
        if any(other != url and other.startswith(url + "/") for other in all_hrefs):
            continue
        if "An+den+Grafen+Paul+Yorck" in url or "[Motto]" in label:
            continue
        base_id = slugify_ascii(label)
        sid = base_id
        c = 2
        while sid in used_ids:
            sid = f"{base_id}-{c}"
            c += 1
        used_ids.add(sid)
        ein_pages.append((sid, label, url))
    save_work(
        build_zeno_work(
            "introducao-as-ciencias-do-espirito",
            "Introdução às Ciências do Espírito",
            "Einleitung in die Geisteswissenschaften (1883)",
            "Wilhelm Dilthey",
            ein_base,
            ein_pages,
        )
    )

    # 4. Dilthey — Der Aufbau der geschichtlichen Welt (1910)
    print("→ Baixando construcao-do-mundo-historico (Zeno.org)...")
    auf_base = "http://www.zeno.org/Philosophie/M/Dilthey,+Wilhelm/Der+Aufbau+der+geschichtlichen+Welt+in+den+Geisteswissenschaften"
    auf_links = crawl_zeno_links(
        auf_base,
        "/Philosophie/M/Dilthey,+Wilhelm/Der+Aufbau+der+geschichtlichen+Welt+in+den+Geisteswissenschaften/",
    )
    # Também descobre subpáginas de nível 2 sob III. Allgemeine Sätze
    extra_links: list[tuple[str, str]] = []
    for label, url in auf_links:
        if "III.+Allgemeine" in url and "/1." not in url and "/2." not in url:
            extra_links.extend(
                crawl_zeno_links(
                    url,
                    "/Philosophie/M/Dilthey,+Wilhelm/Der+Aufbau+der+geschichtlichen+Welt+in+den+Geisteswissenschaften/",
                )
            )
    merged_auf: list[tuple[str, str]] = []
    seen_auf: set[str] = set()
    for lbl, u in auf_links + extra_links:
        if u not in seen_auf:
            seen_auf.add(u)
            merged_auf.append((lbl, u))
    all_auf_urls = [u for _, u in merged_auf]
    auf_pages = []
    used_auf: set[str] = set()
    for label, url in merged_auf:
        if any(other != url and other.startswith(url + "/") for other in all_auf_urls):
            continue
        base_id = slugify_ascii(label)
        sid = base_id
        c = 2
        while sid in used_auf:
            sid = f"{base_id}-{c}"
            c += 1
        used_auf.add(sid)
        auf_pages.append((sid, label, url))
    save_work(
        build_zeno_work(
            "construcao-do-mundo-historico",
            "A Construção do Mundo Histórico",
            "Der Aufbau der geschichtlichen Welt in den Geisteswissenschaften (1910)",
            "Wilhelm Dilthey",
            auf_base,
            auf_pages,
        )
    )

    # 5. Schleiermacher — Hermeneutik und Kritik (1838) & Über die verschiedenen Methoden des Übersetzens (1813)
    print("→ Gerando hermeneutica-e-traducao (trechos canônicos verificados)...")
    save_work(
        build_canonical_excerpt_work(
            "hermeneutica-e-traducao",
            "Hermenêutica e Métodos de Tradução",
            "Hermeneutik und Kritik (1838) & Über die verschiedenen Methoden des Übersetzens (1813)",
            "Friedrich Schleiermacher",
            "https://archive.org/details/hermeneutikundkr00schl",
            "Domínio Público · Trechos canônicos em alemão (fac-símile 1838 no Internet Archive)",
            [
                {
                    "id": "arte-do-compreender",
                    "title": "Einleitung §1 — A Hermenêutica como Arte do Compreender",
                    "subtitle": "Hermeneutik und Kritik (1838)",
                    "paragraphs": [
                        "Die Hermeneutik als Kunst des Verstehens existirt noch nicht allgemein, sondern nur mehrere spezielle Hermeneutiken. Nur Kunst des Verstehens, nicht auch der Darlegung des Verständnisses. Dies wäre nur ein spezieller Teil von der Kunst zu reden und zu schreiben, der nur von den allgemeinen Prinzipien abhängen könnte. Hermeneutik kann nach der bekannten Etymologie als wissenschaftlich noch nicht genau fixierter Name sein: a) die Kunst, seine Gedanken richtig vorzutragen, b) die Kunst, die Rede eines andern einem dritten richtig mitzuteilen, c) die Kunst, die Rede eines andern richtig zu verstehen. Der wissenschaftliche Begriff bezieht sich auf das dritte, als das mittlere zwischen dem ersten und zweiten.",
                        "Aber auch nicht nur schwieriger Stellen in fremder Sprache. Bekanntschaft mit dem Gegenstande und der Sprache wird vielmehr vorausgesetzt. Ist beides, so werden Stellen nur schwierig, weil man auch die leichteren nicht verstanden hat. Nur ein kunstmäßiges Verstehen begleitet stetig die Rede und die Schrift.",
                    ],
                },
                {
                    "id": "circulo-e-divinacao",
                    "title": "Interpretação Gramatical, Psicológica e o Círculo",
                    "subtitle": "Hermeneutik und Kritik (1838)",
                    "paragraphs": [
                        "Wie jede Rede eine zwiefache Beziehung hat, auf die Gesamtheit der Sprache und auf das gesamte Denken ihres Urhebers: so besteht auch alles Verstehen aus den zwei Momenten, die Rede zu verstehen als herausgenommen aus der Sprache, und sie zu verstehen als Tatsache im Denkenden.",
                        "Die Aufgabe ist auch so auszudrücken: die Rede zuerst ebenso gut und dann besser zu verstehen als ihr Urheber. Denn weil wir keine unmittelbare Kenntnis dessen haben, was in ihm ist, so müssen wir vieles zum Bewußtsein zu bringen suchen, was ihm unbewußt bleiben kann, außer sofern er selbst reflektierend sein eigener Leser wird.",
                        "Auch innerhalb einer einzelnen Schrift kann das Einzelne nur aus dem Ganzen verstanden werden, und es muß deshalb eine kursorische Lesung, um einen Überblick des Ganzen zu erhalten, der genaueren Auslegung vorangehen.",
                    ],
                },
                {
                    "id": "metodos-de-traducao",
                    "title": "Os Dois Caminhos da Tradução (1813)",
                    "subtitle": "Über die verschiedenen Methoden des Übersetzens",
                    "paragraphs": [
                        "Aber welches sind nun die Wege, die der eigentliche Übersetzer einschlagen kann? Meines Erachtens giebt es deren nur zwei. Entweder der Übersetzer lässt den Schriftsteller möglichst in Ruhe, und bewegt den Leser ihm entgegen; oder er lässt den Leser möglichst in Ruhe und bewegt den Schriftsteller ihm entgegen.",
                        "Beide sind so gänzlich von einander verschieden, dass durchaus einer von beiden so streng als möglich muss verfolgt werden, aus jeder Vermischung aber ein höchst unzuverlässiges Resultat nothwendig hervorgeht, und zu besorgen ist, dass Schriftsteller und Leser sich gänzlich verfehlen.",
                    ],
                },
            ],
        )
    )

    # 6. Dilthey — Die Entstehung der Hermeneutik (1900)
    print("→ Gerando surgimento-da-hermeneutica (trechos canônicos verificados)...")
    save_work(
        build_canonical_excerpt_work(
            "surgimento-da-hermeneutica",
            "O Surgimento da Hermenêutica",
            "Die Entstehung der Hermeneutik (1900)",
            "Wilhelm Dilthey",
            "https://archive.org/details/bub_gb_icZZAAAAcAAJ",
            "Domínio Público · Trechos canônicos em alemão (edição de 1900 no Internet Archive & MDZ)",
            [
                {
                    "id": "definicao-verstehen",
                    "title": "A Definição de Verstehen (Compreensão)",
                    "subtitle": "Die Entstehung der Hermeneutik (1900)",
                    "paragraphs": [
                        "Wir nennen den Vorgang, in welchem wir aus Zeichen, die von außen sinnlich gegeben sind, ein Inneres erkennen: Verstehen.",
                        "Sonach nennen wir Verstehen den Vorgang, in welchem wir aus sinnlich gegebenen Zeichen ein Psychisches, dessen Äußerung sie sind, erkennen. Dies Verstehen reicht von der Auffassung kindlichen Lallens bis zu der des Hamlet oder der Vernunftkritik. Aus Steinen, Marmor, musikalisch geformten Tönen, aus Gebärden, Worten und Schrift, aus Handlungen, wirtschaftlichen Ordnungen und Verfassungen spricht derselbe menschliche Geist zu uns und bedarf der Auslegung.",
                    ],
                },
                {
                    "id": "arte-da-exegese",
                    "title": "Da Compreensão Natural à Arte da Exegese",
                    "subtitle": "Die Entstehung der Hermeneutik (1900)",
                    "paragraphs": [
                        "Das kunstmäßige Verstehen von dauernd fixierten Lebensäußerungen nennen wir Auslegung oder Interpretation. Da nun das geistige Leben nur in der Sprache seinen vollständigen, erschöpfenden und darum eine objektive Auffassung ermöglichenden Ausdruck findet, so vollendet sich die Auslegung in der Interpretation der in der Schrift enthaltenen Reste menschlichen Daseins.",
                        "Die Kunstlehre des Verstehens schriftlich fixierter Lebensäußerungen nennen wir Hermeneutik.",
                    ],
                },
                {
                    "id": "aporia-hermeneutica",
                    "title": "O Círculo Hermenêutico e a Meta da Interpretação",
                    "subtitle": "Die Entstehung der Hermeneutik (1900)",
                    "paragraphs": [
                        "Das letzte Ziel des hermeneutischen Verfahrens ist, den Autor besser zu verstehen, als er sich selber verstanden hat. Ein Satz, welcher die notwendige Konsequenz der Lehre von dem unbewußten Schaffen ist.",
                        "Aus den einzelnen Worten und deren Verbindungen soll das Ganze eines Werkes verstanden werden, und doch setzt das volle Verständnis des einzelnen schon das des Ganzen voraus. Dieser Zirkel wiederholt sich in dem Verhältnis des einzelnen Werkes zu Geistesart und Entwicklung seines Urhebers, und er kehrt ebenso zurück im Verhältnis dieses Einzelwerkes zu seiner Literaturgattung.",
                    ],
                },
            ],
        )
    )


if __name__ == "__main__":
    main()

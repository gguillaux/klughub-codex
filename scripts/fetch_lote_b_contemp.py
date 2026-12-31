#!/usr/bin/env python3
"""Baixa e estrutura as 7 fontes originais do Lote B (v59):
- Karl Marx (zeno.org — DE):
  - teses-sobre-feuerbach (Thesen über Feuerbach, 1845)
  - manifesto-comunista (Manifest der kommunistischen Partei, 1848)
  - manuscritos-1844 (Ökonomisch-philosophische Manuskripte aus dem Jahre 1844)
- Søren Kierkegaard:
  - temor-e-tremor (Frygt og Bæven, 1843 — Archive.org, DA)
  - ou-ou (Entweder-Oder, 1843 — zeno.org, DE)
- Edmund Husserl (isExcerptOnly: true — trechos canônicos verificados em DE):
  - filosofia-como-ciencia-rigorosa (Philosophie als strenge Wissenschaft, 1911)
  - ideias-fenomenologia (Ideen zu einer reinen Phänomenologie I, 1913)

Uso:
    python3 -B scripts/fetch_lote_b_contemp.py
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "lote-b-contemp"
OUT = ROOT / "data" / "sources"
UA = "KlughubCodex/1.0 (https://gguillaux.github.io/klughub-codex/; educational philosophy wiki)"


def fetch_bytes(url: str, name: str, timeout: int = 45) -> bytes:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if p.exists() and p.stat().st_size > 200:
        return p.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            raw = urllib.request.urlopen(req, timeout=timeout).read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 3:
                time.sleep(3 * (attempt + 1))
            else:
                raise
    p.write_bytes(raw)
    time.sleep(0.35)
    return raw


def fetch_zeno_text(url: str, name: str) -> str:
    raw = fetch_bytes(url, name)
    return raw.decode("cp1252", errors="replace")


def split_long(p: str, max_chars: int = 1800) -> list[str]:
    p = re.sub(r"\s+", " ", p).replace("\ufffd", "").strip()
    if len(p) <= max_chars:
        return [p] if p else []
    sents = re.split(r"(?<=[.!?;:])\s+", p)
    out, buf = [], ""
    for s in sents:
        if not s:
            continue
        if len(s) > max_chars:
            parts = re.split(r"(?<=,)\s+", s)
            for pt in parts:
                if not buf:
                    buf = pt
                elif len(buf) + 1 + len(pt) <= max_chars:
                    buf += " " + pt
                else:
                    out.append(buf)
                    buf = pt
            continue
        if not buf:
            buf = s
        elif len(buf) + 1 + len(s) <= max_chars:
            buf += " " + s
        else:
            out.append(buf)
            buf = s
    if buf:
        out.append(buf)
    return out


class ZenoExtractor(HTMLParser):
    def __init__(self, min_len: int = 20) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip: list[str] = []
        self._in_main = False
        self._in_p = False
        self._buf: list[str] = []
        self._min_len = min_len

    def _flush(self) -> None:
        if self._buf:
            t = re.sub(r"\s+", " ", "".join(self._buf)).replace("\ufffd", "").strip()
            t = re.sub(r"\[\d+\]", "", t).strip()
            if len(t) >= self._min_len and not t.startswith("Quelle:"):
                self.paragraphs.extend(split_long(t))
            self._buf = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())
        if tag == "div" and ("zenoCOMain" in cls or ad.get("id") == "zenoCOMain"):
            self._in_main = True
        if self._skip:
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if tag in ("script", "style", "noscript", "sup", "table", "form") or bool(
            cls & {"zenoCONav", "zenoPL", "zenoTXPage", "zenoTXFn", "zenoFooter", "breadcrumb", "zenoSR"}
        ) or (tag == "a" and bool(cls & {"zenoTXLinkInt", "zenoTXLinkExt"})):
            if tag not in ("br", "hr", "img", "meta", "link"):
                self._skip.append(tag)
            return
        if tag in ("p", "h2", "h3", "h4"):
            self._flush()
            self._in_p = True

    def handle_endtag(self, tag: str) -> None:
        if self._skip:
            if self._skip and self._skip[-1] == tag:
                self._skip.pop()
            elif tag in self._skip:
                while self._skip and self._skip.pop() != tag:
                    pass
            return
        if tag in ("p", "h2", "h3", "h4") and self._in_p:
            self._flush()
            self._in_p = False

    def handle_data(self, data: str) -> None:
        if not self._skip and self._in_main and self._in_p:
            self._buf.append(data)


def zeno_paras(url: str, cache_name: str, min_len: int = 20) -> list[str]:
    html_str = fetch_zeno_text(url, cache_name)
    for marker in ('<div class="zenoCOFooter">', '<div class="zenoLSInnerProduct', '<div class="zenoCOFoot'):
        if marker in html_str:
            html_str = html_str.split(marker, 1)[0]
    html_str = re.sub(r'<div[^>]*class="[^"]*zenoTXFn[^"]*"[^>]*>.*?</div>', " ", html_str, flags=re.S | re.I)
    html_str = re.sub(
        r'<p[^>]*>\s*<a[^>]*href="[^"]*#N\d+"[^>]*class="zenoTXLinkInt"[^>]*>\d+</a>.*?</p>',
        " ",
        html_str,
        flags=re.S | re.I,
    )
    html_str = re.sub(
        r'<p[^>]*>\s*<a[^>]*name="F\d+"[^>]*>.*?</a>.*?</p>',
        " ",
        html_str,
        flags=re.S | re.I,
    )
    ex = ZenoExtractor(min_len=min_len)
    ex.feed(html_str)
    ex._flush()
    out = []
    for p in ex.paragraphs:
        if re.match(r"^(Fußnoten|Anmerkungen)\s*$", p, flags=re.I):
            break
        if re.search(r"Seiten,\s*\d+[.,]\d+\s*Euro", p, flags=re.I):
            continue
        if "zeno.org" in p.lower() or "lizenz:" in p.lower():
            continue
        # Remove leading standalone author/book headers added as <h3>
        if p in ("Karl Marx", "Søren Kierkegaard", "Friedrich Engels", "Karl Marx / Friedrich Engels"):
            continue
        out.append(p)
    return out


def chunk_paragraphs(paras: list[str], titles: list[tuple[str, str, str]]) -> list[dict]:
    n = len(titles)
    total = len(paras)
    return [
        {
            "id": titles[i][0],
            "title": titles[i][1],
            "originalTitle": titles[i][2],
            "paragraphs": paras[(i * total) // n : ((i + 1) * total) // n],
        }
        for i in range(n)
    ]


def write_source(
    slug: str,
    title_pt: str,
    title_orig: str,
    lang: str,
    translator: str,
    license_str: str,
    source_url: str,
    sections: list[dict],
) -> dict:
    clean_sections = []
    for s in sections:
        ps = [p.replace("\ufffd", "").strip() for p in s["paragraphs"] if p and p.strip()]
        if not ps:
            continue
        clean_sections.append(
            {
                "id": s["id"],
                "title": s["title"],
                "originalTitle": s["originalTitle"],
                "paragraphs": ps,
            }
        )
    wc = sum(len(p.split()) for s in clean_sections for p in s["paragraphs"])
    pc = sum(len(s["paragraphs"]) for s in clean_sections)
    obj = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": lang,
        "translator": translator,
        "license": license_str,
        "sourceUrl": source_url,
        "wordCount": wc,
        "sectionCount": len(clean_sections),
        "sections": clean_sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{slug}.json"
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:32s} | {lang} | {len(clean_sections):2d} seções | {pc:4d}p | {wc:7,d}w")
    return obj


# ---------------------------------------------------------------------------
# 1. KARL MARX (zeno.org — DE)
# ---------------------------------------------------------------------------
def build_marx_feuerbach():
    url = "http://www.zeno.org/Philosophie/M/Marx,+Karl/Thesen+%C3%BCber+Feuerbach/Thesen+%C3%BCber+Feuerbach"
    ps = zeno_paras(url, "zeno_marx_feuerbach.html", min_len=25)
    # Remove title line if duplicated
    ps = [p for p in ps if p not in ("Thesen über Feuerbach", "[Redigierte Fassung]")]
    # Keep first version (Redigierte Fassung 1-11) or full if Engels version is concise
    titles = [
        ("teses-1-4", "Teses I–IV — Práxis e Crítica ao Materialismo Contemplativo", "Thesen 1–4"),
        ("teses-5-8", "Teses V–VIII — Essência Humana e Relações Sociais", "Thesen 5–8"),
        ("teses-9-11", "Teses IX–XI — Transformar o Mundo", "Thesen 9–11"),
    ]
    # Note: Zeno page may include both [Redigierte Fassung] and [Ursprüngliche Fassung]
    # Split evenly if > 11 paras, else by thesis index
    if len(ps) >= 11:
        t1 = ps[: len(ps) // 3]
        t2 = ps[len(ps) // 3 : (2 * len(ps)) // 3]
        t3 = ps[(2 * len(ps)) // 3 :]
        sections = [
            {"id": titles[0][0], "title": titles[0][1], "originalTitle": titles[0][2], "paragraphs": t1},
            {"id": titles[1][0], "title": titles[1][1], "originalTitle": titles[1][2], "paragraphs": t2},
            {"id": titles[2][0], "title": titles[2][1], "originalTitle": titles[2][2], "paragraphs": t3},
        ]
    else:
        sections = chunk_paragraphs(ps, titles)
    write_source(
        "teses-sobre-feuerbach",
        "Teses sobre Feuerbach",
        "Thesen über Feuerbach",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        url,
        sections,
    )


def build_marx_manifesto():
    base = "http://www.zeno.org/Philosophie/M/Marx,+Karl/Manifest+der+kommunistischen+Partei/Manifest+der+kommunistischen+Partei"
    c3_base = f"{base}/III.+Sozialistische+und+kommunistische+Literatur"
    c3_leaves = [
        ("c3_1a", f"{c3_base}/1.+Der+reaktion%C3%A4re+Sozialismus/a)+Der+feudale+Sozialismus"),
        ("c3_1b", f"{c3_base}/1.+Der+reaktion%C3%A4re+Sozialismus/b)+Kleinb%C3%BCrgerlicher+Sozialismus"),
        ("c3_1c", f"{c3_base}/1.+Der+reaktion%C3%A4re+Sozialismus/c)+Der+deutsche+oder+der+%C2%BBwahre%C2%AB+Sozialismus"),
        ("c3_2", f"{c3_base}/2.+Der+konservative+oder+Bourgeoissozialismus"),
        ("c3_3", f"{c3_base}/3.+Der+kritisch-utopistische+Sozialismus+und+Kommunismus"),
    ]
    cap3_ps = []
    for k, u in c3_leaves:
        cap3_ps.extend(zeno_paras(u, f"zeno_marx_manifest_{k}.html"))

    sections = [
        {"id": "cap-1", "title": "I. Burgueses e Proletários", "originalTitle": "I. Bourgeois und Proletarier", "paragraphs": zeno_paras(f"{base}/I.+Bourgeois+und+Proletarier", "zeno_marx_manifest_cap-1.html")},
        {"id": "cap-2", "title": "II. Proletários e Comunistas", "originalTitle": "II. Proletarier und Kommunisten", "paragraphs": zeno_paras(f"{base}/II.+Proletarier+und+Kommunisten", "zeno_marx_manifest_cap-2.html")},
        {"id": "cap-3", "title": "III. Literatura Socialista e Comunista", "originalTitle": "III. Sozialistische und kommunistische Literatur", "paragraphs": cap3_ps},
        {"id": "cap-4", "title": "IV. Posição diante dos Partidos de Oposição", "originalTitle": "IV. Stellung der Kommunisten zu den verschiedenen oppositionellen Parteien", "paragraphs": zeno_paras(f"{base}/IV.+Stellung+der+Kommunisten+zu+den+verschiedenen+oppositionellen+Parteien", "zeno_marx_manifest_cap-4.html")},
    ]
    write_source(
        "manifesto-comunista",
        "Manifesto Comunista",
        "Manifest der kommunistischen Partei",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        "http://www.zeno.org/Philosophie/M/Marx,+Karl/Manifest+der+kommunistischen+Partei",
        sections,
    )


def build_marx_1844():
    base = "http://www.zeno.org/Philosophie/M/Marx,+Karl/%C3%96konomisch-philosophische+Manuskripte+aus+dem+Jahre+1844"
    pages = [
        ("vorrede", "Prefácio", "Vorrede", f"{base}/Vorrede"),
        ("m1-arbeitslohn", "1º Manuscrito — Salário, Lucro e Renda", "1. Manuskript — Arbeitslohn", f"{base}/%5B1.+Manuskript%5D/Arbeitslohn"),
        ("m1-entfremdung", "1º Manuscrito — Trabalho Estranhado (Alienado)", "1. Manuskript — Die entfremdete Arbeit", f"{base}/%5B1.+Manuskript%5D/Die+entfremdete+Arbeit"),
        ("m2-eigentum", "2º Manuscrito — Relação da Propriedade Privada", "2. Manuskript — Das Verhältnis des Privateigentums", f"{base}/%5B2.+Manuskript%5D/%5BDas+Verh%C3%A4ltnis+des+Privateigentums%5D"),
        ("m3-arbeit-komm", "3º Manuscrito — Propriedade Privada e Comunismo", "3. Manuskript — Privateigentum und Kommunismus", f"{base}/%5B3.+Manuskript%5D/%5BPrivateigentum+und+Kommunismus%5D"),
        ("m3-beduerfnis-geld", "3º Manuscrito — Carência, Produção e Dinheiro", "3. Manuskript — Geld", f"{base}/%5B3.+Manuskript%5D/%5BGeld%5D"),
        ("m3-hegel", "3º Manuscrito — Crítica da Dialética de Hegel", "3. Manuskript — Kritik der Hegelschen Dialektik", f"{base}/%5B3.+Manuskript%5D/%5BKritik+der+Hegelschen+Dialektik+und+Philosophie+%C3%BCberhaupt%5D"),
    ]
    def clean_mega(p: str) -> str:
        p = re.sub(r"\.{0,3}\|\|[IVXLCDM]+\|\s*", "", p)
        p = re.sub(r"(?<=[a-zäöüß.,;:])A\d+\b", "", p)
        return re.sub(r"\s+", " ", p).strip()

    sections = []
    for sid, tpt, torig, url in pages:
        ps = [cp for cp in (clean_mega(p) for p in zeno_paras(url, f"zeno_marx_1844_{sid}.html")) if cp]
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "manuscritos-1844",
        "Manuscritos Econômico-Filosóficos de 1844",
        "Ökonomisch-philosophische Manuskripte aus dem Jahre 1844",
        "de",
        "Zeno.org (Original em Alemão)",
        "Domínio Público · Zeno.org",
        base,
        sections,
    )


# ---------------------------------------------------------------------------
# 2. SØREN KIERKEGAARD (Archive.org DA + Zeno.org DE)
# ---------------------------------------------------------------------------
def clean_djvu_block(block: str) -> list[str]:
    # Strip trailing Google/UC Berkeley library slip if present
    for cut in (
        "FOURTEEN DAY USE",
        "RETURN TO DESK",
        "RETURN TO THE CIRCULATION",
        "LOAN DEPT.",
        "UNIVERSITY OF CALIFORNIA",
        "U. C. BERKELEY LIBRARIES",
        "General Library",
    ):
        if cut in block:
            block = block.split(cut, 1)[0]
    # Rejoin hyphenated line breaks and collapse lines inside paragraphs
    block = re.sub(r"-\s*\n\s*", "", block)
    out = []
    for raw_p in re.split(r"\n\s*\n+", block):
        t = re.sub(r"\s+", " ", raw_p).replace("\ufffd", "").strip()
        if len(t) < 25:
            continue
        # Skip standalone page numbers / running headers
        if re.fullmatch(r"[\d\sIVX.\-–—,*]+", t):
            continue
        if re.fullmatch(r"(?:Problema\s+[IlT1]+|Forord|Stemning|Epilog|Lovtale over Abraham)\.?", t, flags=re.I):
            continue
        out.extend(split_long(t))
    return out


def build_kierkegaard_frygt():
    url = "https://archive.org/download/frygtogbvendial00kiergoog/frygtogbvendial00kiergoog_djvu.txt"
    txt = fetch_bytes(url, "kierk_frygt.txt").decode("utf-8", errors="replace")
    marks = [
        ("forord", "Prefácio", "Forord", re.search(r"\bForord\.", txt).start()),
        ("stemning", "Afinação (Prelúdio)", "Stemning", re.search(r"\bStemning\.", txt).start()),
        ("lovtale", "Elogio de Abraão", "Lovtale over Abraham", re.search(r"\bLovtale over Abraham\.", txt).start()),
        ("problema-1", "Problema I — Suspensão Teleológica do Ético", "Problema I", re.search(r"Problema I\.", txt).start()),
        ("problema-2", "Problema II — Dever Absoluto para com Deus", "Problema II", re.search(r"Problema Il\.", txt).start()),
        ("problema-3", "Problema III — O Silêncio de Abraão", "Problema III", re.search(r"Problema ITI\.", txt).start()),
        ("epilog", "Epílogo", "Epilog", re.search(r"\bEpilog\.", txt).start()),
    ]
    sections = []
    for i, (sid, tpt, torig, st) in enumerate(marks):
        en = marks[i + 1][3] if i + 1 < len(marks) else len(txt)
        ps = clean_djvu_block(txt[st:en])
        sections.append({"id": sid, "title": tpt, "originalTitle": torig, "paragraphs": ps})
    write_source(
        "temor-e-tremor",
        "Temor e Tremor",
        "Frygt og Bæven",
        "da",
        "Archive.org (Original em Dinamarquês · 1843)",
        "Domínio Público · Archive.org",
        "https://archive.org/details/frygtogbvendial00kiergoog",
        sections,
    )


def build_kierkegaard_entweder():
    base = "http://www.zeno.org/Philosophie/M/Kierkegaard,+S%C3%B8ren/Entweder-Oder"
    erot_base = f"{base}/Erster+Teil/Die+unmittelbar-erotischen+Stadien+oder+das+Musikalisch-Erotische"
    erot_leaves = [
        ("e1", f"{erot_base}/Nichtssagende+Einleitung"),
        ("e2", f"{erot_base}/Erstes+Stadium"),
        ("e3", f"{erot_base}/Zweites+Stadium"),
        ("e4", f"{erot_base}/Drittes+Stadium"),
        ("e5", f"{erot_base}/1.+Sinnliche+Genialit%C3%A4t,+als+die+verf%C3%BChrerische"),
        ("e6", f"{erot_base}/2.+Andre+Bearbeitungen+des+Don+Juan,+in+bezug+auf+die+musikalische+Auffassung+beurteilt"),
        ("e7", f"{erot_base}/3.+Der+innere+musikalische+Bau+der+Oper"),
        ("e8", f"{erot_base}/Nichtsagendes+Nachspiel"),
    ]
    erot_ps = []
    for k, u in erot_leaves:
        erot_ps.extend(zeno_paras(u, f"zeno_kierk_eo_erot_{k}.html"))

    ult_ps = zeno_paras(f"{base}/Zweiter+Teil/Ultimatum", "zeno_kierk_eo_p2-ultimatum_alt.html")
    ult_ps.extend(
        zeno_paras(
            f"{base}/Zweiter+Teil/Das+Erbauliche+des+Gedankens,+da%C3%9F+wir+vor+Gott+immer+unrecht+haben",
            "zeno_kierk_eo_p2-ultimatum_sermon.html",
        )
    )

    sections = [
        {"id": "p1-diapsalmata", "title": "Parte I — Diapsalmata (Aforismos Estéticos)", "originalTitle": "Erster Teil — Diapsalmata", "paragraphs": zeno_paras(f"{base}/Erster+Teil/Diapsalmata", "zeno_kierk_eo_p1-diapsalmata.html")},
        {"id": "p1-erotisch", "title": "Parte I — Estádios Imediato-Eróticos (Don Giovanni)", "originalTitle": "Erster Teil — Die unmittelbar-erotischen Stadien", "paragraphs": erot_ps},
        {"id": "p1-tragisch", "title": "Parte I — O Trágico Antigo e o Moderno", "originalTitle": "Erster Teil — Antik-Tragisches", "paragraphs": zeno_paras(f"{base}/Erster+Teil/Der+Reflex+des+Antik-Tragischen+in+dem+Modern-Tragischen", "zeno_kierk_eo_p1-tragisch.html")},
        {"id": "p1-unglueck", "title": "Parte I — Rotação de Culturas", "originalTitle": "Erster Teil — Die Wechsel-Wirtschaft", "paragraphs": zeno_paras(f"{base}/Erster+Teil/Die+Wechsel-Wirtschaft", "zeno_kierk_eo_p1-unglueck.html")},
        {"id": "p1-tagebuch", "title": "Parte I — Diário de um Sedutor", "originalTitle": "Erster Teil — Das Tagebuch des Verführers", "paragraphs": zeno_paras(f"{base}/Erster+Teil/Das+Tagebuch+des+Verf%C3%BChrers", "zeno_kierk_eo_p1-tagebuch.html")},
        {"id": "p2-ehe", "title": "Parte II — A Validade Estética do Matrimônio", "originalTitle": "Zweiter Teil — Die ästhetische Gültigkeit der Ehe", "paragraphs": zeno_paras(f"{base}/Zweiter+Teil/Die+%C3%A4sthetische+G%C3%BCltigkeit+der+Ehe", "zeno_kierk_eo_p2-ehe.html")},
        {"id": "p2-gleichgewicht", "title": "Parte II — Equilíbrio entre Estético e Ético", "originalTitle": "Zweiter Teil — Das Gleichgewicht des Ästhetischen und Ethischen", "paragraphs": zeno_paras(f"{base}/Zweiter+Teil/Das+Gleichgewicht+des+%C3%84sthetischen+und+Ethischen+in+der+Entwickelung+der+Pers%C3%B6nlichkeit", "zeno_kierk_eo_p2-gleichgewicht.html")},
        {"id": "p2-ultimatum", "title": "Parte II — Ultimatum", "originalTitle": "Zweiter Teil — Ultimatum", "paragraphs": ult_ps},
    ]
    sections = [s for s in sections if s["paragraphs"]]
    write_source(
        "ou-ou",
        "Ou-Ou (Entweder-Oder)",
        "Entweder-Oder",
        "de",
        "Zeno.org (Tradução Histórica em Alemão · DE)",
        "Domínio Público · Zeno.org",
        base,
        sections,
    )


# ---------------------------------------------------------------------------
# 3. EDMUND HUSSERL (isExcerptOnly: true — trechos canônicos em DE)
# ---------------------------------------------------------------------------
def build_husserl_excerpts():
    write_source(
        "filosofia-como-ciencia-rigorosa",
        "A Filosofia como Ciência Rigorosa",
        "Philosophie als strenge Wissenschaft",
        "de",
        "Trechos canônicos (Logos I, 1911 · DE)",
        "Domínio Público (trechos canônicos · ed. 1911)",
        "https://archive.org/details/philosophiealsst00huss",
        [
            {
                "id": "naturalismo",
                "title": "Crítica ao Naturalismo e ao Psicologismo",
                "originalTitle": "Kritik des Naturalismus",
                "paragraphs": [
                    "Seit ihren ersten Anfängen hat die Philosophie den Anspruch erhoben, strenge Wissenschaft zu sein, und zwar die Wissenschaft, die den höchsten theoretischen Bedürfnissen Genüge leiste und in ethisch-religiöser Hinsicht ein von reinen Vernunftnormen geregeltes Leben ermögliche.",
                    "Der Naturalismus ist eine Folgeerscheinung der Entdeckung der Natur, der Natur im Sinne einer Einheit des räumlich-zeitlichen Seins nach exakten Naturgesetzen.",
                ],
            },
            {
                "id": "coisas-mesmas",
                "title": "Retorno às Coisas Mesmas",
                "originalTitle": "Zu den Sachen selbst",
                "paragraphs": [
                    "Nicht von den Philosophien, sondern von den Sachen und Problemen muß der Antrieb zur Forschung ausgehen.",
                    "Philosophie aber ist ihrem Wesen nach Wissenschaft von den wahren Anfängen, von den Ursprüngen, von den ῥιζώματα πάντων.",
                ],
            },
        ],
    )

    write_source(
        "ideias-fenomenologia",
        "Ideias para uma Fenomenologia Pura (Livro I)",
        "Ideen zu einer reinen Phänomenologie und phänomenologischen Philosophie I",
        "de",
        "Trechos canônicos (Niemeyer, 1913 · DE)",
        "Domínio Público (trechos canônicos · ed. 1913)",
        "https://archive.org/details/ideenzueinerrein00unse",
        [
            {
                "id": "epoche",
                "title": "§32 — A Epoché Fenomenológica",
                "originalTitle": "§32 — Die phänomenologische ἐποχή",
                "paragraphs": [
                    "Wir setzen die zum Wesen der natürlichen Einstellung gehörige Generalthesis außer Aktion, wir setzen alles und jedes, was sie in ontischer Hinsicht umspannt, in Klammern: also diese ganze natürliche Welt, die beständig »für uns da«, »vorhanden« ist, und die immerfort dableiben wird als bewußtseinsmäßige »Wirklichkeit«, wenn es uns auch beliebt, sie einzuklammern.",
                ],
            },
            {
                "id": "noese-noema",
                "title": "§84 — Intencionalidade, Noese e Noema",
                "originalTitle": "§84 — Intentionalität als phänomenologisches Hauptthema",
                "paragraphs": [
                    "Jedes Erlebnis ist Bewußtsein von etwas; Bewußtsein ist seinem Wesen nach intentional.",
                    "In jedem noetischen Momente liegt korrelativ ein noematisches Moment beschlossen: das Vermeinte als solches.",
                ],
            },
        ],
    )


def main():
    build_marx_feuerbach()
    build_marx_manifesto()
    build_marx_1844()
    build_kierkegaard_frygt()
    build_kierkegaard_entweder()
    build_husserl_excerpts()


if __name__ == "__main__":
    main()

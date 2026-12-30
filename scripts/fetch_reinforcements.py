#!/usr/bin/env python3
"""Baixa e estrutura as 6 obras de reforço e pendências (Lote D) em data/sources/<slug>.json:
- poetica (Aristóteles · Perseus tlg0086.tlg034.perseus-grc2.xml · Grego Antigo)
- metafisica (Aristóteles · Perseus tlg0086.tlg025.perseus-grc2.xml · Grego Antigo · 14 Livros)
- duas-novas-ciencias (Galileu · it.wikisource.org · Italiano · 4 Jornadas + prefácios)
- discursos-sobre-tito-livio (Maquiavel · it.wikisource.org · Italiano · 3 Livros)
- fundamentacao-metafisica-costumes (Kant · Zeno.org DE · Alemão · Prefácio + 3 Seções)
- critica-da-faculdade-do-juizo (Kant · Zeno.org DE · Alemão · Introdução + Estética + Teleológica)

Uso:
    python3 -B scripts/fetch_reinforcements.py
"""

from __future__ import annotations

import hashlib
import html as html_mod
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "reinforcements"
OUT = ROOT / "data" / "sources"
ZENO_BASE = "http://www.zeno.org"
UA = "KlughubCodex/1.0 (https://github.com/gguillaux/klughub-codex)"


def fetch_raw(url: str, cache_name: str, sleep_s: float = 0.25, timeout: int = 35) -> bytes:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / cache_name
    if p.exists() and p.stat().st_size > 150:
        return p.read_bytes()
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
            p.write_bytes(raw)
            time.sleep(sleep_s)
            return raw
        except urllib.error.HTTPError as e:
            if e.code in (429, 503, 502) and attempt < 3:
                wait = 3.0 * (attempt + 1)
                print(f"  ⏳ HTTP {e.code} em {url[:70]}…, aguardando {wait:.0f}s")
                time.sleep(wait)
                continue
            raise


def fetch_text(url: str, cache_name: str, sleep_s: float = 0.25, default_enc: str = "utf-8") -> str:
    raw = fetch_raw(url, cache_name, sleep_s=sleep_s)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode(default_enc, errors="replace")


def fetch_ws_html(host: str, title: str, sleep_s: float = 0.35) -> str:
    key = hashlib.sha1(f"{host}:{title}".encode("utf-8")).hexdigest()[:16]
    api = (
        f"https://{host}/w/api.php?action=parse"
        f"&page={urllib.parse.quote(title)}&prop=text&format=json&redirects=1"
    )
    raw = fetch_text(api, f"ws_{key}.json", sleep_s=sleep_s)
    data = json.loads(raw)
    if "error" in data:
        raise RuntimeError(f"Wikisource {host}:{title} -> {data['error']}")
    return data["parse"]["text"]["*"]


def clean_html_text(s: str) -> str:
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<sup[^>]*class=[\"'][^\"']*reference[^\"']*[\"'][^>]*>.*?</sup>", "", s, flags=re.S | re.I)
    s = re.sub(r"<span[^>]*class=[\"'][^\"']*(?:pagenum|numerazionePagina|mw-editsection|noprint|ws-noexport)[^\"']*[\"'][^>]*>.*?</span>", "", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_mod.unescape(s)
    s = re.sub(r"\[\s*(?:p\.\s*)?\d+\s*(?:modifica\s*)?\]", "", s, flags=re.I)
    s = re.sub(r"\[\d+\]", "", s)
    s = re.sub(r"\b\d+\s+modifica\s*\]", "", s, flags=re.I)
    s = s.replace("\u00a0", " ").replace("\ufffd", "")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s


def ws_html_to_paras(html_str: str, min_len: int = 25) -> list[str]:
    html_str = re.sub(r"<table[^>]*class=[\"'][^\"']*(?:navbox|metadata|headertemplate|ws-noexport|intestazione)[^\"']*[\"'][^>]*>.*?</table>", " ", html_str, flags=re.S | re.I)
    html_str = re.sub(r"<div[^>]*class=[\"'][^\"']*(?:toc|printfooter|catlinks|ws-noexport|noprint|navigation|mw-references-wrap|reflist|quality-msg|ws-summary)[^\"']*[\"'][^>]*>.*?</div>", " ", html_str, flags=re.S | re.I)
    # Strip ProofreadPage page-number anchors and edit section spans
    html_str = re.sub(r"<span[^>]*class=[\"'][^\"']*(?:pagenum|numerazionePagina|mw-editsection)[^\"']*[\"'][^>]*>.*?</span>", "", html_str, flags=re.S | re.I)
    blocks = re.findall(r"<p[^>]*>(.*?)</p>", html_str, flags=re.S | re.I)
    paras = []
    for b in blocks:
        t = clean_html_text(b)
        if len(t) < min_len:
            continue
        low = t.lower()
        if any(j in low for j in ("wikisource", "categoria:", "questa pagina è stata", "licenza creative commons", "indice dei capitoli", "<dc:title>", "caricamento da la:", "opt:role=")):
            continue
        if re.match(r"^(?:←|→|«|»|Torna a|Vai a|Capitolo \d+$|Giornata )", t) and len(t) < 60:
            continue
        paras.append(t)
    return paras


def split_long(p: str, max_chars: int = 1900) -> list[str]:
    if len(p) <= max_chars:
        return [p]
    sents = re.split(r"(?<=[.!?;·])\s+", p)
    out, buf = [], ""
    for s in sents:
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


def xml_local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_xml_text(el: ET.Element) -> str:
    parts = []
    def walk(node):
        tag = xml_local(node.tag)
        if tag in ("note", "bibl", "head", "gap", "del"):
            return
        if node.text:
            parts.append(node.text)
        for ch in node:
            walk(ch)
            if ch.tail:
                parts.append(ch.tail)
    walk(el)
    txt = " ".join(parts).replace("\u00a0", " ").replace("\ufffd", "")
    return re.sub(r"\s+", " ", txt).strip()


def save_source(slug, title_pt, title_orig, lang, translator, lic, url, sections):
    # Ensure zero empty sections
    sections = [s for s in sections if s["paragraphs"]]
    wc = sum(len(p.split()) for s in sections for p in s["paragraphs"])
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "titleOriginal": title_orig,
        "language": lang,
        "translator": translator,
        "license": lic,
        "sourceUrl": url,
        "wordCount": wc,
        "sectionCount": len(sections),
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    np = sum(len(s["paragraphs"]) for s in sections)
    print(f"✓ {slug:34s} | {len(sections):2d} seções | {np:4d}p | {wc:7,d} palavras")


# --- 1. Aristóteles: Poética ---
def build_poetica():
    url = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg034/tlg0086.tlg034.perseus-grc2.xml"
    raw = fetch_text(url, "aristotle_poetics.xml")
    root = ET.fromstring(raw)
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    chapters = root.findall(".//t:div[@subtype='chapter']", ns)
    ch_texts = []
    for ch in chapters:
        n = ch.attrib.get("n", "")
        paras = []
        for p in ch.findall(".//t:p", ns):
            t = extract_xml_text(p)
            if len(t) >= 15:
                paras.extend(split_long(t, 1800))
        if not paras:
            t = extract_xml_text(ch)
            if len(t) >= 15:
                paras.extend(split_long(t, 1800))
        ch_texts.append((int(n) if n.isdigit() else len(ch_texts) + 1, paras))

    groups = [
        ("caps-1-5", "Caps. 1–5 — Mímese, Artes Poéticas e Origens da Tragédia", "Περὶ ποιητικῆς · αʹ–εʹ", 1, 5),
        ("caps-6-12", "Caps. 6–12 — Definição da Tragédia, Catarse e Enredo (Mythos)", "Περὶ ποιητικῆς · ςʹ–ιβʹ", 6, 12),
        ("caps-13-18", "Caps. 13–18 — Hamartia, Peripécia, Reconhecimento e Emoção", "Περὶ ποιητικῆς · ιγʹ–ιηʹ", 13, 18),
        ("caps-19-26", "Caps. 19–26 — Pensamento, Elocução e Epopeia vs. Tragédia", "Περὶ ποιητικῆς · ιθʹ–κςʹ", 19, 26),
    ]
    sections = []
    for sid, title, orig, a, b in groups:
        ps = []
        for num, chps in ch_texts:
            if a <= num <= b:
                if chps:
                    chps = [f"[{num}] " + chps[0]] + chps[1:]
                ps.extend(chps)
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "poetica",
        "Poética",
        "Περὶ ποιητικῆς",
        "grc",
        "R. Kassel / Perseus Digital Library",
        "CC BY-SA 4.0 · Perseus Digital Library",
        url,
        sections,
    )


# --- 2. Aristóteles: Metafísica ---
def build_metafisica():
    url = "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg025/tlg0086.tlg025.perseus-grc2.xml"
    raw = fetch_text(url, "aristotle_metaphysics.xml")
    root = ET.fromstring(raw)
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    book_meta = {
        "1": ("livro-a", "Livro I (Α) — Todos os Homens Desejam Saber", "Τὰ μετὰ τὰ φυσικά · Α"),
        "2": ("livro-alpha-el", "Livro II (α) — Verdade e Limites da Investigação", "Τὰ μετὰ τὰ φυσικά · α"),
        "3": ("livro-b", "Livro III (Β) — As Grandes Aporias da Filosofia Primeira", "Τὰ μετὰ τὰ φυσικά · Β"),
        "4": ("livro-gamma", "Livro IV (Γ) — O Ser enquanto Ser e a Não-Contradição", "Τὰ μετὰ τὰ φυσικά · Γ"),
        "5": ("livro-delta", "Livro V (Δ) — Léxico dos Termos Filosóficos", "Τὰ μετὰ τὰ φυσικά · Δ"),
        "6": ("livro-epsilon", "Livro VI (Ε) — As Três Ciências Teóricas", "Τὰ μετὰ τὰ φυσικά · Ε"),
        "7": ("livro-zeta", "Livro VII (Ζ) — Substância (Ousía), Forma e Essência", "Τὰ μετὰ τὰ φυσικά · Ζ"),
        "8": ("livro-eta", "Livro VIII (Η) — Matéria, Forma e Substâncias Sensíveis", "Τὰ μετὰ τὰ φυσικά · Η"),
        "9": ("livro-theta", "Livro IX (Θ) — Potência (Dýnamis) e Ato (Enérgeia)", "Τὰ μετὰ τὰ φυσικά · Θ"),
        "10": ("livro-iota", "Livro X (Ι) — Unidade, Multiplicidade e Contrariedade", "Τὰ μετὰ τὰ φυσικά · Ι"),
        "11": ("livro-kappa", "Livro XI (Κ) — Recapitulação e Movimento", "Τὰ μετὰ τὰ φυσικά · Κ"),
        "12": ("livro-lambda", "Livro XII (Λ) — O Primeiro Motor Imóvel", "Τὰ μετὰ τὰ φυσικά · Λ"),
        "13": ("livro-mu", "Livro XIII (Μ) — Crítica aos Objetos Matemáticos e Ideias", "Τὰ μετὰ τὰ φυσικά · Μ"),
        "14": ("livro-nu", "Livro XIV (Ν) — Princípios, Números e Bem", "Τὰ μετὰ τὰ φυσικά · Ν"),
    }
    sections = []
    for bk in root.findall(".//t:div[@subtype='book']", ns):
        n = bk.attrib.get("n", "")
        sid, title, orig = book_meta.get(n, (f"livro-{n}", f"Livro {n}", f"Βιβλίον {n}"))
        ps = []
        sub_secs = bk.findall(".//t:div[@subtype='section']", ns)
        if sub_secs:
            for sc in sub_secs:
                sn = sc.attrib.get("n", "")
                p_list = sc.findall(".//t:p", ns)
                if p_list:
                    first = True
                    for p in p_list:
                        t = extract_xml_text(p)
                        if len(t) >= 15:
                            if first and sn:
                                t = f"[{sn}] {t}"
                                first = False
                            ps.extend(split_long(t, 1850))
                else:
                    t = extract_xml_text(sc)
                    if len(t) >= 15:
                        if sn:
                            t = f"[{sn}] {t}"
                        ps.extend(split_long(t, 1850))
        else:
            for p in bk.findall(".//t:p", ns):
                t = extract_xml_text(p)
                if len(t) >= 15:
                    ps.extend(split_long(t, 1850))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "metafisica",
        "Metafísica",
        "Τὰ μετὰ τὰ φυσικά",
        "grc",
        "W. D. Ross / Perseus Digital Library",
        "CC BY-SA 4.0 · Perseus Digital Library",
        url,
        sections,
    )


# --- 3. Galileu: Duas Novas Ciências (Edizione Nazionale Favaro) ---
def build_duas_novas_ciencias():
    base = "Discorsi_e_dimostrazioni_matematiche_intorno_a_due_nuove_scienze_(Favaro)"
    pages = [
        ("giornata-1", "Primeira Jornada — Resistência dos Sólidos e Vácuo", "Giornata prima", [
            f"{base}/Lettera_dedicatoria",
            f"{base}/Lo_stampatore_a_i_lettori",
            f"{base}/Scienzia_nuova_prima,_intorno_alla_resistenza_de_i_corpi_solidi_all'essere_spezzati._Giornata_prima",
        ]),
        ("giornata-2", "Segunda Jornada — Causa da Coerência e Alavancas", "Giornata seconda", [
            f"{base}/Qual_potesse_esser_la_causa_di_tal_coerenza._Giornata_seconda",
        ]),
        ("giornata-3", "Terceira Jornada — Movimento Uniforme e Queda Acelerada", "Giornata terza", [
            f"{base}/Scienzia_nuova_altra,_de_i_movimenti_locali,_cioè_dell'equabile,_del_naturalmente_accelerato._Giornata_terza",
        ]),
        ("giornata-4", "Quarta Jornada — Movimento dos Projéteis e Parábola", "Giornata quarta", [
            f"{base}/Del_violento,_o_vero_de_i_proietti._Giornata_quarta",
        ]),
    ]
    sections = []
    for sid, title, orig, ptitles in pages:
        ps = []
        for pt in ptitles:
            h = fetch_ws_html("it.wikisource.org", pt, sleep_s=0.45)
            for p in ws_html_to_paras(h, min_len=25):
                ps.extend(split_long(p, 1900))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "duas-novas-ciencias",
        "Duas Novas Ciências",
        "Discorsi e dimostrazioni matematiche intorno a due nuove scienze",
        "it",
        "Edizione Nazionale (Antonio Favaro) · Wikisource IT",
        "Domínio Público · Wikisource IT (Favaro)",
        f"https://it.wikisource.org/wiki/{base}",
        sections,
    )


# --- 4. Maquiavel: Discursos sobre a Primeira Década de Tito Lívio ---
def build_discursos_tito_livio():
    base = "Discorsi_sopra_la_prima_Deca_di_Tito_Livio"
    idx_html = fetch_ws_html("it.wikisource.org", base, sleep_s=0.4)
    # Capture all subpage links in order
    all_links = []
    for m in re.finditer(r'href="/wiki/(' + re.escape(base) + r'/[^"#]+)"', idx_html):
        t = urllib.parse.unquote(m.group(1))
        if t not in all_links:
            all_links.append(t)

    def sort_key(t):
        m = re.search(r"/Capitolo_(\d+)$", t)
        if m:
            return (1, int(m.group(1)))
        if t.endswith("/Introduzione") or t.endswith("/Dedica"):
            return (0, 0)
        return (2, 0)

    books = [
        ("livro-1", "Livro I — Fundação, Religião Civil e Conflito na República", "Libro primo", "/Libro_primo/"),
        ("livro-2", "Livro II — Expansão, Exército e Fortuna de Roma", "Libro secondo", "/Libro_secondo/"),
        ("livro-3", "Livro III — Exemplos, Renovações e Virtù dos Cidadãos", "Libro terzo", "/Libro_terzo/"),
    ]
    sections = []
    for sid, title, orig, marker in books:
        sub = [l for l in all_links if marker in l]
        sub.sort(key=sort_key)
        if sid == "livro-1" and f"{base}/Dedica" in all_links:
            sub = [f"{base}/Dedica"] + sub
        print(f"  → Maquiavel {sid}: {len(sub)} capítulos")
        ps = []
        for l in sub:
            h = fetch_ws_html("it.wikisource.org", l, sleep_s=0.22)
            ch_ps = ws_html_to_paras(h, min_len=25)
            # Clean trailing editorial headers
            ch_name = l.split("/")[-1].replace("_", " ")
            if ch_ps:
                ch_ps[0] = f"[{ch_name}] {ch_ps[0]}"
                for p in ch_ps:
                    ps.extend(split_long(p, 1900))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "discursos-sobre-tito-livio",
        "Discursos sobre a Primeira Década de Tito Lívio",
        "Discorsi sopra la prima Deca di Tito Livio",
        "it",
        "Wikisource IT (Domínio Público)",
        "Domínio Público · Wikisource IT",
        f"https://it.wikisource.org/wiki/{base}",
        sections,
    )


# --- Zeno.org DE scraper (reutilizando padrão de fetch_hermeneutics.py) ---
class ZenoParagraphExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self._skip_stack: list[str] = []
        self._in_p = False
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())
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
                    if self._skip_stack.pop() == tag:
                        break
            return
        if tag in ("p", "h2", "h3", "h4") and self._in_p:
            self._flush()

    def handle_data(self, data: str) -> None:
        if not self._skip_stack and self._in_p:
            self._buf.append(data)

    def _flush(self) -> None:
        if not self._in_p:
            return
        text = html_mod.unescape("".join(self._buf)).replace("\u00a0", " ")
        text = re.sub(r"\[\d+\]", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"\s+([,.;:!?])", r"\1", text)
        low = text.lower()
        if len(text) >= 25 and not any(
            j in low for j in ("zeno.org", "impressum", "datenschutz", "cookies", "volltextsuche", "directmedia", "vorwärts >>", "<< zurück", "inhaltsverzeichnis", "quelle:")
        ):
            self.paragraphs.append(text)
        self._in_p = False
        self._buf = []


def fetch_zeno_html(path_or_url: str) -> str:
    url = path_or_url if path_or_url.startswith("http") else ZENO_BASE + path_or_url
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    return fetch_text(url, f"zeno_{key}.html", sleep_s=0.22, default_enc="cp1252")


def extract_zeno_body_and_children(path: str) -> tuple[list[str], list[str]]:
    h = fetch_zeno_html(path)
    m = re.search(r'<div[^>]*class="[^"]*zenoCOMain[^"]*"[^>]*>(.*?)</div>\s*(?:<div[^>]*class="[^"]*zenoCOFoot|<div[^>]*id="zenoCOFoot)', h, re.S)
    chunk = m.group(1) if m else h
    ext = ZenoParagraphExtractor()
    ext.feed(chunk)
    children = []
    for mm in re.finditer(r'href="(' + re.escape(path) + r'/[^"#]+)"', chunk):
        u = html_mod.unescape(mm.group(1))
        if u not in children and "Fu%C3%9Fnoten" not in u and "Fussnoten" not in u:
            children.append(u)
    return ext.paragraphs, children


def collect_zeno_tree(path: str, seen_paths: set[str], seen_paras: set[str], max_depth: int = 3) -> list[str]:
    if path in seen_paths or max_depth < 0:
        return []
    seen_paths.add(path)
    paras, children = extract_zeno_body_and_children(path)
    out = []
    for p in paras:
        k = p[:160]
        if k not in seen_paras:
            seen_paras.add(k)
            out.extend(split_long(p, 1900))
    for ch in children:
        out.extend(collect_zeno_tree(ch, seen_paths, seen_paras, max_depth - 1))
    return out


# --- 5. Kant: Fundamentação da Metafísica dos Costumes ---
def build_kant_grundlegung():
    base = "/Philosophie/M/Kant,+Immanuel/Grundlegung+zur+Metaphysik+der+Sitten"
    parts = [
        ("prefacio", "Prefácio — Filosofia Pura e Dever", "Vorrede",
         f"{base}/Vorrede"),
        ("secao-1", "Seção I — Boa Vontade e Dever Comum", "Erster Abschnitt",
         f"{base}/Erster+Abschnitt%3A+%C3%9Cbergang+von+der+gemeinen+sittlichen+Vernunfterkenntnis+zur+philosophischen"),
        ("secao-2", "Seção II — O Imperativo Categórico e a Autonomia", "Zweiter Abschnitt",
         f"{base}/Zweiter+Abschnitt%3A+%C3%9Cbergang+von+der+popul%C3%A4ren+sittlichen+Weltweisheit+zur+Metaphysik+der+Sitten"),
        ("secao-3", "Seção III — Liberdade e Limite da Razão Prática", "Dritter Abschnitt",
         f"{base}/Dritter+Abschnitt%3A+%C3%9Cbergang+von+der+Metaphysik+der+Sitten+zur+Kritik+der+reinen+praktischen+Vernunft"),
    ]
    seen_paths: set[str] = set()
    seen_paras: set[str] = set()
    sections = []
    for sid, title, orig, p in parts:
        ps = collect_zeno_tree(p, seen_paths, seen_paras, max_depth=2)
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "fundamentacao-metafisica-costumes",
        "Fundamentação da Metafísica dos Costumes",
        "Grundlegung zur Metaphysik der Sitten",
        "de",
        "Zeno.org DE (Domínio Público)",
        "Domínio Público · Zeno.org DE",
        ZENO_BASE + base,
        sections,
    )


# --- 6. Kant: Crítica da Faculdade do Juízo ---
def build_kant_kdu():
    base = "/Philosophie/M/Kant,+Immanuel/Kritik+der+Urteilskraft"
    parts = [
        ("prefacio-intro", "Prefácio e Introdução — O Elo entre Natureza e Liberdade", "Vorrede & Einleitung", [
            f"{base}/Vorrede",
            f"{base}/Einleitung",
        ]),
        ("analitica-estetica", "Parte I, Seção I — Analítica do Belo e do Sublime", "Analytik der ästhetischen Urteilskraft", [
            f"{base}/Erster+Teil.+Kritik+der+%C3%A4sthetischen+Urteilskraft/Erster+Abschnitt.+Analytik+der+%C3%A4sthetischen+Urteilskraft",
        ]),
        ("dialetica-estetica", "Parte I, Seção II — Dialética da Faculdade Estética do Juízo", "Dialektik der ästhetischen Urteilskraft", [
            f"{base}/Erster+Teil.+Kritik+der+%C3%A4sthetischen+Urteilskraft/Zweiter+Abschnitt.+Die+Dialektik+der+%C3%A4sthetischen+Urteilskraft",
        ]),
        ("analitica-teleologica", "Parte II, Divisão I — Analítica da Faculdade Teleológica", "Analytik der teleologischen Urteilskraft", [
            f"{base}/Zweiter+Teil.+Kritik+der+teleologischen+Urteilskraft/Erste+Abteilung.+Analytik+der+teleologischen+Urteilskraft",
        ]),
        ("dialetica-teleologica", "Parte II, Divisão II — Dialética da Faculdade Teleológica", "Dialektik der teleologischen Urteilskraft", [
            f"{base}/Zweiter+Teil.+Kritik+der+teleologischen+Urteilskraft/Zweite+Abteilung.+Dialektik+der+teleologischen+Urteilskraft",
        ]),
        ("metodologia-teleologica", "Parte II, Apêndice — Metodologia do Juízo Teleológico", "Methodenlehre der teleologischen Urteilskraft", [
            f"{base}/Zweiter+Teil.+Kritik+der+teleologischen+Urteilskraft/Anhang.+Methodenlehre+der+teleologischen+Urteilskraft",
        ]),
    ]
    seen_paths: set[str] = set()
    seen_paras: set[str] = set()
    sections = []
    for sid, title, orig, plist in parts:
        ps = []
        for p in plist:
            ps.extend(collect_zeno_tree(p, seen_paths, seen_paras, max_depth=3))
        sections.append({"id": sid, "title": title, "originalTitle": orig, "paragraphs": ps})
    save_source(
        "critica-da-faculdade-do-juizo",
        "Crítica da Faculdade do Juízo",
        "Kritik der Urteilskraft",
        "de",
        "Zeno.org DE (Domínio Público)",
        "Domínio Público · Zeno.org DE",
        ZENO_BASE + base,
        sections,
    )


def main():
    print("→ Buscando 6 obras de reforço (Lote D)…")
    build_poetica()
    build_metafisica()
    build_duas_novas_ciencias()
    build_discursos_tito_livio()
    build_kant_grundlegung()
    build_kant_kdu()


if __name__ == "__main__":
    main()

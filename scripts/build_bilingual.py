#!/usr/bin/env python3
"""Gera edições bilíngues comentadas em data/bilingual/<slug>.json combinando:
- original: Grego Antigo politônico (John Burnet / Oxford Classical Texts via Perseus Digital Library / classicaholic/Plato, CC BY-SA 4.0)
- pt: tradução didática por IA para PT-BR
- english: referência em domínio público de Benjamin Jowett (data/sources/<slug>.json)
"""

from __future__ import annotations

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"
CACHE_DIR = ROOT / ".cache" / "perseus"

PERSEUS_FILES = {
    "apologia-de-socrates": "tlg0059.tlg002.perseus-grc2.xml",
    "o-banquete": "tlg0059.tlg011.perseus-grc2.xml",
    "fedro": "tlg0059.tlg012.perseus-grc2.xml",
    "a-republica": "tlg0059.tlg030.perseus-grc2.xml",
}

_GREEK_CACHE: dict[str, str] = {}
_EN_CACHE: dict[str, dict] = {}


def load_greek_full_text(slug: str) -> str:
    if slug in _GREEK_CACHE:
        return _GREEK_CACHE[slug]

    fname = PERSEUS_FILES[slug]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    xml_path = CACHE_DIR / fname
    if not xml_path.exists():
        url = f"https://raw.githubusercontent.com/classicaholic/Plato/main/xml/{fname}"
        req = urllib.request.Request(url, headers={"User-Agent": "KlughubCodex/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            xml_path.write_bytes(resp.read())

    root = ET.parse(xml_path).getroot()
    body = root.find(".//{http://www.tei-c.org/ns/1.0}body")
    if body is None:
        raise ValueError(f"<body> não encontrado em {fname}")

    parts: list[str] = []

    def walk(elem: ET.Element) -> None:
        tag = elem.tag.split("}")[-1]
        if tag in ("note", "head", "bibl"):
            return
        if elem.text and tag != "label":
            parts.append(elem.text)
        for child in elem:
            walk(child)
            if child.tail:
                parts.append(child.tail)

    walk(body)
    full = re.sub(r"\s+", " ", " ".join(parts)).strip()
    _GREEK_CACHE[slug] = full
    return full


def slice_greek(slug: str, start_anchor: str, end_anchor: str) -> str:
    text = load_greek_full_text(slug)
    i1 = text.find(start_anchor)
    if i1 == -1:
        raise ValueError(f"[{slug}] Âncora inicial não encontrada: {start_anchor!r}")
    i2 = text.find(end_anchor, i1)
    if i2 == -1:
        raise ValueError(f"[{slug}] Âncora final não encontrada após início: {end_anchor!r}")
    excerpt = text[i1 : i2 + len(end_anchor)].strip()
    # Normaliza espaços antes de pontuação grega
    excerpt = re.sub(r"\s+([,.;:·])", r"\1", excerpt)
    return excerpt


def mirror_paragraph_breaks(text: str, reference_pt: str) -> str:
    """Espelha a quantidade aproximada de quebras de parágrafo (\\n\\n) de `reference_pt` em `text`,
    quebrando apenas em fronteiras naturais de frase e preservando 100% dos caracteres originais."""
    flat = re.sub(r"\s+", " ", (text or "").strip())
    if not flat:
        return flat
    pt_paras = [p.strip() for p in re.split(r"\n{2,}", (reference_pt or "").strip()) if p.strip()]
    k = len(pt_paras)
    if k <= 1 or "\n\n" in (text or ""):
        return text

    candidates = [m.start() + 1 for m in re.finditer(r"(?:\.|;|\?|!|·|…)\s+", flat)]
    candidates = [c for c in candidates if 40 <= c <= len(flat) - 40]
    if not candidates:
        return flat

    total_pt = sum(len(p) for p in pt_paras)
    targets = []
    cum = 0
    for p in pt_paras[:-1]:
        cum += len(p)
        targets.append(int(round(len(flat) * (cum / total_pt))))

    chosen: list[int] = []
    min_pos = 0
    for t in targets:
        avail = [c for c in candidates if c >= min_pos + 40]
        if not avail:
            break
        best = min(avail, key=lambda c: abs(c - t))
        chosen.append(best)
        min_pos = best

    if not chosen:
        return flat

    chunks = []
    prev = 0
    for cut in chosen:
        chunks.append(flat[prev:cut].strip())
        prev = cut
    chunks.append(flat[prev:].strip())
    result = "\n\n".join(c for c in chunks if c)
    assert re.sub(r"\s+", " ", result) == flat, "Quebra de parágrafo alterou o texto original!"
    return result


def validate_completeness(data: dict) -> None:
    slug = data["slug"]
    for sec in data["sections"]:
        for i, pair in enumerate(sec["pairs"]):
            lo = len(pair["original"])
            lp = len(pair["pt"])
            if lo < 60:
                continue
            ratio = lp / lo
            if not (0.80 <= ratio <= 1.65):
                raise AssertionError(
                    f"[{slug}/{sec['id']}#{i}] Proporção fora da faixa integral: "
                    f"orig={lo}, pt={lp}, ratio={ratio:.2f}"
                )


def load_en_para(slug: str, sec_id: str, idx: int) -> str:
    if slug not in _EN_CACHE:
        _EN_CACHE[slug] = json.loads((SOURCES_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    sec = next(s for s in _EN_CACHE[slug]["sections"] if s["id"] == sec_id)
    return sec["paragraphs"][idx]


# Âncoras exatas (start_anchor, end_anchor) em Grego Antigo politônico alinhadas a cada par em data/bilingual/<slug>.json
GREEK_ANCHORS: dict[str, dict[str, list[tuple[str, str]]]] = {
    "apologia-de-socrates": {
        "abertura": [
            (
                "ὅτι μὲν ὑμεῖς, ὦ ἄνδρες Ἀθηναῖοι, πεπόνθατε ὑπὸ τῶν ἐμῶν κατηγόρων",
                "ῥήτορος δὲ τἀληθῆ λέγειν.",
            )
        ],
        "oraculo-delfos": [
            (
                "ὑπολάβοι ἂν οὖν τις ὑμῶν ἴσως· ἀλλʼ, ὦ Σώκρατες, τὸ σὸν τί ἐστι πρᾶγμα;",
                "ὁ ἀδελφὸς ὑμῖν αὐτοῦ οὑτοσὶ μαρτυρήσει, ἐπειδὴ ἐκεῖνος τετελεύτηκεν.",
            ),
            (
                "σκέψασθε δὴ ὧν ἕνεκα ταῦτα λέγω· μέλλω γὰρ ὑμᾶς διδάξειν",
                "ὅτι ἃ μὴ οἶδα οὐδὲ οἴομαι εἰδέναι.",
            ),
        ],
        "interrogatorio-meleto": [
            (
                "καί μοι δεῦρο, ὦ Μέλητε, εἰπέ· ἄλλο τι ἢ περὶ πλείστου ποιῇ ὅπως ὡς βέλτιστοι οἱ νεώτεροι ἔσονται;",
                "ὅπως ὡς βέλτιστοι οἱ νεώτεροι ἔσονται;",
            ),
            ("ἔγωγε.", "ἔγωγε."),
            (
                "ἴθι δή νυν εἰπὲ τούτοις, τίς αὐτοὺς βελτίους ποιεῖ;",
                "ἀλλʼ εἰπέ, ὠγαθέ, τίς αὐτοὺς ἀμείνους ποιεῖ;",
            ),
            ("οἱ νόμοι.", "οἱ νόμοι."),
            (
                "ἀλλʼ οὐ τοῦτο ἐρωτῶ, ὦ βέλτιστε, ἀλλὰ τίς ἄνθρωπος",
                "ὅστις πρῶτον καὶ αὐτὸ τοῦτο οἶδε, τοὺς νόμους;",
            ),
        ],
        "tavao-de-atenas": [
            (
                "νῦν οὖν, ὦ ἄνδρες Ἀθηναῖοι, πολλοῦ δέω ἐγὼ ὑπὲρ ἐμαυτοῦ ἀπολογεῖσθαι",
                "τὸν μάρτυρα ὡς ἀληθῆ λέγω, τὴν πενίαν.",
            ),
            (
                "ἴσως ἂν οὖν δόξειεν ἄτοπον εἶναι, ὅτι δὴ ἐγὼ ἰδίᾳ μὲν ταῦτα συμβουλεύω",
                "ἰδιωτεύειν ἀλλὰ μὴ δημοσιεύειν.",
            ),
        ],
        "vida-nao-examinada": [
            (
                "ἴσως οὖν ἄν τις εἴποι· σιγῶν δὲ καὶ ἡσυχίαν ἄγων, ὦ Σώκρατες",
                "ἐγγυηταὶ δὲ ὑμῖν ἔσονται τοῦ ἀργυρίου οὗτοι ἀξιόχρεῳ.",
            )
        ],
        "despedida": [
            (
                "ἀλλὰ καὶ ὑμᾶς χρή, ὦ ἄνδρες δικασταί, εὐέλπιδας εἶναι πρὸς τὸν θάνατον",
                "τοῦτο αὐτοῖς ἄξιον μέμφεσθαι.",
            ),
            (
                "τοσόνδε μέντοι αὐτῶν δέομαι· τοὺς ὑεῖς μου, ἐπειδὰν ἡβήσωσι",
                "δίκαια πεπονθὼς ἐγὼ ἔσομαι ὑφʼ ὑμῶν αὐτός τε καὶ οἱ ὑεῖς.",
            ),
            (
                "ἀλλὰ γὰρ ἤδη ὥρα ἀπιέναι, ἐμοὶ μὲν ἀποθανουμένῳ",
                "ἄδηλον παντὶ πλὴν ἢ τῷ θεῷ.",
            ),
        ],
    },
    "o-banquete": {
        "fedro-elogio": [
            (
                "πρῶτον μὲν γάρ, ὥσπερ λέγω, ἔφη Φαῖδρον ἀρξάμενον ἐνθένδε ποθὲν λέγειν",
                "ἀλλʼ Ἡσίοδος πρῶτον μὲν Χάος φησὶ γενέσθαι—",
            )
        ],
        "socrates-agatao": [
            (
                "πότερόν ἐστι τοιοῦτος οἷος εἶναί τινος ὁ Ἔρως ἔρως, ἢ οὐδενός;",
                "ὁ Ἔρως ἔρως, ἢ οὐδενός;",
            ),
            ("πάνυ γε", "φάναι τὸν Ἀγάθωνα."),
            (
                "τοῦτο μὲν τοίνυν, εἰπεῖν τὸν Σωκράτη, φύλαξον παρὰ σαυτῷ",
                "ἐπιθυμεῖ αὐτοῦ ἢ οὔ;",
            ),
        ],
        "diotima-poros-penia": [
            (
                "τί οὖν ἄν, ἔφην, εἴη ὁ Ἔρως; θνητός; ἥκιστά γε.",
                "εἷς δὲ τούτων ἐστὶ καὶ ὁ Ἔρως.",
            ),
            (
                "πατρὸς δέ, ἦν δʼ ἐγώ, τίνος ἐστὶ καὶ μητρός;",
                "σοφίας τε αὖ καὶ ἀμαθίας ἐν μέσῳ ἐστίν.",
            ),
            (
                "ἔχει γὰρ ὧδε. θεῶν οὐδεὶς φιλοσοφεῖ",
                "τὸ δέ γε ἐρῶν ἄλλην ἰδέαν τοιαύτην ἔχον, οἵαν ἐγὼ διῆλθον.",
            ),
        ],
        "escada-do-belo": [
            (
                "ὃς γὰρ ἂν μέχρι ἐνταῦθα πρὸς τὰ ἐρωτικὰ παιδαγωγηθῇ",
                "καὶ γνῷ αὐτὸ τελευτῶν ὃ ἔστι καλόν.",
            ),
            (
                "ἐνταῦθα τοῦ βίου, ὦ φίλε Σώκρατες, ἔφη ἡ Μαντινικὴ ξένη",
                "εἴπέρ τῳ ἄλλῳ ἀνθρώπων ἀθανάτῳ καὶ ἐκείνῳ;",
            ),
        ],
        "alcibiades-sileno": [
            (
                "Σωκράτη δʼ ἐγὼ ἐπαινεῖν, ὦ ἄνδρες, οὕτως ἐπιχειρήσω",
                "ἐκπεπληγμένοι ἐσμὲν καὶ κατεχόμεθα.",
            ),
            (
                "ἐγὼ γοῦν, ὦ ἄνδρες, εἰ μὴ ἔμελλον κομιδῇ δόξειν μεθύειν",
                "ὥστε οὐκ ἔχω ὅτι χρήσωμαι τούτῳ τῷ ἀνθρώπῳ.",
            ),
        ],
    },
    "fedro": {
        "margens-ilisso": [
            ("ὦ φίλε Φαῖδρε, ποῖ δὴ καὶ πόθεν;", "ὦ φίλε Φαῖδρε, ποῖ δὴ καὶ πόθεν;"),
            (
                "παρὰ Λυσίου, ὦ Σώκρατες, τοῦ Κεφάλου",
                "φησὶ γὰρ ἀκοπωτέρους εἶναι τῶν ἐν τοῖς δρόμοις.",
            ),
            (
                "καλῶς γάρ, ὦ ἑταῖρε, λέγει. ἀτὰρ Λυσίας ἦν",
                "ἐν ἄστει.",
            ),
            (
                "ναί, παρʼ Ἐπικράτει",
                "ἐν τῇδε τῇ πλησίον τοῦ Ὀλυμπίου οἰκίᾳ τῇ Μορυχίᾳ.",
            ),
        ],
        "imortalidade-alma": [
            (
                "ψυχὴ πᾶσα ἀθάνατος. τὸ γὰρ ἀεικίνητον ἀθάνατον",
                "περὶ μὲν οὖν ἀθανασίας αὐτῆς ἱκανῶς·",
            )
        ],
        "biga-alada": [
            (
                "περὶ δὲ τῆς ἰδέας αὐτῆς ὧδε λεκτέον.",
                "τὴν δὲ αἰτίαν τῆς τῶν πτερῶν ἀποβολῆς, διʼ ἣν ψυχῆς ἀπορρεῖ, λάβωμεν.",
            )
        ],
        "mito-theuth": [
            (
                "ἤκουσα τοίνυν περὶ Ναύκρατιν τῆς Αἰγύπτου",
                "δοξόσοφοι γεγονότες ἀντὶ σοφῶν.",
            ),
            (
                "ὦ Σώκρατες, ῥᾳδίως σὺ Αἰγυπτίους",
                "καὶ ὁποδαποὺς ἂν ἐθέλῃς λόγους ποιεῖς.",
            ),
            (
                "οἱ δέ γʼ, ὦ φίλε, ἐν τῷ τοῦ Διὸς τοῦ Δωδωναίου",
                "εἴτε οὕτως εἴτε ἄλλως ἔχει;",
            ),
            (
                "ὀρθῶς ἐπέπληξας",
                "καί μοι δοκεῖ περὶ γραμμάτων ἔχειν ᾗπερ ὁ Θηβαῖος λέγει.",
            ),
        ],
    },
    "a-republica": {
        "trasimaco": [
            (
                "ἄκουε δή, ἦ δʼ ὅς. φημὶ γὰρ ἐγὼ εἶναι τὸ δίκαιον",
                "ἀλλὰ τί οὐκ ἐπαινεῖς; ἀλλʼ οὐκ ἐθελήσεις.",
            ),
            (
                "ἐὰν μάθω γε πρῶτον, ἔφην, τί λέγεις",
                "συμφέρον ἅμα καὶ δίκαιον.",
            ),
        ],
        "anel-giges": [
            (
                "ὡς δὲ καὶ οἱ ἐπιτηδεύοντες ἀδυναμίᾳ τοῦ ἀδικεῖν",
                "καὶ τὴν ἀρχὴν οὕτω κατασχεῖν.",
            ),
            (
                "εἰ οὖν δύο τοιούτω δακτυλίω γενοίσθην",
                "ταῦτα μὲν οὖν δὴ οὕτω.",
            ),
        ],
        "alma-tripartite": [
            (
                "καὶ τὸν ἕνα ἄρα, ὦ φίλε, οὕτως ἀξιώσομεν",
                "τῶν αὐτῶν ὀνομάτων ὀρθῶς ἀξιοῦσθαι τῇ πόλει.",
            )
        ],
        "analogia-sol": [
            (
                "ἆρʼ οὖν οὐ καὶ ὁ ἥλιος ὄψις μὲν οὐκ ἔστιν",
                "αἴτιος δʼ ὢν αὐτῆς ὁρᾶται ὑπʼ αὐτῆς ταύτης;",
            ),
            (
                "τοῦτον τοίνυν, ἦν δʼ ἐγώ, φάναι με λέγειν τὸν τοῦ ἀγαθοῦ ἔκγονον",
                "ἐν τῷ ὁρατῷ πρός τε ὄψιν καὶ τὰ ὁρώμενα.",
            ),
        ],
        "alegoria-caverna": [
            (
                "μετὰ ταῦτα δή, εἶπον, ἀπείκασον τοιούτῳ πάθει",
                "ὑπὲρ ὧν τὰ θαύματα δεικνύασιν.",
            ),
            (
                "ὅρα τοίνυν παρὰ τοῦτο τὸ τειχίον φέροντας ἀνθρώπους",
                "τοὺς δὲ σιγῶντας τῶν παραφερόντων.",
            ),
            (
                "ταύτην τοίνυν, ἦν δʼ ἐγώ, τὴν εἰκόνα, ὦ φίλε Γλαύκων",
                "τὸν μέλλοντα ἐμφρόνως πράξειν ἢ ἰδίᾳ ἢ δημοσίᾳ.",
            ),
        ],
        "ciclo-regimes": [
            (
                "φέρε τοίνυν, ἦν δʼ ἐγώ, πειρώμεθα λέγειν τίνα τρόπον τιμοκρατία",
                "κἂν πάνυ ὀλίγον ᾖ, ἀδύνατον κινηθῆναι;",
            )
        ],
        "mimese-camas": [
            (
                "οὐκοῦν τριτταί τινες κλῖναι αὗται γίγνονται",
                "ἣν φαῖμεν ἄν, ὡς ἐγᾦμαι, θεὸν ἐργάσασθαι.",
            )
        ],
    },
}


def fallback_search_snippets() -> None:
    """Diagnostica âncoras que não batem exatamente antes de aplicar."""
    for slug, sections in GREEK_ANCHORS.items():
        text = load_greek_full_text(slug)
        for sec_id, pairs in sections.items():
            for pi, (a, b) in enumerate(pairs):
                i1 = text.find(a)
                if i1 == -1:
                    print(f"MISS START [{slug}/{sec_id}#{pi}]: {a}")
                else:
                    i2 = text.find(b, i1)
                    if i2 == -1:
                        print(f"MISS END   [{slug}/{sec_id}#{pi}]: {b}")


def main() -> None:
    # Primeiro verifica todas as âncoras
    fallback_search_snippets()

    for slug, fname in PERSEUS_FILES.items():
        path = OUT_DIR / f"{slug}.json"
        data = json.loads(path.read_text(encoding="utf-8"))

        # Extrai número Gutenberg existente no sourceRef se houver
        m_gut = re.search(r"#(\d+)", data.get("sourceRef", ""))
        gut_id = m_gut.group(1) if m_gut else ""

        data["originalLang"] = "grc"
        data["originalLangName"] = "Grego Antigo"
        data["originalSourceLabel"] = "Grego Antigo (Original · John Burnet / Perseus)"
        data["originalSourceUrl"] = f"https://github.com/classicaholic/Plato/blob/main/xml/{fname}"
        data["perseusUrl"] = "https://www.perseus.tufts.edu/"
        data["originalLicense"] = "CC BY-SA 4.0 (Perseus Digital Library / John Burnet, Oxford Classical Texts)"
        data["translationMethod"] = (
            "Tradução didática por IA (PT-BR) acompanhada do texto original em Grego Antigo "
            "(edição crítica de John Burnet / Perseus) e referência opcional em inglês (Benjamin Jowett)"
        )
        data["sourceRef"] = (
            f"Perseus Digital Library (OCT · Burnet) & Project Gutenberg #{gut_id}"
            if gut_id
            else "Perseus Digital Library (OCT · Burnet)"
        )

        anchors_by_sec = GREEK_ANCHORS[slug]
        total_pairs = 0
        for sec in data["sections"]:
            sec_anchors = anchors_by_sec[sec["id"]]
            if len(sec_anchors) != len(sec["pairs"]):
                raise ValueError(
                    f"Mismatch em {slug}/{sec['id']}: {len(sec_anchors)} âncoras vs {len(sec['pairs'])} pares"
                )
            for pair, (start_a, end_a) in zip(sec["pairs"], sec_anchors):
                # Preserva o inglês de Jowett (se ainda estiver em `original` sem campo `english`)
                if "english" not in pair and pair.get("original"):
                    pair["english"] = pair["original"]
                greek_raw = slice_greek(slug, start_a, end_a)
                pair["original"] = mirror_paragraph_breaks(greek_raw, pair.get("pt", ""))
                if pair.get("english"):
                    pair["english"] = mirror_paragraph_breaks(pair["english"], pair.get("pt", ""))
                total_pairs += 1

        validate_completeness(data)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"✓ {path.name}: {len(data['sections'])} seções, {total_pairs} pares atualizados (Grego Antigo + validação OK)")


if __name__ == "__main__":
    main()

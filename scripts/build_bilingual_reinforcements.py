#!/usr/bin/env python3
"""Gera as edições bilíngues canônicas (GRC/IT/DE verbatim + PT-BR) do Lote D (Waves D1 e D2).

Uso:
    python3 -B scripts/build_bilingual_reinforcements.py --wave d1
    python3 -B scripts/build_bilingual_reinforcements.py --wave d2
    python3 -B scripts/build_bilingual_reinforcements.py --wave all
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
OUT = ROOT / "data" / "bilingual"


def load_src(slug):
    return json.loads((SRC / f"{slug}.json").read_text(encoding="utf-8"))


def grab(src, sec_id, needle, end_needle):
    sec = next(s for s in src["sections"] if s["id"] == sec_id)
    for p in sec["paragraphs"]:
        i = p.find(needle)
        if i == -1:
            continue
        j = p.find(end_needle, i + len(needle))
        assert j != -1, f"end_needle missing in {src['slug']}/{sec_id}: {end_needle!r}"
        return p[i : j + len(end_needle)].strip()
    raise AssertionError(f"needle missing in {src['slug']}/{sec_id}: {needle!r}")


def save_bi(slug, title_pt, lang, lang_name, url, source_label, license_txt, sections):
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": f"Edição Bilíngue Comentada — {lang_name} + PT-BR",
        "originalLang": lang,
        "originalLangName": lang_name,
        "originalSourceUrl": url,
        "originalSourceLabel": source_label,
        "originalLicense": license_txt,
        "translationMethod": f"Tradução didática e comentada por IA (PT-BR) a partir do original em {lang_name}.",
        "sections": sections,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"✓ {slug:34s} | {len(sections)} seções")


def build_d1():
    po = load_src("poetica")
    save_bi(
        "poetica",
        "Poética",
        "grc",
        "Grego Antigo",
        "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg034/tlg0086.tlg034.perseus-grc2.xml",
        "Grego Antigo (R. Kassel / Perseus)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        [
            {
                "id": "prazer-da-mimese",
                "title": "O Prazer de Contemplar Imagens (Mímese)",
                "stephanus": "1448b",
                "summary": "Por que nos comprazemos até diante de representações artísticas de coisas que causam dor no real.",
                "pairs": [{
                    "stephanus": "Cap. 4 · 1448b",
                    "speaker": "Aristóteles",
                    "original": grab(po, "caps-1-5", "ἃ γὰρ αὐτὰ λυπηρῶς ὁρῶμεν,", "καὶ νεκρῶν."),
                    "pt": "Pois aquilo que na realidade vemos com dor, contemplamos com prazer em suas imagens mais exatas, como as formas dos animais mais vis e de cadáveres.",
                    "note": "A [[mimese-poetica|mímese]] não é cópia servil, mas operação cognitiva e estética que produz prazer pelo reconhecimento da forma.",
                }],
            },
            {
                "id": "definicao-tragedia-catarse",
                "title": "Definição da Tragédia e Catarse",
                "stephanus": "1449b",
                "summary": "A formulação mais influente da teoria dramática ocidental.",
                "pairs": [{
                    "stephanus": "Cap. 6 · 1449b",
                    "speaker": "Aristóteles",
                    "original": grab(po, "caps-6-12", "ἔστιν οὖν τραγῳδία μίμησις", "παθημάτων κάθαρσιν."),
                    "pt": "É, pois, a tragédia a imitação de uma ação de caráter elevado e completa, de certa extensão, em linguagem ornamentada, cada espécie de ornamento distribuída pelas partes, por meio de atores em ação e não de narrativa, e que mediante a compaixão e o temor opera a purificação de tais emoções.",
                    "note": "A célebre noção de [[catarse-aristotelica|catarse]] (*kátharsis*) sintetiza o efeito emocional e ético próprio da tragédia.",
                }],
            },
            {
                "id": "poesia-mais-filosofica",
                "title": "A Poesia é Mais Filosófica que a História",
                "stephanus": "1451b",
                "summary": "O universal na ficção verossímil contra o particular no relato histórico.",
                "pairs": [{
                    "stephanus": "Cap. 9 · 1451b",
                    "speaker": "Aristóteles",
                    "original": grab(po, "caps-6-12", "διὸ καὶ φιλοσοφώτερον", "καθ’ ἕκαστον λέγει."),
                    "pt": "Por isso a poesia é mais filosófica e mais elevada do que a história; pois a poesia diz antes o universal, enquanto a história diz o particular.",
                    "note": "Enquanto o historiador relata o que aconteceu a alguém singular, o poeta mostra o que tende a acontecer segundo a verossimilhança ou a necessidade.",
                }],
            },
        ],
    )

    gms = load_src("fundamentacao-metafisica-costumes")
    save_bi(
        "fundamentacao-metafisica-costumes",
        "Fundamentação da Metafísica dos Costumes",
        "de",
        "Alemão",
        "http://www.zeno.org/Philosophie/M/Kant,+Immanuel/Grundlegung+zur+Metaphysik+der+Sitten",
        "Alemão (Zeno.org DE)",
        "Domínio Público · Zeno.org DE",
        [
            {
                "id": "unica-coisa-boa",
                "title": "A Boa Vontade Sem Restrição",
                "stephanus": "Seção I",
                "summary": "A abertura clássica sobre o único bem absoluto na moral kantiana.",
                "pairs": [{
                    "stephanus": "Erster Abschnitt",
                    "speaker": "Kant",
                    "original": grab(gms, "secao-1", "Es ist überall nichts in der Welt,", "ein guter Wille."),
                    "pt": "Não há em parte alguma do mundo, e sequer fora dele, algo que se possa pensar como bom sem restrição, a não ser unicamente uma boa vontade.",
                    "note": "Talentos, coragem ou riqueza só têm valor moral quando orientados pela [[boa-vontade-kant|boa vontade]], que age por dever e não por interesse.",
                }],
            },
            {
                "id": "formula-lei-universal",
                "title": "Fórmula da Lei Universal",
                "stephanus": "Seção II",
                "summary": "A primeira formulação do imperativo categórico.",
                "pairs": [{
                    "stephanus": "Zweiter Abschnitt",
                    "speaker": "Kant",
                    "original": grab(gms, "secao-2", "handle nur nach derjenigen Maxime,", "Gesetz werde."),
                    "pt": "Age apenas segundo aquela máxima pela qual possas ao mesmo tempo querer que ela se torne uma lei universal.",
                    "note": "O [[imperativo-categorico|imperativo categórico]] testa a coerência racional e imparcial de qualquer princípio subjetivo de ação.",
                }],
            },
            {
                "id": "formula-humanidade",
                "title": "Fórmula da Humanidade como Fim",
                "stephanus": "Seção II",
                "summary": "O fundamento filosófico da dignidade humana inegociável.",
                "pairs": [{
                    "stephanus": "Zweiter Abschnitt",
                    "speaker": "Kant",
                    "original": grab(gms, "secao-2", "Handle so, daß du die Menschheit,", "als Mittel brauchest."),
                    "pt": "Age de tal modo que trates a humanidade, tanto na tua pessoa como na pessoa de qualquer outro, sempre ao mesmo tempo como fim, e nunca meramente como meio.",
                    "note": "Ao proibir a instrumentalização total das pessoas, Kant distingue o que tem *preço* (equivalência) do que tem *dignidade* (valor intrínseco).",
                }],
            },
        ],
    )

    dnc = load_src("duas-novas-ciencias")
    save_bi(
        "duas-novas-ciencias",
        "Duas Novas Ciências",
        "it",
        "Italiano",
        "https://it.wikisource.org/wiki/Discorsi_e_dimostrazioni_matematiche_intorno_a_due_nuove_scienze_(Favaro)",
        "Italiano (Edizione Nazionale Favaro · Wikisource IT)",
        "Domínio Público · Wikisource IT (Favaro)",
        [
            {
                "id": "arsenal-de-veneza",
                "title": "O Arsenal de Veneza como Laboratório",
                "stephanus": "Jornada I",
                "summary": "O diálogo entre ciência especulativa e técnica artesanal prática.",
                "pairs": [{
                    "stephanus": "Giornata I",
                    "speaker": "Salviati",
                    "original": grab(dnc, "giornata-1", "Largo campo di filosofare", "mecanica si domanda;"),
                    "pt": "Amplo campo para filosofar aos intelectos especulativos parece-me oferecer a prática frequente do famoso arsenal de vós, senhores venezianos, e em particular naquela parte que se chama mecânica;",
                    "note": "Galileu rompe a velha separação antiga entre teoria nobre e trabalho artesanal: a oficina naval torna-se fonte direta de problemas matemáticos e físicos.",
                }],
            },
            {
                "id": "movimento-acelerado",
                "title": "Sobre o Movimento Naturalmente Acelerado",
                "stephanus": "Jornada III",
                "summary": "A transição da cinemática uniforme para o estudo matemático da queda dos corpos.",
                "pairs": [{
                    "stephanus": "Giornata III",
                    "speaker": "Salviati",
                    "original": grab(dnc, "giornata-3", "Passeremo dunque a più sottile", "descendenti:"),
                    "pt": "Passaremos, pois, a mais sutil e nova contemplação acerca do movimento naturalmente acelerado, qual é aquele geralmente exercido pelos móveis pesados em queda:",
                    "note": "A Jornada III estabelece matematicamente a lei dos espaços proporcionais ao quadrado dos tempos — pedra angular da mecânica moderna.",
                }],
            },
        ],
    )


def build_d2():
    mf = load_src("metafisica")
    save_bi(
        "metafisica",
        "Metafísica",
        "grc",
        "Grego Antigo",
        "https://raw.githubusercontent.com/PerseusDL/canonical-greekLit/master/data/tlg0086/tlg025/tlg0086.tlg025.perseus-grc2.xml",
        "Grego Antigo (W. D. Ross / Perseus)",
        "CC BY-SA 4.0 · Perseus Digital Library",
        [
            {
                "id": "desejo-de-conhecer",
                "title": "Todos Desejam Saber por Natureza",
                "stephanus": "Α · 980a",
                "summary": "A abertura célebre sobre a curiosidade humana e o prazer desinteressado de ver.",
                "pairs": [{
                    "stephanus": "Livro Α · 980a",
                    "speaker": "Aristóteles",
                    "original": grab(mf, "livro-a", "πάντες ἄνθρωποι τοῦ εἰδέναι", "διʼ αὑτάς,"),
                    "pt": "Todos os seres humanos desejam por natureza conhecer. Sinal disso é o apreço pelos sentidos, pois mesmo à parte da utilidade são amados por si mesmos,",
                    "note": "O conhecimento nasce do espanto (*thaumázein*) e da contemplação das causas primeiras, culminando na filosofia primeira.",
                }],
            },
            {
                "id": "ser-enquanto-ser",
                "title": "A Ciência do Ser enquanto Ser",
                "stephanus": "Γ · 1003a",
                "summary": "A definição clássica da ontologia aristotélica.",
                "pairs": [{
                    "stephanus": "Livro Γ · 1003a",
                    "speaker": "Aristóteles",
                    "original": grab(mf, "livro-gamma", "ἔστιν ἐπιστήμη τις ἣ θεωρεῖ τὸ ὂν ᾗ ὂν", "καθʼ αὑτό."),
                    "pt": "Existe uma ciência que investiga o ser enquanto ser e os atributos que lhe pertencem por si mesmo.",
                    "note": "Diferente das ciências particulares que recortam um setor da realidade, a metafísica estuda a [[substancia-ousia|substância (ousía)]] e os princípios universais de todo ente.",
                }],
            },
            {
                "id": "move-como-amado",
                "title": "O Motor Imóvel Move como Objeto de Amor",
                "stephanus": "Λ · 1072b",
                "summary": "Como o primeiro princípio eterno gera movimento sem se mover.",
                "pairs": [{
                    "stephanus": "Livro Λ · 1072b",
                    "speaker": "Aristóteles",
                    "original": grab(mf, "livro-lambda", "κινεῖ δὴ ὡς ἐρώμενον,", "τἆλλα κινεῖ."),
                    "pt": "Move, pois, como objeto amado, e pelo que é movido move todas as demais coisas.",
                    "note": "O [[motor-imovel|Primeiro Motor Imóvel]] é ato puro (*enérgeia*) e pensamento que pensa a si mesmo — causa final que atrai todo o cosmos.",
                }],
            },
        ],
    )

    dtl = load_src("discursos-sobre-tito-livio")
    save_bi(
        "discursos-sobre-tito-livio",
        "Discursos sobre a Primeira Década de Tito Lívio",
        "it",
        "Italiano",
        "https://it.wikisource.org/wiki/Discorsi_sopra_la_prima_Deca_di_Tito_Livio",
        "Italiano (Wikisource IT)",
        "Domínio Público · Wikisource IT",
        [
            {
                "id": "dois-humores-republica",
                "title": "O Conflito entre Grandes e Povo",
                "stephanus": "Livro I, Cap. 4",
                "summary": "Por que a tensão institucional controlada fortalece a liberdade republicana.",
                "pairs": [{
                    "stephanus": "I, 4",
                    "speaker": "Maquiavel",
                    "original": grab(dtl, "livro-1", "due umori diversi,", "in favore della libertà,"),
                    "pt": "dois humores diversos, o do povo e o dos grandes; e como todas as leis que se fazem em favor da liberdade,",
                    "note": "Contra a idealização da harmonia imóvel, o [[republicanismo-maquiavel|republicanismo de Maquiavel]] sustenta que o conflito regulado entre elite e povo gera leis livres.",
                }],
            },
            {
                "id": "retorno-ao-principio",
                "title": "Renovar a República Voltando ao Seu Princípio",
                "stephanus": "Livro III, Cap. 1",
                "summary": "A receita maquiaveliana para conter a corrupção política ao longo do tempo.",
                "pairs": [{
                    "stephanus": "III, 1",
                    "speaker": "Maquiavel",
                    "original": grab(dtl, "livro-3", "A volere che una setta", "verso il suo principio."),
                    "pt": "Para querer que uma seita ou uma república viva longamente, é necessário reconduzi-la com frequência de volta ao seu princípio.",
                    "note": "Sem reformas cívicas periódicas que reativem as virtudes originais, toda instituição humana degenera pela comodidade e pela corrupção.",
                }],
            },
        ],
    )

    kdu = load_src("critica-da-faculdade-do-juizo")
    save_bi(
        "critica-da-faculdade-do-juizo",
        "Crítica da Faculdade do Juízo",
        "de",
        "Alemão",
        "http://www.zeno.org/Philosophie/M/Kant,+Immanuel/Kritik+der+Urteilskraft",
        "Alemão (Zeno.org DE)",
        "Domínio Público · Zeno.org DE",
        [
            {
                "id": "belo-sem-conceito",
                "title": "O Belo Agrada Universalmente Sem Conceito",
                "stephanus": "§9",
                "summary": "A célebre definição da universalidade estética subjetiva.",
                "pairs": [{
                    "stephanus": "Analítica do Belo · §9",
                    "speaker": "Kant",
                    "original": grab(kdu, "analitica-estetica", "Schön ist das,", "allgemein gefällt."),
                    "pt": "Belo é aquilo que agrada universalmente sem conceito.",
                    "note": "No [[juizo-estetico-sublime|juízo estético]], o prazer resulta do livre jogo harmônico entre imaginação e entendimento — não de regras conceituais ou utilidade prática.",
                }],
            },
            {
                "id": "definicao-sublime",
                "title": "O Que Chamamos de Sublime",
                "stephanus": "§25",
                "summary": "A diferença entre grandeza mensurável e aquilo que é absolutamente grande.",
                "pairs": [{
                    "stephanus": "Analítica do Sublime · §25",
                    "speaker": "Kant",
                    "original": grab(kdu, "analitica-estetica", "Erhaben nennen wir das,", "schlechthin groß ist."),
                    "pt": "Sublime chamamos aquilo que é absolutamente grande.",
                    "note": "Enquanto o belo encanta pela forma limitada, o sublime evoca inicialmente espanto diante do ilimitado da natureza para despertar a consciência de nossa grandeza racional.",
                }],
            },
        ],
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=("d1", "d2", "all"), default="all")
    args = ap.parse_args()
    if args.wave in ("d1", "all"):
        build_d1()
    if args.wave in ("d2", "all"):
        build_d2()


if __name__ == "__main__":
    main()

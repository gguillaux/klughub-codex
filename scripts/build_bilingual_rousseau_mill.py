#!/usr/bin/env python3
"""Gera as 4 edições bilíngues canônicas (FR/EN verbatim + PT-BR) de Rousseau e John Stuart Mill.

Uso:
    python3 -B scripts/build_bilingual_rousseau_mill.py
"""

from __future__ import annotations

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
    print(f"✓ {slug:32s} | {len(sections)} seções")


def main():
    cs = load_src("do-contrato-social")
    save_bi(
        "do-contrato-social",
        "Do Contrato Social",
        "fr",
        "Francês",
        "https://fr.wikisource.org/wiki/Du_contrat_social/Édition_1762",
        "Francês (Wikisource FR · Ed. 1762)",
        "Domínio Público · Wikisource FR",
        [
            {
                "id": "homem-nasce-livre",
                "title": "O Homem Nasce Livre",
                "stephanus": "Livro I, Cap. 1",
                "summary": "A célebre frase de abertura e o problema da legitimidade política.",
                "pairs": [{
                    "stephanus": "I, 1",
                    "speaker": "Rousseau",
                    "original": grab(cs, "livro-1", "L’homme est né libre,", "résoudre cette question."),
                    "pt": "O homem nasce livre, e por toda parte encontra-se a ferros. Tal se crê o senhor dos outros, que não deixa de ser mais escravo do que eles. Como se fez essa mudança? Eu o ignoro. O que pode torná-la legítima? Creio poder resolver esta questão.",
                    "note": "Diferente de Hobbes, Rousseau não aceita que a mera submissão pela força funde direito: a [[soberania-popular|soberania popular]] exige consentimento moral.",
                }],
            },
            {
                "id": "problema-do-pacto",
                "title": "O Problema Fundamental do Pacto",
                "stephanus": "Livro I, Cap. 6",
                "summary": "Como unir-se a todos e ainda assim obedecer apenas a si mesmo.",
                "pairs": [{
                    "stephanus": "I, 6",
                    "speaker": "Rousseau",
                    "original": grab(cs, "livro-1", "Trouver une forme d’association", "donne la solution."),
                    "pt": "“Encontrar uma forma de associação que defenda e proteja de toda a força comum a pessoa e os bens de cada associado, e pela qual cada um, unindo-se a todos, obedeça apenas a si mesmo e permaneça tão livre quanto antes?” Tal é o problema fundamental do qual o contrato social dá a solução.",
                    "note": "Essa fórmula de autolegislação inspira diretamente a autonomia moral de Immanuel Kant.",
                }],
            },
            {
                "id": "vontade-geral-vs-todos",
                "title": "Vontade Geral × Vontade de Todos",
                "stephanus": "Livro II, Cap. 3",
                "summary": "A distinção entre o bem comum e a mera soma aritmética de interesses privados.",
                "pairs": [{
                    "stephanus": "II, 3",
                    "speaker": "Rousseau",
                    "original": grab(cs, "livro-1", "Il y a souvent bien de la différence", "la volonté générale."),
                    "pt": "Há frequentemente grande diferença entre a vontade de todos e a vontade geral: esta visa apenas ao interesse comum; a outra visa ao interesse privado e não passa de uma soma de vontades particulares. Mas retirai dessas mesmas vontades o mais e o menos que se destroem mutuamente, e resta como soma das diferenças a vontade geral.",
                    "note": "A [[vontade-geral|vontade geral]] não é simples unanimidade nem capricho de facção: é o ponto de vista cívico do bem comum sob leis iguais.",
                }],
            },
        ],
    )

    dd = load_src("discurso-sobre-a-desigualdade")
    save_bi(
        "discurso-sobre-a-desigualdade",
        "Discurso sobre a Desigualdade",
        "fr",
        "Francês",
        "https://fr.wikisource.org/wiki/Discours_sur_l’origine_et_les_fondements_de_l’inégalité_parmi_les_hommes",
        "Francês (Wikisource FR)",
        "Domínio Público · Wikisource FR",
        [
            {
                "id": "delphos-conhecimento-homem",
                "title": "O Preceito de Delfos e o Conhecimento Humano",
                "stephanus": "Prefácio",
                "summary": "Por que conhecer a si mesmo é o saber mais útil e menos avançado.",
                "pairs": [{
                    "stephanus": "Préface",
                    "speaker": "Rousseau",
                    "original": grab(dd, "preface", "La plus utile et la moins avancée", "gros livres des moralistes."),
                    "pt": "O mais útil e o menos avançado de todos os conhecimentos humanos parece-me ser o do homem; e ouso dizer que a única inscrição do templo de Delfos continha um preceito mais importante e mais difícil do que todos os grossos livros dos moralistas.",
                    "note": "Rousseau retoma o mandato socrático para investigar o que há de natural e o que há de convencional na [[desigualdade-moral|desigualdade moral]].",
                }],
            },
            {
                "id": "contra-hobbes-selvagem",
                "title": "Crítica a Hobbes no Estado de Natureza",
                "stephanus": "Primeira Parte",
                "summary": "O ser humano natural não é mau porque ainda não conhece a comparação vaidosa.",
                "pairs": [{
                    "stephanus": "1re partie",
                    "speaker": "Rousseau",
                    "original": grab(dd, "parte-1", "les sauvages ne sont pas méchants", "qu’être bons ;"),
                    "pt": "os selvagens não são maus precisamente porque não sabem o que significa ser bom ou virtuoso;",
                    "note": "No retrato do [[bom-selvagem|bom selvagem]], a piedade espontânea e a calma das paixões contêm a agressividade antes das leis civis.",
                }],
            },
            {
                "id": "cercar-um-terreno",
                "title": "A Origem da Propriedade Privada",
                "stephanus": "Segunda Parte",
                "summary": "O ato inaugural que transforma a terra comum em propriedade privada e desigualdade.",
                "pairs": [{
                    "stephanus": "2e partie",
                    "speaker": "Rousseau",
                    "original": grab(dd, "parte-2", "Le premier qui, ayant enclos un terrain,", "de la société civile."),
                    "pt": "O primeiro que, tendo cercado um terreno, lembrou-se de dizer: “Isto é meu”, e encontrou pessoas suficientemente simples para acreditar nele, foi o verdadeiro fundador da sociedade civil.",
                    "note": "Para Rousseau, a instituição da propriedade consolida a [[desigualdade-moral|desigualdade moral]] e exige, mais tarde, o corretivo democrático de *Do Contrato Social*.",
                }],
            },
        ],
    )

    sl = load_src("sobre-a-liberdade")
    save_bi(
        "sobre-a-liberdade",
        "Sobre a Liberdade",
        "en",
        "Inglês",
        "https://www.gutenberg.org/ebooks/34901",
        "Inglês (Project Gutenberg #34901)",
        "Domínio Público · Project Gutenberg",
        [
            {
                "id": "principio-do-dano-sec",
                "title": "O Princípio do Dano",
                "stephanus": "Cap. I",
                "summary": "A fronteira entre a soberania individual e a coerção estatal legítima.",
                "pairs": [{
                    "stephanus": "Ch. I",
                    "speaker": "Mill",
                    "original": grab(sl, "cap-1-intro", "That the only purpose for which power", "not a sufficient warrant."),
                    "pt": "Que o único propósito para o qual o poder pode ser legitimamente exercido sobre qualquer membro de uma comunidade civilizada, contra a sua vontade, é impedir o dano a terceiros. O seu próprio bem, físico ou moral, não é justificativa suficiente.",
                    "note": "O [[principio-do-dano|princípio do dano]] é o eixo de *Sobre a Liberdade*: protege a autonomia adulta contra o paternalismo estatal e a [[tirania-da-maioria|tirania da maioria]].",
                }],
            },
            {
                "id": "humanidade-menos-um",
                "title": "A Defesa Radical da Liberdade de Expressão",
                "stephanus": "Cap. II",
                "summary": "Nenhuma maioria tem legitimidade para silenciar uma única opinião divergente.",
                "pairs": [{
                    "stephanus": "Ch. II",
                    "speaker": "Mill",
                    "original": grab(sl, "cap-2-pensamento", "If all mankind minus one,", "silencing mankind."),
                    "pt": "Se toda a humanidade menos uma pessoa tivesse uma opinião, e apenas uma pessoa tivesse a opinião contrária, a humanidade não teria mais justificativa para silenciar essa única pessoa do que ela, se tivesse o poder, teria para silenciar a humanidade.",
                    "note": "A [[liberdade-de-expressao-mill|liberdade de expressão]] em Mill protege tanto a descoberta de verdades novas quanto a vitalidade crítica das verdades já aceitas.",
                }],
            },
            {
                "id": "individualidade-conformismo",
                "title": "Conformismo e Individualidade",
                "stephanus": "Cap. III",
                "summary": "Como o hábito e a pressão social dobram a mente ao jugo da padronização.",
                "pairs": [{
                    "stephanus": "Ch. III",
                    "speaker": "Mill",
                    "original": grab(sl, "cap-3-individualidade", "Thus the mind itself is bowed to the yoke:", "things commonly done:"),
                    "pt": "Assim, a própria mente se curva ao jugo: mesmo no que as pessoas fazem por prazer, a conformidade é a primeira coisa em que pensam; elas vivem em multidões; exercem a escolha apenas entre as coisas comumente feitas:",
                    "note": "Contra a passividade social, Mill valoriza a originalidade e os experimentos autênticos de vida.",
                }],
            },
        ],
    )

    ut = load_src("utilitarismo")
    save_bi(
        "utilitarismo",
        "Utilitarismo",
        "en",
        "Inglês",
        "https://www.gutenberg.org/ebooks/11224",
        "Inglês (Project Gutenberg #11224)",
        "Domínio Público · Project Gutenberg",
        [
            {
                "id": "principio-maior-felicidade",
                "title": "O Princípio da Maior Felicidade",
                "stephanus": "Cap. II",
                "summary": "A definição clássica do critério moral utilitarista.",
                "pairs": [{
                    "stephanus": "Ch. II",
                    "speaker": "Mill",
                    "original": grab(ut, "cap-2-definicao", "The creed which accepts as the foundation of morals,", "privation of pleasure."),
                    "pt": "O credo que aceita como fundamento da moral a Utilidade, ou o Princípio da Maior Felicidade, sustenta que as ações são certas na proporção em que tendem a promover a felicidade, e erradas na proporção em que tendem a produzir o contrário da felicidade. Por felicidade entende-se prazer e ausência de dor; por infelicidade, dor e privação de prazer.",
                    "note": "Mill parte do cálculo de Bentham, mas logo acrescenta uma diferença qualitativa decisiva no mesmo capítulo.",
                }],
            },
            {
                "id": "socrates-insatisfeito",
                "title": "Sócrates Insatisfeito",
                "stephanus": "Cap. II",
                "summary": "A célebre formulação do utilitarismo qualitativo e da dignidade humana.",
                "pairs": [{
                    "stephanus": "Ch. II",
                    "speaker": "Mill",
                    "original": grab(ut, "cap-2-definicao", "It is better to be a human being dissatisfied", "a fool satisfied."),
                    "pt": "É melhor ser um ser humano insatisfeito do que um porco satisfeito; melhor ser Sócrates insatisfeito do que um tolo satisfeito.",
                    "note": "Essa sentença sintetiza o [[utilitarismo-qualitativo|utilitarismo qualitativo]]: faculdades intelectuais, éticas e estéticas conferem valor superior ao prazer.",
                }],
            },
        ],
    )


if __name__ == "__main__":
    main()

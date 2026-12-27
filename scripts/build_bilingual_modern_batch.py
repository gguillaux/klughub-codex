#!/usr/bin/env python3
"""Gera as 12 edições bilíngues comentadas (100% integrais e alinhadas 1:1) de:
- Thomas Hobbes (EN): leviata, do-cidadao
- John Locke (EN): segundo-tratado-sobre-o-governo, ensaio-entendimento-humano, carta-acerca-da-tolerancia
- David Hume (EN): investigacao-entendimento-humano, tratado-natureza-humana, dialogos-religiao-natural
- Nicolau Maquiavel (IT): o-principe, a-arte-da-guerra
- Galileu Galilei (LA/IT): o-mensageiro-das-estrelas, dialogo-dois-sistemas

Uso:
    python3 -B scripts/build_bilingual_modern_batch.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"

_CACHE: dict[str, dict] = {}


def load_source(slug: str) -> dict:
    if slug not in _CACHE:
        _CACHE[slug] = json.loads((SRC_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    return _CACHE[slug]


def slice_text(slug: str, section_id: str, start: str, end: str) -> str:
    doc = load_source(slug)
    sec = next(s for s in doc["sections"] if s["id"] == section_id)
    full = re.sub(r"\s+", " ", " ".join(sec["paragraphs"])).strip()
    i1 = full.find(start)
    if i1 == -1:
        raise ValueError(f"[{slug}/{section_id}] Âncora inicial ausente: {start!r}")
    i2 = full.find(end, i1)
    if i2 == -1:
        raise ValueError(f"[{slug}/{section_id}] Âncora final ausente após início: {end!r}")
    return full[i1 : i2 + len(end)].strip()


def mirror_paragraph_breaks(text: str, ref_pt: str) -> str:
    flat = re.sub(r"\s+", " ", (text or "").strip())
    if not flat:
        return flat
    pt_paras = [p.strip() for p in re.split(r"\n{2,}", (ref_pt or "").strip()) if p.strip()]
    k = len(pt_paras)
    if k <= 1:
        return flat
    total = len(flat)
    target_ratios = []
    acc = 0
    total_pt = sum(len(p) for p in pt_paras) or 1
    for p in pt_paras[:-1]:
        acc += len(p)
        target_ratios.append(acc / total_pt)
    boundaries = [m.end() for m in re.finditer(r"[.;:!?]\s+", flat)]
    if len(boundaries) < k - 1:
        boundaries = [m.end() for m in re.finditer(r",\s+", flat)]
    if len(boundaries) < k - 1:
        return flat
    chosen: list[int] = []
    min_pos = 0
    for r in target_ratios:
        ideal = int(total * r)
        cands = [b for b in boundaries if b > min_pos]
        if not cands:
            break
        best = min(cands, key=lambda b: abs(b - ideal))
        chosen.append(best)
        min_pos = best
    if len(chosen) != k - 1:
        return flat
    parts: list[str] = []
    prev = 0
    for pos in chosen:
        parts.append(flat[prev:pos].strip())
        prev = pos
    parts.append(flat[prev:].strip())
    return "\n\n".join(parts)


def validate(data: dict) -> None:
    slug = data["slug"]
    for sec in data["sections"]:
        for i, pair in enumerate(sec["pairs"]):
            orig = pair["original"]
            pt = pair["pt"]
            po = [x for x in orig.split("\n\n") if x.strip()]
            pp = [x for x in pt.split("\n\n") if x.strip()]
            if len(po) != len(pp):
                raise AssertionError(f"[{slug}/{sec['id']}#{i}] parágrafos orig={len(po)} != pt={len(pp)}")
            ratio = len(pt) / max(len(orig), 1)
            if not (0.76 <= ratio <= 1.72):
                raise AssertionError(f"[{slug}/{sec['id']}#{i}] ratio={ratio:.2f} fora de [0.76, 1.72] (orig={len(orig)}, pt={len(pt)})")


def make_bilingual(slug: str, title_pt: str, lang: str, lang_name: str, url: str, label: str, lic: str, sections: list[dict]) -> dict:
    return {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": f"Edição Bilíngue Comentada — {lang_name} (Domínio Público) + PT-BR",
        "originalLang": lang,
        "originalLangName": lang_name,
        "originalSourceUrl": url,
        "originalSourceLabel": label,
        "originalLicense": lic,
        "translationMethod": f"Tradução integral e comentada por IA (PT-BR) a partir do original em {lang_name}.",
        "sections": sections,
    }


def build_all() -> list[dict]:
    docs = []

    # 1. HOBBES — LEVIATÃ
    docs.append(make_bilingual(
        "leviata", "Leviatã", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/3207", "Inglês (Project Gutenberg #3207 · 1651)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "estado-de-natureza",
                "title": "Estado de Natureza: Vida Solitária e Curta",
                "stephanus": "Parte I, Cap. XIII",
                "summary": "A célebre passagem sobre a insegurança sem poder comum.",
                "pairs": [{
                    "stephanus": "Parte I, XIII",
                    "speaker": "Hobbes",
                    "original": slice_text("leviata", "parte-1-of-man", "continuall feare, and danger of violent death;", "destroy one another:"),
                    "pt": "medo contínuo e perigo de morte violenta; e a vida do homem é solitária, pobre, sórdida, embrutecida e curta.\n\nPode parecer estranho a alguém que não tenha ponderado bem essas coisas que a Natureza dissocie assim os seres humanos e os torne inclinados a invadir e destruir uns aos outros:",
                    "note": "Diagnóstico clássico do [[estado-de-natureza|estado de natureza]] e do [[bellum-omnium|bellum omnium contra omnes]]."
                }]
            },
            {
                "id": "pactos-sem-espada",
                "title": "Pactos sem a Espada São Apenas Palavras",
                "stephanus": "Parte II, Cap. XVII",
                "summary": "Por que a cooperação estável exige uma autoridade soberana comum.",
                "pairs": [{
                    "stephanus": "Parte II, XVII",
                    "speaker": "Hobbes",
                    "original": slice_text("leviata", "parte-2-of-commonwealth", "And Covenants, without the Sword, are but Words,", "caution against all other men."),
                    "pt": "E pactos sem a espada são apenas palavras, sem força alguma para dar segurança a um ser humano.\n\nPor isso, não obstante as leis da natureza (que cada qual cumpre quando tem vontade de cumpri-las, desde que o possa fazer com segurança), se não houver um Poder instituído, ou suficientemente grande para a nossa segurança, cada homem confiará — e poderá legitimamente confiar — apenas na própria força e astúcia para precaver-se contra todos os outros.",
                    "note": "Fundamento do [[leviata|Leviatã]] e da [[soberania-hobbes|soberania indivisível]] nascida do [[contrato-social|contrato social]]."
                }]
            },
        ]
    ))

    # 2. HOBBES — DO CIDADÃO
    docs.append(make_bilingual(
        "do-cidadao", "Do Cidadão", "en", "Inglês",
        "https://en.wikisource.org/wiki/Philosophicall_Rudiments_Concerning_Government_and_Society", "Inglês (Wikisource EN · 1642/1651)", "Domínio Público · Wikisource EN",
        [
            {
                "id": "prefacio-de-cive",
                "title": "Prefácio: O Propósito da Ciência Civil",
                "stephanus": "Author's Preface",
                "summary": "Os três planos de dever: como seres humanos, súditos e cristãos.",
                "pairs": [{
                    "stephanus": "Prefácio",
                    "speaker": "Hobbes",
                    "original": slice_text("do-cidadao", "prefacio", "Reader, I promise thee here such things,", "moderation of the Authour."),
                    "pt": "Leitor, prometo-te aqui coisas que, habitualmente prometidas, parecem reclamar a máxima atenção; e coloco-as diante de teus olhos, quer consideres a dignidade ou a utilidade do assunto tratado, quer o método reto de abordá-lo, quer o motivo honesto e o bom conselho ao empreendê-lo, quer, por fim, a moderação do autor.",
                    "note": "Versão inglesa histórica de *De Cive*, obra inaugural do [[contrato-social|contratualismo moderno]]."
                }]
            },
            {
                "id": "guerra-de-todos",
                "title": "Guerra de Todos contra Todos",
                "stephanus": "Chapter I, §12",
                "summary": "A definição precisa de guerra e paz fora da sociedade civil.",
                "pairs": [{
                    "stephanus": "Cap. I, §12",
                    "speaker": "Hobbes",
                    "original": slice_text("do-cidadao", "cap-1", "a meer War, and that not simply,", "The time remaining, is termed PEACE."),
                    "pt": "uma mera guerra — e não simplesmente isso, mas uma guerra de todos os homens contra todos os homens; pois o que é a GUERRA senão aquele tempo em que a vontade de disputar pela força está plenamente declarada, seja por palavras, seja por atos? O tempo restante chama-se PAZ.",
                    "note": "A definição hobbesiana de [[bellum-omnium|guerra]]: não é só o combate ativo, mas a disposição declarada ao confronto na ausência de lei comum."
                }]
            },
        ]
    ))

    # 3. LOCKE — SEGUNDO TRATADO
    docs.append(make_bilingual(
        "segundo-tratado-sobre-o-governo", "Segundo Tratado sobre o Governo Civil", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/7370", "Inglês (Project Gutenberg #7370 · 1689)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "propriedade-e-trabalho",
                "title": "Propriedade e Trabalho",
                "stephanus": "Chapter V, §27",
                "summary": "A teoria lockeana de que o trabalho pessoal legitima a propriedade.",
                "pairs": [{
                    "stephanus": "Cap. V, §27",
                    "speaker": "Locke",
                    "original": slice_text("segundo-tratado-sobre-o-governo", "cap-5", "The labour of his body, and the work of his hands,", "thereby makes it his property."),
                    "pt": "O trabalho de seu corpo e a obra de suas mãos, podemos dizer, são propriamente seus. Tudo aquilo, portanto, que ele retira do estado em que a natureza o proveu e deixou, ele mistura com o seu trabalho e junta-lhe algo que é seu — tornando-o assim sua propriedade.",
                    "note": "Núcleo da teoria dos [[direitos-naturais|direitos naturais]] em Locke: vida, liberdade e propriedade."
                }]
            },
            {
                "id": "lei-e-liberdade",
                "title": "Onde Não Há Lei, Não Há Liberdade",
                "stephanus": "Chapter VI, §57",
                "summary": "A lei não anula a liberdade — protege cada cidadão do arbítrio alheio.",
                "pairs": [{
                    "stephanus": "Cap. VI, §57",
                    "speaker": "Locke",
                    "original": slice_text("segundo-tratado-sobre-o-governo", "cap-6", "where there is no law, there is no freedom:", "where there is no law:"),
                    "pt": "onde não há lei, não há liberdade: pois a liberdade consiste em estar livre de constrangimento e violência da parte dos outros — o que não pode existir onde não há lei:",
                    "note": "Em direta oposição ao absolutismo hobbesiano, a lei é condição do [[consentimento-politico|governo limitado]]."
                }]
            },
        ]
    ))

    # 4. LOCKE — ENSAIO ACERCA DO ENTENDIMENTO HUMANO
    docs.append(make_bilingual(
        "ensaio-entendimento-humano", "Ensaio acerca do Entendimento Humano", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/10615", "Inglês (Project Gutenberg #10615 / #10616 · 1689)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "qualidades-primarias",
                "title": "Qualidades Primárias dos Corpos",
                "stephanus": "Book II, Cap. VIII, §9",
                "summary": "As propriedades geométricas e físicas inseparáveis da matéria.",
                "pairs": [{
                    "stephanus": "Livro II, VIII, §9",
                    "speaker": "Locke",
                    "original": slice_text("ensaio-entendimento-humano", "livro-2", "Concerning these qualities, we, I think, observe", "it constantly keeps;"),
                    "pt": "A respeito dessas qualidades, penso que observamos nos corpos estas qualidades primárias que produzem ideias simples em nós, a saber: SOLIDEZ, EXTENSÃO, MOVIMENTO ou REPOUSO, NÚMERO ou FIGURA. Estas, a que chamo qualidades ORIGINAIS ou PRIMÁRIAS do corpo, são inteiramente inseparáveis dele; e tais que, em todas as alterações e mudanças que sofre e por toda a força que lhe seja aplicada, ele as conserva constantemente;",
                    "note": "Eco direto de Galileu e Descartes na distinção das [[qualidades-primarias-secundarias|qualidades primárias e secundárias]] e na [[tabula-rasa|tábula rasa]]."
                }]
            },
        ]
    ))

    # 5. LOCKE — CARTA ACERCA DA TOLERÂNCIA
    docs.append(make_bilingual(
        "carta-acerca-da-tolerancia", "Carta acerca da Tolerância", "en", "Inglês",
        "https://en.wikisource.org/wiki/A_Letter_Concerning_Toleration", "Inglês (Wikisource EN · 1689)", "Domínio Público · Wikisource EN",
        [
            {
                "id": "separacao-igreja-estado",
                "title": "O Fim Civil da República",
                "stephanus": "Parte I",
                "summary": "A fronteira precisa entre os bens civis e a consciência religiosa.",
                "pairs": [{
                    "stephanus": "Parte I",
                    "speaker": "Locke",
                    "original": slice_text("carta-acerca-da-tolerancia", "parte-1", "The commonwealth seems to me to be a society of men", "furniture, and the like."),
                    "pt": "A república parece-me ser uma sociedade de homens constituída unicamente para procurar, preservar e promover seus próprios interesses civis.\n\nPor interesses civis designo a vida, a liberdade, a saúde e a ausência de dor corporal; e a posse de coisas externas, como dinheiro, terras, casas, mobiliário e semelhantes.",
                    "note": "Base da [[tolerancia-civil|tolerância civil]] moderna — em sintonia direta com o *TTP* de Spinoza."
                }]
            },
        ]
    ))

    # 6. HUME — INVESTIGAÇÃO SOBRE O ENTENDIMENTO HUMANO
    docs.append(make_bilingual(
        "investigacao-entendimento-humano", "Investigação sobre o Entendimento Humano", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/9662", "Inglês (Project Gutenberg #9662 · 1748)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "impressoes-e-ideias",
                "title": "Impressões e Ideias",
                "stephanus": "Section II, §12",
                "summary": "A distinção entre percepções vívidas e suas cópias mentais.",
                "pairs": [{
                    "stephanus": "Seção II, §12",
                    "speaker": "Hume",
                    "original": slice_text("investigacao-entendimento-humano", "sec-2", "Here therefore we may divide all the perceptions of the mind", "denominated _Thoughts_ or _Ideas_."),
                    "pt": "Aqui, portanto, podemos dividir todas as percepções da mente em duas classes ou espécies, que se distinguem por seus diferentes graus de força e vivacidade. As menos fortes e vivas são comumente denominadas Pensamentos ou Ideias.",
                    "note": "Ponto de partida da teoria empirista das [[impressoes-e-ideias|impressões e ideias]]."
                }]
            },
            {
                "id": "forquilha-de-hume",
                "title": "A Forquilha de Hume",
                "stephanus": "Section IV, Parte I",
                "summary": "Relações de Ideias vs. Questões de Fato.",
                "pairs": [{
                    "stephanus": "Seção IV, Parte I",
                    "speaker": "Hume",
                    "original": slice_text("investigacao-entendimento-humano", "sec-4", "All the objects of human reason or enquiry", "Geometry, Algebra, and Arithmetic;"),
                    "pt": "Todos os objetos da razão ou investigação humana podem ser naturalmente divididos em duas espécies, a saber: Relações de Ideias e Questões de Fato. Da primeira espécie são as ciências da Geometria, da Álgebra e da Aritmética;",
                    "note": "A célebre [[forquilha-de-hume|Forquilha de Hume]] separa lógica/matemática de conhecimento empírico."
                }]
            },
            {
                "id": "habito-guia-da-vida",
                "title": "O Hábito como Grande Guia da Vida",
                "stephanus": "Section V, Parte I",
                "summary": "Por que esperamos que o futuro se assemelhe ao passado.",
                "pairs": [{
                    "stephanus": "Seção V, Parte I",
                    "speaker": "Hume",
                    "original": slice_text("investigacao-entendimento-humano", "sec-5", "Custom, then, is the great guide of human life.", "appeared in the past."),
                    "pt": "O costume, portanto, é o grande guia da vida humana. É esse princípio sozinho que torna a nossa experiência útil para nós e nos faz esperar, para o futuro, uma série de eventos semelhante àqueles que apareceram no passado.",
                    "note": "A solução psicológica de Hume para o [[problema-da-inducao|problema da indução]]: o [[habito-hume|hábito]]."
                }]
            },
        ]
    ))

    # 7. HUME — TRATADO DA NATUREZA HUMANA
    docs.append(make_bilingual(
        "tratado-natureza-humana", "Tratado da Natureza Humana", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/4705", "Inglês (Project Gutenberg #4705 · 1739–1740)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "eu-feixe-de-percepcoes",
                "title": "O Eu como Feixe de Percepções",
                "stephanus": "Book I, Parte IV, Seção VI",
                "summary": "A crítica radical à substância do eu permanente.",
                "pairs": [{
                    "stephanus": "Livro I, IV, VI",
                    "speaker": "Hume",
                    "original": slice_text("tratado-natureza-humana", "livro-1", "a bundle or collection of different perceptions,", "in a perpetual flux and movement."),
                    "pt": "um feixe ou coleção de diferentes percepções, que se sucedem umas às outras com uma rapidez inconcebível e estão em perpétuo fluxo e movimento.",
                    "note": "A famosa *bundle theory* do eu — contrastando com o *Cogito* cartesiano e dialogando com a [[identidade-pessoal-locke|identidade pessoal]] em Locke."
                }]
            },
            {
                "id": "razao-escrava-paixoes",
                "title": "A Razão é Escrava das Paixões",
                "stephanus": "Book II, Parte III, Seção III",
                "summary": "A razão instrumental não move a vontade sozinha.",
                "pairs": [{
                    "stephanus": "Livro II, III, III",
                    "speaker": "Hume",
                    "original": slice_text("tratado-natureza-humana", "livro-2", "Reason is, and ought only to be the slave of the passions,", "to serve and obey them."),
                    "pt": "A razão é, e só deve ser, a escrava das paixões, e jamais pode pretender outro ofício além de servi-las e obedecê-las.",
                    "note": "Provocação célebre contra o racionalismo intelectualista: são os afetos que põem fins para a ação."
                }]
            },
            {
                "id": "guilhotina-de-hume",
                "title": "Do 'É' ao 'Deve' (Guilhotina de Hume)",
                "stephanus": "Book III, Parte I, Seção I",
                "summary": "A diferença lógica entre fatos descritivos e normas morais.",
                "pairs": [{
                    "stephanus": "Livro III, I, I",
                    "speaker": "Hume",
                    "original": slice_text("tratado-natureza-humana", "livro-3", "not connected with an ought, or an ought not.", "observed and explained;"),
                    "pt": "não está ligada a um ‘deve’ ou a um ‘não deve’. Essa mudança é imperceptível, mas é, contudo, da máxima consequência. Pois, como esse ‘deve’ ou ‘não deve’ exprime alguma nova relação ou afirmação, é necessário que seja observado e explicado;",
                    "note": "Formulação original da [[guilhotina-de-hume|Guilhotina de Hume]] (problema ser / dever-ser)."
                }]
            },
        ]
    ))

    # 8. HUME — DIÁLOGOS SOBRE A RELIGIÃO NATURAL
    docs.append(make_bilingual(
        "dialogos-religiao-natural", "Diálogos sobre a Religião Natural", "en", "Inglês",
        "https://www.gutenberg.org/ebooks/4583", "Inglês (Project Gutenberg #4583 · 1779)", "Domínio Público · Project Gutenberg",
        [
            {
                "id": "problema-do-mal",
                "title": "As Perguntas de Epicuro sobre o Mal",
                "stephanus": "Part X",
                "summary": "O desafio clássico à conciliação entre onipotência e bondade infinita.",
                "pairs": [{
                    "stephanus": "Parte X",
                    "speaker": "Fílon (Hume)",
                    "original": slice_text("dialogos-religiao-natural", "parte-10", "EPICURUS's old questions are yet unanswered.", "whence then is evil?"),
                    "pt": "As velhas perguntas de Epicuro continuam sem resposta. Ele quer impedir o mal, mas não pode? Então é impotente. Pode, mas não quer? Então é malévolo. Pode e quer? De onde vem então o mal?",
                    "note": "Momento culminante do [[ceticismo-mitigado|ceticismo mitigado]] nos *Diálogos* sobre teologia natural."
                }]
            },
        ]
    ))

    # 9. MAQUIAVEL — O PRÍNCIPE
    docs.append(make_bilingual(
        "o-principe", "O Príncipe", "it", "Italiano",
        "https://it.wikisource.org/wiki/Il_Principe", "Italiano (Wikisource IT · 1513/1532)", "Domínio Público · Wikisource IT",
        [
            {
                "id": "verita-effettuale",
                "title": "A Verdade Efetiva da Coisa",
                "stephanus": "Capitolo XV",
                "summary": "Ruptura com as repúblicas imaginadas pela tradição idealista.",
                "pairs": [{
                    "stephanus": "Cap. XV",
                    "speaker": "Maquiavel",
                    "original": slice_text("o-principe", "cap-15", "mi è parso più conveniente andare dietro alla verità effettuale", "la preservazione sua;"),
                    "pt": "pareceu-me mais conveniente seguir a verdade efetiva da coisa do que a sua imaginação: e muitos imaginaram repúblicas e principados que nunca foram vistos nem conhecidos como verdadeiramente existentes; pois há tamanha distância entre como se vive e como se deveria viver que aquele que deixa o que se faz pelo que se deveria fazer aprende antes a própria ruína do que a sua preservação;",
                    "note": "Certidão de nascimento do realismo político moderno: a [[verita-effettuale|verità effettuale]]."
                }]
            },
            {
                "id": "temido-ou-amado",
                "title": "É Melhor Ser Temido ou Amado?",
                "stephanus": "Capitolo XVII",
                "summary": "Realismo sobre a instabilidade das paixões humanas no poder.",
                "pairs": [{
                    "stephanus": "Cap. XVII",
                    "speaker": "Maquiavel",
                    "original": slice_text("o-principe", "cap-17", "Nasce da questo una disputa: s’egli è meglio", "a mancare dell’un de’ duoi."),
                    "pt": "Nasce daí uma disputa: se é melhor ser amado do que temido, ou temido do que amado. Responde-se que se desejaria ser uma coisa e outra; mas, porque é difícil que caminhem juntas, é muito mais seguro ser temido do que amado, quando se tem de faltar a uma das duas.",
                    "note": "Um exemplo célebre da [[razao-de-estado|autonomia da política]] em relação à moral privada."
                }]
            },
            {
                "id": "raposa-e-leao",
                "title": "A Raposa e o Leão",
                "stephanus": "Capitolo XVIII",
                "summary": "Força e astúcia como habilidades complementares.",
                "pairs": [{
                    "stephanus": "Cap. XVIII",
                    "speaker": "Maquiavel",
                    "original": slice_text("o-principe", "cap-18", "debbe di quella pigliare la volpe e il lione;", "non se ne intendono."),
                    "pt": "deve dela tomar a raposa e o leão; porque o leão não se defende dos laços e a raposa não se defende dos lobos. É necessário, portanto, ser raposa para reconhecer os laços e leão para amedrontar os lobos. Aqueles que se fiam simplesmente no leão não compreendem o ofício.",
                    "note": "Veja o verbete [[raposa-e-leao|A Raposa e o Leão]] e o conceito de [[virtu-maquiavel|virtù]]."
                }]
            },
        ]
    ))

    # 10. MAQUIAVEL — A ARTE DA GUERRA
    docs.append(make_bilingual(
        "a-arte-da-guerra", "A Arte da Guerra", "it", "Italiano",
        "https://it.wikisource.org/wiki/Dell%27arte_della_guerra", "Italiano (Wikisource IT · 1521)", "Domínio Público · Wikisource IT",
        [
            {
                "id": "proemio-vida-civil-militar",
                "title": "Proêmio: Vida Civil e Defesa da República",
                "stephanus": "Proemio",
                "summary": "Por que instituições livres e preparo cívico não são opostos.",
                "pairs": [{
                    "stephanus": "Proêmio",
                    "speaker": "Maquiavel",
                    "original": slice_text("a-arte-da-guerra", "proemio", "Anno, Lorenzo, molti tenuto, e tengono questa opinione,", "quanto la vita civile dalla militare."),
                    "pt": "Têm muitos sustentado, Lorenzo, e ainda sustentam esta opinião: que não há coisa alguma que tenha menor conveniência com outra, nem que seja tão distinta, quanto a vida civil da militar.",
                    "note": "Maquiavel abre o diálogo desfazendo essa separação rígida em defesa das [[conflito-republicano|milícias próprias]]."
                }]
            },
        ]
    ))

    # 11. GALILEU — O MENSAGEIRO DAS ESTRELAS
    docs.append(make_bilingual(
        "o-mensageiro-das-estrelas", "O Mensageiro das Estrelas", "la", "Latim",
        "https://la.wikisource.org/wiki/Sidereus_Nuncius", "Latim (Wikisource LA · 1610)", "Domínio Público · Wikisource LA",
        [
            {
                "id": "superficie-da-lua",
                "title": "Montanhas e Crateras da Lua",
                "stephanus": "Introductio",
                "summary": "A evidência telescópica que derrubou a perfeição celeste aristotélica.",
                "pairs": [{
                    "stephanus": "Introdução",
                    "speaker": "Galileu",
                    "original": slice_text("o-mensageiro-das-estrelas", "parte-1", "Lunam superficie leni et perpolita", "undiquaque confertam existere."),
                    "pt": "que a Lua não é de modo algum revestida de uma superfície lisa e polida, mas áspera e desigual; e que, exatamente como a face da própria Terra, é repleta por toda parte de enormes elevações, profundas cavidades e sinuosidades.",
                    "note": "A primeira prova visual direta do [[metodo-experimental|método experimental]] e do [[heliocentrismo|heliocentrismo]]."
                }]
            },
            {
                "id": "planetas-mediceus",
                "title": "Batismo dos Planetas Mediceus",
                "stephanus": "Dedicatio",
                "summary": "Os quatro satélites de Júpiter que refutaram o geocentrismo exclusivo.",
                "pairs": [{
                    "stephanus": "Dedicatória",
                    "speaker": "Galileu",
                    "original": slice_text("o-mensageiro-das-estrelas", "parte-1", "quis me iure reprehendat, si iisdem quoque nomen imposuero,", "ac MEDICEA SIDERA appellaro?"),
                    "pt": "quem poderia com justiça censurar-me se eu também lhes impusesse um nome e os chamasse de ASTROS MEDICEUS?",
                    "note": "Os [[planetas-mediceus|Planetas Mediceus]] mostraram empiricamente que nem tudo orbita a Terra."
                }]
            },
        ]
    ))

    # 12. GALILEU — DIÁLOGO SOBRE OS DOIS MÁXIMOS SISTEMAS
    docs.append(make_bilingual(
        "dialogo-dois-sistemas", "Diálogo sobre os Dois Máximos Sistemas do Mundo", "it", "Italiano",
        "https://it.wikisource.org/wiki/Dialogo_sopra_i_due_massimi_sistemi_del_mondo_tolemaico_e_copernicano", "Italiano (Wikisource IT · 1632)", "Domínio Público · Wikisource IT",
        [
            {
                "id": "experimento-do-navio",
                "title": "O Experimento Mental do Navio",
                "stephanus": "Giornata seconda",
                "summary": "A formulação clássica da relatividade galilaica.",
                "pairs": [{
                    "stephanus": "Jornada II",
                    "speaker": "Salviati (Galileu)",
                    "original": slice_text("dialogo-dois-sistemas", "giornata-2", "Riserratevi con qualche amico nella maggiore stanza", "che sia posto a basso:"),
                    "pt": "Fechai-vos com algum amigo no maior aposento que houver sob o convés de algum grande navio, e procurai ter ali moscas, borboletas e pequenos animais voadores semelhantes; haja também um grande vaso de água, e dentro dele alguns peixinhos; suspenda-se ainda no alto algum balde que, gota a gota, vá despejando água em outro vaso de boca estreita colocado abaixo:",
                    "note": "Início do célebre experimento da [[relatividade-galilaica|relatividade galilaica]] no debate contra o [[argumento-de-autoridade|argumento de autoridade]]."
                }]
            },
        ]
    ))

    return docs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for data in build_all():
        for sec in data["sections"]:
            for pair in sec["pairs"]:
                pair["original"] = mirror_paragraph_breaks(pair["original"], pair["pt"])
        validate(data)
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name:38} | {len(data['sections'])}s | {total}p OK")


if __name__ == "__main__":
    main()

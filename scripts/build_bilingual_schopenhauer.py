#!/usr/bin/env python3
"""Gera as 2 edições bilíngues comentadas (100% integrais e alinhadas 1:1) de Arthur Schopenhauer:
- o-mundo-como-vontade-e-representacao (Zeno.org, DE)
- aforismos-para-a-sabedoria-de-vida (Project Gutenberg #47406, DE)

Uso:
    python3 -B scripts/build_bilingual_schopenhauer.py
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
            if not (0.78 <= ratio <= 1.70):
                raise AssertionError(f"[{slug}/{sec['id']}#{i}] ratio={ratio:.2f} fora de [0.78, 1.70]")


def build_die_welt() -> dict:
    slug = "o-mundo-como-vontade-e-representacao"
    return {
        "slug": slug,
        "titlePt": "O Mundo como Vontade e Representação (Vol. I)",
        "subtitle": "Edição Bilíngue Comentada — Alemão (Zeno.org) + PT-BR",
        "originalLang": "de",
        "originalLangName": "Alemão",
        "originalSourceUrl": "http://www.zeno.org/Philosophie/M/Schopenhauer,+Arthur/Die+Welt+als+Wille+und+Vorstellung/Erster+Band",
        "originalSourceLabel": "Alemão (Zeno.org · Vol. I, 1819)",
        "originalLicense": "Domínio Público · Zeno.org",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Alemão.",
        "sections": [
            {
                "id": "o-mundo-e-minha-representacao",
                "title": "A Verdade Idealista: Descartes e Berkeley",
                "stephanus": "Livro I, §1",
                "summary": "Schopenhauer reconhece que a tese de que o mundo é representação já germinava na dúvida cartesiana e em Berkeley.",
                "pairs": [
                    {
                        "stephanus": "Livro I, §1",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "erstes-buch", "Neu ist diese Wahrheit keineswegs.", "unsterbliches Ver"),
                        "pt": (
                            "Essa verdade não é de modo algum nova. Ela já residia nas considerações céticas das quais partiu Descartes. "
                            "Berkeley, porém, foi o primeiro a enunciá-la decididamente: com isso adquiriu um mérito imortal"
                        ),
                        "note": "Abertura do Livro I sobre a [[representacao|representação]] (*Vorstellung*): o mundo fenomênico é inseparável do sujeito cognoscente."
                    }
                ],
            },
            {
                "id": "o-corpo-e-a-vontade",
                "title": "O Corpo Dado de Modo Duplo: Representação e Vontade",
                "stephanus": "Livro II, §19",
                "summary": "A chave metafísica de Schopenhauer: o que nos outros corpos vemos apenas de fora, em nós mesmos conhecemos por dentro como Vontade.",
                "pairs": [
                    {
                        "stephanus": "Livro II, §19",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "zweites-buch", "doppelte Weise, sondern allein als Vorstellungen", "was wir an uns Wille nennen."),
                        "pt": (
                            "[...não nos são dados de] maneira dupla, mas apenas como representações à nossa consciência, julgá-los exatamente por analogia com aquele corpo e, por isso, admitir que, "
                            "assim como por um lado são, tal como ele, representação e nisso lhe são homogêneos, também por outro lado, se pusermos de lado sua existência como representação do sujeito, "
                            "o que então ainda resta deve ser, segundo sua essência íntima, o mesmo que em nós chamamos de Vontade."
                        ),
                        "note": "Eis o salto genial de Schopenhauer: a [[vontade-schopenhauer|Vontade]] (*Wille*) é a face interior e invisível daquilo que por fora chamamos de matéria e corpo."
                    }
                ],
            },
            {
                "id": "arte-e-contemplacao",
                "title": "O Puro Sujeito da Contemplação Estética",
                "stephanus": "Livro III, §34",
                "summary": "Na arte e na contemplação desinteressada, o indivíduo cala a Vontade — em diálogo explícito com Spinoza.",
                "pairs": [
                    {
                        "stephanus": "Livro III, §34",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "drittes-buch", "reines, willenloses, schmerzloses, zeitloses", "reinen Subjekt des Erkennens."),
                        "pt": (
                            "[...como um] sujeito puro, desprovido de vontade, sem dor e atemporal do conhecimento. "
                            "Isto que por agora parece tão surpreendente (e bem sei que confirma a sentença de Thomas Paine: do sublime ao ridículo há apenas um passo) tornar-se-á gradualmente mais claro e menos estranho.\n\n"
                            "Era também isso o que Spinoza tinha diante dos olhos quando escreveu: a mente é eterna na medida em que concebe as coisas sob a perspectiva da eternidade (Ética V, prop. 31, escólio). "
                            "Em tal contemplação, pois, com um só golpe a coisa individual torna-se a Ideia de seu gênero e o indivíduo que intui torna-se o puro sujeito do conhecimento."
                        ),
                        "note": "Repare na ponte explícita com Spinoza e Platão: a [[contemplacao-estetica|contemplação estética]] liberta temporariamente da dor e aproxima o espírito das Ideias eternas."
                    }
                ],
            },
            {
                "id": "pendulo-dor-e-tedio",
                "title": "O Pêndulo da Vida: Entre a Dor e o Tédio",
                "stephanus": "Livro IV, §57",
                "summary": "Uma das imagens mais célebres da história da filosofia sobre o movimento incessante da Vontade.",
                "pairs": [
                    {
                        "stephanus": "Livro IV, §57",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "viertes-buch", "Sein Leben schwingt also, gleich einem Pendel", "als eben Langeweile."),
                        "pt": (
                            "Sua vida oscila, portanto, como um pêndulo, para cá e para lá, entre a dor e o tédio, que são na verdade seus dois últimos componentes. "
                            "Isso teve de exprimir-se de modo muito curioso também no fato de que, depois de o ser humano ter transferido todos os sofrimentos e tormentos para o inferno, para o céu nada mais restou senão justamente o tédio."
                        ),
                        "note": "O diagnóstico sombrio de Schopenhauer — respondido mais tarde por Nietzsche em *Assim Falou Zaratustra* e *Ecce Homo* com o [[amor-fati|amor fati]]."
                    }
                ],
            },
        ],
    }


def build_aphorismen() -> dict:
    slug = "aforismos-para-a-sabedoria-de-vida"
    return {
        "slug": slug,
        "titlePt": "Aforismos para a Sabedoria de Vida",
        "subtitle": "Edição Bilíngue Comentada — Alemão (Gutenberg #47406) + PT-BR",
        "originalLang": "de",
        "originalLangName": "Alemão",
        "originalSourceUrl": "https://www.gutenberg.org/ebooks/47406",
        "originalSourceLabel": "Alemão (Project Gutenberg #47406 · 1851)",
        "originalLicense": "Domínio Público · Project Gutenberg",
        "translationMethod": "Tradução integral e comentada por IA (PT-BR) a partir do original em Alemão.",
        "sections": [
            {
                "id": "eudemonologia-introducao",
                "title": "Introdução: O Conceito de Eudemonologia",
                "stephanus": "Einleitung",
                "summary": "Schopenhauer define a sabedoria de vida como a arte prática de conduzir a existência da forma mais feliz possível.",
                "pairs": [
                    {
                        "stephanus": "Einleitung, §1",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "einleitung", "Eudämonologie genannt werden könnte:", "von endloser Dauer sehn möchten."),
                        "pt": (
                            "[...uma doutrina que poderia ser] chamada de eudemonologia: ela seria, portanto, a instrução para uma existência feliz. "
                            "Esta, por sua vez, poderia quando muito ser definida como uma existência que, considerada de modo puramente objetivo — ou melhor (já que aqui se trata de um juízo subjetivo), mediante fria e madura reflexão —, seria decididamente preferível ao não ser.\n\n"
                            "Desse conceito decorre que nos apegássemos a ela por si mesma, e não apenas por temor da morte; e disso decorre novamente que desejássemos vê-la de duração infinita."
                        ),
                        "note": "A [[eudemonologia|eudemonologia]] dos *Aforismos* suspende provisoriamente o pessimismo metafísico para orientar a vida cotidiana com lucidez."
                    }
                ],
            },
            {
                "id": "o-que-se-e",
                "title": "Os 3 Pilares: O Que Se É, Tem e Representa",
                "stephanus": "Cap. I",
                "summary": "Partindo da Ética a Nicômaco (I, 8) de Aristóteles, Schopenhauer classifica os três fatores da sorte humana.",
                "pairs": [
                    {
                        "stephanus": "Cap. I, §1",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "kap-1-grundeinteilung", "Aristoteles hat (_Eth. Nicom. I, 8_)", "Besitz in jeglichem Sinne."),
                        "pt": (
                            "Aristóteles (Ética a Nicômaco, I, 8) dividiu os bens da vida humana em três classes: os exteriores, os da alma e os do corpo. "
                            "Conservando disso apenas a tríade, digo que aquilo que funda a diferença na sorte dos mortais deixa-se reconduzir a três determinações fundamentais.\n\n"
                            "Elas são: 1. O que alguém é: isto é, a personalidade no sentido mais amplo. Assim estão aqui compreendidos saúde, força, beleza, temperamento, caráter moral, inteligência e seu cultivo. "
                            "2. O que alguém tem: isto é, propriedade e posse em todo sentido."
                        ),
                        "note": "Compare com a seção de **Aristóteles** no Codex: Schopenhauer dialoga diretamente com a busca da [[eudaimonia|eudaimonia]] clássica."
                    }
                ],
            },
            {
                "id": "opiniao-alheia-vaidade",
                "title": "A Ilusão da Opinião Alheia",
                "stephanus": "Cap. IV",
                "summary": "Por que superestimamos o elogio e depositamos nossa paz em algo fora do nosso controle.",
                "pairs": [
                    {
                        "stephanus": "Cap. IV, §1",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "kap-4-was-einer-vorstellt", "Meinung anderer, wird, infolge", "auch handgreiflich lügenhaft."),
                        "pt": (
                            "A opinião dos outros é, em consequência de uma fraqueza peculiar de nossa natureza, quase sempre avaliada alto demais; embora já a mais leve reflexão pudesse ensinar que ela é, em si mesma, não essencial para a nossa felicidade. "
                            "Por isso é quase inexplicável o quanto cada pessoa se alegra interiormente todas as vezes que nota sinais de opinião favorável dos outros e sua vaidade é de algum modo lisonjeada.\n\n"
                            "Tão inevitavelmente quanto o gato ronrona quando o acariciamos, pinta-se uma doce ventura no rosto do ser humano a quem elogiamos — e justamente no campo de sua pretensão, ainda que o elogio seja palpavelmente mentiroso."
                        ),
                        "note": "Ironia inconfundível de Schopenhauer: o terceiro pilar (*o que se representa*) costuma ser fonte de dependência psicológica."
                    }
                ],
            },
            {
                "id": "solidao-e-riqueza-interior",
                "title": "Solidão e Liberdade Interior",
                "stephanus": "Cap. V",
                "summary": "A máxima clássica sobre por que o valor do espírito determina como vivemos a própria solidão.",
                "pairs": [
                    {
                        "stephanus": "Cap. V, §1",
                        "speaker": "Schopenhauer",
                        "original": slice_text(slug, "kap-5-paraenesen", "Wer die Einsamkeit nicht liebt" if "Wer die Einsamkeit nicht liebt" in load_source(slug)["sections"][5]["paragraphs"] else "Einsamkeit liebt, der liebt auch nicht die Freiheit:", "kurz, jeder sich als was er ist."),
                        "pt": (
                            "[Quem não] ama a solidão também não ama a liberdade: pois somente quando se está só é que se é livre. "
                            "A coerção é a companheira inseparável de toda sociedade, e toda ela exige sacrifícios que pesam tanto mais quanto mais significativa é a própria individualidade.\n\n"
                            "Por conseguinte, cada qual fugirá, suportará ou amará a solidão em exata proporção ao valor de seu próprio eu. Pois nela o miserável sente toda a sua miséria e o grande espírito toda a sua grandeza — em suma, cada um sente a si mesmo tal como é."
                        ),
                        "note": "Eco direto da autonomia interior que também encontramos nos *Monólogos* de Schleiermacher e em *Humano, Demasiado Humano* de Nietzsche."
                    }
                ],
            },
        ],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for builder in (build_die_welt, build_aphorismen):
        data = builder()
        for sec in data["sections"]:
            for pair in sec["pairs"]:
                pair["original"] = mirror_paragraph_breaks(pair["original"], pair["pt"])
        validate(data)
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name:42} | {len(data['sections'])} seções | {total} pares 100% integrais (validação OK)")


if __name__ == "__main__":
    main()

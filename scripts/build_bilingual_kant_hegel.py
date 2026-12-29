#!/usr/bin/env python3
"""Gera as 5 edições bilíngues canônicas (trechos verbatim em Alemão + tradução PT-BR comentada)
para Immanuel Kant e G. W. F. Hegel, extraindo o alemão diretamente de data/sources/<slug>.json.

Uso:
    python3 -B scripts/build_bilingual_kant_hegel.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"


def load_src(slug: str) -> dict:
    return json.loads((SRC_DIR / f"{slug}.json").read_text(encoding="utf-8"))


def grab(src: dict, section_id: str, needle: str, end_needle: str | None = None, max_len: int = 1200) -> str:
    sec = next(s for s in src["sections"] if s["id"] == section_id)
    for para in sec["paragraphs"]:
        idx = para.find(needle)
        if idx == -1:
            continue
        if end_needle:
            end_idx = para.find(end_needle, idx + len(needle))
            assert end_idx != -1, f"end_needle não encontrado em {src['slug']}/{section_id}: {end_needle!r}"
            chunk = para[idx : end_idx + len(end_needle)].strip()
        else:
            chunk = para[idx : idx + max_len].strip()
        assert chunk, f"Chunk vazio em {src['slug']}/{section_id}"
        return chunk
    raise AssertionError(f"needle não encontrado em {src['slug']}/{section_id}: {needle!r}")


def write_bi(slug: str, title_pt: str, pg_id: int, year: str, sections: list[dict]) -> None:
    doc = {
        "slug": slug,
        "titlePt": title_pt,
        "subtitle": f"Edição Bilíngue Comentada — Alemão (Gutenberg #{pg_id}) + PT-BR",
        "originalLang": "de",
        "originalLangName": "Alemão",
        "originalSourceUrl": f"https://www.gutenberg.org/ebooks/{pg_id}",
        "originalSourceLabel": f"Alemão (Project Gutenberg #{pg_id} · {year})",
        "originalLicense": "Domínio Público · Project Gutenberg",
        "translationMethod": "Tradução didática e comentada por IA (PT-BR) a partir do texto original em Alemão.",
        "sections": sections,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"{slug}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n_pairs = sum(len(s["pairs"]) for s in sections)
    print(f"✓ {slug:28s} | {len(sections)} seções | {n_pairs} pares")


def build_aufklarung() -> None:
    s = load_src("o-que-e-esclarecimento")
    write_bi("o-que-e-esclarecimento", "O Que é Esclarecimento?", 30821, "1784", [
        {
            "id": "sapere-aude",
            "title": "Sapere aude! — A Saída da Menoridade",
            "stephanus": "A 481",
            "summary": "A definição célebre de Esclarecimento como coragem de servir-se do próprio entendimento sem a direção alheia.",
            "pairs": [{
                "stephanus": "§1",
                "speaker": "Kant",
                "original": grab(s, "sapere-aude", "Aufklärung ist der Ausgang des Menschen", "deines eigenen Verstandes zu bedienen!"),
                "pt": "Esclarecimento é a saída do ser humano de sua menoridade, da qual ele próprio é culpado. A menoridade é a incapacidade de fazer uso do próprio entendimento sem a direção de outro indivíduo. O ser humano é o próprio culpado dessa menoridade se a causa dela não reside na falta de entendimento, mas na falta de decisão e coragem de servir-se de si mesmo sem a direção de outrem. Sapere aude! Tem coragem de fazer uso de teu próprio entendimento!",
                "note": "Esta é a formulação programática da [[aufklarung|Aufklärung]]: a emancipação não exige mais inteligência, mas coragem intelectual e [[autonomia-moral|autonomia]].",
            }],
        },
        {
            "id": "preguica-e-covardia",
            "title": "Preguiça e Covardia como Tutores Voluntários",
            "stephanus": "A 481–482",
            "summary": "Por que tantos permanecem confortavelmente na menoridade e aceitam tutores que pensam por eles.",
            "pairs": [{
                "stephanus": "§2",
                "speaker": "Kant",
                "original": grab(s, "sapere-aude", "Faulheit und Feigheit sind die Ursachen", "Es ist so bequem, unmündig zu sein."),
                "pt": "Preguiça e covardia são as causas pelas quais tão grande parte dos seres humanos, depois que a natureza há muito os libertou da direção alheia, continua de bom grado a permanecer menor durante toda a vida, e pelas quais se torna tão fácil a outros erigirem-se em seus tutores. É tão cômodo ser menor!",
                "note": "Kant diagnostica a servidão voluntária antes mesmo da censura estatal: o livro que substitui o entendimento e o diretor espiritual que substitui a consciência tornam a obediência confortável.",
            }],
        },
        {
            "id": "uso-publico-privado",
            "title": "Uso Público × Uso Privado da Razão",
            "stephanus": "A 484",
            "summary": "A distinção decisiva entre falar como cidadão-estudioso diante do público leitor e exercer um cargo institucional.",
            "pairs": [{
                "stephanus": "§5",
                "speaker": "Kant",
                "original": grab(s, "uso-publico-privado", "Ich verstehe aber unter dem öffentlichen Gebrauche", "von seiner Vernunft machen darf."),
                "pt": "Entendo, porém, por uso público de sua própria razão aquele que qualquer pessoa, enquanto estudioso, faz dela diante do público inteiro do mundo leitor. Denomino uso privado aquele que é permitido fazer de sua razão em determinado posto civil ou cargo que lhe foi confiado.",
                "note": "A inversão surpreende o leitor moderno: no cargo (oficial, sacerdote, funcionário) o uso é *privado* e limitado; diante da esfera pública dos leitores, o uso é *público* e deve ser irrestritamente livre.",
            }],
        },
        {
            "id": "epoca-de-esclarecimento",
            "title": "Época de Esclarecimento, não Época Esclarecida",
            "stephanus": "A 491",
            "summary": "O esclarecimento é um processo histórico aberto, nunca uma conquista concluída de uma vez por todas.",
            "pairs": [{
                "stephanus": "§10",
                "speaker": "Kant",
                "original": grab(s, "epoca-de-esclarecimento", "Wenn denn nun gefragt wird: leben wir jetzt", "daran fehlt noch sehr viel."),
                "pt": "Se agora for perguntado: vivemos atualmente numa época esclarecida? A resposta é: não, mas certamente numa época de esclarecimento. Ainda falta muito para que os seres humanos, tal como as coisas estão, sejam capazes ou ao menos possam ser colocados em condições de servir-se com segurança e bem de seu próprio entendimento em matéria religiosa sem direção alheia.",
                "note": "Kant antecipa a compreensão crítica da modernidade como tarefa inacabada — um diálogo direto com o ceticismo de Montaigne e com o projeto republicano de [[paz-perpetua|À Paz Perpétua]].",
            }],
        },
    ])


def build_paz_perpetua() -> None:
    s = load_src("a-paz-perpetua")
    write_bi("a-paz-perpetua", "À Paz Perpétua", 46873, "1795", [
        {
            "id": "artigos-preliminares",
            "title": "1º Artigo Preliminar — Fim da Paz como Trégua",
            "stephanus": "Seção I, Art. 1",
            "summary": "Nenhum tratado de paz merece esse nome se contiver reservas secretas para uma guerra futura.",
            "pairs": [{
                "stephanus": "Art. Prel. 1",
                "speaker": "Kant",
                "original": grab(s, "artigos-preliminares", "1. »Es soll kein Friedensschluß", "gemacht worden.«"),
                "pt": "1. «Não deve considerar-se válido nenhum tratado de paz que tenha sido feito com a reserva secreta de matéria para uma guerra futura.»",
                "note": "Os seis artigos preliminares funcionam como condições negativas indispensáveis para sair do estado de natureza armado descrito por Hobbes no *Leviatã*.",
            }],
        },
        {
            "id": "artigo-definitivo-1",
            "title": "1º Artigo Definitivo — A Constituição Republicana",
            "stephanus": "Seção II, Art. 1",
            "summary": "Quando os cidadãos decidem se haverá guerra, pensam duas vezes antes de arcar com seus custos.",
            "pairs": [{
                "stephanus": "Art. Def. 1",
                "speaker": "Kant",
                "original": grab(s, "artigo-definitivo-1", "Die bürgerliche Verfassung in jedem Staat", "republikanisch seyn."),
                "pt": "A constituição civil em cada Estado deve ser republicana.",
                "note": "Para Kant, república não se opõe à monarquia constitucional, mas ao despotismo: funda-se na liberdade, na dependência de uma legislação comum e na igualdade jurídica dos cidadãos.",
            }],
        },
        {
            "id": "artigo-definitivo-2",
            "title": "2º Artigo Definitivo — Federação de Estados Livres",
            "stephanus": "Seção II, Art. 2",
            "summary": "O direito internacional exige uma aliança pacífica entre nações soberanas, não um superestado despótico.",
            "pairs": [{
                "stephanus": "Art. Def. 2",
                "speaker": "Kant",
                "original": grab(s, "artigo-definitivo-2", "Das Völkerrecht soll auf einen FÖDERALISM", "gegründet seyn."),
                "pt": "O direito das gentes deve fundar-se em um federalismo de Estados livres.",
                "note": "A [[paz-perpetua|paz perpétua]] rejeita tanto a anarquia bélica permanente quanto a tirania de uma monarquia universal — antecipando organismos multilaterais modernos.",
            }],
        },
        {
            "id": "artigo-definitivo-3",
            "title": "3º Artigo Definitivo — Direito Cosmopolita e Hospitalidade",
            "stephanus": "Seção II, Art. 3",
            "summary": "Todo estrangeiro tem o direito de não ser tratado como inimigo ao chegar ao solo de outro povo.",
            "pairs": [{
                "stephanus": "Art. Def. 3",
                "speaker": "Kant",
                "original": grab(s, "artigo-definitivo-3", "»Das WELTBÜRGERRECHT soll auf Bedingungen", "eingeschränkt seyn.«"),
                "pt": "«O direito cosmopolita deve limitar-se às condições da hospitalidade universal.»",
                "note": "Kant sublinha que não se trata de mera filantropia, mas de direito jurídico: a superfície esférica da Terra obriga os povos a conviverem sob regras comuns, criticando o colonialismo predatório.",
            }],
        },
    ])


def build_kpv() -> None:
    s = load_src("critica-da-razao-pratica")
    write_bi("critica-da-razao-pratica", "Crítica da Razão Prática", 49543, "1788", [
        {
            "id": "lei-fundamental",
            "title": "A Lei Fundamental da Razão Prática Pura",
            "stephanus": "Ak. V, 30 (§7)",
            "summary": "A formulação do imperativo categórico como lei universal da vontade livre.",
            "pairs": [{
                "stephanus": "Livro I, §7",
                "speaker": "Kant",
                "original": grab(s, "analitica-principios", "Handle so, daß die Maxime deines Willens", "gelten könne."),
                "pt": "Age de tal modo que a máxima de tua vontade possa sempre valer ao mesmo tempo como princípio de uma legislação universal.",
                "note": "O [[imperativo-categorico|imperativo categórico]] não impõe um catálogo externo de regras; ele testa se a intenção subjetiva (*máxima*) sobrevive à universalização racional sem contradição.",
            }],
        },
        {
            "id": "autonomia-heteronomia",
            "title": "Autonomia × Heteronomia da Vontade",
            "stephanus": "Ak. V, 33 (§8)",
            "summary": "Somente a vontade que dá a si mesma sua própria lei é verdadeiramente moral e livre.",
            "pairs": [{
                "stephanus": "Livro I, §8",
                "speaker": "Kant",
                "original": grab(s, "analitica-principios", "Die Autonomie des Willens ist das alleinige Princip", "Sittlichkeit des Willens entgegen."),
                "pt": "A autonomia da vontade é o único princípio de todas as leis morais e dos deveres conformes a elas: toda heteronomia do arbítrio, ao contrário, não apenas não funda obrigação alguma, mas antes se opõe ao princípio desta e à moralidade da vontade.",
                "note": "A [[autonomia-moral|autonomia moral]] distingue o dever puro (agir *por* respeito à lei) de ações interessadas ou condicionadas por medo, prazer ou autoridade externa.",
            }],
        },
        {
            "id": "postulados-praticos",
            "title": "Os Postulados da Razão Prática",
            "stephanus": "Ak. V, 132",
            "summary": "Liberdade, imortalidade e Deus retornam não como dogmas teóricos, mas como exigências práticas da moralidade.",
            "pairs": [{
                "stephanus": "Livro II, Cap. II",
                "speaker": "Kant",
                "original": grab(s, "dialetica-postulados", "Diese Postulate sind nicht theoretische Dogmata", "nicht anmaßen könnte."),
                "pt": "Esses postulados não são dogmas teóricos, mas pressuposições sob um ponto de vista necessariamente prático; portanto, não ampliam o conhecimento especulativo, mas conferem às ideias da razão especulativa em geral (mediante sua relação com o prático) realidade objetiva e as legitimam para conceitos cuja possibilidade ela de outro modo não poderia sequer ousar afirmar.",
                "note": "Depois de limitar a metafísica teórica na *Crítica da Razão Pura*, Kant mostra que o que não pode ser *demonstrado* cientificamente pode ser *postulado* racionalmente para pensar a coerência do Sumo Bem.",
            }],
        },
        {
            "id": "ceu-estrelado",
            "title": "Conclusão: O Céu Estrelado e a Lei Moral",
            "stephanus": "Ak. V, 161",
            "summary": "Uma das passagens mais célebres de toda a história da filosofia — inscrita no túmulo de Kant em Königsberg.",
            "pairs": [{
                "stephanus": "Beschluß",
                "speaker": "Kant",
                "original": grab(s, "conclusao", "Zwei Dinge erfüllen das Gemüth", "Bewußtsein meiner Existenz."),
                "pt": "Duas coisas enchem o ânimo de admiração e veneração sempre novas e crescentes, quanto mais frequentemente e com maior constância a reflexão delas se ocupa: o céu estrelado acima de mim e a lei moral dentro de mim. Não preciso procurar nenhuma delas como encobertas em trevas ou no transcendente, fora do meu horizonte, nem simplesmente supô-las; vejo-as diante de mim e as vinculo imediatamente à consciência de minha existência.",
                "note": "Síntese poética das duas grandes Críticas: o céu estrelado representa o mundo físico dos [[fenomeno-e-numeno|fenômenos]] governado pelas leis da natureza; a lei moral revela nossa dignidade como seres livres.",
            }],
        },
    ])


def build_krv() -> None:
    s = load_src("critica-da-razao-pura")
    write_bi("critica-da-razao-pura", "Crítica da Razão Pura", 6343, "1787 (B)", [
        {
            "id": "revolucao-copernicana",
            "title": "A Revolução Copernicana (Prefácio B)",
            "stephanus": "B XVI",
            "summary": "Em vez de o conhecimento apenas se conformar aos objetos, os objetos da experiência se conformam às estruturas do sujeito.",
            "pairs": [{
                "stephanus": "Vorrede B, XVI",
                "speaker": "Kant",
                "original": grab(s, "vorrede-b", "Bisher nahm man an, alle unsere Erkenntnis", "unter dieser Voraussetzung zunichte."),
                "pt": "Até agora supunha-se que todo o nosso conhecimento tivesse de regular-se pelos objetos; mas todas as tentativas de estabelecer algo sobre eles a priori por meio de conceitos, com que nosso conhecimento fosse ampliado, fracassaram sob essa pressuposição.",
                "note": "Com essa [[revolucao-copernicana|Revolução Copernicana]], Kant responde ao ceticismo de Hume sobre a causalidade sem recair no dogmatismo racionalista anterior.",
            }],
        },
        {
            "id": "juizos-sinteticos",
            "title": "Como São Possíveis Juízos Sintéticos a Priori?",
            "stephanus": "B 19",
            "summary": "A pergunta central que organiza toda a crítica da razão teórica.",
            "pairs": [{
                "stephanus": "Einleitung VI, B 19",
                "speaker": "Kant",
                "original": grab(s, "einleitung", "Die eigentliche Aufgabe der reinen Vernunft", "a priori möglich?"),
                "pt": "A tarefa propriamente dita da razão pura está agora contida na pergunta: como são possíveis juízos sintéticos a priori?",
                "note": "Os [[juizo-sintetico-a-priori|juízos sintéticos a priori]] reúnem o melhor de dois mundos: ampliam nosso conhecimento (sintéticos) e valem de forma necessária e universal (a priori), como na matemática e nos princípios da física.",
            }],
        },
        {
            "id": "estetica-espaco",
            "title": "O Espaço como Forma Pura da Intuição",
            "stephanus": "B 38",
            "summary": "O espaço não é uma coisa entre as coisas, mas a condição subjetiva que torna possível toda experiência externa.",
            "pairs": [{
                "stephanus": "Estética §2, B 38",
                "speaker": "Kant",
                "original": grab(s, "estetica-espaco", "Der Raum ist eine notwendige Vorstellung", "Erscheinungen zum Grunde liegt."),
                "pt": "O espaço é uma representação necessária a priori que serve de fundamento a todas as intuições externas. Nunca se pode formar a representação de que não haja espaço, embora seja perfeitamente pensável que nele não se encontre objeto algum. Ele é considerado, pois, como a condição de possibilidade dos fenômenos, e não como uma determinação dependente deles, sendo uma representação a priori que necessariamente fundamenta os fenômenos externos.",
                "note": "Na [[estetica-transcendental|Estética Transcendental]], espaço e tempo são as duas lentes a priori da sensibilidade humana — não propriedades da coisa em si.",
            }],
        },
        {
            "id": "pensamentos-vazios",
            "title": "Pensamentos Vazios e Intuições Cegas",
            "stephanus": "B 75",
            "summary": "A síntese clássica entre empirismo (sensibilidade) e racionalismo (entendimento).",
            "pairs": [{
                "stephanus": "Lógica, B 75",
                "speaker": "Kant",
                "original": grab(s, "logica-introducao", "Gedanken ohne Inhalt sind leer", "kann Erkenntnis entspringen."),
                "pt": "Pensamentos sem conteúdo são vazios; intuições sem conceitos são cegas. Por isso é tão necessário tornar seus conceitos sensíveis (isto é, acrescentar-lhes o objeto na intuição) quanto tornar suas intuições compreensíveis (isto é, submetê-las a conceitos). Ambas as faculdades ou capacidades tampouco podem trocar suas funções. O entendimento nada pode intuir, e os sentidos nada podem pensar. Somente da sua união pode brotar o conhecimento.",
                "note": "Essa fórmula reconcilia Locke/Hume e Descartes/Leibniz: os sentidos fornecem matéria, mas as [[categorias-do-entendimento|categorias do entendimento]] dão forma inteligível.",
            }],
        },
        {
            "id": "fenomeno-numeno",
            "title": "O Conceito Limite de Númeno (Coisa em Si)",
            "stephanus": "B 307",
            "summary": "Não podemos conhecer a coisa em si, mas podemos pensá-la sem contradição como limite da sensibilidade.",
            "pairs": [{
                "stephanus": "Analítica, B 307",
                "speaker": "Kant",
                "original": grab(s, "fenomeno-numeno", "Der Begriff eines Noumenon", "einzige mögliche Art der Anschauung sei."),
                "pt": "O conceito de um númeno, isto é, de uma coisa que não deve de modo algum ser pensada como objeto dos sentidos, mas como uma coisa em si mesma (meramente por meio de um entendimento puro), não é de modo algum contraditório; pois não se pode afirmar da sensibilidade que seja o único modo possível de intuição.",
                "note": "A distinção entre [[fenomeno-e-numeno|fenômeno e númeno]] é a peça-chave que tanto limita o saber especulativo quanto abre espaço para a liberdade moral na *Crítica da Razão Prática* — e mais tarde será reinterpretada por Schopenhauer como Vontade e criticada por Hegel.",
            }],
        },
    ])


def build_hegel() -> None:
    s = load_src("fenomenologia-do-espirito")
    write_bi("fenomenologia-do-espirito", "Fenomenologia do Espírito", 6698, "1807", [
        {
            "id": "verdadeiro-e-o-todo",
            "title": "Prefácio — O Verdadeiro é o Todo",
            "stephanus": "Vorrede, §20",
            "summary": "A verdade não é um enunciado isolado nem uma moeda cunhada, mas o resultado vivo de todo um percurso histórico e conceitual.",
            "pairs": [{
                "stephanus": "Vorrede",
                "speaker": "Hegel",
                "original": grab(s, "vorrede", "Das Wahre ist das Ganze.", "Schein von Widerspruch zurecht."),
                "pt": "O verdadeiro é o todo. O todo, porém, é apenas a essência que se consuma mediante o seu desenvolvimento. Do Absoluto deve dizer-se que ele é essencialmente resultado, que somente no fim é aquilo que é em verdade; e justamente nisto consiste sua natureza: ser algo efetivo, sujeito ou vir-a-ser-de-si-mesmo. Por mais contraditório que possa parecer que o Absoluto deva ser concebido essencialmente como resultado, uma pequena reflexão dissipa essa aparência de contradição.",
                "note": "Contra as verdades estáticas da tradição, Hegel pensa a verdade como processo e [[aufhebung|Aufhebung]] — a própria jornada das figuras do [[espirito-geist|Espírito]].",
            }],
        },
        {
            "id": "certeza-sensivel",
            "title": "Certeza Sensível — A Dialética do Agora e da Noite",
            "stephanus": "Cap. I",
            "summary": "Ao tentar dizer o que é mais imediato ('agora é noite'), a consciência descobre que a linguagem já é universal.",
            "pairs": [{
                "stephanus": "I. Certeza Sensível",
                "speaker": "Hegel",
                "original": grab(s, "certeza-sensivel", "Auf die Frage: Was ist das Itzt?", "Das Itzt ist die Nacht."),
                "pt": "À pergunta: que é o Agora? respondemos, por exemplo: o Agora é a noite.",
                "note": "Hegel escreve o 'agora' no papel e volta a lê-lo ao meio-dia: a verdade imediata já se tornou falsa. O que sobrevive não é o instante particular, mas o *conceito universal* de Agora.",
            }],
        },
        {
            "id": "senhor-e-escravo",
            "title": "Reconhecimento e Dialética do Senhor e do Escravo",
            "stephanus": "Cap. IV.A",
            "summary": "A autoconsciência humana não nasce solitária: ela só existe plenamente quando é reconhecida por outra autoconsciência.",
            "pairs": [{
                "stephanus": "IV.A · Herrschaft und Knechtschaft",
                "speaker": "Hegel",
                "original": grab(s, "senhor-e-escravo", "Das Selbstbewußtsein ist an und für sich", "nur als ein Anerkanntes."),
                "pt": "A autoconsciência é em si e para si quando e porque ela é em si e para si para uma outra; isto é, ela existe apenas como algo reconhecido.",
                "note": "Este é o ponto de partida da [[dialetica-senhor-escravo|Dialética do Senhor e do Escravo]]: ao submeter o outro para obter reconhecimento, o senhor torna-se dependente do trabalho servil, enquanto o escravo transforma o mundo e conquista autonomia.",
            }],
        },
        {
            "id": "consciencia-infeliz",
            "title": "A Consciência Infeliz",
            "stephanus": "Cap. IV.B",
            "summary": "A experiência dolorosa de um espírito cindido entre o finito mutável e o infinito imutável que projeta fora de si.",
            "pairs": [{
                "stephanus": "IV.B",
                "speaker": "Hegel",
                "original": grab(s, "consciencia-infeliz", "Dieses unglückliche, in sich entzweite Bewußtsein", "ausgetrieben werden."),
                "pt": "Essa consciência infeliz, cindida em si mesma, precisa portanto — já que essa contradição de sua essência é uma só consciência — ter sempre em uma consciência também a outra, e assim ser imediatamente expulsa de cada uma no exato instante em que julga ter alcançado a vitória e a quietude da unidade.",
                "note": "A [[consciencia-infeliz|consciência infeliz]] expressa historicamente o dilaceramento entre o mundo terreno e o além transcendental — uma etapa necessária antes da reconciliação racional.",
            }],
        },
        {
            "id": "saber-absoluto",
            "title": "O Saber Absoluto",
            "stephanus": "Cap. VIII",
            "summary": "O ponto de chegada onde o Espírito reconhece toda a alteridade do mundo histórico como expressão de si mesmo.",
            "pairs": [{
                "stephanus": "VIII. Saber Absoluto",
                "speaker": "Hegel",
                "original": grab(s, "saber-absoluto", "Diese letzte Gestalt des Geistes", "oder das begreifende Wissen."),
                "pt": "Essa última figura do Espírito — o Espírito que confere a seu conteúdo completo e verdadeiro ao mesmo tempo a forma do Si-mesmo, realizando assim seu conceito e permanecendo em seu conceito nessa realização — é o saber absoluto; é o Espírito que se sabe na figura do Espírito, ou o saber que concebe.",
                "note": "O [[saber-absoluto|saber absoluto]] não significa onisciência enciclopédica, mas a superação da cisão radical entre sujeito e objeto que assombrava a filosofia desde Descartes e Kant.",
            }],
        },
    ])


def main() -> None:
    build_aufklarung()
    build_paz_perpetua()
    build_kpv()
    build_krv()
    build_hegel()


if __name__ == "__main__":
    main()

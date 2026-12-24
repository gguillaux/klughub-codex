#!/usr/bin/env python3
"""Gera edições bilíngues comentadas em data/bilingual/<slug>.json a partir dos textos
em domínio público já estruturados em data/sources/<slug>.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "data" / "sources"
OUT_DIR = ROOT / "data" / "bilingual"

_CACHE: dict[str, dict] = {}


def get_source_para(slug: str, sec_id: str, index: int) -> str:
    if slug not in _CACHE:
        _CACHE[slug] = json.loads((SOURCES_DIR / f"{slug}.json").read_text(encoding="utf-8"))
    sec = next(s for s in _CACHE[slug]["sections"] if s["id"] == sec_id)
    return sec["paragraphs"][index]


def build_apology() -> dict:
    slug = "apologia-de-socrates"
    return {
        "slug": slug,
        "title": "Apologia de Sócrates",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "translationMethod": "Tradução por IA (PT-BR) a partir de Benjamin Jowett (domínio público)",
        "sourceRef": "Project Gutenberg #1656",
        "sections": [
            {
                "id": "abertura",
                "title": "Abertura perante o Tribunal",
                "stephanus": "17a–18a",
                "summary": "Sócrates abre sua defesa desmontando a acusação de que seria um orador habilidoso e reivindica a linguagem simples da praça pública.",
                "pairs": [
                    {
                        "stephanus": "17a–18a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 0),
                        "pt": "Não sei, atenienses, de que maneira meus acusadores vos impressionaram; mas sei que quase me fizeram esquecer quem eu sou, tão persuasivamente falaram — e, no entanto, dificilmente proferiram uma única palavra de verdade. Entre as muitas falsidades que disseram, houve uma que me deixou verdadeiramente assombrado: quando advertiram que deveis ficar de sobreaviso para não vos deixardes enganar pela força da minha eloquência. Dizer isso quando estavam certos de ser desmentidos assim que eu abrisse a boca e provasse não ser de modo algum um grande orador pareceu-me o cúmulo da desfaçatez — a menos que por força da eloquência entendam a força da verdade; se for esse o sentido, admito que sou eloquente. Mas de quão diferente maneira da deles! Bem, como eu dizia, eles quase não falaram verdade alguma; de mim, porém, ouvireis toda a verdade: não, contudo, num discurso ensaiado e enfeitado de palavras e frases à maneira deles. Não, por Zeus! Usarei as palavras e os argumentos que me ocorrerem no momento, pois confio na justiça da minha causa; e, na minha idade, não me convém apresentar-me diante de vós, homens de Atenas, no papel de um jovem orador — que ninguém espere isso de mim. Devo pedir-vos ainda um favor: se me defender à minha maneira habitual e me ouvirdes usar as palavras que costumo empregar na ágora, junto às mesas dos cambistas ou em qualquer outro lugar, peço que não vos surpreendais nem me interrompais por isso. Pois tenho mais de setenta anos e, comparecendo agora pela primeira vez a um tribunal, sou inteiramente estranho à linguagem deste lugar; por isso, gostaria que me tratásseis como a um verdadeiro estrangeiro, a quem perdoaríeis se falasse em sua língua natal e segundo o costume de sua terra. Faço-vos um pedido injusto? Não presteis atenção ao modo de falar, seja bom ou ruim; pensai apenas na verdade das minhas palavras e dai ouvidos a ela: ao orador cabe falar a verdade e ao juiz decidir com justiça.",
                        "note": "Repare na ironia socrática logo na abertura: ao negar ser um 'orador' e redefinir eloquência como 'força da verdade', Sócrates traça a fronteira entre retórica sofística (persuadir a qualquer custo) e filosofia (prestar contas da verdade). O pedido para ser tratado como 'estrangeiro' expõe o abismo entre o diálogo da ágora e a teatralidade dos tribunais."
                    }
                ]
            },
            {
                "id": "oraculo-delfos",
                "title": "O Oráculo de Delfos e a Sabedoria Humana",
                "stephanus": "20e–21d",
                "summary": "Para explicar sua má fama, Sócrates relata a pergunta de seu amigo Querofonte ao oráculo de Apolo em Delfos.",
                "pairs": [
                    {
                        "stephanus": "20e–21b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 5),
                        "pt": "Talvez algum de vós, atenienses, objete: 'Mas, Sócrates, qual é a origem dessas acusações contra ti? Certamente fizeste algo estranho! Todos esses boatos e conversas sobre ti não teriam surgido se fosses igual aos outros homens: dize-nos, então, qual é a causa disso, pois lamentaríamos julgar-te apressadamente.' Considero esse desafio justo e tentarei explicar por que me chamam sábio e tenho tão má reputação. Prestai atenção, portanto. Embora alguns de vós possam pensar que estou brincando, declaro que vos direi toda a verdade. Homens de Atenas, essa reputação provém de uma certa espécie de sabedoria que possuo. Se me perguntais que espécie é essa, respondo: uma sabedoria talvez alcançável pelo ser humano, pois até esse ponto inclino-me a crer que sou sábio; já as pessoas de quem falava possuem uma sabedoria sobre-humana que talvez eu não saiba descrever, pois não a possuo — e quem diz que a possuo fala falsamente e difama o meu caráter. E aqui, homens de Atenas, peço que não me interrompais, mesmo que eu pareça dizer algo extravagante. Pois a palavra que direi não é minha. Remeter-vos-ei a uma testemunha digna de crédito: o Deus de Delfos. Ele vos dirá sobre minha sabedoria, se alguma tenho, e de que tipo ela é. Certamente conhecestes Querofonte; foi amigo meu desde cedo, e também vosso, pois partilhou o recente exílio do povo e regressou convosco. Pois bem, Querofonte, como sabeis, era muito impetuoso em tudo que fazia; foi a Delfos e ousou perguntar ao oráculo — peço novamente que não me interrompais — se havia alguém mais sábio do que eu, e a profetisa pítia respondeu que nenhum homem era mais sábio. O próprio Querofonte já morreu; mas seu irmão, que está aqui no tribunal, confirmará a verdade do que digo.",
                        "note": "Sócrates recorre a Apolo — deus central de Atenas — como testemunha de defesa, invertendo a acusação de impiedade. A 'sabedoria humana' (anthropínē sophía) consiste em reconhecer os limites do próprio saber."
                    },
                    {
                        "stephanus": "21b–21c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 6),
                        "pt": "Por que menciono isso? Porque vou explicar por que tenho tão má fama. Quando ouvi a resposta, disse a mim mesmo: 'Que pode significar o deus? Qual é a interpretação de seu enigma? Pois sei que não tenho sabedoria alguma, nem pequena nem grande. Que quer ele dizer, então, ao afirmar que sou o mais sábio dos homens? Contudo, ele é um deus e não pode mentir; isso contrariaria sua natureza.' Depois de longa reflexão, pensei num método para testar a questão. Refleti que, se eu apenas encontrasse um homem mais sábio do que eu, poderia ir ao deus com uma refutação nas mãos. Diria a ele: 'Eis aqui um homem mais sábio do que eu; mas tu disseste que eu era o mais sábio.' Assim, fui ter com um homem que tinha reputação de sábio e o examinei — não preciso mencionar seu nome; basta dizer que era um político — e eis o resultado: ao conversar com ele, não pude deixar de pensar que ele não era realmente sábio, embora fosse considerado sábio por muitos e, mais ainda, por si mesmo. E então tentei mostrar-lhe que ele se julgava sábio, mas não era; a consequência foi que ele me odiou, e sua inimizade foi partilhada por vários dos presentes. Ao retirar-me, concluí comigo mesmo: sou mais sábio do que este homem; pois nenhum de nós sabe realmente nada de belo ou bom, mas ele julga saber algo quando não sabe; eu, porém, não sei e tampouco julgo saber. Nesse pequeno ponto, pois, pareço ser mais sábio do que ele: não presumo saber aquilo que não sei.",
                        "note": "Nasce aqui a famosa paráfrase 'só sei que nada sei' (embora Sócrates não pronuncie exatamente essa frase literal). O exame dos políticos, poetas e artesãos desencadeia o elenchus público — e a hostilidade social que leva ao processo de 399 a.C."
                    }
                ]
            },
            {
                "id": "interrogatorio-meleto",
                "title": "O Interrogatório de Meleto",
                "stephanus": "24c–24e",
                "summary": "Um exemplo magistral de elenchus no tribunal: Sócrates força seu acusador a entrar em contradição diante dos juízes.",
                "pairs": [
                    {
                        "stephanus": "24c–24d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 12),
                        "pt": "Vem cá, Meleto, e deixa-me fazer-te uma pergunta. Tu te preocupas muito com o aperfeiçoamento da juventude?",
                        "note": "Sócrates traz a técnica da ágora para dentro do júri, transformando uma defesa passiva em investigação ativa."
                    },
                    {
                        "stephanus": "24d",
                        "speaker": "Meleto",
                        "original": get_source_para(slug, "secao-1", 13),
                        "pt": "Sim, preocupo-me.",
                        "note": "Uma concessão aparentemente inofensiva que abre a armadilha dialética."
                    },
                    {
                        "stephanus": "24d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 14),
                        "pt": "Dize aos juízes, então, quem é o seu aperfeiçoador; pois deves sabê-lo, já que tiveste o cuidado de descobrir quem a corrompe e me citas e acusas diante deles. Fala, pois, e dize aos juízes quem é quem a torna melhor. — Observai, Meleto, que estás em silêncio e não sabes o que dizer. Mas não há desonra nisso, e não é prova cabal do que digo, a saber, que tu não deste à questão um pensamento sério? Fala, amigo, quem torna os jovens melhores?",
                        "note": "O silêncio de Meleto é enfatizado perante os 500 juízes: quem acusa alguém de corromper precisa saber definir o que seria educar corretamente."
                    },
                    {
                        "stephanus": "24d–24e",
                        "speaker": "Meleto",
                        "original": get_source_para(slug, "secao-1", 15),
                        "pt": "As leis.",
                        "note": "Resposta impessoal e evasiva — que permitirá a Sócrates cobrar quem conhece e aplica essas leis."
                    },
                    {
                        "stephanus": "24e",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 16),
                        "pt": "Mas não é isso, meu bom senhor, o que quero saber. Quero saber quem é a pessoa que, em primeiro lugar, conhece as leis.",
                        "note": "Pouco adiante, Meleto afirmará que todos os atenienses (juízes, conselheiros, cidadãos) melhoram os jovens e só Sócrates os corrompe — uma tese absurda quando comparada à analogia do adestrador de cavalos."
                    }
                ]
            },
            {
                "id": "tavao-de-atenas",
                "title": "O Tavão de Atenas e o Daimonion",
                "stephanus": "30e–31e",
                "summary": "A metáfora mais célebre do papel social do filósofo: uma mosca incômoda que impede a cidade de adormecer.",
                "pairs": [
                    {
                        "stephanus": "30e–31c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-4", 3),
                        "pt": "E agora, atenienses, não vou argumentar por mim mesmo, como talvez penseis, mas por vós, para que não pequeis contra Deus condenando-me, a mim que sou uma dádiva dele para vós. Pois, se me matardes, não encontrareis facilmente um sucessor que — se me permitis uma figura risível — foi posto por Deus junto à cidade como um tavão junto a um cavalo grande e nobre, mas lerdo por seu próprio tamanho, que precisa ser despertado para a vida. Eu sou esse tavão que Deus deu à cidade, e durante todo o dia, em toda parte, estou sempre agarrado a vós, despertando, persuadindo e repreendendo cada um de vós. Não encontrareis facilmente outro como eu, e por isso vos aconselharia a poupar-me. Talvez vos sintais irritados (como quem é bruscamente despertado do sono) e penseis que podeis facilmente abater-me, como aconselha Ânito, para então continuar dormindo pelo resto de vossas vidas — a menos que Deus, em seu cuidado por vós, vos envie outro tavão. Quando digo que vos sou dado por Deus, a prova de minha missão é esta: se eu fosse como os outros homens, não teria negligenciado todos os meus próprios interesses nem assistido pacientemente ao seu descuido durante todos esses anos para ocupar-me dos vossos, abordando cada um individualmente como um pai ou irmão mais velho e exortando-vos à virtude; tal conduta, digo eu, não seria comum à natureza humana. Se eu tivesse lucrado algo ou cobrado pelas minhas exortações, haveria algum sentido nisso; mas agora, como podeis ver, nem mesmo a audácia dos meus acusadores ousa dizer que alguma vez exigi ou pedi pagamento a alguém — disso não têm testemunha alguma. E tenho uma testemunha suficiente da verdade do que digo: a minha pobreza.",
                        "note": "A metáfora do 'tavão' (mýōps) define o papel crítico e democrático da filosofia: manter o poder, a opinião pública e as instituições despertas. A pobreza voluntária refuta a equiparação com os sofistas pagos."
                    },
                    {
                        "stephanus": "31c–31e",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-4", 4),
                        "pt": "Talvez alguém estranhe por que ando por aí em particular dando conselhos e ocupando-me das questões dos outros, mas não ouso apresentar-me em público para aconselhar o Estado. Dir-vos-ei a razão. Já me ouvistes falar em vários momentos e lugares de um oráculo ou sinal que me sobrevém — justamente a divindade que Meleto ridiculariza na acusação. Esse sinal, que é uma espécie de voz, começou a visitar-me quando eu era criança; ele sempre me proíbe, mas nunca me ordena fazer algo que estou prestes a realizar. É isso que me dissuade de ser político. E com razão, penso eu. Pois estou certo, homens de Atenas, de que se eu tivesse entrado na política, teria perecido há muito tempo e não teria feito bem algum nem a vós nem a mim mesmo. E não vos ofendais por vos dizer a verdade: a verdade é que nenhum homem que declare guerra contra vós ou qualquer outra multidão, lutando honestamente contra as muitas ilegalidades e injustiças que se praticam num Estado, salvará a própria vida; quem luta pelo justo, se quiser viver ao menos por um breve período, deve permanecer na esfera privada e não na pública.",
                        "note": "O daimonion atua como freio negativo da consciência. Sócrates lembra indiretamente episódios históricos reais em que resistiu à pressão popular e aos Trinta Tiranos em defesa da lei."
                    }
                ]
            },
            {
                "id": "vida-nao-examinada",
                "title": "A Vida Não Examinada",
                "stephanus": "37e–38b",
                "summary": "Já declarado culpado, Sócrates recusa o silêncio e o exílio, cunhando a frase mais icônica da filosofia ocidental.",
                "pairs": [
                    {
                        "stephanus": "37e–38b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-4", 13),
                        "pt": "Alguém dirá: 'Sim, Sócrates, mas não poderias ficar calado e partir para uma cidade estrangeira, onde ninguém te incomodaria?' Tenho agora grande dificuldade em fazer-vos compreender minha resposta a isso. Pois se vos disser que fazer o que propondes seria desobedecer ao Deus e que por isso não posso ficar calado, não acreditareis que falo sério; e se disser ainda que conversar diariamente sobre a virtude e sobre as demais coisas a respeito das quais me ouvis examinar a mim mesmo e aos outros é o maior bem do ser humano, e que uma vida não examinada não vale a pena ser vivida, menos ainda acreditareis em mim. Contudo, digo o que é verdade, ainda que seja difícil persuadir-vos disso. Além disso, nunca me habituei a pensar que mereço sofrer algum mal. Se eu tivesse dinheiro, poderia ter estimado a multa segundo o que pudesse pagar, e não teria saído tão prejudicado. Mas não tenho nenhum, e por isso devo pedir-vos que proporcioneis a multa às minhas posses. Bem, talvez eu pudesse pagar uma mina, e portanto proponho essa pena; mas Platão, Críton, Critobulo e Apolodoro, meus amigos aqui presentes, pedem-me que diga trinta minas, e eles serão os fiadores. Que trinta minas seja, então, a pena; por essa soma eles vos serão garantia suficiente.",
                        "note": "'Ho dè anexétastos bíos ou biōtòs anthrṓpōi' — a vida sem exame não merece ser vivida por um ser humano. Essa sentença resume o espírito de todo o Klughub Codex: questionar premissas, ler diretamente os clássicos e cultivar autonomia intelectual."
                    }
                ]
            },
            {
                "id": "despedida",
                "title": "Discurso Final e a Hora da Partida",
                "stephanus": "41c–42a",
                "summary": "Condenado à morte, Sócrates dirige-se serenamente aos juízes que o absolveram e encerra com um dos finais mais célebres da literatura.",
                "pairs": [
                    {
                        "stephanus": "41c–41d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-5", 0),
                        "pt": "Por isso, ó juízes, tende bom ânimo diante da morte e sabei com certeza que nenhum mal pode acontecer a um homem bom, seja na vida, seja depois da morte. Ele e os seus não são negligenciados pelos deuses; tampouco meu fim iminente ocorreu por mero acaso. Mas vejo claramente que chegou o momento em que era melhor para mim morrer e libertar-me das fadigas; por isso o oráculo não deu sinal algum. Por essa razão, também não estou irado com os que me condenaram nem com os meus acusadores; não me fizeram mal algum, embora não pretendessem fazer-me bem algum — e por isso posso censurá-los brandamente.",
                        "note": "A ausência do sinal do daimonion durante todo o julgamento é interpretada como aprovação divina de sua postura ética."
                    },
                    {
                        "stephanus": "41e",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-5", 1),
                        "pt": "Ainda assim, tenho um favor a pedir-lhes. Quando meus filhos crescerem, peço-vos, ó meus amigos, que os castigueis; e que os incomodeis exatamente como vos incomodei, se vos parecer que se preocupam mais com riquezas ou qualquer outra coisa do que com a virtude; ou se fingirem ser algo quando na verdade nada são — então repreendei-os como vos repreendi, por não cuidarem daquilo de que devem cuidar e por se julgarem algo quando nada são. E se fizerdes isso, tanto eu quanto meus filhos teremos recebido justiça de vossas mãos.",
                        "note": "Seu testamento moral aos filhos é a mesma missão filosófica que lhe custou a vida: priorizar o cuidado da alma sobre a riqueza e a aparência."
                    },
                    {
                        "stephanus": "42a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-5", 2),
                        "pt": "Chegou a hora da partida, e seguimos nossos caminhos — eu para morrer, e vós para viver. Qual deles é melhor, só Deus sabe.",
                        "note": "Um encerramento de sublime modéstia epistêmica: mesmo diante da morte, Sócrates recusa dogmatismos fáceis."
                    }
                ]
            }
        ]
    }


def build_phaedrus() -> dict:
    slug = "fedro"
    return {
        "slug": slug,
        "title": "Fedro",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "translationMethod": "Tradução por IA (PT-BR) a partir de Benjamin Jowett (domínio público)",
        "sourceRef": "Project Gutenberg #1636",
        "sections": [
            {
                "id": "margens-ilisso",
                "title": "Às Margens do Ilisso",
                "stephanus": "227a–227b",
                "summary": "O único diálogo em que Sócrates sai dos muros de Atenas, atraído pela promessa de ouvir um discurso escrito por Lísias.",
                "pairs": [
                    {
                        "stephanus": "227a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 2),
                        "pt": "SÓCRATES: Meu caro Fedro, de onde vens e para onde vais?",
                        "note": "A pergunta de abertura tem sentido literal e metafórico: de que escola ou influência vens e para onde caminha a tua alma?"
                    },
                    {
                        "stephanus": "227a",
                        "speaker": "Fedro",
                        "original": get_source_para(slug, "secao-1", 3),
                        "pt": "FEDRO: Venho da casa de Lísias, filho de Céfalo, e vou dar uma caminhada fora das muralhas, pois passei a manhã inteira sentado com ele; e nosso amigo comum Acúmeno diz que é muito mais revigorante caminhar ao ar livre do que ficar encerrado num pórtico.",
                        "note": "O cenário pastoral fora dos muros prepara o encontro entre natureza viva, loucura poética e reflexão filosófica — algo incomum em Platão."
                    },
                    {
                        "stephanus": "227b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-1", 4),
                        "pt": "SÓCRATES: Nisso ele tem razão. Lísias, então, suponho, estava na cidade?",
                        "note": "Lísias era o logógrafo mais célebre de Atenas; seu discurso escrito escondido sob o manto de Fedro será o primeiro exemplo de 'pharmakon' do diálogo."
                    },
                    {
                        "stephanus": "227b",
                        "speaker": "Fedro",
                        "original": get_source_para(slug, "secao-1", 5),
                        "pt": "FEDRO: Sim, estava hospedado com Epícrates, na casa de Mórico, aquela próxima ao templo de Zeus Olímpico.",
                        "note": "Note a precisão cenográfica de Platão: ele ancla reflexões metafísicas elevadas em ruas, médicos e amigos reais de Atenas."
                    }
                ]
            },
            {
                "id": "imortalidade-alma",
                "title": "A Imortalidade da Alma como Automovimento",
                "stephanus": "245c–245e",
                "summary": "Antes da célebre alegoria da biga, Sócrates oferece uma prova conceitual da imortalidade da alma fundada no conceito de movimento próprio.",
                "pairs": [
                    {
                        "stephanus": "245c–245e",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-6", 4),
                        "pt": "A alma, em todo o seu ser, é imortal, pois aquilo que está sempre em movimento é imortal; mas aquilo que move outra coisa e é movido por outra, ao cessar de mover-se, cessa também de viver. Apenas o que se move por si mesmo, por nunca abandonar a si próprio, nunca deixa de mover-se e é fonte e princípio de movimento para tudo o mais que se move. Ora, o princípio é não-engendrado, pois tudo o que é engendrado tem um princípio; mas o princípio não é engendrado de nada, pois, se fosse engendrado de algo, o engendrado não viria de um princípio. E, sendo não-engendrado, deve ser também indestrutível; pois, se o princípio fosse destruído, não poderia haver princípio a partir de nada nem coisa alguma a partir de um princípio, e todas as coisas precisam ter um princípio. Portanto, aquilo que se move por si mesmo é o princípio do movimento; e isso não pode ser destruído nem engendrado, senão todo o céu e toda a criação desmoronariam e parariam, jamais voltando a ter movimento ou nascimento. Ora, se o que se move por si mesmo está demonstrado como imortal, quem afirmar que o automovimento é a própria ideia e essência da alma não cairá em contradição. Pois o corpo que é movido de fora é sem alma; mas aquilo que é movido de dentro tem alma, pois tal é a natureza da alma. E se isso for verdade, não há de ser a alma aquilo que se move por si mesmo e, por necessidade, não-engendrada e imortal? Basta sobre a imortalidade da alma.",
                        "note": "Argumento de inspiração pitagórica que influenciou Aristóteles (o Primeiro Motor Imóvel) e Cícero. A alma não é um objeto passivo dentro do corpo: é autonomia e princípio vital."
                    }
                ]
            },
            {
                "id": "biga-alada",
                "title": "A Alegoria da Biga Alada",
                "stephanus": "246a–246c",
                "summary": "A imagem mais potente da psicologia platônica: a alma como um cocheiro guiando dois cavalos opostos.",
                "pairs": [
                    {
                        "stephanus": "246a–246c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-6", 5),
                        "pt": "Quanto à natureza da alma, embora sua verdadeira forma seja sempre tema para um discurso longo e mais que mortal, falemos dela brevemente e por meio de uma imagem. E seja a imagem composta por uma parelha de cavalos alados e um cocheiro. Ora, os cavalos alados e os cocheiros dos deuses são todos nobres e de nobre linhagem, mas os das outras raças são mistos; o cocheiro humano conduz uma parelha na qual um dos cavalos é nobre e de boa raça, e o outro é ignóbil e de raça oposta; e conduzi-los dá-lhe necessariamente muito trabalho. Tentarei explicar-te em que difere a criatura mortal da imortal. A alma, em sua totalidade, cuida de tudo o que é inanimado e percorre todo o céu sob diversas formas: quando perfeita e plenamente alada, eleva-se e governa o mundo inteiro; já a alma imperfeita, perdendo suas asas e tombando em seu voo, pousa finalmente em terra firme — ali, encontrando morada, recebe um corpo terreno que parece mover-se por si mesmo, mas é na verdade movido pelo poder dela; e essa composição de alma e corpo chama-se criatura viva e mortal. Pois não se pode razoavelmente crer em tal união como imortal, embora a imaginação, sem ter visto nem conhecido com certeza a natureza de Deus, possa conceber um ser imortal dotado de corpo e alma unidos para sempre. Que isso, contudo, seja como Deus quiser, e seja dito de modo aceitável a ele. E agora perguntemos por que razão a alma perde suas asas!",
                        "note": "Esta imagem antecipa o modelo tripartite de A República: o Cocheiro é o Logistikón (razão), o Cavalo Branco é o Thymós (brio/honra) e o Cavalo Negro é a Epithymía (desejos corporais). Explore o simulador interativo da Biga Alada na aba de estudo!"
                    }
                ]
            },
            {
                "id": "mito-theuth",
                "title": "O Mito de Theuth e a Escrita como Phármakon",
                "stephanus": "274c–275e",
                "summary": "A crítica filosófica mais famosa a uma tecnologia da informação — astonishingly atual na era da Inteligência Artificial.",
                "pairs": [
                    {
                        "stephanus": "274c–275b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-17", 5),
                        "pt": "SÓCRATES: Na cidade egípcia de Náucratis, havia um antigo e célebre deus chamado Theuth; a ave chamada íbis lhe é sagrada, e ele foi o inventor de muitas artes, como a aritmética, o cálculo, a geometria, a astronomia, os jogos de tabuleiro e os dados — mas sua maior descoberta foi o uso das letras. Naqueles dias, o deus Thamus era rei de todo o Egito e habitava aquela grande cidade do Alto Egito que os gregos chamam de Tebas egípcia, sendo o próprio deus chamado por eles de Amon. Até ele veio Theuth e exibiu suas invenções, desejando que os demais egípcios pudessem beneficiar-se delas; enumerou-as, e Thamus indagou sobre a utilidade de cada uma, elogiando algumas e censurando outras conforme aprovava ou desaprovava. Levaria muito tempo repetir tudo o que Thamus disse a Theuth em louvor ou censura às várias artes. Mas quando chegaram às letras, disse Theuth: 'Isto tornará os egípcios mais sábios e lhes dará melhor memória; é um remédio tanto para a memória quanto para a inteligência.' Respondeu Thamus: 'Ó engenhosíssimo Theuth, o pai ou inventor de uma arte nem sempre é o melhor juiz da utilidade ou inutilidade de suas próprias invenções para quem as usa. E neste caso, tu, que és o pai das letras, levado pelo amor paterno aos teus próprios filhos, atribuíste-lhes uma qualidade que elas não podem ter; pois esta tua descoberta criará esquecimento na alma dos aprendizes, porque deixarão de exercitar a memória; confiarão em caracteres escritos externos e não recordarão por si mesmos. O remédio (phármakon) que descobriste é auxílio não para a memória viva, mas para a simples lembrança externa; e ofereces aos teus discípulos não a verdade, mas apenas a aparência de verdade: ouvirão muitas coisas e não terão aprendido nada; parecerão oniscientes e em geral nada saberão; serão companhia enfadonha, ostentando a aparência de sabedoria sem a realidade.'",
                        "note": "No ecossistema do Klughub (que usa IA generativa para estudar filosofia), essa passagem é ouro puro: ferramentas externas — da escrita aos LLMs — são fármacos ambíguos. Se terceirizarmos o pensamento, criam 'aparência de sabedoria'; se usadas como trampolim para diálogo crítico e leitura ativa, potencializam o estudo."
                    },
                    {
                        "stephanus": "275b",
                        "speaker": "Fedro",
                        "original": get_source_para(slug, "secao-17", 6),
                        "pt": "FEDRO: Sim, Sócrates, tu inventas com facilidade histórias do Egito ou de qualquer outro país.",
                        "note": "Fedro brinca com a facilidade mítica de Sócrates, como se duvidasse da autenticidade histórica da fábula."
                    },
                    {
                        "stephanus": "275b–275c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-17", 7),
                        "pt": "SÓCRATES: Havia uma tradição no templo de Dodona de que os carvalhos foram os primeiros a proferir oráculos. Os antigos, em sua simplicidade distinta da jovem filosofia, achavam que bastava ouvir a verdade, ainda que viesse de um 'carvalho ou de uma rocha'; tu, porém, pareces considerar não se algo é ou não verdadeiro, mas quem está falando e de que país vem a história.",
                        "note": "Crítica fulminante ao argumento de autoridade: uma ideia deve ser testada pela sua verdade intrínseca, não pela fama ou origem do mensageiro."
                    },
                    {
                        "stephanus": "275c",
                        "speaker": "Fedro",
                        "original": get_source_para(slug, "secao-17", 8),
                        "pt": "FEDRO: Reconheço a justiça da tua repreensão; e creio que o tebano tem razão em seu ponto de vista sobre as letras.",
                        "note": "Paradoxo brilhante: Platão critica a escrita dentro de uma obra escrita de extraordinária sofisticação literária — mostrando que o texto funciona melhor como convite ao diálogo vivo do que como dogma morto."
                    }
                ]
            }
        ]
    }


def build_symposium() -> dict:
    slug = "o-banquete"
    return {
        "slug": slug,
        "title": "O Banquete",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "translationMethod": "Tradução por IA (PT-BR) a partir de Benjamin Jowett (domínio público)",
        "sourceRef": "Project Gutenberg #1600",
        "sections": [
            {
                "id": "fedro-elogio",
                "title": "O Primeiro Elogio a Eros (Fedro)",
                "stephanus": "178a–178b",
                "summary": "Fedro inaugura a rodada de discursos celebrando Eros como o mais antigo dos deuses e fonte da coragem moral.",
                "pairs": [
                    {
                        "stephanus": "178a–178b",
                        "speaker": "Apolodoro (relatando Fedro)",
                        "original": get_source_para(slug, "secao-3", 7),
                        "pt": "Fedro começou afirmando que Eros (o Amor) é um deus poderoso e admirável entre deuses e homens, sobretudo admirável em seu nascimento. Pois é o mais antigo dos deuses, o que lhe confere grande honra; e a prova disso é que não há memória de seus pais — nenhum poeta nem prosador jamais afirmou que ele os tivesse. Como diz Hesíodo...",
                        "note": "O Banquete é construído como uma cadeia de memórias (Apolodoro narra o que Aristodemo contou sobre o jantar de 416 a.C.). Cada orador revela sua própria visão de mundo ao definir o amor."
                    }
                ]
            },
            {
                "id": "socrates-agatao",
                "title": "Sócrates Interroga Agatão",
                "stephanus": "199c–200a",
                "summary": "Antes de expor a doutrina de Diotima, Sócrates aplica o elenchus ao belo discurso retórico do anfitrião Agatão.",
                "pairs": [
                    {
                        "stephanus": "199d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-5", 8),
                        "pt": "E agora — disse Sócrates — vou perguntar sobre o Amor: é o Amor amor de algo ou de nada?",
                        "note": "A pergunta desloca Eros da condição de 'substância perfeita' para a de 'relação intencional' — amar é sempre amar algo que se busca."
                    },
                    {
                        "stephanus": "199d",
                        "speaker": "Agatão",
                        "original": get_source_para(slug, "secao-5", 9),
                        "pt": "De algo, certamente — respondeu ele.",
                        "note": "Agatão, poeta trágico acostumado a aplausos, entra suavemente na refutação dialética."
                    },
                    {
                        "stephanus": "199e–200a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "secao-5", 10),
                        "pt": "Guarda bem na mente o que é isso, e dize-me o que quero saber: se o Amor deseja aquilo de que é amor.",
                        "note": "O passo seguinte fecha o raciocínio: se desejamos aquilo de que carecemos, então Eros carece da beleza e do bem — logo não é um deus perfeito, mas a ponte até eles."
                    }
                ]
            },
            {
                "id": "diotima-poros-penia",
                "title": "Diotima: Eros como Daimon (Poros e Pênia)",
                "stephanus": "202d–204c",
                "summary": "Sócrates cede a palavra à sacerdotisa Diotima de Mantineia, que redefine Eros como filósofo por natureza.",
                "pairs": [
                    {
                        "stephanus": "202d–204b",
                        "speaker": "Sócrates e Diotima",
                        "original": get_source_para(slug, "secao-7", 2),
                        "pt": "'O que é então o Amor?', perguntei. 'É mortal?' 'Não.' 'O que é então?' 'Como no exemplo anterior, não é nem mortal nem imortal, mas está no meio entre os dois.' 'Quem é ele, Diotima?' 'É um grande espírito (daimon), e como todos os espíritos é intermediário entre o divino e o mortal.' 'E qual é o seu poder?', perguntei. 'Ele interpreta', respondeu ela, 'entre deuses e homens, levando aos deuses as preces e os sacrifícios dos homens e trazendo aos homens as ordens e respostas dos deuses; é o mediador que transpõe o abismo que os separa, e assim nele tudo se mantém unido... E quem foi seu pai e quem foi sua mãe?', perguntei. 'A história leva tempo; ainda assim, eu a contarei. No dia do nascimento de Afrodite houve um banquete dos deuses, do qual participou Poros (Recurso/Abundância), filho de Métis (Astúcia). Terminado o festim, Pênia (Pobreza), como é costume nessas ocasiões, veio mendigar às portas. Ora, Poros, embriagado de néctar (pois naqueles tempos ainda não havia vinho), entrou no jardim de Zeus e caiu em sono profundo; e Pênia, considerando sua própria penúria, tramou ter um filho dele, deitou-se a seu lado e concebeu Eros — que se tornou seguidor e servidor de Afrodite tanto por amar naturalmente o belo quanto por ter nascido em seu aniversário. E, como sua origem, assim é sua sorte. Em primeiro lugar, é sempre pobre e nada tem de delicado e belo como a maioria imagina; é áspero, descalço, sem casa, dorme sobre a terra nua ao ar livre, nas ruas ou às portas das casas — como a mãe, convive sempre com a carência. Mas, como o pai, está sempre tramando contra o belo e o bom; é ousado, empreendedor, vigoroso, grande caçador, sempre tecendo algum artifício, ávido de sabedoria e fértil em recursos; filósofo em todos os tempos, terrível encantador, feiticeiro e sofista. Não é nem mortal nem imortal: num mesmo dia ora floresce e vive quando está na abundância, ora morre, e torna a viver graças à natureza paterna. Tudo o que aflui escorre sempre para fora, de modo que nunca está na indigência nem na riqueza; além disso, está a meio caminho entre a ignorância e o saber. Eis a verdade: nenhum deus filosofa ou busca a sabedoria, pois já é sábio; tampouco quem é sábio busca sabedoria. Nem os ignorantes filosofam, pois o mal da ignorância consiste justamente em alguém que não é bom nem sábio sentir-se satisfeito consigo mesmo: não deseja aquilo de que não sente falta.' 'Mas quem são então, Diotima', perguntei, 'os amantes da sabedoria, se não são os sábios nem os insensatos?' 'Até uma criança pode responder', disse ela: 'são os que estão no meio entre os dois; e o Amor é um deles. Pois a sabedoria é uma das coisas mais belas, e o Amor é amor pelo belo; logo, o Amor é também filósofo, amante da sabedoria, situado entre o sábio e o ignorante.'",
                        "note": "Uma das passagens mais brilhantes de toda a filosofia antiga: o filósofo é um Eros em movimento. Nem o deus (que já tudo sabe) nem o ignorante arrogante (que crê já saber) fazem filosofia; apenas quem sente a falta (Pênia) e inventa caminhos (Poros)."
                    }
                ]
            },
            {
                "id": "escada-do-belo",
                "title": "A Escada de Eros (Ascensão ao Belo em Si)",
                "stephanus": "210e–212a",
                "summary": "O ápice do discurso de Diotima: subir dos belos corpos particulares até a contemplação da Beleza absoluta.",
                "pairs": [
                    {
                        "stephanus": "211b–212a",
                        "speaker": "Diotima (narrada por Sócrates)",
                        "original": get_source_para(slug, "secao-7", 9),
                        "pt": "'Quem foi instruído até aqui nas coisas do amor e aprendeu a contemplar o belo na devida ordem e sucessão, ao aproximar-se do fim perceberá subitamente uma natureza de beleza maravilhosa — e é por causa dela, Sócrates, que se realizaram todos os esforços anteriores... A verdadeira ordem de avançar, ou ser conduzido por outro, nas coisas do amor consiste em começar pelas belezas da terra e subir em direção àquela outra beleza, usando estas apenas como degraus: de um belo corpo passar a dois, de dois a todas as belas formas, das belas formas às belas ações, das belas ações aos belos conhecimentos, até que, dos belos conhecimentos, chegue ao conhecimento da beleza absoluta e enfim conheça o que é a essência da beleza. Essa, meu caro Sócrates', disse a estrangeira de Mantineia, 'é a vida acima de todas que um homem deve viver: a contemplação da beleza absoluta — uma beleza que, uma vez avistada, não te parecerá medida por ouro, vestes ou belos jovens cuja presença agora te extasia... E o que seria se o ser humano tivesse olhos para ver a verdadeira beleza — divina, pura, clara e sem mescla, não manchada pelas impurezas mortais e pelas cores e vaidades da vida humana? Lembra-te de que apenas nessa comunhão, contemplando o belo com o olho da mente, ele poderá gerar não imagens da beleza, mas realidades verdadeiras (pois segura não uma imagem, mas a realidade), e, gerando e nutrindo a verdadeira virtude, tornar-se amigo de Deus e imortal, tanto quanto cabe a um mortal. Seria essa uma vida ignóbil?'",
                        "note": "Repare na pedagogia ascendente: Platão não manda desprezar o belo sensível, mas usá-lo como degrau (epibathra) para ampliar o horizonte do desejo — do físico ao ético, ao intelectual e ao metafísico."
                    }
                ]
            },
            {
                "id": "alcibiades-sileno",
                "title": "Alcibíades: Sócrates como Sileno",
                "stephanus": "215a–216c",
                "summary": "Embriagado e brilhante, o general e político Alcibíades irrompe no banquete para elogiar não o deus Eros, mas o próprio Sócrates.",
                "pairs": [
                    {
                        "stephanus": "215a–216c",
                        "speaker": "Alcibíades",
                        "original": get_source_para(slug, "secao-8", 12),
                        "pt": "E agora, meus rapazes, elogiarei Sócrates por meio de uma imagem que lhe parecerá caricatura, embora eu fale não para zombar dele, mas unicamente pela verdade. Digo que ele é exatamente igual aos bustos de Sileno expostos nas oficinas dos escultores, segurando flautas nas mãos, feitos para abrir-se ao meio revelando imagens de deuses em seu interior. Digo também que se parece com o sátiro Mársias. Tu mesmo não negarás, Sócrates, que teu rosto parece o de um sátiro... E não és também um flautista? Sim, e muito mais maravilhoso do que Mársias! Ele encantava as almas pelo sopro de seu instrumento; mas tu produzes o mesmo efeito apenas com palavras, sem precisar de flauta: eis a diferença entre ti e ele. Quando ouvimos qualquer outro orador, mesmo muito bom, isso não causa quase nenhum efeito; mas meros fragmentos das tuas palavras, mesmo de segunda mão e mal repetidos, assombram e arrebatam a alma de todo homem, mulher ou criança que as ouve. Meu coração salta mais que o de um coribante e meus olhos vertem lágrimas quando o escuto... Ouvi Péricles e outros grandes oradores e achei que falavam bem, mas nunca senti nada semelhante; minha alma não se agitou nem se irritou com minha própria condição escrava. Mas este Mársias frequentemente me levou a sentir que mal posso suportar a vida que levo; ele me faz confessar que não deveria negligenciar minha alma para ocupar-me apenas das questões dos atenienses. Por isso tapo os ouvidos e fujo dele como da voz das sereias. Ele é a única pessoa que já me fez sentir vergonha — mas, assim que me afasto de sua presença, o amor pela popularidade vence-me novamente.",
                        "note": "Alcibíades encarna a tragédia de Atenas: um jovem genial que compreendeu a beleza interior de Sócrates, mas não resistiu à sedução do poder político. Sua fala encerra o diálogo com ironia e humanidade."
                    }
                ]
            }
        ]
    }


def build_republic() -> dict:
    slug = "a-republica"
    return {
        "slug": slug,
        "title": "A República",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos dos 10 Livros",
        "translationMethod": "Tradução por IA (PT-BR) a partir de Benjamin Jowett (domínio público)",
        "sourceRef": "Project Gutenberg #1497",
        "sections": [
            {
                "id": "trasimaco",
                "title": "Livro I — A Justiça segundo Trasímaco",
                "stephanus": "338c–338d",
                "summary": "O sofista Trasímaco irrompe no debate com a definição provocadora que desencadeia toda a investigação de A República.",
                "pairs": [
                    {
                        "stephanus": "338c",
                        "speaker": "Trasímaco",
                        "original": get_source_para(slug, "livro-1", 200),
                        "pt": "Ouve, então — disse ele —: proclamo que a justiça nada mais é do que a conveniência do mais forte. E agora, por que não me elogias? Mas é claro que não vais elogiar.",
                        "note": "Uma das teses mais influentes do realismo político — de Maquiavel e Hobbes a Nietzsche e Foucault. Toda A República nasce para responder a esse desafio: a justiça vale por si mesma ou é apenas máscara do poder?"
                    },
                    {
                        "stephanus": "338c–338d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-1", 201),
                        "pt": "Deixa-me primeiro compreender-te, respondi. A justiça, como dizes, é o interesse do mais forte. Qual é o sentido disso, Trasímaco? Certamente não queres dizer que, porque Polidamas, o lutador de pancrácio, é mais forte do que nós e acha que comer carne de boi favorece sua força corporal, comer carne de boi seja igualmente bom e justo para nós, que somos mais fracos?",
                        "note": "Sócrates usa humor físico (o campeão olímpico Polidamas) para obrigar Trasímaco a precisar seu argumento em termos políticos (leis feitas pelos governantes em benefício próprio)."
                    }
                ]
            },
            {
                "id": "anel-giges",
                "title": "Livro II — O Anel de Giges",
                "stephanus": "359b–360d",
                "summary": "Glauco desafia Sócrates com um experimento mental sobre invisibilidade, poder e moralidade.",
                "pairs": [
                    {
                        "stephanus": "359b–360d",
                        "speaker": "Glauco",
                        "original": get_source_para(slug, "livro-2", 16),
                        "pt": "Agora, que aqueles que praticam a justiça o fazem involuntariamente e por não terem o poder de ser injustos aparecerá com máxima clareza se imaginarmos o seguinte: dando tanto ao justo quanto ao injusto o poder de fazer o que quiserem, observemos para onde o desejo conduzirá cada um. Então surpreenderemos o justo seguindo o mesmo caminho do injusto, por causa da ambição natural... O poder que tenho em mente seria mais eficaz se ambos possuíssem o dom que, segundo dizem, coube ao ancestral de Giges, o lídio. Diz a lenda que ele era pastor a serviço do então rei da Lídia; houve uma grande tempestade e um terremoto abriu o solo no lugar onde ele apascentava o rebanho. Maravilhado, desceu pela fenda e viu, entre outras maravilhas, um cavalo de bronze oco, com pequenas portas; espiando para dentro, viu um cadáver de estatura sobre-humana que trazia apenas um anel de ouro no dedo — e o retirou. Reunindo-se os pastores para enviar ao rei o relatório mensal, ele compareceu usando o anel. Ao sentar-se com os outros, girou por acaso o engaste para dentro da palma e tornou-se invisível aos que estavam a seu lado, que passaram a falar dele como se tivesse partido. Assim descobriu o poder do anel: virou-o para dentro e sumiu; para fora e reapareceu. Certo disso, tratou de ser escolhido entre os mensageiros enviados à corte; ali seduziu a rainha, conspirou com ela contra o rei, matou-o e tomou o trono. Suponhamos agora dois anéis assim: um no dedo do justo e outro no dedo do injusto; nenhum homem teria força de caráter suficiente para permanecer firme na justiça quando pudesse impunemente pegar o que quisesse no mercado, entrar nas casas, matar ou libertar quem quisesse, agindo como um deus entre os homens.",
                        "note": "Experimento mental digno de ficção científica (e inspiração direta para 'O Senhor dos Anéis'): se ninguém estivesse olhando e não houvesse punição, você continuaria sendo justo? Sócrates precisa provar que a injustiça corrompe a própria alma de quem a pratica."
                    }
                ]
            },
            {
                "id": "alma-tripartite",
                "title": "Livro IV — A Alma Tripartite",
                "stephanus": "435b–435c",
                "summary": "A correspondência estrutural entre a organização da pólis e a psicologia interior de cada indivíduo.",
                "pairs": [
                    {
                        "stephanus": "435b–435c",
                        "speaker": "Sócrates e Glauco",
                        "original": get_source_para(slug, "livro-4", 265),
                        "pt": "E assim quanto ao indivíduo: podemos supor que ele possui em sua própria alma os mesmos três princípios que se encontram no Estado, e que pode ser justamente descrito nos mesmos termos por ser afetado da mesma maneira?",
                        "note": "Os três princípios — Logistikón (razão), Thymós (brio/honra) e Epithymía (apetite) — espelham Governantes, Guardiões e Produtores. A justiça nasce quando cada parte realiza sua tarefa sem usurpar a alheia."
                    }
                ]
            },
            {
                "id": "analogia-sol",
                "title": "Livro VI — A Analogia do Sol e o Bem",
                "stephanus": "508a–508c",
                "summary": "Para explicar o que é a Ideia do Bem, Sócrates compara sua função no mundo inteligível à do Sol no mundo visível.",
                "pairs": [
                    {
                        "stephanus": "508a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-6", 362),
                        "pt": "Então o sol não é a visão, mas o autor da visão, reconhecido por meio da própria visão?",
                        "note": "A visão exige três elementos: olhos, objetos e luz (gerada pelo Sol). Do mesmo modo, o conhecimento exige mente, Formas e a verdade iluminada pela Ideia do Bem."
                    },
                    {
                        "stephanus": "508b–508c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-6", 364),
                        "pt": "E é a este que chamo filho do Bem, que o Bem gerou à sua própria semelhança para ser, no mundo visível em relação à visão e às coisas vistas, o que o Bem é no mundo inteligível em relação à mente e às coisas pensadas.",
                        "note": "A Ideia do Bem não é apenas mais uma Forma entre outras: é a fonte ontológica e epistêmica que torna todas as demais inteligíveis."
                    }
                ]
            },
            {
                "id": "alegoria-caverna",
                "title": "Livro VII — A Alegoria da Caverna",
                "stephanus": "514a–517c",
                "summary": "A alegoria mais famosa da filosofia ocidental: educação (paideia) como conversão do olhar da sombra para a luz.",
                "pairs": [
                    {
                        "stephanus": "514a–514b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-7", 0),
                        "pt": "E agora — disse eu — deixa-me mostrar por meio de uma imagem até que ponto nossa natureza é esclarecida ou ignorante: imagina seres humanos vivendo numa caverna subterrânea com uma abertura voltada para a luz, estendendo-se por toda a largura da caverna; ali estão desde a infância, com as pernas e o pescoço acorrentados de modo que não podem mover-se nem virar a cabeça, vendo apenas o que está à sua frente. Acima e atrás deles arde um fogo à distância, e entre o fogo e os prisioneiros passa um caminho elevado; se olhares, verás um muro baixo erguido ao longo desse caminho, como o biombo que os manipuladores de marionetes colocam à sua frente para exibir os bonecos.",
                        "note": "Uma verdadeira sala de cinema antes do cinema: a Caverna retrata tanto a condição epistêmica humana (tomar aparências e algoritmos por realidade) quanto o poder político de quem projeta as imagens."
                    },
                    {
                        "stephanus": "514b–515a",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-7", 2),
                        "pt": "E vês, disse eu, homens passando ao longo do muro carregando toda espécie de utensílios, estátuas e figuras de animais feitas de madeira, pedra e vários materiais, que despontam acima do muro? Alguns falam, outros seguem em silêncio.",
                        "note": "Note que as sombras não são produzidas por coisas naturais, mas por artefatos humanos carregados sobre um muro — a opinião pública (doxa) é em grande parte mediada e fabricada."
                    },
                    {
                        "stephanus": "517a–517c",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-7", 36),
                        "pt": "Toda essa alegoria, disse eu, podes agora ligar, caro Glauco, ao argumento anterior: a prisão é o mundo visível, a luz do fogo é o sol, e não te enganarás se interpretares a subida para o alto como a ascensão da alma ao mundo inteligível, segundo a minha modesta opinião que, a teu pedido, acabei de exprimir — certa ou errada, Deus o sabe. Mas, verdadeira ou falsa, meu parecer é que no mundo do conhecimento a Ideia do Bem aparece por último e só com grande esforço é avistada; e, uma vez vista, infere-se que é a causa universal de tudo o que é belo e reto, mãe da luz e do senhor da luz neste mundo visível, e fonte imediata da razão e da verdade no mundo inteligível; e que é para esse poder que deve ter os olhos fixos quem quer agir racionalmente, tanto na vida pública quanto na privada.",
                        "note": "A alegoria não termina fora da caverna: o filósofo tem o dever ético de retornar à escuridão para auxiliar os demais — mesmo correndo o risco de não ser compreendido, exatamente como Sócrates em 399 a.C."
                    }
                ]
            },
            {
                "id": "ciclo-regimes",
                "title": "Livro VIII — A Degeneração dos Regimes",
                "stephanus": "544c–545d",
                "summary": "Platão traça a psicologia política de cinco regimes: da aristocracia dos sábios até a tirania.",
                "pairs": [
                    {
                        "stephanus": "544c–545d",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-8", 22),
                        "pt": "Primeiro, então, disse eu, investiguemos como a timocracia (o governo da honra) surge da aristocracia (o governo dos melhores). Claramente, todas as mudanças políticas originam-se em divisões no próprio poder governante; um governo unido, por menor que seja, não pode ser facilmente abalado.",
                        "note": "A análise de Platão antecipa a sociologia política moderna: todo regime cai não apenas por inimigos externos, mas pelas fissuras internas e pela mudança no tipo psicológico dominante (da sabedoria para a honra, da honra para o lucro, do lucro para a liberdade desenfreada e daí para o tirano)."
                    }
                ]
            },
            {
                "id": "mimese-camas",
                "title": "Livro X — As Três Camas e a Crítica à Mímesis",
                "stephanus": "597b",
                "summary": "O famoso exemplo ontológico das três camas que fundamenta a crítica platônica à arte imitadora.",
                "pairs": [
                    {
                        "stephanus": "597b",
                        "speaker": "Sócrates",
                        "original": get_source_para(slug, "livro-10", 44),
                        "pt": "Pois bem, eis aqui três camas: uma existente na natureza, que é feita por Deus — como julgo que podemos dizer —, pois ninguém mais pode ser seu criador?",
                        "note": "1º grau: a Forma da cama (Deus). 2º grau: a cama de madeira (marceneiro). 3º grau: a pintura da cama (artista). Ao imitar apenas a aparência sensível, a mímesis está 'a três graus da verdade'."
                    }
                ]
            }
        ]
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = [build_apology, build_phaedrus, build_symposium, build_republic]
    for builder in builders:
        data = builder()
        out = OUT_DIR / f"{data['slug']}.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        total_pairs = sum(len(s["pairs"]) for s in data["sections"])
        print(f"✓ {out.name}: {len(data['sections'])} seções, {total_pairs} pares bilíngues")


if __name__ == "__main__":
    main()

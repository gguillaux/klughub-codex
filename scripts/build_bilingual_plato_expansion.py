#!/usr/bin/env python3
"""Constrói os 6 arquivos bilíngues canônicos (Grego Antigo Perseus OCT + PT-BR)
para Protágoras, Crátilo, Parmênides, Teeteto, Timeu e Crítias.

Uso:
    python3 -B scripts/build_bilingual_plato_expansion.py
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_plato_greek_sources import local_tag, clean_greek, NS  # noqa: E402

CACHE_DIR = ROOT / ".cache" / "perseus"
OUT_DIR = ROOT / "data" / "bilingual"


def extract_range(xml_name: str, start_m: str, end_m: str) -> str:
    root = ET.parse(CACHE_DIR / xml_name).getroot()
    body = root.find(".//t:body", NS)
    chunks: list[tuple[str, str]] = []
    cur_m: str | None = None
    cur_parts: list[str] = []

    def flush() -> None:
        nonlocal cur_parts
        t = clean_greek(" ".join(cur_parts))
        if t and cur_m:
            chunks.append((cur_m, t))
        cur_parts = []

    def walk(elem: ET.Element) -> None:
        nonlocal cur_m
        tag = local_tag(elem)
        if tag in ("note", "head", "bibl"):
            return
        if tag == "milestone" and elem.attrib.get("unit") == "section":
            flush()
            cur_m = elem.attrib.get("n", "").strip()
            return
        if tag == "label":
            lbl = clean_greek("".join(elem.itertext()))
            if lbl:
                cur_parts.append(lbl)
            return
        if elem.text:
            cur_parts.append(elem.text)
        for c in elem:
            walk(c)
            if c.tail:
                cur_parts.append(c.tail)

    walk(body)
    flush()
    collecting = False
    out: list[str] = []
    for m, t in chunks:
        if m == start_m:
            collecting = True
        if collecting:
            out.append(t)
        if m == end_m:
            break
    if not out:
        raise ValueError(f"Trecho não encontrado: {xml_name} {start_m}–{end_m}")
    return " ".join(out)


WORKS_DATA = [
    {
        "slug": "protagoras",
        "title": "Protágoras",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg022.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG022",
        "sections": [
            {
                "id": "alma-sofista",
                "title": "O Perigo de Entregar a Alma ao Sofista",
                "stephanus": "313a–313c",
                "range": ("313a", "313c"),
                "speaker": "Sócrates",
                "summary": "Ao amanhecer, Sócrates adverte o jovem Hipócrates antes que se torne discípulo de Protágoras.",
                "pt": "E eu lhe disse em seguida: 'Pois então? Sabes a que espécie de perigo te expões ao confiar tua alma? Se tivesses de entregar teu corpo a alguém, arriscando-te a torná-lo saudável ou arruinado, refletirias longamente sobre se deves ou não confiá-lo, chamarias teus amigos e parentes para aconselhar-te e examinarias o caso por muitos dias. Mas quanto àquilo que consideras mais valioso do que o corpo — a tua alma, da qual depende inteiramente o teu bem ou o teu mal conforme se torne boa ou má —, sobre isso não consultaste nem teu pai, nem teu irmão, nem qualquer um de nós, teus companheiros, para saber se deves confiá-la ou não a este estrangeiro recém-chegado. Ao contrário: tendo ouvido falar dele à noite, vens de madrugada sem fazer nenhum exame nem pedir conselho sobre se deves entregar-te a ele, pronto para gastar teus bens e os de teus amigos como se já estivesses decidido a conviver de todo modo com Protágoras — alguém que, como dizes, não conheces e com quem jamais conversaste! Chamas-o sofista, mas pareces ignorar o que é um sofista, justo aquele a quem pretendes confiar-te.' Ao ouvir isso, respondeu ele: 'Parece que sim, Sócrates, pelo que dizes.' 'Acaso o sofista, Hipócrates, não é um mercador ou varejista dos produtos com que a alma se alimenta? A mim ao menos parece alguém assim.' 'E com que se alimenta a alma, Sócrates?' 'Com ensinamentos, evidentemente', respondi. 'E cuidemos, companheiro, para que o sofista, elogiando o que vende, não nos engane, assim como fazem os comerciantes do alimento do corpo.'",
                "note": "Sócrates compara a [[sofistica|sofística]] ao comércio intelectual: enquanto o comprador de comida pode levá-la num vaso e examiná-la antes de ingerir, os ensinamentos entram diretamente na alma e a transformam para melhor ou pior.",
            },
            {
                "id": "mito-prometeu",
                "title": "O Mito de Prometeu e Epimeteu",
                "stephanus": "320c–321a",
                "range": ("320c", "321a"),
                "speaker": "Protágoras",
                "summary": "Protágoras escolhe narrar um mito fundador sobre a distribuição das capacidades naturais entre os seres vivos.",
                "pt": "'[...] se a virtude é ensinável, não te recuses, mas demonstra-o.' 'Pois bem, Sócrates', disse ele, 'não me recusarei. Mas preferis que eu o demonstre como um mais velho falando a mais jovens, contando um mito, ou percorrendo um argumento racional?' Muitos dos que estavam sentados ao redor responderam-lhe que expusesse da maneira que preferisse. 'Parece-me então mais agradável', disse ele, 'contar-vos um mito. Houve um tempo em que os deuses existiam, mas não as raças mortais. Quando chegou também para estas o tempo destinado ao nascimento, os deuses as moldaram no interior da terra, misturando terra, fogo e tudo aquilo que se combina com o fogo e a terra. Quando estavam prestes a trazê-las à luz, ordenaram a Prometeu e Epimeteu que as adornassem e distribuíssem capacidades a cada uma conforme conviesse. Epimeteu pediu a Prometeu que o deixasse fazer ele próprio a partilha: \"Quando eu tiver distribuído\", disse, \"tu inspecionas.\" E, tendo-o convencido assim, passou a distribuir. Ao repartir, concedeu a uns força sem rapidez, enquanto ornamentou os mais fracos com agilidade; a uns deu armas, e para os de natureza inerme inventou outra capacidade de preservação. Àqueles que envolveu em pequenez concedeu fuga alada ou morada subterrânea; aos que engrandeceu em porte, protegeu justamente por esse tamanho; e assim repartiu todo o resto equilibrando as condições. Engenhava tudo isso com cautela para que nenhuma raça fosse extinta; e, depois de prover meios de escaparem à destruição mútua, preparou conforto contra as estações de Zeus, vestindo-os com pelos espessos e couros resistentes, capazes de repelir o inverno e também o calor, e para que, ao deitar-se, esses mesmos lhes servissem de leito próprio e natural.'",
                "note": "No célebre contraste *mŷthos* × *lógos*, Protágoras encena a fragilidade biológica do ser humano: como Epimeteu ('o que pensa depois') esgotou todos os dons nos animais, o homem ficou nu e desarmado — abrindo espaço ao roubo do fogo e da técnica por Prometeu ('o que prevê').",
            },
            {
                "id": "aidos-dike",
                "title": "Aidós e Díke na Pólis",
                "stephanus": "322c–322d",
                "range": ("322c", "322d"),
                "speaker": "Protágoras",
                "summary": "A técnica não basta para manter os humanos vivos: Zeus envia o pudor moral e a justiça a todos os cidadãos.",
                "pt": "Então Zeus, temendo por nossa espécie que ela perecesse por inteiro, envia Hermes trazendo aos humanos o pudor (aidós) e a justiça (díke), para que fossem ornamentos das cidades e vínculos congregadores de amizade. Pergunta então Hermes a Zeus de que maneira deveria dar a justiça e o pudor aos humanos: 'Acaso como as artes foram repartidas, assim também distribuo estas? Pois aquelas foram repartidas deste modo: um só que possua a medicina basta para muitos leigos, e assim os demais artesãos. Coloco assim também a justiça e o pudor entre os humanos, ou os distribuo a todos?' 'A todos', respondeu Zeus, 'e que todos deles participem; pois não existiriam cidades se apenas poucos participassem deles como ocorre com as outras artes. E estabelece ainda em meu nome esta lei: quem não for capaz de participar do pudor e da justiça seja eliminado como uma doença da cidade.' É assim, pois, Sócrates, e por esta razão que tanto os outros povos quanto os atenienses, quando se trata da arte da carpintaria ou de qualquer outro ofício, pensam que poucos devem participar do conselho...",
                "note": "Este é o argumento filosófico mais célebre da democracia antiga: enquanto competências técnicas são especializadas, [[aidos-dike|aidós e díke]] precisam ser partilhadas por todos os cidadãos para que a [[polis|pólis]] exista.",
            },
            {
                "id": "unidade-virtudes",
                "title": "A Unidade das Virtudes",
                "stephanus": "329c–329e",
                "range": ("329c", "329e"),
                "speaker": "Sócrates & Protágoras",
                "summary": "Sócrates pergunta se justiça, temperança, piedade e sabedoria são nomes de uma só realidade ou partes distintas.",
                "pt": "'Mas aquilo que me causou admiração ao ouvir-te falar, esclarece-o em minha alma. Dizias que Zeus enviara a justiça e o pudor aos humanos e, por outro lado, em muitos trechos de teu discurso falaste de justiça, temperança, piedade e de todas essas coisas como se fossem, em conjunto, uma só coisa: a virtude (areté). Explica-me isto com rigor argumentativo: é a virtude uma só coisa da qual justiça, temperança e piedade são partes, ou todas essas coisas que acabo de mencionar são nomes da mesma e única realidade? Eis o que ainda desejo saber.' 'Mas é fácil responder a isso, Sócrates', disse ele: 'sendo a virtude uma só, essas coisas sobre as quais perguntas são partes dela.' 'Acaso como as partes do rosto são partes — boca, nariz, olhos e ouvidos — ou como as partes do ouro, em que umas em nada diferem das outras nem do todo, senão em grandeza e pequenez?' 'Parece-me da primeira maneira, Sócrates, como as partes do rosto em relação ao rosto inteiro.' 'Então', prossegui, 'os humanos participam dessas partes da virtude uns de uma, outros de outra, ou é necessário que, se alguém receber uma, possua todas?' 'De modo algum', disse ele, 'pois muitos são corajosos mas injustos, e outros justos mas não sábios.'",
                "note": "A metáfora rosto × ouro estrutura toda a disputa lógica central do diálogo: Platão prepara a tese de que a [[arete|areté]] é fundamentalmente um saber unificado.",
            },
            {
                "id": "ciencia-medicao",
                "title": "A Ciência da Medição",
                "stephanus": "356d–356e",
                "range": ("356d", "356e"),
                "speaker": "Sócrates",
                "summary": "Para superar a ilusão do prazer imediato, Sócrates propõe uma arte de medir bens e males sem distorção de perspectiva.",
                "pt": "'...se nosso bem viver consistisse nisso — em praticar e escolher as grandes extensões, e evitar e não praticar as pequenas —, que salvação da vida nos apareceria? Acaso a arte da medição (metretiké téchne) ou o poder da aparência? Não é verdade que esta última nos faria vagar e alternar para cima e para baixo muitas vezes sobre as mesmas coisas, arrependendo-nos tanto em nossas ações quanto nas escolhas do grande e do pequeno, enquanto a arte da medição teria anulado essa ilusão e, revelando a verdade, teria feito a alma repousar em serenidade, permanecendo junto ao verdadeiro, e salvado a vida? Reconheceriam os humanos diante disso que é a arte da medição, e não outra, que nos salvaria?' 'A medição', concordou ele. 'E que dizer se a salvação de nossa vida estivesse na escolha do ímpar e do par, quando se deve escolher corretamente o mais ou o menos, seja em relação a si mesmo ou ao outro, quer esteja perto quer longe? O que nos salvaria a vida?'",
                "note": "A *téchne metretiké* antecipa o projeto racionalista de superar as ilusões sensíveis. Ao aproximar coragem e sabedoria como cálculo do verdadeiro bem, Sócrates inverte a tese inicial de Protágoras sobre o ensino da virtude.",
            },
        ],
    },
    {
        "slug": "cratilo",
        "title": "Crátilo",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg005.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG005",
        "sections": [
            {
                "id": "physis-nomos",
                "title": "Natureza (Phýsis) vs. Convenção (Nómos)",
                "stephanus": "383a–383b",
                "range": ("383a", "383b"),
                "speaker": "Hermógenes & Crátilo",
                "summary": "Hermógenes resume para Sócrates a disputa radical sobre a correção natural ou convencional dos nomes.",
                "pt": "HERMÓGENES: Queres então que partilhemos a discussão também com Sócrates aqui presente? CRÁTILO: Se te parecer bem. HERMÓGENES: Crátilo afirma aqui, Sócrates, que existe uma correção natural dos nomes para cada uma das coisas que são, e que nome não é aquilo que alguns convencionam chamar emitindo uma parte de sua própria voz, mas que há uma retidão inata dos nomes, a mesma para todos, gregos e bárbaros. Pergunto-lhe então se o seu próprio nome verdadeiro é Crátilo ou não; ele concorda que sim. 'E o de Sócrates?', perguntei. 'Sócrates', respondeu. 'Portanto, para todos os outros humanos também, o nome que chamamos a cada um é o nome de cada um?' Mas ele disse: 'Ao menos o teu nome não é Hermógenes, mesmo que todos os humanos assim te chamem.' Enquanto eu perguntava e desejava saber o que ele queria dizer com isso...",
                "note": "O gracejo inicial tem peso filosófico: Hermógenes significa 'gerado por Hermes' (deus do comércio e da sorte), mas ele era pobre — daí Crátilo negar que seja seu nome verdadeiro! Começa assim o debate [[physis-nomos|phýsis × nómos]] e [[ortotes-onomaton|orthótes onomáton]].",
            },
            {
                "id": "nome-instrumento",
                "title": "O Nome como Instrumento Dialético",
                "stephanus": "388b–388c",
                "range": ("388b", "388c"),
                "speaker": "Sócrates & Hermógenes",
                "summary": "Sócrates compara o nome à lançadeira do tecelão: sua função é ensinar e distinguir a essência das coisas.",
                "pt": "SÓCRATES: E quando tecemos com a lançadeira, que fazemos? Não separamos a trama e os fios da urdidura que estavam entrelaçados? HERMÓGENES: Sim. SÓCRATES: Então também acerca da verruma e dos demais instrumentos poderás dizer o mesmo? HERMÓGENES: Certamente. SÓCRATES: E podes dizer o mesmo acerca do nome? Sendo o nome um instrumento, que fazemos ao nomear? HERMÓGENES: Não sei dizer. SÓCRATES: Acaso não ensinamos algo uns aos outros e distinguimos as coisas conforme são? HERMÓGENES: Certamente. SÓCRATES: O nome é, pois, um instrumento didático e capaz de distinguir a essência, assim como a lançadeira distingue o tecido. HERMÓGENES: Sim. SÓCRATES: E a lançadeira pertence à arte da tecelagem? HERMÓGENES: Como não? SÓCRATES: Portanto, o tecelão saberá usar bem a lançadeira, e usá-la bem é usá-la segundo a tecelagem; já o que ensina saberá usar bem o nome, e usá-lo bem é usá-lo didaticamente. HERMÓGENES: Sim. SÓCRATES: E da obra de quem fará bom uso o tecelão quando emprega a lançadeira? HERMÓGENES: Da obra do carpinteiro. SÓCRATES: De qualquer carpinteiro, ou daquele que possui a arte? HERMÓGENES: Daquele que possui a arte.",
                "note": "A metáfora do *órganon* desloca a pergunta: assim como o tecelão supervisiona o fabricante da lançadeira, o [[dialetica|dialético]] — quem sabe perguntar e responder — supervisiona o legislador dos nomes.",
            },
            {
                "id": "fluxo-heraclito",
                "title": "O Fluxo de Heráclito",
                "stephanus": "402a",
                "range": ("402a", "402a"),
                "speaker": "Sócrates & Hermógenes",
                "summary": "Em meio às etimologias, Sócrates evoca a célebre imagem heraclítica do rio em que não se entra duas vezes.",
                "pt": "SÓCRATES: É até risível dizê-lo, mas creio que guarda certa verossimilhança. HERMÓGENES: Que ideia é essa? SÓCRATES: Parece-me divisar Heráclito proferindo antigas sabedorias, literalmente do tempo de Crono e Reia, coisas que também Homero dizia. HERMÓGENES: Como dizes isso? SÓCRATES: Heráclito afirma em algum lugar que todas as coisas passam e nada permanece; e, comparando os seres à corrente de um rio, diz que não poderias entrar duas vezes no mesmo rio. HERMÓGENES: É exatamente assim.",
                "note": "Esta é uma das fontes antigas mais famosas da doutrina do fluxo (*pánta choreî*, 'tudo se move'). Mais adiante no diálogo — e depois no *Teeteto* — Platão usará o fluxo radical justamente para mostrar por que o conhecimento exige algo estável.",
            },
            {
                "id": "limite-mimese",
                "title": "A Parábola dos Dois Crátilos",
                "stephanus": "432b–432d",
                "range": ("432b", "432d"),
                "speaker": "Sócrates & Crátilo",
                "summary": "Se um nome copiasse perfeitamente o objeto, não seria mais signo, mas um segundo exemplar da coisa.",
                "pt": "'...se algo for acrescentado, logo se tornou outro. Mas de uma representação e de toda imagem em geral, talvez não seja esta a correção; pelo contrário, não é de modo algum necessário reproduzir tudo tal como é aquilo a que se assemelha, se há de continuar sendo uma imagem. Considera se digo algo pertinente. Existiriam duas coisas tais como Crátilo e a imagem de Crátilo, se algum deus reproduzisse não apenas a tua cor e forma como fazem os pintores, mas também fizesse tudo o que há em teu interior igual ao que é teu, conferisse as mesmas maciezes e temperaturas, infundisse movimento, alma e pensamento como os teus e, em uma palavra, pusesse a teu lado outra coisa inteiramente igual a tudo o que tens? Isso seria então Crátilo e a imagem de Crátilo, ou dois Crátilos?' CRÁTILO: 'A mim parecem dois Crátilos, Sócrates.' SÓCRATES: 'Vês então, amigo, que é preciso buscar outra espécie de correção para a imagem além da que acabávamos de mencionar, e não forçar que ela deixe de ser imagem se algo faltar ou sobrar? Não percebes quão longe ficam as imagens de possuir as mesmas propriedades daquilo de que são imagens?' CRÁTILO: 'Percebo.' SÓCRATES: 'Ridículos seriam os efeitos que as coisas sofreriam dos nomes que lhes pertencem, Crátilo, se estes fossem em tudo e por tudo idênticos a elas: tudo se duplicaria, e ninguém poderia dizer qual é a coisa mesma e qual é o nome.' CRÁTILO: 'Dizes a verdade.' SÓCRATES: 'Coragem, pois, nobre amigo: admite também que um nome pode ser bem...'",
                "note": "Um argumento decisivo para a semiótica: a representação ([[mimesis|mímesis]]) requer **diferença** em relação ao referente. A perfeição mimética absoluta colapsa o signo na coisa.",
            },
            {
                "id": "formas-estaveis",
                "title": "A Necessidade de Formas Estáveis",
                "stephanus": "439c–439e",
                "range": ("439c", "439e"),
                "speaker": "Sócrates & Crátilo",
                "summary": "Sócrates encerra o diálogo defendendo o Belo e o Bom em si contra o turbilhão do fluxo universal.",
                "pt": "'...muitos nomes que apontam para o mesmo lado nos enganam, se de fato os que os instituíram os estabeleceram pensando que todas as coisas estão sempre indo e fluindo — pois também a mim parecem ter pensado assim —; mas talvez não seja assim que as coisas sejam: talvez eles mesmos tenham caído como que num redemoinho, confundindo-se e arrastando também a nós para dentro dele. Considera, admirável Crátilo, aquilo que eu muitas vezes sonho. Devemos afirmar que existe algo que é o Belo em si, o Bom em si e cada um dos entes assim considerados, ou não?' CRÁTILO: 'A mim parece que existe, Sócrates.' SÓCRATES: 'Examinemos então aquilo mesmo — não se um rosto particular é belo ou algo semelhante, pois todas essas coisas parecem fluir —, mas não é o Belo em si sempre tal como é?' CRÁTILO: 'Necessariamente.' SÓCRATES: 'Seria então possível referir-se a ele corretamente se ele estivesse sempre escapando — dizendo primeiro que é \"aquilo\" e depois que é \"tal\" —, ou seria necessário que, no instante mesmo em que falamos, logo se tornasse outra coisa, escapasse e deixasse de ser assim?' CRÁTILO: 'Necessariamente.' SÓCRATES: 'Como poderia ser algo aquilo que nunca permanece do mesmo modo? Se alguma vez permanece igual, nesse intervalo evidentemente nada se altera; e se permanece sempre igual e o mesmo, como mudaria ou se moveria sem sair de sua própria forma (idéa)?' CRÁTILO: 'De modo algum.' SÓCRATES: 'E, mais ainda, tampouco poderia ser conhecido por ninguém!'",
                "note": "Aqui o *Crátilo* se abre diretamente para o *Parmênides* e o *Teeteto*: para além da etimologia, o estudo da verdade deve dirigir-se às próprias [[eidos|Formas (idéai)]], que garantem estabilidade ao discurso e ao saber.",
            },
        ],
    },
    {
        "slug": "parmenides",
        "title": "Parmênides",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg009.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG009",
        "sections": [
            {
                "id": "zenao-formas",
                "title": "A Hipótese das Formas Separadas",
                "stephanus": "128e–129a",
                "range": ("128e", "129a"),
                "speaker": "Zenão & Sócrates",
                "summary": "O jovem Sócrates responde aos paradoxos de Zenão distinguindo as Formas em si das coisas sensíveis que delas participam.",
                "pt": "'...se convinha ou não trazê-lo à luz. Por isso te escapa, Sócrates, que ele não foi escrito pela ambição de disputa de um jovem, mas pelo amor à honra de um homem maduro — ainda que, como disse, não tenhas feito má conjetura.' 'Pois aceito', disse Sócrates, 'e creio que seja como dizes. Mas responde-me isto: não consideras existir uma Forma em si e por si da Semelhança, e outra contrária a ela, que é o Dessemelhante? E que dessas duas participamos eu, tu e todas as demais coisas que chamamos múltiplas? E que as que participam da Semelhança tornam-se semelhantes exatamente na medida em que participam, as que participam da Dessemelhança tornam-se dessemelhantes, e as que participam de ambas tornam-se ambas? Mesmo que todas as coisas participem de ambos os contrários e sejam, por participar de ambos, semelhantes e dessemelhantes a si mesmas...'",
                "note": "Sócrates formula com nitidez a teoria clássica das [[eidos|Formas]] e da [[methexis|participação (méthexis)]]: que uma coisa sensível seja una e múltipla não é paradoxo — escândalo seria se a própria *Semelhança em si* se tornasse *Dessemelhança*.",
            },
            {
                "id": "dilema-participacao",
                "title": "O Dilema da Vela: Todo ou Parte?",
                "stephanus": "131b–131c",
                "range": ("131b", "131c"),
                "speaker": "Parmênides & Sócrates",
                "summary": "Parmênides submete a metáfora da participação a um dilema físico implacável usando o exemplo da vela de navio.",
                "pt": "'Então, sendo una e a mesma, ela estaria inteira e ao mesmo tempo em muitos seres separados entre si, e assim estaria separada de si mesma.' 'Não estaria', disse Sócrates, 'se fosse como o dia, que, sendo um só e o mesmo, está ao mesmo tempo em muitos lugares sem estar separado de si mesmo; se também cada Forma estivesse assim, una e a mesma em todos ao mesmo tempo.' 'Com que elegância, Sócrates', disse Parmênides, 'fazes uma mesma coisa estar em muitos lugares ao mesmo tempo — como se, estendendo uma vela sobre muitos homens, dissesses que uma coisa inteira está sobre muitos! Não é algo assim que julgas dizer?' 'Talvez', respondeu Sócrates. 'Então a vela estaria inteira sobre cada um, ou uma parte sobre um e outra parte sobre outro?' 'Uma parte.' 'Logo, Sócrates', prosseguiu ele, 'as próprias Formas são divisíveis, e as coisas que delas participam participariam de uma parte; já não estaria inteira em cada uma, mas uma parte em cada uma.' 'Parece que sim.' 'Aceitarás então dizer, Sócrates, que nossa Forma una é realmente dividida e continuará sendo una?' 'De modo algum', disse ele.",
                "note": "Observe a genialidade da réplica de Sócrates (a luz do dia, incorpórea) e o truque materializante de Parmênides (trocá-la por uma vela física). O objetivo não é destruir as Formas, mas mostrar os perigos de pensá-las como objetos espaciais.",
            },
            {
                "id": "terceiro-homem",
                "title": "O Argumento do Terceiro Homem",
                "stephanus": "132a–132b",
                "range": ("132a", "132b"),
                "speaker": "Parmênides & Sócrates",
                "summary": "O célebre argumento do regresso infinito mostra que aplicar a Forma a si mesma multiplica Formas sem fim.",
                "pt": "'Creio que pensas que cada Forma é una pelo seguinte motivo: quando muitas coisas te parecem grandes, talvez uma única e mesma ideia te pareça estar sobre todas ao observá-las, razão pela qual julgas haver uma só Grandeza.' 'Dizes a verdade', respondeu Sócrates. 'Mas e a própria Grandeza junto com as demais coisas grandes? Se olhares da mesma maneira com a alma sobre todas elas, não aparecerá novamente uma Grandeza única pela qual todas estas se mostram grandes?' 'Parece que sim.' 'Surgirá portanto outra Forma da Grandeza, nascida ao lado da própria Grandeza e das coisas que dela participam; e sobre todas estas ainda outra, pela qual todas serão grandes; e assim já não será una para ti cada uma das Formas, mas infinitas em multidão.' 'Mas, Parmênides', disse Sócrates, 'não poderia cada uma dessas Formas ser um pensamento (nóema), sem lhe caber surgir em outro lugar senão nas almas? Pois assim cada uma seria una e não sofreria mais aquilo que acabamos de dizer.' 'E então?', disse ele: 'cada pensamento é uno, mas pensamento de nada?' 'Impossível', respondeu. 'De algo, então?' 'Sim.'",
                "note": "Conhecido desde Aristóteles como o [[terceiro-homem|Argumento do Terceiro Homem]], este trecho é uma das peças de lógica metafísica mais discutidas da história da filosofia.",
            },
            {
                "id": "primeira-hipotese",
                "title": "A Primeira Hipótese: Se o Uno É",
                "stephanus": "137c–137d",
                "range": ("137c", "137d"),
                "speaker": "Parmênides & Aristóteles (o jovem)",
                "summary": "Início do colossal exercício dialético: se o Uno é estritamente uno, nada pode lhe ser atribuído — nem todo, nem partes, nem limite.",
                "pt": "'Estou pronto para ti, Parmênides', respondeu Aristóteles; 'pois é a mim que te referes ao falar do mais jovem. Pergunta, pois responderei.' 'Pois bem', disse ele: 'se o Uno é, acaso não se segue que o Uno não pode ser múltiplo?' 'Como poderia?' 'Portanto, não deve ser nem parte nem todo.' 'Por quê?' 'A parte é certamente parte de um todo.' 'Sim.' 'E que é o todo? Não é aquilo a que não falta nenhuma parte que seria um todo?' 'Sem dúvida.' 'Em ambos os casos, pois, o Uno seria composto de partes, tanto sendo um todo quanto tendo partes.' 'Necessariamente.' 'Assim, em ambos os casos, o Uno seria múltiplo e não uno.' 'Verdade.' 'Ora, é necessário que ele não seja múltiplo, mas uno em si.' 'É necessário.' 'Logo, não será todo nem terá partes, se o Uno há de ser uno.' 'De fato não.' 'Portanto, se não tem parte alguma, não poderia ter princípio, fim nem meio; pois tais coisas já seriam partes dele.' 'Correto.' 'E, no entanto, o fim e o princípio são o limite de cada coisa.' 'Como não?' 'Ilimitado é pois o Uno, se não tem nem princípio nem fim.' 'Ilimitado.' 'E também sem figura, portanto...'",
                "note": "A [[uno-parmenides|Primeira Hipótese]] inaugurou séculos de teologia negativa (Plotino, Proclo, Nicolau de Cusa): o Uno puro escapa a toda predicação, forma, tempo e conhecimento conceitual.",
            },
            {
                "id": "instante-exaiphnes",
                "title": "O Instante (Exaíphnes)",
                "stephanus": "156d–156e",
                "range": ("156d", "156e"),
                "speaker": "Parmênides & Aristóteles (o jovem)",
                "summary": "Entre o repouso e o movimento, Parmênides identifica uma natureza paradoxal fora do tempo: o instante súbito.",
                "pt": "'...estando no tempo.' 'De fato não.' 'Existe então aquela natureza extraordinária (átopos) em que ele estaria quando muda?' 'Qual é ela?' 'O instante (tò exaíphnes). Pois o instante parece significar algo tal que, a partir dele, se muda para um ou outro lado. Com efeito, não se muda a partir do repouso enquanto permanece em repouso, nem a partir do movimento enquanto se move; mas essa estranha natureza do instante assenta-se entre o movimento e o repouso, sem estar em tempo algum; e para ela e a partir dela muda tanto o que se move para o repouso quanto o que está em repouso para o movimento.' 'Parece que sim.' 'E também o Uno, pois, se está em repouso e se move, mudaria para um e outro estado — pois somente assim faria ambos —; mas, ao mudar, muda instantaneamente, e quando muda não estaria em tempo algum, nem se moveria então nem estaria em repouso.' 'De fato não.' 'Acaso não se passa o mesmo com as demais mudanças, quando passa do ser para a destruição...'",
                "note": "O *exaíphnes* (o 'súbito' / 'instante') atravessou o neoplatonismo e chegou à filosofia moderna (em especial Kierkegaard e Heidegger) como o ponto de ruptura fora do fluxo contínuo do tempo.",
            },
        ],
    },
    {
        "slug": "teeteto",
        "title": "Teeteto",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg006.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG006",
        "sections": [
            {
                "id": "maieutica",
                "title": "A Arte da Maiêutica",
                "stephanus": "150b–150c",
                "range": ("150b", "150c"),
                "speaker": "Sócrates & Teeteto",
                "summary": "Sócrates apresenta a célebre analogia entre o ofício de sua mãe Fenarete (parteira) e o exame filosófico das almas.",
                "pt": "'...darem à luz ora fantasmas ora filhos verdadeiros, mas que isso não é fácil de distinguir. Pois, se fosse o caso, a maior e mais bela tarefa das parteiras seria julgar o verdadeiro e o falso — não achas?' TEETETO: 'Acho sim.' SÓCRATES: 'À minha arte da maiêutica pertencem todas as outras atribuições que têm as parteiras, mas ela difere por assistir a homens e não a mulheres, e por examinar as almas que dão à luz, e não os corpos. E o mais importante em nossa arte é ser capaz de testar por todos os modos se o pensamento do jovem gera um fantasma e mentira ou algo fecundo e verdadeiro. Pois também isto tenho em comum com as parteiras: sou estéril de sabedoria; e aquilo que muitos já me censuraram — que interrogo os outros, mas nada declaro por mim mesmo sobre coisa alguma por não possuir nada de sábio —, censuram-me com razão. A causa disso é esta: o deus me obriga a exercer a maiêutica, mas impediu-me de gerar.'",
                "note": "A [[maieutica|maiêutica]] é a formulação mais madura do método socrático: o filósofo não despeja doutrinas na cabeça do aluno, mas ajuda a alma a parir — e a testar com rigor — os próprios pensamentos.",
            },
            {
                "id": "percepcao-protagoras",
                "title": "Conhecimento É Percepção (Protágoras)",
                "stephanus": "151e–152a",
                "range": ("151e", "152a"),
                "speaker": "Teeteto & Sócrates",
                "summary": "A primeira definição proposta por Teeteto leva diretamente à célebre fórmula relativista de Protágoras.",
                "pt": "'...alguém possa dizer. Parece-me pois que quem sabe algo percebe aquilo que sabe e, ao menos como agora me parece, nada mais é o conhecimento (epistéme) do que percepção (aísthesis).' SÓCRATES: 'Muito bem e com nobreza, rapaz! É assim que se deve falar quando se afirma algo. Mas vamos examiná-lo em conjunto, para ver se é fecundo ou vazio como o vento. Dizes que percepção é conhecimento?' TEETETO: 'Sim.' SÓCRATES: 'Não enunciaste, contudo, uma doutrina banal sobre o conhecimento, mas aquela mesma que também sustentava Protágoras; só que ele disse a mesma coisa de um modo algo diferente. Pois afirma em algum lugar que o ser humano é a medida de todas as coisas: das que são, enquanto são, e das que não são, enquanto não são. Já o leste, decerto?' TEETETO: 'Li, e muitas vezes.' SÓCRATES: 'Não diz ele então, mais ou menos, que tais como cada coisa me parece, tais ela é para mim, e tais como te parece, tais é para ti — sendo humanos tanto tu quanto eu?' TEETETO: 'É exatamente isso que ele diz.'",
                "note": "A junção entre [[aisthesis|aísthesis]] (percepção sensível) e a tese [[homo-mensura|homo mensura]] de Protágoras inaugura o exame clássico do relativismo epistemológico.",
            },
            {
                "id": "digressao-tales",
                "title": "Tales de Mileto e o Riso da Trácia",
                "stephanus": "174a–174b",
                "range": ("174a", "174b"),
                "speaker": "Sócrates & Teodoro",
                "summary": "Na célebre digressão sobre a liberdade do filósofo, Sócrates narra a anedota de Tales caindo no poço ao observar os astros.",
                "pt": "'...e investigando em toda parte a natureza inteira de cada um dos seres, sem rebaixar-se a nada do que está perto.' TEODORO: 'Como dizes isso, Sócrates?' SÓCRATES: 'Assim como contam de Tales, Teodoro: enquanto fazia astronomia e olhava para cima, caiu num poço; e diz-se que uma serva trácia, espirituosa e graciosa, zombou dele dizendo que se afanava por conhecer as coisas do céu, mas lhe escapava o que estava diante de si e junto aos seus pés. A mesma zombaria basta para todos os que passam a vida na filosofia. Pois, na verdade, ao tal homem escapam o vizinho e o próximo — não só o que ele faz, mas quase se é um ser humano ou algum outro animal. No entanto, que coisa é o ser humano e o que convém a tal natureza fazer ou sofrer de diferente dos demais seres, isso ele busca e se esforça por investigar. Compreendes, Teodoro, não é?' TEODORO: 'Compreendo, e dizes a verdade.'",
                "note": "Esta digressão (172c–177c) cria o contraste emblemático entre o filósofo — cidadão do universal — e o orador forense, preso à pressa da clepsidra (o relógio de água dos tribunais).",
            },
            {
                "id": "bloco-cera",
                "title": "O Bloco de Cera da Memória",
                "stephanus": "191c–191d",
                "range": ("191c", "191d"),
                "speaker": "Sócrates & Teeteto",
                "summary": "Para explicar como o erro é possível sem negar o saber, Sócrates imagina a memória como uma tábua de cera.",
                "pt": "'...talvez concorde, talvez resista. Pois estamos numa situação em que é preciso virar e examinar todo argumento. Vê então se digo algo pertinente: é possível alguém que antes não sabia algo vir a aprendê-lo depois?' TEETETO: 'É possível, sim.' SÓCRATES: 'E depois outra coisa, e ainda outra?' TEETETO: 'Como não?' SÓCRATES: 'Supõe então em nosso argumento que há em nossas almas um bloco moldável de cera — em uns maior, em outros menor; em uns de cera mais pura, em outros mais impura; em uns mais dura, em outros mais úmida, e em alguns na medida justa.' TEETETO: 'Suponho.' SÓCRATES: 'Digamos pois que é uma dádiva de Mnemósine, mãe das Musas, e que nele imprimimos tudo o que desejamos recordar dentre o que vemos, ouvimos ou concebemos por nós mesmos, submetendo-o às percepções e aos pensamentos como quem marca sinais com sinetes de anel; e aquilo que nele fica gravado recordamos e sabemos enquanto a imagem ali permanecer; mas o que se apagar ou não puder...'",
                "note": "O bloco de cera inaugura uma das metáforas mais duradouras da filosofia da mente — retomada por Aristóteles, pelos estoicos e por John Locke na *tábula rasa*.",
            },
            {
                "id": "opiniao-logos",
                "title": "Opinião Verdadeira com Lógos",
                "stephanus": "201c–201d",
                "range": ("201c", "201d"),
                "speaker": "Sócrates & Teeteto",
                "summary": "Após mostrar que juízes podem acertar apenas por persuasão, Teeteto lembra a definição clássica: dóxa verdadeira + lógos.",
                "pt": "'...julgando por ouvir dizer, tendo recebido uma opinião verdadeira, julgaram sem conhecimento, persuadidos corretamente, se é que bem julgaram?' TEETETO: 'Inteiramente.' SÓCRATES: 'Ora, amigo, se fossem a mesma coisa a opinião verdadeira, os veredictos dos tribunais e o conhecimento, jamais um juiz excelente formaria opinião reta sem conhecimento; agora, porém, parece que cada um é algo distinto.' TEETETO: 'O que eu ouvira alguém dizer, Sócrates, eu tinha esquecido, mas agora me lembro! Dizia ele que a opinião verdadeira acompanhada de lógos (razão/explicação) é conhecimento, enquanto a desprovida de lógos está fora do conhecimento; e que as coisas das quais não há lógos não são cognoscíveis — assim mesmo nomeando-as —, enquanto as que o possuem são cognoscíveis.' SÓCRATES: 'Como falas bem! Diz-me pois como ele distinguia as coisas cognoscíveis das que não o são, para ver se ouvimos do mesmo modo.' TEETETO: 'Não sei se saberei encontrá-lo; mas se outro o disser, creio que acompanharei.' SÓCRATES: 'Ouve então um sonho em troca de um sonho!'",
                "note": "A fórmula *alethès dóxa metà lógou* ('opinião verdadeira com lógos') prefigura a definição tradicional de conhecimento como **crença verdadeira justificada** — e mesmo assim o diálogo fecha em [[aporia|aporia]], provando que a filosofia permanece investigação viva.",
            },
        ],
    },
    {
        "slug": "timeu",
        "title": "Timeu",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg031.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG031",
        "sections": [
            {
                "id": "solon-sais",
                "title": "Sólon em Saís: 'Vós Gregos Sois Sempre Crianças'",
                "stephanus": "22b–22c",
                "range": ("22b", "22c"),
                "speaker": "Crítias (relatando Sólon)",
                "summary": "Um sacerdote egípcio revela a Sólon a antiguidade esquecida das civilizações e introduz o relato da Atlântida.",
                "pt": "'...contar a lenda de Pirra e como sobreviveram, traçar a genealogia dos seus descendentes e tentar contar os tempos recordando quantos anos haviam se passado desde os fatos de que falava; e então um sacerdote muitíssimo idoso disse: \"Ó Sólon, Sólon, vós gregos sois sempre crianças; não existe um grego velho!\" Ouvindo isso, perguntou Sólon: \"Que queres dizer com isso?\" \"Sois todos jovens na alma\", respondeu ele; \"pois não guardais nela nenhuma opinião antiga proveniente de antiga tradição, nem conhecimento encanecido pelo tempo. A causa disso é a seguinte: muitas destruições de seres humanos ocorreram e ocorrerão por muitas vias — as maiores pelo fogo e pela água, e outras menores por incontáveis outras causas. Pois mesmo aquilo que também entre vós se conta, que outrora Faetonte, filho do Sol, atrelou o carro do pai e, por não ser capaz de conduzi-lo no curso paterno, queimou tudo sobre a terra e pereceu atingido por um raio, isso é contado em forma de mito, mas a verdade...'\"",
                "note": "Esta abertura dramática liga o *Timeu* diretamente ao *Crítias*: a história humana é pontuada por cataclismos que apagam a memória escrita — uma ponte elegante com o mito de Theuth no *Fedro*.",
            },
            {
                "id": "ser-devir-demiurgo",
                "title": "Ser Eterno, Devir e o Demiurgo",
                "stephanus": "27d–28a",
                "range": ("27d", "28a"),
                "speaker": "Timeu",
                "summary": "O ponto de partida metafísico de toda a cosmologia platônica: a distinção entre o que sempre é e o que sempre devém.",
                "pt": "'...a nós cabe falar. E assim sejam invocados os deuses; quanto ao nosso esforço, devemos pedir que seja o modo mais fácil para vós aprenderdes e para eu expor claramente o que penso sobre o assunto proposto.' TIMEU: 'A meu ver, pois, deve-se distinguir primeiro o seguinte: que é aquilo que é sempre, sem ter geração, e que é aquilo que sempre vem a ser, sem nunca ser? O primeiro é apreensível pelo pensamento acompanhado de razão (noései metà lógou), pois permanece sempre o mesmo; o segundo é objeto de opinião acompanhada de percepção irracional (dóxei metà aisthéseos alógou), vindo a ser e perecendo, mas sem nunca ser verdadeiramente. Além disso, tudo o que vem a ser decorre necessariamente de alguma causa; pois é impossível a qualquer coisa ter geração sem causa. Portanto, sempre que o artesão divino (Demiurgo) fixa o olhar no que permanece sempre o mesmo e utiliza tal modelo para realizar a forma e a potência de sua obra, tudo o que executa é necessariamente belo...'",
                "note": "O [[demiurgo|Demiurgo]] platônico não cria *ex nihilo* como no Gênesis: ele é um artesão bom e inteligente que ordena o cosmos segundo o modelo eterno das [[eidos|Formas]].",
            },
            {
                "id": "tempo-eternidade",
                "title": "O Tempo como Imagem Móvel da Eternidade",
                "stephanus": "37d–37e",
                "range": ("37d", "37e"),
                "speaker": "Timeu",
                "summary": "Uma das frases mais famosas da filosofia ocidental: o tempo nasce junto com o céu como imagem numérica da eternidade.",
                "pt": "'...assim como ele mesmo é um vivente eterno, também procurou tornar este universo o mais semelhante possível a tal perfeição. Ora, a natureza daquele Vivente era eterna, e não era possível atribuir integralmente tal eternidade a algo gerado; concebeu então fazer uma certa imagem móvel da eternidade (eikò kinetón tina aiônos) e, enquanto ordenava o céu, fez da eternidade que permanece na unidade uma imagem eterna que avança segundo o número — justamente aquilo a que demos o nome de tempo. Pois os dias, as noites, os meses e os anos não existiam antes que o céu nascesse; ele engenhou sua geração junto com a constituição do céu. Tudo isso são partes do tempo, e o \"era\" e o \"será\" são formas geradas do tempo, que inadvertidamente transferimos sem razão à substância eterna. Dizemos com efeito que ela \"era\", \"é\" e \"será\", quando em verdade somente o \"é\" lhe convém...'",
                "note": "Note o contraste rigoroso entre *aión* (eternidade indivisível, à qual só cabe o 'é') e *chrónos* (tempo cósmico, medido pelo movimento dos astros e sujeito ao 'era' e ao 'será').",
            },
            {
                "id": "chora-receptaculo",
                "title": "A Chóra: Receptáculo e Ama do Devir",
                "stephanus": "48e–49a",
                "range": ("48e", "49a"),
                "speaker": "Timeu",
                "summary": "Além do Modelo eterno e da Cópia sensível, Timeu introduz um terceiro gênero enigmático e difícil de conceber: a Chóra.",
                "pt": "'...invocando novamente, comecemos outra vez a falar. E o novo começo acerca do universo seja dividido de modo mais amplo do que o anterior: antes distinguimos duas espécies, mas agora cumpre mostrar um terceiro gênero.' TIMEU: 'As duas eram suficientes para o que dissemos antes: uma posta como espécie do modelo, inteligível e sempre idêntica a si mesma; a segunda, imitação do modelo, sujeita à geração e visível. Não distinguimos então a terceira, pensando que aquelas duas bastariam; agora, porém, o argumento parece obrigar-nos a tentar esclarecer por palavras uma espécie difícil e obscura. Que potência e natureza devemos supor-lhe? Sobretudo esta: ser o receptáculo de todo o devir (ypodoché), como que uma ama. É verdade o que dissemos, mas é preciso falar dela com maior clareza, embora seja difícil...'",
                "note": "A [[chora|Chóra]] ('espaço', 'lugar', 'receptáculo') é uma das noções mais fascinantes do *Timeu*: nem Forma nem corpo sensível, é o meio plástico onde as formas geométricas se imprimem — e inspirou debates até a física moderna e Jacques Derrida.",
            },
            {
                "id": "solidos-platonicos",
                "title": "Os Triângulos e os Sólidos Platônicos",
                "stephanus": "53c–53e",
                "range": ("53c", "53e"),
                "speaker": "Timeu",
                "summary": "Platão reduz os quatro elementos clássicos (fogo, terra, água, ar) a poliedros regulares formados por triângulos retângulos.",
                "pt": "'...esclarecer-vos em um discurso insólito; mas, como participais dos caminhos de formação pelos quais é necessário demonstrar o que se diz, seguireis comigo. Primeiro, que fogo, terra, água e ar são corpos é evidente para todos; e toda espécie de corpo tem também profundidade. Ora, é de toda necessidade que a profundidade seja envolvida por superfície plana; e toda base plana retilínea compõe-se de triângulos. E todos os triângulos derivam de dois triângulos, cada um com um ângulo reto e dois agudos: um deles tem de cada lado metade de um ângulo reto delimitado por lados iguais (isósceles); o outro tem partes desiguais delimitadas por lados desiguais (escaleno). Eis o princípio do fogo e dos demais corpos que estabelecemos seguindo um discurso verossímil unido à necessidade; os princípios ainda mais altos conhece-os Deus e, entre os homens, quem lhe seja caro. Resta dizer quais seriam os quatro corpos mais belos, dessemelhantes entre si, mas alguns capazes de nascer uns dos outros ao se dissolverem; pois, alcançando isso, teremos a verdade sobre a geração da terra, do fogo e dos elementos intermediários proporcionais. A ninguém concederemos que haja em parte alguma corpos visíveis mais belos do que estes, cada qual em seu gênero. Esforcemo-nos, portanto, por compor os quatro gêneros de corpos que se destacam pela beleza e afirmar que apreendemos suficientemente sua natureza.'",
                "note": "Os [[solidos-platonicos|Sólidos Platônicos]] — tetraedro (fogo), cubo (terra), octaedro (ar), icosaedro (água) e dodecaedro (esfera cósmica) — são um marco da matematização da natureza, mais de dois milênios antes de Kepler e Galileu.",
            },
        ],
    },
    {
        "slug": "critias",
        "title": "Crítias",
        "subtitle": "Edição Bilíngue Comentada — Trechos Canônicos",
        "xml": "tlg0059.tlg032.perseus-grc2.xml",
        "sourceRef": "Perseus Digital Library (OCT · Burnet) — TLG0059.TLG032",
        "sections": [
            {
                "id": "partilha-deuses",
                "title": "A Partilha da Terra entre os Deuses",
                "stephanus": "109b–109c",
                "range": ("109b", "109c"),
                "speaker": "Crítias",
                "summary": "Os deuses dividem a Terra não por disputa, mas por justiça — e Atena e Hefesto recebem a Ática.",
                "pt": "'Outrora os deuses repartiram por sorteio toda a Terra conforme as regiões — não por contenda, pois não seria razoável que deuses ignorassem o que convém a cada um deles, nem que, sabendo o que cabe melhor a outros, tentassem apropriar-se disso por disputas. Recebendo por sortes da justiça o que lhes era caro, povoaram as regiões e, após povoá-las, alimentavam-nos como pastores aos rebanhos, como suas posses e crias — exceto que não forçavam corpos com corpos como pastores tangem o gado a golpes, mas, governando o vivente mais fácil de dirigir desde a popa, tocavam a alma com persuasão, como com um leme, segundo seu próprio pensamento, e assim guiavam todo o gênero mortal. Outros deuses, pois, sorteando outras regiões, ordenavam-nas; mas Hefesto e Atena, tendo natureza comum — tanto por serem irmãos do mesmo pai quanto por tenderem aos mesmos fins pelo amor à sabedoria e à arte —, receberam ambos em partilha esta mesma terra como própria e propícia à virtude...'",
                "note": "A metáfora náutica do governo pela persuasão (*peithó*) — oposta à força bruta — espelha a cidade justa de *A República* e estabelece o contraste moral com a Atlântida.",
            },
            {
                "id": "atenas-primordial",
                "title": "A Atenas Primordial e Seus Guardiões",
                "stephanus": "110c–110d",
                "range": ("110c", "110d"),
                "speaker": "Crítias",
                "summary": "Crítias projeta no passado mítico de Atenas as instituições comunais dos guardiões de A República.",
                "pt": "'...quanto aos animais gregários, fêmeas e machos, toda espécie tem por natureza a capacidade de praticar em comum a virtude que lhe é própria. Habitavam então nesta região os demais grupos de cidadãos dedicados aos ofícios e ao cultivo do alimento da terra; mas a classe guerreira, separada desde o princípio por homens divinos, morava à parte, dispondo de tudo o que convinha ao sustento e à educação, sem que nenhum deles possuísse nada em particular, considerando tudo comum a todos, e não aceitando receber dos demais cidadãos nada além do alimento suficiente — praticando tudo aquilo que ontem se expôs sobre os guardiões propostos em hipótese. E também era plausível e verdadeiro o que se dizia acerca de nossa terra: primeiro, que naquele tempo suas fronteiras se estendiam até o Istmo e pelo resto do continente até...'",
                "note": "A Atenas arcaica funciona como encarnação histórica do modelo político da *República*: sobriedade, ausência de propriedade privada entre os guardiões e harmonia com o território.",
            },
            {
                "id": "atlantida-aneis",
                "title": "A Ilha da Atlântida e os Anéis de Posídon",
                "stephanus": "113d–113e",
                "range": ("113d", "113e"),
                "speaker": "Crítias",
                "summary": "A origem mítica da cidadela atlante: Posídon molda anéis alternados de terra e mar para proteger Clito.",
                "pt": "'...dentre os homens nascidos da terra, vivia um de nome Evenor, casado com Leucipa; geraram uma única filha, Clito. Quando a jovem já chegara à idade de casar, morreram-lhe a mãe e o pai; Posídon então, tomado de desejo por ela, uniu-se a ela e, querendo tornar bem fortificada a colina onde ela habitava, rompeu-a em círculo à volta, modelando anéis alternados de mar e terra, menores e maiores uns em torno dos outros — dois de terra e três de mar —, como que torneados desde o centro da ilha e sempre equidistantes, de modo a torná-la inacessível aos humanos, pois naquele tempo ainda não havia navios nem navegação. E ele mesmo, como deus, adornou com facilidade a ilha central, fazendo brotar do subsolo duas fontes de água, uma quente e outra fria escorrendo de uma nascente, e fazendo nascer da terra alimento variado e abundante. CRÍTIAS: Gerou cinco pares de filhos gêmeos, criou-os e, dividindo toda a ilha da Atlântida em dez partes, deu ao mais velho do primeiro par...'",
                "note": "A engenharia geométrica dos anéis concêntricos de Posídon — fonte literária de toda a tradição ocidental sobre a Atlântida — destaca o caráter monumental e artificial do poder atlante.",
            },
            {
                "id": "hybris-zeus",
                "title": "A Queda por Hýbris e o Conselho de Zeus",
                "stephanus": "121a–121c",
                "range": ("121a", "121c"),
                "speaker": "Crítias",
                "summary": "Enquanto o elemento divino prevaleceu, os atlantes desprezavam a luxúria; quando a ambição venceu, Zeus convocou os deuses.",
                "pt": "'...suportavam com facilidade a massa de ouro e de outras posses como se fosse um peso; e, não embriagados pelo luxo nem perdendo o autodomínio por causa da riqueza, não tropeçavam, mas sóbrios percebiam com agudeza que até todas essas coisas crescem a partir da amizade comum acompanhada de virtude, enquanto pelo zelo e honra excessivos dedicados às riquezas elas próprias definham e a virtude perece junto com elas. Por força desse discernimento e da permanência da natureza divina, cresceram entre eles todos os bens que antes descrevemos. Quando, porém, a porção divina neles se foi extinguindo, mesclada repetidas vezes a muito elemento mortal, e o caráter humano prevaleceu, já incapazes de suportar a prosperidade presente, tornaram-se desmesurados: aos olhos de quem sabia ver, pareciam vergonhosos por perderem os bens mais belos dentre os mais valiosos; mas aos incapazes de discernir a vida verdadeira para a felicidade, justamente então pareciam sumamente belos e venturosos, inchados de ganância injusta e poder. Então Zeus, deus dos deuses, que reina segundo as leis e é capaz de contemplar tais coisas, vendo uma estirpe outrora nobre em estado miserável e querendo impor-lhes um castigo para que, disciplinados, se tornassem mais harmoniosos, reuniu todos os deuses em sua morada mais venerável — situada no centro de todo o universo e de onde se observa tudo quanto participa do devir — e, tendo-os reunido, falou—'",
                "note": "O *Crítias* termina exatamente nesse travessão célebre (*'e, tendo-os reunido, falou—'*). Como advertência ética e política, o texto mostra que a queda de um império começa por dentro, quando a ganância (*pleonexía*) sufoca a virtude.",
            },
        ],
    },
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for w in WORKS_DATA:
        sections_out = []
        for s in w["sections"]:
            orig = extract_range(w["xml"], s["range"][0], s["range"][1])
            sections_out.append({
                "id": s["id"],
                "title": s["title"],
                "stephanus": s["stephanus"],
                "summary": s["summary"],
                "pairs": [
                    {
                        "stephanus": s["stephanus"],
                        "speaker": s["speaker"],
                        "original": orig,
                        "pt": s["pt"],
                        "note": s["note"],
                    }
                ],
            })
        doc = {
            "slug": w["slug"],
            "title": w["title"],
            "subtitle": w["subtitle"],
            "translationMethod": "Tradução didática por IA (PT-BR) acompanhada do texto original em Grego Antigo (edição crítica de John Burnet / Perseus)",
            "sourceRef": w["sourceRef"],
            "sections": sections_out,
        }
        out_path = OUT_DIR / f"{w['slug']}.json"
        out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"✓ {out_path.name:20} | {len(sections_out)} seções bilíngues")


if __name__ == "__main__":
    main()

# Friedrich Nietzsche — Em Breve no Codex

**Friedrich Nietzsche (1844–1900)** será a **segunda grande coleção** do **Klughub Codex**. Ele foi escolhido como sequência imediata de Platão porque o diálogo crítico entre os dois atravessa toda a cultura ocidental — e porque Nietzsche já possui vídeos dedicados no canal **[Klughub (@klughub)](https://www.youtube.com/@klughub)**.

> [!KLUGHUB] Já no YouTube @klughub
> Enquanto os textos bilíngues e diagramas de Nietzsche são preparados para o Codex, você pode assistir às análises já publicadas no canal **Klughub** sobre:
> - ***O Nascimento da Tragédia*** (1872) — o apolíneo e o dionisíaco
> - ***Assim Falou Zaratustra*** (1883–1885) — o além-do-homem, o eterno retorno e a vontade de potência
>
> Acesse diretamente em [youtube.com/@klughub](https://www.youtube.com/@klughub).

## Por que Nietzsche vem logo após Platão?

Nietzsche se descrevia como um **"platonismo invertido"**. Onde Platão enxergava a razão ([[logistikon|logistikón]]) acima das paixões e um mundo eterno das [[eidos|Formas]] acima do corpo perecível, Nietzsche propõe uma virada radical:

| Eixo filosófico | Platão | Nietzsche |
| --- | --- | --- |
| **Metafísica** | Dois mundos: o sensível (cópia) e o inteligível (verdadeiro). | Um único mundo: a vida terrena em devir constante. |
| **Sócrates** | Mártir da razão e da [[arete\|virtude]]. | Símbolo da decadência do instinto trágico (*O Nascimento da Tragédia*). |
| **Moral e Justiça** | [[dikaiosyne\|Dikaiosyne]] fundada no Bem universal. | Genealogia dos valores: moral dos senhores vs. moral do rebanho. |
| **Arte e [[mimesis\|Mímesis]]** | Poesia imitativa subordinada à verdade racional. | A arte como atividade metafísica suprema que justifica a existência. |

## Pipeline de Domínio Público Já Preparado

O script `scripts/fetch_sources.py` já contém o catálogo de IDs do **Project Gutenberg** pronto para ingestão da futura **Edição II**:

| Obra Planejada | Ano | ID Project Gutenberg | Tradutor (Domínio Público) | Status no @klughub |
| --- | --- | --- | --- | --- |
| *O Nascimento da Tragédia* | 1872 | `#51356` | Wm. A. Haussmann | Analisada no canal |
| *Assim Falou Zaratustra* | 1883–1885 | `#1998` | Thomas Common | Analisada no canal |
| *Além do Bem e do Mal* | 1886 | `#4363` | Helen Zimmern | Planejada |

> [!NOTA] Como contribuir com a Edição II
> A arquitetura do Klughub Codex é modular: para adicionar Nietzsche basta baixar as fontes em `data/sources/`, criar os artigos em `content/obras/`, adicionar as edições bilíngues comentadas em `data/bilingual/` e ativar o status `"active"` em `data/catalog.json`. O passo a passo completo está documentado no `README.md` do repositório.

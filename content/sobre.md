# Sobre o Klughub Codex

O **Klughub Codex** é uma wiki moderna, gratuita e didática de filosofia em língua portuguesa, concebida como extensão editorial do canal do YouTube **[Klughub (@klughub)](https://www.youtube.com/@klughub)**.

> [!KLUGHUB] Manifesto do Canal
> *"Filosofia, literatura, economia, humanidades e finanças impulsionadas por Inteligência Artificial Generativa — tudo em um só lugar."*
>
> O Codex nasce para dar profundidade, leitura direta das fontes primárias e visualização interativa aos temas discutidos no canal.

## Como funciona a curadoria e a IA

Cada obra do Codex combina **quatro camadas complementares** para tornar o estudo dos clássicos rigoroso e acessível:

1. **Estudo & Análise (Wiki):** artigos em Markdown com contexto histórico, arquitetura argumentativa, tabelas comparativas e links para o glossário conceitual.
2. **Leitura Bilíngue Comentada:** trechos canônicos alinhados parágrafo por parágrafo entre o **original em Grego Antigo** (edição crítica de John Burnet / *Oxford Classical Texts* via Perseus Digital Library) e uma **tradução didática por IA em português do Brasil**, acompanhados de paginação Stephanus, notas analíticas e opção secundária de consulta ao inglês de Benjamin Jowett.
3. **Texto Integral (Domínio Público):** o diálogo completo carregado localmente a partir do Project Gutenberg, pronto para busca instantânea e leitura por seções/livros — além de links diretos para as edições em grego antigo no GitHub.
4. **Ilustrações Interativas:** diagramas e simuladores em JavaScript/SVG que transformam conceitos abstratos (como a Biga Alada, a Escada de Eros e a Alegoria da Caverna) em modelos exploráveis.

> [!NOTA] Transparência sobre fontes e traduções
> A filosofia exige rigor com as fontes:
> - **Grego Antigo (Leitura Bilíngue):** edição crítica de **John Burnet** (*Platonis Opera*, Oxford Classical Texts), disponibilizada pela **[Perseus Digital Library](https://www.perseus.tufts.edu/)** sob licença **CC BY-SA 4.0** através do repositório [`classicaholic/Plato`](https://github.com/classicaholic/Plato) (com referência complementar a [`jtauber/plato-texts`](https://github.com/jtauber/plato-texts)).
> - **Inglês (Texto Integral e referência opcional):** traduções clássicas de **Benjamin Jowett** (1817–1893), em domínio público via **Project Gutenberg**:
>   - *Apologia de Sócrates*: eBook #1656
>   - *O Banquete*: eBook #1600
>   - *Fedro*: eBook #1636
>   - *A República*: eBook #1497
>
> As traduções para o português apresentadas na aba **Leitura Bilíngue** são produzidas com auxílio de **IA Generativa**, sempre com foco didático e sinalização explícita de seu método. Para quem deseja estudar em profundidade, a wiki inclui ainda o script `scripts/translate_gemini.py` para gerar traduções integrais locais via Google Gemini.

## Roteiro de Expansão

| Edição | Filósofo | Obras | Status |
| --- | --- | --- | --- |
| **Edição I** | Platão | *Apologia*, *O Banquete*, *Fedro*, *A República* | Publicada |
| **Edição II** | Friedrich Nietzsche | *O Nascimento da Tragédia*, *Assim Falou Zaratustra*, *Além do Bem e do Mal* | Planejada |
| **Futuras** | Pré-socráticos, Aristóteles, Descartes, Schopenhauer, Sexto Empírico | Diálogos e tratados em domínio público | Em curadoria |

## Por que começar por Platão e depois Nietzsche?

Existe uma arco intelectual extraordinário entre os dois autores: Platão inaugura a metafísica das Formas eternas, a defesa da razão como guia da alma e o ideal de uma verdade acima das aparências. Mais de dois mil anos depois, **Nietzsche** define sua própria filosofia como uma tentativa de inverter o platonismo — recolocando o corpo, a arte trágica e a afirmação da vida no centro do pensamento. Ler ambos lado a lado ilumina toda a história da filosofia ocidental.

## Tecnologia e Hospedagem

O Klughub Codex é uma aplicação web estática **zero-build** (HTML5, CSS moderno e ES Modules nativos em JavaScript), hospedada gratuitamente no **GitHub Pages**. Todo o conteúdo é aberto, versionável e editável em Markdown e JSON.

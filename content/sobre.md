# Sobre o Klughub Codex

O **Klughub Codex** é uma wiki moderna, gratuita e didática de filosofia em língua portuguesa, concebida como extensão editorial do canal do YouTube **[Klughub (@klughub)](https://www.youtube.com/@klughub)**.

> [!KLUGHUB] Manifesto do Canal
> *"Filosofia, literatura, economia, humanidades e finanças impulsionadas por Inteligência Artificial Generativa — tudo em um só lugar."*
>
> O Codex nasce para dar profundidade, leitura direta das fontes primárias e visualização interativa aos temas discutidos no canal.

## Como funciona a curadoria e a IA

Cada obra do Codex combina **quatro camadas complementares** para tornar o estudo dos clássicos rigoroso e acessível:

1. **Estudo & Análise (Wiki):** artigos em Markdown com contexto histórico, arquitetura argumentativa, tabelas comparativas e links para o glossário conceitual.
2. **Leitura Bilíngue Comentada:** trechos canônicos alinhados parágrafo por parágrafo entre o **idioma original** (**Grego Antigo** para Platão; **Alemão** para Nietzsche, Schleiermacher e Dilthey; **Francês** para Bergson) e uma **tradução didática por IA em português do Brasil**, com notas analíticas e referências precisas.
3. **Texto Integral / Fontes Originais (Domínio Público):** obras completas e trechos canônicos carregados localmente a partir de acervos abertos, prontos para busca instantânea e leitura por seções/livros.
4. **Ilustrações Interativas:** **20 diagramas e simuladores** em JavaScript/SVG que transformam conceitos abstratos (da Biga Alada, Balança *Que sais-je?*, *Cogito*, Justa Medida e Substância Única ao Cone da Memória e ao Círculo Hermenêutico) em modelos exploráveis.

> [!NOTA] Transparência sobre fontes e traduções
> A filosofia exige rigor com as fontes:
> - **Platão — Grego Antigo (Passagens Bilíngues e Texto Integral):** edição crítica de **John Burnet** (*Platonis Opera*, Oxford Classical Texts), via **[Perseus Digital Library](https://www.perseus.tufts.edu/)** sob licença **CC BY-SA 4.0** no repositório [`classicaholic/Plato`](https://github.com/classicaholic/Plato) (referência complementar em inglês de **Benjamin Jowett**, Project Gutenberg `#1656`, `#1600`, `#1636`, `#1497`).
> - **Nietzsche — Alemão (Original nas Passagens Bilíngues e no Texto Integral):**
>   - *O Nascimento da Tragédia* (`#7206`), *Humano, Demasiado Humano* (`#7207`), *Assim Falou Zaratustra* (`#7205`), *Além do Bem e do Mal* (`#7204`) e *Ecce Homo* (`#7202`) via **Project Gutenberg / Projekt Gutenberg-DE** (domínio público).
>   - *Genealogia da Moral* (1887) via **[Nietzsche Source — Digitale Kritische Gesamtausgabe (eKGWB/GM)](https://www.nietzschesource.org/eKGWB/GM)** (com referência em inglês no Project Gutenberg `#52319`).
> - **Henri Bergson — Francês (Original nas Passagens Bilíngues e no Texto Integral):**
>   - *Matéria e Memória* (1896), *O Riso* (1900) e *A Evolução Criadora* (1907) via **[Wikisource em Francês](https://fr.wikisource.org/)** (domínio público; referências em inglês no Project Gutenberg `#4352` e `#26163`).
> - **Schleiermacher & Dilthey — Alemão (Hermenêutica):**
>   - *Sobre a Religião* (1799), *Monólogos* (1800), *Introdução às Ciências do Espírito* (1883) e *A Construção do Mundo Histórico* (1910) via **[Zeno.org](http://www.zeno.org/Philosophie)** (domínio público).
>   - *Hermenêutica e Métodos de Tradução* (1813/1838) e *O Surgimento da Hermenêutica* (1900): trechos canônicos verificados com links para os fac-símiles históricos no Internet Archive e MDZ.
>
> As traduções para o português apresentadas no Codex são produzidas com auxílio de **IA Generativa**, sempre com foco didático e sinalização explícita de seu método. O repositório também inclui `scripts/translate_gemini.py` (com suporte a fontes em grego antigo, alemão, francês e inglês) para gerar traduções integrais locais via Google Gemini.

## Acervo Publicado & Roteiro

| Filósofo | Obras | Idioma Original | Status |
| --- | --- | --- | --- |
| Platão | *Apologia* ★, *O Banquete* ★, *Fedro* ★, *A República* ★ | Grego Antigo | Publicada |
| Friedrich Nietzsche | *O Nascimento da Tragédia* ★, *Humano, Demasiado Humano* ★, *Assim Falou Zaratustra* ★, *Além do Bem e do Mal* ★, *Genealogia da Moral* ★, *Ecce Homo* ★ | Alemão | Publicada |
| Henri Bergson | *Matéria e Memória* (1896) ★, *O Riso* (1900) ★, *A Evolução Criadora* (1907) ★ | Francês | Publicada |
| Friedrich Schleiermacher | *Hermenêutica e Métodos de Tradução* (1813/1838, trechos), *Sobre a Religião* (1799) ★, *Monólogos* (1800) ★ | Alemão | Publicada |
| Wilhelm Dilthey | *O Surgimento da Hermenêutica* (1900, trechos), *Introdução às Ciências do Espírito* (1883) ★, *A Construção do Mundo Histórico* (1910) ★ | Alemão | Publicada |
| Aristóteles | *Ética a Nicômaco* (10 livros) ★, *Política* (8 livros) ★ | Grego Antigo | Publicada |
| Baruch Spinoza | *Ética* (5 partes) ★, *Tratado Teológico-Político* (Prefácio + 20 cap. + *Adnotationes*) ★ | Latim | Publicada |
| Arthur Schopenhauer | *O Mundo como Vontade e Representação* (Vol. I · 4/6 em cache), *Aforismos para a Sabedoria de Vida* ★ | Alemão | Publicada |
| Michel de Montaigne | *Ensaios* — Livros I ★, II (*Apologia de Raymond Sebond*) ★ e III ★ (1580–1588) | Francês | Publicada |
| René Descartes | *Discurso do Método* (1637) ★, *Meditações Metafísicas* (1641) ★, *As Paixões da Alma* (1649) ★ | Francês | Publicada |
| Thomas Hobbes | *Leviatã* (1651), *Do Cidadão* (1642), *Os Elementos da Lei Natural e Política* (1640) | Inglês | No pipeline |
| John Locke | *Segundo Tratado sobre o Governo Civil* (1689), *Ensaio acerca do Entendimento Humano* (1689), *Carta acerca da Tolerância* (1689) | Inglês | No pipeline |
| David Hume | *Investigação sobre o Entendimento Humano* (1748), *Tratado da Natureza Humana* (1739–1740), *Investigação sobre os Princípios da Moral* (1751), *Diálogos sobre a Religião Natural* (1779) | Inglês | No pipeline |
| Nicolau Maquiavel | *O Príncipe* (1513/1532), *Discursos sobre a Primeira Década de Tito Lívio* (1531), *A Arte da Guerra* (1521) | Italiano | No pipeline |
| Galileu Galilei | *O Mensageiro das Estrelas* (1610), *O Ensaiador* (1623), *Diálogo sobre os Dois Máximos Sistemas do Mundo* (1632), *Duas Novas Ciências* (1638) | Italiano / Latim | No pipeline |
| Sexto Empírico | Hipotiposes Pirrônicas | Grego Antigo | Em curadoria |

*(Obras marcadas com ★ possuem o livro inteiro traduzido lado a lado em PT-BR + idioma original.)*

## Por que Platão e Nietzsche juntos?

Existe um arco intelectual extraordinário entre os dois autores: Platão inaugura a metafísica das Formas eternas, a defesa da razão como guia da alma e o ideal de uma verdade acima das aparências. Mais de dois mil anos depois, **Nietzsche** define sua própria filosofia como um "platonismo invertido" — recolocando o corpo, a arte trágica e a afirmação da vida no centro do pensamento. Ler ambos lado a lado ilumina toda a história da filosofia ocidental.

## Tecnologia e Hospedagem

O Klughub Codex é uma aplicação web estática **zero-build** (HTML5, CSS moderno e ES Modules nativos em JavaScript), hospedada gratuitamente no **GitHub Pages**. Todo o conteúdo é aberto, versionável e editável em Markdown e JSON.

# Klughub Codex

> **Wiki moderna e didática de filosofia em português**, criada como extensão editorial do canal **[Klughub (@klughub)](https://www.youtube.com/@klughub)** no YouTube — filosofia, literatura, economia, humanidades e finanças impulsionadas por IA Generativa.

Hospedada como aplicação estática **zero-build** no **GitHub Pages**, sem necessidade de bundler ou etapas complexas de compilação.

## O que esta Edição IV (Platão, Nietzsche, Bergson & Hermenêutica) inclui

- **Edição I — Platão (4 diálogos · Original em Grego Antigo):**
  - **Apologia de Sócrates** (`17a–42a`, Gutenberg `#1656` + Perseus OCT)
  - **O Banquete** (`172a–223d`, Gutenberg `#1600` + Perseus OCT)
  - **Fedro** (`227a–279c`, Gutenberg `#1636` + Perseus OCT)
  - **A República** (`327a–621d`, Livros I–X, Gutenberg `#1497` + Perseus OCT)
- **Edição II — Friedrich Nietzsche (6 obras · Original em Alemão):**
  - **O Nascimento da Tragédia** (1872, Gutenberg `#7206`)
  - **Humano, Demasiado Humano** (1878, Gutenberg `#7207`)
  - **Assim Falou Zaratustra** (1883–1885, Gutenberg `#7205` — **81 capítulos integrais bilíngues DE + PT-BR**)
  - **Além do Bem e do Mal** (1886, Gutenberg `#7204`)
  - **Genealogia da Moral** (1887, Nietzsche Source `eKGWB/GM`)
  - **Ecce Homo** (1888, Gutenberg `#7202`)
- **Edição III — Henri Bergson (3 obras · Original em Francês):**
  - **Matéria e Memória** (1896, Wikisource FR)
  - **O Riso** (1900, Wikisource FR)
  - **A Evolução Criadora** (1907, Wikisource FR)
- **Edição IV — Hermenêutica: Schleiermacher & Dilthey (6 obras · Original em Alemão):**
  - **Schleiermacher:** *Hermenêutica e Métodos de Tradução* (1813/1838), *Sobre a Religião* (1799, Zeno.org), *Monólogos* (1800, Zeno.org)
  - **Dilthey:** *O Surgimento da Hermenêutica* (1900), *Introdução às Ciências do Espírito* (1883, Zeno.org), *A Construção do Mundo Histórico* (1910, Zeno.org)
- **3 modos de estudo por obra**:
  1. **Estudo & Análise:** artigo didático em Markdown com tipografia editorial (*Source Serif 4*, *Literata*, *Inter* e *Gentium Plus* para grego politônico).
  2. **Leitura Bilíngue (IA + Original):** trechos canônicos lado a lado entre o **idioma original** (**Grego Antigo**, **Alemão** ou **Francês**) e tradução integral por IA em PT-BR, com notas analíticas.
  3. **Texto Integral (Domínio Público):** obras completas (**~880 mil palavras** somadas) com seletor de seções/livros e busca interna (e modo Lado a Lado automático quando há tradução integral em `data/translations/`).
- **14 ilustrações / simuladores interativos em JS/SVG**:
  - Platão: Julgamento de Sócrates & *Elenchus*, Biga Alada & *Phármakon*, Escada de Eros, Alma Tripartite × Pólis, Alegoria da Caverna.
  - Nietzsche: Balança Apolíneo × Dionisíaco, As 3 Fases Filosóficas (1872–1888), As Três Metamorfoses do Espírito, Inversão Genealógica dos Valores.
  - Bergson: Cone da Memória (SAB), Mecânico Enxertado sobre o Vivo (*O Riso*), Duração × Relógio & Árvore do *Élan Vital*.
  - Hermenêutica: Círculo Hermenêutico & Métodos de Tradução (Schleiermacher), *Erklären* × *Verstehen* & Tríade *Erlebnis–Ausdruck–Verstehen* (Dilthey).
- **Glossário filosófico interativo** com **60 conceitos** (Grego Antigo, Alemão, Francês e Latim) com busca sem acentos, modais inline e referências clicáveis (`[[termo]]`) dentro dos artigos, das notas bilíngues e dos quizzes.
- **Instalar o app (PWA):** botão **Instalar o app** no final do menu à esquerda (dispara `beforeinstallprompt` em navegadores compatíveis ou exibe instruções passo a passo para Safari/iOS, Android e Desktop).
- **Recursos de estudo e leitura**:
  - **100% integral na Leitura Bilíngue:** todas as 77 passagens bilíngues de Platão e Nietzsche possuem tradução integral sem cortes e quebras de parágrafo espelhadas entre original e PT-BR.
  - **Deep-links por passagem:** links diretos `#/obra/<slug>/leitura/<sectionId>` com botão **Copiar link** (ideal para descrições de vídeos no `@klughub`).
  - **Caderno de Passagens Salvas (`#/salvos`):** salve trechos favoritos no navegador (`localStorage`) e exporte tudo em Markdown (`.md` ou área de transferência).
  - **Mini-revisão didática por obra:** quiz interativo ao final de cada aba *Estudo & Análise* (`data/quizzes.json`) com feedback imediato ligado ao glossário.
  - **Bloco "Assista no @klughub":** suporte ao campo opcional `youtubeVideos: [{ title, url }]` em `data/catalog.json` (com busca automática no canal oficial quando vazio).
  - **Modo Foco (Zen Reading) e atalhos:** `F` alterna leitura sem distrações, `Esc` sai do Modo Foco, `J` / `K` avançam ou voltam passagens no leitor, e `Ctrl+K` / `/` abrem a busca global (incluindo busca sob demanda nos textos PT-BR da Leitura Bilíngue).
  - **Cartão social (`og:image` + `twitter:card`) & PWA offline leve:** `assets/og-image.png`, `manifest.webmanifest` e `sw.js` (network-first com fallback offline).
- **3 temas de leitura** (Pergaminho Claro, Sépia Clássico e Códice Noturno), seletor tipográfico (**Editorial / Livro / Sans**), anti-halation no modo escuro e botão **Copiar citação**.

## Estrutura do Projeto

```text
klughub-codex/
├── index.html                   # Shell semântico + favicon SVG + Google Fonts
├── .nojekyll                    # Desativa Jekyll no GitHub Pages
├── .gitignore                   # Ignora caches Python, .cache e _site
├── .github/workflows/pages.yml  # Deploy limpo (_site/) no GitHub Pages
├── styles/                      # Design system (tokens, base, layout, components)
├── js/                          # Engine ES Modules (router, markdown, reader, search, glossary)
│   └── visuals/                 # 9 ilustrações/simuladores interativos em SVG/JS
├── content/                     # 13 artigos editoriais em Markdown (sobre, 2 filósofos, 10 obras)
├── data/
│   ├── catalog.json             # Metadados do site, filósofos, 10 obras e passagens canônicas
│   ├── glossary.json            # 40 termos em Grego Antigo, Alemão e Latim
│   ├── articles.json            # Bundle de fallback dos 13 artigos Markdown
│   ├── bilingual/               # 10 edições bilíngues comentadas (Original + PT-BR IA)
│   └── sources/                 # 10 textos integrais em domínio público
└── scripts/
    ├── fetch_sources.py         # Baixa os 4 diálogos de Platão (Gutenberg EN)
    ├── fetch_nietzsche.py       # Baixa as 6 obras de Nietzsche (Gutenberg DE + eKGWB/GM)
    ├── build_bilingual.py       # Constrói bilíngues de Platão (Grego Antigo Perseus OCT)
    ├── build_bilingual_nietzsche.py # Constrói bilíngues de Nietzsche (Alemão Original)
    ├── build_articles_bundle.py # Atualiza data/articles.json após editar content/**/*.md
    └── translate_gemini.py      # Pipeline opcional de tradução integral via Gemini (EN/DE → PT-BR)
```

## Backlog · Próximas Edições

- **Edição V (Sugestões):** Aristóteles, Descartes, Schopenhauer ou Sexto Empírico.

## Como rodar localmente

```bash
python3 -m http.server 8000
```

Depois acesse `http://localhost:8000`.

## Scripts úteis

```bash
# Atualizar bundle de artigos após editar content/**/*.md
python3 -B scripts/build_articles_bundle.py

# Traduzir uma obra inteira para PT-BR com Gemini (opcional; suporta EN e DE)
pip install google-genai
export GEMINI_API_KEY="sua-chave"
python3 -B scripts/translate_gemini.py genealogia-da-moral
```

## Licença e Fontes

- Código e artigos editoriais do **Klughub Codex**: **MIT License** (ver [LICENSE](./LICENSE)).
- **Platão — Grego Antigo:** John Burnet (*Platonis Opera*, Oxford Classical Texts) via [Perseus Digital Library](https://www.perseus.tufts.edu/) (CC BY-SA 4.0) e [`classicaholic/Plato`](https://github.com/classicaholic/Plato).
- **Platão — Inglês (Texto Integral):** Benjamin Jowett via [Project Gutenberg](https://www.gutenberg.org/) (`#1656`, `#1600`, `#1636`, `#1497`).
- **Nietzsche — Alemão:** [Project Gutenberg](https://www.gutenberg.org/) (`#7202`, `#7204`, `#7205`, `#7206`, `#7207`) e [Nietzsche Source (eKGWB/GM)](https://www.nietzschesource.org/eKGWB/GM).

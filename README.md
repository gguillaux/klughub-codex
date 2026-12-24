# Klughub Codex

> **Wiki moderna e didática de filosofia em português**, criada como extensão editorial do canal **[Klughub (@klughub)](https://www.youtube.com/@klughub)** no YouTube — filosofia, literatura, economia, humanidades e finanças impulsionadas por IA Generativa.

Hospedada como aplicação estática **zero-build** no **GitHub Pages**, sem necessidade de bundler ou etapas complexas de compilação.

## O que esta Edição I (Platão) inclui

- **4 diálogos essenciais de Platão**:
  - **Apologia de Sócrates** (`17a–42a`, Gutenberg `#1656`)
  - **O Banquete** (`172a–223d`, Gutenberg `#1600`)
  - **Fedro** (`227a–279c`, Gutenberg `#1636`)
  - **A República** (`327a–621d`, Livros I–X, Gutenberg `#1497`)
- **3 modos de estudo por obra**:
  1. **Estudo & Análise:** artigo didático em Markdown com contexto histórico, tabelas, callouts e links para o glossário.
  2. **Leitura Bilíngue (IA + Original):** trechos canônicos lado a lado (Português traduzido por IA + Inglês em domínio público de Benjamin Jowett), com paginação Stephanus e notas analíticas.
  3. **Texto Integral (Domínio Público):** obra completa (~175 mil palavras no total) com seletor de seções/livros, busca interna e links para o original em grego no GitHub (`classicaholic/Plato` e `jtauber/plato-texts`).
- **5 ilustrações / simuladores interativos em JS/SVG**:
  - Julgamento de Sócrates & Simulador do *Elenchus*
  - A Biga Alada & o *Phármakon* (Oralidade × Escrita × IA)
  - Escada de Eros (Diotima) & Comparador dos 7 Oradores
  - Alma Tripartite × Pólis & Ciclo dos 5 Regimes
  - Alegoria da Caverna & Linha Dividida
- **Glossário filosófico interativo** com 25 conceitos gregos transliterados (modais inline + página dedicada).
- **3 temas de leitura** (Pergaminho Claro, Sépia Clássico e Códice Noturno) + busca global (`Ctrl+K` ou `/`).
- **Roadmap pronto para Friedrich Nietzsche** (conectado aos vídeos do canal `@klughub` sobre *Assim Falou Zaratustra* e *O Nascimento da Tragédia*).

## Estrutura do Projeto

```text
klughub-codex/
├── index.html                  # Shell semântico da wiki
├── .nojekyll                   # Desativa Jekyll no GitHub Pages
├── .github/workflows/pages.yml # Deploy automático no GitHub Pages
├── styles/                     # Design system (tokens, base, layout, components)
├── js/                         # Engine ES Modules (router, markdown, reader, search, glossary)
│   └── visuals/                # 5 ilustrações/simuladores interativos em SVG/JS
├── content/                    # Artigos editoriais em Markdown (sobre, filósofos, obras)
├── data/
│   ├── catalog.json            # Metadados do site, filósofos e obras
│   ├── glossary.json           # 25 termos gregos com definições
│   ├── bilingual/              # Edições bilíngues comentadas (PT-BR IA + EN domínio público)
│   └── sources/                # Textos integrais estruturados do Project Gutenberg
└── scripts/
    ├── fetch_sources.py        # Baixa e estrutura obras do Project Gutenberg (stdlib Python)
    ├── build_bilingual.py      # Reconstrói os arquivos bilíngues a partir de data/sources/
    └── translate_gemini.py     # Pipeline opcional para traduzir obras inteiras via Gemini
```

## Como rodar localmente

Por usar `fetch()` e ES Modules, abra a pasta via servidor HTTP local:

```bash
python3 -m http.server 8000
```

Depois acesse `http://localhost:8000`.

## Como publicar no GitHub Pages

1. Faça commit e `git push origin main` das alterações.
2. No GitHub, acesse **Settings → Pages**.
3. Em **Source**, selecione **GitHub Actions** (o workflow `.github/workflows/pages.yml` publicará automaticamente o site).
4. A wiki ficará disponível em `https://gguillaux.github.io/klughub-codex/`.

## Atualizando fontes e gerando traduções integrais por IA

### Re-baixar textos do Project Gutenberg
```bash
python3 scripts/fetch_sources.py
# ou apenas uma obra:
python3 scripts/fetch_sources.py --only apologia-de-socrates
```

### Traduzir uma obra inteira para PT-BR com Gemini (opcional)
```bash
pip install google-genai
export GEMINI_API_KEY="sua-chave"
python3 scripts/translate_gemini.py apologia-de-socrates
```

O script salva em `data/translations/<slug>.json`. Assim que esse arquivo existir, a aba **Texto Integral** passa a exibir automaticamente o seletor `EN (Original) / PT-BR (IA)`.

## Como adicionar Friedrich Nietzsche (Edição II)

Os IDs do Project Gutenberg já estão mapeados em `scripts/fetch_sources.py` (`FUTURE_NIETZSCHE_WORKS`):
- *Assim Falou Zaratustra* (`#1998`)
- *O Nascimento da Tragédia* (`#51356`)
- *Além do Bem e do Mal* (`#4363`)

Para ativar:
1. Mova as obras desejadas para `WORKS` em `scripts/fetch_sources.py` ajustando `startMarker`/`hasBooks` e execute o script.
2. Crie `content/obras/<slug>.md` e `data/bilingual/<slug>.json`.
3. Registre as obras em `data/catalog.json` e mude o status de `nietzsche` de `"coming_soon"` para `"active"`.

## Licença e Fontes

- Código e artigos editoriais do **Klughub Codex**: **MIT License** (ver [LICENSE](./LICENSE)).
- Textos integrais em inglês de Platão: **Domínio Público** via [Project Gutenberg](https://www.gutenberg.org/) (traduções de Benjamin Jowett).
- Referências em grego antigo: [`classicaholic/Plato`](https://github.com/classicaholic/Plato) (Perseus Digital Library) e [`jtauber/plato-texts`](https://github.com/jtauber/plato-texts).

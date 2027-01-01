# Klughub Codex — Wiki de Filosofia

Wiki estática moderna, leve e didática em português dedicada ao estudo dos clássicos da filosofia em **domínio público** — integrada ao canal **[Klughub (@klughub)](https://www.youtube.com/@klughub)** no YouTube.

**Site publicado:** https://gguillaux.github.io/klughub-codex/

## Acervo Atual (`v71`)

- **38 filósofos** com retratos exclusivos em estética Art Nouveau (`38/38` em `assets/portraits/*.webp`) e filtro dinâmico por **Autor**, **Origem** e **Período Histórico**.
- **107 obras canônicas** (**`103/103`** obras de texto integral em **PT-BR + Idioma Original** sincronizadas parágrafo a parágrafo, mais `4` edições em excertos selecionados):
  - **Filosofia Antiga:** Platão (15 diálogos em grego politônico com Stephanus inline), Aristóteles (4), Epicuro (2), Epicteto, Marco Aurélio, Sêneca (2), Lucrécio, Cícero (3) e Sexto Empírico.
  - **Filosofia Medieval:** Santo Agostinho e Tomás de Aquino.
  - **Renascimento:** Nicolau Maquiavel (3), Michel de Montaigne (3) e Galileu Galilei (4).
  - **Filosofia Moderna:** Francis Bacon (2), René Descartes (3), Thomas Hobbes (2), Baruch Spinoza (2), Blaise Pascal, John Locke (3), Gottfried Wilhelm Leibniz (2), David Hume (3), Jean-Jacques Rousseau (2), Adam Smith (2) e Immanuel Kant (5).
  - **Filosofia Contemporânea:** G. W. F. Hegel (3), Arthur Schopenhauer (2), Søren Kierkegaard (2), Karl Marx (3), Friedrich Nietzsche (7), Wilhelm Dilthey (2), Friedrich Schleiermacher (2), Henri Bergson (3), John Stuart Mill (2), Henri Poincaré (3), Max Weber (3), Edmund Husserl e Ludwig Wittgenstein.
- **7 idiomas originais:** Grego Antigo, Latim, Alemão, Francês, Inglês, Italiano e Dinamarquês.
- **54 diagramas SVG interativos** no Laboratório Visual (`js/visuals/`), com carregamento sob demanda.
- **464 passagens bilíngues comentadas** (`data/bilingual/`) com notas analíticas e links inline.
- **233 conceitos no glossário interativo** (`data/glossary.json`) com busca sem acentos e modais inline (`[[termo]]`).
- **322 questões de quiz** (`data/quizzes.json`) em múltipla escolha.
- **13 trilhas guiadas de estudo** (`data/trails.json`) cobrindo **38/38 filósofos**.

## Principais Recursos

- **Três modos de leitura:** *Estudo & Análise*, *Passagens Bilíngues (IA + Original)* e *Texto Integral (Bilíngue)* com paginação incremental para livros longos.
- **Motor editorial de exportação para PDF** (`js/pdf-export.js`): modal com escopo (capítulo/passagem ou obra inteira sem truncar), layout (lado a lado, só PT-BR ou só original), orientação A4, fonte, folha de rosto/sumário, notas analíticas expandidas e preservação dos grifos coloridos — além de PDF limpo na aba *Estudo & Análise*.
- **Grifos locais coloridos** (`âmbar`, `sálvia`, `índigo`) com nota opcional e backup `.json` em `#/salvos`.
- **Compartilhamento de trechos** com deep link direto (`?p=` / `?q=`), destaque automático e atalhos para WhatsApp e redes sociais.
- **Progresso de leitura por capítulo**, favoritos, curtidas locais/globais, estatísticas (`#/estatisticas`), busca global (`Ctrl+K`), modo foco e **PWA instalável** com cache offline.

## Arquitetura (Zero-Build)

```text
klughub-codex/
├── index.html                 # Shell SPA, metadados SEO, modais nativos (<dialog>) e cache-busting sincronizado
├── sw.js                      # Service Worker offline (cache LRU para livros grandes)
├── styles/                    # tokens.css, base.css (incl. @media print), layout.css e components.css
├── js/                        # Módulos ES nativos (app, router, pdf-export, readers, highlights, share, visuals/)
├── content/                   # Artigos editoriais em Markdown (filosofos/ e obras/)
├── data/                      # catalog.json, glossary.json, quizzes.json, trails.json, sources/, translations/, bilingual/
├── assets/portraits/          # 38 retratos Art Nouveau WebP (480×640)
└── scripts/                   # Extratores, pipeline Gemini, auditoria (8/8), SEO e smoke test em Headless Chrome
```

## Backlog · Próximos Autores

- **Obras integrais:** **103/103** obras de texto integral em PT-BR + original (`107` obras no total, `4` `isExcerptOnly`).
- **Platão v2 (reconstrução + retradução editorial via `scripts/upgrade_plato_existing.py`):**
  - **Concluídos (4/10 + 5/5 Prioridade 1):** `eutifron`, `criton`, `menon`, `fedon`, `gorgias`, `critias`, `apologia-de-socrates`, `parmenides`, `o-banquete`.
  - **Em checkpoint seguro:** `fedro` (`3/5` seções em `.cache/plato-v2/fedro-partial.json`).
  - **Pendentes (5/10):** `protagoras`, `cratilo`, `teeteto`, `timeu`, `a-republica`.

## Como rodar localmente

```bash
python3 -m http.server 8000
```

Depois acesse `http://localhost:8000`.

## Scripts úteis

```bash
# Atualizar bundles após editar content/**/*.md ou data/bilingual/*.json
python3 -B scripts/build_articles_bundle.py
python3 -B scripts/build_bilingual_index.py
python3 -B scripts/build_seo.py

# Auditoria de integridade (8/8 checks) e smoke test de UI em Headless Chrome
python3 -B scripts/audit_codex.py
node scripts/smoke_test.mjs

# Dividir parágrafos gigantes em pares (source, translation) mantendo 1:1
python3 -B scripts/split_giant_paragraphs.py

# Traduzir uma obra inteira para PT-BR com Gemini (suporta GRC/LA/DE/FR/EN/IT/DA)
export GEMINI_API_KEY="sua-chave"
python3 -B scripts/translate_gemini.py <slug>
```

## Licença e Fontes

- Código e artigos editoriais do **Klughub Codex**: **MIT License** (ver [LICENSE](./LICENSE)).
- **Platão, Aristóteles, Epicteto, Epicuro — Grego Antigo:** [Perseus Digital Library](https://www.perseus.tufts.edu/) (CC BY-SA 4.0) e [`classicaholic/Plato`](https://github.com/classicaholic/Plato).
- **Sexto Empírico — Grego Antigo:** [OpenGreekAndLatin / First1KGreek](https://github.com/OpenGreekAndLatin/First1KGreek) (`tlg0544.tlg001`).
- **Nietzsche, Kant, Hegel, Schopenhauer, Schleiermacher, Dilthey, Weber, Marx, Wittgenstein — Alemão:** Project Gutenberg, Zeno.org, Projekt Gutenberg-DE e edição paralela de Kevin C. Klement (*Tractatus*).
- **Montaigne, Descartes, Pascal, Rousseau, Bergson, Poincaré — Francês:** Wikisource FR, Project Gutenberg e Zeno.org.
- **Hobbes, Locke, Hume, Smith, Mill, Bacon — Inglês:** Project Gutenberg.
- **Spinoza, Cícero, Lucrécio, Sêneca, Agostinho, Tomás de Aquino — Latim:** Wikisource LA / Perseus.
- **Maquiavel, Galileu — Italiano:** Wikisource IT.
- **Kierkegaard — Dinamarquês:** Projeto Runeberg / domínio público.

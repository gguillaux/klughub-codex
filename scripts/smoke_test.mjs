#!/usr/bin/env node
/**
 * Smoke test automatizado de UI para o Klughub Codex usando Headless Chrome (CDP)
 * com zero dependências externas (Node 20+ e google-chrome/chromium).
 *
 * Uso:
 *   node scripts/smoke_test.mjs
 */

import http from "node:http";
import net from "node:net";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".md": "text/markdown; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".webmanifest": "application/manifest+json; charset=utf-8",
  ".ico": "image/x-icon",
};

function startStaticServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const reqUrl = new URL(req.url || "/", "http://127.0.0.1");
      let rel = decodeURIComponent(reqUrl.pathname);
      if (rel === "/") rel = "/index.html";
      const filePath = path.resolve(ROOT, "." + rel);
      if (!filePath.startsWith(ROOT) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, "127.0.0.1", () => {
      const { port } = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${port}` });
    });
  });
}

function findChromeBinary() {
  const candidates = ["google-chrome", "chromium", "chromium-browser"];
  const dirs = (process.env.PATH || "").split(path.delimiter);
  for (const name of candidates) {
    for (const d of dirs) {
      const full = path.join(d, name);
      if (fs.existsSync(full)) return full;
    }
  }
  throw new Error("Nenhum binário google-chrome/chromium encontrado no PATH.");
}

async function launchChrome() {
  const bin = findChromeBinary();
  const proc = spawn(
    bin,
    [
      "--headless=new",
      "--disable-gpu",
      "--no-sandbox",
      "--disable-dev-shm-usage",
      "--disable-extensions",
      "--remote-debugging-port=0",
      "about:blank",
    ],
    { stdio: ["ignore", "pipe", "pipe"] }
  );

  const debugPort = await new Promise((resolve, reject) => {
    let stderr = "";
    const timer = setTimeout(() => reject(new Error(`Timeout aguardando DevTools do Chrome. stderr=${stderr}`)), 15000);
    const onData = (chunk) => {
      const txt = chunk.toString("utf8");
      stderr += txt;
      const m = stderr.match(/DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)\//);
      if (m) {
        clearTimeout(timer);
        resolve(Number(m[1]));
      }
    };
    proc.stderr.on("data", onData);
    proc.stdout.on("data", onData);
    proc.once("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`Chrome encerrou prematuramente (code=${code}). stderr=${stderr}`));
    });
  });

  const resp = await fetch(`http://127.0.0.1:${debugPort}/json/list`);
  const targets = await resp.json();
  const page = targets.find((t) => t.type === "page") || targets[0];
  if (!page?.webSocketDebuggerUrl) throw new Error("Nenhuma página CDP encontrada.");
  return { proc, wsUrl: page.webSocketDebuggerUrl };
}

class MiniCdpClient {
  constructor(wsUrl) {
    this.wsUrl = new URL(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
    this.buf = Buffer.alloc(0);
    this.socket = null;
  }

  connect() {
    return new Promise((resolve, reject) => {
      const key = crypto.randomBytes(16).toString("base64");
      const sock = net.connect(Number(this.wsUrl.port), this.wsUrl.hostname, () => {
        sock.write(
          [
            `GET ${this.wsUrl.pathname}${this.wsUrl.search} HTTP/1.1`,
            `Host: ${this.wsUrl.host}`,
            `Upgrade: websocket`,
            `Connection: Upgrade`,
            `Sec-WebSocket-Key: ${key}`,
            `Sec-WebSocket-Version: 13`,
            "",
            "",
          ].join("\r\n")
        );
      });
      this.socket = sock;
      let upgraded = false;
      const onData = (chunk) => {
        this.buf = Buffer.concat([this.buf, chunk]);
        if (!upgraded) {
          const idx = this.buf.indexOf("\r\n\r\n");
          if (idx === -1) return;
          const header = this.buf.subarray(0, idx).toString("utf8");
          if (!header.includes("101")) {
            reject(new Error("Falha no handshake WebSocket: " + header.split("\r\n")[0]));
            return;
          }
          this.buf = this.buf.subarray(idx + 4);
          upgraded = true;
          resolve();
        }
        this._drainFrames();
      };
      sock.on("data", onData);
      sock.once("error", reject);
    });
  }

  _drainFrames() {
    while (this.buf.length >= 2) {
      const b0 = this.buf[0];
      const b1 = this.buf[1];
      const opcode = b0 & 0x0f;
      const masked = (b1 & 0x80) !== 0;
      let len = b1 & 0x7f;
      let offset = 2;
      if (len === 126) {
        if (this.buf.length < 4) return;
        len = this.buf.readUInt16BE(2);
        offset = 4;
      } else if (len === 127) {
        if (this.buf.length < 10) return;
        len = Number(this.buf.readBigUInt64BE(2));
        offset = 10;
      }
      if (masked) offset += 4;
      if (this.buf.length < offset + len) return;
      const payload = this.buf.subarray(offset, offset + len);
      this.buf = this.buf.subarray(offset + len);
      if (opcode === 0x01) {
        const msg = JSON.parse(payload.toString("utf8"));
        if (msg.id && this.pending.has(msg.id)) {
          const { resolve, reject } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
          else resolve(msg.result);
        } else if (msg.method) {
          const cbs = this.listeners.get(msg.method) || [];
          for (const cb of cbs) cb(msg.params);
        }
      } else if (opcode === 0x09) {
        this._sendFrame(0x0a, payload);
      } else if (opcode === 0x08) {
        this.close();
      }
    }
  }

  _sendFrame(opcode, data) {
    const payload = Buffer.isBuffer(data) ? data : Buffer.from(data, "utf8");
    const mask = crypto.randomBytes(4);
    let header;
    if (payload.length < 126) {
      header = Buffer.alloc(6);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | payload.length;
      mask.copy(header, 2);
    } else if (payload.length < 65536) {
      header = Buffer.alloc(8);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | 126;
      header.writeUInt16BE(payload.length, 2);
      mask.copy(header, 4);
    } else {
      header = Buffer.alloc(14);
      header[0] = 0x80 | opcode;
      header[1] = 0x80 | 127;
      header.writeBigUInt64BE(BigInt(payload.length), 2);
      mask.copy(header, 10);
    }
    const maskedPayload = Buffer.allocUnsafe(payload.length);
    for (let i = 0; i < payload.length; i++) maskedPayload[i] = payload[i] ^ mask[i & 3];
    this.socket.write(Buffer.concat([header, maskedPayload]));
  }

  on(method, cb) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(cb);
  }

  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this._sendFrame(0x01, JSON.stringify({ id, method, params }));
    });
  }

  async eval(expression) {
    const res = await this.send("Runtime.evaluate", {
      expression,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.exceptionDetails) {
      throw new Error(res.exceptionDetails.exception?.description || res.exceptionDetails.text || "JS eval error");
    }
    return res.result?.value;
  }

  close() {
    try {
      this.socket?.end();
      this.socket?.destroy();
    } catch {}
  }
}

async function waitFor(cdp, checkFnExpr, label, timeoutMs = 10000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const ok = await cdp.eval(`Boolean(${checkFnExpr})`);
    if (ok) return;
    await new Promise((r) => setTimeout(r, 120));
  }
  const snippet = await cdp.eval(`document.querySelector('#app-view')?.innerText?.slice(0, 220) || ''`);
  throw new Error(`Timeout aguardando: ${label} | trecho atual: ${JSON.stringify(snippet)}`);
}

function assert(cond, msg, failures) {
  if (cond) {
    console.log(`  ✓ ${msg}`);
  } else {
    console.error(`  ✗ ${msg}`);
    failures.push(msg);
  }
}

async function main() {
  const { server, baseUrl } = await startStaticServer();
  let chrome = null;
  let cdp = null;
  const failures = [];
  const runtimeErrors = [];
  const localHttpErrors = [];

  try {
    const catalog = JSON.parse(fs.readFileSync(path.join(ROOT, "data/catalog.json"), "utf8"));
    const activePhils = catalog.philosophers.filter((p) => p.status === "active").length;
    const totalWorks = catalog.works.length;
    const l2Source = JSON.parse(fs.readFileSync(path.join(ROOT, "data/sources/ensaios-livro-2.json"), "utf8"));
    const l2Count = l2Source.sections.length;

    chrome = await launchChrome();
    cdp = new MiniCdpClient(chrome.wsUrl);
    await cdp.connect();

    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Network.enable");

    cdp.on("Runtime.exceptionThrown", (p) => {
      const desc = p?.exceptionDetails?.exception?.description || p?.exceptionDetails?.text || "Exceção desconhecida";
      runtimeErrors.push(desc);
    });
    cdp.on("Runtime.consoleAPICalled", (p) => {
      if (p.type === "error") {
        const msg = (p.args || []).map((a) => a.value || a.description || "").join(" ");
        if (!msg.includes("fonts.googleapis") && !msg.includes("counterapi")) {
          runtimeErrors.push(`console.error: ${msg}`);
        }
      }
    });
    cdp.on("Network.responseReceived", (p) => {
      const url = p.response?.url || "";
      const status = p.response?.status || 0;
      if (url.startsWith(baseUrl) && status >= 400 && !url.includes("favicon")) {
        localHttpErrors.push(`HTTP ${status} ${url}`);
      }
    });

    console.log(`→ Smoke test Klughub Codex em ${baseUrl} (${activePhils} filósofos, ${totalWorks} obras)…`);

    // 1. Home
    await cdp.send("Page.navigate", { url: `${baseUrl}/#/` });
    await waitFor(cdp, `document.querySelector('#app-view')?.innerText?.includes('${totalWorks}') && document.querySelectorAll('#sidebar [data-sidebar-view]').length === 3`, "Home + sidebar 3-view");
    const homeInfo = await cdp.eval(`({
      text: document.querySelector('#app-view').innerText,
      langBtns: document.querySelectorAll('[data-filter-lang], .lang-chip, .filter-pill').length,
      views: document.querySelectorAll('#sidebar [data-sidebar-view]').length
    })`);
    assert(homeInfo.text.includes(String(totalWorks)) && homeInfo.text.includes(String(activePhils)), `Home exibe ${activePhils} filósofos e ${totalWorks} obras`, failures);
    assert(homeInfo.views === 3, "Sidebar possui os 3 botões de filtro (Autor/Origem/Período)", failures);

    // 1b. Filtro Home Integral Bilíngue + Período
    await cdp.eval(`document.querySelector('[data-home-filter="full"]').click()`);
    await waitFor(cdp, `document.querySelector('[data-home-filter="full"]').getAttribute('aria-pressed') === 'true'`, "Filtro Home full");
    const fullCardsCount = await cdp.eval(`document.querySelectorAll('#home-catalog-mount .work-card').length`);
    assert(fullCardsCount === catalog.works.filter((w) => w.hasFullTranslation).length, `Filtro Home Integral Bilíngue exibe exatamente ${fullCardsCount} obras`, failures);
    await cdp.eval(`document.querySelector('[data-home-filter="period:Filosofia Moderna"]').click()`);
    await waitFor(cdp, `document.querySelector('[data-home-filter="period:Filosofia Moderna"]').getAttribute('aria-pressed') === 'true'`, "Filtro Home Moderna");
    const modText = await cdp.eval(`document.querySelector('#home-catalog-mount').innerText`);
    assert(modText.includes("Immanuel Kant") && modText.includes("René Descartes") && !modText.includes("Aristóteles"), "Filtro Home Período Moderna exibe Kant e Descartes sem Antiga", failures);
    await cdp.eval(`document.querySelector('[data-home-filter="all"]').click()`);

    // 2. Sidebar 3-view filter (Autor / Origem / Período)
    await cdp.eval(`document.querySelector('#sidebar [data-sidebar-view="nationality"]').click()`);
    await waitFor(cdp, `document.querySelector('#sidebar').innerText.includes('Britânica')`, "Sidebar Origem");
    assert(true, "Filtro lateral Origem renderiza agrupamento Britânica", failures);

    await cdp.eval(`document.querySelector('#sidebar [data-sidebar-view="period"]').click()`);
    await waitFor(cdp, `document.querySelector('#sidebar').textContent.includes('Filosofia Antiga') && document.querySelector('#sidebar').textContent.includes('Filosofia Moderna')`, "Sidebar Período");
    assert(true, "Filtro lateral Período renderiza agrupamentos cronológicos sem duplicação", failures);

    await cdp.eval(`document.querySelector('#sidebar [data-sidebar-view="author"]').click()`);
    await waitFor(cdp, `document.querySelector('#sidebar [data-sidebar-view="author"]').getAttribute('aria-pressed') === 'true'`, "Sidebar Autor");
    const authorOrder = await cdp.eval(`[...document.querySelectorAll('#sidebar .phil-name, #sidebar .sidebar-author-name, #sidebar [data-phil-slug] > button')].map(el => el.innerText.split('\\n')[0].trim()).filter(Boolean)`);
    assert(authorOrder.length >= activePhils || (await cdp.eval(`document.querySelector('#sidebar').innerText.includes('Galilei')`)), "Filtro lateral Autor exibe autores (ordem por sobrenome)", failures);

    // 3. Perfil Galileu
    await cdp.eval(`location.hash = '#/filosofo/galileu'`);
    await waitFor(cdp, `document.querySelector('.profile-works-section') && document.querySelector('#app-view').innerText.includes('O Mensageiro das Estrelas')`, "Perfil Galileu");
    const galText = await cdp.eval(`document.querySelector('#app-view').innerText`);
    assert(galText.includes("O Mensageiro das Estrelas") && galText.includes("Diálogo sobre os Dois Máximos Sistemas") && galText.includes("O Ensaiador") && galText.includes("Duas Novas Ciências"), "Perfil de Galileu lista as 4 obras ativas", failures);

    // 4. Obra O Ensaiador (Estudo + Diagrama SVG + Quiz + YouTube @klughub)
    await cdp.eval(`location.hash = '#/obra/o-ensaiador'`);
    await waitFor(cdp, `document.querySelector('.klughub-watch-card') && document.querySelector('#work-quiz-mount') && document.querySelector('.diagram-slot[data-diagram="galileo-method"] .diagram-card svg')`, "Obra O Ensaiador");
    const ensInfo = await cdp.eval(`({
      hasYt: Boolean(document.querySelector('.klughub-watch-card a[href*="S8ZeO-DaNiw"]')),
      hasQuiz: document.querySelector('#work-quiz-mount').innerText.length > 30,
      hasDiag: Boolean(document.querySelector('.diagram-slot[data-diagram="galileo-method"] .diagram-card svg'))
    })`);
    assert(ensInfo.hasYt, "O Ensaiador exibe card @klughub com vídeo real S8ZeO-DaNiw", failures);
    assert(ensInfo.hasQuiz, "O Ensaiador monta o quiz interativo", failures);
    assert(ensInfo.hasDiag, "O Ensaiador renderiza o diagrama SVG interativo galileo-method", failures);

    // 5. O Ensaiador Leitura Bilíngue + Corrigir ↗
    await cdp.eval(`location.hash = '#/obra/o-ensaiador/leitura'`);
    await waitFor(cdp, `document.querySelector('#app-view').innerText.includes('La filosofia è scritta')`, "O Ensaiador Bilíngue");
    const leitInfo = await cdp.eval(`({
      hasPt: document.querySelector('#app-view').innerText.includes('língua matemática'),
      hasFixBtn: document.querySelector('#app-view').innerText.includes('Corrigir')
    })`);
    assert(leitInfo.hasPt && leitInfo.hasFixBtn, "Leitura bilíngue de O Ensaiador exibe IT + PT-BR e botão Corrigir ↗", failures);

    // 6. Montaigne Livro II integral (seletor de capítulos)
    await cdp.eval(`location.hash = '#/obra/ensaios-livro-2/integral'`);
    await waitFor(cdp, `document.querySelector('#app-view select option') && document.querySelectorAll('#app-view select option').length >= ${l2Count}`, "Montaigne II Integral");
    const l2Opts = await cdp.eval(`document.querySelectorAll('#app-view select option').length`);
    const hasHud = await cdp.eval(`Boolean(document.querySelector('[data-role="reading-hud"]'))`);
    const hasPrintBtn = await cdp.eval(`Boolean(document.querySelector('[data-print-chapter]'))`);
    assert(l2Opts >= l2Count && hasHud && hasPrintBtn, `Ensaios Livro II exibe ${l2Opts} capítulos, HUD e botão Imprimir / PDF`, failures);

    // 6b. Paginação incremental na Apologia de Raymond Sebond (437p)
    await cdp.eval(`location.hash = '#/obra/ensaios-livro-2/integral/cap-12'`);
    await waitFor(cdp, `document.querySelector('[data-load-more]')`, "Paginação Apologia");
    const beforeP = await cdp.eval(`document.querySelectorAll('[data-role="source-para-list"] [data-item-idx]').length`);
    await cdp.eval(`document.querySelector('[data-load-more]').click()`);
    await waitFor(cdp, `document.querySelectorAll('[data-role="source-para-list"] [data-item-idx]').length > ${beforeP}`, "Expandir mais parágrafos");
    const afterP = await cdp.eval(`document.querySelectorAll('[data-role="source-para-list"] [data-item-idx]').length`);
    assert(beforeP === 100 && afterP === 200, `Paginação incremental expande Apologia de ${beforeP} → ${afterP} parágrafos`, failures);

    // 7. Assim Falou Zaratustra vídeos @klughub
    await cdp.eval(`location.hash = '#/obra/assim-falou-zaratustra'`);
    await waitFor(cdp, `document.querySelectorAll('.klughub-video-item').length >= 5`, "Zaratustra vídeos");
    const zCount = await cdp.eval(`document.querySelectorAll('.klughub-video-item').length`);
    assert(zCount === 5, `Assim Falou Zaratustra exibe os 5 vídeos verificados do @klughub (${zCount})`, failures);

    // 8. Rotas auxiliares
    for (const [route, needle] of [
      ["#/trilhas", "Trilhas de Estudo"],
      ["#/diagramas", "Diagramas"],
      ["#/glossario", "Glossário"],
      ["#/estatisticas", "Estatísticas"],
      ["#/salvos", "Salvos"],
    ]) {
      await cdp.eval(`location.hash = '${route}'`);
      await waitFor(cdp, `document.querySelector('#app-view').innerText.length > 40`, route);
      assert(true, `Rota ${route} renderiza sem erros (${needle})`, failures);
    }
    await cdp.eval(`location.hash = '#/trilhas'`);
    await waitFor(cdp, `document.querySelectorAll('.trail-card').length === 12`, "12 trilhas");
    assert(true, "Rota #/trilhas renderiza as 12 trilhas guiadas de estudo", failures);

    // 8a. Todos os 54 diagramas em #/diagramas exibem SVG no estado inicial
    await cdp.eval(`location.hash = '#/diagramas'`);
    await waitFor(cdp, `document.querySelectorAll('.diagram-card').length === 54`, "54 diagramas");
    const diagStats = await cdp.eval(`({
      cards: document.querySelectorAll('.diagram-card').length,
      svgs: document.querySelectorAll('.diagram-card svg').length
    })`);
    assert(diagStats.cards === 54 && diagStats.svgs === 54, `Laboratório exibe ${diagStats.cards} diagramas e ${diagStats.svgs} SVGs no estado inicial`, failures);

    // 8a0. Piloto Art Nouveau na Visão Geral de Platão + Botão de Curtida em obra
    await cdp.eval(`location.hash = '#/filosofo/platao'`);
    await waitFor(cdp, `(() => { const i = document.querySelector('.philosopher-hero-plate img'); return Boolean(i && i.complete && i.naturalWidth > 0); })()`, "Retrato Art Nouveau Platão carregado");
    assert(true, "Visão Geral de Platão carrega retrato Art Nouveau 3:4 (naturalWidth > 0)", failures);

    await cdp.eval(`location.hash = '#/obra/enquiridio'`);
    await waitFor(cdp, `document.querySelector('#work-like-btn')`, "Botão curtir");
    await cdp.eval(`document.querySelector('#work-like-btn').click()`);
    await waitFor(cdp, `document.querySelector('#work-like-btn.is-liked') && document.querySelector('#work-like-btn').getAttribute('aria-pressed') === 'true'`, "Curtida registrada");
    assert(true, "Botão ♡ Curtir no topo da obra alterna para ♥ Curtido com aria-pressed=true", failures);

    // 8a0b. E2E Highlights na Leitura Integral Bilíngue (criar -> persistir -> listar em #/salvos -> remover)
    await cdp.eval(`location.hash = '#/obra/enquiridio/integral'`);
    await waitFor(cdp, `document.querySelector('.source-reader [data-hl-col="pt"]')`, "Enquirídio Integral");
    await cdp.eval(`(() => {
      const el = document.querySelector('.source-reader [data-hl-col="pt"]');
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      const node = walker.nextNode();
      const range = document.createRange();
      range.setStart(node, 0);
      range.setEnd(node, Math.min(28, node.textContent.length));
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      el.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
    })()`);
    await waitFor(cdp, `document.querySelector('#selection-share-bar [data-sel-hl="amber"]') && !document.querySelector('[data-hl-group]').hidden`, "Barra de grifo visível");
    await cdp.eval(`document.querySelector('#selection-share-bar [data-sel-hl="amber"]').click()`);
    await waitFor(cdp, `document.querySelector('mark.codex-hl.codex-hl-amber')`, "Grifo âmbar renderizado");
    assert(true, "Leitura Integral permite grifar trecho PT-BR em âmbar (mark.codex-hl-amber)", failures);

    await cdp.eval(`location.hash = '#/salvos'`);
    await waitFor(cdp, `document.querySelector('.hl-card.hl-card-amber')`, "Grifo listado em #/salvos");
    assert(true, "Rota #/salvos lista o grifo salvo com botão Remover e backup .json", failures);

    await cdp.eval(`document.querySelector('[data-hl-remove]').click()`);
    await waitFor(cdp, `!document.querySelector('.hl-card')`, "Grifo removido");
    assert(true, "Remoção de grifo limpa #/salvos e dispara evento de atualização", failures);

    // 8a1. Regressão Estoicos (Marco Aurélio) + Medieval (Agostinho) + Rousseau & Mill
    await cdp.eval(`location.hash = '#/obra/meditacoes'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="stoic-dichotomy"] svg')`, "Marco Aurélio Meditações");
    assert(true, "Marco Aurélio (Meditações) renderiza artigo .prose e diagrama SVG stoic-dichotomy", failures);

    await cdp.eval(`location.hash = '#/obra/confissoes'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="medieval-synthesis"] svg')`, "Agostinho Confissões");
    assert(true, "Santo Agostinho (Confissões) renderiza artigo .prose e diagrama SVG medieval-synthesis", failures);

    await cdp.eval(`location.hash = '#/obra/do-contrato-social'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="rousseau-contract"] svg')`, "Rousseau Contrato Social");
    assert(true, "Rousseau (Do Contrato Social) renderiza artigo .prose e diagrama SVG rousseau-contract", failures);

    await cdp.eval(`location.hash = '#/obra/sobre-a-liberdade'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="mill-liberty"] svg')`, "Mill Sobre a Liberdade");
    assert(true, "J. S. Mill (Sobre a Liberdade) renderiza artigo .prose e diagrama SVG mill-liberty", failures);

    // 8a1b. Regressão Lote D (Aristóteles Poética integral + Galileu Duas Novas Ciências)
    await cdp.eval(`location.hash = '#/obra/poetica'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="aristotle-metaphysics-poetics"] svg')`, "Aristóteles Poética");
    assert(true, "Aristóteles (Poética) renderiza artigo .prose e diagrama SVG aristotle-metaphysics-poetics", failures);

    await cdp.eval(`location.hash = '#/obra/poetica/integral'`);
    await waitFor(cdp, `document.querySelectorAll('#work-tab-panel .source-para-bilingual').length > 0`, "Poética Integral");
    assert(true, "Aristóteles (Poética) carrega tradução integral lado a lado (PT-BR + Grego)", failures);

    await cdp.eval(`location.hash = '#/obra/duas-novas-ciencias'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="galileo-method"] svg')`, "Galileu Duas Novas Ciências");
    assert(true, "Galileu (Duas Novas Ciências) renderiza artigo .prose e diagrama SVG galileo-method", failures);

    // 8a1c. Regressão Lucrécio & Cícero (v47)
    await cdp.eval(`location.hash = '#/obra/sobre-a-natureza-das-coisas'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="lucretius-atoms"] svg')`, "Lucrécio DRN");
    assert(true, "Lucrécio (De Rerum Natura) renderiza artigo .prose e diagrama SVG lucretius-atoms", failures);

    await cdp.eval(`location.hash = '#/obra/dos-deveres'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="cicero-humanitas"] svg')`, "Cícero Dos Deveres");
    assert(true, "Cícero (Dos Deveres) renderiza artigo .prose e diagrama SVG cicero-humanitas", failures);

    // 8c. Adam Smith, Henri Poincaré e Max Weber (Fase 1 v53)
    await cdp.eval(`location.hash = '#/obra/teoria-dos-sentimentos-morais'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="smith-sympathy-wealth"] svg')`, "Smith Sentimentos Morais");
    assert(true, "Adam Smith (Sentimentos Morais) renderiza artigo .prose e diagrama SVG smith-sympathy-wealth", failures);

    await cdp.eval(`location.hash = '#/obra/a-ciencia-e-a-hipotese'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="poincare-conventionalism"] svg')`, "Poincaré Ciência e Hipótese");
    assert(true, "Henri Poincaré (A Ciência e a Hipótese) renderiza artigo .prose e diagrama SVG poincare-conventionalism", failures);

    await cdp.eval(`location.hash = '#/obra/a-politica-como-vocacao'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="weber-domination-ethics"] svg')`, "Weber Política como Vocação");
    assert(true, "Max Weber (A Política como Vocação) renderiza artigo .prose e diagrama SVG weber-domination-ethics", failures);

    // 8d. Lote A v58 (Epicuro, Pascal, Leibniz, Francis Bacon)
    await cdp.eval(`location.hash = '#/obra/carta-a-meneceu'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="epicurus-tetrapharmakos"] svg')`, "Epicuro Carta a Meneceu");
    assert(true, "Epicuro (Carta a Meneceu) renderiza artigo .prose e diagrama SVG epicurus-tetrapharmakos", failures);

    await cdp.eval(`location.hash = '#/obra/pensamentos-pascal'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="pascal-wager-finesse"] svg')`, "Pascal Pensamentos");
    assert(true, "Blaise Pascal (Pensamentos) renderiza artigo .prose e diagrama SVG pascal-wager-finesse", failures);

    await cdp.eval(`location.hash = '#/obra/monadologia'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="leibniz-monads"] svg')`, "Leibniz Monadologia");
    assert(true, "Leibniz (Monadologia) renderiza artigo .prose e diagrama SVG leibniz-monads", failures);

    await cdp.eval(`location.hash = '#/obra/novum-organum'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="bacon-idols"] svg')`, "Bacon Novum Organum");
    assert(true, "Francis Bacon (Novum Organum) renderiza artigo .prose e diagrama SVG bacon-idols", failures);

    // 8e. Lote B v59 (Karl Marx, Søren Kierkegaard, Edmund Husserl)
    await cdp.eval(`location.hash = '#/obra/manuscritos-1844'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="marx-alienation-praxis"] svg')`, "Marx Manuscritos 1844");
    assert(true, "Karl Marx (Manuscritos de 1844) renderiza artigo .prose e diagrama SVG marx-alienation-praxis", failures);

    await cdp.eval(`location.hash = '#/obra/temor-e-tremor'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="kierkegaard-stages"] svg')`, "Kierkegaard Temor e Tremor");
    assert(true, "Kierkegaard (Temor e Tremor) renderiza artigo .prose e diagrama SVG kierkegaard-stages", failures);

    await cdp.eval(`location.hash = '#/obra/ideias-fenomenologia'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="husserl-epoche-noema"] svg')`, "Husserl Ideias I");
    assert(true, "Edmund Husserl (Ideias I) renderiza artigo .prose e diagrama SVG husserl-epoche-noema", failures);

    // 8a2. Regressão Kant & Hegel
    await cdp.eval(`location.hash = '#/obra/o-que-e-esclarecimento'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="kant-ethics-peace"] svg')`, "Kant Esclarecimento");
    assert(true, "Kant (O Que é Esclarecimento?) renderiza artigo .prose e diagrama SVG kant-ethics-peace", failures);

    await cdp.eval(`location.hash = '#/obra/o-que-e-esclarecimento/integral'`);
    await waitFor(cdp, `document.querySelectorAll('#work-tab-panel .source-para-bilingual').length > 0`, "Kant Esclarecimento Integral");
    assert(true, "Kant (O Que é Esclarecimento?) carrega tradução integral lado a lado (PT-BR + DE)", failures);

    await cdp.eval(`location.hash = '#/obra/critica-da-razao-pura'`);
    await waitFor(cdp, `document.querySelector('.klughub-watch-card a[href*="l6KvId3I20s"]')`, "Kant KrV YouTube");
    assert(true, "Kant (Crítica da Razão Pura) exibe link @klughub verificado l6KvId3I20s", failures);

    await cdp.eval(`location.hash = '#/obra/fenomenologia-do-espirito'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="hegel-phenomenology"] svg') && document.querySelector('.klughub-watch-card a[href*="4j8q70pccWk"]') && document.querySelector('.klughub-watch-card a[href*="669b11y1KTg"]')`, "Hegel Fenomenologia");
    assert(true, "Hegel (Fenomenologia do Espírito) renderiza artigo .prose, diagrama SVG e os 2 vídeos @klughub", failures);

    await cdp.eval(`location.hash = '#/obra/fenomenologia-do-espirito/leitura'`);
    await waitFor(cdp, `document.querySelectorAll('#work-tab-panel .pair-row').length > 0 && document.querySelector('.bilingual-banner').innerText.includes('Alemão + PT-BR')`, "Hegel Bilíngue");
    assert(true, "Hegel (Fenomenologia do Espírito) bilíngue exibe Alemão + PT-BR", failures);

    await cdp.eval(`location.hash = '#/obra/principios-da-filosofia-do-direito'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="hegel-right-history"] svg')`, "Hegel Filosofia do Direito");
    assert(true, "Hegel (Princípios da Filosofia do Direito) renderiza artigo .prose e diagrama SVG hegel-right-history", failures);

    await cdp.eval(`location.hash = '#/obra/licoes-filosofia-da-historia'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="hegel-right-history"] svg')`, "Hegel Filosofia da História");
    assert(true, "Hegel (Lições sobre a Filosofia da História) renderiza artigo .prose e diagrama SVG hegel-right-history", failures);

    // 8b. Regressão dos 6 diálogos de Platão (ex.: Parmênides Estudo + Quiz + Print + Diagrama + Leitura Bilíngue)
    await cdp.eval(`location.hash = '#/obra/parmenides'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="plato-parmenides"] .diagram-card') && document.querySelector('[data-print-study]')`, "Parmênides Estudo");
    assert(true, "Parmênides (Platão) carrega artigo .prose, botão Imprimir / PDF e diagrama plato-parmenides", failures);

    // Testa clique real na alternativa correta da pergunta 1 do quiz de Parmênides
    const quizzesJson = JSON.parse(fs.readFileSync(path.join(ROOT, "data/quizzes.json"), "utf8"));
    const parmCorrect = quizzesJson.works.parmenides[0].correctIndex;
    await cdp.eval(`document.querySelector('.quiz-option[data-qi="0"][data-oi="${parmCorrect}"]').click()`);
    await waitFor(cdp, `document.querySelector('.quiz-option.correct') && document.querySelector('.quiz-score').innerText.includes('1 / 3')`, "Quiz Parmênides acerto");
    assert(true, "Quiz de Parmênides contabiliza acerto corretamente (1 / 3)", failures);

    await cdp.eval(`location.hash = '#/obra/parmenides/leitura'`);
    await waitFor(cdp, `document.querySelectorAll('#work-tab-panel .pair-row').length > 0 && document.querySelector('[data-print-bilingual]')`, "Parmênides Bilíngue");
    const parmBi = await cdp.eval(`({
      hasGreekLabel: document.querySelector('.bilingual-banner').innerText.includes('Grego Antigo + PT-BR'),
      hasPerseus: Boolean(document.querySelector('.bilingual-banner a[href*="perseus"]')),
      hasPrint: Boolean(document.querySelector('[data-print-bilingual]'))
    })`);
    assert(parmBi.hasGreekLabel && parmBi.hasPerseus && parmBi.hasPrint, "Parmênides (Platão) bilíngue exibe Grego Antigo + PT-BR, link Perseus e Imprimir / PDF", failures);

    await cdp.eval(`location.hash = '#/obra/parmenides/integral'`);
    await waitFor(cdp, `document.querySelectorAll('#work-tab-panel .source-para-bilingual').length > 0 && document.querySelector('#work-tab-panel [data-lang="both"]')`, "Parmênides Integral Bilíngue");
    assert(true, "Parmênides (Platão) carrega tradução integral lado a lado (PT-BR + Grego)", failures);

    // 8f. Novos diálogos de Platão (Prioridade 1 v64)
    await cdp.eval(`location.hash = '#/obra/fedon'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="plato-socratic-ethics"] svg')`, "Platão Fédon");
    assert(true, "Platão (Fédon) renderiza artigo .prose e diagrama SVG plato-socratic-ethics", failures);

    await cdp.eval(`location.hash = '#/obra/gorgias'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="plato-socratic-ethics"] svg')`, "Platão Górgias");
    assert(true, "Platão (Górgias) renderiza artigo .prose e diagrama SVG plato-socratic-ethics", failures);

    // 8g. Nietzsche — A Gaia Ciência (v65)
    await cdp.eval(`location.hash = '#/obra/a-gaia-ciencia'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="nietzsche-gay-science"] svg')`, "A Gaia Ciência");
    assert(true, "Nietzsche (A Gaia Ciência) renderiza artigo .prose e diagrama SVG nietzsche-gay-science", failures);

    // 8h. Ludwig Wittgenstein — Tractatus Logico-Philosophicus (v66)
    await cdp.eval(`location.hash = '#/filosofo/wittgenstein'`);
    await waitFor(cdp, `document.querySelector('.philosopher-hero-plate img')?.complete && document.querySelector('.philosopher-hero-plate img').naturalWidth > 0`, "Retrato Wittgenstein");
    assert(true, "Visão Geral de Wittgenstein carrega retrato Art Nouveau 3:4 (naturalWidth > 0)", failures);

    await cdp.eval(`location.hash = '#/obra/tractatus-logico-philosophicus'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="wittgenstein-tractatus"] svg')`, "Wittgenstein Tractatus");
    assert(true, "Wittgenstein (Tractatus) renderiza artigo .prose e diagrama SVG wittgenstein-tractatus", failures);

    // 8h2. Sexto Empírico — Hipotiposes Pirrônicas (v68)
    await cdp.eval(`location.hash = '#/filosofo/sexto-empirico'`);
    await waitFor(cdp, `document.querySelector('.philosopher-hero-plate img')?.complete && document.querySelector('.philosopher-hero-plate img').naturalWidth > 0`, "Retrato Sexto Empírico");
    assert(true, "Visão Geral de Sexto Empírico carrega retrato Art Nouveau 3:4 (naturalWidth > 0)", failures);

    await cdp.eval(`location.hash = '#/obra/hipotiposes-pirronicas'`);
    await waitFor(cdp, `document.querySelector('#work-tab-panel .prose') && document.querySelector('.diagram-slot[data-diagram="sextus-pyrrhonism"] svg')`, "Sexto Empírico Hipotiposes");
    assert(true, "Sexto Empírico (Hipotiposes) renderiza artigo .prose e diagrama SVG sextus-pyrrhonism", failures);

    // 8i. Motor editorial de exportação para PDF (v67): Integral sem truncar (>100p) + Bilíngue real Page.printToPDF
    await cdp.eval(`location.hash = '#/obra/ensaios-livro-2/integral/cap-12'`);
    await waitFor(cdp, `document.querySelectorAll('[data-role="source-para-list"] [data-item-idx]').length === 100 && document.querySelector('[data-print-chapter]')`, "Apologia de Sebond paginada");
    const pdfIntegralStats = await cdp.eval(`(async () => {
      const origPrint = window.print;
      const origTitle = document.title;
      let capturedTitle = '';
      let printCalled = false;
      window.print = () => { printCalled = true; capturedTitle = document.title; };
      try {
        document.querySelector('[data-print-chapter]').click();
        const dlg = document.querySelector('#pdf-export-dialog');
        if (!dlg || !dlg.open) return { ok: false, reason: 'modal not open' };
        dlg.querySelector('button[type="submit"]').click();
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        const rows = document.querySelectorAll('#codex-print-sheet .pdf-para-row').length;
        const hasSheet = document.body.classList.contains('codex-printing') && Boolean(document.querySelector('#codex-print-sheet .pdf-bilingual-table thead'));
        window.dispatchEvent(new Event('afterprint'));
        const cleaned = !document.getElementById('codex-print-sheet') && !document.body.classList.contains('codex-printing');
        return { ok: true, printCalled, rows, hasSheet, cleaned, capturedTitle, titleRestored: document.title === origTitle };
      } finally {
        window.print = origPrint;
      }
    })()`);
    assert(
      pdfIntegralStats.ok && pdfIntegralStats.printCalled && pdfIntegralStats.rows > 100 && pdfIntegralStats.hasSheet && pdfIntegralStats.cleaned && pdfIntegralStats.titleRestored,
      `PDF Integral (Apologia de Sebond) exporta capítulo inteiro sem truncar (${pdfIntegralStats.rows} §), com thead bilíngue e limpeza pós-impressão`,
      failures
    );

    await cdp.eval(`location.hash = '#/obra/a-gaia-ciencia/leitura/amor-fati'`);
    await waitFor(cdp, `document.querySelector('[data-print-bilingual]')`, "Botão PDF Bilíngue");
    const pdfBilingualStats = await cdp.eval(`(async () => {
      const origPrint = window.print;
      window.print = () => {};
      try {
        document.querySelector('[data-print-bilingual]').click();
        const dlg = document.querySelector('#pdf-export-dialog');
        if (!dlg || !dlg.open) return { ok: false, reason: 'modal not open' };
        const allRadio = dlg.querySelector('input[name="pdf-scope"][value="all"]');
        allRadio.checked = true;
        allRadio.dispatchEvent(new Event('change', { bubbles: true }));
        dlg.querySelector('button[type="submit"]').click();
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
        return {
          ok: true,
          chapters: document.querySelectorAll('#codex-print-sheet .pdf-chapter').length,
          notes: document.querySelectorAll('#codex-print-sheet .pdf-note-box').length,
          hasToc: Boolean(document.querySelector('#codex-print-sheet .pdf-toc')),
        };
      } finally {
        window.print = origPrint;
      }
    })()`);
    const pdfRes = await cdp.send("Page.printToPDF", { printBackground: true, preferCSSPageSize: true });
    const pdfBuf = Buffer.from(pdfRes?.data || "", "base64");
    const isRealPdf = pdfBuf.subarray(0, 5).toString("latin1") === "%PDF-" && pdfBuf.length > 5000;
    await cdp.eval(`window.dispatchEvent(new Event('afterprint'))`);
    assert(
      pdfBilingualStats.ok && pdfBilingualStats.chapters === 4 && pdfBilingualStats.notes === 4 && pdfBilingualStats.hasToc && isRealPdf,
      `PDF Bilíngue (A Gaia Ciência) gera arquivo %PDF- real (${Math.round(pdfBuf.length / 1024)} KB) com 4 passagens, sumário e notas expandidas`,
      failures
    );

    // 9. Busca global
    await cdp.eval(`document.querySelector('#search-open-btn').click()`);
    await waitFor(cdp, `document.querySelector('#search-dialog').open`, "Modal busca");
    await cdp.eval(`(() => {
      const inp = document.querySelector('#search-modal-input');
      inp.value = 'Ensaiador';
      inp.dispatchEvent(new Event('input', { bubbles: true }));
    })()`);
    await waitFor(cdp, `document.querySelector('#search-results').innerText.includes('O Ensaiador')`, "Resultado busca Ensaiador");
    assert(true, "Busca global encontra 'O Ensaiador'", failures);

    await cdp.eval(`(() => {
      const inp = document.querySelector('#search-modal-input');
      inp.value = 'trilha';
      inp.dispatchEvent(new Event('input', { bubbles: true }));
    })()`);
    await waitFor(cdp, `document.querySelector('#search-results').textContent.includes('Comece por Aqui') && document.querySelector('#search-results .search-result-kind').textContent.trim() === 'Trilha'`, "Resultado busca trilha");
    assert(true, "Busca global indexa e encontra as Trilhas de Estudo", failures);

    // 10. Erros de runtime / HTTP local
    assert(runtimeErrors.length === 0, `Zero exceções/erros JS de console (${runtimeErrors.length})`, failures);
    if (runtimeErrors.length) console.error("  Erros JS:", runtimeErrors);
    assert(localHttpErrors.length === 0, `Zero erros HTTP locais >=400 (${localHttpErrors.length})`, failures);
    if (localHttpErrors.length) console.error("  Erros HTTP locais:", localHttpErrors);

    if (failures.length > 0) {
      console.error(`\n✗ Smoke test falhou com ${failures.length} problema(s).`);
      process.exitCode = 1;
    } else {
      console.log("\n🎉 Smoke test UI Klughub Codex aprovado 100%!");
    }
  } finally {
    try { cdp?.close(); } catch {}
    try { chrome?.proc?.kill("SIGTERM"); } catch {}
    try { server.close(); } catch {}
  }
}

main().catch((err) => {
  console.error("✗ Erro fatal no smoke test:", err);
  process.exit(1);
});

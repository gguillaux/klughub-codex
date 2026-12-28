// Roteador Hash simples e compatível com subpaths do GitHub Pages

export function parseRoute(hash = window.location.hash) {
  const clean = (hash || "#/").replace(/^#/, "").trim();
  const qIdx = clean.indexOf("?");
  const rawPath = qIdx >= 0 ? clean.slice(0, qIdx) : clean;
  const rawQuery = qIdx >= 0 ? clean.slice(qIdx + 1) : "";
  const params = new URLSearchParams(rawQuery);
  const paraRaw = params.get("p");
  const paraIdx = paraRaw !== null && /^\d+$/.test(paraRaw) ? Number(paraRaw) : null;
  const quote = params.get("q") ? params.get("q").trim() : null;

  const path = rawPath.startsWith("/") ? rawPath : `/${rawPath}`;
  const parts = path.split("/").filter(Boolean);

  if (parts.length === 0) {
    return { name: "home", raw: "#/" };
  }
  if (parts[0] === "obra" && parts[1]) {
    const tab = parts[2] === "leitura" || parts[2] === "integral" ? parts[2] : "estudo";
    const sectionId =
      (tab === "leitura" || tab === "integral") && parts[3]
        ? decodeURIComponent(parts[3])
        : null;
    const suffix = tab !== "estudo" ? `/${tab}${sectionId ? `/${encodeURIComponent(sectionId)}` : ""}` : "";
    return {
      name: "work",
      slug: parts[1],
      tab,
      sectionId,
      paraIdx,
      quote,
      raw: `#/obra/${parts[1]}${suffix}`,
    };
  }
  if (parts[0] === "filosofo" && parts[1]) {
    return { name: "philosopher", slug: parts[1], paraIdx, quote, raw: `#/filosofo/${parts[1]}` };
  }
  if (parts[0] === "salvos") {
    return { name: "bookmarks", raw: "#/salvos" };
  }
  if (parts[0] === "trilhas") {
    return { name: "trails", raw: "#/trilhas" };
  }
  if (parts[0] === "estatisticas") {
    return { name: "stats", raw: "#/estatisticas" };
  }
  if (parts[0] === "glossario") {
    return { name: "glossary", raw: "#/glossario" };
  }
  if (parts[0] === "diagramas") {
    const diagramId = parts[1] ? decodeURIComponent(parts[1]) : null;
    return {
      name: "diagrams",
      diagramId,
      raw: diagramId ? `#/diagramas/${encodeURIComponent(diagramId)}` : "#/diagramas",
    };
  }
  if (parts[0] === "sobre") {
    return { name: "about", raw: "#/sobre" };
  }
  return { name: "home", raw: "#/" };
}

export function navigate(hash) {
  if (window.location.hash === hash) {
    window.dispatchEvent(new HashChangeEvent("hashchange"));
  } else {
    window.location.hash = hash;
  }
}

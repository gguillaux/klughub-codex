// Roteador Hash simples e compatível com subpaths do GitHub Pages

export function parseRoute(hash = window.location.hash) {
  const clean = (hash || "#/").replace(/^#/, "").trim();
  const path = clean.startsWith("/") ? clean : `/${clean}`;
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
    return { name: "work", slug: parts[1], tab, sectionId, raw: `#/obra/${parts[1]}${suffix}` };
  }
  if (parts[0] === "filosofo" && parts[1]) {
    return { name: "philosopher", slug: parts[1], raw: `#/filosofo/${parts[1]}` };
  }
  if (parts[0] === "salvos") {
    return { name: "bookmarks", raw: "#/salvos" };
  }
  if (parts[0] === "glossario") {
    return { name: "glossary", raw: "#/glossario" };
  }
  if (parts[0] === "diagramas") {
    return { name: "diagrams", raw: "#/diagramas" };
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

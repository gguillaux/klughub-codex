// Persistência e cálculo ponderado de progresso de leitura (Passagens Bilíngues & Texto Integral)

const STORE_KEY = "klughub-codex-reading-v1";

function legacyKey(slug, mode) {
  return mode === "integral"
    ? `klughub-codex-progress:${slug}:source`
    : `klughub-codex-progress:${slug}:bilingual`;
}

function readStore() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? parsed : {};
  } catch (_) {
    return {};
  }
}

function writeStore(store) {
  try {
    localStorage.setItem(STORE_KEY, JSON.stringify(store));
  } catch (_) {}
}

function countWords(text) {
  const s = String(text || "").trim();
  return s ? s.split(/\s+/).length : 0;
}

export function computeSectionWeights(sections, mode) {
  const wordCounts = sections.map((sec) => {
    if (mode === "integral") {
      return (sec.paragraphs || []).reduce((sum, p) => sum + countWords(p), 0);
    }
    return (sec.pairs || []).reduce((sum, pair) => sum + countWords(pair.pt || pair.original || ""), 0);
  });
  const totalWords = wordCounts.reduce((a, b) => a + b, 0) || sections.length || 1;
  return {
    wordCounts,
    totalWords,
    ids: sections.map((s) => s.id),
  };
}

export function computeWeightedPercent(weights, sectionIdx, itemIdx, itemCount, completedIds = []) {
  if (!weights || !weights.wordCounts || weights.wordCounts.length === 0) return 0;
  const completedSet = new Set(completedIds);
  if (completedSet.size >= weights.ids.length && weights.ids.length > 0) return 100;

  let weightedRead = 0;
  const curFraction = Math.min(1, Math.max(0, (itemIdx + 1) / Math.max(itemCount, 1)));

  for (let i = 0; i < weights.wordCounts.length; i++) {
    const w = weights.wordCounts[i] || 1;
    const id = weights.ids[i];
    if (completedSet.has(id)) {
      weightedRead += w;
    } else if (i === sectionIdx) {
      weightedRead += w * curFraction;
    }
  }
  const pct = Math.round((weightedRead / Math.max(weights.totalWords, 1)) * 100);
  return Math.min(100, Math.max(1, pct));
}

export function estimateMinutesLeft(sectionWordCount, itemIdx, itemCount, wpm = 190) {
  const total = Math.max(itemCount, 1);
  if (itemIdx >= total - 1) return 0;
  const remainingFrac = (total - (itemIdx + 1)) / total;
  const remainingWords = (sectionWordCount || 0) * remainingFrac;
  return Math.max(1, Math.ceil(remainingWords / wpm));
}

export function getReadingProgress(slug, mode) {
  const store = readStore();
  const key = `${slug}:${mode}`;
  if (store[key] && typeof store[key] === "object") {
    return store[key];
  }
  // Retrocompatibilidade com chaves simples antigas (apenas índice da seção)
  try {
    const leg = localStorage.getItem(legacyKey(slug, mode));
    if (leg !== null) {
      const idx = Number(leg);
      if (Number.isInteger(idx) && idx >= 0) {
        return {
          slug,
          mode,
          sectionIdx: idx,
          sectionId: "",
          sectionTitle: "",
          sectionCount: 0,
          itemIdx: 0,
          itemCount: 1,
          completedIds: [],
          percent: 0,
          updatedAt: 0,
          isLegacy: true,
        };
      }
    }
  } catch (_) {}
  return null;
}

export function saveReadingProgress(record) {
  const store = readStore();
  const key = `${record.slug}:${record.mode}`;
  const clean = {
    slug: record.slug,
    mode: record.mode,
    sectionIdx: Number(record.sectionIdx) || 0,
    sectionId: record.sectionId || "",
    sectionTitle: record.sectionTitle || "",
    sectionCount: Number(record.sectionCount) || 0,
    itemIdx: Number(record.itemIdx) || 0,
    itemCount: Math.max(1, Number(record.itemCount) || 1),
    completedIds: Array.isArray(record.completedIds) ? [...new Set(record.completedIds)] : [],
    percent: Math.min(100, Math.max(0, Math.round(Number(record.percent) || 0))),
    updatedAt: Date.now(),
  };
  store[key] = clean;
  writeStore(store);

  // Mantém chave legada em sincronia
  try {
    localStorage.setItem(legacyKey(clean.slug, clean.mode), String(clean.sectionIdx));
  } catch (_) {}

  window.dispatchEvent(new CustomEvent("codex:progress-changed", { detail: clean }));
  return clean;
}

export function markSectionCompleted(slug, mode, section, weights, sectionIdx, itemIdx, itemCount) {
  const prev = getReadingProgress(slug, mode);
  const completedIds = new Set(prev?.completedIds || []);
  if (completedIds.has(section.id)) return prev;
  completedIds.add(section.id);
  const arr = [...completedIds];
  const percent = computeWeightedPercent(weights, sectionIdx, itemIdx, itemCount, arr);
  return saveReadingProgress({
    slug,
    mode,
    sectionIdx,
    sectionId: section.id,
    sectionTitle: section.title || "",
    sectionCount: weights.ids.length,
    itemIdx,
    itemCount,
    completedIds: arr,
    percent,
  });
}

export function toggleSectionCompleted(slug, mode, section, weights, sectionIdx, itemIdx, itemCount) {
  const prev = getReadingProgress(slug, mode);
  const completedIds = new Set(prev?.completedIds || []);
  const wasCompleted = completedIds.has(section.id);
  if (wasCompleted) completedIds.delete(section.id);
  else completedIds.add(section.id);
  const arr = [...completedIds];
  const percent = computeWeightedPercent(weights, sectionIdx, itemIdx, itemCount, arr);
  const saved = saveReadingProgress({
    slug,
    mode,
    sectionIdx,
    sectionId: section.id,
    sectionTitle: section.title || "",
    sectionCount: weights.ids.length,
    itemIdx,
    itemCount,
    completedIds: arr,
    percent,
  });
  return { record: saved, completed: !wasCompleted };
}

export function getBestWorkProgress(slug) {
  const integral = getReadingProgress(slug, "integral");
  const bilingual = getReadingProgress(slug, "bilingual");
  const iValid = integral && !integral.isLegacy && integral.percent > 0 ? integral : null;
  const bValid = bilingual && !bilingual.isLegacy && bilingual.percent > 0 ? bilingual : null;
  if (iValid && bValid) {
    // Prefere o modo mais recente (ou integral em caso de empate)
    return iValid.updatedAt >= bValid.updatedAt ? iValid : bValid;
  }
  return iValid || bValid || null;
}

export function getAllReadingProgress() {
  const store = readStore();
  const bySlug = new Map();
  for (const val of Object.values(store)) {
    if (!val || !val.slug || !val.percent || val.percent <= 0) continue;
    const existing = bySlug.get(val.slug);
    if (!existing || (val.updatedAt || 0) > (existing.updatedAt || 0)) {
      bySlug.set(val.slug, val);
    }
  }
  return [...bySlug.values()].sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
}

export function clearWorkProgress(slug) {
  const store = readStore();
  delete store[`${slug}:integral`];
  delete store[`${slug}:bilingual`];
  writeStore(store);
  try {
    localStorage.removeItem(legacyKey(slug, "integral"));
    localStorage.removeItem(legacyKey(slug, "bilingual"));
  } catch (_) {}
  window.dispatchEvent(new CustomEvent("codex:progress-changed", { detail: { slug, cleared: true } }));
}

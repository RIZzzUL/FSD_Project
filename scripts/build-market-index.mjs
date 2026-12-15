#!/usr/bin/env node
/**
 * scripts/build-market-index.mjs — build the wizard's searchable market index.
 *
 * The wizard's commodity search reads only the 44-row IFCT catalogue, which is
 * why a fresh download of 15,828 Indian products showed up nowhere in the search
 * bar. This derives the bridge file the combobox fetches:
 *
 *   public/data/market/search-index.json
 *
 * How a retail SKU becomes an engine-shaped row, without inventing measurements:
 *   — products in one of the 26 frame categories (scripts/market-categories.json)
 *     get that category's archetype: hand-authored, literature-cited defaults
 *     from scripts/market-archetypes.json, keyed per frame category;
 *   — fat comes from the product's own label when OFF has it — that number IS
 *     printed on the actual pack;
 *   — moisture, critical moisture and respiration come from the archetype and
 *     are disclosed as defaults in the UI, never presented as measurements;
 *   — products whose recorded name is a date-range or OCR garbage are dropped;
 *   — the long per-entry `source` strings live in one shared table at the top
 *     of the file, referenced by key — this kept the file 40% smaller.
 *
 * Run after fetch-market.mjs:
 *   node scripts/build-market-index.mjs
 */

import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const IN_PATH = path.join(HERE, "..", "07_LANDING", "web", "public", "data", "market", "india-products.json");
const FRAME_PATH = path.join(HERE, "market-categories.json");
const ARCHETYPES_PATH = path.join(HERE, "market-archetypes.json");
const OUT_PATH = path.join(HERE, "..", "07_LANDING", "web", "public", "data", "market", "search-index.json");

const { products } = JSON.parse(await readFile(IN_PATH, "utf8"));
const frame = JSON.parse(await readFile(FRAME_PATH, "utf8"));
const { archetypes } = JSON.parse(await readFile(ARCHETYPES_PATH, "utf8"));

const byId = new Map(archetypes.map((archetype) => [archetype.id, archetype]));

/** Frame category → the archetype that represents it. Hand-reviewed mapping. */
const FRAME_ARCHETYPE = {
  biscuits: "biscuit",
  crisps: "crisp",
  "salty-snacks": "crisp",
  "breakfast-cereals": "cereal",
  breads: "bread",
  cakes: "cake",
  chocolates: "chocolate",
  confectioneries: "chocolate",
  "dried-fruits": "nut",
  "fruit-juices": "juice",
  waters: "water",
  sodas: "water",
  teas: "tea-coffee",
  coffees: "tea-coffee",
  milks: "milk-pouch",
  yogurts: "milk-pouch",
  cheeses: "cheese",
  butters: "cheese",
  spices: "spice",
  flours: "flour",
  rices: "flour",
  "vegetable-oils": "oil",
  pickles: "sauce",
  sauces: "sauce",
  "instant-noodles": "noodle",
  meals: "rte-meal",
};

/** Fuzzy keyword match for products outside the frame (first match wins). */
const KEYWORD_ARCHETYPES = [
  ["biscuit", ["biscuit", "cookie", "wafer", "cracker"]],
  ["chocolate", ["chocolate", "candy", "toffee", "lollipop", "confection"]],
  ["crisp", ["chips", "namkeen", "bhujia", "sev ", "papad", "kurkure", "crisps"]],
  ["cereal", ["cereal", "muesli", "granola", "oats", "corn flakes"]],
  ["noodle", ["noodle", "instant", "vermicelli", "macaroni", "pasta"]],
  ["nut", ["almond", "cashew", "pistachio", "walnut", "raisin", "dates", "dry fruit", "dried fruit"]],
  ["tea-coffee", [" tea", " tea,", "coffee", "chai"]],
  ["spice", ["masala", "spice", "turmeric", "chilli powder", "haldi", "jeera"]],
  ["flour", ["atta", "maida", "besan", "flour", "sooji", "rice", "dal", "gram", "millet"]],
  ["oil", ["oil", "ghee", "vanaspati"]],
  ["sauce", ["sauce", "ketchup", "pickle", "chutney", "jam", "honey"]],
  ["cheese", ["cheese", "paneer", "butter", "ghee", "khoya", "mawa"]],
  ["milk-pouch", ["milk", "dahi", "curd", "lassi", "buttermilk", "chaas", "yogurt", "yoghurt"]],
  ["juice", ["juice", "nectar", "squash", "sherbet", "drink"]],
  ["bread", ["bread", "bun", "pav"]],
  ["cake", ["cake", "muffin", "pastry"]],
  ["water", ["water"]],
];

/** Names that are dates, OCR fragments or other unusable strings. */
const GARBAGE = [
  /^\d/, // starts with a digit ("01 Apr 2025 to 30 Apr 2026")
  /^(to|from|for|and|the)\b/i,
  /date|mbfd|use by|best before|batch|fssai|net wt|gram$|^\d+\s*(g|kg|ml|l)\b/i,
];
const isGarbage = (name) => !name || name.length < 3 || GARBAGE.some((pattern) => pattern.test(name));

function archetypeFor(product) {
  // 1. Frame category → reviewed archetype.
  if (product.via?.startsWith("category:")) {
    const tag = product.via.slice("category:".length);
    const archetypeId = FRAME_ARCHETYPE[tag];
    if (archetypeId) return byId.get(archetypeId) ?? null;
  }
  // 2. Keyword pass over name + category tags.
  const haystack = `${product.name ?? ""} ${product.category ?? ""}`.toLowerCase();
  for (const [archetypeId, needles] of KEYWORD_ARCHETYPES) {
    if (needles.some((needle) => haystack.includes(needle))) return byId.get(archetypeId) ?? null;
  }
  return null;
}

const entries = [];
let dropped = 0;
let unmatched = 0;

for (const product of products) {
  if (!product.name || !product.image) continue;
  if (isGarbage(product.name)) { dropped += 1; continue; }
  const archetype = archetypeFor(product);
  if (!archetype) { unmatched += 1; continue; }
  entries.push({
    code: product.code,
    name: product.name,
    brand: product.brand,
    image: product.image,
    cat: product.categoryLabel ?? product.category,
    group: product.group,
    arch: archetype.id,
    moisturePct: archetype.moisturePct,
    /** The label fat where OFF has it; archetype default otherwise. */
    fatPct: product.nutrition?.fat ?? archetype.fatPct,
    criticalMoisturePct: archetype.criticalMoisturePct ?? null,
    respirationRate: archetype.respirationRate ?? 0,
    respires: archetype.respires,
    storageHintC: archetype.storageTempC,
    src: archetype.sourceKey ?? archetype.id,
    scans: product.scans ?? 0,
  });
}

entries.sort((a, b) => b.scans - a.scans || a.name.localeCompare(b.name));

/* The same product is often contributed twice under slightly different names
   ("Parle-G Biscuit" / "Parle G biscuit"); keep the most-scanned spelling. */
const seen = new Map();
const deduped = [];
for (const entry of entries) {
  const key = `${entry.name?.toLowerCase().replace(/[^a-z0-9]+/g, "")}|${entry.brand?.toLowerCase().split(",")[0]?.trim() ?? ""}`;
  const prior = seen.get(key);
  if (!prior) { seen.set(key, entry); deduped.push(entry); }
  else if (entry.scans > prior.scans) { seen.set(key, entry); deduped[deduped.indexOf(prior)] = entry; }
}
deduped.sort((a, b) => b.scans - a.scans || a.name.localeCompare(b.name));

/** One shared table of disclosure strings, referenced by key. */
const sources = {};
for (const entry of deduped) sources[entry.src] ??= byId.get(entry.src)?.source ?? `archetype: ${entry.src}`;

const payload = {
  generated: new Date().toISOString(),
  count: deduped.length,
  attribution: "Contains data from Open Food Facts, available under the Open Database License. Photos CC-BY-SA.",
  note:
    "moisture/critical-moisture/respiration are ARCHETYPE defaults disclosed in the UI, never measurements of this pack's food; fat is the product's own label value where present.",
  sources,
  entries: deduped,
};

await writeFile(OUT_PATH, `${JSON.stringify(payload)}\n`);

console.log(`search index: ${deduped.length} products (from ${entries.length} rows) → public/data/market/search-index.json`);
console.log(`size: ${(JSON.stringify(payload).length / 1048576).toFixed(2)} MB`);
console.log(`dropped ${dropped} garbage names · ${unmatched} without an archetype`);

const byArch = {};
for (const entry of entries) byArch[entry.arch] = (byArch[entry.arch] ?? 0) + 1;
console.log("by archetype:", Object.entries(byArch).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${k} ${n}`).join(" · "));

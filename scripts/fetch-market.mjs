#!/usr/bin/env node
/**
 * scripts/fetch-market.mjs — acquire the Indian retail-package catalogue.
 *
 * Why this exists. The engine can answer for 44 commodities; the market it is
 * meant to advise on contains hundreds of thousands of Indian SKUs, and every
 * one of them already carries a packaging decision somebody made. Open Food
 * Facts is the one open dataset that has the product, its label nutrition and a
 * photograph of the pack it is actually sold in — so this script pulls the
 * Indian slice and derives a market baseline from it, which is what our
 * recommendation can be checked against instead of being asserted.
 *
 * Sampling. Open Food Facts orders search results by how often a product has
 * been scanned, so paging through all of India returns a popularity sample — my
 * first attempt gave 92 beverages out of 187 products. The catalogue is
 * therefore sampled one category at a time against the frame in
 * scripts/market-categories.json, and the baseline is computed per category from
 * that stratified sample. Products still arrive popularity-ordered *within* a
 * category, which the baseline discloses rather than hides.
 *
 * Outputs (all committed, all regenerable):
 *   public/data/market/india-products.json   the SKUs: barcode, name, brand,
 *                                            category, pack photo, pack
 *                                            materials and shapes, label nutrition
 *   public/data/market/baseline.json         per-category packaging practice
 *   public/data/market/CREDITS.md            attribution, because ODbL requires it
 *
 * Acquisition path and its measured limits:
 *   — Open Food Facts data is ODbL 1.0; product photos are CC-BY-SA. Both need
 *     attribution, so the credits file and the in-app credit line are part of
 *     the pipeline.
 *   — the search API throttles hard: page_size=50 answers 503, page_size=20 is
 *     fine, and it also answers 503 after roughly ten consecutive requests. It is
 *     a browsing endpoint, not a bulk one. So it is paged at 20, paced by
 *     default at 6s, and retried with backoff; the run is resumable per category.
 *   — the nightly exports are the real answer for a full mirror (13 GB JSONL, or
 *     7.9 GB Parquet for the food split, best read with DuckDB). That is the
 *     next step, and this script is deliberately shaped so it can be swapped
 *     for a dump reader without touching the analysis.
 *
 * Usage:
 *   node scripts/fetch-market.mjs --per-category=2      # 2 pages × 20, every category
 *   node scripts/fetch-market.mjs --category=biscuits --per-category=6
 *   node scripts/fetch-market.mjs --popular=5           # optional popularity sample
 *   node scripts/fetch-market.mjs --rebuild             # re-derive the baseline only
 */

import { readFile, writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT_DIR = path.join(HERE, "..", "07_LANDING", "web", "public", "data", "market");
const PRODUCTS_PATH = path.join(OUT_DIR, "india-products.json");
const BASELINE_PATH = path.join(OUT_DIR, "baseline.json");
const CATALOGUE_PATH = path.join(OUT_DIR, "market-catalogue.json");
const CREDITS_PATH = path.join(OUT_DIR, "CREDITS.md");
const FRAME_PATH = path.join(HERE, "market-categories.json");

const UA = "PackWise-SIH26236/0.1 (https://github.com/Nupoor-Deshpande01/SIH26236; SIH prototype)";
const ENDPOINT = "https://world.openfoodfacts.org/api/v2/search";
const PAGE_SIZE = 20; // 50 answers 503; this is the largest size the endpoint serves
const FIELDS = [
  "code",
  "product_name",
  "brands",
  "categories_tags",
  "packaging_tags",
  "packaging_materials_tags",
  "packaging_shapes_tags",
  "packaging_text",
  "image_front_small_url",
  "nutriments",
  "ecoscore_grade",
].join(",");

/* ------------------------------------------------------------------ helpers */

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const num = (value) => {
  const n = Number(value);
  return Number.isFinite(n) ? Math.round(n * 100) / 100 : null;
};

const clean = (value, max = 90) => {
  const text = String(value ?? "").replace(/\s+/g, " ").trim();
  return text ? text.slice(0, max) : null;
};

/** `en:biscuits` → `biscuits` */
const bare = (tag) => String(tag ?? "").replace(/^[a-z]{2}:/, "");

/**
 * The coarsest useful bucket, mirroring the six categories the wizard already
 * uses, so a market number and an engine answer can be put side by side.
 */
const CATEGORY_RULES = [
  [/beverage|drink|juice|water|soda|tea|coffee|syrup/i, "beverage"],
  [/dairy|milk|cheese|yogurt|yoghurt|curd|butter|ghee|cream|paneer/i, "dairy"],
  [/biscuit|cookie|cake|bread|bakery|pastr|rusk|wafer|croissant/i, "bakery"],
  [/snack|chip|crisp|namkeen|mixture|papad|nut|almond|cashew|raisin|date|dried/i, "snack"],
  [/fruit|vegetable|salad|tomato|onion|potato/i, "produce"],
  [/cereal|flour|grain|rice|pasta|noodle|pulse|lentil|spice|masala|sauce|ketchup|oil|pickle|jam|honey|sugar|salt|chocolate|sweet|confection|candy/i, "grocery"],
];

function coarseGroup(tags) {
  const text = (tags ?? []).map(bare).join(" ");
  for (const [pattern, bucket] of CATEGORY_RULES) if (pattern.test(text)) return bucket;
  return "other";
}

/* -------------------------------------------------------------------- fetch */

let lastCall = 0;

/** One page, paced and retried — a 503 here is throttling, not an outage. */
async function page(filters, pageNumber, paceMs, attempt = 1) {
  const wait = paceMs - (Date.now() - lastCall);
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();

  const url = `${ENDPOINT}?${new URLSearchParams({
    ...filters,
    fields: FIELDS,
    page_size: String(PAGE_SIZE),
    page: String(pageNumber),
  })}`;

  let response;
  try {
    response = await fetch(url, {
      headers: { "user-agent": UA, accept: "application/json" },
      signal: AbortSignal.timeout(60_000),
    });
  } catch (error) {
    if (attempt <= 3) {
      await sleep(10_000 * attempt);
      return page(filters, pageNumber, paceMs, attempt + 1);
    }
    throw new Error(`${error.message}`);
  }

  const body = response.ok ? await response.text() : "";
  if (!body.startsWith("{")) {
    if (attempt <= 3) {
      await sleep(10_000 * attempt);
      return page(filters, pageNumber, paceMs, attempt + 1);
    }
    throw new Error(response.ok ? "throttled (non-JSON body)" : `HTTP ${response.status}`);
  }
  return JSON.parse(body);
}

/** Keep only what the app can defend using, and keep the file small. */
function pick(product, via) {
  const nutrition = product.nutriments ?? {};
  const tags = product.categories_tags ?? [];
  return {
    code: String(product.code ?? ""),
    name: clean(product.product_name),
    brand: clean(product.brands),
    /** Most specific category last in Open Food Facts' ordering. */
    category: tags.length ? bare(tags[tags.length - 1]) : null,
    categoryLabel: tags.length
      ? bare(tags[tags.length - 1]).replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())
      : null,
    group: coarseGroup(tags),
    image: product.image_front_small_url ?? null,
    pack: {
      materials: (product.packaging_materials_tags ?? []).map(bare),
      shapes: (product.packaging_shapes_tags ?? []).map(bare),
      tags: (product.packaging_tags ?? []).map(bare),
      text: clean(product.packaging_text, 240),
    },
    /** Label nutrition: fat is an engine input, the rest is context. */
    nutrition: {
      fat: num(nutrition.fat_100g),
      energyKcal: num(nutrition["energy-kcal_100g"]),
      protein: num(nutrition.proteins_100g),
      sugars: num(nutrition.sugars_100g),
      salt: num(nutrition.salt_100g),
      carbohydrates: num(nutrition.carbohydrates_100g),
    },
    ecoGrade: clean(product.ecoscore_grade, 3),
    /** Which query found it — the baseline only trusts the stratified ones. */
    via,
  };
}

/** A record with no barcode or no name cannot be shown or traced. */
const keep = (record) => Boolean(record.code && record.name);

/* ------------------------------------------------------- dump-row mapping */

/* The nightly Parquet dump has the same facts as the API in different shapes:
   names are multilingual arrays, nutrients are scalar columns (pivoted in the
   extract SQL), and images are a table of {key, imgid, rev} rather than ready
   URLs. These helpers adapt that shape. */

/** Open Food Facts shards long barcodes 3/3/3/rest; shorter ones stay flat. */
const barcodePath = (code) =>
  code.length > 9
    ? `${code.slice(0, 3)}/${code.slice(3, 6)}/${code.slice(6, 9)}/${code.slice(9)}`
    : code;

/** Pick a usable name out of the multilingual array: main, English, Hindi, any. */
function dumpName(entries) {
  if (!Array.isArray(entries)) return clean(entries);
  const byLang = new Map(entries.map((entry) => [entry.lang, entry.text]));
  return clean(
    byLang.get("main") ?? byLang.get("en") ?? byLang.get("hi") ??
      entries.find((entry) => entry.text?.trim())?.text,
  );
}

/**
 * The front-of-pack photo URL, rebuilt from the image table. `rev` is required:
 * without it the URL 404s (verified), and a photo URL that 404s is worse than
 * none, because Thumb would fall back to a letter tile on a dead link.
 */
function frontImage(product) {
  const images = product.images ?? [];
  const front =
    images.find((image) => image.key === "front_en" && image.rev != null) ??
    images.find((image) => /^front/.test(image.key) && image.rev != null);
  if (!front) return null;
  return (
    `https://images.openfoodfacts.org/images/products/${barcodePath(product.code)}/` +
    `${front.key}.${front.rev}.200.jpg`
  );
}

/** A dump row → the same record shape the API path produces. */
function pickDump(product, frame) {
  const tags = product.categories_tags ?? [];
  /** The frame decides which stratified bucket a product counts towards. */
  const frameEntry = frame.categories.find((entry) => tags.includes(`en:${entry.tag}`));
  const packagings = product.packagings ?? [];
  return {
    code: String(product.code ?? ""),
    name: dumpName(product.product_name) ?? clean(product.generic_name && Array.isArray(product.generic_name)
      ? product.generic_name.map((entry) => entry.text).join(" ")
      : product.generic_name),
    brand: clean(product.brands),
    quantity: clean(product.quantity, 40),
    category: tags.length ? bare(tags[tags.length - 1]) : null,
    categoryLabel: tags.length
      ? bare(tags[tags.length - 1]).replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())
      : null,
    group: coarseGroup(tags),
    image: frontImage(product),
    pack: {
      materials: packagings.map((part) => bare(part.material)).filter(Boolean),
      shapes: packagings.map((part) => bare(part.shape)).filter(Boolean),
      tags: (product.packaging_tags ?? []).map(bare),
      text: clean(product.packaging_text, 160),
    },
    nutrition: {
      fat: num(product.fat_100g),
      energyKcal: num(product.energy_kcal_100g),
      protein: num(product.proteins_100g),
      sugars: num(product.sugars_100g),
      salt: num(product.salt_100g),
      carbohydrates: num(product.carbohydrates_100g),
    },
    ecoGrade: clean(product.environmental_score_grade, 3),
    /** How many times the barcode was scanned — the closest thing to a proxy
        for "actually on shelves". Only used to order the UI catalogue. */
    scans: Number(product.unique_scans_n) || 0,
    /** Stratified bucket, or "other" when no frame category matched. */
    via: frameEntry ? `category:${frameEntry.tag}` : "other",
  };
}

/** A dump record must have a photo or packaging facts — a bare name is not a showcase. */
const keepDump = (record) =>
  Boolean(record.code && record.name && (record.image || record.pack.materials.length || record.pack.shapes.length));

/* ---------------------------------------------------------------- baseline */

const tally = (list) => {
  const counts = new Map();
  for (const key of list) if (key) counts.set(key, (counts.get(key) ?? 0) + 1);
  return [...counts].sort((a, b) => b[1] - a[1]);
};

const median = (values) => {
  const sorted = values.filter((v) => v != null).sort((a, b) => a - b);
  if (!sorted.length) return null;
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2
    ? sorted[mid]
    : Math.round(((sorted[mid - 1] + sorted[mid]) / 2) * 100) / 100;
};

/**
 * The baseline: for each category, what Indian packs are actually made of. It is
 * what lets the app answer "we recommend X" with "and the market for this
 * category is mostly Y" — either confirmation, or a finding worth explaining.
 * The popularity sample is excluded here: it was never a fair sample.
 */
export function deriveBaseline(products, frame) {
  const stratified = products.filter((product) => product.via?.startsWith("category:"));
  const byTag = new Map();
  for (const product of stratified) {
    const tag = product.via.slice("category:".length);
    if (!byTag.has(tag)) byTag.set(tag, []);
    byTag.get(tag).push(product);
  }

  const categories = frame.categories.map((entry) => {
    const rows = byTag.get(entry.tag) ?? [];
    return {
      tag: entry.tag,
      label: entry.label,
      group: entry.group,
      products: rows.length,
      withPackagingData: rows.filter((r) => r.pack.materials.length || r.pack.shapes.length).length,
      materials: tally(rows.flatMap((r) => r.pack.materials)).slice(0, 8),
      shapes: tally(rows.flatMap((r) => r.pack.shapes)).slice(0, 8),
      ecoGrades: tally(rows.map((r) => r.ecoGrade)),
      typicalFatPct: median(rows.map((r) => r.nutrition.fat)),
      typicalEnergyKcal: median(rows.map((r) => r.nutrition.energyKcal)),
    };
  });

  return {
    generated: new Date().toISOString(),
    country: "en:india",
    source: {
      name: "Open Food Facts",
      url: "https://world.openfoodfacts.org",
      dataLicense: "ODbL 1.0 (database), DbCL (contents)",
      imageLicense: "CC-BY-SA",
      attribution:
        "Contains data from Open Food Facts, available under the Open Database License.",
    },
    sample: {
      design:
        "one category at a time (results within a category are ordered by scan popularity, so each category is a popularity sample of that category, not a random one)",
      categories: frame.categories.length,
      products: stratified.length,
    },
    coverage: {
      products: stratified.length,
      withImage: stratified.filter((p) => p.image).length,
      withPackagingMaterial: stratified.filter((p) => p.pack.materials.length).length,
      withPackagingShape: stratified.filter((p) => p.pack.shapes.length).length,
      withEcoGrade: stratified.filter((p) => p.ecoGrade).length,
    },
    totals: {
      materials: tally(stratified.flatMap((p) => p.pack.materials)).slice(0, 20),
      shapes: tally(stratified.flatMap((p) => p.pack.shapes)).slice(0, 20),
      ecoGrades: tally(stratified.map((p) => p.ecoGrade)),
      typicalFatPct: median(stratified.map((p) => p.nutrition.fat)),
    },
    categories,
  };
}

/* -------------------------------------------------------------------- main */

const argv = process.argv.slice(2);
const flag = (name, fallback) => {
  const hit = argv.find((arg) => arg.startsWith(`--${name}=`));
  return hit ? hit.slice(name.length + 3) : fallback;
};
const numericFlag = (name, fallback) => {
  const value = Number(flag(name, fallback));
  return Number.isFinite(value) ? value : fallback;
};

const PACE = numericFlag("pace", 6000);
const PER_CATEGORY = numericFlag("per-category", argv.includes("--per-category") ? 2 : 0);
const POPULAR = numericFlag("popular", 0);
const ONLY = flag("category", null);
/** --from=<ndjson>: derive from the bulk dump instead of paging the API. */
const FROM = flag("from", null);

const frame = JSON.parse(await readFile(FRAME_PATH, "utf8"));
await mkdir(OUT_DIR, { recursive: true });

const previous = await readFile(PRODUCTS_PATH, "utf8")
  .then((text) => JSON.parse(text))
  .catch(() => ({ products: [] }));

/** Resume points per query, e.g. { "category:biscuits": 2, popular: 5 }. */
const state = previous.state ?? (previous.pages ? { popular: previous.pages } : {});
const byCode = new Map((previous.products ?? []).map((p) => [p.code, p]));

/** Pull up to `pages` pages for one query, recording where we stopped. */
async function pull(via, filters, pages) {
  if (pages <= 0) return 0;
  let added = 0;
  let pageNumber = (state[via] ?? 0) + 1;

  for (let i = 0; i < pages; i += 1, pageNumber += 1) {
    let body;
    try {
      body = await page(filters, pageNumber, PACE);
      state[via] = pageNumber;
    } catch (error) {
      console.warn(`  ${via} stopped at page ${pageNumber}: ${error.message}`);
      break;
    }
    const rows = (body.products ?? []).map((p) => pick(p, via)).filter(keep);
    for (const row of rows) if (!byCode.has(row.code)) { byCode.set(row.code, row); added += 1; }
    console.log(`  ${via.padEnd(24)} page ${String(pageNumber).padStart(2)} · +${rows.length} · total ${byCode.size}`);
    if (!rows.length || pageNumber * PAGE_SIZE >= (body.count ?? 0)) break;
  }
  return added;
}

let mode = "api-stratified";

if (FROM) {
  // The dump is the full population, so it replaces whatever the API paged in
  // rather than merging with it — fresher and denser per product.
  mode = "bulk-dump";
  const raw = await readFile(FROM, "utf8");
  const rows = raw.split("\n").filter(Boolean);
  let kept = 0;
  for (const line of rows) {
    const record = pickDump(JSON.parse(line), frame);
    if (!keepDump(record)) continue;
    byCode.set(record.code, record);
    kept += 1;
  }
  console.log(`dump: ${rows.length} rows → ${kept} products kept`);
} else if (!argv.includes("--rebuild")) {
  const targets = ONLY
    ? frame.categories.filter((entry) => entry.tag === ONLY)
    : frame.categories;
  if (!targets.length) throw new Error(`no category matches --category=${ONLY}`);

  for (const entry of targets) {
    await pull(
      `category:${entry.tag}`,
      { countries_tags_en: "india", categories_tags_en: entry.tag },
      PER_CATEGORY,
    );
  }
  if (POPULAR) await pull("popular", { countries_tags_en: "india" }, POPULAR);
}

const products = [...byCode.values()].sort((a, b) => a.code.localeCompare(b.code));
const baseline = deriveBaseline(products, frame);
baseline.sample.mode = mode;

const credits = `# Market catalogue credits

Generated by \`scripts/fetch-market.mjs\` — do not edit by hand.

- **Data:** Open Food Facts — <https://world.openfoodfacts.org>
  Database under the **Open Database License (ODbL 1.0)**, individual contents
  under the **Database Contents License (DbCL)**.
- **Product photographs:** contributed to Open Food Facts under **CC-BY-SA**.
  They are served from \`images.openfoodfacts.org\` and are not redistributed by
  this repository.
- **Required attribution:** "Contains data from Open Food Facts, available under
  the Open Database License." Any screen showing these products must carry it
  with a link (implemented on \`/dashboard/market\`).
- **Share-alike:** an adapted version of this database, if published, must also
  be offered under the ODbL.
- **Sampling:** ${
  mode === "bulk-dump"
    ? "the full Indian slice of the nightly product dump (openfoodfacts/product-database Parquet, filtered to countries_tags en:india); per-category numbers count the products whose categories match scripts/market-categories.json"
    : "one category at a time from scripts/market-categories.json, 20 products per request. Results within a category are ordered by scan popularity."
}
- **Derived files are ODbL too:** india-products.json and baseline.json are
  adaptations of the Open Food Facts database; if you publish them, publish them
  under the ODbL with this attribution.

Products in this file: ${products.length}
`;

await writeFile(
  PRODUCTS_PATH,
  `${JSON.stringify({ generated: new Date().toISOString(), mode, state, products }, null, 0)}\n`,
);
await writeFile(BASELINE_PATH, `${JSON.stringify(baseline, null, 2)}\n`);
await writeFile(CREDITS_PATH, credits);

/* The UI catalogue: for each frame category, the most recognised products that
   actually carry a photo, plus the baseline numbers beside them. Split from
   india-products.json so the browser fetches a few hundred kilobytes instead of
   the whole 15k-row dataset. */
const PER_CATEGORY_SHOWCASE = 24;
const catalogue = {
  generated: baseline.generated,
  attribution: baseline.source.attribution,
  sourceUrl: baseline.source.url,
  imageLicense: baseline.source.imageLicense,
  dataLicense: baseline.source.dataLicense,
  totals: {
    products: baseline.coverage.products,
    withImage: baseline.coverage.withImage,
    withPackagingMaterial: baseline.coverage.withPackagingMaterial,
  },
  categories: baseline.categories.map((category) => ({
    tag: category.tag,
    label: category.label,
    group: category.group,
    products: category.products,
    withPackagingData: category.withPackagingData,
    materials: category.materials,
    shapes: category.shapes,
    typicalFatPct: category.typicalFatPct,
    items: products
      .filter((p) => p.via === `category:${category.tag}` && p.image)
      .sort((a, b) => b.scans - a.scans)
      .slice(0, PER_CATEGORY_SHOWCASE)
      .map((p) => ({
        code: p.code,
        name: p.name,
        brand: p.brand,
        image: p.image,
        materials: p.pack.materials.slice(0, 4),
        shapes: p.pack.shapes.slice(0, 3),
        ecoGrade: p.ecoGrade,
        scans: p.scans,
      })),
  })),
};
await writeFile(CATALOGUE_PATH, `${JSON.stringify(catalogue)}\n`);

console.log(`\nwrote ${products.length} products → public/data/market/india-products.json`);
console.log(
  `stratified sample: ${baseline.sample.products} products across ${baseline.sample.categories} categories`,
);
console.log(
  `coverage: images ${baseline.coverage.withImage} · pack materials ${baseline.coverage.withPackagingMaterial}` +
    ` · pack shapes ${baseline.coverage.withPackagingShape} · eco-grade ${baseline.coverage.withEcoGrade}`,
);
for (const category of baseline.categories) {
  const top = category.materials[0]?.[0] ?? "—";
  const shape = category.shapes[0]?.[0] ?? "—";
  console.log(
    `  ${category.label.padEnd(26)} n=${String(category.products).padStart(3)}` +
      ` · pack ${String(category.withPackagingData).padStart(3)}` +
      ` · ${top.padEnd(22)} · ${shape}`,
  );
}

const empty = baseline.categories.filter((c) => c.products === 0);
if (empty.length) {
  console.log(`\n${empty.length} categories returned nothing — check the tag spelling:`);
  for (const category of empty) console.log(`  ${category.tag}`);
}

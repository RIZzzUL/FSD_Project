#!/usr/bin/env node
/**
 * scripts/resolve-images.mjs — turn product NAMES into image URLs, in bulk.
 *
 * The problem this solves: the catalogue is meant to hold hundreds or thousands
 * of foods and packaging structures. Downloading one photograph per item is not
 * a plan — it does not scale, it bloats the repo, and every new row needs a
 * human. So nothing is downloaded and no bytes are stored here. Instead we ask
 * the Wikimedia API for the lead photo of each item's article and record the
 * URL it hands back. The catalogue then scales by appending a line to
 * scripts/image-queries.json: a thousand new foods cost about twenty batched
 * requests and about ten kilobytes of JSON.
 *
 * How it stays polite and cheap:
 *   — titles are looked up 50 at a time (`titles=A|B|C`), not one request each
 *   — at most one request per second, with retries and Retry-After support
 *   — misses fall back to a single search request each
 *   — licence and author come from Commons extmetadata, so attribution is
 *     generated rather than remembered
 *
 * Outputs (both committed, both regenerable):
 *   07_LANDING/web/public/data/image-manifest.json   key → { src, license, … }
 *   07_LANDING/web/public/data/IMAGE-CREDITS.md      human-readable attribution
 *
 * Usage (from the repo root or anywhere — paths are resolved from this file):
 *   node scripts/resolve-images.mjs                 # resolve everything missing
 *   node scripts/resolve-images.mjs --only=JACKFRUIT
 *   node scripts/resolve-images.mjs --refresh       # re-resolve every entry
 *   node scripts/resolve-images.mjs --width=512 --dry
 *
 * Licensing: Wikipedia lead images are overwhelmingly public domain, CC0,
 * CC-BY or CC-BY-SA. We do not redistribute the files — the app links to them
 * and shows the credit — and the licence of every resolved file is recorded in
 * the manifest and the credits file.
 */

import { readFile, writeFile, mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WEB = path.join(HERE, "..", "07_LANDING", "web");
const OUT_DIR = path.join(WEB, "public", "data");
const MANIFEST_PATH = path.join(OUT_DIR, "image-manifest.json");
const CREDITS_PATH = path.join(OUT_DIR, "IMAGE-CREDITS.md");
const QUERIES_PATH = path.join(HERE, "image-queries.json");

const UA =
  "PackWise-SIH26236/0.1 (https://github.com/Nupoor-Deshpande01/SIH26236; SIH prototype)";
const API_EN = "https://en.wikipedia.org/w/api.php";
const API_COMMONS = "https://commons.wikimedia.org/w/api.php";
const BATCH = 50;
const THROTTLE_MS = 1100;
const MAX_RETRIES = 3;

/** Files that are pictures of products, not pictures of diagrams. */
const PHOTO_EXT = /\.(jpe?g|png|webp)$/i;
const REJECT_TITLE =
  /\b(map|maps|diagram|chart|graph|logo|icon|flag|coat of arms|stamp|poster|screenshot|graph)\b/i;

/* ---------------------------------------------------------------- utilities */

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function chunk(list, size) {
  const out = [];
  for (let i = 0; i < list.length; i += size) out.push(list.slice(i, i + size));
  return out;
}

const stripHtml = (value) =>
  String(value ?? "")
    .replace(/<[^>]*>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&quot;/g, '"')
    .replace(/&#0?39;/g, "'")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/\s+/g, " ")
    .trim();

/**
 * The URL exactly as the API issued it, minus the tracking query it appends.
 *
 * Do NOT hand-write the width. Wikimedia snaps `pithumbsize` to its own
 * thumbnail buckets (160 → 250px, 320 → 330px, 512 → 960px) and answers 400 for
 * any width it did not hand out — which is how an earlier version of this
 * script wrote a manifest full of broken URLs. Ask for the size you want, store
 * the answer verbatim.
 */
function asIssued(source) {
  const url = new URL(source);
  url.search = "";
  return url.toString();
}

/** The pixel width the API chose, e.g. 250 for "/250px-Name.jpg". */
const issuedWidth = (source) =>
  Number(new URL(source).pathname.match(/\/(\d+)px-/)?.[1] ?? 0) || null;

let lastCall = 0;

/** Throttled, retrying GET against a MediaWiki action API. */
async function api(endpoint, params, attempt = 1) {
  const wait = THROTTLE_MS - (Date.now() - lastCall);
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();

  const url = `${endpoint}?${new URLSearchParams({ ...params, format: "json", formatversion: "2" })}`;
  let response;
  try {
    response = await fetch(url, {
      headers: { "user-agent": UA, accept: "application/json" },
      signal: AbortSignal.timeout(25_000),
    });
  } catch (error) {
    if (attempt <= MAX_RETRIES) {
      await sleep(1500 * attempt);
      return api(endpoint, params, attempt + 1);
    }
    throw new Error(`${endpoint}: ${error.message}`);
  }

  if (response.status === 429 || response.status === 503) {
    if (attempt <= MAX_RETRIES) {
      const retryAfter = Number(response.headers.get("retry-after") ?? 5);
      await sleep(Math.min(retryAfter, 30) * 1000);
      return api(endpoint, params, attempt + 1);
    }
  }
  if (!response.ok) throw new Error(`${endpoint} → HTTP ${response.status}`);

  const body = await response.json();
  if (body.error) throw new Error(`${endpoint} → ${body.error.code}: ${body.error.info}`);
  return body;
}

/* ------------------------------------------------------------ lookup passes */

/**
 * Batched article lookup: one request per 50 names. MediaWiki answers with the
 * titles it normalised and redirected, so we walk those chains back to the name
 * we asked about.
 */
async function lookupTitles(entries, width) {
  const found = new Map();
  for (const batch of chunk(entries, BATCH)) {
    const data = await api(API_EN, {
      action: "query",
      prop: "pageimages",
      piprop: "thumbnail|name",
      pithumbsize: String(width),
      redirects: "1",
      titles: batch.map((entry) => entry.title).join("|"),
    });
    const query = data.query ?? {};
    const normalised = new Map((query.normalized ?? []).map((n) => [n.from, n.to]));
    const redirected = new Map((query.redirects ?? []).map((r) => [r.from, r.to]));
    const pages = new Map((query.pages ?? []).map((page) => [page.title, page]));

    for (const entry of batch) {
      const once = normalised.get(entry.title) ?? entry.title;
      const twice = redirected.get(once) ?? once;
      const page = pages.get(twice) ?? pages.get(once);
      const thumb = page?.thumbnail?.source;
      if (!thumb) continue;
      found.set(entry.key, {
        title: page.title,
        src: asIssued(thumb),
        px: issuedWidth(thumb),
        width: page.thumbnail.width,
        height: page.thumbnail.height,
        file: page.pageimage ?? null,
        via: "article",
      });
    }
  }
  return found;
}

/** Single search request per miss — "murukku snack" finds the article "Murukku". */
async function lookupSearch(query, width) {
  const data = await api(API_EN, {
    action: "query",
    generator: "search",
    gsrsearch: query,
    gsrlimit: "3",
    gsrnamespace: "0",
    prop: "pageimages",
    piprop: "thumbnail|name",
    pithumbsize: String(width),
  });
  // Three candidates come back; take the best-ranked one that is actually a
  // photograph of something (an article's lead image is often a diagram).
  const pages = (data.query?.pages ?? [])
    .filter(
      (page) =>
        page.thumbnail?.source &&
        PHOTO_EXT.test(page.pageimage ?? "") &&
        !REJECT_TITLE.test(page.title ?? ""),
    )
    .sort((a, b) => (a.index ?? 9) - (b.index ?? 9));
  const page = pages[0];
  if (!page) return null;
  return {
    title: page.title,
    src: asIssued(page.thumbnail.source),
    px: issuedWidth(page.thumbnail.source),
    width: page.thumbnail.width,
    height: page.thumbnail.height,
    file: page.pageimage ?? null,
    via: "search",
  };
}

/** Batched licence/author pass over Commons, one request per 50 files. */
async function lookupCredits(files) {
  const credits = new Map();
  for (const batch of chunk(files, BATCH)) {
    const data = await api(API_COMMONS, {
      action: "query",
      prop: "imageinfo",
      iiprop: "extmetadata|url",
      titles: batch.map((file) => `File:${file}`).join("|"),
    });
    const query = data.query ?? {};
    const normalised = new Map((query.normalized ?? []).map((n) => [n.from, n.to]));
    for (const page of query.pages ?? []) {
      const info = page.imageinfo?.[0];
      if (!info) continue;
      const meta = info.extmetadata ?? {};
      const name = page.title.replace(/^File:/, "");
      credits.set(name, {
        license: stripHtml(meta.LicenseShortName?.value) || "see Commons page",
        artist: stripHtml(meta.Artist?.value) || null,
        commons: info.descriptionurl ?? null,
      });
    }
    // Anything the API renamed on the way (underscores, capitalisation).
    for (const [from, to] of normalised) {
      const hit = credits.get(to.replace(/^File:/, ""));
      if (hit) credits.set(from.replace(/^File:/, ""), hit);
    }
  }
  return credits;
}

/* -------------------------------------------------------------------- main */

const argv = process.argv.slice(2);
const flag = (name, fallback) => {
  const hit = argv.find((arg) => arg.startsWith(`--${name}=`));
  return hit ? hit.slice(name.length + 3) : fallback;
};
const DRY = argv.includes("--dry");
const REFRESH = argv.includes("--refresh");
const ONLY = flag("only", null);
// Asked of the API as `pithumbsize`; it may answer with a larger bucket width,
// and 160 (→ 250px) is plenty for the 36–56px tiles the dashboard draws.
const WIDTH = Number(flag("width", 160));

const queries = JSON.parse(await readFile(QUERIES_PATH, "utf8"));

const entries = [];
for (const [group, table] of [
  ["commodity", queries.commodities ?? {}],
  ["material", queries.materials ?? {}],
]) {
  for (const [id, value] of Object.entries(table)) {
    if (id.startsWith("_")) continue;
    const spec = typeof value === "string" ? { title: value } : value;
    const title = spec.title ?? null;
    const search = spec.q ?? spec.search ?? null;
    entries.push({
      key: `${group}:${id}`,
      id,
      group,
      title,
      search,
      /** Echoed into the manifest, so editing a lookup re-runs it. */
      spec: title ? (search ? `${title} | ${search}` : title) : `?${search ?? id}`,
    });
  }
}

const previous = DRY
  ? { entries: {} }
  : await readFile(MANIFEST_PATH, "utf8")
      .then((text) => JSON.parse(text))
      .catch(() => ({ entries: {} }));

const wanted = entries.filter((entry) => {
  if (ONLY && !entry.key.includes(ONLY)) return false;
  if (REFRESH) return true;
  // Skip only what is already resolved — and re-resolve when the lookup text
  // changed, so fixing a bad query in image-queries.json takes effect.
  return previous.entries?.[entry.key]?.query !== entry.spec;
});

console.log(
  `image resolver — ${entries.length} entries in image-queries.json, ` +
    `${wanted.length} to resolve, ${entries.length - wanted.length} already resolved`,
);

/* Pass 1 — batched article titles. */
const resolved = new Map();
const byTitle = wanted.filter((entry) => entry.title || !entry.search);
for (const entry of byTitle) entry.title ??= entry.id.replace(/_/g, " ");

const article = await lookupTitles(
  byTitle.map((entry) => ({ key: entry.key, title: entry.title })),
  WIDTH,
);
for (const [key, hit] of article) resolved.set(key, hit);
console.log(`  article lookup    : ${resolved.size}/${byTitle.length} hits`);

/* Quality guard — a diagram is not a photo of the product. A rejected title
   hit is not a dead end: it falls through to the search pass below. */
const isBadPhoto = (hit) =>
  Boolean(
    (hit.file && !PHOTO_EXT.test(hit.file)) || REJECT_TITLE.test(hit.title ?? ""),
  );
const rejected = [];
for (const [key, hit] of article) {
  if (isBadPhoto(hit)) {
    rejected.push(key);
    resolved.delete(key);
  }
}
if (rejected.length) {
  console.log(`  diagram guard     : ${rejected.length} title hits rejected`);
}

/* Pass 2 — search for everything still missing (or search-first entries). */
const stillOpen = wanted.filter((entry) => !resolved.has(entry.key));
let searched = 0;
for (const entry of stillOpen) {
  const query = entry.search ?? entry.title ?? entry.id.replace(/_/g, " ");
  const hit = await lookupSearch(query, WIDTH).catch((error) => {
    console.warn(`  search failed for ${entry.key}: ${error.message}`);
    return null;
  });
  if (hit) {
    resolved.set(entry.key, hit);
    searched += 1;
  }
}
console.log(`  search fallback   : ${searched}/${stillOpen.length} hits`);

/* Final guard — the search pass can land on a diagram too. */
for (const [key, hit] of resolved) {
  if (isBadPhoto(hit)) {
    console.log(`  skipped ${key} (${hit.title} → ${hit.file ?? "no file"})`);
    resolved.delete(key);
  }
}

/* Pass 3 — licences and authors, batched. */
const credits = await lookupCredits(
  [...new Set([...resolved.values()].map((hit) => hit.file).filter(Boolean))],
);
console.log(`  credit lookup     : ${credits.size} files described`);

/* Merge, so a partial run never drops what a previous run resolved. */
const merged = { ...(previous.entries ?? {}) };
for (const [key, hit] of [...resolved].sort(([a], [b]) => a.localeCompare(b))) {
  const credit = hit.file ? credits.get(hit.file) : null;
  const entry = entries.find((candidate) => candidate.key === key);
  merged[key] = {
    src: hit.src,
    px: hit.px,
    query: entry?.spec ?? null,
    page: hit.group === "material" ? null : `https://en.wikipedia.org/wiki/${encodeURIComponent(hit.title.replace(/ /g, "_"))}`,
    article: hit.title,
    file: hit.file,
    via: hit.via,
    ...(credit?.license ? { license: credit.license } : {}),
    ...(credit?.artist ? { artist: credit.artist } : {}),
    ...(credit?.commons ? { commons: credit.commons } : {}),
  };
}

const manifest = {
  generated: new Date().toISOString(),
  source: "Wikipedia / Wikimedia Commons — see IMAGE-CREDITS.md for per-file attribution",
  requestedPx: WIDTH,
  count: Object.keys(merged).length,
  entries: Object.fromEntries(
    Object.entries(merged).sort(([a], [b]) => a.localeCompare(b)),
  ),
};

const byLicense = new Map();
const lines = [
  "# Product photo credits",
  "",
  "Generated by `scripts/resolve-images.mjs` — do not edit by hand; re-run it",
  "after adding entries to `scripts/image-queries.json`.",
  "",
  "Every image below is served by Wikimedia at display time. The app links to",
  "it and does not redistribute the file. Licences are as reported by Commons",
  "and may require attribution when a photo is reused.",
  "",
  "| key | article | file | licence | author |",
  "| --- | --- | --- | --- | --- |",
];
for (const [key, entry] of Object.entries(manifest.entries)) {
  byLicense.set(entry.license ?? "unknown", (byLicense.get(entry.license ?? "unknown") ?? 0) + 1);
  const link = entry.commons ? `[file](${entry.commons})` : entry.file ?? "—";
  lines.push(
    `| \`${key}\` | ${entry.article ?? "—"} | ${link} | ${entry.license ?? "—"} | ${entry.artist ?? "—"} |`,
  );
}
lines.push("", "## Licence summary", "");
for (const [license, count] of [...byLicense].sort((a, b) => b[1] - a[1])) {
  lines.push(`- ${license}: ${count}`);
}
lines.push("");

if (DRY) {
  console.log(`\n--dry: would write ${manifest.count} entries`);
  console.log(
    JSON.stringify(Object.entries(manifest.entries).slice(0, 5), null, 2),
  );
} else {
  await mkdir(OUT_DIR, { recursive: true });
  await writeFile(MANIFEST_PATH, `${JSON.stringify(manifest, null, 2)}\n`);
  await writeFile(CREDITS_PATH, `${lines.join("\n")}`);
  console.log(
    `\nwrote ${manifest.count} entries → ${path.relative(process.cwd(), MANIFEST_PATH)}`,
  );
  console.log(`wrote credits → ${path.relative(process.cwd(), CREDITS_PATH)}`);
}

/* Verification — a manifest full of URLs that do not load is worse than an
   empty one, so `--verify` actually fetches every entry. */
if (argv.includes("--verify")) {
  const keys = Object.keys(manifest.entries);
  const broken = [];
  let cursor = 0;
  const worker = async () => {
    while (cursor < keys.length) {
      const key = keys[cursor++];
      try {
        const response = await fetch(manifest.entries[key].src, {
          headers: { "user-agent": UA },
          signal: AbortSignal.timeout(20_000),
        });
        await response.body?.cancel();
        if (!response.ok) broken.push([key, `HTTP ${response.status}`]);
      } catch (error) {
        broken.push([key, error.message]);
      }
    }
  };
  await Promise.all(Array.from({ length: 4 }, worker));
  console.log(
    `  verify            : ${keys.length - broken.length}/${keys.length} images load`,
  );
  for (const [key, why] of broken.slice(0, 20)) console.log(`    ${key}: ${why}`);
  if (broken.length > 20) console.log(`    … and ${broken.length - 20} more`);
}

const missing = entries.filter(
  (entry) => !manifest.entries[entry.key] && !resolved.has(entry.key),
);
if (missing.length) {
  console.log(
    `\n${missing.length} entr${missing.length === 1 ? "y" : "ies"} still have no photo — ` +
      `give each a better title or a "q" search hint in image-queries.json:`,
  );
  for (const entry of missing.slice(0, 25)) console.log(`  ${entry.key}`);
  if (missing.length > 25) console.log(`  … and ${missing.length - 25} more`);
}

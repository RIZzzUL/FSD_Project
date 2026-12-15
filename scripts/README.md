# scripts

Two ways a product photo gets onto the screen. They are complementary, not
competing: one is for the small set of items we want to look at by eye, the
other is for a catalogue that is meant to reach hundreds or thousands of items.

## 1. Curated files — `fetch-images.sh`

Downloads one photograph per seeded item from the Wikipedia REST API into
`07_LANDING/web/public/images/` and writes `public/images/CREDITS.md`. Idempotent:
it skips files that already exist, so re-running it only fills gaps.

```bash
bash scripts/fetch-images.sh
```

Use this for the handful of items a demo leans on, where the photo has been
looked at and approved. It does not scale — every item is a file in the repo, a
line in a manifest, and a manual check — which is exactly why it is no longer the
main path.

## 2. Resolved URLs — `resolve-images.mjs`

Turns *names* into image URLs in batches over the MediaWiki API. No files are
downloaded and no bytes are committed: the catalogue grows by appending a line to
`image-queries.json`, and the resolver records the URL, the article, the licence
and the author.

```bash
node scripts/resolve-images.mjs                 # resolve everything new
node scripts/resolve-images.mjs --only=JACKFRUIT
node scripts/resolve-images.mjs --refresh       # re-resolve everything
node scripts/resolve-images.mjs --width=512 --dry
```

- 50 titles per request; one request per second; retries with `Retry-After`.
- Misses fall back to a single search request, and a title that resolves to a
  diagram is rejected and retried through search.
- Output, both committed and both regenerable:
  - `07_LANDING/web/public/data/image-manifest.json` — key → URL + licence
  - `07_LANDING/web/public/data/IMAGE-CREDITS.md` — human-readable attribution
- Adding a thousand foods costs about twenty requests and roughly half a
  megabyte of JSON.

At runtime the app asks `/api/image?k=…&q=…&w=…`, which answers from the
manifest and, for a name nobody has resolved, searches Wikipedia live. The
endpoint redirects to Wikimedia rather than proxying bytes, allows no host but
Wikimedia's image hosts, and answers 204 when it has nothing — the UI then falls
back to a typographic tile, or to a drawn layer stack for materials.

## Licensing and etiquette

Wikimedia images are mostly public domain, CC0, CC-BY or CC-BY-SA; the licence of
every resolved file is recorded in the manifest and the credits file, and the app
does not redistribute any of them. Both scripts send a descriptive `User-Agent`
and stay at or below one request per second, per the Wikimedia API etiquette.

-- scripts/market-extract.sql — pull the Indian slice out of Open Food Facts.
--
-- Source: the official Open Food Facts export, converted to Parquet by Hugging
-- Face so it can be read column by column:
--   dataset  openfoodfacts/product-database   (7.31 GiB, food split, 4.8M rows)
--   license  database ODbL 1.0 / contents DbCL; product photos CC-BY-SA
--
-- Why this and not the API: Open Food Facts' search API throttles hard — 20 rows
-- per request, and roughly ten requests before it answers 503 — which makes it a
-- browsing endpoint rather than a bulk one. The same data as Parquet over HTTPS
-- gives the whole country slice in one pass, and DuckDB fetches only the columns
-- asked for, so this reads a fraction of the file.
--
-- Shape notes (the conversion is not the raw API JSON):
--   product_name   STRUCT(lang, text)[]      multilingual — Node picks the label
--   nutriments     STRUCT(name, "100g", …)[] long format, so it is pivoted here
--   images         STRUCT(key, imgid, rev)[] key is "front_en", "1", … — Node
--                                            builds the photo URL from it
--   packagings     STRUCT(material, shape, recycling, weight_measured, …)[]
--                                            the real packaging breakdown, richer
--                                            than the API's packaging_*_tags
--
-- Run:   mkdir -p /tmp/packwise && duckdb < scripts/market-extract.sql
-- Then:  node scripts/fetch-market.mjs --from=/tmp/packwise/off-india.ndjson
--
-- The extract lands in /tmp on purpose: it is a build input, not something the
-- repository should carry. What gets committed is the derived, compact output.

INSTALL httpfs;
LOAD httpfs;

SET enable_progress_bar = false;
SET threads = 4;

CREATE OR REPLACE VIEW off AS
  SELECT * FROM read_parquet(
    'https://huggingface.co/datasets/openfoodfacts/product-database/resolve/refs%2Fconvert%2Fparquet/default/food/0000.parquet'
  );

-- 1. The country slice: one row per product, with the nutrients pivoted back out
--    of the long format and the image size tables dropped.
COPY (
  WITH india AS (
    SELECT * FROM off WHERE list_contains(countries_tags, 'en:india')
  ),
  nuts AS (
    SELECT code, n.name AS name, n."100g" AS per100g
    FROM india, unnest(nutriments) AS t(n)
  ),
  per_code AS (
    SELECT
      code,
      max(per100g) FILTER (WHERE name = 'fat')           AS fat_100g,
      max(per100g) FILTER (WHERE name = 'energy-kcal')   AS energy_kcal_100g,
      max(per100g) FILTER (WHERE name = 'proteins')      AS proteins_100g,
      max(per100g) FILTER (WHERE name = 'sugars')        AS sugars_100g,
      max(per100g) FILTER (WHERE name = 'salt')          AS salt_100g,
      max(per100g) FILTER (WHERE name = 'carbohydrates') AS carbohydrates_100g
    FROM nuts
    GROUP BY code
  )
  SELECT
    i.code,
    i.product_name,
    i.generic_name,
    i.brands,
    i.quantity,
    i.categories_tags,
    i.countries_tags,
    i.packaging_tags,
    i.packaging_shapes_tags,
    i.packaging_recycling_tags,
    i.packaging_text,
    i.packagings,
    list_transform(i.images, x -> struct_pack(key := x.key, imgid := x.imgid, rev := x.rev)) AS images,
    i.environmental_score_grade,
    i.nutriscore_grade,
    i.nova_group,
    i.unique_scans_n,
    i.completeness,
    i.last_modified_t,
    p.fat_100g,
    p.energy_kcal_100g,
    p.proteins_100g,
    p.sugars_100g,
    p.salt_100g,
    p.carbohydrates_100g
  FROM india AS i
  LEFT JOIN per_code AS p USING (code)
) TO '/tmp/packwise/off-india.parquet' (FORMAT PARQUET, COMPRESSION ZSTD);

-- 2. Newline-delimited JSON for the derivation step, so the baseline is computed
--    by the same Node code whatever the source was.
COPY (SELECT * FROM '/tmp/packwise/off-india.parquet')
TO '/tmp/packwise/off-india.ndjson' (FORMAT JSON);

-- 3. What we got: the population, and how densely it is described.
SELECT
  count(*)                                                          AS india_products,
  count(*) FILTER (WHERE len(packagings) > 0)                       AS with_packagings,
  count(*) FILTER (WHERE len(images) > 0)                           AS with_images,
  count(*) FILTER (WHERE environmental_score_grade IS NOT NULL)     AS with_eco_grade,
  count(*) FILTER (WHERE fat_100g IS NOT NULL)                      AS with_fat,
  count(*) FILTER (WHERE list_contains(packaging_tags, 'en:plastic')) AS tagged_plastic
FROM '/tmp/packwise/off-india.parquet';

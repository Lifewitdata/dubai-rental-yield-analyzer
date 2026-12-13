-- 02_clean_ejari.sql
-- Rent-side cleaning for the aggregate Ejari files in data/sample/.
--
-- The segment rent figures arrive in the same community_bedrooms.csv file as
-- the segment sale figures. They are split into their own table here so the
-- yield mart is an explicit sales-to-rents join at segment grain, mirroring
-- how a raw DLD-to-Ejari pipeline would be built. No unit-level join is
-- attempted or claimed.

CREATE OR REPLACE TABLE clean_segment_rents AS
SELECT
    trim(community) AS community,
    community_slug,
    trim(code) AS bedroom_code,
    CAST(rent_median AS DOUBLE) AS rent_median_aed,
    CAST(n_rents AS BIGINT) AS rents_n,
    CAST(yield_pct AS DOUBLE) AS source_yield_pct
FROM read_csv_auto('data/sample/community_bedrooms.csv', header = true)
WHERE community IS NOT NULL AND code IS NOT NULL;

CREATE OR REPLACE TABLE clean_community_rents AS
SELECT
    trim(name) AS community,
    url,
    CAST(contracts AS BIGINT) AS rent_contracts_n,
    CAST(rent_median AS DOUBLE) AS rent_median_aed,
    CAST(yield_pct AS DOUBLE) AS source_yield_pct
FROM read_csv_auto('data/sample/rents_by_community.csv', header = true)
WHERE name IS NOT NULL AND trim(name) <> '';

CREATE OR REPLACE TABLE clean_community_yields AS
SELECT
    trim(name) AS community,
    url,
    CAST(yield_pct AS DOUBLE) AS source_yield_pct,
    CAST(segments AS BIGINT) AS yield_segments_n,
    CAST(contracts_used AS BIGINT) AS yield_rent_contracts_used_n,
    CAST(ready_sales_used AS BIGINT) AS yield_ready_sales_used_n,
    CAST(price_median AS DOUBLE) AS yield_price_median_aed
FROM read_csv_auto('data/sample/yields_by_community.csv', header = true)
WHERE name IS NOT NULL AND trim(name) <> '';

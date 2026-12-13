-- 01_clean_sales.sql
-- Sales-side cleaning for the aggregate DLD files in data/sample/.
--
-- Grain note: these inputs are cleaned aggregates published from DLD open
-- data, not row-level transactions. This layer therefore standardises names,
-- types and quality flags at segment grain. Row-level rules such as removing
-- AED 1 transfers belong to a future raw Transactions.csv pipeline and are
-- NOT claimed here.

CREATE OR REPLACE TABLE clean_community_sales AS
SELECT
    trim(name) AS community,
    slug AS community_slug,
    url,
    CAST(n AS BIGINT) AS sales_n,
    lower(trim(quality)) AS quality,
    CAST(price_median AS DOUBLE) AS price_median_aed,
    CAST(psf_median AS DOUBLE) AS psf_median_aed,
    CAST(psf_yoy AS DOUBLE) AS psf_yoy_pct,
    CAST(price_yoy AS DOUBLE) AS price_yoy_pct,
    CAST(n_yoy AS DOUBLE) AS sales_n_yoy_pct,
    CAST(offplan_share AS DOUBLE) AS offplan_share_pct,
    trim(top_area) AS top_dld_area,
    CAST(share_in_top_area AS DOUBLE) AS share_in_top_area
FROM read_csv_auto('data/sample/communities.csv', header = true)
WHERE name IS NOT NULL AND trim(name) <> '';

CREATE OR REPLACE TABLE clean_segment_sales AS
SELECT
    trim(community) AS community,
    community_slug,
    trim(code) AS bedroom_code,
    trim(label) AS bedroom_label,
    CAST(n AS BIGINT) AS sales_n,
    lower(trim(quality)) AS quality,
    CAST(price_median AS DOUBLE) AS price_median_aed,
    CAST(psf_median AS DOUBLE) AS psf_median_aed,
    CAST(sqft_median AS DOUBLE) AS sqft_median,
    url
FROM read_csv_auto('data/sample/community_bedrooms.csv', header = true)
WHERE community IS NOT NULL AND code IS NOT NULL;

CREATE OR REPLACE TABLE clean_monthly_sales AS
SELECT
    trim(community) AS community,
    community_slug,
    CAST(strptime(month, '%Y-%m') AS DATE) AS month_start,
    CAST(n AS BIGINT) AS psf_sample_n,
    CAST(median AS DOUBLE) AS psf_median_aed,
    CAST(q1 AS DOUBLE) AS psf_q1_aed,
    CAST(q3 AS DOUBLE) AS psf_q3_aed,
    CAST(price AS DOUBLE) AS price_median_aed,
    CAST(n_sales AS BIGINT) AS sales_n
FROM read_csv_auto('data/sample/community_monthly.csv', header = true)
WHERE community IS NOT NULL AND month IS NOT NULL;

CREATE OR REPLACE TABLE clean_market_bedrooms AS
SELECT
    trim(code) AS bedroom_code,
    trim(label) AS bedroom_label,
    CAST(n AS BIGINT) AS sales_n,
    lower(trim(quality)) AS quality,
    CAST(price_median AS DOUBLE) AS price_median_aed,
    CAST(psf_median AS DOUBLE) AS psf_median_aed,
    CAST(sqft_median AS DOUBLE) AS sqft_median,
    CAST(rent_median AS DOUBLE) AS rent_median_aed,
    CAST(n_rents AS BIGINT) AS rents_n,
    CAST(yield_pct AS DOUBLE) AS source_yield_pct
FROM read_csv_auto('data/sample/market_bedrooms.csv', header = true);

CREATE OR REPLACE TABLE clean_projects AS
SELECT
    CAST(pn AS BIGINT) AS project_number,
    trim(name) AS project_name,
    slug AS project_slug,
    url,
    trim(status) AS status,
    CAST(completion AS DOUBLE) AS completion_pct,
    TRY_CAST(completion_date AS DATE) AS completion_date,
    TRY_CAST(start_date AS DATE) AS start_date,
    trim(developer) AS developer,
    trim(escrow) AS escrow_bank,
    CAST(total_units AS BIGINT) AS total_units,
    CAST(n AS BIGINT) AS sales_n,
    lower(trim(quality)) AS quality,
    CAST(price_median AS DOUBLE) AS price_median_aed,
    CAST(psf_median AS DOUBLE) AS psf_median_aed,
    CAST(offplan_share AS DOUBLE) AS offplan_share_pct,
    trim(community) AS community
FROM read_csv_auto('data/sample/projects.csv', header = true)
WHERE name IS NOT NULL;

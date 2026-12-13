-- 03_build_yield_marts.sql
-- Broker-facing marts. One row per segment / community / month, with sample
-- sizes carried through so the dashboard never shows a yield without the
-- evidence behind it.

CREATE OR REPLACE TABLE segment_yield_mart AS
SELECT
    s.community,
    s.community_slug,
    s.bedroom_code,
    s.bedroom_label,
    CASE s.bedroom_code
        WHEN 'Studio' THEN 0
        WHEN '1 B/R' THEN 1
        WHEN '2 B/R' THEN 2
        WHEN '3 B/R' THEN 3
        WHEN '4 B/R' THEN 4
        WHEN '5 B/R' THEN 5
        ELSE 99
    END AS bedroom_sort,
    s.community IN (
        'Dubai Marina', 'Palm Jumeirah', 'DownTown Dubai',
        'Dubai Hills Estate', 'Business Bay', 'Jumeirah Village Circle'
    ) AS is_core_community,
    s.sales_n,
    s.quality,
    s.price_median_aed,
    s.psf_median_aed,
    s.sqft_median,
    r.rent_median_aed,
    r.rents_n,
    r.source_yield_pct,
    -- Simple ratio of the two published medians. This can differ from
    -- source_yield_pct because the source yield is computed on ready sales
    -- inside the segment, while price_median_aed covers all sales.
    CASE
        WHEN s.price_median_aed > 0 AND r.rent_median_aed IS NOT NULL
        THEN r.rent_median_aed / s.price_median_aed * 100.0
    END AS rent_price_ratio_pct,
    CASE
        WHEN r.source_yield_pct IS NOT NULL
         AND s.price_median_aed > 0
         AND r.rent_median_aed IS NOT NULL
        THEN r.source_yield_pct - r.rent_median_aed / s.price_median_aed * 100.0
    END AS yield_gap_pp,
    CASE
        WHEN s.quality = 'ok' AND s.sales_n >= 30 AND r.rents_n >= 30
            THEN 'Headline benchmark'
        WHEN s.quality IN ('ok', 'low') AND s.sales_n >= 10 AND r.rents_n >= 10
            THEN 'Use with care'
        ELSE 'Thin sample'
    END AS confidence_label,
    s.url
FROM clean_segment_sales AS s
LEFT JOIN clean_segment_rents AS r
    ON r.community = s.community
   AND r.bedroom_code = s.bedroom_code;

CREATE OR REPLACE TABLE community_mart AS
SELECT
    c.community,
    c.community_slug,
    c.community IN (
        'Dubai Marina', 'Palm Jumeirah', 'DownTown Dubai',
        'Dubai Hills Estate', 'Business Bay', 'Jumeirah Village Circle'
    ) AS is_core_community,
    c.sales_n,
    c.quality,
    c.price_median_aed,
    c.psf_median_aed,
    c.psf_yoy_pct,
    c.price_yoy_pct,
    c.sales_n_yoy_pct,
    c.offplan_share_pct,
    -- Estimated split: the source publishes the share, not the two counts.
    c.sales_n * c.offplan_share_pct / 100.0 AS est_offplan_sales_n,
    c.sales_n * (100.0 - c.offplan_share_pct) / 100.0 AS est_ready_sales_n,
    r.rent_contracts_n,
    r.rent_median_aed,
    y.source_yield_pct,
    y.yield_segments_n,
    y.yield_rent_contracts_used_n,
    y.yield_ready_sales_used_n,
    c.top_dld_area,
    c.url
FROM clean_community_sales AS c
LEFT JOIN clean_community_rents AS r
    ON r.community = c.community
LEFT JOIN clean_community_yields AS y
    ON y.community = c.community;

CREATE OR REPLACE TABLE monthly_trend_mart AS
SELECT
    community,
    community_slug,
    month_start,
    psf_sample_n,
    psf_median_aed,
    psf_q1_aed,
    psf_q3_aed,
    price_median_aed,
    sales_n,
    AVG(psf_median_aed) OVER (
        PARTITION BY community
        ORDER BY month_start
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS psf_rolling_3m_aed,
    CASE
        WHEN LAG(psf_median_aed, 12) OVER (
                 PARTITION BY community ORDER BY month_start
             ) > 0
        THEN (
            psf_median_aed
            / LAG(psf_median_aed, 12) OVER (
                  PARTITION BY community ORDER BY month_start
              ) - 1.0
        ) * 100.0
    END AS psf_yoy_pct
FROM clean_monthly_sales;

CREATE OR REPLACE TABLE project_pipeline_mart AS
SELECT
    community,
    status,
    COUNT(*) AS projects_n,
    SUM(total_units) AS total_units,
    MEDIAN(completion_pct) AS median_completion_pct,
    MIN(completion_date) AS earliest_completion_date,
    MAX(completion_date) AS latest_completion_date,
    SUM(sales_n) AS project_sales_n
FROM clean_projects
WHERE community IS NOT NULL AND trim(community) <> ''
GROUP BY community, status;

CREATE OR REPLACE TABLE project_detail_mart AS
SELECT
    project_number,
    project_name,
    community,
    developer,
    status,
    completion_pct,
    completion_date,
    EXTRACT(YEAR FROM completion_date) AS completion_year,
    total_units,
    sales_n,
    price_median_aed,
    psf_median_aed,
    offplan_share_pct,
    escrow_bank,
    url
FROM clean_projects;

CREATE OR REPLACE TABLE market_bedroom_mart AS
SELECT * FROM clean_market_bedrooms;

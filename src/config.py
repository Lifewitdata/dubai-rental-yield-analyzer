"""Project configuration: paths, source metadata and business thresholds."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
SAMPLE_DIR = DATA_DIR / "sample"
PROCESSED_DIR = DATA_DIR / "processed"
SQL_DIR = PROJECT_ROOT / "sql"

# Source snapshot used for this build. The input files are cleaned, aggregated
# derivatives of Dubai Land Department open data, not row-level DLD/Ejari files.
SOURCE_NAME = "Data Dubai (datadubai.ae), Continental Club Property"
SOURCE_REPO = "https://github.com/datadubai/dubai-real-estate-dld"
SOURCE_COMMIT = "ab400023b7f700f1a1a4ad13c1c3046706c77d6c"
DATA_THROUGH = "2026-12-04"
SOURCE_LICENCE = "CC BY 4.0"

# Exact community names as they appear in the source files.
# Note the source spelling "DownTown Dubai".
CORE_COMMUNITIES = [
    "Dubai Marina",
    "Palm Jumeirah",
    "DownTown Dubai",
    "Dubai Hills Estate",
    "Business Bay",
    "Jumeirah Village Circle",
]

BEDROOM_ORDER = ["Studio", "1 B/R", "2 B/R", "3 B/R", "4 B/R", "5 B/R"]

# A segment is only treated as a headline benchmark when both sides of the
# yield calculation have enough underlying records behind them.
MIN_SALES_FOR_HEADLINE = 30
MIN_RENTS_FOR_HEADLINE = 30

# Plausible gross-yield band used by the data-quality tests. Values outside
# this band are flagged for review, not silently deleted.
YIELD_REVIEW_LOW_PCT = 2.0
YIELD_REVIEW_HIGH_PCT = 15.0

SAMPLE_FILES = [
    "communities.csv",
    "community_bedrooms.csv",
    "community_monthly.csv",
    "rents_by_community.csv",
    "yields_by_community.csv",
    "market_bedrooms.csv",
    "market_monthly.csv",
    "projects.csv",
]

MART_FILES = {
    "segment_yield_mart": "segment_yield_mart.parquet",
    "community_mart": "community_mart.parquet",
    "monthly_trend_mart": "monthly_trend_mart.parquet",
    "project_pipeline_mart": "project_pipeline_mart.parquet",
    "market_bedroom_mart": "market_bedroom_mart.parquet",
    "project_detail_mart": "project_detail_mart.parquet",
}

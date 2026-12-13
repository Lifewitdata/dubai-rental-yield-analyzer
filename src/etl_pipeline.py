"""DuckDB ETL: sample CSVs -> SQL marts -> Parquet + DuckDB database.

Run from the project root:

    python -m src.etl_pipeline
    python -m src.etl_pipeline --download   # refresh data/sample first

The input files are cleaned aggregates derived from Dubai Land Department
open data (see README for attribution). Raw row-level DLD/Ejari files, if
downloaded later, belong in data/raw/ and are gitignored.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

import duckdb

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from src.config import (
        DATA_THROUGH,
        MART_FILES,
        PROCESSED_DIR,
        PROJECT_ROOT,
        SAMPLE_DIR,
        SAMPLE_FILES,
        SOURCE_COMMIT,
        SOURCE_REPO,
        SQL_DIR,
    )
else:
    from .config import (
        DATA_THROUGH,
        MART_FILES,
        PROCESSED_DIR,
        PROJECT_ROOT,
        SAMPLE_DIR,
        SAMPLE_FILES,
        SOURCE_COMMIT,
        SOURCE_REPO,
        SQL_DIR,
    )

RAW_BASE_URL = (
    "https://raw.githubusercontent.com/datadubai/dubai-real-estate-dld/main/data"
)

SQL_FILES = [
    "01_clean_sales.sql",
    "02_clean_ejari.sql",
    "03_build_yield_marts.sql",
]


def download_sample_files() -> None:
    """Refresh the aggregate input CSVs from the public source repository."""
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    for filename in SAMPLE_FILES:
        url = f"{RAW_BASE_URL}/{filename}"
        target = SAMPLE_DIR / filename
        print(f"Downloading {filename} ...")
        urllib.request.urlretrieve(url, target)
    print("Download complete. Re-check DATA_THROUGH in src/config.py.")


def check_inputs() -> None:
    missing = [name for name in SAMPLE_FILES if not (SAMPLE_DIR / name).exists()]
    if missing:
        raise FileNotFoundError(
            "Missing input files in data/sample/: "
            + ", ".join(missing)
            + ". Run with --download or copy the CSVs in manually."
        )


def run_etl() -> dict:
    check_inputs()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # SQL files use project-relative paths, so run from the project root.
    os.chdir(PROJECT_ROOT)

    db_path = PROCESSED_DIR / "dubai_market.duckdb"
    if db_path.exists():
        db_path.unlink()

    con = duckdb.connect(str(db_path))
    try:
        for sql_name in SQL_FILES:
            sql_text = (SQL_DIR / sql_name).read_text(encoding="utf-8")
            con.execute(sql_text)
            print(f"Ran sql/{sql_name}")

        summary: dict[str, object] = {
            "source_repo": SOURCE_REPO,
            "source_commit": SOURCE_COMMIT,
            "data_through": DATA_THROUGH,
            "marts": {},
        }
        for table, filename in MART_FILES.items():
            out_path = PROCESSED_DIR / filename
            con.execute(
                f"COPY {table} TO '{out_path.as_posix()}' (FORMAT PARQUET)"
            )
            row_count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            summary["marts"][table] = {"file": filename, "rows": int(row_count)}
            print(f"{table}: {row_count:,} rows -> data/processed/{filename}")

        headline = con.execute(
            """
            SELECT COUNT(*)
            FROM segment_yield_mart
            WHERE confidence_label = 'Headline benchmark'
              AND source_yield_pct IS NOT NULL
            """
        ).fetchone()[0]
        summary["headline_segments_with_yield"] = int(headline)
    finally:
        con.close()

    summary_path = PROCESSED_DIR / "etl_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {summary_path.relative_to(PROJECT_ROOT)}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Refresh data/sample CSVs from the source repository first.",
    )
    args = parser.parse_args()
    if args.download:
        download_sample_files()
    run_etl()


if __name__ == "__main__":
    main()

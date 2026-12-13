# Dubai Rental Yield & Off-Plan vs Ready Market Analyzer

Broker decision support for Dubai residential property: where rent covers price
best, how much of each community's current market is off-plan, how much supply
is in the registered pipeline, and what one asking price yields after costs.

Built for a Dacha-style brokerage conversation — an investor asks, "ready unit
for cash flow, or off-plan for appreciation?" and the agent answers from
registered-market evidence instead of rough estimates.

https://dubai-rental-yield-analyzer-chivferpeo3p5lpm7ypxaa.streamlit.app/

## Headline findings (data through 2026-12-04)

- **Jumeirah Village Circle leads the core set at 6.23% gross yield**, ahead of
  Dubai Hills Estate (5.96%), Business Bay (5.69%), Dubai Marina (5.68%),
  DownTown Dubai (5.25%) and Palm Jumeirah (5.22%).
- **Prime does not mean high yield.** Palm Jumeirah has the highest median
  rent in the core set and the lowest yield, because its median price is far
  higher. Across communities, price per sq ft and yield correlate at about
  -0.49.
- **Dubai Marina is a ready-market story:** only 7.8% of its registered sales
  are off-plan. Jumeirah Village Circle (58.2%) and Dubai Hills Estate
  (54.1%) are majority off-plan by sales count.
- **Supply risk sits behind the JVC yield:** 28 active registered projects and
  10,136 units in the pipeline snapshot, at a median completion of 6.62%.
- **Strongest well-evidenced segments are smaller homes**, for example
  International Media Production Zone studios at 9.05% gross yield
  (1,124 sales, 3,078 rent contracts behind the segment).
- **Gross is not net.** In the worked pitch scenario, a 6.55% gross yield
  becomes about 4.68% on all-in cost after service charges, vacancy,
  management, maintenance and purchase costs.

Every yield in the app travels with its sales count, rent-contract count and a
confidence label. 198 of 408 Community x Bedroom segments pass the headline
evidence rule (quality ok, at least 30 sales and 30 rent contracts).

## What the app does

- **Yield overview:** Community x Bedroom gross-yield heatmap, community
  ranking, and a segment evidence table.
- **Community trend:** monthly median price per sq ft with Q1-Q3 band and
  3-month rolling median.
- **Off-plan vs ready:** estimated sales mix, off-plan share vs yield, and
  active project pipeline by community.
- **Broker Pitch Calculator:** load a segment benchmark, enter the real asking
  price, and get gross yield, net yield, all-in net yield, rent-only payback
  and a vacancy/service-charge sensitivity table.
- **Method & limits:** definitions and honest boundaries, inside the app.

## Data and honesty about grain

Inputs in `data/sample/` are **cleaned aggregates** derived from Dubai Land
Department open data — registered sales, Ejari rent contracts and the project
registry — published by Data Dubai (datadubai.ae), Continental Club Property,
under CC BY 4.0, data through 2026-12-04, source commit
`ab400023b7f700f1a1a4ad13c1c3046706c77d6c`. This is not an official DLD
product. Source: https://github.com/datadubai/dubai-real-estate-dld

Because the inputs are aggregates, this project does **not** claim:

- row-level cleaning of raw `Transactions.csv` / `Rent_Contracts.csv`
  (AED 1 transfers, bulk deals) — that belongs to a future raw pipeline,
  with raw files kept in gitignored `data/raw/`;
- a unit-level yield for a specific flat — sales and rents join at
  Community x Bedroom segment level;
- an off-plan price premium — the aggregates publish off-plan share and
  pipeline, not separate off-plan/ready price medians;
- days-on-market, liquidity or total-return forecasts.

Gross yield is median annual rent divided by median registered sale price
inside the same segment. The published source yield is computed on ready
sales, while the printed segment price median covers all sales, so the SQL
mart keeps the source yield, the simple rent/price ratio, and the gap between
them as separate columns.

Net-yield inputs (service charges, vacancy, management, maintenance, purchase
costs) are broker assumptions in the calculator, not DLD/Ejari fields, and are
labelled as such.

## Project structure

```text
dubai-rental-yield-analyzer/
├── data/
│   ├── raw/                        # future raw DLD/Ejari downloads (gitignored)
│   ├── processed/                  # Parquet marts + dubai_market.duckdb
│   └── sample/                     # aggregate input CSVs (CC BY 4.0)
├── notebooks/
│   ├── 01_data_exploration_and_cleaning.ipynb   # 63 cells, executed
│   └── 02_yield_and_offplan_analysis.ipynb      # 61 cells, executed
├── sql/
│   ├── 01_clean_sales.sql
│   ├── 02_clean_ejari.sql
│   └── 03_build_yield_marts.sql
├── src/
│   ├── config.py                   # paths, core areas, thresholds, source
│   ├── etl_pipeline.py             # DuckDB ETL, optional --download refresh
│   └── metrics.py                  # yield + pitch-scenario definitions
├── tests/
│   └── test_data_quality.py
├── app/
│   ├── main.py                     # Streamlit entry point
│   ├── charts.py                   # Plotly charts
│   └── components/
│       ├── sidebar.py
│       ├── kpi_cards.py
│       └── pitch_calculator.py
├── requirements.txt
└── README.md
```

## Run it

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.etl_pipeline
python -m pytest tests -q
streamlit run app/main.py
```

Refresh the aggregate inputs from the source repository:

```powershell
python -m src.etl_pipeline --download
```

After a refresh, update `DATA_THROUGH` and `SOURCE_COMMIT` in
`src/config.py` so the app never quotes a stale snapshot date.

Notebooks: open either file in VS Code, select the `venv` interpreter/kernel,
and Run All. Notebook 01 audits the inputs; Notebook 02 produces the findings
above from the processed marts.

## Method in one paragraph

SQL/DuckDB standardises the aggregate sales, rent and project files, then
builds segment, community, monthly-trend and pipeline marts with sample sizes
and confidence labels carried through. Python metrics define gross yield, net
yield and the pitch scenario once, shared by tests and the Streamlit app.
Notebooks show the exploration and the broker findings with executed outputs.

# Montréal 311 Analytics: dbt and Power BI

![CI](https://github.com/kazemseblani/montreal-311-dbt-powerbi/actions/workflows/ci.yml/badge.svg)

An analytics engineering project on the City of Montréal's open **311 service request** data (3.3 million contacts, 2022 to date). A dbt project on DuckDB turns the raw CSV into a tested star schema, and a Power BI report on top answers: what do residents ask for, where, and how quickly does the city respond?

**[Browse the dbt docs and lineage graph](https://kazemseblani.github.io/montreal-311-dbt-powerbi/)** (built from a small synthetic sample)

## Report

| Overview | Boroughs | Services and response times |
|---|---|---|
| ![Overview](docs/img/overview.png) | ![Boroughs](docs/img/boroughs.png) | ![Services](docs/img/services.png) |

## Key findings (data through 19 Dec 2026)

- Requests follow a strong seasonal pattern, peaking in spring and summer. 94.7% of service requests are completed, with a median of 4.7 days.
- Waste and recycling (22%) and cleanliness (14%) account for over a third of all service requests.
- Speed varies more by activity than by category: from hours for traffic light maintenance to about three weeks for bin requests. For several activities, the slowest 10% of requests take two months or more.

## Architecture

```mermaid
flowchart LR
    A[Montréal open data<br/>311 CSV] --> B[dbt staging<br/>DuckDB]
    B --> C[Marts<br/>2 facts, 5 dimensions]
    B --> T[dbt tests]
    C --> T
    C --> D[Parquet export]
    D --> E[Power BI report]
```

## Data model

Two fact tables, because the raw data mixes two different grains:

- `fct_service_requests`: one row per request, complaint or comment (1.8M rows), with resolution time for completed requests.
- `fct_information_requests_daily`: information requests (1.5M contacts) have no ID, status or location, so they are counted by day, activity and channel.

Dimensions: `dim_date`, `dim_borough` (boroughs vs. reconstituted cities), `dim_activity` (English labels and categories), `dim_channel`, `dim_status` (completed, closed without action, open). Reference mappings live in dbt seeds (`seeds/`).

## Data quality

- dbt tests cover keys, relationships, accepted values, and a **reconciliation test** proving no rows are lost or double-counted between staging and the facts.
- Known quirks, documented rather than hidden: 7 service requests have no borough (a warning, not a failure); about 8.7% of requests fall in "Other" because only the most frequent activities are categorized; resolution time is **approximated** from the last status date of completed requests; the latest month is incomplete and is excluded from trend charts (`dim_date.is_complete_month`).
- Address-level columns (street, intersections, postal code) are deliberately not carried into the models.

## Status

| Part | Verified how |
|---|---|
| dbt models and tests | Run in CI on a synthetic sample, and run locally on the full dataset |
| Parquet export | Run in CI and locally |
| Power BI report | Built and checked manually (screenshots above); not testable in CI |

## Run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/download_311.py     # or download the CSV manually (see below)
dbt build
python scripts/export_parquet.py   # writes data/exports/*.parquet
```

If the download script returns a 403, download "3-1-1 requests (2022 to date)" from the dataset page on donnees.montreal.ca and save it as `data/raw/requetes311.csv`.

To open the report, open `powerbi/montreal-311.pbip` in Power BI Desktop, set the `ExportFolder` parameter to your `data/exports` folder, and refresh.

To run the tests on synthetic data (what CI does):
```bash
python scripts/make_sample_data.py
dbt build --target ci --vars "{raw_311_path: tests/fixtures/requetes311_sample.csv}"
```

## Repository layout

```
models/staging/   typed, cleaned source model
models/marts/     dimensions and facts, with tests
seeds/            borough types, activity categories, status labels
scripts/          download, profiling, export, synthetic sample generator
tests/            singular dbt tests and the synthetic sample file
powerbi/          Power BI project (report definition, measures, queries)
docs/img/         report screenshots
```
## Documentation

📖 **[Browse the live dbt docs](https://kazemseblani.github.io/montreal-311-dbt-powerbi/)** with the full lineage graph, column descriptions and tests.

Example model page: [`dim_activity`](https://kazemseblani.github.io/montreal-311-dbt-powerbi/#!/model/model.montreal_311.dim_activity)

> The docs are built in CI from a small synthetic sample, so row counts and stats are illustrative.

## Data source

Contains data from the Ville de Montréal, [Demandes de services citoyennes (Requêtes 311)](https://www.donneesquebec.ca/recherche/dataset/vmtl-requete-311), licensed under CC-BY 4.0. Code is MIT-licensed.

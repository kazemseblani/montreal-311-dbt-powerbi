"""Export the dbt marts from DuckDB to Parquet files for Power BI."""

from pathlib import Path

import duckdb

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
DB_PATH = "data/montreal_311.duckdb"
EXPORT_DIR = Path("data/exports")
MART_TABLES = [
    "dim_date",
    "dim_borough",
    "dim_activity",
    "dim_channel",
    "dim_status",
    "fct_service_requests",
    "fct_information_requests_daily",
]


def main() -> None:
    try:
        con = duckdb.connect(DB_PATH, read_only=True)
    except duckdb.Error as exc:
        raise SystemExit(f"Could not open {DB_PATH}. Run `dbt build` first. ({exc})")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    for table in MART_TABLES:
        target = EXPORT_DIR / f"{table}.parquet"
        con.sql(
            f"COPY (SELECT * FROM main.{table}) "
            f"TO '{target.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)"
        )
        rows = con.execute(f"SELECT count(*) FROM main.{table}").fetchall()[0][0]
        print(f"{table:<34} {rows:>10,} rows  {target.stat().st_size / 1_048_576:8.1f} MB")


if __name__ == "__main__":
    main()
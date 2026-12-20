"""Export the dbt marts from DuckDB to Parquet files for Power BI."""

import argparse
from pathlib import Path

import duckdb

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
DEFAULT_DB_PATH = "data/montreal_311.duckdb"
DEFAULT_EXPORT_DIR = "data/exports"
MART_TABLES = [
    "dim_date",
    "dim_borough",
    "dim_activity",
    "dim_channel",
    "dim_status",
    "fct_service_requests",
    "fct_information_requests_daily",
]


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=DEFAULT_DB_PATH, help="DuckDB file built by dbt.")
    parser.add_argument("--out", default=DEFAULT_EXPORT_DIR, help="Folder for the Parquet files.")
    return parser.parse_args(argv)


def main(argv=None) -> None:
    args = parse_args(argv)
    try:
        con = duckdb.connect(args.db, read_only=True)
    except duckdb.Error as exc:
        raise SystemExit(f"Could not open {args.db}. Run `dbt build` first. ({exc})")

    export_dir = Path(args.out)
    export_dir.mkdir(parents=True, exist_ok=True)
    for table in MART_TABLES:
        target = export_dir / f"{table}.parquet"
        con.sql(
            f"COPY (SELECT * FROM main.{table}) "
            f"TO '{target.as_posix()}' (FORMAT PARQUET, COMPRESSION ZSTD)"
        )
        rows = con.execute(f"SELECT count(*) FROM main.{table}").fetchall()[0][0]
        print(f"{table:<34} {rows:>10,} rows  {target.stat().st_size / 1_048_576:8.1f} MB")


if __name__ == "__main__":
    main()
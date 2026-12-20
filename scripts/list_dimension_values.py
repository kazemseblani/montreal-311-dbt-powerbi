"""List distinct boroughs and the most frequent activities, to design dimension mappings."""

import duckdb

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
DB_PATH = "data/montreal_311.duckdb"
TOP_ACTIVITIES = 60

QUERIES = {
    "All boroughs": """
        SELECT borough_name, count(*) AS rows
        FROM main.stg_311_requests
        WHERE borough_name IS NOT NULL
        GROUP BY 1 ORDER BY 1""",
    f"Top {TOP_ACTIVITIES} activities (service requests)": f"""
        SELECT activity_name, count(*) AS rows
        FROM main.stg_311_requests
        WHERE request_nature <> 'Information'
        GROUP BY 1 ORDER BY 2 DESC LIMIT {TOP_ACTIVITIES}""",
}


def main() -> None:
    try:
        con = duckdb.connect(DB_PATH, read_only=True)
    except duckdb.Error as exc:
        raise SystemExit(f"Could not open {DB_PATH}. Run `dbt build` first. ({exc})")
    for title, sql in QUERIES.items():
        print(f"\n== {title}")
        con.sql(sql).show(max_rows=100)


if __name__ == "__main__":
    main()
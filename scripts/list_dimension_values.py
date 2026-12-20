"""List distinct boroughs and the most frequent activities, to design dimension mappings."""

import duckdb

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
DB_PATH = "data/montreal_311.duckdb"
TOP_ACTIVITIES = 60

QUERIES = {
    "Share of service requests by category": """
        SELECT a.category, count(*) AS rows,
               round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
        FROM main.fct_service_requests f
        JOIN main.dim_activity a USING (activity_key)
        GROUP BY 1 ORDER BY 2 DESC""",
    "Top 80 unmapped activities (category Other)": """
        SELECT a.activity_label, count(*) AS rows
        FROM main.fct_service_requests f
        JOIN main.dim_activity a USING (activity_key)
        WHERE a.category = 'Other'
        GROUP BY 1 ORDER BY 2 DESC LIMIT 80""",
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
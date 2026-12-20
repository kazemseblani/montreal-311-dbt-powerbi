"""Profile the raw 311 CSV before modelling it."""

import duckdb

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
CSV_PATH = "data/raw/requetes311.csv"
MAX_ROWS = 25

QUERIES = {
    "Rows, date range and IDs": """
        SELECT count(*) AS total_rows,
               min(DDS_DATE_CREATION) AS first_created,
               max(DDS_DATE_CREATION) AS last_created,
               count(ID_UNIQUE) AS rows_with_id,
               count(DISTINCT ID_UNIQUE) AS distinct_ids
        FROM raw""",
    "Rows per year": """
        SELECT substr(DDS_DATE_CREATION, 1, 4) AS year, count(*) AS rows
        FROM raw GROUP BY 1 ORDER BY 1""",
    "Request nature": """
        SELECT NATURE, count(*) AS rows, count(ID_UNIQUE) AS with_id,
               count(LOC_LAT) AS with_latitude
        FROM raw GROUP BY 1 ORDER BY 2 DESC""",
    "Last status": """
        SELECT DERNIER_STATUT, count(*) AS rows
        FROM raw GROUP BY 1 ORDER BY 2 DESC""",
    "Channel (original source)": """
        SELECT PROVENANCE_ORIGINALE, count(*) AS rows
        FROM raw GROUP BY 1 ORDER BY 2 DESC""",
    "Boroughs": """
        SELECT ARRONDISSEMENT, count(*) AS rows
        FROM raw GROUP BY 1 ORDER BY 2 DESC""",
    "Top 25 activities (service requests only)": """
        SELECT ACTI_NOM, count(*) AS rows
        FROM raw WHERE NATURE <> 'Information'
        GROUP BY 1 ORDER BY 2 DESC""",
}


def main() -> None:
    con = duckdb.connect()
    con.sql(
        f"CREATE VIEW raw AS SELECT * FROM "
        f"read_csv('{CSV_PATH}', header=true, all_varchar=true)"
    )
    for title, sql in QUERIES.items():
        print(f"\n== {title}")
        con.sql(sql).show(max_rows=MAX_ROWS)


if __name__ == "__main__":
    main()
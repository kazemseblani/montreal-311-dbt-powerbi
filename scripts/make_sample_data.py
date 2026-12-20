"""Generate a small synthetic 311-style CSV for CI and demos (contains no real data)."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SEED = 42
ROW_COUNT = 600
START = datetime(2025, 1, 1)
END = datetime(2025, 6, 15)  # ends mid-month on purpose, like the real data
SEEDS_DIR = Path("seeds")
OUTPUT = Path("tests/fixtures/requetes311_sample.csv")

NATURES = {"Requete": 0.55, "Information": 0.38, "Commentaire": 0.035, "Plainte": 0.035}
CHANNELS = {"Téléphone": 0.80, "Personne": 0.06, "Mobile": 0.06, "Courriel": 0.04, "Internet": 0.04}
STATUSES = {"Terminée": 0.90, "Refusée": 0.03, "Annulée": 0.02, "Prise en charge": 0.03, "Acceptée": 0.02}
CHANNEL_FLAGS = {
    "Téléphone": "PROVENANCE_TELEPHONE",
    "Courriel": "PROVENANCE_COURRIEL",
    "Personne": "PROVENANCE_PERSONNE",
    "Mobile": "PROVENANCE_MOBILE",
    "Internet": "PROVENANCE_SITEINTERNET",
}
FLAG_COLUMNS = [
    "PROVENANCE_TELEPHONE", "PROVENANCE_COURRIEL", "PROVENANCE_PERSONNE",
    "PROVENANCE_COURRIER", "PROVENANCE_TELECOPIEUR", "PROVENANCE_INSTANCE",
    "PROVENANCE_MOBILE", "PROVENANCE_MEDIASOCIAUX", "PROVENANCE_SITEINTERNET",
]
HEADER = [
    "ID_UNIQUE", "NATURE", "ACTI_NOM", "TYPE_LIEU_INTERV", "RUE", "RUE_INTERSECTION1",
    "RUE_INTERSECTION2", "LOC_ERREUR_GDT", "ARRONDISSEMENT", "ARRONDISSEMENT_GEO",
    "LIN_CODE_POSTAL", "DDS_DATE_CREATION", "PROVENANCE_ORIGINALE", *FLAG_COLUMNS,
    "UNITE_RESP_PARENT", "LOC_LONG", "LOC_LAT", "LOC_X", "LOC_Y",
    "DERNIER_STATUT", "DATE_DERNIER_STATUT",
]
EXTRA_ACTIVITIES = ["Retour DDS", "SRRR", "*Legacy activity"]  # land in the 'Other' category
UNITS = ["SYNTHETIC UNIT A", "SYNTHETIC UNIT B", "SYNTHETIC UNIT C"]
TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"


def read_column(path: Path, column: str) -> list:
    with path.open(encoding="utf-8", newline="") as handle:
        return [row[column] for row in csv.DictReader(handle)]


def weighted(rng: random.Random, options: dict) -> str:
    return rng.choices(list(options), weights=list(options.values()))[0]


def make_row(rng: random.Random, index: int, boroughs: list, activities: list) -> dict:
    created = START + timedelta(seconds=rng.randrange(int((END - START).total_seconds())))
    channel = weighted(rng, CHANNELS)
    nature = weighted(rng, NATURES)

    row = dict.fromkeys(HEADER, "")
    row.update(dict.fromkeys(FLAG_COLUMNS, 0))
    row[CHANNEL_FLAGS[channel]] = 1
    row.update(
        NATURE=nature,
        ACTI_NOM=rng.choice(activities),
        DDS_DATE_CREATION=created.strftime(TIME_FORMAT),
        PROVENANCE_ORIGINALE=channel,
        UNITE_RESP_PARENT=rng.choice(UNITS),
        DATE_DERNIER_STATUT=created.strftime(TIME_FORMAT),
    )

    if nature != "Information":  # information requests have no ID, status or location
        status = weighted(rng, STATUSES)
        resolved = created + timedelta(hours=rng.expovariate(1 / 72))
        row.update(
            ID_UNIQUE=9_000_000 + index,
            ARRONDISSEMENT=rng.choice(boroughs),
            LOC_LAT=round(rng.uniform(45.40, 45.70), 5),
            LOC_LONG=round(rng.uniform(-73.95, -73.50), 5),
            DERNIER_STATUT=status,
            DATE_DERNIER_STATUT=resolved.strftime(TIME_FORMAT),
        )
    return row


def main() -> None:
    rng = random.Random(SEED)
    boroughs = read_column(SEEDS_DIR / "borough_types.csv", "borough_name")
    activities = read_column(SEEDS_DIR / "activity_categories.csv", "activity_name") + EXTRA_ACTIVITIES

    rows = [make_row(rng, index, boroughs, activities) for index in range(ROW_COUNT)]
    rows.sort(key=lambda row: row["DDS_DATE_CREATION"])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic rows to {OUTPUT}")


if __name__ == "__main__":
    main()
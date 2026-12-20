"""Download the Montreal 311 service requests CSV (2022 to date)."""

import argparse
import logging
from pathlib import Path

import requests

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SOURCE_URL = (
    "https://donnees.montreal.ca/dataset/5866f832-676d-4b07-be6a-e99c21eb17e4"
    "/resource/2cfa0e06-9be4-49a6-b7f1-ee9f2363a872/download/requetes311.csv"
)
RAW_DIR = Path("data/raw")
FILENAME = "requetes311.csv"
CHUNK_BYTES = 1024 * 1024
TIMEOUT_SECONDS = 60
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; montreal-311-portfolio/1.0)"}

logger = logging.getLogger(__name__)


def download(url: str, target: Path) -> None:
    """Stream the file to a temporary name, then rename it when complete."""
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(".part")
    with requests.get(url,  headers=HEADERS,stream=True, timeout=TIMEOUT_SECONDS) as response:
        response.raise_for_status()
        with partial.open("wb") as handle:
            for chunk in response.iter_content(CHUNK_BYTES):
                handle.write(chunk)
    partial.replace(target)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Download even if the file exists.")
    args = parser.parse_args()

    target = RAW_DIR / FILENAME
    if target.exists() and not args.force:
        logger.info("%s already exists; use --force to refresh it.", target)
        return
    download(SOURCE_URL, target)
    logger.info("Saved %s (%.1f MB)", target, target.stat().st_size / 1_048_576)


if __name__ == "__main__":
    main()
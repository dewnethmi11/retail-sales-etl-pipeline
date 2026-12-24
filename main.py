import logging
from pathlib import Path

from src.extract import extract_data

BASE_DIR = Path(__file__).resolve().parent

RAW_DATA_PATH = (
    BASE_DIR / "data" / "raw" / "online_retail.csv"
)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    logging.info("ETL pipeline started")

    raw_data = extract_data(RAW_DATA_PATH)

    print(raw_data.head())

    logging.info("Extraction stage completed")


if __name__ == "__main__":
    main()
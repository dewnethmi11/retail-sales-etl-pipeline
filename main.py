import logging
from pathlib import Path

from src.extract import extract_data
from src.transform import transform_data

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

    # Extract
    raw_data = extract_data(RAW_DATA_PATH)

    # Transform
    cleaned_data = transform_data(raw_data)

    print(cleaned_data.head())

    print("\nTransaction Summary:")
    print(cleaned_data["transaction_type"].value_counts())

    logging.info("Extraction and transformation completed")


if __name__ == "__main__":
    main()
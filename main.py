
import logging
from pathlib import Path

from src.extract import extract_data
from src.transform import transform_data

from src.validate import (
    validate_raw_data,
    validate_transformed_data,
    validate_row_counts
)

from src.database import get_engine, test_connection
from src.load import load_data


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

    # Validate raw data
    validate_raw_data(raw_data)

    # Transform
    cleaned_data = transform_data(raw_data)

    # Validate transformed data
    validate_transformed_data(cleaned_data)

    validate_row_counts(
        raw_data,
        cleaned_data
    )

    # Load
    engine = get_engine()

    try:

        test_connection(engine)

        load_data(
            engine,
            cleaned_data
        )

    finally:

        engine.dispose()

    logging.info("ETL pipeline completed successfully")


if __name__ == "__main__":
    main()

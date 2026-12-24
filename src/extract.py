import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def extract_data(file_path):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    logger.info("Extracting data from %s", file_path)

    df = pd.read_csv(file_path)

    logger.info(
        "Extraction completed: %s rows, %s columns",
        df.shape[0],
        df.shape[1]
    )

    return df
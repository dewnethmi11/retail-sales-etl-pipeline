
import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def transform_data(df):
    logger.info("Transformation started")

    cleaned_df = df.copy()

    # 1. Standardize column names
    cleaned_df = cleaned_df.rename(columns={
        "InvoiceNo": "invoice_no",
        "StockCode": "stock_code",
        "Description": "description",
        "Quantity": "quantity",
        "InvoiceDate": "invoice_date",
        "UnitPrice": "unit_price",
        "CustomerID": "customer_id",
        "Country": "country"
    })

    # 2. Standardize data types
    cleaned_df["invoice_date"] = pd.to_datetime(
        cleaned_df["invoice_date"],
        format="%m/%d/%Y %H:%M",
        errors="coerce"
    )

    cleaned_df["customer_id"] = (
        cleaned_df["customer_id"].astype("Int64")
    )

    # 3. Flag missing values
    cleaned_df["is_description_missing"] = (
        cleaned_df["description"].isnull()
    )

    cleaned_df["is_customer_missing"] = (
        cleaned_df["customer_id"].isnull()
    )

    # 4. Remove exact duplicates
    rows_before = len(cleaned_df)

    cleaned_df = cleaned_df.drop_duplicates(
        keep="first"
    ).reset_index(drop=True)

    logger.info(
        "Duplicate rows removed: %s",
        rows_before - len(cleaned_df)
    )

    # 5. Create transaction flags
    cleaned_df["is_cancelled"] = (
        cleaned_df["invoice_no"].str.startswith("C")
    )

    cleaned_df["is_negative_quantity"] = (
        cleaned_df["quantity"] < 0
    )

    cleaned_df["is_zero_price"] = (
        cleaned_df["unit_price"] == 0
    )

    cleaned_df["is_negative_price"] = (
        cleaned_df["unit_price"] < 0
    )

    # 6. Classify transactions
    conditions = [
        cleaned_df["is_negative_price"],
        cleaned_df["is_cancelled"],
        cleaned_df["is_negative_quantity"],
        cleaned_df["is_zero_price"],
        (
            (cleaned_df["quantity"] > 0) &
            (cleaned_df["unit_price"] > 0)
        )
    ]

    choices = [
        "accounting_adjustment",
        "cancellation",
        "negative_quantity_other",
        "zero_price",
        "sale"
    ]

    cleaned_df["transaction_type"] = np.select(
        conditions,
        choices,
        default="unclassified"
    )

    # 7. Calculate monetary value
    cleaned_df["line_amount"] = (
        cleaned_df["quantity"] *
        cleaned_df["unit_price"]
    ).round(2)

    logger.info(
        "Transformation completed: %s rows, %s columns",
        cleaned_df.shape[0],
        cleaned_df.shape[1]
    )

    return cleaned_df

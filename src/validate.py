
import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_RAW_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country"
]

NON_NULL_RAW_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "Country"
]


def validate_raw_data(df):
    logger.info("Raw data validation started")

    # 1. Check whether dataset is empty
    if df.empty:
        raise ValueError("Raw dataset is empty")

    # 2. Check required columns
    missing_columns = [
        column
        for column in REQUIRED_RAW_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logger.info("Required column validation passed")

    # 3. Check mandatory values
    for column in NON_NULL_RAW_COLUMNS:
        missing_count = df[column].isnull().sum()

        if missing_count > 0:
            raise ValueError(
                f"{column} contains {missing_count} missing values"
            )

    logger.info("Mandatory value validation passed")

    # 4. Check numeric data types
    for column in ["Quantity", "UnitPrice"]:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(
                f"{column} must contain numeric data"
            )

    logger.info("Numeric data type validation passed")

    
    # 5. Check for infinite numeric values
    for column in ["Quantity", "UnitPrice"]:
        if not np.isfinite(df[column]).all():
            raise ValueError(
                f"{column} contains non-finite values"
            )

    logger.info("Finite numeric value validation passed")

    # 6. Check whether quantities are whole numbers
    if (df["Quantity"] % 1 != 0).any():
        raise ValueError(
            "Quantity contains fractional values"
        )

    logger.info("Quantity validation passed")

    # 7. Validate invoice dates
    parsed_dates = pd.to_datetime(
        df["InvoiceDate"],
        format="%m/%d/%Y %H:%M",
        errors="coerce"
    )

    if parsed_dates.isnull().any():
        raise ValueError(
            "InvoiceDate contains invalid dates"
        )

    logger.info("Invoice date validation passed")

    # 8. Validate non-missing customer IDs
    customer_ids = df["CustomerID"].dropna()

    if not pd.api.types.is_numeric_dtype(customer_ids):
        raise ValueError("CustomerID must be numeric")

    if not np.isfinite(customer_ids).all():
        raise ValueError(
            "CustomerID contains non-finite values"
        )

    if (customer_ids % 1 != 0).any():
        raise ValueError(
            "CustomerID contains fractional values"
        )

    logger.info("Customer ID validation passed")

    logger.info("Raw data validation completed")


def validate_transformed_data(df):
    logger.info("Transformed data validation started")

    required_columns = [
        "invoice_no",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "unit_price",
        "customer_id",
        "country",
        "is_description_missing",
        "is_customer_missing",
        "is_cancelled",
        "is_negative_quantity",
        "is_zero_price",
        "is_negative_price",
        "transaction_type",
        "line_amount"
    ]

    # 1. Check whether dataset is empty
    if df.empty:
        raise ValueError("Transformed dataset is empty")

    # 2. Check expected columns
    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing transformed columns: {missing_columns}"
        )

    logger.info("Transformed schema validation passed")

    # 3. Check mandatory values
    for column in required_columns:
        if column in ["description", "customer_id"]:
            continue

        if df[column].isnull().any():
            raise ValueError(
                f"{column} contains missing values"
            )

    logger.info("Transformed mandatory value validation passed")

    # 4. Check transformed data types
    if not pd.api.types.is_datetime64_any_dtype(
        df["invoice_date"]
    ):
        raise ValueError("invoice_date must be datetime")

    if df["customer_id"].dtype != pd.Int64Dtype():
        raise ValueError("customer_id must be nullable Int64")

    logger.info("Transformed data type validation passed")

    # 5. Check remaining duplicates
    duplicate_count = df.duplicated().sum()

    if duplicate_count > 0:
        raise ValueError(
            f"Found {duplicate_count} duplicate rows"
        )

    logger.info("Duplicate validation passed")

    # 6. Validate transaction categories
    valid_types = [
        "sale",
        "cancellation",
        "negative_quantity_other",
        "zero_price",
        "accounting_adjustment"
    ]

    if not df["transaction_type"].isin(valid_types).all():
        raise ValueError("Invalid transaction categories found")

    logger.info("Transaction category validation passed")

    # 7. Validate line amount calculations
    expected_amount = (
        df["quantity"] * df["unit_price"]
    ).round(2)

    if not np.isfinite(df["line_amount"]).all():
        raise ValueError("Non-finite line amounts found")

    if not np.isclose(
        df["line_amount"],
        expected_amount,
        rtol=0,
        atol=0.000001
    ).all():
        raise ValueError("Incorrect line amounts found")

    logger.info("Line amount validation passed")

    # 8. Validate missing-value flags
    if not (
        df["is_customer_missing"] ==
        df["customer_id"].isnull()
    ).all():
        raise ValueError("Incorrect customer missing flags")

    if not (
        df["is_description_missing"] ==
        df["description"].isnull()
    ).all():
        raise ValueError("Incorrect description missing flags")

    logger.info("Missing-value flag validation passed")

    logger.info("Transformed data validation completed")

def validate_row_counts(raw_df, transformed_df):
    logger.info("Row count reconciliation started")

    raw_count = len(raw_df)

    duplicate_count = raw_df.duplicated().sum()

    expected_count = raw_count - duplicate_count

    actual_count = len(transformed_df)

    if actual_count != expected_count:
        raise ValueError(
            f"Row count mismatch: "
            f"Expected {expected_count}, "
            f"received {actual_count}"
        )

    logger.info("Raw records: %s", raw_count)
    logger.info("Duplicate records: %s", duplicate_count)
    logger.info("Expected records: %s", expected_count)
    logger.info("Actual records: %s", actual_count)

    logger.info("Row count reconciliation passed")




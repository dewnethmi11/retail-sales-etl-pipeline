
import numpy as np
import pytest

from src.transform import transform_data

from src.validate import (
    validate_raw_data,
    validate_transformed_data,
    validate_row_counts
)


# Raw data validation tests

def test_valid_raw_data(sample_raw_data):
    validate_raw_data(sample_raw_data)


def test_empty_raw_data(sample_raw_data):
    empty_data = sample_raw_data.iloc[0:0]

    with pytest.raises(ValueError, match="empty"):
        validate_raw_data(empty_data)


def test_missing_required_column(sample_raw_data):
    invalid_data = sample_raw_data.drop(
        columns=["Quantity"]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns"
    ):
        validate_raw_data(invalid_data)


def test_missing_mandatory_value(sample_raw_data):
    sample_raw_data.loc[0, "UnitPrice"] = np.nan

    with pytest.raises(
        ValueError,
        match="missing values"
    ):
        validate_raw_data(sample_raw_data)


def test_invalid_numeric_type(sample_raw_data):
    sample_raw_data["Quantity"] = (
        sample_raw_data["Quantity"].astype(str)
    )

    with pytest.raises(
        ValueError,
        match="numeric data"
    ):
        validate_raw_data(sample_raw_data)


def test_non_finite_numeric_value(sample_raw_data):
    sample_raw_data.loc[0, "UnitPrice"] = np.inf

    with pytest.raises(
        ValueError,
        match="non-finite"
    ):
        validate_raw_data(sample_raw_data)


def test_fractional_quantity(sample_raw_data):
    sample_raw_data["Quantity"] = (
        sample_raw_data["Quantity"].astype(float)
    )

    sample_raw_data.loc[0, "Quantity"] = 2.5

    with pytest.raises(
        ValueError,
        match="fractional values"
    ):
        validate_raw_data(sample_raw_data)


def test_invalid_invoice_date(sample_raw_data):
    sample_raw_data.loc[0, "InvoiceDate"] = "invalid-date"

    with pytest.raises(
        ValueError,
        match="invalid dates"
    ):
        validate_raw_data(sample_raw_data)


def test_fractional_customer_id(sample_raw_data):
    sample_raw_data.loc[0, "CustomerID"] = 17850.5

    with pytest.raises(
        ValueError,
        match="fractional values"
    ):
        validate_raw_data(sample_raw_data)


# Transformed data validation tests

def test_valid_transformed_data(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    validate_transformed_data(cleaned_data)


def test_empty_transformed_data(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    empty_data = cleaned_data.iloc[0:0]

    with pytest.raises(ValueError, match="empty"):
        validate_transformed_data(empty_data)


def test_missing_transformed_column(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data = cleaned_data.drop(
        columns=["line_amount"]
    )

    with pytest.raises(
        ValueError,
        match="Missing transformed columns"
    ):
        validate_transformed_data(cleaned_data)


def test_duplicate_transformed_records(sample_raw_data):
    import pandas as pd

    cleaned_data = transform_data(sample_raw_data)

    invalid_data = pd.concat(
        [cleaned_data, cleaned_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(
        ValueError,
        match="duplicate rows"
    ):
        validate_transformed_data(invalid_data)


def test_invalid_transaction_category(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data.loc[0, "transaction_type"] = "unknown"

    with pytest.raises(
        ValueError,
        match="Invalid transaction categories"
    ):
        validate_transformed_data(cleaned_data)


def test_incorrect_line_amount(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data.loc[0, "line_amount"] = 99999.99

    with pytest.raises(
        ValueError,
        match="Incorrect line amounts"
    ):
        validate_transformed_data(cleaned_data)


def test_incorrect_customer_missing_flag(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data.loc[0, "is_customer_missing"] = True

    with pytest.raises(
        ValueError,
        match="Incorrect customer missing flags"
    ):
        validate_transformed_data(cleaned_data)


def test_incorrect_description_missing_flag(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data.loc[0, "is_description_missing"] = True

    with pytest.raises(
        ValueError,
        match="Incorrect description missing flags"
    ):
        validate_transformed_data(cleaned_data)


# Row count reconciliation tests

def test_valid_row_count_reconciliation(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    validate_row_counts(
        sample_raw_data,
        cleaned_data
    )


def test_invalid_row_count_reconciliation(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    invalid_data = cleaned_data.iloc[1:]

    with pytest.raises(
        ValueError,
        match="Row count mismatch"
    ):
        validate_row_counts(
            sample_raw_data,
            invalid_data
        )

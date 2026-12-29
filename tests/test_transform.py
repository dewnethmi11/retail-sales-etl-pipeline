
import pandas as pd
import pytest

from src.transform import transform_data


def test_duplicate_removal(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert len(result) == 6
    assert result.duplicated().sum() == 0


def test_column_renaming(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert "invoice_no" in result.columns
    assert "stock_code" in result.columns
    assert "InvoiceNo" not in result.columns
    assert len(result.columns) == 16


def test_date_conversion(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert pd.api.types.is_datetime64_any_dtype(
        result["invoice_date"]
    )


def test_customer_id_type(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert result["customer_id"].dtype == pd.Int64Dtype()


def test_missing_customer_preservation(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert result["customer_id"].isna().sum() == 3
    assert result["is_customer_missing"].sum() == 3


def test_missing_description_flag(sample_raw_data):
    result = transform_data(sample_raw_data)

    assert result["is_description_missing"].sum() == 1


@pytest.mark.parametrize(
    "invoice_no, expected_type",
    [
        ("536365", "sale"),
        ("536367", "sale"),
        ("C536366", "cancellation"),
        ("536368", "zero_price"),
        ("A536369", "accounting_adjustment"),
        ("536370", "negative_quantity_other")
    ]
)
def test_transaction_classification(
    sample_raw_data,
    invoice_no,
    expected_type
):
    result = transform_data(sample_raw_data)

    actual_type = result.loc[
        result["invoice_no"] == invoice_no,
        "transaction_type"
    ].iloc[0]

    assert actual_type == expected_type


def test_line_amount_calculation(sample_raw_data):
    result = transform_data(sample_raw_data)

    amount = result.loc[
        result["invoice_no"] == "536365",
        "line_amount"
    ].iloc[0]

    assert amount == pytest.approx(15.30)


def test_original_dataframe_unchanged(sample_raw_data):
    original = sample_raw_data.copy(deep=True)

    transform_data(sample_raw_data)

    pd.testing.assert_frame_equal(
        sample_raw_data,
        original
    )



import pandas as pd

from src.transform import transform_data
from src.load import prepare_dimensions


def test_dimension_tables_created(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    assert set(dimensions.keys()) == {
        "dim_product",
        "dim_customer",
        "dim_country",
        "dim_date"
    }


def test_product_dimension_count(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    assert len(dimensions["dim_product"]) == 4


def test_unique_product_codes(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    assert dimensions["dim_product"]["stock_code"].is_unique


def test_missing_product_description(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    products = dimensions["dim_product"]

    assert products["description"].isna().sum() == 1


def test_customer_dimension_count(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    assert len(dimensions["dim_customer"]) == 2


def test_customer_dimension_uniqueness(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    customers = dimensions["dim_customer"]

    assert customers["customer_id"].is_unique
    assert customers["customer_id"].notna().all()


def test_country_dimension(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    countries = dimensions["dim_country"]

    assert len(countries) == 1
    assert countries["country"].iloc[0] == "United Kingdom"


def test_date_dimension_count(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    assert len(dimensions["dim_date"]) == 6


def test_date_key_format(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    dates = dimensions["dim_date"]

    assert dates["date_key"].is_unique
    assert dates["date_key"].iloc[0] == 20101201
    assert dates["date_key"].iloc[-1] == 20101206


def test_continuous_date_dimension(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    # Remove transactions for December 3
    cleaned_data = cleaned_data[
        cleaned_data["invoice_date"].dt.day != 3
    ]

    dimensions = prepare_dimensions(cleaned_data)
    dates = dimensions["dim_date"]

    assert len(dates) == 6
    assert 20101203 in dates["date_key"].values


def test_weekend_flag(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)
    dimensions = prepare_dimensions(cleaned_data)

    dates = dimensions["dim_date"]

    assert dates["is_weekend"].sum() == 2


def test_product_description_sale_priority(sample_raw_data):
    cleaned_data = transform_data(sample_raw_data)

    cleaned_data.loc[
        cleaned_data["transaction_type"] == "cancellation",
        "description"
    ] = "ALTERNATIVE DESCRIPTION"

    dimensions = prepare_dimensions(cleaned_data)
    products = dimensions["dim_product"]

    description = products.loc[
        products["stock_code"] == "85123A",
        "description"
    ].iloc[0]

    assert description == "HEART HOLDER"
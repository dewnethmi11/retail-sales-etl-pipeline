
import logging

import pandas as pd
from sqlalchemy import text
from  decimal import Decimal

logger = logging.getLogger(__name__)


def prepare_dimensions(df):
    """Prepare dimension DataFrames from cleaned transactions."""

    logger.info("Preparing dimension tables")

    # 1. Product dimension
    descriptions = df.dropna(
        subset=["description"]
    ).copy()

    descriptions["sale_priority"] = (
        descriptions["transaction_type"] == "sale"
    ).astype(int)

    description_counts = (
        descriptions.groupby(
            ["stock_code", "description", "sale_priority"]
        )
        .size()
        .reset_index(name="frequency")
    )

    preferred_descriptions = (
        description_counts.sort_values(
            ["sale_priority", "frequency", "description"],
            ascending=[False, False, True]
        )
        .drop_duplicates(subset=["stock_code"])
        [["stock_code", "description"]]
    )

    products = (
        df[["stock_code"]]
        .drop_duplicates()
        .merge(
            preferred_descriptions,
            on="stock_code",
            how="left",
            validate="one_to_one"
        )
        .sort_values("stock_code")
        .reset_index(drop=True)
    )

    # 2. Customer dimension
    customers = (
        df[["customer_id"]]
        .dropna()
        .drop_duplicates()
        .sort_values("customer_id")
        .reset_index(drop=True)
    )

    # 3. Country dimension
    countries = (
        df[["country"]]
        .drop_duplicates()
        .sort_values("country")
        .reset_index(drop=True)
    )

    # 4. Date dimension
    date_range = pd.date_range(
        start=df["invoice_date"].min().normalize(),
        end=df["invoice_date"].max().normalize(),
        freq="D"
    )

    dates = pd.DataFrame({
        "full_date": date_range
    })

    dates["date_key"] = (
        dates["full_date"]
        .dt.strftime("%Y%m%d")
        .astype(int)
    )

    dates["year"] = dates["full_date"].dt.year
    dates["quarter"] = dates["full_date"].dt.quarter
    dates["month"] = dates["full_date"].dt.month
    dates["month_name"] = dates["full_date"].dt.month_name()
    dates["day"] = dates["full_date"].dt.day
    dates["day_name"] = dates["full_date"].dt.day_name()

    dates["is_weekend"] = (
        dates["full_date"].dt.day_of_week >= 5
    )

    dates["full_date"] = dates["full_date"].dt.date

    dimensions = {
        "dim_product": products,
        "dim_customer": customers,
        "dim_country": countries,
        "dim_date": dates
    }

    for table_name, data in dimensions.items():
        logger.info(
            "%s prepared: %s records",
            table_name,
            len(data)
        )

    return dimensions

def load_dimensions(connection, dimensions):
    """Insert dimension records into PostgreSQL."""

    logger.info("Loading dimension tables")

    for table_name, data in dimensions.items():

        data.to_sql(
            name=table_name,
            con=connection,
            if_exists="append",
            index=False,
            chunksize=1000
        )

        logger.info(
            "%s loaded: %s records",
            table_name,
            len(data)
        )

    # Insert the unknown customer record
    connection.execute(text("""
        INSERT INTO dim_customer (
            customer_key,
            customer_id
        )
        VALUES (0, NULL)
        ON CONFLICT (customer_key) DO NOTHING
    """))

    logger.info("Unknown customer record ensured")

    
def prepare_fact_data(connection, df):
    """Map dimension keys to transaction records."""

    logger.info("Preparing fact table records")

    fact = df.copy()

    # Retrieve generated dimension keys
    products = pd.read_sql(
        "SELECT product_key, stock_code FROM dim_product",
        connection
    )

    customers = pd.read_sql(
        """
        SELECT customer_key, customer_id
        FROM dim_customer
        WHERE customer_id IS NOT NULL
        """,
        connection
    )

    countries = pd.read_sql(
        "SELECT country_key, country FROM dim_country",
        connection
    )

    # Map product keys
    product_map = products.set_index(
        "stock_code"
    )["product_key"]

    fact["product_key"] = fact["stock_code"].map(
        product_map
    )

    # Map customer keys
    customer_map = customers.set_index(
        "customer_id"
    )["customer_key"]

    fact["customer_key"] = fact["customer_id"].map(
        customer_map
    )

    # Assign unknown customer key only to missing IDs
    fact.loc[
        fact["customer_id"].isnull(),
        "customer_key"
    ] = 0

    # Map country keys
    country_map = countries.set_index(
        "country"
    )["country_key"]

    fact["country_key"] = fact["country"].map(
        country_map
    )

    # Generate date keys
    fact["date_key"] = (
        fact["invoice_date"]
        .dt.strftime("%Y%m%d")
        .astype(int)
    )

    # Validate foreign key mappings
    key_columns = [
        "product_key",
        "customer_key",
        "country_key",
        "date_key"
    ]

    for column in key_columns:

        if fact[column].isnull().any():
            raise ValueError(
                f"Unmapped foreign keys in {column}"
            )

        fact[column] = fact[column].astype(int)

    # Select columns matching the fact table
    fact_columns = [
        "product_key",
        "customer_key",
        "date_key",
        "country_key",
        "invoice_no",
        "invoice_date",
        "quantity",
        "unit_price",
        "line_amount",
        "transaction_type",
        "is_description_missing",
        "is_customer_missing",
        "is_cancelled",
        "is_negative_quantity",
        "is_zero_price",
        "is_negative_price"
    ]

    fact = fact[fact_columns]

    if len(fact) != len(df):
        raise ValueError("Fact preparation changed row count")

    logger.info(
        "Fact table prepared: %s rows",
        len(fact)
    )

    return fact


def verify_warehouse(connection, df, dimensions):
    """Reconcile loaded records with the source DataFrame."""

    logger.info("Warehouse verification started")

    # Verify dimension counts
    for table_name, data in dimensions.items():

        expected_count = len(data)

        if table_name == "dim_customer":
            expected_count += 1

        actual_count = connection.execute(
            text(f"SELECT COUNT(*) FROM {table_name}")
        ).scalar_one()

        if actual_count != expected_count:
            raise ValueError(
                f"{table_name}: expected {expected_count}, "
                f"received {actual_count}"
            )

        logger.info(
            "%s count verified: %s",
            table_name,
            actual_count
        )

    # Verify fact table row count
    actual_count = connection.execute(
        text("SELECT COUNT(*) FROM fact_transactions")
    ).scalar_one()

    if actual_count != len(df):
        raise ValueError("Fact table row count mismatch")

    logger.info("Fact row count verified: %s", actual_count)

    # Verify monetary totals
    expected_total = sum(
        (Decimal(str(value)) for value in df["line_amount"]),
        Decimal("0.00")
    )

    actual_total = connection.execute(
        text("""
            SELECT SUM(line_amount)
            FROM fact_transactions
        """)
    ).scalar_one()

    if actual_total != expected_total:
        raise ValueError(
            f"Monetary reconciliation failed: "
            f"expected {expected_total}, "
            f"received {actual_total}"
        )

    logger.info(
        "Monetary reconciliation passed: %s",
        actual_total
    )

    # Verify unknown customer records
    expected_unknown = int(
        df["customer_id"].isnull().sum()
    )

    actual_unknown = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM fact_transactions
            WHERE customer_key = 0
        """)
    ).scalar_one()

    if actual_unknown != expected_unknown:
        raise ValueError("Unknown customer count mismatch")

    logger.info(
        "Unknown customer count verified: %s",
        actual_unknown
    )

    logger.info("Warehouse verification completed")


def load_data(engine, df):
    """Execute a transactional full-refresh warehouse load."""

    logger.info("Warehouse loading started")

    dimensions = prepare_dimensions(df)

    try:

        with engine.begin() as connection:

            # Clear existing warehouse records
            connection.execute(text("""
                TRUNCATE TABLE
                    fact_transactions,
                    dim_product,
                    dim_customer,
                    dim_country,
                    dim_date
                RESTART IDENTITY
            """))

            logger.info("Existing warehouse records cleared")

            # Load dimension tables
            load_dimensions(connection, dimensions)
            
            # Prepare fact records
            fact = prepare_fact_data(connection, df)

            # Load fact table
            logger.info("Loading fact_transactions")

            fact.to_sql(
                name="fact_transactions",
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000
            )

            logger.info(
                "Fact records loaded: %s",
                len(fact)
            )

            # Verify before committing
            verify_warehouse(
                connection,
                df,
                dimensions
            )

        logger.info("Warehouse transaction committed")
        logger.info("Warehouse loading completed")

    except Exception:

        logger.exception(
            "Warehouse loading failed. Transaction rolled back."
        )

        raise

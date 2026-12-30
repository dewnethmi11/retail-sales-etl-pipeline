
import logging

from sqlalchemy import text

from src.database import get_engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def verify_warehouse():
    engine = get_engine()

    try:
        with engine.connect() as connection:
            tables = [
                "dim_product",
                "dim_customer",
                "dim_country",
                "dim_date",
                "fact_transactions"
            ]

            for table in tables:
                count = connection.execute(
                    text(f"SELECT COUNT(*) FROM {table}")
                ).scalar_one()

                logger.info("%s: %s rows", table, count)

                if count == 0:
                    raise ValueError(f"{table} is empty")

            total_amount = connection.execute(
                text("""
                    SELECT SUM(line_amount)
                    FROM fact_transactions
                """)
            ).scalar_one()

            logger.info("Total line amount: %s", total_amount)

            orphan_count = connection.execute(
                text("""
                    SELECT COUNT(*)
                    FROM fact_transactions f
                    LEFT JOIN dim_product p
                        ON f.product_key = p.product_key
                    LEFT JOIN dim_customer c
                        ON f.customer_key = c.customer_key
                    LEFT JOIN dim_country co
                        ON f.country_key = co.country_key
                    LEFT JOIN dim_date d
                        ON f.date_key = d.date_key
                    WHERE p.product_key IS NULL
                       OR c.customer_key IS NULL
                       OR co.country_key IS NULL
                       OR d.date_key IS NULL
                """)
            ).scalar_one()

            if orphan_count != 0:
                raise ValueError(
                    f"Found {orphan_count} orphan fact records"
                )

            logger.info("Orphan fact records: %s", orphan_count)
            logger.info("Warehouse verification passed")

    finally:
        engine.dispose()


if __name__ == "__main__":
    verify_warehouse()

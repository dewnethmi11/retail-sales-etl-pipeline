
from datetime import timedelta

import pendulum

from airflow import DAG
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "data_engineering",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="retail_sales_etl",
    description="Retail sales ETL and warehouse verification",
    default_args=default_args,
    start_date=pendulum.datetime(2026, 12, 30, tz="UTC"),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["retail", "etl", "postgresql", "data-engineering"],
) as dag:

    check_source_data = BashOperator(
        task_id="check_source_data",
        bash_command=(
            "test -s /opt/retail/data/raw/online_retail.csv"
            " && echo 'Source dataset is available'"
        ),
    )

    run_etl_pipeline = BashOperator(
        task_id="run_etl_pipeline",
        bash_command=(
            "/opt/retail-venv/bin/python "
            "/opt/retail/main.py"
        ),
        execution_timeout=timedelta(minutes=20),
    )

    verify_warehouse = BashOperator(
        task_id="verify_warehouse",
        bash_command=(
            "/opt/retail-venv/bin/python "
            "/opt/retail/verify_warehouse.py"
        ),
    )

    check_source_data >> run_etl_pipeline >> verify_warehouse

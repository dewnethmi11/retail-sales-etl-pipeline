
# Retail Sales Data Warehouse & Automated ETL Pipeline

![CI](https://github.com/dewnethmi11/retail-sales-etl-pipeline/actions/workflows/tests.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-2.11.0-green)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Project Overview

An end-to-end data engineering project that transforms raw retail transaction data into an analytics-ready PostgreSQL data warehouse.

The project implements a modular ETL pipeline, multi-stage data quality validation, dimensional modeling, transactional database loading, containerization, workflow orchestration, automated testing and continuous integration.

It processes over 540,000 real-world retail transaction records and supports business analysis through SQL.

## Key Features

- Modular ETL pipeline using Python and Pandas.
- Multi-stage data quality validation and reconciliation.
- Rule-based transaction classification.
- PostgreSQL data warehouse with a star schema.
- Transactional full-refresh loading with rollback support.
- Docker-based reproducible execution environment.
- Apache Airflow orchestration with daily scheduling, retries and task dependencies.
- Independent warehouse verification.
- Ten analytical SQL queries.
- 45 automated unit tests using pytest.
- Continuous integration using GitHub Actions.
- Environment-based database configuration.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | ETL pipeline implementation |
| Pandas | Data processing and transformation |
| NumPy | Numerical operations and transaction classification |
| PostgreSQL 18 | Analytical data warehouse |
| SQLAlchemy | Database connectivity and transactional loading |
| SQL | Schema definition and business analytics |
| Apache Airflow 2.11.0 | Workflow orchestration |
| Docker and Docker Compose | Containerization and service management |
| pytest | Automated unit testing |
| GitHub Actions | Continuous integration |
| Jupyter Notebook | Data exploration and dimensional modeling |
| Git and GitHub | Version control |

## System Architecture

```mermaid
flowchart TD
    A[UCI Online Retail Dataset] --> B[Raw CSV File]

    subgraph Docker Environment
        C[Apache Airflow Scheduler]
        D[Check Source Data]

        subgraph Python ETL Pipeline
            E[Extract Data]
            F[Validate Raw Data]
            G[Transform Data]
            H[Validate Transformed Data]
            I[Reconcile Record Counts]
            J[Transactional Warehouse Loading]

            E --> F --> G --> H --> I --> J
        end

        K[(PostgreSQL Data Warehouse)]
        L[Warehouse Verification]
        M[(Airflow Metadata Database)]

        C --> D
        D --> E
        J --> K
        K --> L
        C -. Metadata .-> M
    end

    B --> D
    B --> E
    K --> N[SQL Business Analytics]

    O[GitHub Repository] --> P[GitHub Actions]
    P --> Q[Automated Unit Tests]
```

The pipeline separates data extraction, transformation, validation, database connectivity and loading into independent modules.

Apache Airflow manages task execution, while PostgreSQL stores the processed analytical data. GitHub Actions independently validates code changes through automated unit tests.

## Dataset

The project uses the Online Retail dataset from the UCI Machine Learning Repository.

The dataset contains transactions from a UK-based online retailer between December 2010 and December 2011.

- Source: [UCI Online Retail Dataset](https://archive.ics.uci.edu/dataset/352/online+retail)
- Original records: 541,909
- Original columns: 8
- Dataset license: CC BY 4.0
- Dataset creator: Daqing Chen
- Dataset DOI: https://doi.org/10.24432/C5BW33

### Source Columns

| Column | Description |
|---|---|
| InvoiceNo | Invoice identifier |
| StockCode | Product identifier |
| Description | Product description |
| Quantity | Transaction quantity |
| InvoiceDate | Transaction date and time |
| UnitPrice | Unit price in GBP |
| CustomerID | Customer identifier |
| Country | Transaction country |

The original dataset is not included in this repository. Download it from UCI and prepare the CSV file using the setup instructions below.

## ETL Pipeline

### Extraction

- Reads the source CSV file using Pandas.
- Checks source file availability.
- Logs extracted record and column counts.

### Transformation

- Standardizes column names using snake_case.
- Converts invoice dates to datetime.
- Converts customer IDs to nullable integers.
- Removes exact duplicate records.
- Preserves missing customer IDs and product descriptions.
- Creates data quality flags.
- Identifies cancellations, negative quantities and unusual prices.
- Classifies transaction records using rule-based logic.
- Calculates line amounts as quantity multiplied by unit price.

### Transaction Classification

| Category | Description |
|---|---|
| sale | Positive quantity and positive unit price |
| cancellation | Invoice identifier begins with C, unless classified as an accounting adjustment |
| negative_quantity_other | Other negative-quantity transactions |
| zero_price | Remaining transactions with zero unit price |
| accounting_adjustment | Transactions with negative unit prices |

Classification rules are applied in priority order, with accounting adjustments evaluated first.

### Data Quality Validation

Validation is performed before and after transformation.

| Raw Data Validation | Transformed Data Validation |
|---|---|
| Required columns | Expected columns |
| Non-empty dataset | Non-empty dataset |
| Mandatory values | Mandatory values |
| Numeric data types | Transformed data types |
| Finite numeric values | Duplicate detection |
| Whole-number quantities | Allowed transaction categories |
| Valid invoice dates | Line amount accuracy |
| Valid nullable customer IDs | Missing-value flag consistency |

The pipeline also reconciles raw and transformed record counts to detect unexpected record loss or addition.

Invalid data causes the pipeline to fail before warehouse loading.

## Data Warehouse

The PostgreSQL warehouse uses a star schema consisting of one fact table and four dimension tables.

The fact table grain is one cleaned transaction line.

### Star Schema

```mermaid
erDiagram
    DIM_PRODUCT ||--o{ FACT_TRANSACTIONS : contains
    DIM_CUSTOMER ||--o{ FACT_TRANSACTIONS : associated_with
    DIM_COUNTRY ||--o{ FACT_TRANSACTIONS : occurs_in
    DIM_DATE ||--o{ FACT_TRANSACTIONS : recorded_on

    DIM_PRODUCT {
        int product_key PK
        varchar stock_code UK
        text description
    }

    DIM_CUSTOMER {
        int customer_key PK
        int customer_id UK
    }

    DIM_COUNTRY {
        int country_key PK
        varchar country UK
    }

    DIM_DATE {
        int date_key PK
        date full_date UK
        int year
        int quarter
        int month
        varchar month_name
        int day
        varchar day_name
        boolean is_weekend
    }

    FACT_TRANSACTIONS {
        bigint transaction_id PK
        int product_key FK
        int customer_key FK
        int country_key FK
        int date_key FK
        varchar invoice_no
        timestamp invoice_date
        int quantity
        numeric unit_price
        numeric line_amount
        varchar transaction_type
        boolean is_description_missing
        boolean is_customer_missing
        boolean is_cancelled
        boolean is_negative_quantity
        boolean is_zero_price
        boolean is_negative_price
    }
```

### Warehouse Tables

| Table | Purpose | Records |
|---|---|---:|
| dim_product | Product identifiers and standardized descriptions | 4,070 |
| dim_customer | Customer identifiers, including unknown customer | 4,373 |
| dim_country | Transaction countries | 38 |
| dim_date | Continuous calendar dimension | 374 |
| fact_transactions | Transaction measures and data quality flags | 536,641 |

### Dimensional Modeling Decisions

- Missing customer IDs are mapped to an unknown customer dimension record with key `0`.
- Product descriptions are selected using a frequency-based strategy that prioritizes sale transactions.
- Country is modeled independently because customers may be associated with multiple countries.
- The date dimension includes dates without transactions to support continuous time-based analysis.
- Surrogate keys are used to connect fact and dimension tables.

### Loading Strategy

The warehouse implements transactional full-refresh loading.

1. Prepare dimension datasets.
2. Begin a database transaction.
3. Truncate existing warehouse records and reset identity sequences.
4. Load dimension tables.
5. Map dimension keys to transaction records.
6. Load fact records in batches.
7. Verify warehouse record counts and monetary totals.
8. Commit the transaction only after successful verification.

If loading or verification fails, the transaction is rolled back.

This prevents partial warehouse refreshes and supports repeatable execution without accumulating duplicate records.

## Apache Airflow Orchestration

The project uses Apache Airflow with LocalExecutor and a separate PostgreSQL metadata database.

### DAG Workflow

```mermaid
flowchart LR
    A[check_source_data] --> B[run_etl_pipeline]
    B --> C[verify_warehouse]
```

| Configuration | Value |
|---|---|
| DAG ID | retail_sales_etl |
| Schedule | Daily |
| Executor | LocalExecutor |
| Retries | 1 |
| Retry delay | 2 minutes |
| Catchup | Disabled |
| Maximum active DAG runs | 1 |

The DAG checks source availability, executes the complete ETL pipeline and independently verifies the warehouse.

The ETL dependencies are installed in a separate Python virtual environment inside the Airflow image to avoid dependency conflicts.

Large datasets are processed directly by the ETL pipeline rather than transferred through Airflow XCom.

### Successful DAG Execution

![Successful Airflow DAG execution](docs/images/airflow_dag_success.png)

A manually triggered DAG run successfully completed all three tasks in approximately 1 minute and 40 seconds.

Daily scheduling is configured; the verified execution was a manual DAG run.

## Project Results

| Metric | Verified Result |
|---|---:|
| Raw records processed | 541,909 |
| Exact duplicate records removed | 5,268 |
| Cleaned records loaded | 536,641 |
| Original columns | 8 |
| Transformed columns | 16 |
| Unexpected record loss | 0 |
| Product dimension records | 4,070 |
| Customer dimension records | 4,373 |
| Country dimension records | 38 |
| Date dimension records | 374 |
| Unknown customer transaction lines | 135,037 |
| Total transaction line amount | GBP 9,726,006.95 |
| Orphan fact records | 0 |
| Automated unit tests passed | 45 |
| Airflow tasks completed | 3/3 |
| Rerun safety test | Passed |
| Transactional rollback test | Passed |
| GitHub Actions workflow | Passed |

The total transaction line amount includes sales, cancellations and other transaction categories. It should not be interpreted as confirmed business revenue.

The rollback test intentionally interrupted warehouse loading after dimension insertion. Subsequent SQL queries confirmed that previously committed record counts and monetary totals were preserved.

## Business Analytics

The warehouse supports ten analytical SQL queries.

| Query | Business Objective |
|---|---|
| 01 | Overall sales KPIs |
| 02 | Monthly sales performance |
| 03 | Top 10 countries by gross sales |
| 04 | Top 10 products by gross sales |
| 05 | Top 10 customers by gross spending |
| 06 | Average order value |
| 07 | Cancellation line analysis |
| 08 | Month-over-month sales growth |
| 09 | Repeat customer analysis |
| 10 | Customer data completeness analysis |

The queries demonstrate:

- Dimensional joins
- Aggregations
- Common table expressions (CTEs)
- Window functions
- Conditional aggregation
- Analytical metric calculations

All queries are available in [`sql/analysis_queries.sql`](sql/analysis_queries.sql).

## Project Structure

```text
retail-sales-etl-pipeline/
|
|-- .github/
|   `-- workflows/
|       `-- tests.yml
|-- dags/
|   `-- retail_etl_dag.py
|-- data/
|   |-- raw/
|   `-- processed/
|-- docs/
|   `-- images/
|       `-- airflow_dag_success.png
|-- notebooks/
|   |-- 01_data_exploration.ipynb
|   |-- 02_data_cleaning.ipynb
|   `-- 03_dimensional_modeling.ipynb
|-- sql/
|   |-- create_tables.sql
|   `-- analysis_queries.sql
|-- src/
|   |-- __init__.py
|   |-- extract.py
|   |-- transform.py
|   |-- validate.py
|   |-- database.py
|   `-- load.py
|-- tests/
|   |-- conftest.py
|   |-- test_transform.py
|   |-- test_validate.py
|   `-- test_load.py
|-- .dockerignore
|-- .env.example
|-- .env.docker.example
|-- .gitignore
|-- Dockerfile
|-- Dockerfile.airflow
|-- docker-compose.yml
|-- docker-compose.airflow.yml
|-- main.py
|-- verify_warehouse.py
|-- requirements.txt
|-- requirements-dev.txt
|-- LICENSE
`-- README.md
```

## Getting Started

### Prerequisites

For Docker-based execution:

- Git
- Docker Desktop or Docker Engine with Docker Compose

For local Python execution:

- Python 3.11
- PostgreSQL
- PostgreSQL command-line client (psql)

The commands below use Windows PowerShell unless otherwise specified.

### 1. Clone the Repository

```powershell
git clone https://github.com/dewnethmi11/retail-sales-etl-pipeline.git
cd retail-sales-etl-pipeline
```

### 2. Prepare the Dataset

1. Download the Online Retail dataset from the UCI repository.
2. Open the original Excel file.
3. Ensure invoice dates use the format `M/d/yyyy H:mm`.
4. Export the worksheet as a CSV UTF-8 file.
5. Save it as:

```text
data/raw/online_retail.csv
```

Preserve the original column names and values during export.

The current pipeline expects invoice dates in month/day/year hour:minute format.

### Option A: Run with Docker

Copy the Docker environment template:

```powershell
Copy-Item .env.docker.example .env.docker
```

Edit `.env.docker` and configure a local database password.

Start the PostgreSQL warehouse:

```powershell
docker compose --env-file .env.docker up -d warehouse
```

The warehouse schema is initialized automatically when the database volume is first created.

Build and execute the ETL pipeline:

```powershell
docker compose --env-file .env.docker run --build --rm etl
```

Verify the loaded fact records:

```powershell
docker compose --env-file .env.docker exec warehouse psql -U retail_user -d retail_analytics -c "SELECT COUNT(*) FROM fact_transactions;"
```

Expected result: 536,641 records.

The warehouse is accessible locally through port 5433.

### Option B: Run Locally

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Create a PostgreSQL database named `retail_analytics`.

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Configure the PostgreSQL connection details in `.env`.

Initialize the warehouse schema:

```powershell
psql -U postgres -h localhost -p 5432 -d retail_analytics -v ON_ERROR_STOP=1 -f sql/create_tables.sql
```

Execute the ETL pipeline:

```powershell
python main.py
```

Run independent warehouse verification:

```powershell
python verify_warehouse.py
```

Adjust the database username, host and port if your local PostgreSQL configuration differs.

## Running Apache Airflow

Complete the dataset preparation and Docker environment configuration first.

### 1. Build the Airflow Image

```powershell
docker build -f Dockerfile.airflow -t retail-airflow:1.0 .
```

### 2. Initialize Airflow

```powershell
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.airflow.yml up airflow-init
```

### 3. Start Airflow Services

```powershell
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.airflow.yml up -d airflow-webserver airflow-scheduler
```

### 4. Create an Admin Account

Run this command once for a newly initialized Airflow metadata database:

```powershell
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.airflow.yml exec airflow-webserver airflow users create --username admin --firstname Retail --lastname Admin --role Admin --email admin@example.com
```

Enter a password when prompted.

### 5. Execute the DAG

1. Open http://localhost:8080.
2. Sign in using the created admin account.
3. Locate the `retail_sales_etl` DAG.
4. Unpause the DAG.
5. Trigger a manual run.
6. Monitor task execution in Graph or Grid view.
7. Review the warehouse verification task logs.

All three tasks should complete successfully when the expected dataset and configuration are available.

### 6. Stop Services

```powershell
docker compose --env-file .env.docker -f docker-compose.yml -f docker-compose.airflow.yml down
```

Database volumes are preserved unless explicitly removed.

## Running SQL Analytics

For the local PostgreSQL installation:

```powershell
psql -U postgres -h localhost -p 5432 -d retail_analytics -v ON_ERROR_STOP=1 -P pager=off -f sql/analysis_queries.sql
```

For the Docker warehouse:

```powershell
Get-Content -Raw sql/analysis_queries.sql | docker compose --env-file .env.docker exec -T warehouse psql -U retail_user -d retail_analytics -v ON_ERROR_STOP=1 -P pager=off
```

## Automated Testing

The project includes 45 automated unit tests implemented using pytest.

| Test Category | Tests |
|---|---:|
| Data transformation | 14 |
| Raw data validation | 9 |
| Transformed data validation | 8 |
| Row count reconciliation | 2 |
| Dimension preparation | 12 |
| Total | 45 |

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

Run the test suite:

```powershell
python -m pytest tests/ -v
```

Verified local result:

```text
45 passed in 1.61s
```

The unit tests use controlled sample datasets and do not require the original retail dataset or an active PostgreSQL connection.

Database loading, referential integrity, rerun safety and transactional rollback were verified separately through manual integration testing.

## Continuous Integration

GitHub Actions automatically executes the unit test suite on code pushes and pull requests targeting the main branch.

The workflow:

1. Checks out the repository.
2. Configures Python 3.11.
3. Installs project and development dependencies.
4. Executes the pytest test suite.
5. Reports the workflow status.

The CI workflow is defined in [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

The first verified GitHub Actions execution completed successfully in 33 seconds.

CI currently covers unit tests rather than full database or Airflow integration tests.

## Security and Configuration

- Actual database credentials are excluded from version control.
- Environment templates are provided for local and Docker execution.
- The raw dataset is excluded from version control.
- The Docker warehouse and Airflow webserver are bound to localhost.
- Airflow metadata credentials and the webserver secret in the Compose configuration are development-only defaults.

This project is intended for local development and portfolio demonstration. Production deployment would require stronger secret management, updated supported software versions, access controls and additional operational safeguards.

## Assumptions and Limitations

- Exact duplicate records are treated as redundant. Legitimate repeated transaction lines cannot be ruled out because the source dataset lacks a unique transaction-line identifier.
- Missing customer IDs and product descriptions are preserved.
- Transaction categories are based on project-defined analytical rules.
- Allowed category validation does not guarantee correct classification of every transaction.
- Row count reconciliation assumes that type conversions do not introduce additional duplicate records.
- Full-refresh loading regenerates warehouse records and may regenerate surrogate keys.
- Standardized product descriptions may not represent every original transaction description.
- Gross sales include transaction lines classified as sales.
- Cancellation percentages are calculated at transaction-line level rather than order level.
- Unknown customers are excluded from individual customer analysis.
- December 2011 contains incomplete monthly data.
- Repeat purchasing is measured only within the available dataset period.
- Rerun and rollback tests verify aggregate consistency rather than complete row-level equivalence.
- The pipeline uses a static historical dataset. Daily scheduling demonstrates orchestration rather than continuous ingestion of new retail transactions.
- Pandas processes the dataset in memory, which limits scalability for substantially larger datasets.

## Future Improvements

- Incremental data ingestion and warehouse loading.
- Database integration testing in GitHub Actions.
- Data quality monitoring and alerting.
- Slowly changing dimension support.
- Cloud-based deployment and object storage integration.
- Business intelligence dashboards.

## License

The project source code is distributed under the MIT License.

See [LICENSE](LICENSE) for details.

The original Online Retail dataset is separately licensed under CC BY 4.0 by its respective creator.

## Acknowledgements

- UCI Machine Learning Repository
- Daqing Chen, creator of the Online Retail dataset
- Python, PostgreSQL, Apache Airflow and the open-source data engineering community

# Retail Sales ETL Pipeline

## Project Overview

This project aims to build an end-to-end ETL pipeline for retail sales data using Python, Pandas, PostgreSQL and SQL.

The pipeline will extract raw sales data, clean and validate records, load processed data into a relational database and support business analysis through SQL queries.

## Project Objectives

- Extract retail sales data from CSV files.
- Identify and handle data quality issues.
- Transform and validate sales records.
- Load cleaned data into PostgreSQL.
- Analyse sales performance using SQL.
- Implement automated testing and continuous integration.

## Technologies

- Python
- Pandas
- PostgreSQL
- SQLAlchemy
- SQL
- Git and GitHub
- Pytest
- GitHub Actions (planned)

## Project Status

Under development.

## Learning Objectives

This project focuses on developing practical skills in data engineering, ETL pipelines, data quality, database integration and version control.

## Data Transformation

The transformation module performs the following operations:

- Standardizes column names using snake_case.
- Converts invoice dates to datetime.
- Converts customer IDs to nullable integers.
- Preserves missing values and creates data quality flags.
- Removes exact duplicate records.
- Identifies cancellations, negative quantities, and unusual prices.
- Classifies transaction records using rule-based logic.
- Calculates line amounts using quantity and unit price.
- Logs transformation progress and record counts.

### Transformation Results

| Metric | Result |
|---|---:|
| Raw records | 541,909 |
| Cleaned records | 536,641 |
| Duplicate records removed | 5,268 |
| Original columns | 8 |
| Transformed columns | 16 |

### Data Cleaning Assumptions and Limitations

- Exact duplicate rows are treated as redundant records. However, legitimate repeated purchases cannot be ruled out because the dataset lacks a unique transaction-line identifier.
- Missing customer IDs and product descriptions are preserved to prevent unnecessary information loss.
- Negative quantities and unusual prices are classified rather than automatically removed.
- Transaction categories are based on project-defined analytical rules.
- Calculated line amounts should not automatically be interpreted as confirmed business revenue.

## Data Quality Validation

The pipeline implements fail-fast validation at multiple stages to prevent invalid data from entering the database.

### Raw Data Validation

- Non-empty dataset validation.
- Required column validation.
- Mandatory value validation.
- Numeric data type validation.
- Finite numeric value checks.
- Whole-number quantity validation.
- Invoice date validation.
- Nullable customer ID validation.

### Transformed Data Validation

- Expected column validation.
- Mandatory value validation.
- Transformed data type validation.
- Duplicate detection.
- Allowed transaction category validation.
- Line amount calculation validation.
- Missing-value flag consistency checks.

### Row Count Reconciliation

The pipeline compares the expected and actual transformed record counts to detect unexpected record loss or addition.

| Metric | Records |
|---|---:|
| Raw records | 541,909 |
| Duplicate records removed | 5,268 |
| Expected transformed records | 536,641 |
| Actual transformed records | 536,641 |
| Unexpected record loss | 0 |

### Validation Testing

Manual positive and negative tests cover:

- Valid dataset processing.
- Missing required columns.
- Missing mandatory values.
- Incorrect numeric data types.
- Empty datasets.
- Incorrect line amount calculations.
- Invalid transaction categories.
- Unexpected record loss.

### Current Limitations

- Row count reconciliation assumes that data type conversions do not introduce additional duplicate records.
- Allowed category validation does not guarantee correct classification of every transaction.
- Automated unit tests are planned for a later development stage.

## Data Warehouse and Dimensional Modeling

The pipeline loads validated retail transaction data into a PostgreSQL data warehouse using a star schema.

### Warehouse Architecture

The fact table has a grain of one cleaned transaction line.

| Table | Purpose | Records |
|---|---|---:|
| `dim_product` | Product identifiers and standardized descriptions | 4,070 |
| `dim_customer` | Customer identifiers, including an unknown customer record | 4,373 |
| `dim_country` | Transaction countries | 38 |
| `dim_date` | Continuous calendar dimension | 374 |
| `fact_transactions` | Transaction measures, foreign keys and data quality flags | 536,641 |

### Loading Strategy

- Transactional full-refresh loading
- Automatically generated surrogate keys
- Dimension loading before fact loading
- Foreign key mapping and referential integrity
- Batch insertion using SQLAlchemy and Pandas
- Database credentials managed through environment variables
- Automatic transaction rollback on loading failures
- Row count and monetary reconciliation before committing

### Dimensional Modeling Decisions

- Missing customer IDs are mapped to an unknown customer dimension record with key `0`.
- Product descriptions are standardized using a frequency-based selection strategy that prioritizes sale transactions.
- Country is modeled independently because customers may be associated with multiple countries.
- The date dimension includes dates without transactions to support continuous time-based analysis.

### Warehouse Verification

| Validation | Result |
|---|---|
| Source records | 541,909 |
| Exact duplicate records removed | 5,268 |
| Loaded transaction records | 536,641 |
| Total transaction line amount | £9,726,006.95 |
| Unknown customer transactions | 135,037 |
| Orphan fact records | 0 |
| Rerun safety test | Passed |
| Transactional rollback test | Passed |

The rollback test intentionally interrupted loading after truncating the warehouse tables and inserting dimension records. Subsequent SQL queries confirmed that the previously committed row counts and monetary totals were preserved.

### Database Configuration

Create a PostgreSQL database named `retail_analytics`.

Copy `.env.example` to `.env` and configure the database credentials.

Initialize the warehouse schema:

```bash
psql -U postgres -h localhost -p 5432 -d retail_analytics -v ON_ERROR_STOP=1 -f sql/create_tables.sql
```

Execute the ETL pipeline:

```bash
python main.py
```

### Current Limitations

- The pipeline uses full-refresh loading rather than incremental loading.
- Surrogate keys may be regenerated during warehouse refreshes.
- Standardized product descriptions may not represent every original transaction description.
- Monetary totals represent transaction line amounts rather than verified business revenue.
- Rerun and rollback tests verify aggregate consistency, not complete row-level equivalence.

## Business Analytics

The PostgreSQL data warehouse supports ten analytical SQL queries designed to answer business and data quality questions.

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

The queries demonstrate dimensional joins, aggregations, common table expressions (CTEs), window functions, conditional aggregation and analytical metric calculations.

Execute all analytical queries:

```bash
psql -U postgres -h localhost -p 5432 -d retail_analytics -v ON_ERROR_STOP=1 -P pager=off -f sql/analysis_queries.sql
```

### Metric Definitions and Limitations

- Gross sales include transaction lines classified as sales.
- Cancellation percentages are calculated at transaction-line level rather than order level.
- Unknown customers are excluded from individual customer analysis.
- December 2011 contains incomplete monthly data.
- Repeat purchasing is measured within the available dataset period.

## Automated Testing

The project includes 45 automated unit tests implemented using pytest.

| Test Category | Number of Tests |
|---|---:|
| Data transformation | 14 |
| Raw data validation | 9 |
| Transformed data validation | 8 |
| Row count reconciliation | 2 |
| Dimension preparation | 12 |
| **Total** | **45** |

### Test Structure

```text
tests/
├── conftest.py
├── test_transform.py
├── test_validate.py
└── test_load.py
```

The test suite uses reusable fixtures and controlled sample datasets to verify transformation rules, invalid input handling, data quality checks and dimensional modeling decisions.

### Running Tests

```bash
python -m pytest tests/ -v
```

Latest verified result:

```text
45 passed in 1.61s
```

All automated unit tests passed without warnings or failures.

The unit tests do not require the original retail dataset or an active PostgreSQL connection.

Database loading, referential integrity, rerun safety and transactional rollback were verified separately through manual integration testing.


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
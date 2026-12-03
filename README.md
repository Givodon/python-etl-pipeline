# Python ETL Pipeline


![Python ETL CI](https://github.com/Givodon/python-etl-pipeline/actions/workflows/ci.yml/badge.svg?branch=main)

A Python-based ETL (Extract, Transform, Load) pipeline that extracts sales data from CSV files, transforms and validates records, calculates sales revenue, and loads valid records into a SQLite database.

The pipeline also identifies invalid records and stores them separately for auditing and troubleshooting.

## Project Overview

This project demonstrates a practical data engineering workflow using Python and pandas.

### ETL Workflow

1. **Extract:** Read raw sales data from a CSV file.
2. **Transform:** Convert data types, handle invalid values, and calculate revenue.
3. **Validate:** Apply data quality rules to identify invalid records.
4. **Audit:** Save rejected records to a separate CSV file.
5. **Load:** Store validated sales records in a SQLite database.

## Technologies Used

- Python 3
- Pandas
- SQLite
- Pytest
- pytest-cov

## Project Structure

```text
python-etl-pipeline/
├── data/
│   ├── raw/
│   │   └── sales.csv
│   └── processed/
│       ├── sales.db
│       └── rejected_records.csv
├── src/
│   ├── etl.py
│   └── verify_database.py
├── tests/
│   └── test_etl.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Data Quality Rules

The pipeline validates records to ensure:

- Order ID and customer ID are present.
- Order dates are valid.
- Product names are not empty and meet length requirements.
- Quantity must be greater than zero.
- Unit price must be greater than zero.

Invalid records are excluded from the database and saved for auditing.

## Installation

Clone the repository:

```bash
git clone https://github.com/givodon/python-etl-pipeline.git
cd python-etl-pipeline
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Pipeline

Run the ETL process:

```bash
python src/etl.py
```

Verify the database:

```bash
python src/verify_database.py
```

## Running Tests

Run the test suite:

```bash
python -m pytest -v
```

Generate a test coverage report:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

## Testing and Reliability

The project includes automated unit and integration tests covering:

- Data extraction and error handling
- Data transformation and revenue calculations
- Data validation and rejected records
- SQLite database loading
- End-to-end ETL execution
- Logging and exception handling

## Future Improvements

- Incremental data loading
- Docker containerization
- CI/CD automation using GitHub Actions
- Cloud data warehouse integration
- Structured configuration management

## Author

**GitHub:** [givodon](https://github.com/givodon)

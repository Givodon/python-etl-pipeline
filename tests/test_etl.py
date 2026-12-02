import pytest
import sqlite3
import pandas as pd
from src.etl import validate_data, transform_data, extract_data, load_data,save_rejected_data
from src.verify_database import verify_database
import src.etl as etl
# practice creating test for projects 
@pytest.fixture
def valid_sales_data():
    return pd.DataFrame({
        "order_id": [1001],
        "customer_id": ["C001"],
        "order_date": pd.to_datetime(["2026-10-01"]),
        "product": ["Laptop"],
        "quantity": [1],
        "unit_price": [850]
    })

def test_validate_data():
    data = {
        "order_id": [1001, 1002, 1003],
        "customer_id": ["C001", "C002", "C003"],
        "order_date": pd.to_datetime([
            "2026-10-01",
            "2026-10-02",
            "2026-10-03"
        ]),
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [1, 2, -1],
        "unit_price": [850, 25, 75]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 2
    assert len(invalid_records) == 1
    assert invalid_records.iloc[0]["order_id"] == 1003


def test_reject_missing_customer_id():
    data = {
        "order_id": [1006],
        "customer_id": [None],
        "order_date": pd.to_datetime(["2026-10-06"]),
        "product": ["Laptop"],
        "quantity": [1],
        "unit_price": [850]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

def test_reject_invalid_date():
    data = {
        "order_id": [1007],
        "customer_id": ["C007"],
        "order_date": pd.to_datetime(
            ["invalid-date"],
            errors="coerce"
        ),
        "product": ["Keyboard"],
        "quantity": [1],
        "unit_price": [75]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

def test_reject_missing_order_id():
    data = {
        "order_id": [None],
        "customer_id": ["C009"],
        "order_date": pd.to_datetime(["2026-10-09"]),
        "product": ["Laptop"],
        "quantity": [1],
        "unit_price": [850]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1


@pytest.mark.parametrize("unit_price", [0, -100, -1])
def test_reject_invalid_unit_price(unit_price):

    data = {
        "order_id": [1001],
        "customer_id": ["C001"],
        "order_date": pd.to_datetime(["2026-10-01"]),
        "product": ["Laptop"],
        "quantity": [1],
        "unit_price": [unit_price]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

@pytest.mark.parametrize("quantity", [0, -1, -5, -100])
def test_reject_invalid_quantity(quantity):

    data = {
        "order_id": [1001],
        "customer_id": ["C001"],
        "order_date": pd.to_datetime(["2026-10-01"]),
        "product": ["Laptop"],
        "quantity": [quantity],
        "unit_price": [850]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

@pytest.mark.parametrize(
    "product",
    ["A", "X", " " * 51, "P" * 51],
    ids=[
        "one-character",
        "another-short-name",
        "spaces-only",
        "too-long"
    ]
)
def test_reject_invalid_product_length(product):

    data = {
        "order_id": [1002],
        "customer_id": ["C002"],
        "order_date": pd.to_datetime(["2026-10-02"]),
        "product": [product],
        "quantity": [1],
        "unit_price": [100]
    }

    sales_data = pd.DataFrame(data)

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

def test_valid_sales_data_passes_validation(valid_sales_data):
    valid_records, invalid_records = validate_data(valid_sales_data)

    assert len(valid_records) == 1
    assert len(invalid_records) == 0

def test_reject_missing_product(valid_sales_data):
    sales_data = valid_sales_data.copy()

    sales_data.loc[0, "product"] = None

    valid_records, invalid_records = validate_data(sales_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1



def test_transform_calculates_revenue(valid_sales_data):
    sales_data = valid_sales_data.copy()

    sales_data.loc[0, "quantity"] = 3
    sales_data.loc[0, "unit_price"] = 850

    transformed_data = transform_data(sales_data)

    assert transformed_data.loc[0, "revenue"] == 2550


def test_transform_does_not_modify_original_data(valid_sales_data):
    original_data = valid_sales_data.copy()

    transform_data(valid_sales_data)

    pd.testing.assert_frame_equal(
        valid_sales_data,
        original_data
    )

def test_transform_handles_invalid_values(valid_sales_data):
    sales_data = valid_sales_data.copy()

    sales_data["order_date"] = ["invalid-date"]
    sales_data["quantity"] = ["unknown"]
    sales_data["unit_price"] = ["N/A"]

    transformed_data = transform_data(sales_data)

    assert pd.isna(transformed_data.loc[0, "order_date"])
    assert pd.isna(transformed_data.loc[0, "quantity"])
    assert pd.isna(transformed_data.loc[0, "unit_price"])

def test_invalid_transformed_values_are_rejected(valid_sales_data):
    sales_data = valid_sales_data.copy()

    sales_data["order_date"] = ["invalid-date"]
    sales_data["quantity"] = ["unknown"]
    sales_data["unit_price"] = ["N/A"]

    transformed_data = transform_data(sales_data)

    valid_records, invalid_records = validate_data(transformed_data)

    assert len(valid_records) == 0
    assert len(invalid_records) == 1

def test_extract_data(tmp_path):
    csv_file = tmp_path / "sales_test.csv"

    test_data = pd.DataFrame({
        "order_id": [1001, 1002],
        "customer_id": ["C001", "C002"],
        "order_date": ["2026-10-01", "2026-10-02"],
        "product": ["Laptop", "Phone"],
        "quantity": [1, 2],
        "unit_price": [850, 500]
    })

    test_data.to_csv(csv_file, index=False)

    extracted_data = extract_data(csv_file)

    assert isinstance(extracted_data, pd.DataFrame)
    assert len(extracted_data) == 2
    assert list(extracted_data.columns) == list(test_data.columns)

def test_load_data(tmp_path, valid_sales_data):
    database_file = tmp_path / "sales_test.db"

    transformed_data = transform_data(valid_sales_data)

    load_data(transformed_data, database_file)

    with sqlite3.connect(database_file) as connection:
        loaded_data = pd.read_sql_query(
            "SELECT * FROM sales",
            connection
        )

    assert len(loaded_data) == 1
    assert loaded_data.loc[0, "order_id"] == 1001
    assert loaded_data.loc[0, "revenue"] == 850


def test_save_rejected_data(tmp_path):
    rejected_file = tmp_path / "rejected_records.csv"

    invalid_data = pd.DataFrame({
        "order_id": [1011],
        "customer_id": ["C008"],
        "order_date": ["2026-10-06"],
        "product": ["Tablet"],
        "quantity": [2],
        "unit_price": [0]
    })

    save_rejected_data(invalid_data, rejected_file)

    exported_data = pd.read_csv(rejected_file)

    assert rejected_file.exists()
    assert len(exported_data) == 1
    assert exported_data.loc[0, "order_id"] == 1011
    assert exported_data.loc[0, "unit_price"] == 0

def test_verify_database(tmp_path, valid_sales_data):
    database_file = tmp_path / "verification_test.db"

    transformed_data = transform_data(valid_sales_data)

    load_data(transformed_data, database_file)

    verified_data = verify_database(database_file)

    assert len(verified_data) == 1
    assert verified_data.loc[0, "order_id"] == 1001
    assert verified_data.loc[0, "revenue"] == 850

def test_main_runs_pipeline(tmp_path, monkeypatch):
    raw_file = tmp_path / "sales.csv"
    database_file = tmp_path / "processed" / "sales.db"
    rejected_file = tmp_path / "processed" / "rejected_records.csv"

    test_data = pd.DataFrame({
        "order_id": [1001, 1002],
        "customer_id": ["C001", "C002"],
        "order_date": ["2026-10-01", "2026-10-02"],
        "product": ["Laptop", "Tablet"],
        "quantity": [1, 2],
        "unit_price": [850, 0]
    })

    test_data.to_csv(raw_file, index=False)

    monkeypatch.setattr(etl, "RAW_FILE", raw_file)
    monkeypatch.setattr(etl, "DATABASE_FILE", database_file)
    monkeypatch.setattr(etl, "REJECTED_FILE", rejected_file)

    etl.main()

    with sqlite3.connect(database_file) as connection:
        loaded_data = pd.read_sql_query(
            "SELECT * FROM sales", connection
        )

    rejected_data = pd.read_csv(rejected_file)

    assert len(loaded_data) == 1
    assert loaded_data.loc[0, "order_id"] == 1001
    assert loaded_data.loc[0, "revenue"] == 850

    assert len(rejected_data) == 1
    assert rejected_data.loc[0, "order_id"] == 1002

def test_extract_data_file_not_found(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        extract_data(missing_file)

def test_extract_data_empty_file(tmp_path):
    empty_file = tmp_path / "empty.csv"
    empty_file.touch()

    with pytest.raises(pd.errors.EmptyDataError):
        extract_data(empty_file)

def test_extract_data_malformed_file(tmp_path):
    malformed_file = tmp_path / "malformed.csv"

    malformed_file.write_text(
        "order_id,customer_id,product\n"
        "1001,C001,Laptop\n"
        "1002,C002,Tablet,UnexpectedValue\n"
    )

    with pytest.raises(pd.errors.ParserError):
        extract_data(malformed_file)

#CAPLOG TESTING 

def test_main_logs_invalid_records(tmp_path, monkeypatch, caplog):
    raw_file = tmp_path / "sales.csv"
    database_file = tmp_path / "processed" / "sales.db"
    rejected_file = tmp_path / "processed" / "rejected_records.csv"

    test_data = pd.DataFrame({
        "order_id": [1001, 1002],
        "customer_id": ["C001", "C002"],
        "order_date": ["2026-10-01", "2026-10-02"],
        "product": ["Laptop", "Tablet"],
        "quantity": [1, 2],
        "unit_price": [850, 0]
    })

    test_data.to_csv(raw_file, index=False)

    monkeypatch.setattr(etl, "RAW_FILE", raw_file)
    monkeypatch.setattr(etl, "DATABASE_FILE", database_file)
    monkeypatch.setattr(etl, "REJECTED_FILE", rejected_file)

    etl.main()

    assert "1 records failed validation." in caplog.text

    assert any(
        record.levelname == "WARNING"
        and "1 records failed validation." in record.message
        for record in caplog.records
    )

def test_main_logs_database_load_failure(tmp_path, monkeypatch, caplog):
    raw_file = tmp_path / "sales.csv"
    database_file = tmp_path / "processed" / "sales.db"
    rejected_file = tmp_path / "processed" / "rejected_records.csv"

    test_data = pd.DataFrame({
        "order_id": [1001],
        "customer_id": ["C001"],
        "order_date": ["2026-10-01"],
        "product": ["Laptop"],
        "quantity": [1],
        "unit_price": [850]
    })

    test_data.to_csv(raw_file, index=False)

    monkeypatch.setattr(etl, "RAW_FILE", raw_file)
    monkeypatch.setattr(etl, "DATABASE_FILE", database_file)
    monkeypatch.setattr(etl, "REJECTED_FILE", rejected_file)

    def simulate_database_failure(sales_data, database_file):
        raise sqlite3.OperationalError("Simulated database failure")

    monkeypatch.setattr(etl, "load_data", simulate_database_failure)

    with pytest.raises(sqlite3.OperationalError):
        etl.main()

    assert "Database loading failed." in caplog.text

    assert any(
        record.levelname == "ERROR"
        and "Database loading failed." in record.message
        and record.exc_info is not None
        for record in caplog.records
    )

def test_extract_data_logs_file_not_found(tmp_path, caplog):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        extract_data(missing_file)

    assert "Source file not found:" in caplog.text

def test_extract_data_logs_empty_file(tmp_path, caplog):
    empty_file = tmp_path / "empty.csv"
    empty_file.touch()

    with pytest.raises(pd.errors.EmptyDataError):
        extract_data(empty_file)

    assert "Source CSV file is empty:" in caplog.text
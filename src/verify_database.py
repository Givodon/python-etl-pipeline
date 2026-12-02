import sqlite3
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = BASE_DIR / "data" / "processed" / "sales.db"


def verify_database(database_file):
    with sqlite3.connect(database_file) as connection:
        sales_data = pd.read_sql_query(
            "SELECT * FROM sales",
            connection
        )

    print(sales_data)
    print(f"\nTotal records in database: {len(sales_data)}")

    return sales_data


if __name__ == "__main__":
    verify_database(DATABASE_FILE)


import sqlite3
import logging
from pathlib import Path
import pandas as pd 

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

file_path = "data/raw/sales.csv"
sales_data = pd.read_csv(file_path) #convert csv into pandas data frame 

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = BASE_DIR / "data" / "raw" / "sales.csv"
DATABASE_FILE = BASE_DIR / "data" / "processed" / "sales.db"
REJECTED_FILE = ( BASE_DIR / "data" / "processed" / "rejected_records.csv")


#def extract_data(file_path):return pd.read_csv(file_path)

def extract_data(file_path):
    try:
        return pd.read_csv(file_path)


    except FileNotFoundError:
        logging.exception("Source file not found: %s", file_path)
        raise

    except pd.errors.EmptyDataError:
        logging.exception("Source CSV file is empty: %s", file_path)
        raise

def transform_data(sales_data): 
    sales_data =sales_data.copy()
    sales_data["order_date"] = pd.to_datetime( sales_data["order_date"], errors="coerce")
    sales_data["quantity"] = pd.to_numeric( sales_data["quantity"], errors="coerce")
    sales_data["unit_price"] = pd.to_numeric(sales_data["unit_price"], errors = "coerce")
    sales_data ["revenue"] = pd.to_numeric(sales_data["quantity"]*sales_data["unit_price"], errors = "coerce")
    return sales_data

# define function to validate data 

def validate_data (sales_data):
    valid_mask = (
        sales_data["order_id"].notna()
        & sales_data["customer_id"].notna()
        & sales_data["order_date"].notna()
        & sales_data["quantity"].gt(0)
        & sales_data["unit_price"].gt(0)
        & sales_data["product"].notna()
        & sales_data["product"].str.strip().ne("")
        & sales_data["product"].str.strip().str.len().ge(2)
        & sales_data["product"].str.strip().str.len().le(50)
    )     
    valid_records = sales_data.loc[valid_mask].copy()
    invalid_records = sales_data.loc[~valid_mask].copy()
    return valid_records, invalid_records

def load_data(sales_data, database_file):
    """Load valid sales records into a SQLite database."""
    database_file.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(database_file) as connection:
        sales_data.to_sql(
            "sales",
            connection,
            if_exists="replace",
            index=False,
        )
        
def save_rejected_data(invalid_records, rejected_file):
    rejected_file.parent.mkdir(parents=True, exist_ok=True)

    invalid_records.to_csv(
        rejected_file,
        index=False
    )

    logging.info("Rejected records saved to: %s", rejected_file)    

def main():
    """Run the complete ETL pipeline."""

    logging.info("Starting sales ETL pipeline...")
   

    # EXTRACT
    raw_data = extract_data(RAW_FILE)
    logging.info("Extracted records: %s", len(raw_data))
   
    # TRANSFORM
    transformed_data = transform_data(raw_data)

    # VALIDATE
    valid_records, invalid_records = validate_data(
        transformed_data
    )

    logging.info("Valid records: %s", len(valid_records))
    logging.info("Invalid records: %s", len(invalid_records))
    

    if not invalid_records.empty:
        logging.warning(
        "%s records failed validation.",
        len(invalid_records)
    )
      

    save_rejected_data(invalid_records, REJECTED_FILE)

    

    # LOAD
    try:
        load_data(valid_records, DATABASE_FILE)
    except Exception:
        logging.exception("Database loading failed.")
        raise
    logging.info("Database saved to: %s", DATABASE_FILE)
    logging.info("ETL pipeline completed successfully.")
    
   
    


if __name__ == "__main__":
    main()


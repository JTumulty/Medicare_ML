# src/etl.py
import pandas as pd
import sqlite3
from sqlalchemy import create_engine
import config

def load_csv_to_db(csv_path, table_name, engine, chunksize=50000):
    """
    Reads a CSV in chunks and appends it to a SQL table.
    """
    print(f"--> Processing {csv_path.name} into table '{table_name}'...")
    
    # Create an iterator that reads the file in chunks
    # dtype=str so pandas doesn't guess and mess up ICD codes
    csv_iterator = pd.read_csv(csv_path, chunksize=chunksize, dtype=str)
    
    chunk_count = 0
    total_rows = 0
    
    for chunk in csv_iterator:
        # Lowercase column names to avoid SQL casing headaches later
        chunk.columns = [c.lower() for c in chunk.columns]
        
        # 'append' adds to the table if it exists, creates it if it doesn't
        chunk.to_sql(table_name, engine, if_exists='append', index=False)
        
        chunk_count += 1
        total_rows += len(chunk)
        print(f"    Chunk {chunk_count} loaded. ({total_rows} rows total)")

    print(f"✔ Finished {table_name}.")

def run_pipeline():
    """
    Main orchestration function.
    Identifies files and runs the loader.
    """
    # Setup the database connection
    engine = create_engine(f"sqlite:///{config.DB_PATH}")
    
    # Map specific filenames to clean table names
    files_to_load = {
        'DE1_0_2008_Beneficiary_Summary_File_Sample_1.csv': 'beneficiary_2008',
        'DE1_0_2009_Beneficiary_Summary_File_Sample_1.csv': 'beneficiary_2009',
        'DE1_0_2010_Beneficiary_Summary_File_Sample_1.csv': 'beneficiary_2010',
        'DE1_0_2008_to_2010_Inpatient_Claims_Sample_1.csv': 'inpatient_claims',
        'DE1_0_2008_to_2010_Outpatient_Claims_Sample_1.csv': 'outpatient_claims',
        'DE1_0_2008_to_2010_Carrier_Claims_Sample_1A.csv': 'carrier_claims_A',
        'DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.csv': 'carrier_claims_B',
        'DE1_0_2008_to_2010_Prescription_Drug_Events_Sample_1.csv': 'prescription_events'
    }
    
    # 3. Loop through files and load them
    for filename, table_name in files_to_load.items():
        file_path = config.RAW_DATA_DIR / filename
        
        if file_path.exists():
            load_csv_to_db(file_path, table_name, engine)
        else:
            print(f"⚠ WARNING: Could not find {filename} in {config.RAW_DATA_DIR}")

if __name__ == "__main__":
    run_pipeline()
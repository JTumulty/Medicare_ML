# src/config.py
import os
import sys
from pathlib import Path

# Detect Environment & Set Base Path
if 'google.colab' in sys.modules:
    BASE_DIR = Path('/content/drive/My Drive/DataScience_Projects/Medicare_ML')
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

# Define Data Paths and Make Dirs
DATA_DIR = BASE_DIR / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(RAW_DATA_DIR, exist_ok=True)
os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

# Database Configuration
# Will create a SQLite DB in the processed folder
DB_NAME = 'medicare_claims.db'
DB_PATH = PROCESSED_DATA_DIR / DB_NAME
DB_CONNECTION_STRING = f"sqlite:///{DB_PATH}"

# Model and Plot Paths
MODEL_DIR = BASE_DIR / 'models'
PLOT_DIR = BASE_DIR / 'outputs' / 'plots'
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(PLOT_DIR, exist_ok=True)

# Global Constants
RANDOM_SEED = 42
TARGET_COL = 'unplanned_admission'

# Validation
def validate_paths():
    """Checks if critical directories exist."""
    if not RAW_DATA_DIR.exists():
        print(f"WARNING: Raw data directory not found at {RAW_DATA_DIR}")
    else:
        print(f"Config loaded. Raw data found at: {RAW_DATA_DIR}")

if __name__ == "__main__":
    validate_paths()
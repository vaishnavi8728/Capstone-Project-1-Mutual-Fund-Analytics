import pandas as pd
from pathlib import Path

# Project data directory
DATA_DIR = Path("data/raw")

# Find all CSV files
csv_files = list(DATA_DIR.glob("*.csv"))

print("Total CSV files found:", len(csv_files))

if len(csv_files) != 10:
    print("WARNING: Expected 10 CSV files.")

# Load and inspect each CSV file
datasets = {}

for file in csv_files:
    print("\n" + "=" * 70)
    print("DATASET:", file.name)
    print("=" * 70)

    try:
        df = pd.read_csv(file)

        # Store dataset
        datasets[file.stem] = df

        # Dataset shape
        print("\nSHAPE:")
        print(df.shape)

        # Column data types
        print("\nDATA TYPES:")
        print(df.dtypes)

        # First five records
        print("\nFIRST FIVE ROWS:")
        print(df.head())

        # Basic anomaly checks
        print("\nDATA QUALITY CHECKS:")
        print("Missing values:")
        print(df.isnull().sum())

        print("Duplicate rows:", df.duplicated().sum())

    except Exception as e:
        print("Error loading", file.name, ":", e)

print("\nDATA INGESTION COMPLETED.")
print("Successfully loaded datasets:", len(datasets))
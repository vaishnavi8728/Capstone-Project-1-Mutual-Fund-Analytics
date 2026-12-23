
import pandas as pd
from sqlalchemy import create_engine

# Connect to SQLite database
engine = create_engine("sqlite:///bluestock_mf.db")

# Load all 10 cleaned CSV files
files = [
    "01_fund_master",
    "02_nav_history",
    "03_aum_by_fund_house",
    "04_monthly_sip_inflows",
    "05_category_inflows",
    "06_industry_folio_count",
    "07_scheme_performance",
    "08_investor_transactions",
    "09_portfolio_holdings",
    "10_benchmark_indices"
]

for file in files:
    df = pd.read_csv(
        f"data/processed/{file}_cleaned.csv"
    )

    table_name = file.replace("-", "_")

    df.to_sql(
        table_name,
        engine,
        if_exists="replace",
        index=False
    )

    print(f"{table_name}: {len(df)} rows loaded")

print("\nAll 10 cleaned datasets loaded successfully!")

engine.dispose()

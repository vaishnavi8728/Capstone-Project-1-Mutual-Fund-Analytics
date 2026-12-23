
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("sqlite:///bluestock_mf.db")

# Read cleaned datasets
fund = pd.read_csv("data/processed/01_fund_master_cleaned.csv")
nav = pd.read_csv("data/processed/02_nav_history_cleaned.csv")
aum = pd.read_csv("data/processed/03_aum_by_fund_house_cleaned.csv")
performance = pd.read_csv("data/processed/07_scheme_performance_cleaned.csv")
transactions = pd.read_csv("data/processed/08_investor_transactions_cleaned.csv")

# Convert date columns
nav["date"] = pd.to_datetime(nav["date"], errors="raise")
aum["date"] = pd.to_datetime(aum["date"], errors="raise")
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="raise"
)

# Create date dimension from all required dates
all_dates = pd.concat([
    nav["date"],
    aum["date"],
    transactions["transaction_date"]
]).drop_duplicates().sort_values()

dim_date = pd.DataFrame({"full_date": all_dates.dt.strftime("%Y-%m-%d")})
dim_date["date_id"] = pd.to_datetime(dim_date["full_date"]).dt.strftime("%Y%m%d").astype(int)
date_values = pd.to_datetime(dim_date["full_date"])
dim_date["year"] = date_values.dt.year
dim_date["month"] = date_values.dt.month
dim_date["quarter"] = date_values.dt.quarter
dim_date = dim_date[["date_id", "full_date", "year", "month", "quarter"]]

# Create fund dimension
dim_fund = fund[
    ["amfi_code", "scheme_name", "fund_house", "category", "plan"]
].drop_duplicates(subset=["amfi_code"])

# Prepare NAV fact table
fact_nav = nav[["amfi_code", "date", "nav"]].copy()
fact_nav["date_id"] = pd.to_datetime(fact_nav["date"]).dt.strftime("%Y%m%d").astype(int)
fact_nav = fact_nav[["amfi_code", "date_id", "nav"]]

# Prepare transaction fact table
fact_transactions = transactions.copy()
fact_transactions["date_id"] = (
    fact_transactions["transaction_date"].dt.strftime("%Y%m%d").astype(int)
)
fact_transactions = fact_transactions[
    ["investor_id", "amfi_code", "date_id", "transaction_type",
     "amount_inr", "state", "city", "kyc_status"]
]

# Prepare performance fact table
fact_performance = performance[
    ["amfi_code", "return_1yr_pct", "return_3yr_pct",
     "return_5yr_pct", "benchmark_3yr_pct", "alpha", "beta",
     "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
     "max_drawdown_pct", "expense_ratio_pct", "aum_crore"]
]

# Prepare AUM fact table
fact_aum = aum.copy()
fact_aum["date_id"] = fact_aum["date"].dt.strftime("%Y%m%d").astype(int)
fact_aum = fact_aum[["fund_house", "date_id", "aum_crore"]]

# Verify foreign key references before loading
fund_codes = set(dim_fund["amfi_code"])
for name, df in [
    ("NAV", fact_nav),
    ("Transactions", fact_transactions),
    ("Performance", fact_performance)
]:
    missing = set(df["amfi_code"].dropna()) - fund_codes
    if missing:
        raise ValueError(f"{name} contains unknown AMFI codes: {missing}")

# Load into the existing SQLite schema
with engine.begin() as conn:
    conn.exec_driver_sql("PRAGMA foreign_keys = ON")

    # Clear old data in child-to-parent order
    for table in [
        "fact_nav", "fact_transactions", "fact_performance",
        "fact_aum", "dim_date", "dim_fund"
    ]:
        conn.exec_driver_sql(f"DELETE FROM {table}")

    # Load dimensions first
    dim_fund.to_sql("dim_fund", conn, if_exists="append", index=False)
    dim_date.to_sql("dim_date", conn, if_exists="append", index=False)

    # Load fact tables
    fact_nav.to_sql("fact_nav", conn, if_exists="append", index=False)
    fact_transactions.to_sql(
        "fact_transactions", conn, if_exists="append", index=False
    )
    fact_performance.to_sql(
        "fact_performance", conn, if_exists="append", index=False
    )
    fact_aum.to_sql("fact_aum", conn, if_exists="append", index=False)

    # Verify row counts
    print("\nSTAR SCHEMA TABLE ROW COUNTS")
    for table in [
        "dim_fund", "dim_date", "fact_nav",
        "fact_transactions", "fact_performance", "fact_aum"
    ]:
        count = conn.exec_driver_sql(
            f"SELECT COUNT(*) FROM {table}"
        ).scalar()
        print(f"{table}: {count} rows")

    # Check foreign key errors
    errors = conn.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
    print("\nForeign key errors:", len(errors))

engine.dispose()
print("\nStar schema loading completed successfully!")

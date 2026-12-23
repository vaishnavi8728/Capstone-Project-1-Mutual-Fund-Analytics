import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
def clean_nav_history(df):
    df["date"] = pd.to_datetime(
    df["date"],
    format="%Y-%m-%d",
    errors="coerce"
)

    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.sort_values(["amfi_code", "date"])

    df = df.drop_duplicates(
        subset=["amfi_code", "date"], keep="last"
    )

    df["nav"] = df.groupby("amfi_code")["nav"].ffill()

    df = df[df["nav"] > 0]

    return df
def clean_investor_transactions(df):
    df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    format="%Y-%m-%d",
    errors="coerce"
)

    df["amount_inr"] = pd.to_numeric(
        df["amount_inr"], errors="coerce"
    )

    df["transaction_type"] = (
        df["transaction_type"]
        .str.strip()
        .str.lower()
        .map({
            "sip": "SIP",
            "lumpsum": "Lumpsum",
            "lump sum": "Lumpsum",
            "redemption": "Redemption"
        })
    )

    df["kyc_status"] = (
        df["kyc_status"]
        .str.strip()
        .str.title()
    )

    df["kyc_valid"] = df["kyc_status"].isin(
        ["Verified", "Pending"]
    )

    df = df[df["amount_inr"] > 0]

    return df
def clean_scheme_performance(df):
    numeric_cols = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df["expense_ratio_valid"] = (
        df["expense_ratio_pct"].between(0.1, 2.5)
    )

    df["return_anomaly"] = (
        df[[
            "return_1yr_pct",
            "return_3yr_pct",
            "return_5yr_pct"
        ]].isna().any(axis=1)
    )

    return df
def clean_general(df):
    df = df.copy()

    df = df.drop_duplicates()

    for col in df.select_dtypes(include=["object", "string"]):
        df[col] = df[col].astype("string").str.strip()

    return df
def main():
    files = sorted(
    file for file in RAW_DIR.glob("*.csv")
    if file.name != "live_nav_data.csv"
)

    if not files:
        raise FileNotFoundError("No CSV files found in data/raw")

    for file in files:
        df = pd.read_csv(file)
        before = len(df)

        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_", regex=False)
        )

        df = clean_general(df)
        if file.stem == "02_nav_history":
            df = clean_nav_history(df)

        elif file.stem == "08_investor_transactions":
            df = clean_investor_transactions(df)

        elif file.stem == "07_scheme_performance":
            df = clean_scheme_performance(df)
        output = PROCESSED_DIR / f"{file.stem}_cleaned.csv"
        df.to_csv(output, index=False)

        print(f"\nFile: {file.name}")
        print(f"Source rows: {before}")
        print(f"Cleaned rows: {len(df)}")
        print(f"Saved to: {output}")

    print("\nData cleaning completed.")
    print(f"Processed files: {len(files)}")


if __name__ == "__main__":
    main()
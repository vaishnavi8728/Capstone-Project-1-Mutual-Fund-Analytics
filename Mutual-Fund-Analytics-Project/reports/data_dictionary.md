# Mutual Fund Data Dictionary

## Project overview

This project cleans mutual fund datasets and stores them in a SQLite star schema for analytical reporting.

## Source datasets

| Dataset | Description |
|---|---|
| nav_history.csv | Historical net asset values for mutual funds |
| investor_transactions.csv | Investor transaction records |
| scheme_performance.csv | Fund performance and expense ratios |

## Dimension tables

### dim_fund

| Column | Data type | Business definition |
|---|---|---|
| fund_id | INTEGER | Unique internal fund identifier |
| amfi_code | TEXT | AMFI scheme code |
| fund_name | TEXT | Name of the mutual fund |
| fund_house | TEXT | Asset management company |
| category | TEXT | Fund classification |
| expense_ratio | REAL | Fund operating expense percentage |

### dim_date

| Column | Data type | Business definition |
|---|---|---|
| date_id | INTEGER | Unique date identifier |
| full_date | TEXT | Calendar date in YYYY-MM-DD format |
| year | INTEGER | Calendar year |
| month | INTEGER | Calendar month |
| day | INTEGER | Day of the month |

## Fact tables

### fact_nav

| Column | Data type | Business definition |
|---|---|---|
| nav_id | INTEGER | Unique NAV record identifier |
| fund_id | INTEGER | Reference to dim_fund |
| date_id | INTEGER | Reference to dim_date |
| nav | REAL | Net asset value per unit |

### fact_transactions

| Column | Data type | Business definition |
|---|---|---|
| transaction_id | INTEGER | Unique transaction identifier |
| fund_id | INTEGER | Reference to dim_fund |
| date_id | INTEGER | Transaction date reference |
| transaction_type | TEXT | SIP, Lumpsum or Redemption |
| amount | REAL | Transaction amount |
| state | TEXT | Investor state |
| kyc_status | TEXT | KYC verification status |

### fact_performance

| Column | Data type | Business definition |
|---|---|---|
| performance_id | INTEGER | Unique performance record |
| fund_id | INTEGER | Reference to dim_fund |
| date_id | INTEGER | Reporting date reference |
| return_1y | REAL | One-year return percentage |
| return_3y | REAL | Three-year return percentage |
| return_5y | REAL | Five-year return percentage |
| expense_ratio | REAL | Expense ratio percentage |

### fact_aum

| Column | Data type | Business definition |
|---|---|---|
| aum_id | INTEGER | Unique AUM record |
| fund_id | INTEGER | Reference to dim_fund |
| date_id | INTEGER | Reporting date reference |
| aum | REAL | Assets under management |

## Data validation rules

- NAV must be greater than zero.
- Duplicate fund-date NAV records are removed.
- Missing NAV values are forward-filled within each fund.
- Transaction amounts must be greater than zero.
- Transaction types are standardized.
- KYC statuses are checked against allowed values.
- Expense ratios outside 0.1%–2.5% are flagged.
- Unusual return values are flagged for review.

## Source references

- Day 1 raw CSV datasets in `data/raw/`.
- Cleaned datasets in `data/processed/`.
- Database schema in `sql/schema.sql`.
- Cleaning logic in `data_cleaning.py`.

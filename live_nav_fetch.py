
import requests
import pandas as pd
from pathlib import Path

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

schemes = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

all_nav_data = []

for scheme_code, scheme_name in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        print(f"\nFetching: {scheme_name}")
        print("Scheme code:", scheme_code)

        meta = result.get("meta", {})
        nav_records = result.get("data", [])

        if not nav_records:
            print("No NAV records returned.")
            continue

        df = pd.DataFrame(nav_records)

        df["scheme_code"] = scheme_code
        df["scheme_name"] = scheme_name

        all_nav_data.append(df)

        print("Records fetched:", len(df))
        print(df.head())

    except requests.RequestException as e:
        print(f"API error for {scheme_code}: {e}")

    except (ValueError, TypeError) as e:
        print(f"Data parsing error for {scheme_code}: {e}")

if all_nav_data:

    combined_df = pd.concat(
        all_nav_data,
        ignore_index=True
    )

    output_file = RAW_DIR / "live_nav_data.csv"

    combined_df.to_csv(output_file, index=False)

    print("\nAll NAV data saved successfully.")
    print("Output:", output_file)
    print("Total records:", len(combined_df))

else:
    print("No NAV data could be fetched.")


import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

# Project folders
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "data" / "raw" / "live_nav"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# MFAPI scheme codes
SCHEMES = {
    "HDFC_Top_100": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841",
}

def fetch_nav(scheme_name, scheme_code):
    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching {scheme_name} ({scheme_code})...")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        result = response.json()

        if not isinstance(result, dict) or "data" not in result:
            raise ValueError("Unexpected API response format.")

        if not isinstance(result["data"], list) or not result["data"]:
            raise ValueError("No NAV records returned by the API.")

        records = pd.DataFrame(result["data"])

        required_columns = {"date", "nav"}
        if not required_columns.issubset(records.columns):
            raise ValueError("API response is missing date or nav fields.")

        records["date"] = pd.to_datetime(
            records["date"],
            format="%d-%m-%Y",
            errors="coerce"
        )

        records["nav"] = pd.to_numeric(
            records["nav"],
            errors="coerce"
        )

        records = records.dropna(subset=["date", "nav"])
        records = records[records["nav"] > 0]

        if records.empty:
            raise ValueError("No valid NAV records remain after cleaning.")

        records = records.sort_values("date").reset_index(drop=True)

        records["scheme_code"] = scheme_code
        records["scheme_name"] = scheme_name
        records["fetched_at_utc"] = datetime.now(
            timezone.utc
        ).isoformat()

        records = records[
            ["scheme_code", "scheme_name", "date",
             "nav", "fetched_at_utc"]
        ]

        output_file = OUTPUT_DIR / f"live_nav_{scheme_code}.csv"
        records.to_csv(output_file, index=False)

        print(f"SUCCESS: {len(records)} NAV records saved.")
        print(f"File: {output_file}")

        return {
            "scheme_name": scheme_name,
            "scheme_code": scheme_code,
            "records": len(records),
            "status": "SUCCESS",
            "message": "NAV history fetched and saved."
        }

    except (requests.RequestException, ValueError, KeyError) as error:
        print(f"FAILED: {scheme_name} - {error}")

        return {
            "scheme_name": scheme_name,
            "scheme_code": scheme_code,
            "records": 0,
            "status": "FAILED",
            "message": str(error)
        }


def main():
    print("=" * 60)
    print("BLUESTOCK - LIVE NAV API DATA FETCH")
    print("=" * 60)

    results = []

    for scheme_name, scheme_code in SCHEMES.items():
        results.append(fetch_nav(scheme_name, scheme_code))

    report = pd.DataFrame(results)

    report_file = OUTPUT_DIR / "live_nav_fetch_report.csv"
    report.to_csv(report_file, index=False)

    print("\n" + "=" * 60)
    print("FETCH SUMMARY")
    print("=" * 60)
    print(report.to_string(index=False))
    print(f"\nReport saved: {report_file}")

    successful = (report["status"] == "SUCCESS").sum()
    print(f"\nSuccessful schemes: {successful}/{len(SCHEMES)}")

    if successful != len(SCHEMES):
        print("Some schemes failed. Review the report before proceeding.")
    else:
        print("All six schemes fetched successfully.")


if __name__ == "__main__":
    main()
    

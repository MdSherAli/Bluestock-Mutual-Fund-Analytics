import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
NAV_DIR = PROJECT_DIR / "data" / "raw" / "live_nav"

files = sorted(NAV_DIR.glob("live_nav_*.csv"))
files = [f for f in files if f.name != "live_nav_fetch_report.csv"]

print("=" * 60)
print("LIVE NAV DATA VALIDATION")
print("=" * 60)

all_passed = True

for file in files:
    df = pd.read_csv(file)

    dates = pd.to_datetime(df["date"], errors="coerce")

    checks = {
        "Has records": len(df) > 0,
        "No missing dates": dates.notna().all(),
        "No missing NAV": df["nav"].notna().all(),
        "NAV values positive": (df["nav"] > 0).all(),
        "Dates sorted": dates.is_monotonic_increasing,
        "No duplicate dates": not dates.duplicated().any(),
    }

    passed = all(checks.values())
    all_passed = all_passed and passed

    print(f"\nFile: {file.name}")
    print(f"Records: {len(df)}")

    for check, result in checks.items():
        print(f"{check}: {'PASS' if result else 'FAIL'}")

    print(f"Overall: {'PASS' if passed else 'FAIL'}")

print("\n" + "=" * 60)
print("FINAL RESULT:", "ALL FILES VERIFIED" if all_passed and len(files) == 6
      else "VALIDATION NEEDS ATTENTION")
print("=" * 60)
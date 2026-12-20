
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

# 1. Inspect unusual SIP values
sip = pd.read_csv(RAW / "04_monthly_sip_inflows.csv")

print("\n--- SIP: Highest new account values ---")
print(
    sip.nlargest(5, "new_sip_accounts_lakh")[
        ["month", "new_sip_accounts_lakh", "yoy_growth_pct"]
    ].to_string(index=False)
)

print("\n--- SIP: Missing YoY growth records ---")
print(sip[sip["yoy_growth_pct"].isna()].to_string(index=False))


# 2. Inspect unusual scheme performance values
performance = pd.read_csv(RAW / "07_scheme_performance.csv")

print("\n--- Highest Sharpe ratios ---")
print(
    performance.nlargest(5, "sharpe_ratio")[
        ["amfi_code", "scheme_name", "sharpe_ratio", "sortino_ratio"]
    ].to_string(index=False)
)

print("\n--- Highest Sortino ratios ---")
print(
    performance.nlargest(5, "sortino_ratio")[
        ["amfi_code", "scheme_name", "sharpe_ratio", "sortino_ratio"]
    ].to_string(index=False)
)

print("\n--- Lowest annualised standard deviation ---")
print(
    performance.nsmallest(5, "std_dev_ann_pct")[
        ["amfi_code", "scheme_name", "std_dev_ann_pct"]
    ].to_string(index=False)
)

print("\nANOMALY INSPECTION COMPLETED")

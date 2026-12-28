from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "processed"

performance_file = DATA_DIR / "07_scheme_performance.csv"
fund_file = DATA_DIR / "01_fund_master.csv"


def recommend_funds(risk_appetite, top_n=3):

    valid_risks = ["Low", "Moderate", "High", "Very High"]

    if risk_appetite not in valid_risks:
        raise ValueError(
            f"Invalid risk appetite. Choose from {valid_risks}"
        )

    performance = pd.read_csv(performance_file)
    funds = pd.read_csv(fund_file)

    # Merge fund master information
    data = performance.merge(
        funds[
            [
                "amfi_code",
                "fund_manager",
                "sub_category",
                "min_sip_amount"
            ]
        ],
        on="amfi_code",
        how="left",
        validate="one_to_one"
    )

    # Match risk appetite
    matched = data[
        data["risk_grade"].str.strip().str.lower()
        == risk_appetite.lower()
    ].copy()

    # Remove records without valid Sharpe ratio
    matched["sharpe_ratio"] = pd.to_numeric(
        matched["sharpe_ratio"],
        errors="coerce"
    )

    matched = matched.dropna(
        subset=["sharpe_ratio"]
    )

    # Rank by Sharpe ratio
    recommendations = matched.sort_values(
        "sharpe_ratio",
        ascending=False
    ).head(top_n)

    return recommendations[
        [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "category",
            "risk_grade",
            "sharpe_ratio",
            "return_3yr_pct",
            "std_dev_ann_pct",
            "fund_manager",
            "min_sip_amount"
        ]
    ]


if __name__ == "__main__":

    print("=" * 75)
    print("BLUESTOCK MUTUAL FUND RECOMMENDER")
    print("=" * 75)

    print("\nAvailable Risk Categories:")
    print("1. Low")
    print("2. Moderate")
    print("3. High")
    print("4. Very High")

    choice = input("\nEnter your risk appetite: ").strip().title()

    try:

        result = recommend_funds(choice)

        print(f"\nTOP 3 FUNDS FOR {choice.upper()} RISK APPETITE")

        if result.empty:
            print("No matching funds found.")
        else:
            print(result.to_string(index=False))

    except ValueError as error:
        print("\nError:", error)

"""
Day 6: Fund Recommendation Engine
Project: Bluestock Fintech Mutual Fund Analytics Capstone

Input:  Investor risk appetite (Low / Moderate / High)
Output: Top 3 mutual fund schemes by Sharpe Ratio within the matching risk category
"""

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

RISK_MAP = {
    "low": ["Low", "Low to Moderate"],
    "moderate": ["Moderate", "Moderately High"],
    "high": ["High", "Very High"],
}


def load_data() -> pd.DataFrame:
    """Merge fund master metadata with computed performance metrics."""
    fund_master = pd.read_csv(DATA_DIR / "clean_fund_master.csv", dtype={"amfi_code": str})
    perf = pd.read_csv(DATA_DIR / "clean_performance.csv", dtype={"amfi_code": str})

    # Prefer Day 4 computed Sharpe values if available
    sharpe_path = DATA_DIR / "sharpe_values.csv"
    if sharpe_path.exists():
        sharpe_df = pd.read_csv(sharpe_path, dtype={"amfi_code": str})
        df = fund_master.merge(sharpe_df, on="amfi_code", how="left", suffixes=("", "_calc"))
        # Merge return_3yr / expense info from performance if missing
        extra_cols = [c for c in ["amfi_code", "return_3yr_pct", "alpha", "max_drawdown_pct"] if c in perf.columns]
        df = df.merge(perf[extra_cols], on="amfi_code", how="left")
    else:
        df = fund_master.merge(perf, on="amfi_code", how="left")

    return df


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Return top N funds by Sharpe ratio for the given risk appetite."""
    key = risk_appetite.strip().lower()
    if key not in RISK_MAP:
        raise ValueError(f"Invalid risk appetite '{risk_appetite}'. Choose from: Low, Moderate, High.")

    df = load_data()
    risk_col = "risk_category" if "risk_category" in df.columns else "risk_grade"
    sharpe_col = "sharpe_ratio" if "sharpe_ratio" in df.columns else [c for c in df.columns if "sharpe" in c.lower()][0]

    filtered = df[df[risk_col].isin(RISK_MAP[key])].copy()
    if filtered.empty:
        # Fallback to exact case-insensitive substring match
        filtered = df[df[risk_col].str.lower().str.contains(key, na=False)].copy()

    ranked = filtered.sort_values(sharpe_col, ascending=False).head(top_n)

    display_cols = [
        c
        for c in [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "sub_category",
            risk_col,
            sharpe_col,
            "expense_ratio_pct",
            "return_3yr_pct",
        ]
        if c in ranked.columns
    ]
    return ranked[display_cols].reset_index(drop=True)


def main():
    print("=== Bluestock Mutual Fund Recommender ===")
    for level in ["Low", "Moderate", "High"]:
        print(f"\n--- Top 3 Funds for {level} Risk Appetite ---")
        recs = recommend_funds(level, top_n=3)
        if recs.empty:
            print("No matching schemes found for this risk category.")
        else:
            print(recs.to_string(index=False))


if __name__ == "__main__":
    main()
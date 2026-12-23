"""
Day 6: Advanced Analytics & Risk Metrics
Project: Bluestock Fintech Mutual Fund Analytics Capstone

Generates:
- data/processed/var_cvar_report.csv
- reports/charts/17_rolling_sharpe_chart.png
- data/processed/cohort_analysis.csv
- data/processed/sip_continuity.csv
- data/processed/sector_hhi.csv
- reports/charts/18_sector_hhi_chart.png
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
CHARTS_DIR = BASE_DIR / "reports" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    """Load cleaned datasets needed for Day 6 analytics."""
    fund_master = pd.read_csv(DATA_DIR / "clean_fund_master.csv", dtype={"amfi_code": str})
    nav_history = pd.read_csv(DATA_DIR / "clean_nav.csv", dtype={"amfi_code": str})
    transactions = pd.read_csv(DATA_DIR / "clean_transactions.csv", dtype={"amfi_code": str})
    portfolio = pd.read_csv(DATA_DIR / "clean_portfolio_holdings.csv", dtype={"amfi_code": str})

    nav_history["date"] = pd.to_datetime(nav_history["date"])
    transactions["transaction_date"] = pd.to_datetime(transactions["transaction_date"])

    nav_history = nav_history.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    nav_history["daily_return"] = nav_history.groupby("amfi_code")["nav"].pct_change()
    return fund_master, nav_history, transactions, portfolio

def compute_var_cvar(fund_master: pd.DataFrame, nav_history: pd.DataFrame) -> pd.DataFrame:
    """Compute Historical 95% VaR and Conditional VaR (CVaR) per scheme."""
    records = []
    for code, grp in nav_history.groupby("amfi_code"):
        rets = grp["daily_return"].dropna()
        if rets.empty:
            continue
        var_95 = np.percentile(rets, 5)
        cvar_95 = rets[rets <= var_95].mean()
        records.append(
            {
                "amfi_code": code,
                "trading_days": len(rets),
                "var_95_daily_pct": round(var_95 * 100, 4),
                "cvar_95_daily_pct": round(cvar_95 * 100, 4),
                "worst_day_pct": round(rets.min() * 100, 4),
            }
        )

    df_var = pd.DataFrame(records).merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "category", "sub_category"]],
        on="amfi_code",
        how="left",
    )
    df_var = df_var.sort_values("var_95_daily_pct")  # Most negative (highest risk) first
    out_path = DATA_DIR / "var_cvar_report.csv"
    df_var.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name} ({len(df_var)} schemes)")
    return df_var


def plot_rolling_sharpe(fund_master: pd.DataFrame, nav_history: pd.DataFrame, top_n: int = 5):
    """Plot 90-day rolling annualised Sharpe Ratio for 5 representative schemes."""
    rf_daily = 0.065 / 252  # 6.5% RBI repo rate proxy

    # Pick 5 major schemes (first 5 equity/large-cap schemes with full history)
    equity_codes = (
        fund_master[fund_master["category"].str.lower() == "equity"]["amfi_code"]
        .head(top_n)
        .tolist()
    )
    name_map = dict(zip(fund_master["amfi_code"], fund_master["scheme_name"]))

    fig, ax = plt.subplots(figsize=(12, 6))
    for code in equity_codes:
        sub = nav_history[nav_history["amfi_code"] == code].copy()
        excess = sub["daily_return"] - rf_daily
        rolling_mean = excess.rolling(90).mean()
        rolling_std = sub["daily_return"].rolling(90).std()
        sub["rolling_sharpe_90d"] = (rolling_mean / rolling_std) * np.sqrt(252)
        ax.plot(sub["date"], sub["rolling_sharpe_90d"], label=name_map.get(code, code), linewidth=1.6)

    ax.axhline(0, color="gray", linestyle="--", linewidth=1)
    ax.axhline(1, color="green", linestyle=":", linewidth=1, label="Good Sharpe (1.0)")
    ax.set_title("Rolling 90-Day Annualised Sharpe Ratio (Top 5 Equity Funds)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rolling Sharpe Ratio")
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()

    out_path = CHARTS_DIR / "17_rolling_sharpe_chart.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"[OK] Saved {out_path.name}")


def compute_cohort_analysis(fund_master: pd.DataFrame, transactions: pd.DataFrame) -> pd.DataFrame:
    """Group investors by first transaction year and summarise behaviour."""
    tx = transactions.merge(fund_master[["amfi_code", "category"]], on="amfi_code", how="left")
    first_tx = tx.groupby("investor_id")["transaction_date"].min().dt.year.rename("cohort_year")
    tx = tx.merge(first_tx, on="investor_id", how="left")

    sip_tx = tx[tx["transaction_type"].str.upper() == "SIP"]

    # Most preferred category per cohort
    pref_cat = (
        tx.groupby(["cohort_year", "category"])["amount_inr"]
        .sum()
        .reset_index()
        .sort_values(["cohort_year", "amount_inr"], ascending=[True, False])
        .drop_duplicates("cohort_year")
        .set_index("cohort_year")["category"]
    )

    cohort = (
        tx.groupby("cohort_year")
        .agg(
            unique_investors=("investor_id", "nunique"),
            total_transactions=("transaction_date", "count"),
            total_invested_inr=("amount_inr", "sum"),
        )
        .reset_index()
    )
    sip_avg = sip_tx.groupby("cohort_year")["amount_inr"].mean().rename("avg_sip_amount_inr")
    cohort = cohort.merge(sip_avg, on="cohort_year", how="left")
    cohort["preferred_category"] = cohort["cohort_year"].map(pref_cat)
    cohort["avg_sip_amount_inr"] = cohort["avg_sip_amount_inr"].round(2)

    out_path = DATA_DIR / "cohort_analysis.csv"
    cohort.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name} ({len(cohort)} cohorts)")
    return cohort


def compute_sip_continuity(transactions: pd.DataFrame) -> pd.DataFrame:
    """For investors with 6+ SIP transactions, compute avg gap (days) and flag >35 days."""
    sip = transactions[transactions["transaction_type"].str.upper() == "SIP"].copy()
    sip = sip.sort_values(["investor_id", "transaction_date"])

    sip_counts = sip.groupby("investor_id").size()
    eligible_ids = sip_counts[sip_counts >= 6].index
    sip = sip[sip["investor_id"].isin(eligible_ids)].copy()

    sip["gap_days"] = sip.groupby("investor_id")["transaction_date"].diff().dt.days
    continuity = (
        sip.groupby("investor_id")
        .agg(
            sip_count=("transaction_date", "count"),
            avg_gap_days=("gap_days", "mean"),
            max_gap_days=("gap_days", "max"),
            total_sip_inr=("amount_inr", "sum"),
        )
        .reset_index()
    )
    continuity["avg_gap_days"] = continuity["avg_gap_days"].round(2)
    continuity["status"] = np.where(continuity["avg_gap_days"] > 35, "at-risk", "active")

    out_path = DATA_DIR / "sip_continuity.csv"
    continuity.to_csv(out_path, index=False)
    at_risk_pct = (continuity["status"] == "at-risk").mean() * 100
    print(f"[OK] Saved {out_path.name} ({len(continuity)} investors, {at_risk_pct:.1f}% at-risk)")
    return continuity


def compute_sector_hhi(fund_master: pd.DataFrame, portfolio: pd.DataFrame) -> pd.DataFrame:
    """Compute Herfindahl-Hirschman Index (HHI = sum(weight_pct^2)) of sector weights."""
    # Auto-detect weight column name
    weight_col = "weight_pct" if "weight_pct" in portfolio.columns else "weight"
    sector_weights = (
        portfolio.groupby(["amfi_code", "sector"])[weight_col]
        .sum()
        .reset_index()
    )
    sector_weights["weight_sq"] = sector_weights[weight_col] ** 2
    hhi = (
        sector_weights.groupby("amfi_code")["weight_sq"]
        .sum()
        .reset_index()
        .rename(columns={"weight_sq": "sector_hhi"})
    )
    hhi["sector_hhi"] = hhi["sector_hhi"].round(2)
    hhi["concentration_level"] = pd.cut(
        hhi["sector_hhi"],
        bins=[-1, 1500, 2500, 100000],
        labels=["Diversified (<1500)", "Moderately Concentrated (1500-2500)", "Highly Concentrated (>2500)"],
    )
    hhi = hhi.merge(
        fund_master[["amfi_code", "scheme_name", "fund_house", "sub_category"]],
        on="amfi_code",
        how="left",
    ).sort_values("sector_hhi", ascending=False)

    out_path = DATA_DIR / "sector_hhi.csv"
    hhi.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name} ({len(hhi)} equity schemes)")

    # Chart: Top 15 most concentrated funds by HHI
    top_hhi = hhi.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top_hhi["scheme_name"], top_hhi["sector_hhi"], color="#2563EB")
    ax.axvline(1500, color="orange", linestyle="--", linewidth=1, label="Moderate (1500)")
    ax.axvline(2500, color="red", linestyle="--", linewidth=1, label="High (2500)")
    ax.set_title("Sector Concentration (HHI) — Top 15 Equity Mutual Funds", fontsize=12, fontweight="bold")
    ax.set_xlabel("Herfindahl-Hirschman Index (HHI)")
    ax.legend(fontsize=8)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()

    chart_path = CHARTS_DIR / "18_sector_hhi_chart.png"
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)
    print(f"[OK] Saved {chart_path.name}")
    return hhi


def main():
    print("=== Running Day 6 Advanced Analytics ===")
    fund_master, nav_history, transactions, portfolio = load_data()
    compute_var_cvar(fund_master, nav_history)
    plot_rolling_sharpe(fund_master, nav_history, top_n=5)
    compute_cohort_analysis(fund_master, transactions)
    compute_sip_continuity(transactions)
    compute_sector_hhi(fund_master, portfolio)
    print("=== Day 6 Complete ===")


if __name__ == "__main__":
    main()
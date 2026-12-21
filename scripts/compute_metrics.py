from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import linregress

# Project paths (relative to script location — no hard-coded paths)
ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "data" / "processed"

TRADING_DAYS = 252
RISK_FREE_RATE = 0.065  # 6.5% RBI repo rate proxy


def load_data():
    nav = pd.read_csv(
        PROCESSED_DIR / "clean_nav.csv",
        dtype={"amfi_code": str},
        parse_dates=["date"],
    )
    fund = pd.read_csv(
        PROCESSED_DIR / "clean_fund_master.csv",
        dtype={"amfi_code": str},
    )
    bench = pd.read_csv(
        PROCESSED_DIR / "clean_benchmark_indices.csv",
        parse_dates=["date"],
    )
    perf = pd.read_csv(
        PROCESSED_DIR / "clean_performance.csv",
        dtype={"amfi_code": str},
    )
    return nav, fund, bench, perf


def compute_returns(nav: pd.DataFrame) -> pd.DataFrame:
    df = nav.sort_values(["amfi_code", "date"]).copy()
    # Explicit formula: (NAV_t / NAV_{t-1}) - 1
    df["daily_return"] = df.groupby("amfi_code")["nav"].pct_change()
    return df


def compute_cagr_period(series: pd.Series, years: int) -> float:
    n_obs = years * TRADING_DAYS
    if len(series) < n_obs + 1:
        return np.nan
    start_nav = series.iloc[-(n_obs + 1)]
    end_nav = series.iloc[-1]
    if start_nav <= 0:
        return np.nan
    return (end_nav / start_nav) ** (1 / years) - 1


def build_cagr_report(returns_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for code, g in returns_df.groupby("amfi_code"):
        g = g.sort_values("date")
        valid_r = g["daily_return"].dropna()
        n = len(valid_r)
        ann_return = (1 + valid_r).prod() ** (TRADING_DAYS / n) - 1 if n > 0 else np.nan
        rows.append(
            {
                "amfi_code": code,
                "n_trading_days": n,
                "ann_return_pct": round(ann_return * 100, 2) if pd.notna(ann_return) else np.nan,
                "cagr_1yr_pct": round(compute_cagr_period(g["nav"], 1) * 100, 2),
                "cagr_3yr_pct": round(compute_cagr_period(g["nav"], 3) * 100, 2),
                "cagr_5yr_pct": round(compute_cagr_period(g["nav"], 5) * 100, 2),
            }
        )
    return pd.DataFrame(rows)


def compute_sharpe_sortino(returns_df: pd.DataFrame, rf_annual: float = RISK_FREE_RATE):
    rf_daily = rf_annual / TRADING_DAYS
    sharpe_rows, sortino_rows = [], []

    for code, g in returns_df.groupby("amfi_code"):
        r = g["daily_return"].dropna()
        excess = r - rf_daily

        std_daily = r.std(ddof=1)
        sharpe = (excess.mean() / std_daily) * np.sqrt(TRADING_DAYS) if std_daily > 0 else np.nan

        downside = r[r < 0]
        downside_std = downside.std(ddof=1) if len(downside) > 1 else np.nan
        sortino = (
            (excess.mean() / downside_std) * np.sqrt(TRADING_DAYS)
            if pd.notna(downside_std) and downside_std > 0
            else np.nan
        )

        sharpe_rows.append(
            {
                "amfi_code": code,
                "ann_vol_pct": round(std_daily * np.sqrt(TRADING_DAYS) * 100, 2)
                if pd.notna(std_daily)
                else np.nan,
                "sharpe_ratio": round(sharpe, 3) if pd.notna(sharpe) else np.nan,
            }
        )
        sortino_rows.append(
            {
                "amfi_code": code,
                "downside_dev_pct": round(downside_std * np.sqrt(TRADING_DAYS) * 100, 2)
                if pd.notna(downside_std)
                else np.nan,
                "sortino_ratio": round(sortino, 3) if pd.notna(sortino) else np.nan,
            }
        )

    return pd.DataFrame(sharpe_rows), pd.DataFrame(sortino_rows)


def compute_alpha_beta(
    returns_df: pd.DataFrame,
    bench: pd.DataFrame,
    index_name: str = "NIFTY100",
) -> pd.DataFrame:
    idx_col = "index_name" if "index_name" in bench.columns else bench.columns[1]
    val_col = "close" if "close" in bench.columns else bench.columns[2]

    b = (
        bench[bench[idx_col].str.contains(index_name, case=False, na=False)]
        .sort_values("date")
        .copy()
    )
    if b.empty:
        raise ValueError(
            f"Could not find '{index_name}' in benchmark CSV. "
            f"Available: {bench[idx_col].unique()[:10]}"
        )
    b["bench_return"] = b[val_col].pct_change()
    b = b[["date", "bench_return"]].dropna()

    rows = []
    for code, g in returns_df.groupby("amfi_code"):
        merged = g[["date", "daily_return"]].dropna().merge(b, on="date", how="inner")
        if len(merged) < 30:
            rows.append(
                {
                    "amfi_code": code,
                    "beta_ols": np.nan,
                    "alpha_ols_ann_pct": np.nan,
                    "r_squared": np.nan,
                    "n_obs": len(merged),
                }
            )
            continue
        res = linregress(merged["bench_return"], merged["daily_return"])
        rows.append(
            {
                "amfi_code": code,
                "beta_ols": round(res.slope, 3),
                "alpha_ols_ann_pct": round(res.intercept * TRADING_DAYS * 100, 2),
                "r_squared": round(res.rvalue**2, 3),
                "n_obs": len(merged),
            }
        )
    return pd.DataFrame(rows)


def compute_max_drawdown(returns_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for code, g in returns_df.groupby("amfi_code"):
        g = g.sort_values("date").copy()
        g["running_max"] = g["nav"].cummax()
        g["drawdown"] = (g["nav"] / g["running_max"]) - 1
        trough_idx = g["drawdown"].idxmin()
        trough_date = g.loc[trough_idx, "date"]
        max_dd = g.loc[trough_idx, "drawdown"]
        peak_idx = g.loc[:trough_idx, "nav"].idxmax()
        peak_date = g.loc[peak_idx, "date"]

        rows.append(
            {
                "amfi_code": code,
                "max_drawdown_pct": round(max_dd * 100, 2),
                "peak_date": peak_date.strftime("%Y-%m-%d"),
                "trough_date": trough_date.strftime("%Y-%m-%d"),
            }
        )
    return pd.DataFrame(rows)

def build_fund_scorecard(
    cagr_df: pd.DataFrame,
    sharpe_df: pd.DataFrame,
    sortino_df: pd.DataFrame,
    alpha_beta_df: pd.DataFrame,
    dd_df: pd.DataFrame,
    fund: pd.DataFrame,
) -> pd.DataFrame:
    df = (
        fund[["amfi_code", "fund_house", "scheme_name", "category", "sub_category", "expense_ratio_pct"]]
        .merge(cagr_df[["amfi_code", "ann_return_pct", "cagr_1yr_pct", "cagr_3yr_pct"]], on="amfi_code")
        .merge(sharpe_df, on="amfi_code")
        .merge(sortino_df, on="amfi_code")
        .merge(alpha_beta_df[["amfi_code", "beta_ols", "alpha_ols_ann_pct", "r_squared"]], on="amfi_code")
        .merge(dd_df[["amfi_code", "max_drawdown_pct", "peak_date", "trough_date"]], on="amfi_code")
    )

    # Percentile ranks scaled 0–100 within each category (so Equity & Debt compete fairly)
    df["rank_3yr"] = df.groupby("category")["cagr_3yr_pct"].rank(pct=True) * 100
    df["rank_sharpe"] = df.groupby("category")["sharpe_ratio"].rank(pct=True) * 100
    df["rank_alpha"] = df.groupby("category")["alpha_ols_ann_pct"].rank(pct=True) * 100
    # Lower expense_ratio_pct is better -> ascending=False puts lowest at 100
    df["rank_expense"] = df.groupby("category")["expense_ratio_pct"].rank(pct=True, ascending=False) * 100
    # max_drawdown_pct is negative (-11% > -18%), so ascending=True puts smallest drawdown at 100
    df["rank_max_dd"] = df.groupby("category")["max_drawdown_pct"].rank(pct=True, ascending=True) * 100

    df["composite_score"] = (
        0.30 * df["rank_3yr"]
        + 0.25 * df["rank_sharpe"]
        + 0.20 * df["rank_alpha"]
        + 0.15 * df["rank_expense"]
        + 0.10 * df["rank_max_dd"]
    ).round(2)

    df = df.sort_values(["category", "composite_score"], ascending=[True, False]).reset_index(drop=True)
    return df


def compute_tracking_error(
    returns_df: pd.DataFrame,
    bench: pd.DataFrame,
    index_name: str = "NIFTY100",
) -> pd.DataFrame:
    idx_col = "index_name" if "index_name" in bench.columns else bench.columns[1]
    val_col = "close" if "close" in bench.columns else bench.columns[2]

    b = (
        bench[bench[idx_col].str.contains(index_name, case=False, na=False)]
        .sort_values("date")
        .copy()
    )
    b["bench_return"] = b[val_col].pct_change()
    b = b[["date", "bench_return"]].dropna()

    rows = []
    for code, g in returns_df.groupby("amfi_code"):
        merged = g[["date", "daily_return"]].dropna().merge(b, on="date", how="inner")
        if len(merged) < 30:
            rows.append({"amfi_code": code, "tracking_error_pct": np.nan})
            continue
        active_diff = merged["daily_return"] - merged["bench_return"]
        te_ann = active_diff.std(ddof=1) * np.sqrt(TRADING_DAYS) * 100
        rows.append({"amfi_code": code, "tracking_error_pct": round(te_ann, 2)})
    return pd.DataFrame(rows)

def main():
    nav, fund, bench, perf = load_data()

    returns_df = compute_returns(nav)
    returns_df.to_csv(OUT_DIR / "returns_computed.csv", index=False)

    cagr_df = build_cagr_report(returns_df).merge(
        fund[["amfi_code", "scheme_name", "category", "sub_category"]],
        on="amfi_code",
        how="left",
    )
    cagr_df.to_csv(OUT_DIR / "cagr_report.csv", index=False)

    sharpe_df, sortino_df = compute_sharpe_sortino(returns_df)
    sharpe_df.to_csv(OUT_DIR / "sharpe_values.csv", index=False)
    sortino_df.to_csv(OUT_DIR / "sortino_values.csv", index=False)

    alpha_beta_df = compute_alpha_beta(returns_df, bench)
    alpha_beta_df.to_csv(OUT_DIR / "alpha_beta.csv", index=False)

    dd_df = compute_max_drawdown(returns_df)
    dd_df.to_csv(OUT_DIR / "max_drawdown.csv", index=False)

    te_df = compute_tracking_error(returns_df, bench, index_name="NIFTY100")
    scorecard_df = build_fund_scorecard(
        cagr_df, sharpe_df, sortino_df, alpha_beta_df, dd_df, fund
    ).merge(te_df, on="amfi_code", how="left")
    scorecard_df.to_csv(OUT_DIR / "fund_scorecard.csv", index=False)

    print(f"fund_scorecard.csv:   {scorecard_df.shape}")
    print("\nTop 5 Equity by Composite Score:")
    print(
        scorecard_df[scorecard_df["category"] == "Equity"][
            ["amfi_code", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "expense_ratio_pct", "max_drawdown_pct", "tracking_error_pct", "composite_score"]
        ]
        .head(5)
        .to_string(index=False)
    )
    
    print(f"returns_computed.csv: {returns_df.shape}")
    print(f"cagr_report.csv:      {cagr_df.shape}")
    print(f"sharpe_values.csv:    {sharpe_df.shape}")
    print(f"sortino_values.csv:   {sortino_df.shape}")
    print(f"alpha_beta.csv:       {alpha_beta_df.shape}")
    print(f"max_drawdown.csv:     {dd_df.shape}")

    summary = (
        cagr_df[["amfi_code", "scheme_name", "category", "cagr_3yr_pct"]]
        .merge(sharpe_df, on="amfi_code")
        .merge(alpha_beta_df[["amfi_code", "beta_ols", "alpha_ols_ann_pct"]], on="amfi_code")
        .merge(dd_df[["amfi_code", "max_drawdown_pct"]], on="amfi_code")
    )
    print("\nTop 5 Equity by Sharpe:")
    print(
        summary[summary["category"] == "Equity"]
        .sort_values("sharpe_ratio", ascending=False)
        .head(5)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
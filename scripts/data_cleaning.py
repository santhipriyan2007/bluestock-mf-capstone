from pathlib import Path
import pandas as pd
import numpy as np

# Project-relative paths (safe across machines)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

def load_csv(filename: str, dtype_map: dict | None = None) -> pd.DataFrame:
    return pd.read_csv(
        RAW_DIR / filename,
        encoding="utf-8-sig",
        dtype=dtype_map or {},
    )

def clean_nav_history() -> pd.DataFrame:
    df = load_csv("02_nav_history.csv", {"amfi_code": str})
    df["amfi_code"] = df["amfi_code"].str.strip()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    # Drop invalid dates or non-positive NAVs
    df = df.dropna(subset=["date"]).copy()
    df = df[df["nav"] > 0].copy()

    # Sort and deduplicate per (amfi_code, date)
    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(
        subset=["amfi_code", "date"], keep="last"
    )

    # Reindex each fund to full business-day range and forward-fill holidays
    filled_parts = []
    for code, grp in df.groupby("amfi_code", sort=False):
        bday_idx = pd.date_range(grp["date"].min(), grp["date"].max(), freq="B")
        g = grp.set_index("date").reindex(bday_idx)
        g["amfi_code"] = code
        g["nav"] = g["nav"].ffill()
        g = g.reset_index().rename(columns={"index": "date"})
        filled_parts.append(g)

    out = pd.concat(filled_parts, ignore_index=True)
    # Correct daily return formula: (nav_t / nav_{t-1}) - 1
    out["daily_return_pct"] = (
        out.groupby("amfi_code")["nav"].pct_change() * 100
    ).round(4)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    out.to_csv(PROCESSED_DIR / "clean_nav.csv", index=False)
    print(f"clean_nav.csv -> {out.shape}")
    return out

def clean_transactions() -> pd.DataFrame:
    df = load_csv("08_investor_transactions.csv", {"amfi_code": str, "investor_id": str})
    df["amfi_code"] = df["amfi_code"].str.strip()
    df["investor_id"] = df["investor_id"].str.strip()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    # Standardize categorical text fields
    tx_map = {
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption",
        "redeem": "Redemption",
    }
    df["transaction_type"] = (
        df["transaction_type"].astype(str).str.strip().str.lower().map(tx_map)
        .fillna(df["transaction_type"].astype(str).str.strip())
    )
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()

    # Validate
    df = df.dropna(subset=["transaction_date", "amount_inr"])
    df = df[df["amount_inr"] > 0].drop_duplicates()
    df["transaction_date"] = df["transaction_date"].dt.strftime("%Y-%m-%d")
    df.to_csv(PROCESSED_DIR / "clean_transactions.csv", index=False)
    print(f"clean_transactions.csv -> {df.shape}")
    return df

def clean_performance() -> pd.DataFrame:
    df = load_csv("07_scheme_performance.csv", {"amfi_code": str})
    df["amfi_code"] = df["amfi_code"].str.strip()

    numeric_cols = [
        c for c in df.columns if c not in ("amfi_code", "scheme_name", "fund_house", "category")
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Flag negative Sharpe ratios (do not drop them)
    if "sharpe_ratio" in df.columns:
        df["is_negative_sharpe"] = (df["sharpe_ratio"] < 0).astype(int)

    # Check expense_ratio_pct bounds if present (0.1% to 2.5%)
    if "expense_ratio_pct" in df.columns:
        out_of_range = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
        if not out_of_range.empty:
            print(f"  [WARN] {len(out_of_range)} funds with expense_ratio_pct outside [0.1, 2.5]")

    df.to_csv(PROCESSED_DIR / "clean_performance.csv", index=False)
    print(f"clean_performance.csv -> {df.shape}")
    return df

def clean_passthrough(raw_name: str, out_name: str, str_cols: list[str] | None = None) -> None:
    dtype_map = {c: str for c in (str_cols or [])}
    df = load_csv(raw_name, dtype_map).drop_duplicates()
    for col in (str_cols or []):
        if col in df.columns:
            df[col] = df[col].str.strip()
    df.to_csv(PROCESSED_DIR / out_name, index=False)
    print(f"{out_name} -> {df.shape}")

if __name__ == "__main__":
    clean_nav_history()
    clean_transactions()
    clean_performance()
    clean_passthrough("01_fund_master.csv", "clean_fund_master.csv", ["amfi_code"])
    clean_passthrough("03_aum_by_fund_house.csv", "clean_aum_by_fund_house.csv")
    clean_passthrough("04_monthly_sip_inflows.csv", "clean_monthly_sip_inflows.csv")
    clean_passthrough("05_category_inflows.csv", "clean_category_inflows.csv")
    clean_passthrough("06_industry_folio_count.csv", "clean_industry_folio_count.csv")
    clean_passthrough("09_portfolio_holdings.csv", "clean_portfolio_holdings.csv", ["amfi_code"])
    clean_passthrough("10_benchmark_indices.csv", "clean_benchmark_indices.csv")
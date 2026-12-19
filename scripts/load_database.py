from pathlib import Path
import sqlite3
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
DB_PATH = PROJECT_ROOT / "db" / "bluestock_mf.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def read_clean(name: str, dtype: dict | None = None) -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / name, dtype=dtype or {})


def build_dim_date(nav_df: pd.DataFrame, tx_df: pd.DataFrame) -> pd.DataFrame:
    all_dates = pd.concat(
        [pd.to_datetime(nav_df["date"]), pd.to_datetime(tx_df["transaction_date"])]
    ).dropna()
    date_range = pd.date_range(all_dates.min(), all_dates.max(), freq="D")
    return pd.DataFrame({
        "date_id": date_range.strftime("%Y-%m-%d"),
        "year": date_range.year,
        "month": date_range.month,
        "quarter": date_range.quarter,
        "day_of_week": date_range.dayofweek,
        "is_weekday": (date_range.dayofweek < 5).astype(int),
    })


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()  # Clean rebuild for idempotency

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    # Load cleaned CSVs
    fund_df = read_clean("clean_fund_master.csv", {"amfi_code": str})
    nav_df = read_clean("clean_nav.csv", {"amfi_code": str})
    tx_df = read_clean("clean_transactions.csv", {"amfi_code": str, "investor_id": str})
    perf_df = read_clean("clean_performance.csv", {"amfi_code": str})
    port_df = read_clean("clean_portfolio_holdings.csv", {"amfi_code": str})
    aum_df = read_clean("clean_aum_by_fund_house.csv")
    sip_df = read_clean("clean_monthly_sip_inflows.csv")

    # 1. Dimensions first (required for FK constraints)
    fund_df.to_sql("dim_fund", conn, if_exists="append", index=False)
    dim_date_df = build_dim_date(nav_df, tx_df)
    dim_date_df.to_sql("dim_date", conn, if_exists="append", index=False)

    # 2. Facts
    nav_df.rename(columns={"date": "nav_date"}).to_sql(
        "fact_nav", conn, if_exists="append", index=False
    )
    tx_df.to_sql("fact_transactions", conn, if_exists="append", index=False)

    perf_cols = [
        "amfi_code", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
        "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio",
        "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct",
        "morningstar_rating", "risk_grade", "is_negative_sharpe",
    ]
    perf_df[perf_cols].rename(columns={"alpha": "alpha_excess_pct"}).to_sql(
        "fact_performance", conn, if_exists="append", index=False
    )

    port_df.to_sql("fact_portfolio", conn, if_exists="append", index=False)
    aum_df.to_sql("fact_aum", conn, if_exists="append", index=False)
    sip_df.to_sql("fact_sip_industry", conn, if_exists="append", index=False)

    conn.commit()

    # Verify row counts
    tables = [
        "dim_fund", "dim_date", "fact_nav", "fact_transactions",
        "fact_performance", "fact_portfolio", "fact_aum", "fact_sip_industry",
    ]
    print(f"Loaded SQLite DB: {DB_PATH}")
    for tbl in tables:
        count = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  {tbl:<20} -> {count:>6,} rows")

    conn.close()


if __name__ == "__main__":
    main()
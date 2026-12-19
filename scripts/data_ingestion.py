from pathlib import Path
import pandas as pd

# Resolve path relative to this script so it works from any directory
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

def load_and_inspect():
    csv_files = sorted(RAW_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {RAW_DIR}")

    datasets = {}
    for file_path in csv_files:
        # Read amfi_code as string to prevent int/str join mismatches later
        df = pd.read_csv(
            file_path,
            dtype={"amfi_code": str},
            encoding="utf-8-sig",
        )
        datasets[file_path.name] = df

        print(f"\n=== {file_path.name} ===")
        print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} cols")
        nulls = df.isnull().sum()
        nulls = nulls[nulls > 0]
        print("Nulls:", nulls.to_dict() if not nulls.empty else "None")
        print("Columns & Dtypes:", {col: str(dt) for col, dt in df.dtypes.items()})

    # Referential integrity check: fund_master vs nav_history
    master_key = "01_fund_master.csv"
    nav_key = "02_nav_history.csv"
    if master_key in datasets and nav_key in datasets:
        master_codes = set(datasets[master_key]["amfi_code"].dropna().str.strip())
        nav_codes = set(datasets[nav_key]["amfi_code"].dropna().str.strip())

        missing_in_nav = master_codes - nav_codes
        extra_in_nav = nav_codes - master_codes

        print("\n=== AMFI Code Validation ===")
        print(f"Unique codes in fund_master: {len(master_codes)}")
        print(f"Unique codes in nav_history: {len(nav_codes)}")
        print(f"In master but missing in nav: {missing_in_nav or 'None'}")
        print(f"In nav but missing in master: {extra_in_nav or 'None'}")

    return datasets

if __name__ == "__main__":
    load_and_inspect()
from pathlib import Path
import requests
import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

SCHEMES = {
    "125497": "hdfc_top_100",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip",
}

def fetch_and_save(code: str, label: str) -> None:
    url = f"https://api.mfapi.in/mf/{code}"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    data = payload.get("data", [])
    if not data:
        print(f"[WARN] No data returned for {code} ({label})")
        return

    df = pd.DataFrame(data)
    df["amfi_code"] = code
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.sort_values("date").reset_index(drop=True)

    out_path = RAW_DIR / f"live_nav_{code}_{label}.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] {code} ({label}): {len(df):,} rows -> {out_path.name}")

if __name__ == "__main__":
    for code, label in SCHEMES.items():
        try:
            fetch_and_save(code, label)
        except Exception as e:
            print(f"[ERROR] Failed {code} ({label}): {e}")
from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
csv_files = sorted(RAW_DIR.glob("*.csv"))

for p in csv_files:
    df = pd.read_csv(p)
    print(f"\n=== {p.name} | shape={df.shape} ===")
    print(df.dtypes)
    print(df.head(3))

fund_master_path = RAW_DIR / "fund_master.csv"
nav_hist_path = RAW_DIR / "nav_history (1).csv"

if fund_master_path.exists():
    fm = pd.read_csv(fund_master_path)
    for col in ["fund_house", "category", "sub_category", "risk_category"]:
        if col in fm.columns:
            print(f"\nUnique {col}:", fm[col].dropna().unique().tolist())

    if nav_hist_path.exists() and "amfi_code" in fm.columns:
        nh = pd.read_csv(nav_hist_path)
        fm_codes = set(fm["amfi_code"].astype(str).str.strip())
        nh_codes = set(nh["amfi_code"].astype(str).str.strip())
        missing = sorted(fm_codes - nh_codes)
        print(f"\nAMFI Validation: total={len(fm_codes)}, missing_in_nav={len(missing)}")
        if missing:
            print("Missing codes:", missing)
        else:
            print("Data Quality Summary: All AMFI codes in fund_master exist in nav_history.")
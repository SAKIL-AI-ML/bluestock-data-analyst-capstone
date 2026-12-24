from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

RAW_DIR = Path("data/raw")
PROC_DIR = Path("data/processed")
PROC_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path("bluestock_mf.db")

# 1) Clean nav_history (1).csv
nav = pd.read_csv(RAW_DIR / "nav_history (1).csv")
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav = nav.dropna(subset=["amfi_code", "date"])
nav = nav.sort_values(["amfi_code", "date"]).drop_duplicates(subset=["amfi_code", "date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav["nav"] = nav.groupby("amfi_code")["nav"].ffill()
nav = nav[nav["nav"] > 0].copy()
nav["date"] = nav["date"].dt.strftime("%Y-%m-%d")
nav.to_csv(PROC_DIR / "nav_history.csv", index=False)

# 2) Clean investor_transactions.csv
tx = pd.read_csv(RAW_DIR / "investor_transactions.csv")
tx["transaction_date"] = pd.to_datetime(tx["transaction_date"], errors="coerce").dt.strftime("%Y-%m-%d")
tx["transaction_type"] = tx["transaction_type"].astype(str).str.strip().str.title()
tx["transaction_type"] = tx["transaction_type"].replace({"Sip": "SIP", "Lump Sum": "Lumpsum"})
tx = tx[tx["transaction_type"].isin(["SIP", "Lumpsum", "Redemption"])]
tx["amount_inr"] = pd.to_numeric(tx["amount_inr"], errors="coerce")
tx = tx[tx["amount_inr"] > 0].copy()
print("KYC status unique values:", tx["kyc_status"].dropna().unique().tolist())
tx.to_csv(PROC_DIR / "investor_transactions.csv", index=False)

# 3) Clean scheme_performance.csv
sp = pd.read_csv(RAW_DIR / "scheme_performance.csv")
ret_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
for c in ret_cols:
    sp[c] = pd.to_numeric(sp[c], errors="coerce")
sp["expense_ratio_pct"] = pd.to_numeric(sp["expense_ratio_pct"], errors="coerce")
sp["expense_flag"] = ~sp["expense_ratio_pct"].between(0.1, 2.5)
print("Expense ratio out-of-range (0.1%-2.5%) count:", int(sp["expense_flag"].sum()))
sp.to_csv(PROC_DIR / "scheme_performance.csv", index=False)

# Copy/clean remaining 7 CSVs to data/processed/
others = [
    "aum_by_fund_house.csv",
    "benchmark_indices.csv",
    "category_inflows.csv",
    "fund_master.csv",
    "industry_folio_count.csv",
    "monthly_sip_inflows.csv",
    "portfolio_holdings.csv",
]
for f in others:
    df = pd.read_csv(RAW_DIR / f).drop_duplicates()
    df.to_csv(PROC_DIR / f, index=False)

# 4) Build dim_date
dates = pd.to_datetime(nav["date"].unique())
dim_date = pd.DataFrame({
    "date": dates.strftime("%Y-%m-%d"),
    "year": dates.year,
    "month": dates.month,
    "quarter": dates.quarter,
    "day_of_week": dates.day_name(),
}).sort_values("date")

# 5) Load into SQLite + verify row counts
engine = create_engine(f"sqlite:///{DB_PATH}")
with engine.begin() as conn:
    schema_sql = Path("sql/schema.sql").read_text(encoding="utf-8")
    for stmt in schema_sql.split(";"):
        if stmt.strip():
            conn.execute(text(stmt))

fm = pd.read_csv(PROC_DIR / "fund_master.csv")
aum = pd.read_csv(PROC_DIR / "aum_by_fund_house.csv")

tables = {
    "dim_fund": fm,
    "dim_date": dim_date,
    "fact_nav": nav,
    "fact_transactions": tx,
    "fact_performance": sp.drop(columns=["expense_flag"]),
    "fact_aum": aum,
}

print("\n=== SQLite Row Count Verification ===")
for tname, df in tables.items():
    df.to_sql(tname, engine, if_exists="replace", index=False)
    with engine.connect() as conn:
        cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tname}")).scalar()
    print(f"{tname}: csv={len(df)} | sqlite={cnt}")

# Also load remaining tables for full query coverage
for extra in ["benchmark_indices", "category_inflows", "industry_folio_count", "monthly_sip_inflows", "portfolio_holdings"]:
    edf = pd.read_csv(PROC_DIR / f"{extra}.csv")
    edf.to_sql(extra, engine, if_exists="replace", index=False)

print("\nDone! 10 cleaned CSVs saved in data/processed/ and bluestock_mf.db created.")
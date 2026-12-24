@"
# Exploratory Data Analysis (EDA) Summary

- **Notebook:** `notebooks/EDA_Analysis.ipynb`
- **Charts Saved:** 16 visuals in `reports/eda_charts/` covering:
  - Market & Industry Trends: `01_nav_trend`, `02_aum_growth_bar`, `03_sip_inflow_timeseries`, `04_category_inflow_heatmap`, `07_folio_growth`
  - Investor Demographics: `05a_age_pie`, `05b_age_boxplot`, `05c_gender_split`, `06a_state_hbar`, `06b_city_tier_pie`
  - Performance & Portfolio: `08_return_correlation`, `09_sector_donut`, `10_top_holdings_bar`
  - Transaction Behavior: `11_txn_type_donut`, `12_kyc_status_bar`, `13_payment_mode_bar`
"@ | Set-Content -Path "01_Data_Ingestion\reports\eda_summary.md" -Encoding UTF8
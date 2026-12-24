# Bluestock MF Capstone — Data Dictionary & Quality Notes

## Core Tables in `bluestock_mf.db`
| Table | Primary Key | Description | Source CSV |
|---|---|---|---|
| `dim_fund` | `amfi_code` | Scheme master metadata (house, category, plan, risk, expense ratio) | `fund_master.csv` |
| `dim_date` | `date` | Calendar dimension (year, month, quarter, day_of_week) | Derived from `nav_history.csv` |
| `fact_nav` | `(amfi_code, date)` | Daily cleaned NAV per scheme (forward-filled, > 0) | `nav_history (1).csv` |
| `fact_transactions` | `tx_id` | Investor SIP / Lumpsum / Redemption transactions | `investor_transactions.csv` |
| `fact_performance` | `amfi_code` | Scheme returns, alpha, beta, Sharpe, Sortino, AUM, rating | `scheme_performance.csv` |
| `fact_aum` | `id` | Quarterly AUM by fund house | `aum_by_fund_house.csv` |

## Additional Processed CSVs in `data/processed/`
- `benchmark_indices.csv`: Daily close values for market indices (`NIFTY50`, etc.).
- `category_inflows.csv`: Monthly net inflows by fund category.
- `industry_folio_count.csv`: Industry folio counts (equity, debt, hybrid, others).
- `monthly_sip_inflows.csv`: Monthly SIP inflow, active/new accounts, SIP AUM, YoY growth.
- `portfolio_holdings.csv`: Stock-level holdings and sector weights per scheme.

## Data Quality Notes (Day 1 Carry-Forward)
- **AMFI Validation:** All 40 `amfi_code` entries in `fund_master.csv` exist in `nav_history (1).csv` (`missing_in_nav=0`).
- **mfapi.in Live Fetch Anomaly:** 5 of the 6 live NAV filenames (`119092`, `119551`, `120503`, `120841`, `125497`) did not match the scheme names returned by `mfapi.in`; only `118632` (Nippon India Large Cap) matched.
- **Missing Values:** First 3 rows of `monthly_sip_inflows.csv` have `NaN` in `yoy_growth_pct`.
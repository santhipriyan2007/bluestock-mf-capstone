# Bluestock Mutual Fund Analytics — Data Dictionary

Database: `db/bluestock_mf.db` (SQLite, 8-table star schema, gitignored)  
Processed CSVs: `data/processed/`

## 1. `dim_fund` (40 rows) — Source: `01_fund_master.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `amfi_code` | TEXT (PK) | Unique AMFI scheme code |
| `fund_house` | TEXT | Asset Management Company (AMC) name |
| `scheme_name` | TEXT | Official AMFI scheme name |
| `category` | TEXT | Equity / Debt / Hybrid |
| `sub_category` | TEXT | Large Cap, Mid Cap, Small Cap, Liquid, etc. |
| `plan` | TEXT | Regular or Direct |
| `launch_date` | TEXT | Fund launch date (`YYYY-MM-DD`) |
| `benchmark` | TEXT | Official benchmark index |
| `expense_ratio_pct` | REAL | Annual expense ratio (%) |
| `exit_load_pct` | REAL | Exit load (%) |
| `min_sip_amount` | REAL | Minimum SIP amount (INR) |
| `min_lumpsum_amount` | REAL | Minimum lumpsum amount (INR) |
| `fund_manager` | TEXT | Primary fund manager |
| `risk_category` | TEXT | SEBI risk category (Low / Moderate / High / Very High) |
| `sebi_category_code` | TEXT | Internal category code (e.g., `EC01`, `DC01`) |

## 2. `dim_date` (1,608 rows) — Generated from NAV & Transaction date range
| Column | Type | Description |
| :--- | :--- | :--- |
| `date_id` | TEXT (PK) | Calendar date (`YYYY-MM-DD`) |
| `year` | INTEGER | Calendar year |
| `month` | INTEGER | Month number (1–12) |
| `quarter` | INTEGER | Quarter number (1–4) |
| `day_of_week` | INTEGER | Day of week (`0=Mon` .. `6=Sun`) |
| `is_weekday` | INTEGER | `1` if weekday, `0` if weekend |

## 3. `fact_nav` (46,000 rows) — Source: `02_nav_history.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `amfi_code` | TEXT (PK, FK) | Foreign key to `dim_fund(amfi_code)` |
| `nav_date` | TEXT (PK, FK) | Foreign key to `dim_date(date_id)` |
| `nav` | REAL | Net Asset Value (INR), forward-filled on holidays |
| `daily_return_pct` | REAL | `(nav_t / nav_{t-1} - 1) * 100` |

## 4. `fact_transactions` (32,778 rows) — Source: `08_investor_transactions.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `tx_id` | INTEGER (PK) | Auto-increment transaction ID |
| `investor_id` | TEXT | Unique investor ID (`INV000001`–`INV005000`) |
| `amfi_code` | TEXT (FK) | Foreign key to `dim_fund(amfi_code)` |
| `transaction_date` | TEXT (FK) | Foreign key to `dim_date(date_id)` |
| `transaction_type` | TEXT | `SIP` / `Lumpsum` / `Redemption` |
| `amount_inr` | REAL | Transaction value in INR (`> 0`) |
| `state`, `city` | TEXT | Investor geography |
| `city_tier` | TEXT | `T30` (Top 30 cities) or `B30` (Beyond Top 30) |
| `age_group`, `gender` | TEXT | Investor demographics |
| `annual_income_lakh` | REAL | Annual income in ₹ lakh |
| `payment_mode` | TEXT | `UPI` / `Net Banking` / `Mandate` / `Cheque` |
| `kyc_status` | TEXT | `Verified` or `Pending` |

## 5. `fact_performance` (40 rows) — Source: `07_scheme_performance.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `amfi_code` | TEXT (PK, FK) | Foreign key to `dim_fund(amfi_code)` |
| `return_1yr_pct` | REAL | 1-year absolute return (%) |
| `return_3yr_pct` | REAL | 3-year CAGR (%) |
| `return_5yr_pct` | REAL | 5-year CAGR (%) |
| `benchmark_3yr_pct` | REAL | Benchmark 3-year CAGR (%) |
| `alpha_excess_pct` | REAL | Excess return (`return_3yr - benchmark_3yr`); distinct from Day 4 OLS Alpha |
| `beta` | REAL | Market sensitivity vs benchmark |
| `sharpe_ratio` | REAL | Risk-adjusted return ratio |
| `sortino_ratio` | REAL | Downside risk-adjusted return ratio |
| `std_dev_ann_pct` | REAL | Annualised volatility (%) |
| `max_drawdown_pct` | REAL | Worst peak-to-trough decline (%) |
| `aum_crore` | REAL | Scheme AUM in ₹ crore |
| `expense_ratio_pct` | REAL | Annual expense ratio (%) |
| `morningstar_rating` | INTEGER | 1–5 star rating |
| `risk_grade` | TEXT | Scheme risk classification |
| `is_negative_sharpe` | INTEGER | `1` if `sharpe_ratio < 0`, else `0` |

## 6. `fact_portfolio` (322 rows) — Source: `09_portfolio_holdings.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `holding_id` | INTEGER (PK) | Auto-increment holding ID |
| `amfi_code` | TEXT (FK) | Foreign key to `dim_fund(amfi_code)` |
| `stock_symbol`, `stock_name` | TEXT | Equity holding identifier & name |
| `sector` | TEXT | Industry sector |
| `weight_pct` | REAL | Portfolio allocation weight (%) |
| `market_value_cr` | REAL | Holding market value (₹ crore) |
| `current_price_inr` | REAL | Stock price (INR) |
| `portfolio_date` | TEXT | Holdings snapshot date |

## 7. `fact_aum` (90 rows) — Source: `03_aum_by_fund_house.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `aum_id` | INTEGER (PK) | Auto-increment ID |
| `date` | TEXT | Reporting quarter date |
| `fund_house` | TEXT | AMC name |
| `aum_lakh_crore` | REAL | AMC AUM in ₹ lakh crore |
| `aum_crore` | REAL | AMC AUM in ₹ crore |
| `num_schemes` | INTEGER | Number of active schemes |

## 8. `fact_sip_industry` (48 rows) — Source: `04_monthly_sip_inflows.csv`
| Column | Type | Description |
| :--- | :--- | :--- |
| `month` | TEXT (PK) | Month (`YYYY-MM`) |
| `sip_inflow_crore` | REAL | Monthly SIP inflows (₹ crore) |
| `active_sip_accounts_crore` | REAL | Active SIP accounts (crore) |
| `new_sip_accounts_lakh` | REAL | New SIP registrations (lakh) |
| `sip_aum_lakh_crore` | REAL | Total SIP AUM (₹ lakh crore) |
| `yoy_growth_pct` | REAL | Year-over-year SIP inflow growth (%) — 12 expected nulls for initial year |
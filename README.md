# Bluestock Mutual Fund Analytics Platform

An end-to-end data engineering, analytics, and business intelligence capstone project built for **Bluestock Fintech Pvt. Ltd.** The platform ingests publicly available Indian mutual fund data (AMFI India, `mfapi.in`, NSE/BSE indices), processes it through an automated Python ETL pipeline into an 8-table SQLite star schema, computes institutional-grade risk/return metrics, and surfaces interactive insights via a 4-page Power BI dashboard, PDF report, and 12-slide presentation.

## Project Highlights
- **40 real mutual fund schemes** across top Indian AMCs with **46,000 daily NAV rows** (Jan 2022 – May 2026)
- **32,778 investor transactions** across 5,000 investors, 12 states, and T30/B30 city tiers
- **Live API integration** via `api.mfapi.in` for 6 benchmark large-cap schemes (`118632`, `119092`, `119551`, `120503`, `120841`, `125497`)
- **8-table SQLite star schema** (`db/bluestock_mf.db`, excluded from Git via `.gitignore`; schema reproducible via `sql/schema.sql`)
- **Automated master pipeline** (`scripts/run_pipeline.py`) executing all 6 core stages end-to-end
- **4-page interactive Power BI dashboard** (`dashboard/bluestock_mf.pbix`)
- **Publication-ready deliverables:** 15-page `Final_Report.pdf`, 12-slide `Bluestock_MF_Presentation.pptx`, and `Advanced_Analytics.ipynb` with 5 insights

---

## Folder Structure

```text
bluestock_mf_capstone/
├── data/
│   ├── raw/                  # 10 provided CSVs + 6 live mfapi.in CSVs
│   └── processed/            # 10 cleaned CSVs + Day 4 & Day 6 analytical outputs
├── db/                       # SQLite DB (ignored by Git; rebuilt via run_pipeline.py)
├── dashboard/
│   └── bluestock_mf.pbix     # 4-page Power BI Desktop dashboard
├── notebooks/
│   ├── 01_data_ingestion.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda_analysis.ipynb
│   ├── 04_performance_analytics.ipynb
│   └── Advanced_Analytics.ipynb
├── reports/
│   ├── charts/               # Exported PNG charts (incl. rolling_sharpe_chart.png)
│   ├── dashboard_*.png       # 4 exported Power BI dashboard page screenshots
│   ├── Final_Report.pdf      # 15-page capstone report
│   └── Bluestock_MF_Presentation.pptx  # 12-slide presentation deck
├── scripts/
│   ├── run_pipeline.py       # Master end-to-end runner
│   ├── data_ingestion.py
│   ├── live_nav_fetch.py
│   ├── data_cleaning.py
│   ├── load_database.py
│   ├── compute_metrics.py
│   ├── advanced_analytics.py
│   ├── recommender.py
│   ├── generate_report.py    # Builds reports/Final_Report.pdf
│   └── generate_presentation.py  # Builds reports/Bluestock_MF_Presentation.pptx
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── requirements.txt
└── README.md

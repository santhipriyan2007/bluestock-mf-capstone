"""Generate the final Bluestock Mutual Fund Analytics Capstone PDF report."""

from pathlib import Path
from typing import List

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
OUTPUT_PDF = REPORTS_DIR / "Final_Report.pdf"

BRAND_NAVY = colors.HexColor("#0F2942")
BRAND_BLUE = colors.HexColor("#1E6091")
LIGHT_BG = colors.HexColor("#F2F6FA")
GRID_COLOR = colors.HexColor("#CBD5E1")


def build_styles() -> dict:
    """Create custom reportlab paragraph styles."""
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontSize=24,
            leading=30,
            textColor=BRAND_NAVY,
            spaceAfter=12,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontSize=12,
            leading=18,
            textColor=BRAND_BLUE,
            spaceAfter=20,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontSize=16,
            leading=22,
            textColor=BRAND_NAVY,
            spaceBefore=12,
            spaceAfter=8,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontSize=12,
            leading=16,
            textColor=BRAND_BLUE,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontSize=9.5,
            leading=14,
            spaceAfter=8,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Italic"],
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#475569"),
            spaceAfter=10,
        ),
    }


def make_table(rows: List[List[str]], col_widths: List[float] | None = None) -> Table:
    """Format a styled reportlab table."""
    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BRAND_NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def add_image_if_exists(
    story: list,
    img_path: Path,
    caption: str,
    styles: dict,
    max_w: float = 6.7 * inch,
    max_h: float = 3.6 * inch,
) -> None:
    """Embed an image kept together with its caption."""
    if not img_path.exists():
        return
    img = Image(str(img_path))
    img._restrictSize(max_w, max_h)
    story.append(
        KeepTogether(
            [
                Spacer(1, 6),
                img,
                Paragraph(caption, styles["caption"]),
            ]
        )
    )


def find_dashboard_pngs() -> List[Path]:
    """Locate Power BI dashboard screenshots in reports/ or reports/charts/."""
    dash = sorted(REPORTS_DIR.glob("dashboard_*.png"))
    if not dash:
        dash = sorted(CHARTS_DIR.glob("dashboard_*.png"))
    if not dash:
        dash = sorted(REPORTS_DIR.glob("*.png"))
    return dash


def build_report() -> None:
    """Build reports/Final_Report.pdf from project outputs and charts."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    styles = build_styles()
    story: list = []

    # --- COVER PAGE ---
    story.append(Spacer(1, 1.8 * inch))
    story.append(
        Paragraph("Bluestock Fintech<br/>Mutual Fund Analytics Capstone", styles["cover_title"])
    )
    story.append(
        Paragraph(
            "End-to-End ETL Pipeline, SQLite Star Schema, Performance & Risk Analytics, "
            "Power BI Dashboard, and Tiered Fund Recommender",
            styles["cover_sub"],
        )
    )
    story.append(Spacer(1, 0.6 * inch))
    meta_rows = [
        ["Field", "Details"],
        ["Author", "Santhipriyan R (IIIT Kottayam, B.Tech CSE)"],
        ["Repository", "github.com/santhipriyan2007/bluestock-mf-capstone"],
        ["Tech Stack", "Python, Pandas, SQLite, ReportLab, Power BI, MFAPI.in"],
        ["Coverage", "40 Mutual Fund Schemes | 1,608 Trading Days | 32,778 Investor Transactions"],
    ]
    story.append(make_table(meta_rows, col_widths=[1.8 * inch, 4.9 * inch]))
    story.append(PageBreak())

    # --- 1. EXECUTIVE SUMMARY ---
    story.append(Paragraph("1. Executive Summary", styles["h1"]))
    story.append(
        Paragraph(
            "This capstone delivers a production-style mutual fund analytics workflow covering "
            "40 Indian mutual fund schemes across 46,000 NAV observations, 32,778 investor "
            "transactions, and 322 portfolio holdings. The pipeline automates ingestion from raw "
            "CSVs and live NAV retrieval via api.mfapi.in, cleans and loads an 8-table SQLite star "
            "schema, computes risk-adjusted performance metrics against NIFTY100 (risk-free rate "
            "Rf = 6.5%), and powers a 4-page Power BI dashboard plus a Sharpe-based recommender.",
            styles["body"],
        )
    )
    kpi_rows = [
        ["Metric", "Value", "Highlight"],
        ["Top Equity Composite Score", "86.47 / 100", "Mirae Asset Large Cap Fund (Sharpe 1.448, 3Y CAGR 31.50%)"],
        ["Highest 95% Daily Risk (VaR)", "-2.6859%", "SBI Small Cap Fund (CVaR -3.2384%)"],
        ["Total Investor Transactions", "32,778", "Across 2024 (4,803) and 2025 (197) cohorts"],
        ["2025 vs 2024 Avg Equity SIP", "+22.8%", "₹13,505.21 (2025) vs ₹10,996.89 (2024)"],
        ["Highly Concentrated Schemes", "3 Funds", "HHI > 2,500 (Axis Bluechip leads at 2,967.69)"],
    ]
    story.append(make_table(kpi_rows, col_widths=[2.0 * inch, 1.3 * inch, 3.4 * inch]))
    story.append(PageBreak())

    # --- 2. DATA SOURCES ---
    story.append(Paragraph("2. Data Sources", styles["h1"]))
    story.append(
        Paragraph(
            "The analytical warehouse integrates 10 provided mutual fund datasets alongside live "
            "AMFI NAV feeds fetched directly from api.mfapi.in for six flagship large-cap schemes.",
            styles["body"],
        )
    )
    source_rows = [
        ["Dataset / Feed", "Records", "Role in Pipeline"],
        ["01_fund_master.csv", "40 schemes", "Core scheme metadata & AMFI code mapping"],
        ["02_nav_history.csv", "46,000 rows", "Historical daily NAVs for return & risk modeling"],
        ["03_investor_transactions.csv", "32,778 rows", "SIP/lump-sum transaction logs for cohort & continuity"],
        ["04–10 Industry & Portfolio CSVs", "48–322 rows", "AUM, SIP inflows, holdings, benchmarks (NIFTY100)"],
        ["Live NAV API (api.mfapi.in)", "6 schemes", "118632, 119092, 119551, 120503, 120841, 125497"],
    ]
    story.append(make_table(source_rows, col_widths=[2.3 * inch, 1.3 * inch, 3.1 * inch]))
    story.append(Spacer(1, 12))

    # --- 3. ETL DESIGN ---
    story.append(Paragraph("3. ETL Pipeline & Star Schema Design", styles["h1"]))
    story.append(
        Paragraph(
            "All scripts are orchestrated end-to-end by scripts/run_pipeline.py using relative "
            "pathlib.Path references and string-typed amfi_code keys. Raw CSVs are ingested "
            "(data_ingestion.py), cleaned with a clean_ prefix (data_cleaning.py), and loaded "
            "into db/bluestock_mf.db (load_database.py), which is excluded from Git in favor of "
            "sql/schema.sql and 10 verification queries in sql/queries.sql.",
            styles["body"],
        )
    )
    schema_rows = [
        ["Table Name", "Type", "Row Count", "Purpose"],
        ["dim_fund", "Dimension", "40", "Scheme attributes, category, fund house"],
        ["dim_date", "Dimension", "1,608", "Calendar & trading date dimension"],
        ["fact_nav", "Fact", "46,000", "Daily NAV time series"],
        ["fact_transactions", "Fact", "32,778", "Investor-level transaction amounts & dates"],
        ["fact_performance", "Fact", "40", "Summary return & benchmark snapshots"],
        ["fact_portfolio", "Fact", "322", "Stock & sector holdings for HHI analysis"],
        ["fact_aum", "Fact", "90", "Fund house AUM trends"],
        ["fact_sip_industry", "Fact", "48", "Monthly industry SIP inflows"],
    ]
    story.append(make_table(schema_rows, col_widths=[1.8 * inch, 1.0 * inch, 1.0 * inch, 2.9 * inch]))
    story.append(PageBreak())

    # --- 4. EDA FINDINGS (STRICTLY EXCLUDES dashboard_* AND 16_/17_/18_/rolling_sharpe) ---
    story.append(Paragraph("4. Exploratory Data Analysis (EDA) Highlights", styles["h1"]))
    story.append(
        Paragraph(
            "Exploratory charts exported from notebooks/03_eda_analysis.ipynb illustrate AUM "
            "distribution across fund houses, category inflows, investor transaction patterns, "
            "and sector allocation across equity schemes.",
            styles["body"],
        )
    )
    excluded_prefixes = ("16_", "17_", "18_", "dashboard_", "rolling_sharpe")
    eda_charts = sorted(
        [
            p
            for p in CHARTS_DIR.glob("*.png")
            if not p.name.lower().startswith(excluded_prefixes)
        ]
    )
    for idx, chart_path in enumerate(eda_charts, start=1):
        add_image_if_exists(
            story,
            chart_path,
            f"Figure 4.{idx}: {chart_path.stem.replace('_', ' ').title()}",
            styles,
            max_h=3.4 * inch,
        )
        if idx % 2 == 0 and idx < len(eda_charts):
            story.append(PageBreak())
    if eda_charts:
        story.append(PageBreak())

    # --- 5. PERFORMANCE & ADVANCED ANALYTICS ---
    story.append(Paragraph("5. Performance & Risk-Adjusted Analytics", styles["h1"]))
    story.append(
        Paragraph(
            "Using Rf = 6.5% and NIFTY100 as the primary equity benchmark, scripts/compute_metrics.py "
            "computed 1Y/3Y CAGR, Sharpe ratio, Sortino ratio, OLS alpha/beta, maximum drawdown, "
            "and a weighted composite score. Below are the top 5 equity schemes:",
            styles["body"],
        )
    )
    top5_rows = [
        ["Scheme Name", "Composite Score", "Sharpe Ratio", "3Y CAGR", "Max Drawdown"],
        ["Mirae Asset Large Cap Fund", "86.47", "1.45", "31.50%", "-11.27%"],
        ["HDFC Mid-Cap Opportunities", "83.53", "1.09", "33.76%", "-16.22%"],
        ["ICICI Pru Midcap", "83.53", "1.18", "29.65%", "-18.19%"],
        ["Kotak Flexicap", "80.59", "1.31", "25.41%", "-12.97%"],
        ["Axis Midcap", "77.35", "1.00", "36.24%", "-20.96%"],
    ]
    story.append(make_table(top5_rows, col_widths=[2.5 * inch, 1.1 * inch, 1.0 * inch, 1.0 * inch, 1.1 * inch]))

    add_image_if_exists(
        story,
        CHARTS_DIR / "16_benchmark_comparison.png",
        "Figure 5.1: Fund Performance vs NIFTY100 Benchmark",
        styles,
        max_h=3.2 * inch,
    )
    add_image_if_exists(
        story,
        CHARTS_DIR / "17_rolling_sharpe_chart.png",
        "Figure 5.2: 90-Day Rolling Sharpe Ratio — Top 5 Equity Funds",
        styles,
        max_h=3.2 * inch,
    )
    story.append(PageBreak())

    story.append(Paragraph("5.3 Tail Risk (VaR/CVaR), Cohort & Sector Concentration", styles["h2"]))
    risk_rows = [
        ["Scheme Name", "95% Daily VaR", "95% Daily CVaR"],
        ["SBI Small Cap Fund", "-2.6859%", "-3.2384%"],
        ["Axis Small Cap Fund", "-2.6188%", "-3.1667%"],
        ["ABSL Small Cap Fund", "-2.6021%", "-3.2459%"],
    ]
    story.append(make_table(risk_rows, col_widths=[3.1 * inch, 1.8 * inch, 1.8 * inch]))
    story.append(Spacer(1, 8))

    hhi_rows = [
        ["Scheme Name", "Sector HHI", "Concentration Tier"],
        ["Axis Bluechip Fund", "2,967.69", "Highly Concentrated (> 2,500)"],
        ["Mirae Asset Tax Saver Fund", "2,549.92", "Highly Concentrated (> 2,500)"],
        ["HDFC Mid-Cap Opportunities", "2,531.55", "Highly Concentrated (> 2,500)"],
    ]
    story.append(make_table(hhi_rows, col_widths=[2.8 * inch, 1.4 * inch, 2.5 * inch]))

    add_image_if_exists(
        story,
        CHARTS_DIR / "18_sector_hhi_chart.png",
        "Figure 5.3: Sector Concentration (HHI) Across Equity Schemes",
        styles,
        max_h=3.4 * inch,
    )
    story.append(PageBreak())

    # --- 6. POWER BI DASHBOARD SCREENSHOTS ---
    story.append(Paragraph("6. Power BI Dashboard Screenshots", styles["h1"]))
    story.append(
        Paragraph(
            "The interactive Power BI report (dashboard/bluestock_mf.pbix) provides four focused "
            "views: Industry Overview, Fund Performance, Investor Analytics, and SIP & Market Trends.",
            styles["body"],
        )
    )
    dashboard_pngs = find_dashboard_pngs()
    for idx, dash_path in enumerate(dashboard_pngs, start=1):
        add_image_if_exists(
            story,
            dash_path,
            f"Dashboard Page {idx}: {dash_path.stem.replace('_', ' ').title()}",
            styles,
            max_w=6.7 * inch,
            max_h=3.2 * inch,
        )
        if idx % 2 == 0 and idx < len(dashboard_pngs):
            story.append(PageBreak())
    story.append(PageBreak())

    # --- 7. LIMITATIONS ---
    story.append(Paragraph("7. Analytical Limitations & Data Caveats", styles["h1"]))
    story.append(
        Paragraph(
            "<b>1. Five-Year CAGR Window:</b> Because the historical NAV dataset spans 1,149 "
            "trading days (under five full trading years), 5-year CAGR values are intentionally "
            "reported as null to avoid inaccurate extrapolation.",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>2. Synthetic SIP Continuity Artifact:</b> Across 1,362 eligible investors (6+ SIPs), "
            "97.8% were flagged at-risk (average gap > 35 days). This is an expected artifact of "
            "synthetic transaction date spacing rather than true investor churn.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 14))

    # --- 8. RECOMMENDATIONS ---
    story.append(Paragraph("8. Risk-Tiered Fund Recommendations", styles["h1"]))
    story.append(
        Paragraph(
            "Generated by scripts/recommender.py, the table below highlights the top 3 schemes "
            "per investor risk tier ranked by Sharpe ratio:",
            styles["body"],
        )
    )
    rec_rows = [
        ["Risk Tier", "Rank 1 (Sharpe)", "Rank 2 (Sharpe)", "Rank 3 (Sharpe)"],
        ["Low", "ICICI Pru Liquid (0.496)", "Kotak Liquid (-0.089)", "SBI Magnum Gilt (-0.227)"],
        ["Moderate", "Mirae Asset Large Cap (1.448)", "Kotak Flexicap (1.307)", "SBI Bluechip (1.208)"],
        ["High", "Mirae Asset Tax Saver (1.235)", "ICICI Pru Midcap (1.180)", "DSP Midcap (1.132)"],
    ]
    story.append(make_table(rec_rows, col_widths=[1.0 * inch, 1.9 * inch, 1.9 * inch, 1.9 * inch]))

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    doc.build(story)


if __name__ == "__main__":
    build_report()
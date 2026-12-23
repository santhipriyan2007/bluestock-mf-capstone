"""Generate the 12-slide Bluestock Mutual Fund Analytics Capstone presentation."""

from pathlib import Path
from typing import List

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
OUTPUT_PPTX = REPORTS_DIR / "Bluestock_MF_Presentation.pptx"

NAVY = RGBColor(15, 41, 66)
BLUE = RGBColor(30, 96, 145)
SLATE = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)


def set_bg(slide, color: RGBColor) -> None:
    """Apply a solid background fill to a slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "") -> None:
    """Add a consistent slide header."""
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = NAVY
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(14)
        p2.font.color.rgb = BLUE


def add_bullets(slide, items: List[str], left: float = 0.7, top: float = 1.4, width: float = 11.8, height: float = 5.4) -> None:
    """Add formatted bullet points to a slide."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {text}"
        p.font.size = Pt(18)
        p.font.color.rgb = SLATE
        p.space_after = Pt(14)


def add_picture_if_exists(slide, path: Path, left: float, top: float, width: float | None = None, height: float | None = None) -> None:
    """Place an image on a slide if the file exists."""
    if not path.exists():
        return
    kwargs = {}
    if width is not None:
        kwargs["width"] = Inches(width)
    if height is not None:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), **kwargs)


def build_presentation() -> None:
    """Build the 12-slide capstone PowerPoint deck."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    eda_charts = sorted(
        [p for p in CHARTS_DIR.glob("*.png") if not p.name.startswith(("16_", "17_", "18_"))]
    )
    dash_pngs = sorted(REPORTS_DIR.glob("*.png"))

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(2.2), Inches(11.5), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Bluestock Fintech\nMutual Fund Analytics Capstone"
    p.font.size = Pt(42)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "Santhipriyan R  |  IIIT Kottayam  |  End-to-End Analytics & Recommender"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(186, 214, 240)
    p2.space_before = Pt(20)

    # Slide 2: Problem & Objective
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Problem & Objective", "Turning raw mutual fund feeds into actionable investor insights")
    add_bullets(s2, [
        "Investors face fragmented NAV histories, transaction logs, and sector disclosures.",
        "Goal: Build an automated ETL pipeline, star-schema data warehouse, and analytics suite.",
        "Deliver risk-adjusted scoring (Sharpe, Sortino, Alpha/Beta, VaR/CVaR, HHI).",
        "Provide an interactive 4-page Power BI dashboard and risk-tiered fund recommender.",
    ])

    # Slide 3: Data Sources
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Data Sources", "10 core CSV datasets + live api.mfapi.in feed")
    add_bullets(s3, [
        "40 Mutual Fund Schemes (dim_fund) matched across 46,000 daily NAV rows.",
        "32,778 Investor Transactions spanning 2024 and 2025 cohorts.",
        "322 Portfolio Holdings powering sector concentration (HHI) analysis.",
        "Live NAV fetching for 6 flagship schemes: 118632, 119092, 119551, 120503, 120841, 125497.",
        "Benchmark index data (NIFTY100) with risk-free rate Rf = 6.5%.",
    ])

    # Slide 4: Architecture
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Architecture & Pipeline", "Automated end-to-end execution via scripts/run_pipeline.py")
    add_bullets(s4, [
        "1. Ingestion & Live Fetch: data_ingestion.py & live_nav_fetch.py -> data/raw/",
        "2. Cleaning: data_cleaning.py -> 10 clean_*.csv files in data/processed/",
        "3. Data Warehouse: load_database.py -> 8-table SQLite star schema (bluestock_mf.db)",
        "4. Analytics: compute_metrics.py & advanced_analytics.py -> KPIs, VaR, Rolling Sharpe, HHI",
        "5. Serving: Power BI (4 pages), recommender.py, Final_Report.pdf & PPTX deck",
    ])

    # Slide 5: EDA Highlight 1
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "EDA Highlights — Industry & AUM", "Insights from notebooks/03_eda_analysis.ipynb")
    if len(eda_charts) >= 1:
        add_picture_if_exists(s5, eda_charts[0], 0.8, 1.4, width=11.7, height=5.5)

    # Slide 6: EDA Highlight 2
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "EDA Highlights — Investor & SIP Trends", "Cohort growth and transaction dynamics")
    if len(eda_charts) >= 2:
        add_picture_if_exists(s6, eda_charts[1], 0.8, 1.4, width=11.7, height=5.5)

    # Slide 7: Performance Metrics (Benchmark & Composite Score)
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Performance Metrics — Equity Leaders", "Composite score led by Mirae Asset Large Cap Fund (86.47)")
    add_bullets(s7, [
        "Mirae Asset Large Cap: 86.47 score | 1.448 Sharpe | 31.50% 3Y CAGR | -11.27% Max DD",
        "HDFC Mid-Cap Opportunities: 83.53 | ICICI Pru Midcap: 83.53",
        "Kotak Flexicap: 80.59 | Axis Midcap: 77.35",
    ], width=5.3)
    add_picture_if_exists(s7, CHARTS_DIR / "16_benchmark_comparison.png", 6.2, 1.5, width=6.5)

    # Slide 8: Risk Metrics (Rolling Sharpe & Sector HHI)
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Risk Analytics — Rolling Sharpe & HHI", "Tail risk and sector concentration across equity funds")
    add_picture_if_exists(s8, CHARTS_DIR / "17_rolling_sharpe_chart.png", 0.5, 1.5, width=6.0)
    add_picture_if_exists(s8, CHARTS_DIR / "18_sector_hhi_chart.png", 6.8, 1.5, width=6.0)

    # Slide 9: Dashboard Screenshots (Pages 1–2)
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Power BI Dashboard — Overview & Performance", "Pages 1–2 of dashboard/bluestock_mf.pbix")
    if len(dash_pngs) >= 1:
        add_picture_if_exists(s9, dash_pngs[0], 0.5, 1.5, width=6.0)
    if len(dash_pngs) >= 2:
        add_picture_if_exists(s9, dash_pngs[1], 6.8, 1.5, width=6.0)

    # Slide 10: Dashboard Screenshots (Pages 3–4)
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Power BI Dashboard — Investor & SIP Trends", "Pages 3–4 of dashboard/bluestock_mf.pbix")
    if len(dash_pngs) >= 3:
        add_picture_if_exists(s10, dash_pngs[2], 0.5, 1.5, width=6.0)
    if len(dash_pngs) >= 4:
        add_picture_if_exists(s10, dash_pngs[3], 6.8, 1.5, width=6.0)

    # Slide 11: Key Findings & Recommendations
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Key Findings & Recommendations", "Actionable insights & risk-tiered picks")
    add_bullets(s11, [
        "2025 cohort averages ₹13,505.21 equity SIP (+22.8% vs 2024's ₹10,996.89).",
        "Highest 95% daily tail risk: SBI Small Cap (-2.69% VaR) & ABSL Small Cap (-3.25% CVaR).",
        "3 equity schemes exceed HHI 2,500 (Axis Bluechip highest at 2,967.69).",
        "Low Risk: ICICI Pru Liquid (0.496) | Moderate: Mirae Asset Large Cap (1.448) | High: Mirae Tax Saver (1.235).",
        "Limitations: 5Y CAGR is null (1,149 trading days); 97.8% SIP continuity flag is synthetic.",
    ])

    # Slide 12: Thank You
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, NAVY)
    tb = s12.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.3), Inches(2.0))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Thank You!"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "GitHub: github.com/santhipriyan2007/bluestock-mf-capstone"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(186, 214, 240)
    p2.space_before = Pt(18)

    prs.save(str(OUTPUT_PPTX))


if __name__ == "__main__":
    build_presentation()
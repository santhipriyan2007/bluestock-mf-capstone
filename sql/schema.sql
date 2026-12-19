PRAGMA foreign_keys = ON;

-- =========================
-- DIMENSION TABLES
-- =========================

CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code          TEXT PRIMARY KEY,
    fund_house         TEXT,
    scheme_name        TEXT,
    category           TEXT,
    sub_category       TEXT,
    plan               TEXT,
    launch_date        TEXT,
    benchmark          TEXT,
    expense_ratio_pct  REAL,
    exit_load_pct      REAL,
    min_sip_amount     REAL,
    min_lumpsum_amount REAL,
    fund_manager       TEXT,
    risk_category      TEXT,
    sebi_category_code TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id     TEXT PRIMARY KEY,  -- YYYY-MM-DD
    year        INTEGER,
    month       INTEGER,
    quarter     INTEGER,
    day_of_week INTEGER,           -- 0=Mon .. 6=Sun
    is_weekday  INTEGER            -- 1=weekday, 0=weekend
);

-- =========================
-- FACT TABLES
-- =========================

CREATE TABLE IF NOT EXISTS fact_nav (
    amfi_code        TEXT NOT NULL,
    nav_date         TEXT NOT NULL,
    nav              REAL NOT NULL,
    daily_return_pct REAL,
    PRIMARY KEY (amfi_code, nav_date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (nav_date)  REFERENCES dim_date(date_id)
);

CREATE TABLE IF NOT EXISTS fact_transactions (
    tx_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id        TEXT NOT NULL,
    amfi_code          TEXT NOT NULL,
    transaction_date   TEXT NOT NULL,
    transaction_type   TEXT NOT NULL,
    amount_inr         REAL NOT NULL,
    state              TEXT,
    city               TEXT,
    city_tier          TEXT,
    age_group          TEXT,
    gender             TEXT,
    annual_income_lakh REAL,
    payment_mode       TEXT,
    kyc_status         TEXT,
    FOREIGN KEY (amfi_code)        REFERENCES dim_fund(amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date(date_id)
);

CREATE TABLE IF NOT EXISTS fact_performance (
    amfi_code          TEXT PRIMARY KEY,
    return_1yr_pct     REAL,
    return_3yr_pct     REAL,
    return_5yr_pct     REAL,
    benchmark_3yr_pct  REAL,
    alpha_excess_pct   REAL,       -- raw CSV: return_3yr - benchmark_3yr
    beta               REAL,
    sharpe_ratio       REAL,
    sortino_ratio      REAL,
    std_dev_ann_pct    REAL,
    max_drawdown_pct   REAL,
    aum_crore          REAL,
    expense_ratio_pct  REAL,
    morningstar_rating INTEGER,
    risk_grade         TEXT,
    is_negative_sharpe INTEGER,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_portfolio (
    holding_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code         TEXT NOT NULL,
    stock_symbol      TEXT,
    stock_name        TEXT,
    sector            TEXT,
    weight_pct        REAL,
    market_value_cr   REAL,
    current_price_inr REAL,
    portfolio_date    TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    date           TEXT NOT NULL,
    fund_house     TEXT NOT NULL,
    aum_lakh_crore REAL,
    aum_crore      REAL,
    num_schemes    INTEGER
);

CREATE TABLE IF NOT EXISTS fact_sip_industry (
    month                     TEXT PRIMARY KEY,  -- YYYY-MM
    sip_inflow_crore          REAL,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh     REAL,
    sip_aum_lakh_crore        REAL,
    yoy_growth_pct            REAL
);

-- =========================
-- INDEXES FOR FAST QUERIES
-- =========================

CREATE INDEX IF NOT EXISTS idx_fact_nav_date       ON fact_nav(nav_date);
CREATE INDEX IF NOT EXISTS idx_fact_tx_amfi_code   ON fact_transactions(amfi_code);
CREATE INDEX IF NOT EXISTS idx_fact_tx_date        ON fact_transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_fact_tx_state       ON fact_transactions(state);
CREATE INDEX IF NOT EXISTS idx_fact_portfolio_amfi ON fact_portfolio(amfi_code);
CREATE INDEX IF NOT EXISTS idx_fact_aum_house_date ON fact_aum(fund_house, date);
"""
================================================================================
STEP 8.8: OTHER FIRM-LEVEL VARIABLES
================================================================================

Collects the firm-level variables of the TTM sample that are not financials:
sector, country, the information environment, ownership, governance, stock
risk, and the dummies that label how each firm's figures were obtained. Each
variable is NA where its own inputs are missing.

  Sector               Yahoo sector (1.6, via 8.6), and one dummy per sector
                       (sector_<name>); industry kept. NA dummies where the
                       sector is missing.
  Country              ISO2, ISO3 and World Bank name (7.1): the key for the
                       country-level variables (8.9).
  ln analysts          ln(number of analysts) (5.1), firms with at least one
                       analyst (Anna's rule); NA otherwise.
  ln dispersion        ln(0.01 + dispersion), dispersion = (highest - lowest
                       price target) / mean price target (5.1), only firms with
                       at least two analysts (with one analyst it is 0 by
                       construction) - Anna's definition.
  Institutional        share of shares held by institutions (5.1).
  ownership
  Insider ownership    share of shares held by insiders (5.1).
  Governance risk      Yahoo's overall governance risk score, 1 (low) - 10
                       (high) (5.1; about 40% of firms).
  Volatility           standard deviation of daily returns over the firm's
                       twelve months (daily, not annualised).
  Market z-score       risk_z = -ln(z), z = (1 + mean daily return) / standard
                       deviation of daily returns, over the firm's twelve
                       months (Lepetit et al. 2008; Crouzille et al. 2004;
                       Prabha and Wihlborg 2014: the market-based z-score,
                       logged because it is highly skewed and multiplied by -1
                       so that a higher value means more risk). The formula
                       averages yearly values over n years; with one period of
                       twelve months n = 1.
  Dummies carried      end-month dummies and the rebuilt dummy (2.2), growth
  over                 from another period (8.7), financial firm and REIT (8.6).
  Flags carried over   every flag of the pipeline, so that the sample rules can
                       be set from this one table (1 = yes, 0 = no; Docs/Variable
                       definitions - TTM sample.xlsx): the listing flags (1.6),
                       the check of rebuilt figures (2.2), the price-window
                       flags (8.5), balance sheet at end and missing debt or
                       cash lines (8.6).

Timing. Analysts, dispersion, ownership and governance are a snapshot of
Yahoo's company summary (1.4, 26 October 2026), after the price window: Yahoo
keeps no history of them, so they cannot be dated to the twelve months.
Volatility and the z-score are dated exactly: the twelve months from the day
after the end a year earlier to the end of the firm's twelve months.

Returns: daily change of the close adjusted for splits and dividends (4.1,
adj_close), between consecutive days with trading volume above zero (days
without trading carry a frozen quote: suspensions, placeholder prices before a
listing - SBI Shinsei Bank, 8303.T, shows 55 billion yen with zero volume
before relisting on 18 December 2025); at least MIN_TRADING_DAYS returns in
the twelve months, NA otherwise.

Price errors. Volatility and z-score are set to NA (price_error says why) when
the twelve months contain
  - a power-of-ten jump: a one-day price ratio (or its inverse) within
    POWER_TEN_TOLERANCE of 10, 100 or 1,000 - a unit switch inside Yahoo's
    series (NextVision, NXSN.TA: shekels to agorot, x100, 18 May 2026);
  - a reverting spike: a one-day move by more than SPIKE_FACTOR that comes back
    to within REVERT_TOLERANCE of the earlier level within REVERT_DAYS trading
    days (Xp Malls, XPML11.SA: 110 -> 1.07 -> 110, January 2026).
Both found by a scan of all 8,418 firms on 28 October 2026; genuine large
moves (Moderna, ABIVAX: one-day moves of 2-6x that do not revert) are kept.

Reads:    Output/8. TTM sample/8.6. Dependent variables.xlsx         (sheet Firms: sector, industry, financial, reit, end_date, flags)
          Output/8. TTM sample/8.7. Financial variables.xlsx         (sheet Firms: growth_other_period)
          Output/8. TTM sample/8.5. Price.xlsx                        (sheet Firms: flags)
          Output/2. Download financials TTM/2.2. Twelve months.xlsx   (sheet Firms: end-month and rebuilt dummies, check)
          Output/1. Tickers/1.6. Tickers.xlsx                         (sheet Firms: flags)
          Output/7. Country and FX/7.1. Country.xlsx                  (sheet Firms)
          Output/5. Firm-level information/5.1. Analysts and ownership.xlsx   (sheet Firms)
          Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (adj_close)
Produces: Output/8. TTM sample/8.8. Other firm-level variables.xlsx
          (sheets: Firms - one row per firm; Summary)
================================================================================
"""

import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

DV_PATH = r"Output/8. TTM sample/8.6. Dependent variables.xlsx"
FINANCIALS_PATH = r"Output/8. TTM sample/8.7. Financial variables.xlsx"
PRICE_PATH = r"Output/8. TTM sample/8.5. Price.xlsx"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
TWELVE_MONTHS_PATH = r"Output/2. Download financials TTM/2.2. Twelve months.xlsx"
COUNTRY_PATH = r"Output/7. Country and FX/7.1. Country.xlsx"
INFORMATION_PATH = r"Output/5. Firm-level information/5.1. Analysts and ownership.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
OUTPUT_PATH = r"Output/8. TTM sample/8.8. Other firm-level variables.xlsx"

MIN_ANALYSTS_DISPERSION = 2  # dispersion only with at least this many analysts
DISPERSION_SHIFT = 0.01     # ln(DISPERSION_SHIFT + dispersion), so that dispersion 0 has a log
MIN_TRADING_DAYS = 150      # fewer daily returns in the twelve months: no volatility, no z-score
POWER_TEN_TOLERANCE = 0.10  # a one-day ratio within 10% of 10, 100 or 1,000 (either way) is a unit switch
SPIKE_FACTOR = 5.0          # a one-day move above this factor that reverts is a bad quote
REVERT_TOLERANCE = 0.15     # "reverts": back within this share of the level before the move
REVERT_DAYS = 5             # ... within this many trading days

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


dv = pd.read_excel(DV_PATH, sheet_name="Firms")
fin = pd.read_excel(FINANCIALS_PATH, sheet_name="Firms").set_index("symbol")
tm = pd.read_excel(TWELVE_MONTHS_PATH, sheet_name="Firms").set_index("symbol")
price = pd.read_excel(PRICE_PATH, sheet_name="Firms").set_index("symbol")
tickers = pd.read_excel(TICKERS_PATH, sheet_name="Firms").set_index("symbol")
country = pd.read_excel(COUNTRY_PATH, sheet_name="Firms").set_index("symbol")
info = pd.read_excel(INFORMATION_PATH, sheet_name="Firms").set_index("symbol")
print(f"TTM sample: {len(dv):,} firms ({DV_PATH})")

out = dv[["symbol", "yahoo_name", "end_month", "end_date", "sector", "industry", "financial", "reit",
          "weight_pct"]].copy()
s = out.symbol

# ---- country ----
for c in ["iso2", "iso3", "country"]:
    out[c] = s.map(country[c])

# ---- sector dummies ----
for sec in sorted(out.sector.dropna().unique()):
    out["sector_" + sec.lower().replace(" ", "_")] = (out.sector == sec).astype(int).where(out.sector.notna())

# ---- information environment, ownership, governance (snapshot) ----
out["analysts"] = s.map(info.analysts)
out["ln_analysts"] = np.log(out.analysts.where(out.analysts >= 1))
out["target_dispersion"] = s.map(info.target_dispersion).where(out.analysts >= MIN_ANALYSTS_DISPERSION)
out["ln_dispersion"] = np.log(DISPERSION_SHIFT + out.target_dispersion)
out["held_by_institutions"] = s.map(info.held_by_institutions)
out["held_by_insiders"] = s.map(info.held_by_insiders)
out["governance_risk"] = s.map(info.overall_risk)
out["snapshot_utc"] = s.map(info.snapshot_utc)


# ---- stock risk over the twelve months ----
def price_error(close):
    """Why a close series (consecutive trading days) cannot be used, or None."""
    lc = np.log(close.values)
    d = np.diff(lc)
    for k in (1, 2, 3):                                   # unit switch: x10, x100, x1000
        if (np.abs(np.abs(d) - k * np.log(10)) < np.log(1 + POWER_TEN_TOLERANCE)).any():
            return f"power-of-ten jump (x{10 ** k})"
    for i in np.where(np.abs(d) > np.log(SPIKE_FACTOR))[0]:
        later = lc[i + 1: i + 1 + REVERT_DAYS]
        if (np.abs(later - lc[i]) < np.log(1 + REVERT_TOLERANCE)).any():
            return f"reverting spike (x{np.exp(abs(d[i])):.1f})"
    return None


def risk(symbol, end):
    """Return days, mean daily return, volatility, risk_z and price error over the twelve months ending at end."""
    path = os.path.join(PRICES_DIR, file_name(symbol) + ".csv.gz")
    p = pd.read_csv(path, compression="gzip", parse_dates=["date"])
    p = p[p.adj_close.notna() & (p.adj_close > 0) & (p.close > 0) & (p.volume > 0)].set_index("date")
    r = p.adj_close.pct_change().dropna()
    inside = (r.index > end - pd.DateOffset(years=1)) & (r.index <= end)
    r = r[inside]
    span = p[(p.index > end - pd.DateOffset(years=1) - pd.Timedelta(days=10)) & (p.index <= end)]
    error = price_error(span.close) if len(span) > 2 else None
    if error or len(r) < MIN_TRADING_DAYS or r.std() == 0:
        return len(r), None, None, None, error
    mean, sd = r.mean(), r.std()
    z = (1 + mean) / sd
    return len(r), mean, sd, -np.log(z), None


res = [risk(r.symbol, pd.Timestamp(r.end_date)) for r in out.itertuples()]
out["return_days"] = [x[0] for x in res]
out["mean_daily_return"] = [x[1] for x in res]
out["volatility"] = [x[2] for x in res]
out["risk_z"] = [x[3] for x in res]
out["price_error"] = [x[4] for x in res]

# ---- dummies carried over ----
dummies = [c for c in tm.columns if c.startswith("end_")] + ["rebuilt"]
for c in dummies:
    if c != "end_date" and c != "end_month":
        out[c] = s.map(tm[c])
out["growth_other_period"] = s.map(fin.growth_other_period)

# ---- flags carried over (1 = yes, 0 = no; check keeps its reason) ----
carried = {"1.6": (tickers, ["flag_secondary_venue", "flag_no_trading", "flag_last_trade_old", "flag_price_far_from_vanguard"]),
           "2.2": (tm, ["check"]),
           "8.5": (price, ["flag_few_days", "flag_window_beyond_download", "flag_jump", "flag_stale_window", "flag_no_fx"]),
           "8.6": (dv.set_index("symbol"), ["balance_sheet_at_end", "flag_debt_missing", "flag_cash_missing"])}
for step, (table, cols) in carried.items():
    for c in cols:
        out[c] = s.map(table[c])
        if c != "check":
            if out[c].isna().any():
                raise ValueError(f"Flag {c} of step {step} is missing for {int(out[c].isna().sum())} firms")
            out[c] = out[c].astype(int)

w = out.weight_pct
items = [("firms in the TTM sample", s.notna()),
         ("with sector", out.sector.notna()),
         ("with country (ISO3)", out.iso3.notna()),
         ("with ln analysts", out.ln_analysts.notna()),
         ("with ln dispersion", out.ln_dispersion.notna()),
         ("with institutional ownership", out.held_by_institutions.notna()),
         ("with insider ownership", out.held_by_insiders.notna()),
         ("with governance risk", out.governance_risk.notna()),
         ("with volatility and z-score", out.risk_z.notna()),
         ("  NA: price error in the twelve months", out.price_error.notna()),
         (f"  NA: fewer than {MIN_TRADING_DAYS} trading days", out.price_error.isna() & out.risk_z.isna())]
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in items], columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))
flags = [c for c in out.columns if c.startswith("flag_")] + ["balance_sheet_at_end", "financial", "reit", "rebuilt",
                                                           "growth_other_period"]
print("\nFlags, firms with 1:")
print(out[flags].sum().astype(int).to_string())
print("\nPrice errors:")
print(out[out.price_error.notna()][["symbol", "yahoo_name", "price_error", "weight_pct"]].to_string(index=False))
print("\nPercentiles:")
cols = ["ln_analysts", "ln_dispersion", "held_by_institutions", "held_by_insiders", "governance_risk",
        "volatility", "risk_z"]
print(out[cols].quantile([0.01, 0.1, 0.5, 0.9, 0.99]).round(3).to_string())

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

"""
================================================================================
STEP 8.7: FINANCIAL VARIABLES
================================================================================

Computes the firm-level financial variables of the TTM sample, for the same
twelve months and the same balance sheet as the dependent variables (8.6).
Each variable is computed where its own inputs exist, NA otherwise.

  Size      = ln(total assets in US dollars)
              Total assets: the balance sheet dated exactly at the end of the
              twelve months (8.6). US dollars: divided by the statement
              currency's rate averaged over the price window (8.5, carried in
              8.6), the same rate as market cap and EV in US dollars.
  Leverage  = total debt / total assets, same balance sheet. NA if the balance
              sheet has no Total Debt line (in EV that line counts as 0; here
              a missing line is not taken as zero debt).
  ROA       = net income / total assets: net income of the twelve months
              (Net Income Common Stockholders, Net Income if missing; 2.2),
              total assets at the end of the twelve months.
  Growth    = year-on-year revenue growth of the latest period of the twelve
              months, from the first of these sources that has it
              (growth_source):
              1. quarterly statements: revenue of the last quarter of the
                 twelve months / revenue of the same quarter a year earlier - 1
                 (for twelve months ending June 2026, April-June 2026 over
                 April-June 2025). Revenue: Total Revenue (Operating Revenue if
                 missing) of the quarterly income statement (2.1). Both
                 quarters dated within DATE_TOLERANCE_DAYS of the end of the
                 twelve months and of the same day a year earlier, the earlier
                 revenue above zero.
              2. Yahoo, same period: Yahoo's own figure (company summary saved
                 by 1.4 on 26 October 2026, field revenueGrowth): year-on-year
                 revenue growth of the firm's most recent reported period
                 (field mostRecentQuarter), used when that period ends within
                 DATE_TOLERANCE_DAYS of the end of the twelve months. For
                 half-yearly reporters the period is the half-year (January-June
                 2026 over January-June 2025). Where both 1 and 2 exist they
                 agree within 0.5 percentage points for 87% of firms.
              3. Yahoo, other period: the same figure when its period ends at
                 another date - almost always later (firms that had already
                 reported the September 2026 quarter, such as the twelve months
                 rebuilt to June in group 2). Marked by the dummy
                 growth_other_period = 1 (0 for sources 1 and 2; NA where there
                 is no growth).
              NA if none of the three has it.

Why one quarter and not twelve months: twelve-month growth needs eight
quarters, and the quarterly statements hold at most seven (Yahoo keeps only the
latest five quarters of revenue). Yahoo's own year-earlier twelve-month revenue
(fundamentals-timeseries) was tested on 340 firms on 27 October 2026: it
covered 60% of firms with five or more quarters, where the one-quarter growth
covered 98%, and almost none of the firms without quarterly data.

No logs other than size, no winsorising here: those follow once the estimation
sample is fixed.

Reads:    Output/8. TTM sample/8.6. Dependent variables.xlsx         (sheet Firms: balance sheet and income items, rate)
          Output/2. Download financials TTM/2.1. Financials/<symbol>.json   (quarterly income statements)
          Output/1. Tickers/1.4. Metadata/<symbol>.json               (company summary: revenueGrowth, mostRecentQuarter)
Produces: Output/8. TTM sample/8.7. Financial variables.xlsx
          (sheets: Firms - one row per firm: components and variables;
           Summary)
================================================================================
"""

import json
import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

DV_PATH = r"Output/8. TTM sample/8.6. Dependent variables.xlsx"
REPLIES_DIR = r"Output/2. Download financials TTM/2.1. Financials"
SUMMARY_DIR = r"Output/1. Tickers/1.4. Metadata"
OUTPUT_PATH = r"Output/8. TTM sample/8.7. Financial variables.xlsx"

DATE_TOLERANCE_DAYS = 15    # a quarter counts as ending on a date if it ends within this many days of it
REVENUE = ["TotalRevenue", "OperatingRevenue"]

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


dv = pd.read_excel(DV_PATH, sheet_name="Firms")
print(f"TTM sample: {len(dv):,} firms ({DV_PATH})")


def pick(values, names):
    v = {str(k).replace(" ", ""): x for k, x in values.items()}
    for n in names:
        if v.get(n) is not None:
            return float(v[n])
    return None


def quarter_revenue(quarters, day):
    """Revenue of the quarter ending within DATE_TOLERANCE_DAYS of day, and that quarter's end date."""
    for d, items in quarters.items():
        if abs((pd.Timestamp(d) - day).days) <= DATE_TOLERANCE_DAYS:
            r = pick(items, REVENUE)
            if r is not None:
                return r, d
    return None, None


rows = []
for f in dv.itertuples():
    with open(os.path.join(REPLIES_DIR, file_name(f.symbol) + ".json"), encoding="utf-8") as fh:
        qi = json.load(fh)["quarterly_income"]
    end = pd.Timestamp(f.end_date)
    rev_now, q_now = quarter_revenue(qi, end)
    rev_before, q_before = quarter_revenue(qi, end - pd.DateOffset(years=1))
    growth_q = rev_now / rev_before - 1 if rev_now is not None and rev_before and rev_before > 0 else None
    path = os.path.join(SUMMARY_DIR, file_name(f.symbol) + ".json")
    info = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            info = json.load(fh).get("info") or {}
    growth_y = info.get("revenueGrowth")
    y_period = pd.to_datetime(info["mostRecentQuarter"], unit="s") if info.get("mostRecentQuarter") else None
    y_same = bool(y_period is not None and abs((y_period - end).days) <= DATE_TOLERANCE_DAYS)
    if growth_q is not None:
        growth, source = growth_q, "quarterly statements"
    elif growth_y is not None and y_same:
        growth, source = growth_y, "Yahoo, same period"
    elif growth_y is not None:
        growth, source = growth_y, "Yahoo, other period"
    else:
        growth, source = None, "none"
    assets = f.total_assets if pd.notna(f.total_assets) and f.total_assets > 0 else None
    fx = f.fx_statement_per_usd if pd.notna(f.fx_statement_per_usd) else None
    rows.append({
        "symbol": f.symbol, "yahoo_name": f.yahoo_name, "group": f.group, "end_month": f.end_month,
        "statement_currency": f.statement_currency, "total_assets": f.total_assets, "total_debt": f.total_debt,
        "net_income": f.net_income, "fx_statement_per_usd": fx,
        "total_assets_usd": assets / fx if assets and fx else None,
        "size": np.log(assets / fx) if assets and fx else None,
        "leverage": f.total_debt / assets if assets and pd.notna(f.total_debt) else None,
        "roa": f.net_income / assets if assets and pd.notna(f.net_income) else None,
        "quarter_now": q_now, "revenue_quarter_now": rev_now,
        "quarter_year_earlier": q_before, "revenue_quarter_year_earlier": rev_before,
        "growth_quarterly": growth_q, "growth_yahoo": growth_y,
        "yahoo_period_end": y_period.date() if y_period is not None else None,
        "growth": growth, "growth_source": source,
        "growth_other_period": (1 if source == "Yahoo, other period" else 0) if growth is not None else None,
        "quarters_in_reply": len(qi), "weight_pct": f.weight_pct})
out = pd.DataFrame(rows)

w = out.weight_pct
items = [("firms in the TTM sample", out.symbol.notna()),
         ("with size", out["size"].notna()),
         ("with leverage", out.leverage.notna()),
         ("with ROA", out.roa.notna()),
         ("with growth", out.growth.notna()),
         ("  from quarterly statements", out.growth_source == "quarterly statements"),
         ("  from Yahoo, same period", out.growth_source == "Yahoo, same period"),
         ("  from Yahoo, other period (growth_other_period = 1)", out.growth_source == "Yahoo, other period"),
         ("  none", out.growth_source == "none"),
         ("with all four", out[["size", "leverage", "roa", "growth"]].notna().all(axis=1))]
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in items], columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))
print("\nGrowth source by group (firms):")
print(pd.crosstab(out.group, out.growth_source).to_string())
other = out[out.growth_source == "Yahoo, other period"]
print("\nYahoo, other period - end of Yahoo's period:")
print(pd.to_datetime(other.yahoo_period_end).dt.strftime("%Y-%m").value_counts().sort_index().to_string())
print("\nPercentiles:")
print(out[["size", "leverage", "roa", "growth"]].quantile([0.01, 0.1, 0.5, 0.9, 0.99]).round(3).to_string())

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

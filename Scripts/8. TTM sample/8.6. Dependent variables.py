"""
================================================================================
STEP 8.6: DEPENDENT VARIABLES
================================================================================

Computes the valuation ratios of the TTM sample: EV/Sales, EV/EBITDA and P/E,
with their components, in the currency of the firm's statements, and market
cap and EV also in US dollars.

Definitions
  Market cap  = average price over the window (8.5) x number of shares at the
                end of the twelve months (8.4: the balance sheet count,
                checked against Yahoo and corrected for splits and share-class
                or depositary-receipt mistakes; NA where it cannot be trusted)
  EV          = market cap + Total Debt - cash (Cash Cash Equivalents And Short
                Term Investments; Cash And Cash Equivalents if missing), from
                the quarterly balance sheet (2.1) dated exactly at the end of
                the twelve months. With that balance sheet but no debt or cash
                line, the line counts as 0 (as in Anna's script); flagged.
  Revenue     = Total Revenue (Operating Revenue if missing)      } twelve months
  EBITDA      = EBITDA (Normalized EBITDA if missing)             } of step 2.2
  Net income  = Net Income Common Stockholders (Net Income if missing)
  EV/Sales = EV / Revenue; EV/EBITDA = EV / EBITDA; P/E = market cap / Net income.
Each variable is computed where its own inputs exist, NA otherwise. A ratio is
also NA when its denominator is zero or negative (a negative multiple has no
valuation meaning; the components are kept). No logs, no winsorising here:
those follow once the estimation sample is fixed.

Balance sheet. Only a balance sheet dated exactly at the end of the twelve
months is used; a balance sheet of another date is not. Without it there is no
share count (8.4) and no debt or cash, so no market cap, EV or ratio. This
happens for about 840 firms (5.8% of weight): Indian firms publish a balance
sheet only at the half-year and the year end; many UK and Australian firms
report half-yearly; for some firms Yahoo has the income of the latest quarter
but not yet its balance sheet (Amazon, Boeing, HSBC: income to June 2026,
balance sheet to March 2026, still so on 27 October 2026).

Currency. The price is in the price currency, the statements in the statement
currency; they differ for about 830 firms (Chinese firms in Hong Kong: HKD
price, CNY statements). Market cap is converted into the statement currency
with the two exchange rates averaged over the price window (8.5):
market cap x (statement units per USD) / (price units per USD). Where the two
currencies are the same no rate is needed. Market cap and EV in US dollars:
divided by the statement currency's rate. Where a currency or rate is missing
(GEL; firms without a statement currency on Yahoo), the converted values are NA.

Financial firms (Yahoo sector "Financial Services") and REITs (industry
starting with "REIT") are marked: EV is not meaningful for them; kept for the
sample choice later.

Reads:    Output/2. Download financials TTM/2.2. Twelve months.xlsx   (sheets Firms, Income)
          Output/2. Download financials TTM/2.1. Financials/<symbol>.json   (quarterly balance sheets)
          Output/8. TTM sample/8.4. Filter.xlsx                       (sheet Firms: shares)
          Output/8. TTM sample/8.5. Price.xlsx                        (sheet Firms)
          Output/1. Tickers/1.6. Tickers.xlsx                         (sheet Firms: sector, industry)
Produces: Output/8. TTM sample/8.6. Dependent variables.xlsx
          (sheets: Firms - one row per firm: components, ratios, US dollar
           values, flags (1 = yes, 0 = no); Summary)
================================================================================
"""

import json
import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

TWELVE_MONTHS_PATH = r"Output/2. Download financials TTM/2.2. Twelve months.xlsx"
REPLIES_DIR = r"Output/2. Download financials TTM/2.1. Financials"
SHARES_PATH = r"Output/8. TTM sample/8.4. Filter.xlsx"
PRICE_PATH = r"Output/8. TTM sample/8.5. Price.xlsx"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.6. Dependent variables.xlsx"

# Items, in order of preference (yfinance names; spaces are ignored when matching)
TOTAL_DEBT = ["TotalDebt"]
CASH = ["CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalents"]
TOTAL_ASSETS = ["TotalAssets"]
REVENUE = ["TotalRevenue", "OperatingRevenue"]
EBITDA = ["EBITDA", "NormalizedEBITDA"]
NET_INCOME = ["NetIncomeCommonStockholders", "NetIncome"]

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


firms = pd.read_excel(TWELVE_MONTHS_PATH, sheet_name="Firms")
firms = firms[firms.used == True]
income = pd.read_excel(TWELVE_MONTHS_PATH, sheet_name="Income").set_index("symbol")
shares = pd.read_excel(SHARES_PATH, sheet_name="Firms").set_index("symbol")
price = pd.read_excel(PRICE_PATH, sheet_name="Firms").set_index("symbol")
tickers = pd.read_excel(TICKERS_PATH, sheet_name="Firms").set_index("symbol")
print(f"TTM sample: {len(firms):,} firms ({TWELVE_MONTHS_PATH}); share counts: {shares.shares.notna().sum():,} "
      f"({SHARES_PATH}); prices: {price.avg_price.notna().sum():,} ({PRICE_PATH})")


def pick(values, names):
    """First item of names present in values (a dict or Series), and which one it was."""
    v = {str(k).replace(" ", ""): x for k, x in values.items()}
    for n in names:
        x = v.get(n)
        if x is not None and not (isinstance(x, float) and np.isnan(x)):
            return float(x), n
    return None, None


def balance_sheet(symbol, end):
    """Items of the quarterly balance sheet dated exactly end ({} if there is none)."""
    with open(os.path.join(REPLIES_DIR, file_name(symbol) + ".json"), encoding="utf-8") as fh:
        qb = json.load(fh)["quarterly_balance"]
    return qb[end] if end in qb and pick(qb[end], TOTAL_ASSETS)[0] is not None else {}


rows = []
for f in firms.itertuples():
    end = str(f.end_date)[:10]
    p = price.loc[f.symbol]
    inc = income.loc[f.symbol]
    bs = balance_sheet(f.symbol, end)
    n_shares = shares.shares.get(f.symbol)
    n_shares = float(n_shares) if pd.notna(n_shares) else None
    debt, _ = pick(bs, TOTAL_DEBT)
    cash, cash_item = pick(bs, CASH)
    assets, _ = pick(bs, TOTAL_ASSETS)
    revenue, revenue_item = pick(inc, REVENUE)
    ebitda, ebitda_item = pick(inc, EBITDA)
    net_income, ni_item = pick(inc, NET_INCOME)

    # market cap in the price currency, then in the statement currency
    mcap_price_ccy = p.avg_price * n_shares if pd.notna(p.avg_price) and n_shares else None
    if p.price_unit == p.financials_currency:
        to_statement = 1.0
    elif pd.notna(p.fx_price_per_usd) and pd.notna(p.fx_financials_per_usd):
        to_statement = p.fx_financials_per_usd / p.fx_price_per_usd
    else:
        to_statement = None
    mcap = mcap_price_ccy * to_statement if mcap_price_ccy and to_statement else None
    ev = mcap + (debt or 0) - (cash or 0) if mcap and assets is not None else None
    fx = p.fx_financials_per_usd

    sector, industry = tickers.sector.get(f.symbol), tickers.industry.get(f.symbol)
    rows.append({
        "symbol": f.symbol, "yahoo_name": f.yahoo_name, "group": f.group, "end_month": f.end_month,
        "end_date": end, "statement_currency": p.financials_currency, "price_currency": p.price_unit,
        "avg_price": p.avg_price, "shares": n_shares, "shares_status": shares.status.get(f.symbol),
        "market_cap_price_ccy": mcap_price_ccy, "to_statement_ccy": to_statement, "market_cap": mcap,
        "balance_sheet_at_end": bool(bs), "total_debt": debt, "cash": cash, "cash_item": cash_item,
        "total_assets": assets, "ev": ev,
        "revenue": revenue, "revenue_item": revenue_item, "ebitda": ebitda, "ebitda_item": ebitda_item,
        "net_income": net_income, "net_income_item": ni_item,
        "ev_sales": ev / revenue if ev is not None and revenue and revenue > 0 else None,
        "ev_ebitda": ev / ebitda if ev is not None and ebitda and ebitda > 0 else None,
        "pe": mcap / net_income if mcap and net_income and net_income > 0 else None,
        "market_cap_usd": mcap / fx if mcap and pd.notna(fx) else None,
        "ev_usd": ev / fx if ev is not None and pd.notna(fx) else None,
        "fx_statement_per_usd": fx,
        "financial": bool(isinstance(sector, str) and "Financial" in sector),
        "reit": bool(isinstance(industry, str) and industry.startswith("REIT")),
        "sector": sector, "industry": industry,
        "flag_debt_missing": assets is not None and debt is None,
        "flag_cash_missing": assets is not None and cash is None,
        "weight_pct": f.weight_pct})
out = pd.DataFrame(rows)

w = out.weight_pct
nonfin = ~out.financial & ~out.reit
items = [("firms in the TTM sample", out.symbol.notna()),
         ("with a price", out.avg_price.notna()),
         ("with a balance sheet at the end of the twelve months", out.balance_sheet_at_end),
         ("with a share count (8.4)", out.shares.notna()),
         ("  ... no debt line (counted as 0)", out.flag_debt_missing),
         ("  ... no cash line (counted as 0)", out.flag_cash_missing),
         ("with market cap (statement currency)", out.market_cap.notna()),
         ("with EV", out.ev.notna()),
         ("with EV/Sales", out.ev_sales.notna()),
         ("with EV/EBITDA", out.ev_ebitda.notna()),
         ("with P/E", out.pe.notna()),
         ("  EBITDA zero or negative", out.ebitda.notna() & (out.ebitda <= 0)),
         ("  net income zero or negative", out.net_income.notna() & (out.net_income <= 0)),
         ("with market cap in US dollars", out.market_cap_usd.notna()),
         ("financial firms (Yahoo sector)", out.financial),
         ("REITs", out.reit),
         ("non-financial, non-REIT with EV/Sales", nonfin & out.ev_sales.notna()),
         ("non-financial, non-REIT with EV/EBITDA", nonfin & out.ev_ebitda.notna()),
         ("EV zero or negative", out.ev.notna() & (out.ev <= 0))]
summary = pd.DataFrame([(t, int(m.sum()), round(w[m].sum(), 2)) for t, m in items], columns=["item", "firms", "weight_pct"])
print("\n" + summary.to_string(index=False))

q = out[["ev_sales", "ev_ebitda", "pe"]].quantile([0.01, 0.1, 0.5, 0.9, 0.99]).round(2)
print("\nRatio percentiles (all firms with the ratio):")
print(q.to_string())

# flags as 1/0 (Docs/Variable definitions - TTM sample.xlsx)
for c in ["balance_sheet_at_end", "financial", "reit", "flag_debt_missing", "flag_cash_missing"]:
    out[c] = out[c].astype(int)

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

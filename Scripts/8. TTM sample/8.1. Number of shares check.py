"""
================================================================================
STEP 8.1: NUMBER OF SHARES CHECK
================================================================================

Checks, for every firm of the TTM sample, the number of shares that the market
cap will be built from, against a second source.

Market cap = price x number of shares. The number of shares is the count on the
quarterly balance sheet (2.1) dated exactly at the end of the twelve months
(Ordinary Shares Number; Share Issued if missing): this is how Yahoo builds its
own market cap. It can be wrong for the price it is multiplied by: a firm with
several share classes (Berkshire Hathaway counts in class-A equivalents, the
listing is the B share), a depositary receipt (the balance sheet counts
ordinary shares, the price is per ADS), a split after the end of the twelve
months (our prices are adjusted for it, the count is not).

The second source is Yahoo's quoted market cap of the firm's listing (1.4),
taken on a known day (1.4, regularMarketTime: almost all 26 October 2026),
divided by our own close on that day (4.1). This is the number of shares Yahoo
uses for that listing, in units of its price; it accounts for share classes and
ADS ratios. Both counts are thus compared on the same price, so no price
movement enters: shares_ratio = balance sheet count / Yahoo count. What is left
are mistakes, splits, and genuine changes between the end of the twelve months
and October 2026 (share issues, buybacks):
  match         within MATCH_TOLERANCE (5%)
  small         between 5% and MISTAKE_THRESHOLD (25%)
  large         beyond MISTAKE_THRESHOLD
  Yahoo only    no balance sheet at the end of the twelve months
  balance only  no Yahoo market cap (the count cannot be checked)
  neither
The firms in "small" and "large" are explored in step 8.2.

The price window of the ratios (8.5) plays no part here.

Also kept: our close on Yahoo's day against Yahoo's price that day, a unit
check (pence against pounds, for example).

Reads:    Output/2. Download financials TTM/2.2. Twelve months.xlsx   (sheet Firms: used firms, end_date, price_currency)
          Output/2. Download financials TTM/2.1. Financials/<symbol>.json   (quarterly balance sheets)
          Output/1. Tickers/1.4. Metadata.xlsx                        (sheet Listings: marketCap, regularMarketTime, regularMarketPrice)
          Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (close on Yahoo's day)
          Output/7. Country and FX/7.2. Exchange rates.xlsx            (sheet Sub-units)
Produces: Output/8. TTM sample/8.1. Number of shares check.xlsx
          (sheets: Firms - one row per firm: both counts, ratio, class;
           Summary)
================================================================================
"""

import json
import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

TWELVE_MONTHS_PATH = r"Output/2. Download financials TTM/2.2. Twelve months.xlsx"
REPLIES_DIR = r"Output/2. Download financials TTM/2.1. Financials"
METADATA_PATH = r"Output/1. Tickers/1.4. Metadata.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
FX_PATH = r"Output/7. Country and FX/7.2. Exchange rates.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.1. Number of shares check.xlsx"

MATCH_TOLERANCE = 0.05      # share counts within this share of each other: match
MISTAKE_THRESHOLD = 0.25    # share counts further apart than this: large
PRICE_CHECK_TOLERANCE = 0.01  # our close vs Yahoo's price on Yahoo's day beyond this: flagged

SHARES = ["OrdinarySharesNumber", "ShareIssued"]
TOTAL_ASSETS = ["TotalAssets"]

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
meta = pd.read_excel(METADATA_PATH, sheet_name="Listings").drop_duplicates("symbol").set_index("symbol")
sub = pd.read_excel(FX_PATH, sheet_name="Sub-units")
divide_by = dict(zip(sub.code, sub.divide_by))
print(f"TTM sample: {len(firms):,} firms ({TWELVE_MONTHS_PATH}); Yahoo market cap: "
      f"{meta.marketCap.reindex(firms.symbol).notna().sum():,} ({METADATA_PATH})")


def pick(values, names):
    v = {str(k).replace(" ", ""): x for k, x in values.items()}
    for n in names:
        if v.get(n) is not None:
            return float(v[n]), n
    return None, None


def balance_shares(symbol, end):
    """Shares on the quarterly balance sheet dated end (None if there is no balance sheet that day)."""
    with open(os.path.join(REPLIES_DIR, file_name(symbol) + ".json"), encoding="utf-8") as fh:
        qb = json.load(fh)["quarterly_balance"]
    if end not in qb or pick(qb[end], TOTAL_ASSETS)[0] is None:
        return None, None
    return pick(qb[end], SHARES)


def close_on(symbol, day):
    """Our last close on or before day, and its date."""
    path = os.path.join(PRICES_DIR, file_name(symbol) + ".csv.gz")
    p = pd.read_csv(path, compression="gzip", parse_dates=["date"])
    p = p[p.close.notna() & (p.close > 0) & (p.date <= day)]
    return (p.close.iloc[-1], p.date.iloc[-1]) if len(p) else (None, None)


rows = []
for f in firms.itertuples():
    end = str(f.end_date)[:10]
    factor = divide_by.get(f.price_currency, 1)                         # pence -> pounds and so on
    b_shares, b_item = balance_shares(f.symbol, end)
    y_mcap = meta.marketCap.get(f.symbol)
    y_day = meta.regularMarketTime.get(f.symbol)
    y_price = meta.regularMarketPrice.get(f.symbol)
    close, close_day = close_on(f.symbol, pd.Timestamp(y_day)) if pd.notna(y_day) else (None, None)
    close_main = close / factor if close else None
    y_shares = y_mcap / close_main if pd.notna(y_mcap) and y_mcap > 0 and close_main else None
    ratio = b_shares / y_shares if b_shares and y_shares else None
    if b_shares and y_shares:
        off = abs(np.log(ratio))
        cls = "match" if off <= np.log(1 + MATCH_TOLERANCE) else \
              "small" if off <= np.log(1 + MISTAKE_THRESHOLD) else "large"
    else:
        cls = "Yahoo only" if y_shares else "balance only" if b_shares else "neither"
    rows.append({
        "symbol": f.symbol, "yahoo_name": f.yahoo_name, "end_date": end, "price_currency": f.price_currency,
        "balance_shares": b_shares, "balance_shares_item": b_item,
        "yahoo_market_cap": y_mcap, "yahoo_day": pd.Timestamp(y_day).date() if pd.notna(y_day) else None,
        "close_on_yahoo_day": close_main, "close_date": close_day.date() if close_day is not None else None,
        "yahoo_price": y_price / factor if pd.notna(y_price) else None,
        "yahoo_shares": y_shares, "shares_ratio": ratio, "class": cls,
        "flag_price_unit": bool(close_main and pd.notna(y_price) and y_price > 0
                                and abs(close_main / (y_price / factor) - 1) > PRICE_CHECK_TOLERANCE),
        "weight_pct": f.weight_pct})
out = pd.DataFrame(rows)

order = ["match", "small", "large", "Yahoo only", "balance only", "neither"]
summary = (out.groupby("class").agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"))
           .reindex(order).fillna(0).reset_index())
summary.loc[len(summary)] = ["total", summary.firms.sum(), summary.weight_pct.sum()]
summary["firms"] = summary.firms.astype(int)
summary["weight_pct"] = summary.weight_pct.round(2)
print("\nShare counts, balance sheet against Yahoo (same day, same price):")
print(summary.to_string(index=False))
r = out.shares_ratio.dropna()
print("\nRatio balance sheet / Yahoo count, distribution:")
print(pd.cut(r, [0, 1 / 3, 0.8, 1 / 1.05, 1.05, 1.25, 3, np.inf]).value_counts().sort_index().to_string())
print(f"\nOur close differs from Yahoo's price on Yahoo's day by more than {PRICE_CHECK_TOLERANCE:.0%}: "
      f"{int(out.flag_price_unit.sum())} firms")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

"""
================================================================================
STEP 8.5: PRICE
================================================================================

Gives every firm of the TTM sample its price for the valuation ratios: the
average daily closing price over the two calendar months after the end of its
twelve months (Docs/Pipeline overview.md). Twelve months ending June 2026
are priced over July - August 2026, ending August 2026 over September - October
2026, and so on.

The TTM sample is the firms that step 2.2 marks as used (8,418), with their end
month (May, June, July or August 2026).

Price. The daily close of 4.1 (column close): adjusted for later splits, not
for dividends - the price as quoted, apart from splits. The share counts of the
statements are also restated for later splits, so price x shares gives the
market value whatever split happened after the window. Prices are in the
listing's price currency; prices in a sub-unit (pence, cents, agorot, fils) are
divided by the factor in 7.2 (sheet Sub-units), so avg_price is in the currency
itself (GBP, ZAR, ILS, KWD).

Exchange rates. The average over the same window of the daily rates of 7.2
(units per US dollar), for the price currency and for the statement currency;
1 for the US dollar, empty where 7.2 has no rates (GEL). Nothing is converted
here: the rates are carried to the steps that compute the variables.

Checks (flagged, not dropped; flags are 1 = yes, 0 = no):
  - fewer than MIN_TRADING_DAYS trading days in the window: the price is left
    empty (a firm that stopped trading or started late);
  - the window runs beyond the last date downloaded: the prices and rates were
    downloaded on 27 October 2026, so the window to 31 October 2026 (twelve
    months ending August) lacks its last days; treated as complete for now
    (Docs/Pipeline overview.md, open points);
  - the largest one-day move of the close within the window above JUMP_FLAG
    (a price error or a split Yahoo has not applied);
  - a stale window: more than STALE_SHARE of the window's days with zero
    trading volume (flag_stale_window). On such days Yahoo repeats the last
    quote (a suspension, very thin trading), so the average is mostly a frozen
    price. Kept for now; whether these prices are used is a sample decision.

Reads:    Output/2. Download financials TTM/2.2. Twelve months.xlsx   (sheet Firms)
          Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (daily prices)
          Output/7. Country and FX/7.2. Exchange rates.xlsx             (sheets Rates, Sub-units)
Produces: Output/8. TTM sample/8.5. Price.xlsx
          (sheets: Firms - one row per firm of the TTM sample: window, average
           price, trading days, exchange rates, checks; Summary)
================================================================================
"""

import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

TWELVE_MONTHS_PATH = r"Output/2. Download financials TTM/2.2. Twelve months.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
FX_PATH = r"Output/7. Country and FX/7.2. Exchange rates.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.5. Price.xlsx"

WINDOW_MONTHS = 2           # price window: this many calendar months after the end month of the twelve months
MIN_TRADING_DAYS = 10       # fewer trading days with a close in the window: no price (a full two months has about 42)
JUMP_FLAG = 3.0             # flag a one-day move of the close within the window above this factor
STALE_SHARE = 0.5           # flag a window with more than this share of days with zero volume

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


firms = pd.read_excel(TWELVE_MONTHS_PATH, sheet_name="Firms")
firms = firms[firms.used == True].copy()
print(f"TTM sample: {len(firms):,} firms ({TWELVE_MONTHS_PATH}, used)")
print(firms.end_month.value_counts().sort_index().to_string())

rates = pd.read_excel(FX_PATH, sheet_name="Rates", parse_dates=["date"]).set_index("date")
sub = pd.read_excel(FX_PATH, sheet_name="Sub-units")
to_currency, divide_by = dict(zip(sub.code, sub.currency)), dict(zip(sub.code, sub.divide_by))
print(f"Exchange rates: {rates.shape[1]} currencies, {rates.index.min().date()} - {rates.index.max().date()} ({FX_PATH})")


def price_path(symbol):
    return os.path.join(PRICES_DIR, file_name(symbol) + ".csv.gz")


def average_rate(currency, start, end):
    """Average units of the currency per US dollar over the window (1 for USD, None if no rates)."""
    if currency == "USD":
        return 1.0, None
    if currency not in rates.columns:
        return None, 0
    r = rates.loc[start:end, currency].dropna()
    return (r.mean() if len(r) else None), len(r)


rows = []
for f in firms.itertuples():
    end = pd.Period(f.end_month, "M")
    start, stop = (end + 1).start_time, (end + WINDOW_MONTHS).end_time.normalize()
    row = {"symbol": f.symbol, "yahoo_name": f.yahoo_name, "group": f.group, "end_month": f.end_month,
           "window_start": start.date(), "window_end": stop.date(), "price_currency": f.price_currency}
    p = pd.read_csv(price_path(f.symbol), compression="gzip", parse_dates=["date"]) \
        if os.path.exists(price_path(f.symbol)) else pd.DataFrame(columns=["date", "close", "volume"])
    p = p[p.close.notna() & (p.close > 0)]
    w = p[(p.date >= start) & (p.date <= stop)]
    last_download = p.date.max()
    unit = to_currency.get(f.price_currency, f.price_currency)
    factor = divide_by.get(f.price_currency, 1)
    moves = np.abs(np.log(p[p.date <= stop].close).diff())[p.date >= start] if len(w) else pd.Series(dtype=float)
    row |= {"trading_days": len(w),
            "zero_volume_share": round(float((w.volume == 0).mean()), 3) if len(w) else None,
            "avg_close_quoted": w.close.mean() if len(w) >= MIN_TRADING_DAYS else None,
            "divide_by": factor, "price_unit": unit,
            "avg_price": w.close.mean() / factor if len(w) >= MIN_TRADING_DAYS else None,
            "first_close": w.close.iloc[0] if len(w) else None, "last_close": w.close.iloc[-1] if len(w) else None,
            "largest_daily_move": round(float(np.exp(moves.max())), 2) if moves.notna().any() else None,
            "last_price_downloaded": last_download.date() if pd.notna(last_download) else None}
    fx_p, fx_p_days = average_rate(unit, start, stop)
    stmt = to_currency.get(f.financials_currency, f.financials_currency)
    fx_s, _ = average_rate(stmt, start, stop)
    row |= {"fx_price_per_usd": fx_p, "fx_days": fx_p_days, "financials_currency": stmt, "fx_financials_per_usd": fx_s}
    row |= {"flag_few_days": len(w) < MIN_TRADING_DAYS,
            "flag_window_beyond_download": bool(stop > rates.index.max()),     # the downloads end before the window
            "flag_jump": bool(row["largest_daily_move"] and row["largest_daily_move"] > JUMP_FLAG),
            "flag_stale_window": bool(len(w) and (w.volume == 0).mean() > STALE_SHARE),
            "flag_no_fx": fx_p is None or fx_s is None}
    rows.append(row)
out = pd.DataFrame(rows).merge(firms[["symbol", "weight_pct"]], on="symbol", how="left")

has = out.avg_price.notna()
summary = pd.DataFrame([
    ("firms in the TTM sample", len(out), out.weight_pct.sum()),
    ("with a price", has.sum(), out.weight_pct[has].sum()),
    (f"no price: fewer than {MIN_TRADING_DAYS} trading days in the window", out.flag_few_days.sum(),
     out.weight_pct[out.flag_few_days].sum()),
    ("window runs beyond the download (treated as complete)", out.flag_window_beyond_download.sum(),
     out.weight_pct[out.flag_window_beyond_download].sum()),
    (f"one-day move above x{JUMP_FLAG:g} in the window (check)", out.flag_jump.sum(), out.weight_pct[out.flag_jump].sum()),
    (f"stale window: over {STALE_SHARE:.0%} of days with zero volume", out.flag_stale_window.sum(),
     out.weight_pct[out.flag_stale_window].sum()),
    ("price or statement currency without rates", out.flag_no_fx.sum(), out.weight_pct[out.flag_no_fx].sum()),
    ("price currency differs from statement currency", (out.price_unit != out.financials_currency).sum(),
     out.weight_pct[out.price_unit != out.financials_currency].sum()),
], columns=["item", "firms", "weight_pct"])
summary["weight_pct"] = summary.weight_pct.round(2)
print("\n" + summary.to_string(index=False))
print("\nWindows:")
print(out.groupby(["end_month", "window_start", "window_end"]).agg(
    firms=("symbol", "size"), median_trading_days=("trading_days", "median")).reset_index().to_string(index=False))
if out.flag_jump.any():
    print("\nOne-day moves in the window above the flag:")
    print(out[out.flag_jump][["symbol", "yahoo_name", "largest_daily_move", "weight_pct"]].to_string(index=False))

# flags as 1/0 (Docs/Variable definitions - TTM sample.xlsx)
for c in ["flag_few_days", "flag_window_beyond_download", "flag_jump", "flag_stale_window", "flag_no_fx"]:
    out[c] = out[c].astype(int)

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

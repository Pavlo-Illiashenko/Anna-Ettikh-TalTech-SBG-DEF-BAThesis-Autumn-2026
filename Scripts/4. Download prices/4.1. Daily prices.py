"""
================================================================================
STEP 4.1: DAILY PRICES
================================================================================

Downloads daily prices for about the last ten years for every firm in the ticker
list, through yfinance (Ticker.history), one request per firm.

Why daily: to measure risk from the firm's own returns - the standard deviation
of daily returns in each year, the market-based z-score (average daily return
and its standard deviation per year; Lepetit et al. 2008), and possibly beta
(which also needs index prices, not downloaded here). Daily prices also give the
average price over any window, such as the quarter after a fiscal year end.

Columns kept, one row per trading day (dates are the exchange's local dates):
  close          closing price, adjusted for later splits (Yahoo adjusts every
                 past price when a split happens), not for dividends
  adj_close      closing price adjusted for splits and dividends: the series for
                 returns (total return)
  volume         shares traded, adjusted for later splits
  dividends      cash dividend per share paid that day
  stock_splits   split ratio on the day of a split (0 otherwise)
Prices are in the price currency of the listing (1.6, price_currency; GBp, ZAc,
ILA are pence/cents, KWF fils). Open, high and low are not kept.

Each firm's prices are saved as one compressed CSV file (about 45 KB for ten
years), which pandas reads directly, and are not requested again on a rerun.
A firm that Yahoo returns no rows for is saved as an empty file, so a rerun
does not ask again; delete its file to retry it.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx     (sheet Firms, column symbol)
Produces: Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (one file per firm)
          Output/4. Download prices/4.1. Daily prices.xlsx
          (sheets: Firms - first and last date, trading days, years covered,
           largest daily move; Summary)
================================================================================
"""

import os
import time
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
OUTPUT_PATH = r"Output/4. Download prices/4.1. Daily prices.xlsx"

START_DATE = "2016-01-01"   # first day requested: ten full calendar years 2016-2025, plus 2026 to date
FULL_YEAR_DAYS = 200        # inventory only: a calendar year with at least this many trading days counts as covered
JUMP_FLAG = 3.0             # inventory only: flag a one-day move in adj_close above this factor (data error, not news)

PAUSE_SECONDS = 0           # between firms; 0.4 was safe, 0 tested on 27 Oct 2026 (raise if Yahoo starts refusing)
RETRIES = 5                 # attempts per firm on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

COLUMNS = {"Close": "close", "Adj Close": "adj_close", "Volume": "volume",
           "Dividends": "dividends", "Stock Splits": "stock_splits"}

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


os.environ["CURL_CA_BUNDLE"] = CERTIFICATE_PATH
import yfinance as yf      # imported after the certificate path is set

firms = pd.read_excel(TICKERS_PATH, sheet_name="Firms")
symbols = list(dict.fromkeys(firms.symbol.dropna()))
print(f"Firms: {len(symbols):,} ({TICKERS_PATH})")


def price_path(symbol):
    return os.path.join(PRICES_DIR, file_name(symbol) + ".csv.gz")


# ---- download ----
os.makedirs(PRICES_DIR, exist_ok=True)
todo = [s for s in symbols if not os.path.exists(price_path(s))]
print(f"Already saved: {len(symbols) - len(todo):,}; to download: {len(todo):,}")
t0, failed = time.time(), []
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            h = yf.Ticker(s).history(start=START_DATE, auto_adjust=False, actions=True)
            h = h.reindex(columns=list(COLUMNS)).rename(columns=COLUMNS)
            h.index = pd.Index(pd.DatetimeIndex(h.index).date, name="date")     # also for an empty reply
            tmp = price_path(s) + ".tmp"
            h.to_csv(tmp, compression="gzip")
            os.replace(tmp, price_path(s))
            break
        except Exception as e:
            print(f"  {s}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    else:
        failed.append(s)
    time.sleep(PAUSE_SECONDS)
    if k % 500 == 0:
        print(f"  downloaded {k:,}/{len(todo):,}  ({(time.time() - t0) / 60:.0f} min)", flush=True)
if todo:
    print(f"Downloaded {len(todo) - len(failed):,}; failed after retries: {len(failed)} (rerun to try again)")

# ---- inventory ----
rows = []
for s in symbols:
    if not os.path.exists(price_path(s)):
        rows.append({"symbol": s, "downloaded": False})
        continue
    p = pd.read_csv(price_path(s), compression="gzip", parse_dates=["date"])
    p = p[p.adj_close.notna()]
    if p.empty:
        rows.append({"symbol": s, "downloaded": True, "trading_days": 0})
        continue
    years = p.date.dt.year.value_counts()
    full = sorted(y for y, n in years.items() if n >= FULL_YEAR_DAYS)
    ac = p.adj_close[p.adj_close > 0]
    jump = float(np.exp(np.abs(np.log(ac).diff()).max())) if len(ac) > 1 else None
    rows.append({"symbol": s, "downloaded": True, "trading_days": len(p),
                 "first_date": p.date.min().date() if len(p) else None,
                 "last_date": p.date.max().date() if len(p) else None,
                 "full_years": len(full), "first_full_year": full[0] if full else None,
                 "splits": int((p.stock_splits > 0).sum()),
                 "largest_daily_move": round(jump, 2) if jump else None,
                 "flag_jump": bool(jump and jump > JUMP_FLAG)})
inv = pd.DataFrame(rows).merge(firms[["symbol", "price_currency", "weight_pct"]], on="symbol", how="left")

has = inv.trading_days.fillna(0) > 0
summary = pd.concat([
    pd.DataFrame({"item": ["firms", "downloaded", "with prices", "without prices",
                           f"with all ten years {START_DATE[:4]}-{int(START_DATE[:4]) + 9} covered",
                           f"one-day move above x{JUMP_FLAG:g} (check)"],
                  "count": [len(inv), int(inv.downloaded.sum()), int(has.sum()), int((~has).sum()),
                            int((inv.full_years >= 10).sum()), int(inv.flag_jump.eq(True).sum())]}),
    inv[has].first_full_year.fillna(0).astype(int).value_counts().sort_index().rename_axis("item")
       .reset_index(name="count").assign(item=lambda x: "first full year " + x.item.astype(str).replace("0", "none"))])
print("\n" + summary.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    inv.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

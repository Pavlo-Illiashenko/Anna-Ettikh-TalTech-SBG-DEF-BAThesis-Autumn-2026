"""
================================================================================
STEP 8.2: ERRORS AND MISTAKES
================================================================================

Sorts out why the two share counts of step 8.1 differ, for the firms where they
differ by more than 5% (classes "small" and "large"): a genuine change in the
number of shares between the end of the twelve months and October 2026, a stock
split, or a mistake in the balance sheet count.

Source: Yahoo's history of shares outstanding (yfinance get_shares_full), one
request per firm, from HISTORY_START. It gives the count on each date Yahoo
recorded one, as reported at the time (not restated for later splits). Each
reply is saved unchanged, one CSV file per firm, and not requested again on a
rerun.

Three counts per firm, all compared in units of the listing:
  balance   shares on the balance sheet at the end of the twelve months (8.1)
  history   Yahoo's history: the count on the end of the twelve months, and
            on Yahoo's day (the last recorded count on or before each date)
  Yahoo     Yahoo's market cap / our close on Yahoo's day (8.1)

Splits. Our prices are adjusted for every later split (4.1), but a balance
sheet count at the end of the twelve months is not, if the split came after.
The split factor is the product of the splits in 4.1 after the end of the
twelve months; balance_adjusted = balance x split factor.

Verdict, in this order (counts "agree" within MATCH_TOLERANCE):
  split            balance_adjusted agrees with Yahoo, and there was a split
                   after the end: the balance count is right for its date; the
                   market cap needs the split factor
  change           balance agrees with history at the end, and history on
                   Yahoo's day agrees with Yahoo: the count changed after the
                   end (issue, buyback, merger); the balance count is right
  balance mistake  history at the end agrees with Yahoo's basis (history on
                   Yahoo's day agrees with Yahoo) but not with balance: the
                   balance sheet counts something else (another share class,
                   ordinary shares behind a depositary receipt); the right count
                   at the end is history at the end
  unresolved       anything else (no history, or history on another basis):
                   to be checked by hand. Mostly firms whose listed shares are
                   only part of the ownership (US firms with exchangeable
                   units, REITs with operating-partnership units): Yahoo's
                   market cap includes the units, the balance sheet and the
                   history count only the listed class.

Draft fixes. The "balance mistake" firms with a large difference and no split
after the end are written to sheet Draft fixes, in the layout of the Input file
of step 8.3 (Input/8. TTM sample/Share count fixes.xlsx, sheet Fixes): symbol,
shares (the history count at the end of the twelve months), source, reason.
Rows are copied into the Input file after review; nothing here is applied.
A small balance mistake (5-25%) is less certain - Yahoo's history records a
count only on some dates - and is not drafted.

Reads:    Output/8. TTM sample/8.1. Number of shares check.xlsx      (sheet Firms)
          Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (stock_splits)
Produces: Output/8. TTM sample/8.2. Errors and mistakes/<symbol>.csv   (one raw reply per firm)
          Output/8. TTM sample/8.2. Errors and mistakes.xlsx
          (sheets: Firms - the three counts, split factor, verdict, the count
           for the end of the twelve months; Draft fixes; Summary)
================================================================================
"""

import os
import time
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
CHECK_PATH = r"Output/8. TTM sample/8.1. Number of shares check.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
HISTORY_DIR = r"Output/8. TTM sample/8.2. Errors and mistakes"
OUTPUT_PATH = r"Output/8. TTM sample/8.2. Errors and mistakes.xlsx"

CLASSES = ["small", "large"]    # 8.1 classes checked here
HISTORY_START = "2025-01-01"    # first date of the share history requested
MATCH_TOLERANCE = 0.05          # two counts within this share of each other agree

PAUSE_SECONDS = 0.4         # between requests
RETRIES = 5                 # attempts per request on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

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

check = pd.read_excel(CHECK_PATH, sheet_name="Firms")
firms = check[check["class"].isin(CLASSES)].copy()
print(f"Firms to check: {len(firms)} ({', '.join(CLASSES)} in {CHECK_PATH})")


def history_path(symbol):
    return os.path.join(HISTORY_DIR, file_name(symbol) + ".csv")


# ---- download ----
os.makedirs(HISTORY_DIR, exist_ok=True)
todo = [s for s in firms.symbol if not os.path.exists(history_path(s))]
print(f"Already saved: {len(firms) - len(todo)}; to download: {len(todo)}")
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            h = yf.Ticker(s).get_shares_full(start=HISTORY_START)
            h = pd.Series(dtype=float) if h is None else h
            out = pd.DataFrame({"date": pd.DatetimeIndex(h.index).tz_localize(None) if len(h) else [],
                                "shares": h.values})
            out.to_csv(history_path(s) + ".tmp", index=False)
            os.replace(history_path(s) + ".tmp", history_path(s))
            break
        except Exception as e:
            print(f"  {s}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    time.sleep(PAUSE_SECONDS)
    if k % 50 == 0:
        print(f"  downloaded {k}/{len(todo)}", flush=True)


# ---- verdicts ----
def agree(a, b):
    return bool(a and b and abs(np.log(a / b)) <= np.log(1 + MATCH_TOLERANCE))


def count_on(h, day):
    before = h[h.date <= day]
    return float(before.shares.iloc[-1]) if len(before) else None


rows = []
for f in firms.itertuples():
    h = pd.read_csv(history_path(f.symbol), parse_dates=["date"]).dropna().sort_values("date")
    end, yday = pd.Timestamp(f.end_date), pd.Timestamp(f.yahoo_day) if pd.notna(f.yahoo_day) else None
    hist_end = count_on(h, end)
    hist_yday = count_on(h, yday) if yday is not None else None
    p = pd.read_csv(os.path.join(PRICES_DIR, file_name(f.symbol) + ".csv.gz"), parse_dates=["date"])
    splits = p[(p.date > end) & (p.stock_splits > 0)]
    factor = float(splits.stock_splits.prod()) if len(splits) else 1.0
    adj = f.balance_shares * factor
    if factor != 1 and agree(adj, f.yahoo_shares):
        verdict, right = "split", adj
    elif agree(f.balance_shares, hist_end) and agree(hist_yday, f.yahoo_shares):
        verdict, right = "change", adj
    elif agree(hist_yday, f.yahoo_shares) and hist_end and not agree(f.balance_shares, hist_end):
        verdict, right = "balance mistake", hist_end
    else:
        verdict, right = "unresolved", None
    rows.append({"symbol": f.symbol, "yahoo_name": f.yahoo_name, "end_date": f.end_date, "yahoo_day": f.yahoo_day, "balance_shares": f.balance_shares,
                 "split_factor_after_end": factor,
                 "split_dates": ", ".join(str(d.date()) for d in splits.date), "balance_adjusted": adj,
                 "history_at_end": hist_end, "history_on_yahoo_day": hist_yday, "yahoo_shares": f.yahoo_shares,
                 "history_records": len(h), "verdict": verdict, "shares_for_market_cap": right,
                 "weight_pct": f.weight_pct})
out = pd.DataFrame(rows).merge(firms[["symbol", "class", "shares_ratio"]], on="symbol")

summary = (out.groupby(["class", "verdict"]).agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"))
           .round(2).reset_index())
print("\n" + summary.to_string(index=False))
for v in ["split", "balance mistake", "unresolved"]:
    print(f"\n{v}, by weight:")
    print(out[out.verdict == v].sort_values("weight_pct", ascending=False)
          [["symbol", "yahoo_name", "shares_ratio", "split_factor_after_end", "balance_shares", "history_at_end",
            "history_on_yahoo_day", "yahoo_shares", "weight_pct"]].head(25).to_string(index=False))

draft = out[(out.verdict == "balance mistake") & (out["class"] == "large") & (out.split_factor_after_end == 1)]
draft = pd.DataFrame({
    "symbol": draft.symbol, "yahoo_name": draft.yahoo_name, "shares": draft.history_at_end,
    "source": "Yahoo share history (get_shares_full), last count on or before " + draft.end_date.astype(str),
    "reason": [f"balance sheet count {b:,.0f} is {b / h:.3g}x the history count; history agrees with Yahoo's "
               f"market cap" for b, h in zip(draft.balance_shares, draft.history_at_end)]}) \
    .sort_values("symbol")
print(f"\nDraft fixes (large balance mistakes, no split): {len(draft)}")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    draft.to_excel(xl, sheet_name="Draft fixes", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

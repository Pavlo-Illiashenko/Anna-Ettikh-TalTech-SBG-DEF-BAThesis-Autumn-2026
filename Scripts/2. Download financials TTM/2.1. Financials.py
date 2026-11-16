"""
================================================================================
STEP 2.1: FINANCIALS
================================================================================

Downloads the financial statements of every firm in the ticker list, through
yfinance, three requests per firm:

  trailing income      Yahoo's own twelve-month totals for every income item,
                       for the twelve months ending on the latest period end
                       (one column, dated with that end date)
  quarterly income     every income item for each quarter separately (the last
                       five or six quarters); empty for firms that report only
                       half-yearly
  quarterly balance    the balance sheet on each reporting date (the last five or
                       six), including the number of shares

The twelve-month window of the study is chosen later (step 2.2) from what these
replies contain. Yahoo keeps only the latest twelve-month figure: firms that have
reported a September 2026 quarter already show twelve months to September, and
their twelve months to June must then be rebuilt from the quarters. That is why
this step should run early and why the quarterly statements are kept.

Each firm's reply is saved unchanged, one JSON file per firm, with the download
time, and is not requested again on a rerun.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx     (sheet Firms, column symbol)
Produces: Output/2. Download financials TTM/2.1. Financials/<symbol>.json   (one raw reply per firm)
          Output/2. Download financials TTM/2.1. Financials.xlsx
          (sheets: Firms - what each reply contains: periods, dates, key items;
           Summary)
================================================================================
"""

import json
import os
import time
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
REPLIES_DIR = r"Output/2. Download financials TTM/2.1. Financials"
OUTPUT_PATH = r"Output/2. Download financials TTM/2.1. Financials.xlsx"

PAUSE_SECONDS = 0.8         # between firms, to stay under Yahoo's rate limit
RETRIES = 5                 # attempts per firm on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

WINDOW_FROM = "2026-04-01"  # inventory only: twelve months ending in this window count as
WINDOW_TO = "2026-06-30"    # "twelve months to mid-2026" (the window is decided in stage 3)

# Items reported in the inventory (yfinance names; spaces are ignored when matching)
REVENUE = ["TotalRevenue", "OperatingRevenue"]
NET_INCOME = ["NetIncomeCommonStockholders", "NetIncome"]
TOTAL_ASSETS = ["TotalAssets"]
SHARES = ["OrdinarySharesNumber", "ShareIssued"]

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


def reply_path(symbol):
    return os.path.join(REPLIES_DIR, file_name(symbol) + ".json")


def frame(f):
    """Statement table (items x period ends) -> {period end: {item: value}}."""
    if f is None or f.empty:
        return {}
    f = f.astype(float)
    return {str(pd.Timestamp(c).date()): {k: (None if pd.isna(v) else float(v)) for k, v in f[c].items()}
            for c in f.columns}


# ---- download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
todo = [s for s in symbols if not os.path.exists(reply_path(s))]
print(f"Already saved: {len(symbols) - len(todo):,}; to download: {len(todo):,}")
t0, failed = time.time(), []
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            t = yf.Ticker(s)
            d = {"symbol": s, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                 "trailing_income": frame(t.get_income_stmt(freq="trailing")),
                 "quarterly_income": frame(t.quarterly_income_stmt),
                 "quarterly_balance": frame(t.quarterly_balance_sheet)}
            tmp = reply_path(s) + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(d, fh)
            os.replace(tmp, reply_path(s))
            break
        except Exception as e:
            print(f"  {s}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    else:
        failed.append(s)
    time.sleep(PAUSE_SECONDS)
    if k % 250 == 0:
        print(f"  downloaded {k:,}/{len(todo):,}  ({(time.time() - t0) / 60:.0f} min)", flush=True)
if todo:
    print(f"Downloaded {len(todo) - len(failed):,}; failed after retries: {len(failed)} (rerun to try again)")


# ---- inventory: what each reply contains ----
def pick(values, names):
    v = {k.replace(" ", ""): x for k, x in values.items()}
    for n in names:
        if v.get(n) is not None:
            return v[n]
    return None


def dates_with(statement, names):
    return sorted(e for e, v in statement.items() if pick(v, names) is not None)


rows = []
for s in symbols:
    if not os.path.exists(reply_path(s)):
        rows.append({"symbol": s, "downloaded": False})
        continue
    with open(reply_path(s), encoding="utf-8") as fh:
        d = json.load(fh)
    tr, qi, qb = d["trailing_income"], d["quarterly_income"], d["quarterly_balance"]
    tr_dates = dates_with(tr, REVENUE)
    q_dates = dates_with(qi, REVENUE)
    b_dates = dates_with(qb, TOTAL_ASSETS)
    tr_end = tr_dates[-1] if tr_dates else None
    q_in_window = [e for e in q_dates if WINDOW_FROM <= e <= WINDOW_TO]
    four_q = False
    if q_in_window:
        upto = [e for e in q_dates if e <= q_in_window[-1]][-4:]
        four_q = len(upto) == 4 and (pd.Timestamp(upto[-1]) - pd.Timestamp(upto[0])).days <= 300
    rows.append({
        "symbol": s, "downloaded": True, "downloaded_utc": d.get("downloaded_utc"),
        "trailing_end": tr_end,
        "trailing_has_net_income": bool(tr_end and pick(tr[tr_end], NET_INCOME) is not None),
        "quarters_with_revenue": len(q_dates),
        "quarter_ends": ", ".join(q_dates),
        "balance_sheet_dates": ", ".join(b_dates),
        "latest_balance_sheet": b_dates[-1] if b_dates else None,
        "latest_balance_has_shares": bool(b_dates and pick(qb[b_dates[-1]], SHARES) is not None),
        "twelve_months_to_mid_2026": ("Yahoo trailing" if tr_end and WINDOW_FROM <= tr_end <= WINDOW_TO
                                      else "from four quarters" if four_q else "no")})
inv = pd.DataFrame(rows)

summary = pd.concat([
    pd.DataFrame({"item": ["firms", "downloaded"], "count": [len(inv), int(inv.downloaded.sum())]}),
    inv.trailing_end.fillna("none").str[:7].value_counts().sort_index()
       .rename_axis("item").reset_index(name="count").assign(item=lambda x: "trailing twelve months end " + x.item),
    inv.twelve_months_to_mid_2026.value_counts().rename_axis("item").reset_index(name="count")
       .assign(item=lambda x: "twelve months to Apr-Jun 2026: " + x.item.astype(str))])
print("\n" + summary.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    inv.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

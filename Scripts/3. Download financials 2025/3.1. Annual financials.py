"""
================================================================================
STEP 3.1: ANNUAL FINANCIALS
================================================================================

Downloads the annual financial statements of every firm in the ticker list,
through yfinance, two requests per firm:

  annual income     every income item for each fiscal year (the last four or
                    five years), dated with the fiscal year end
  annual balance    the balance sheet at each fiscal year end, including the
                    number of shares

These are the statements for the fiscal-year 2025 approach (the study's
original design: 2025 annual financials, priced at the start of 2026). Which
fiscal year counts as 2025 is decided in a later step from what these replies
contain.

Each firm's reply is saved unchanged, one JSON file per firm, with the download
time and its source, and is not requested again on a rerun.

Reuse of Anna's download. Anna downloaded the same two statements, with the same
yfinance calls, on 12 October 2026 (her script 15_pull_annual.py), kept in her
archive Output/cache_08-31-2026.tar.gz (folder cache_annual). Before
downloading, every firm not yet saved here is looked up in that archive by its
Yahoo symbol; if it is there with an income statement, it is saved here in the
same form as a fresh download, marked "source: Anna's archive" with her download
time. Only the rest is downloaded.
The archive was used once, on 27 October 2026 (9,473 firms taken from it, 408
downloaded), and then deleted: everything usable from it is in the replies
folder below. Without the archive the script simply downloads every firm not
yet saved.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx     (sheet Firms, column symbol)
          Output/cache_08-31-2026.tar.gz          (Anna's archive, folder cache_annual; deleted after use)
Produces: Output/3. Download financials 2025/3.1. Annual financials/<symbol>.json   (one reply per firm)
          Output/3. Download financials 2025/3.1. Annual financials.xlsx
          (sheets: Firms - what each reply contains: fiscal years, key items;
           Summary)
================================================================================
"""

import json
import os
import tarfile
import time
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
ANNA_ARCHIVE_PATH = r"Output/cache_08-31-2026.tar.gz"
ANNA_ARCHIVE_FOLDER = "cache_annual/"      # folder inside the archive with the annual statements
REPLIES_DIR = r"Output/3. Download financials 2025/3.1. Annual financials"
OUTPUT_PATH = r"Output/3. Download financials 2025/3.1. Annual financials.xlsx"

PAUSE_SECONDS = 0.8         # between firms, to stay under Yahoo's rate limit
RETRIES = 5                 # attempts per firm on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

YEAR = "2025"               # inventory only: fiscal years ending in this calendar year are counted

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


def save(symbol, d):
    tmp = reply_path(symbol) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(d, fh)
    os.replace(tmp, reply_path(symbol))


def frame(f):
    """Statement table (items x period ends) -> {period end: {item: value}}."""
    if f is None or f.empty:
        return {}
    f = f.astype(float)
    return {str(pd.Timestamp(c).date()): {k: (None if pd.isna(v) else float(v)) for k, v in f[c].items()}
            for c in f.columns}


# ---- reuse Anna's download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
todo = [s for s in symbols if not os.path.exists(reply_path(s))]
print(f"Already saved: {len(symbols) - len(todo):,}; not yet saved: {len(todo):,}")
if todo and os.path.exists(ANNA_ARCHIVE_PATH):
    wanted = {ANNA_ARCHIVE_FOLDER + str(s).replace("/", "_") + ".json": s for s in todo}
    reused = 0
    with tarfile.open(ANNA_ARCHIVE_PATH) as tf:
        for m in tf.getmembers():
            s = wanted.get(m.name)
            if s is None or not m.isfile():
                continue
            a = json.load(tf.extractfile(m))
            if "_error" in a or not a.get("income"):
                continue        # failed or empty in Anna's download: downloaded again below
            save(s, {"symbol": s, "downloaded_utc": a.get("fetched_utc"),
                     "source": f"Anna's archive ({ANNA_ARCHIVE_PATH}, {m.name})",
                     "annual_income": a["income"], "annual_balance": a.get("balance", {})})
            reused += 1
    todo = [s for s in todo if not os.path.exists(reply_path(s))]
    print(f"Taken from Anna's archive: {reused:,}; to download: {len(todo):,}")
elif todo:
    print(f"Anna's archive not found ({ANNA_ARCHIVE_PATH}); to download: {len(todo):,}")

# ---- download ----
t0, failed = time.time(), []
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            t = yf.Ticker(s)
            save(s, {"symbol": s, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "source": "yfinance",
                     "annual_income": frame(t.income_stmt), "annual_balance": frame(t.balance_sheet)})
            break
        except Exception as e:
            print(f"  {s}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    else:
        failed.append(s)
    time.sleep(PAUSE_SECONDS)
    if k % 100 == 0:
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
    inc, bal = d["annual_income"], d["annual_balance"]
    years = dates_with(inc, REVENUE)
    in_year = [e for e in years if e[:4] == YEAR]
    end = in_year[-1] if in_year else None
    rows.append({
        "symbol": s, "downloaded": True, "source": "Anna's archive" if d["source"].startswith("Anna") else d["source"],
        "downloaded_utc": d.get("downloaded_utc"),
        "fiscal_years_with_revenue": ", ".join(years),
        "latest_fiscal_year_end": years[-1] if years else None,
        f"fiscal_year_end_in_{YEAR}": end,
        f"net_income_{YEAR}": bool(end and pick(inc[end], NET_INCOME) is not None),
        f"balance_sheet_{YEAR}": bool(end and end in bal and pick(bal[end], TOTAL_ASSETS) is not None),
        f"shares_{YEAR}": bool(end and end in bal and pick(bal[end], SHARES) is not None)})
inv = pd.DataFrame(rows)

end_col = f"fiscal_year_end_in_{YEAR}"
summary = pd.concat([
    pd.DataFrame({"item": ["firms", "downloaded", "from Anna's archive", "downloaded by this step",
                           f"with a fiscal year ending in {YEAR}", f"  ... with net income",
                           f"  ... with a balance sheet on that date", f"  ... with shares on that date"],
                  "count": [len(inv), int(inv.downloaded.sum()), int((inv.source == "Anna's archive").sum()),
                            int((inv.source == "yfinance").sum()), int(inv[end_col].notna().sum()),
                            int(inv[f"net_income_{YEAR}"].sum()), int(inv[f"balance_sheet_{YEAR}"].sum()),
                            int(inv[f"shares_{YEAR}"].sum())]}),
    inv[end_col].fillna("none").str[:7].value_counts().sort_index()
       .rename_axis("item").reset_index(name="count").assign(item=lambda x: f"fiscal year {YEAR} ends " + x.item)])
print("\n" + summary.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    inv.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

"""
================================================================================
STEP 1.4: METADATA
================================================================================

Downloads Yahoo Finance metadata for every candidate listing: every equity
listing the ISIN search returned (1.2), and every ticker found for the missing
holdings (1.3).

Metadata is Yahoo's summary of one listing (yfinance Ticker.info), about 135
fields: company name, country, sector, industry, exchange, price currency,
financials currency, price, trading volume, market cap, shares outstanding,
analyst targets, dates of the latest financials. It is what step 1.5 uses to
choose one listing per holding, and it carries the currencies stages 2 and 3 need.

All listings are downloaded in one run so that their trading volumes describe
the same weeks and can be compared.

Each reply is saved unchanged, one JSON file per symbol, and is not requested
again on a rerun. Replies already downloaded by step 1.3 in this pipeline are
copied rather than requested again.

Reads:    Output/1. Tickers/1.2. ISIN search.xlsx    (sheet Listings)
          Output/1. Tickers/1.3. Missing.xlsx        (sheet Holdings)
          Output/1. Tickers/1.3. Missing/metadata/   (replies already downloaded)
Produces: Output/1. Tickers/1.4. Metadata/<symbol>.json   (one raw reply per symbol)
          Output/1. Tickers/1.4. Metadata.xlsx
          (sheets: Listings - one row per holding and listing, with the main fields;
           Summary)
================================================================================
"""

import json
import os
import shutil
import time
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
SEARCH_PATH = r"Output/1. Tickers/1.2. ISIN search.xlsx"
MISSING_PATH = r"Output/1. Tickers/1.3. Missing.xlsx"
MISSING_METADATA_DIR = r"Output/1. Tickers/1.3. Missing/metadata"
REPLIES_DIR = r"Output/1. Tickers/1.4. Metadata"
OUTPUT_PATH = r"Output/1. Tickers/1.4. Metadata.xlsx"

PAUSE_SECONDS = 0.6         # between requests, to stay under Yahoo's rate limit
RETRIES = 5                 # attempts per symbol on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

# Fields copied into the table; the full reply stays in the JSON file
FIELDS = ["quoteType", "longName", "shortName", "exchange", "fullExchangeName", "market",
          "country", "sector", "industry", "currency", "financialCurrency",
          "regularMarketPrice", "regularMarketTime", "marketCap", "sharesOutstanding",
          "impliedSharesOutstanding", "averageVolume", "averageDailyVolume10Day",
          "numberOfAnalystOpinions", "targetHighPrice", "targetLowPrice", "targetMeanPrice",
          "mostRecentQuarter", "lastFiscalYearEnd"]
EPOCH_FIELDS = ["regularMarketTime", "mostRecentQuarter", "lastFiscalYearEnd"]   # seconds -> dates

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

# ---- candidate listings: one row per holding and symbol ----
listings = pd.read_excel(SEARCH_PATH, sheet_name="Listings")[["isin", "vanguard_name", "symbol"]]
listings["source"] = "1.2 ISIN search"
missing = pd.read_excel(MISSING_PATH, sheet_name="Holdings")
found = missing[missing.result == "found"][["isin", "vanguard_name", "symbol"]].assign(source="1.3 missing")
cands = pd.concat([listings, found], ignore_index=True)
symbols = list(dict.fromkeys(cands.symbol))
print(f"Candidate listings: {len(cands):,} for {cands['isin'].nunique():,} holdings; unique symbols: {len(symbols):,}")


def reply_path(symbol):
    return os.path.join(REPLIES_DIR, file_name(symbol) + ".json")


# ---- download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
copied = 0
for s in symbols:
    old = os.path.join(MISSING_METADATA_DIR, file_name(s) + ".json")
    if not os.path.exists(reply_path(s)) and os.path.exists(old):
        shutil.copy2(old, reply_path(s))
        copied += 1
todo = [s for s in symbols if not os.path.exists(reply_path(s))]
print(f"Copied from 1.3: {copied}; already saved: {len(symbols) - len(todo) - copied:,}; to download: {len(todo):,}")

t0, failed = time.time(), []
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            info = yf.Ticker(s).info or {}
            tmp = reply_path(s) + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"symbol_requested": s, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(),
                           "info": info}, fh, default=str)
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

# ---- table ----
rows = []
for c in cands.itertuples():
    row = {"isin": c.isin, "vanguard_name": c.vanguard_name, "symbol": c.symbol, "source": c.source}
    if os.path.exists(reply_path(c.symbol)):
        with open(reply_path(c.symbol), encoding="utf-8") as fh:
            d = json.load(fh)
        info = d.get("info", d)          # replies copied from 1.3 are the bare info dictionary
        row["downloaded_utc"] = d.get("downloaded_utc")
        row.update({f: info.get(f) for f in FIELDS})
        row["has_metadata"] = info.get("quoteType") is not None
    else:
        row["has_metadata"] = False
    rows.append(row)
tab = pd.DataFrame(rows)
for f in EPOCH_FIELDS:
    tab[f] = pd.to_datetime(pd.to_numeric(tab[f], errors="coerce"), unit="s").dt.date

summary = pd.DataFrame({
    "item": ["candidate listings", "holdings", "unique symbols", "listings with metadata",
             "listings that are equity", "listings with zero 3-month average volume"],
    "count": [len(tab), tab["isin"].nunique(), tab.symbol.nunique(), int(tab.has_metadata.sum()),
              int((tab.quoteType == "EQUITY").sum()), int((pd.to_numeric(tab.averageVolume, errors="coerce") == 0).sum())]})
print("\n" + summary.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    tab.to_excel(xl, sheet_name="Listings", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

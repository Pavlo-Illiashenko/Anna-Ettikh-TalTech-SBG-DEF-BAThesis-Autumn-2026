"""
================================================================================
STEP 1.2: ISIN SEARCH
================================================================================

Searches Yahoo Finance once per ISIN and lists every listing Yahoo returns.

The search is the same as the search box on the Yahoo Finance website, called
through the yfinance library. It returns a short list of matching securities,
each with a Yahoo symbol, exchange, security type and name. It returns no
financial data. Most ISINs give one listing; some give several (the same share
on more than one exchange); some give none.

Each reply is saved unchanged, one JSON file per ISIN. An ISIN that already has
a file is not searched again, so the script can be stopped and restarted, and a
rerun only searches what is missing. The replies for 9,971 ISINs were collected
on 26-27 October 2026.

Nothing is chosen here. Choosing one listing per holding comes later, once the
missing ones have been dealt with (1.3) and metadata is available.

Certificates: the yfinance download library cannot read its own certificate
file when the project path contains a non-ASCII character ("Tehnikaülikool").
A copy of the same file sits in Input/0. Certificates and is pointed to by a
path relative to the project folder, which avoids the problem.

Reads:    Output/1. Tickers/1.1. Holdings.xlsx
Produces: Output/1. Tickers/1.2. ISIN search/<ISIN>.json   (one raw reply per ISIN)
          Output/1. Tickers/1.2. ISIN search.xlsx
          (sheets: Holdings - one row per holding; Listings - one row per equity
           listing; Summary)
================================================================================
"""

import json
import os
import time
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
HOLDINGS_PATH = r"Output/1. Tickers/1.1. Holdings.xlsx"
REPLIES_DIR = r"Output/1. Tickers/1.2. ISIN search"
OUTPUT_PATH = r"Output/1. Tickers/1.2. ISIN search.xlsx"

MAX_RESULTS = 10            # listings asked for per ISIN; replies rarely have more than 3
PAUSE_SECONDS = 0.6         # between searches, to stay under Yahoo's rate limit
RETRIES = 4                 # attempts per ISIN before giving up (it is then searched on the next run)
RETRY_WAIT_SECONDS = 30     # wait after a failed attempt, multiplied by the attempt number

# ===========================================================================

os.environ["CURL_CA_BUNDLE"] = CERTIFICATE_PATH
import yfinance as yf      # imported after the certificate path is set

holdings = pd.read_excel(HOLDINGS_PATH, sheet_name="Holdings")
print(f"Holdings: {len(holdings):,} ({HOLDINGS_PATH})")


def reply_path(isin):
    return os.path.join(REPLIES_DIR, f"{isin}.json")


# ---- search the ISINs that have no saved reply ----
os.makedirs(REPLIES_DIR, exist_ok=True)
todo = [i for i in holdings["isin"] if not os.path.exists(reply_path(i))]
print(f"Saved replies: {len(holdings) - len(todo):,}   to search now: {len(todo):,}")
failed = []
for k, isin in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            quotes = yf.Search(isin, max_results=MAX_RESULTS, news_count=0).quotes or []
            tmp = reply_path(isin) + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"quotes": quotes, "searched_utc": pd.Timestamp.now("UTC").isoformat()}, fh)
            os.replace(tmp, reply_path(isin))
            break
        except Exception as e:
            print(f"  {isin}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:80]})")
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    else:
        failed.append(isin)
    time.sleep(PAUSE_SECONDS)
    if k % 250 == 0:
        print(f"  searched {k:,}/{len(todo):,}")
if todo:
    print(f"Searched {len(todo) - len(failed):,}; failed after retries: {len(failed)} (rerun to try again)")

# ---- tabulate the replies ----
holding_rows, listing_rows = [], []
for h in holdings.itertuples():
    if not os.path.exists(reply_path(h.isin)):
        holding_rows.append({"isin": h.isin, "status": "not searched"})
        continue
    with open(reply_path(h.isin), encoding="utf-8") as fh:
        quotes = json.load(fh).get("quotes", [])
    equity = [q for q in quotes if q.get("quoteType") == "EQUITY" and q.get("symbol")]
    for pos, q in enumerate(equity, 1):
        listing_rows.append({
            "isin": h.isin, "vanguard_name": h.name, "vanguard_ticker": h.vanguard_ticker,
            "isin_country": h.isin_country, "listing_no": pos, "symbol": q.get("symbol"),
            "exchange": q.get("exchange"), "exchange_name": q.get("exchDisp"),
            "yahoo_name": q.get("longname") or q.get("shortname"),
            "sector": q.get("sector"), "industry": q.get("industry")})
    holding_rows.append({
        "isin": h.isin, "vanguard_name": h.name, "vanguard_ticker": h.vanguard_ticker,
        "isin_country": h.isin_country, "results": len(quotes), "equity_listings": len(equity),
        "symbols": " | ".join(q["symbol"] for q in equity),
        "status": "none" if not equity else ("one listing" if len(equity) == 1 else "several listings")})

hold = pd.DataFrame(holding_rows)
lists = pd.DataFrame(listing_rows)
summary = hold.status.value_counts().rename_axis("status").reset_index(name="holdings")

print("\nResult per holding:")
print(summary.to_string(index=False))
print(f"\nEquity listings in total: {len(lists):,}")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    hold.to_excel(xl, sheet_name="Holdings", index=False)
    lists.to_excel(xl, sheet_name="Listings", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

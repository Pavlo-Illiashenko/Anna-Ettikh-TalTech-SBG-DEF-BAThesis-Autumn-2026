"""
================================================================================
STEP 1.3: MISSING
================================================================================

For holdings where the ISIN search (1.2) found no equity listing, tries every
reasonable way to find a Yahoo ticker, and records what worked and what did not.

Guesses, each producing candidate Yahoo symbols:
  thai foreign board   Vanguard writes Thai foreign-board shares as XXX/F; Yahoo
                       lists the company as XXX.BK.
  home suffix          Vanguard ticker + each Yahoo exchange suffix for the ISIN
                       country (Input table). Trailing / and * dropped, spaces and
                       slashes turned into hyphens (BP/ -> BP.L, WALMEX* -> WALMEX.MX).
  share class          Nordic class letters: ATCOB -> ATCO-B.ST.
  reit units           Canadian REIT units: DIR-U -> DIR-UN.TO.
  numeric code         Hong Kong numbers padded to four digits (700 -> 0700.HK).
                       Offshore (Cayman, Bermuda...) numeric tickers: Hong Kong and
                       Taiwan (Taiwanese firms with Cayman ISINs trade in Taipei).
  offshore ticker      Offshore non-numeric tickers: US, London, Hong Kong.
  us listing           Vanguard ticker with no suffix (US exchanges).
  name search          Yahoo search by the Vanguard company name, used only when no
                       ticker guess worked. Secondary venues are skipped.

Every candidate symbol is checked against Yahoo's metadata for that symbol. It
counts as found when Yahoo knows it as an equity and has a market cap or revenue.
Metadata replies are saved unchanged, one JSON per symbol, and not requested again
on a rerun.

Name check. Unlike the ISIN search, a ticker guess can land on a different
company that happens to use the same code. So every found candidate is compared
with the Vanguard name, ignoring legal forms (PCL, Limited, AG...) and the labels
Vanguard adds to Thai foreign-board lines (FOREIGN, FORGN). The first found candidate with a matching name is taken,
in the order of the guesses above. A found candidate whose name does not match
is reported for a look, not taken.

Reads:    Output/1. Tickers/1.1. Holdings.xlsx
          Output/1. Tickers/1.2. ISIN search.xlsx
          Input/1. Tickers/Exchange suffixes.xlsx
Produces: Output/1. Tickers/1.3. Missing/metadata/<symbol>.json      (raw replies)
          Output/1. Tickers/1.3. Missing/name search/<ISIN>.json    (raw replies)
          Output/1. Tickers/1.3. Missing.xlsx
          (sheets: Holdings - one row per missing holding; Candidates - every
           symbol tried; Summary)
================================================================================
"""

import json
import os
import re
import time
from difflib import SequenceMatcher
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
HOLDINGS_PATH = r"Output/1. Tickers/1.1. Holdings.xlsx"
SEARCH_PATH = r"Output/1. Tickers/1.2. ISIN search.xlsx"
SUFFIXES_PATH = r"Input/1. Tickers/Exchange suffixes.xlsx"
METADATA_DIR = r"Output/1. Tickers/1.3. Missing/metadata"
NAME_SEARCH_DIR = r"Output/1. Tickers/1.3. Missing/name search"
OUTPUT_PATH = r"Output/1. Tickers/1.3. Missing.xlsx"

NAME_MATCH = 0.6            # name similarity (0-1) at or above which a found symbol counts as the same company
NAME_SEARCH_LISTINGS = 3    # listings from a name search that are checked
PAUSE_SECONDS = 0.6         # between Yahoo requests
RETRIES = 4                 # attempts per request on a network or rate-limit error
RETRY_WAIT_SECONDS = 30     # wait after a failed attempt, multiplied by the attempt number

# Words ignored when comparing names: legal forms, and the share-line labels Vanguard adds
# to Thai foreign-board names ("BANPU PUBLIC CO LTD-FOREIGN", "BTS GROUP HOLDINGS PCL-FORGN")
LEGAL_WORDS = r"\b(ltd|limited|inc|incorporated|corp|corporation|co|company|plc|sa|ag|nv|se|ab|asa|oyj|spa|bhd|berhad|pcl|public|tbk|pt|kk|holdings?|group|the|de|cv|sab|aktiengesellschaft)\b"
SHARE_LINE_WORDS = r"\b(foreign|forgn|for|new|f)\b"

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

holdings = pd.read_excel(HOLDINGS_PATH, sheet_name="Holdings")
search = pd.read_excel(SEARCH_PATH, sheet_name="Holdings")
missing = holdings[holdings["isin"].isin(search.loc[search.status == "none", "isin"])].reset_index(drop=True)
print(f"Holdings with no listing from the ISIN search: {len(missing)}")

suffix_table = pd.read_excel(SUFFIXES_PATH, sheet_name="Suffixes").sort_values(["isin_country", "order"])
SUFFIXES = {c: [("" if pd.isna(s) else s) for s in g.suffix] for c, g in suffix_table.groupby("isin_country")}
OFFSHORE = set(pd.read_excel(SUFFIXES_PATH, sheet_name="Offshore").isin_country)
SECONDARY = set(pd.read_excel(SUFFIXES_PATH, sheet_name="Secondary venues").exchange_name)
print(f"Suffix table: {len(SUFFIXES)} countries; offshore: {len(OFFSHORE)}; secondary venues: {len(SECONDARY)}")

os.makedirs(METADATA_DIR, exist_ok=True)
os.makedirs(NAME_SEARCH_DIR, exist_ok=True)


def norm(name):
    text = re.sub(r"[^a-z0-9 ]", " ", str(name).lower().replace("&", " and "))
    text = re.sub(LEGAL_WORDS, " ", text)
    return " ".join(re.sub(SHARE_LINE_WORDS, " ", text).split())


def similarity(a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return 0.0
    return round(SequenceMatcher(None, norm(a), norm(b)).ratio(), 3)


def with_retries(call, label):
    for attempt in range(1, RETRIES + 1):
        try:
            return call()
        except Exception as e:
            print(f"  {label}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:80]})")
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    return None


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)


def metadata(symbol):
    """Yahoo metadata for a symbol: saved reply if there is one, otherwise requested and saved."""
    path = os.path.join(METADATA_DIR, file_name(symbol) + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    info = with_retries(lambda: yf.Ticker(symbol).info or {}, symbol)
    time.sleep(PAUSE_SECONDS)
    if info is None:
        return None                     # network failure: not saved, tried again on the next run
    info = {k: v for k, v in info.items() if isinstance(v, (str, int, float, bool, type(None)))}
    save_json(path, info)
    return info


def is_found(info):
    return bool(info) and info.get("quoteType") == "EQUITY" and \
        (info.get("marketCap") is not None or info.get("totalRevenue") is not None)


def ticker_guesses(ticker, iso):
    """(guess, symbol) pairs from the Vanguard ticker, in the order they are tried."""
    if not isinstance(ticker, str) or not ticker.strip():
        return []
    t = ticker.strip().upper()
    out = []
    if t.endswith("/F"):
        out.append(("thai foreign board", t[:-2] + ".BK"))
        t = t[:-2]
    t = t.rstrip("/*")
    t = t.replace(" ", "-").replace("/", "-")
    if not t:
        return out
    if iso in OFFSHORE:
        if t.isdigit():
            out += [("numeric code", t.zfill(4) + ".HK"), ("numeric code", t + ".TW"), ("numeric code", t + ".TWO")]
        else:
            out += [("offshore ticker", t), ("offshore ticker", t + ".L"), ("offshore ticker", t + ".HK")]
        return out
    if t.isdigit() and iso in ("HK", "CN") and len(t) <= 5:
        out.append(("numeric code", t.zfill(4) + ".HK"))
    for suf in SUFFIXES.get(iso, []):
        out.append(("home suffix", t + suf))
        if iso in ("SE", "DK", "FI", "NO") and len(t) >= 4 and t[-1] in "ABCD" and "-" not in t:
            out.append(("share class", t[:-1] + "-" + t[-1] + suf))
        if iso == "CA" and t.endswith("-U"):
            out.append(("reit units", t + "N" + suf))
    out.append(("us listing", t))
    seen, unique = set(), []
    for g, s in out:
        if s not in seen:
            seen.add(s)
            unique.append((g, s))
    return unique


def name_search(isin, name):
    path = os.path.join(NAME_SEARCH_DIR, f"{isin}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh).get("quotes", [])
    quotes = with_retries(lambda: yf.Search(str(name), max_results=10, news_count=0).quotes or [], f"name search {isin}")
    time.sleep(PAUSE_SECONDS)
    if quotes is None:
        return []
    save_json(path, {"query": name, "quotes": quotes})
    return quotes


candidate_rows, holding_rows = [], []
for k, h in enumerate(missing.itertuples(), 1):
    tried = []
    for guess, sym in ticker_guesses(h.vanguard_ticker, h.isin_country):
        info = metadata(sym)
        tried.append((guess, sym, info))
    if not any(is_found(i) and similarity(h.name, i.get("longName") or i.get("shortName")) >= NAME_MATCH
               for _, _, i in tried):
        listings = [q for q in name_search(h.isin, h.name)
                    if q.get("quoteType") == "EQUITY" and q.get("symbol") and q.get("exchDisp") not in SECONDARY]
        for q in listings[:NAME_SEARCH_LISTINGS]:
            if q["symbol"] not in {s for _, s, _ in tried}:
                tried.append(("name search", q["symbol"], metadata(q["symbol"])))

    chosen, unclear = None, []
    for guess, sym, info in tried:
        found = is_found(info)
        yname = (info or {}).get("longName") or (info or {}).get("shortName")
        sim = similarity(h.name, yname) if found else None
        candidate_rows.append({"isin": h.isin, "vanguard_name": h.name, "vanguard_ticker": h.vanguard_ticker,
                               "isin_country": h.isin_country, "guess": guess, "symbol": sym, "found": found,
                               "yahoo_name": yname if found else None, "name_similarity": sim,
                               "exchange": (info or {}).get("fullExchangeName") if found else None,
                               "yahoo_country": (info or {}).get("country") if found else None})
        if found and sim >= NAME_MATCH and chosen is None:
            chosen = (guess, sym, yname, sim, info)
        elif found and sim < NAME_MATCH:
            unclear.append(f"{sym} ({yname})")

    if chosen:
        result = "found"
    elif unclear:
        result = "found, name differs - check"
    else:
        result = "not found"
    holding_rows.append({
        "isin": h.isin, "vanguard_name": h.name, "vanguard_ticker": h.vanguard_ticker,
        "isin_country": h.isin_country, "weight_pct": h.weight_pct, "result": result,
        "symbol": chosen[1] if chosen else None, "guess": chosen[0] if chosen else None,
        "yahoo_name": chosen[2] if chosen else None, "name_similarity": chosen[3] if chosen else None,
        "exchange": chosen[4].get("fullExchangeName") if chosen else None,
        "found_but_name_differs": " | ".join(unclear) or None,
        "symbols_tried": len(tried)})
    if k % 25 == 0:
        print(f"  {k}/{len(missing)} holdings done")

hold = pd.DataFrame(holding_rows)
cand = pd.DataFrame(candidate_rows)

by_result = hold.result.value_counts().rename_axis("result").reset_index(name="holdings")
by_guess = hold[hold.result == "found"].guess.value_counts().rename_axis("guess that worked").reset_index(name="holdings")
by_country = pd.crosstab(hold.isin_country, hold.result)
by_country = by_country.loc[by_country.sum(axis=1).sort_values(ascending=False).index]

print("\nResult:")
print(by_result.to_string(index=False))
print("\nGuess that worked:")
print(by_guess.to_string(index=False))
print("\nBy ISIN country (largest first):")
print(by_country.head(15).to_string())
print(f"\nSymbols checked: {len(cand):,}")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    hold.to_excel(xl, sheet_name="Holdings", index=False)
    cand.to_excel(xl, sheet_name="Candidates", index=False)
    by_result.to_excel(xl, sheet_name="Summary", index=False)
    by_guess.to_excel(xl, sheet_name="Summary", index=False, startrow=len(by_result) + 3)
    by_country.to_excel(xl, sheet_name="By country")
print("Wrote:", OUTPUT_PATH)

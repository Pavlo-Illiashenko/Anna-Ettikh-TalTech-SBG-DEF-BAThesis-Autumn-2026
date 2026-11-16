"""
================================================================================
STEP 1.5: CHOOSE LISTING
================================================================================

Chooses one Yahoo listing per holding: the company's main listing, which is the
one whose price is used later.

Rule: among the holding's listings that Yahoo knows as equities, skip secondary
venues (German regional exchanges, US over-the-counter and similar - Input table)
when there is any other listing, and take the listing with the most trading:
3-month average daily volume x price, converted to US dollars. Most holdings have
a single listing, which is simply kept.

Finding the home listing. The ISIN search sometimes returns only a listing away
from the company's main market: a Frankfurt or Stuttgart quote of a Thai or
Swedish company (secondary venue only), or a Vienna or Cboe Europe quote of a
French company (no listing with a home suffix of the ISIN country - Input table,
sheet Suffixes; offshore ISIN countries such as KY or BM have no home and are
skipped). In both cases three kinds of guesses are tried: the ticker guesses of
step 1.3; the root of the found symbol with each home suffix (AI.VI -> AI.PA);
and, only if those find nothing, a Yahoo name search with Yahoo's own name for
the company, then with the Vanguard name. A guessed listing is accepted only if (1) it is an equity with a
price and not a secondary venue, (2) Yahoo's name for it matches the Vanguard
name, and (3) its price in US dollars is within PRICE_MATCH of the price of the
listing the ISIN search found - the same share costs about the same everywhere,
so a guess that hits a different company with a similar name (Canal+ ->
Canaan, Plus500 -> ePlus) fails here. When the found listing has no trading at
all its price is stale: the price check is then skipped, and so is the name
search, whose results are too loose without it.
Secondary venue only: an accepted guess replaces the secondary listing; if none
is accepted, the secondary listing is kept and flagged.
No home-market listing: accepted guesses join the search's own listings and the
most traded one is taken, so a foreign listing that really is the main market
(a Dutch-registered company traded in Milan) keeps its place.

Set by hand. Holdings listed in the Input table Listing overrides get the
symbol given there, with the reason recorded in that table. This is for the few
cases the rules above cannot solve (L'Oreal's loyalty-share lines, for which
every Yahoo search returns only foreign quotes).

Flags on the chosen listing, for decisions later (nothing is dropped here):
  secondary venue     only a secondary-venue listing exists
  no trading          3-month average volume is zero (often a suspended share)
  last trade old      Yahoo's last trade is more than STALE_DAYS before the download
Check column: chosen price in US dollars / Vanguard's price per share on 31 August
2026. Far from 1 points to a depositary receipt standing for several shares, or a
different share line. Prices moved between August and October, so 0.5-2 is normal.

Downloads (saved raw, not repeated on a rerun): exchange rates to US dollars for
each price currency, metadata for guessed symbols not already in 1.4, and name searches.

Reads:    Output/1. Tickers/1.1. Holdings.xlsx
          Output/1. Tickers/1.4. Metadata.xlsx            (sheet Listings)
          Output/1. Tickers/1.4. Metadata/                (raw replies)
          Input/1. Tickers/Exchange suffixes.xlsx
          Input/1. Tickers/Listing overrides.xlsx
Produces: Output/1. Tickers/1.5. Choose listing/fx/<currency>.json
          Output/1. Tickers/1.5. Choose listing/metadata/<symbol>.json
          Output/1. Tickers/1.5. Choose listing/name search/<name>.json
          Output/1. Tickers/1.5. Choose listing.xlsx
          (sheets: Holdings - one row per holding with the chosen listing;
           Listings - every listing considered, with traded value; Summary)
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
METADATA_PATH = r"Output/1. Tickers/1.4. Metadata.xlsx"
METADATA_DIR = r"Output/1. Tickers/1.4. Metadata"
SUFFIXES_PATH = r"Input/1. Tickers/Exchange suffixes.xlsx"
OVERRIDES_PATH = r"Input/1. Tickers/Listing overrides.xlsx"
FX_DIR = r"Output/1. Tickers/1.5. Choose listing/fx"
GUESS_METADATA_DIR = r"Output/1. Tickers/1.5. Choose listing/metadata"
NAME_SEARCH_DIR = r"Output/1. Tickers/1.5. Choose listing/name search"
OUTPUT_PATH = r"Output/1. Tickers/1.5. Choose listing.xlsx"

STALE_DAYS = 30             # last trade older than this (before the metadata download) is flagged
NAME_MATCH = 0.6            # name similarity needed to accept a guessed listing
PRICE_MATCH = (0.75, 1.33)  # accepted range of guessed price / price of the listing the search found (US dollars)
PAUSE_SECONDS = 0.6         # between Yahoo requests
RETRIES = 4                 # attempts per request on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

# Prices quoted in sub-units: divide by this to get the main currency
SUBUNITS = {"GBp": ("GBP", 100), "GBX": ("GBP", 100), "ZAc": ("ZAR", 100), "ILA": ("ILS", 100), "KWF": ("KWD", 1000)}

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
lst = pd.read_excel(METADATA_PATH, sheet_name="Listings")
SECONDARY = set(pd.read_excel(SUFFIXES_PATH, sheet_name="Secondary exchange codes").exchange_code)
suffix_table = pd.read_excel(SUFFIXES_PATH, sheet_name="Suffixes").sort_values(["isin_country", "order"])
SUFFIXES = {c: [("" if pd.isna(s) else s) for s in g.suffix] for c, g in suffix_table.groupby("isin_country")}
OFFSHORE = set(pd.read_excel(SUFFIXES_PATH, sheet_name="Offshore").isin_country)
OVERRIDES = dict(pd.read_excel(OVERRIDES_PATH, sheet_name="Overrides")[["isin", "symbol"]].values)
print(f"Listing overrides (set by hand): {len(OVERRIDES)}")
print(f"Holdings: {len(holdings):,}; candidate listings: {len(lst):,}; secondary venue codes: {sorted(SECONDARY)}")
os.makedirs(FX_DIR, exist_ok=True)
os.makedirs(GUESS_METADATA_DIR, exist_ok=True)
os.makedirs(NAME_SEARCH_DIR, exist_ok=True)


def with_retries(call, label):
    for attempt in range(1, RETRIES + 1):
        try:
            return call()
        except Exception as e:
            print(f"  {label}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:80]})", flush=True)
            time.sleep(RETRY_WAIT_SECONDS * attempt)
    return None


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, default=str)
    os.replace(tmp, path)


def norm(name):
    text = re.sub(r"[^a-z0-9 ]", " ", str(name).lower().replace("&", " and "))
    text = re.sub(LEGAL_WORDS, " ", text)
    return " ".join(re.sub(SHARE_LINE_WORDS, " ", text).split())


def similarity(a, b):
    if not isinstance(a, str) or not isinstance(b, str):
        return 0.0
    return round(SequenceMatcher(None, norm(a), norm(b)).ratio(), 3)


# ---- exchange rates to US dollars, one per main currency ----
def main_ccy(c):
    return SUBUNITS.get(c, (c, 1))[0] if isinstance(c, str) else None


FX_CACHE = {}


def fx_to_usd(ccy):
    if ccy in FX_CACHE:
        return FX_CACHE[ccy]
    FX_CACHE[ccy] = fx_rate(ccy)
    return FX_CACHE[ccy]


def fx_rate(ccy):
    if ccy is None:
        return None
    if ccy == "USD":
        return 1.0
    path = os.path.join(FX_DIR, f"{ccy}.json")
    if not os.path.exists(path):
        hist = with_retries(lambda: yf.Ticker(f"{ccy}USD=X").history(period="10d"), f"fx {ccy}")
        time.sleep(PAUSE_SECONDS)
        if hist is None:
            return None
        closes = hist["Close"].dropna() if len(hist) else pd.Series(dtype=float)
        save_json(path, {"pair": f"{ccy}USD=X", "dates": [str(d.date()) for d in closes.index],
                         "close": [float(v) for v in closes]})
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return d["close"][-1] if d["close"] else None


# ---- metadata for guessed symbols (1.4 folder first, then own folder, then download) ----
def guess_metadata(symbol):
    fname = file_name(symbol) + ".json"
    for folder in (METADATA_DIR, GUESS_METADATA_DIR):
        p = os.path.join(folder, fname)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            return d.get("info", d)
    info = with_retries(lambda: yf.Ticker(symbol).info or {}, symbol)
    time.sleep(PAUSE_SECONDS)
    if info is None:
        return None
    save_json(os.path.join(GUESS_METADATA_DIR, fname),
              {"symbol_requested": symbol, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "info": info})
    return info


def ticker_guesses(ticker, iso):
    """Same guesses as step 1.3, in the same order."""
    if not isinstance(ticker, str) or not ticker.strip():
        return []
    t = ticker.strip().upper()
    out = []
    if t.endswith("/F"):
        out.append(("thai foreign board", t[:-2] + ".BK"))
        t = t[:-2]
    t = t.rstrip("/*").replace(" ", "-").replace("/", "-")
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
    return list(dict.fromkeys(out))


def describe(symbol, info, source):
    """One listing row with the fields the choice needs."""
    info = info or {}
    price = pd.to_numeric(info.get("regularMarketPrice"), errors="coerce")
    vol = pd.to_numeric(info.get("averageVolume"), errors="coerce")
    ccy = info.get("currency")
    div = SUBUNITS.get(ccy, (ccy, 1))[1] if isinstance(ccy, str) else 1
    rate = fx_to_usd(main_ccy(ccy))
    price_usd = price / div * rate if pd.notna(price) and rate else None
    return {"symbol": symbol, "source": source, "quoteType": info.get("quoteType"),
            "yahoo_name": info.get("longName") or info.get("shortName"),
            "exchange": info.get("exchange"), "exchange_name": info.get("fullExchangeName"),
            "secondary_venue": info.get("exchange") in SECONDARY, "currency": ccy,
            "price": price, "price_usd": price_usd, "avg_volume_3m": vol,
            "traded_value_usd": (vol * price_usd) if price_usd is not None and pd.notna(vol) else None,
            "last_trade": pd.to_datetime(pd.to_numeric(info.get("regularMarketTime"), errors="coerce"), unit="s")}


def suffix(symbol):
    """Exchange suffix of a Yahoo symbol: '.PA' for 'AI.PA', '' for a US symbol such as 'BRK-B'."""
    return "." + symbol.rsplit(".", 1)[1] if "." in symbol else ""


def name_search(query):
    """Yahoo search by company name; raw reply saved, not repeated on a rerun."""
    fname = re.sub(r"[^A-Za-z0-9]+", "_", query).strip("_")[:80] + ".json"
    path = os.path.join(NAME_SEARCH_DIR, fname)
    if not os.path.exists(path):
        quotes = with_retries(lambda: yf.Search(query, max_results=10, news_count=0).quotes, f"search {query}")
        time.sleep(PAUSE_SECONDS)
        if quotes is None:
            return []
        save_json(path, {"query": query, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "quotes": quotes})
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["quotes"]


def home_guesses(h, rows, valid, home):
    """Try to find the home listing; return the guessed listings that pass the checks.

    Guesses, in order: the ticker guesses of step 1.3; the root of each listing
    found by the search with every home suffix (AI.VI -> AI.PA); and, only if
    those give nothing, a Yahoo name search with Yahoo's name for the company
    and then with the Vanguard name, keeping results on a home exchange. A guess is accepted if it is an equity
    with a price, not a secondary venue, its name matches the Vanguard name, and
    its price in US dollars is close to the price of the listing the ISIN search
    found (same share; a ticker guess that hits another company fails here).
    When the found listing does not trade at all its price is stale (PTT's US
    over-the-counter quote): the price check is then skipped, and so is the
    name search, whose results are too loose without it (ARC Resources ->
    Pacific Arc Resources).
    """
    ref = max(valid, key=lambda r: r["traded_value_usd"] or 0)
    ref_trades = (ref["traded_value_usd"] or 0) > 0     # a quote nobody trades has a stale price: no price check
    roots = dict.fromkeys(r["symbol"].rsplit(".", 1)[0] for r in valid)
    root_guesses = [("root of found symbol", root + suf) for root in roots for suf in home]
    tried = []

    def test(guess, sym):
        if sym in {r["symbol"] for r in rows}:
            return
        r = describe(sym, guess_metadata(sym), f"1.5 guess: {guess}")
        r["name_similarity"] = similarity(h["name"], r["yahoo_name"])
        r["price_ratio_to_found"] = (round(r["price_usd"] / ref["price_usd"], 3)
                                     if r["price_usd"] and ref["price_usd"] else None)
        rows.append(r)
        price_ok = (not ref_trades or (r["price_ratio_to_found"] is not None
                                       and PRICE_MATCH[0] <= r["price_ratio_to_found"] <= PRICE_MATCH[1]))
        if usable(r) and not r["secondary_venue"] and r["name_similarity"] >= NAME_MATCH and price_ok:
            tried.append(r)

    for guess, sym in ticker_guesses(h.vanguard_ticker, h.isin_country) + root_guesses:
        test(guess, sym)
    if not tried and home and ref_trades:
        # Yahoo's name first, then the Vanguard name (Yahoo finds nothing for "L'Oréal S.A.")
        for query in dict.fromkeys(q for q in (ref["yahoo_name"], h["name"]) if isinstance(q, str)):
            for q in name_search(query):
                sym = q.get("symbol")
                if sym and q.get("quoteType") == "EQUITY" and suffix(sym) in home:
                    test("name search", sym)
            if tried:
                break
    return tried


def usable(r):
    return r["quoteType"] == "EQUITY" and pd.notna(r["price"])


# ---- load metadata replies of all candidate listings ----
def stored_info(symbol):
    p = os.path.join(METADATA_DIR, file_name(symbol) + ".json")
    if not os.path.exists(p):
        return None, None
    with open(p, encoding="utf-8") as fh:
        d = json.load(fh)
    return d.get("info", d), d.get("downloaded_utc")


hold_by_isin = holdings.set_index("isin")
download_dates = []
listing_rows, holding_rows = [], []
for k, (isin, g) in enumerate(lst.groupby("isin", sort=False), 1):
    h = hold_by_isin.loc[isin]
    rows = []
    for c in g.itertuples():
        info, when = stored_info(c.symbol)
        if when:
            download_dates.append(when)
        rows.append(describe(c.symbol, info, c.source))
    valid = [r for r in rows if usable(r)]
    primary = [r for r in valid if not r["secondary_venue"]]
    how = None
    home = SUFFIXES.get(h.isin_country, []) if h.isin_country not in OFFSHORE else []
    no_home = bool(primary) and bool(home) and not any(suffix(r["symbol"]) in home for r in primary)
    if isin in OVERRIDES:
        # set by hand in the Input table
        sym = OVERRIDES[isin]
        r = next((r for r in rows if r["symbol"] == sym), None)
        if r is None:
            r = describe(sym, guess_metadata(sym), "Input: listing overrides")
            rows.append(r)
        if not usable(r):
            raise ValueError(f"Override {isin} -> {sym}: Yahoo has no equity price for {sym}; fix the Input table.")
        chosen = r
        how = "set by hand (Input: Listing overrides)"
    elif no_home:
        # no listing on a home exchange: guessed home listings compete on traded value
        tried = home_guesses(h, rows, valid, home)
        chosen = max(primary + tried, key=lambda r: r["traded_value_usd"] or 0)
        if any(chosen is r for r in tried):
            how = "home listing guessed (search gave no home-market listing)"
        else:
            how = "only listing" if len(valid) == 1 else f"most traded of {len(valid)}"
    elif primary:
        chosen = max(primary, key=lambda r: r["traded_value_usd"] or 0)
        how = "only listing" if len(valid) == 1 else f"most traded of {len(valid)}"
    elif valid:
        # secondary venue only: guessed listings replace it if any passes the checks
        tried = home_guesses(h, rows, valid, home)
        if tried:
            chosen = max(tried, key=lambda r: r["traded_value_usd"] or 0)
            how = "home listing guessed (search gave secondary venue only)"
        else:
            chosen = max(valid, key=lambda r: r["traded_value_usd"] or 0)
            how = "secondary venue only"
    else:
        chosen = None
        how = "no usable listing"

    for r in rows:
        listing_rows.append({"isin": isin, "vanguard_name": h["name"], **r,
                             "chosen": chosen is not None and r["symbol"] == chosen["symbol"]})
    row = {"isin": isin, "vanguard_name": h["name"], "vanguard_ticker": h.vanguard_ticker,
           "isin_country": h.isin_country, "weight_pct": h.weight_pct, "market_value_usd": h.market_value_usd,
           "how": how, "listings_considered": len(rows)}
    if chosen:
        row.update({k2: chosen[k2] for k2 in ("symbol", "yahoo_name", "exchange", "exchange_name", "currency",
                                              "price", "price_usd", "avg_volume_3m", "traded_value_usd", "last_trade")})
        row["price_ratio_to_vanguard"] = (round(chosen["price_usd"] / h.vanguard_price_usd, 3)
                                          if chosen["price_usd"] and pd.notna(h.vanguard_price_usd) else None)
    holding_rows.append(row)
    if k % 1000 == 0:
        print(f"  {k:,} holdings done", flush=True)

# holdings for which stages 1.2 and 1.3 found no ticker at all
for h in holdings[~holdings["isin"].isin(lst["isin"])].itertuples():
    holding_rows.append({"isin": h.isin, "vanguard_name": h.name, "vanguard_ticker": h.vanguard_ticker,
                         "isin_country": h.isin_country, "weight_pct": h.weight_pct,
                         "market_value_usd": h.market_value_usd, "how": "no ticker found (1.2, 1.3)",
                         "listings_considered": 0})

hold = pd.DataFrame(holding_rows)
lists = pd.DataFrame(listing_rows)
ref = (pd.to_datetime(pd.Series(download_dates), utc=True).max().tz_convert(None)
       if download_dates else pd.Timestamp.now())
hold["flag_secondary_venue"] = hold.how == "secondary venue only"
hold["flag_no_trading"] = hold.symbol.notna() & ~(pd.to_numeric(hold.avg_volume_3m, errors="coerce") > 0)
hold["flag_last_trade_old"] = hold.symbol.notna() & (pd.to_datetime(hold.last_trade) < ref - pd.Timedelta(days=STALE_DAYS))
r = pd.to_numeric(hold.price_ratio_to_vanguard, errors="coerce")
hold["flag_price_far_from_vanguard"] = r.notna() & ((r < 0.5) | (r > 2))

summary = pd.concat([
    hold.how.value_counts().rename_axis("item").reset_index(name="holdings"),
    pd.DataFrame({"item": ["flag: secondary venue", "flag: no trading", f"flag: last trade over {STALE_DAYS} days old",
                           "flag: price far from Vanguard's"],
                  "holdings": [int(hold[c].sum()) for c in ("flag_secondary_venue", "flag_no_trading",
                                                            "flag_last_trade_old", "flag_price_far_from_vanguard")]})])
print("\n" + summary.to_string(index=False))
print(f"(last-trade check measured against the metadata download date {ref.date()})")

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    hold.to_excel(xl, sheet_name="Holdings", index=False)
    lists.to_excel(xl, sheet_name="Listings", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

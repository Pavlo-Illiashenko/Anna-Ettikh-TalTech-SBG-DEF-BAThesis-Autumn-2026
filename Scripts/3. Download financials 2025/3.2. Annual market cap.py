"""
================================================================================
STEP 3.2: ANNUAL MARKET CAP
================================================================================

Downloads Yahoo's market capitalisation at each fiscal year end of every firm in
the ticker list: about four years back, the same years as the annual statements
of step 3.1. With it, valuation ratios can be computed for each past fiscal
year, not only the latest one (a panel rather than a cross-section).

This is the market cap Yahoo records on the date itself (shares outstanding then
x price then), not today's market cap scaled back with the price: the number of
shares changes over time through buybacks, issues and splits, so only a dated
figure is a historical market cap. Example: Toyota, 31 March 2025.

Enterprise value at the same dates comes in the same request and is kept too.

Source: Yahoo's fundamentals time series (the series behind the "Valuation
measures" table of the Statistics page), types annualMarketCap and
annualEnterpriseValue. yfinance has no public call for it; the request goes
through yfinance's own connection (Ticker._data.get_raw_json), which handles
Yahoo's cookie. Each value carries its date (asOfDate) and currency
(currencyCode), which is the price currency, not necessarily the currency of
the statements.

Each firm's reply is saved unchanged, one JSON file per firm, with the download
time, and is not requested again on a rerun.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx      (sheet Firms: symbol, price currency)
          Output/3. Download financials 2025/3.1. Annual financials/<symbol>.json   (fiscal year ends)
Produces: Output/3. Download financials 2025/3.2. Annual market cap/<symbol>.json   (one raw reply per firm)
          Output/3. Download financials 2025/3.2. Annual market cap.xlsx
          (sheets: Firms - dates, currency, and how the dates match the fiscal
           year ends of 3.1; Values - one row per firm and date; Summary)
================================================================================
"""

import json
import os
import time
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
ANNUAL_DIR = r"Output/3. Download financials 2025/3.1. Annual financials"
REPLIES_DIR = r"Output/3. Download financials 2025/3.2. Annual market cap"
OUTPUT_PATH = r"Output/3. Download financials 2025/3.2. Annual market cap.xlsx"

URL = "https://query2.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{symbol}"
TYPES = ["annualMarketCap", "annualEnterpriseValue"]
FROM_DATE = "2015-01-01"    # start of the requested period; Yahoo returns about four years anyway

PAUSE_SECONDS = 0.4         # between firms, to stay under Yahoo's rate limit
RETRIES = 5                 # attempts per firm on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

SUBUNITS = {"GBp": "GBP", "GBX": "GBP", "ZAc": "ZAR", "ILA": "ILS", "KWF": "KWD"}   # price sub-unit -> currency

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


# ---- download ----
os.makedirs(REPLIES_DIR, exist_ok=True)
todo = [s for s in symbols if not os.path.exists(reply_path(s))]
print(f"Already saved: {len(symbols) - len(todo):,}; to download: {len(todo):,}")
period1 = int(pd.Timestamp(FROM_DATE, tz="UTC").timestamp())
t0, failed = time.time(), []
for k, s in enumerate(todo, 1):
    for attempt in range(1, RETRIES + 1):
        try:
            reply = yf.Ticker(s)._data.get_raw_json(
                URL.format(symbol=s),
                params={"symbol": s, "type": ",".join(TYPES), "period1": period1, "period2": int(time.time())})
            if "timeseries" not in reply:
                raise ValueError(f"unexpected reply: {str(reply)[:100]}")
            tmp = reply_path(s) + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"symbol": s, "downloaded_utc": pd.Timestamp.now("UTC").isoformat(), "reply": reply}, fh)
            os.replace(tmp, reply_path(s))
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

# ---- tables ----
price_ccy = dict(zip(firms.symbol, firms.price_currency))
rows, values = [], []
for s in symbols:
    if not os.path.exists(reply_path(s)):
        rows.append({"symbol": s, "downloaded": False})
        continue
    with open(reply_path(s), encoding="utf-8") as fh:
        d = json.load(fh)
    series = {}
    for r in d["reply"]["timeseries"]["result"] or []:
        typ = r["meta"]["type"][0]
        for v in r.get(typ) or []:
            if v and v.get("reportedValue"):
                series.setdefault(v["asOfDate"], {})[typ] = v["reportedValue"]["raw"]
                series[v["asOfDate"]]["currency"] = v.get("currencyCode")
    for date, v in sorted(series.items()):
        values.append({"symbol": s, "date": date, "currency": v.get("currency"),
                       "market_cap": v.get("annualMarketCap"), "enterprise_value": v.get("annualEnterpriseValue")})
    fy_ends = set()
    ap = os.path.join(ANNUAL_DIR, file_name(s) + ".json")
    if os.path.exists(ap):
        with open(ap, encoding="utf-8") as fh:
            fy_ends = set(json.load(fh)["annual_income"])
    mc_dates = sorted(e for e, v in series.items() if v.get("annualMarketCap") is not None)
    currencies = {v.get("currency") for v in series.values()} - {None}
    pc = SUBUNITS.get(price_ccy.get(s), price_ccy.get(s))
    rows.append({
        "symbol": s, "downloaded": True, "downloaded_utc": d.get("downloaded_utc"),
        "years_with_market_cap": len(mc_dates), "market_cap_dates": ", ".join(mc_dates),
        "dates_on_fiscal_year_ends": sum(e in fy_ends for e in mc_dates),
        "latest_market_cap_date": mc_dates[-1] if mc_dates else None,
        "currency": ", ".join(sorted(currencies)), "price_currency": price_ccy.get(s),
        "currency_is_price_currency": (currencies == {pc}) if currencies else None})
inv = pd.DataFrame(rows)
vals = pd.DataFrame(values)

summary = pd.concat([
    pd.DataFrame({"item": ["firms", "downloaded", "with any market cap", "with 4 or more years",
                           "all market cap dates on fiscal year ends of 3.1",
                           "currency = price currency", "currency differs from price currency"],
                  "count": [len(inv), int(inv.downloaded.sum()), int((inv.years_with_market_cap > 0).sum()),
                            int((inv.years_with_market_cap >= 4).sum()),
                            int(((inv.years_with_market_cap > 0)
                                 & (inv.dates_on_fiscal_year_ends == inv.years_with_market_cap)).sum()),
                            int((inv.currency_is_price_currency == True).sum()),
                            int((inv.currency_is_price_currency == False).sum())]}),
    inv.years_with_market_cap.value_counts().sort_index().rename_axis("item").reset_index(name="count")
       .assign(item=lambda x: "years with market cap: " + x.item.astype(int).astype(str)),
    vals.date.str[:4].value_counts().sort_index().rename_axis("item").reset_index(name="count")
       .assign(item=lambda x: "market cap values dated in " + x.item)])
print("\n" + summary.to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    inv.to_excel(xl, sheet_name="Firms", index=False)
    vals.to_excel(xl, sheet_name="Values", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("Wrote:", OUTPUT_PATH)

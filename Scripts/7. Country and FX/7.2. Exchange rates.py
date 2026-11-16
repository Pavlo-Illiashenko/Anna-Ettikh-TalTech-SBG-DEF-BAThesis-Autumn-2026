"""
================================================================================
STEP 7.2: EXCHANGE RATES
================================================================================

Downloads daily exchange rates to the US dollar, for every currency the firms
are priced or report in, through yfinance, one request per currency.

Why: every money variable is converted to US dollars (market cap, enterprise
value, total assets, revenue, earnings), so that variables in levels, such as
size, are comparable across firms. Each firm has two currencies (1.6): the
currency of its share price and the currency of its financial statements. They
differ for about 900 firms (Chinese firms listed in Hong Kong: HKD price, CNY
statements), so both are needed, each converted with its own rate.

Sub-units. Yahoo quotes some prices in a sub-unit: pence (GBp), cents (ZAc),
agorot (ILA), fils (KWF). These are mapped to their currency (GBP, ZAR, ILS,
KWD) with the factor to divide by (Input, sheet Sub-units); the rate is that of
the currency.

The rate. One series per currency: units of the currency per 1 US dollar, the
daily close of Yahoo's pair <CUR>=X (for example EUR=X, about 0.86 euro per
dollar). Where Yahoo has no such pair, USD<CUR>=X, which is the same quote. A
value in the currency divided by the rate gives US dollars. Yahoo's currency
closes are a snapshot taken at the end of the London day, not an official
fixing; for annual or quarterly variables that difference is negligible.
Dates are calendar days on which Yahoo quotes the pair (weekdays, and some
weekend days for some pairs); a later step takes the last rate on or before a
date, or the average over a window. The download stops the day before it runs,
so a still-moving quote of the current day is not saved.

Each currency's rates are saved unchanged as one compressed CSV file and are not
requested again on a rerun (delete the file to refresh it). A pair is accepted
only with at least MIN_DAYS days of rates; otherwise the next pair is tried, and
a currency with no such pair is saved with whatever the best pair gave and
reported. The Georgian lari (GEL) has no history on Yahoo under any symbol (27
October 2026: GEL=X, USDGEL=X, GELUSD=X, EURGEL=X return only the current day);
two firms report in it.

Bad quotes. Yahoo's currency series contain single-day errors that snap back
the next day (COP 2,341 -> 24.15 -> 2,431; SAR, pegged at 3.75, -> 3.30 -> 3.75;
ISK 123 -> 2 -> 122). A day is removed from the Rates sheet (not from the saved
files) when the rate moves away from both neighbouring days by more than SPIKE
in the same direction, and the two neighbours are closer to each other than
half the smaller of those two moves. Real jumps stay because they persist: the
Swiss franc on 15 January 2015 (-16%), the Turkish lira in August 2018 and
December 2021. Removed days are listed in sheet Removed.

Fixed rates. For a pegged currency whose Yahoo series is wrong, the rate is set
by hand (Input, sheet Fixed rates: currency, rate, date_from, date_to). Between
those dates every Yahoo date gets the fixed rate instead of Yahoo's quote; the
saved file still holds Yahoo's quotes. Qatari riyal: pegged at 3.64, while
Yahoo flips between 3.64 and about 3.51 from mid-2024.

Reads:    Output/1. Tickers/1.6. Tickers.xlsx              (sheet Firms: price_currency, financials_currency, weight_pct)
          Input/7. Country and FX/Currency rules.xlsx       (sheets Sub-units, Fixed rates)
Produces: Output/7. Country and FX/7.2. Exchange rates/<CUR>.csv.gz   (one file per currency: date, yahoo_symbol, rate)
          Output/7. Country and FX/7.2. Exchange rates.xlsx
          (sheets: Rates - one row per date, one column per currency, units
           per US dollar, bad quotes removed; Currencies - pair used, firms and
           weight using the currency, dates covered, largest daily move after
           removal; Removed - the bad quotes removed; Sub-units; Fixed rates;
           Summary)
================================================================================
"""

import os
import time
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

CERTIFICATE_PATH = r"Input/0. Certificates/cacert.pem"
TICKERS_PATH = r"Output/1. Tickers/1.6. Tickers.xlsx"
RULES_PATH = r"Input/7. Country and FX/Currency rules.xlsx"
RATES_DIR = r"Output/7. Country and FX/7.2. Exchange rates"
OUTPUT_PATH = r"Output/7. Country and FX/7.2. Exchange rates.xlsx"

START_DATE = "2015-01-01"   # first day requested: covers fiscal years from 2015 and the daily prices from 2016
PAIRS = ["{cur}=X", "USD{cur}=X"]   # Yahoo symbols tried in order; both quote units of the currency per US dollar
MIN_DAYS = 250              # a pair with fewer days of rates is not accepted (GEL=X returns only the current day)
SPIKE = 0.05                # bad quote: away from both neighbouring days by more than this share, then back
JUMP_FLAG = 0.15            # inventory only: flag a one-day move above this share left after removal (check by eye)

PAUSE_SECONDS = 0.4         # between requests
RETRIES = 5                 # attempts per request on a network or rate-limit error
RETRY_WAIT_SECONDS = 60     # wait after a failed attempt, multiplied by the attempt number

# ===========================================================================

os.environ["CURL_CA_BUNDLE"] = CERTIFICATE_PATH
import yfinance as yf      # imported after the certificate path is set

firms = pd.read_excel(TICKERS_PATH, sheet_name="Firms")
sub = pd.read_excel(RULES_PATH, sheet_name="Sub-units")
fixed = pd.read_excel(RULES_PATH, sheet_name="Fixed rates", parse_dates=["date_from", "date_to"])
to_currency = dict(zip(sub.code, sub.currency))
print(f"Firms: {len(firms):,} ({TICKERS_PATH}); sub-units: {', '.join(sub.code)}; "
      f"fixed rates: {', '.join(f'{r.currency} {r.rate:g}' for r in fixed.itertuples())} ({RULES_PATH})")

firms["price_ccy"] = firms.price_currency.map(lambda c: to_currency.get(c, c))
firms["statement_ccy"] = firms.financials_currency.map(lambda c: to_currency.get(c, c))
unknown_sub = sorted(c for c in set(firms.price_currency.dropna()) | set(firms.financials_currency.dropna())
                     if c != c.upper() and c not in to_currency)
if unknown_sub:
    raise ValueError(f"Currency codes that look like sub-units but are not in sheet Sub-units: {unknown_sub}")
currencies = sorted((set(firms.price_ccy.dropna()) | set(firms.statement_ccy.dropna())) - {"USD"})
print(f"Currencies to download (US dollar excluded): {len(currencies)}: {', '.join(currencies)}")
unused_fixed = sorted(set(fixed.currency) - set(currencies))
if unused_fixed:
    raise ValueError(f"Fixed rates for currencies no firm uses: {unused_fixed}")


def rate_path(cur):
    return os.path.join(RATES_DIR, cur + ".csv.gz")


def history(symbol):
    """Daily closes of one Yahoo symbol from START_DATE (empty if Yahoo has none)."""
    for attempt in range(1, RETRIES + 1):
        try:
            h = yf.Ticker(symbol).history(start=START_DATE, end=TODAY, auto_adjust=False)   # end is excluded
            return pd.Series(h["Close"].values if "Close" in h else [],
                             index=pd.Index(pd.DatetimeIndex(h.index).date, name="date"), dtype=float)
        except Exception as e:
            print(f"  {symbol}: attempt {attempt} failed ({type(e).__name__}: {str(e)[:100]})", flush=True)
            if attempt == RETRIES:
                raise
            time.sleep(RETRY_WAIT_SECONDS * attempt)


def remove_spikes(s):
    """Rates with single-day bad quotes removed, and the removed days."""
    lr = np.log(s)
    up, down = lr - lr.shift(1), lr - lr.shift(-1)          # move from the day before, and back to the day after
    gap = (lr.shift(-1) - lr.shift(1)).abs()                # the two neighbours against each other
    smaller = np.minimum(up.abs(), down.abs())
    bad = (np.sign(up) == np.sign(down)) & (smaller > np.log(1 + SPIKE)) & (gap < smaller / 2)
    return s[~bad], s[bad]


# ---- download ----
TODAY = pd.Timestamp.now().strftime("%Y-%m-%d")
os.makedirs(RATES_DIR, exist_ok=True)
for cur in currencies:
    if os.path.exists(rate_path(cur)):
        continue
    out = pd.DataFrame(columns=["date", "yahoo_symbol", "rate"])
    for pattern in PAIRS:
        symbol = pattern.format(cur=cur)
        s = history(symbol).dropna()
        time.sleep(PAUSE_SECONDS)
        if len(s) > len(out):
            out = pd.DataFrame({"date": s.index, "yahoo_symbol": symbol, "rate": s.values})
        if len(s) >= MIN_DAYS:
            break
    tmp = rate_path(cur) + ".tmp"
    out.to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, rate_path(cur))
    print(f"  {cur}: {out.yahoo_symbol.iloc[0] if len(out) else 'no pair found'}, {len(out):,} days", flush=True)

# ---- tables ----
series, rows, removed = {}, [], []
for cur in currencies:
    r = pd.read_csv(rate_path(cur), compression="gzip", parse_dates=["date"])
    as_price = firms.price_ccy == cur
    as_statement = firms.statement_ccy == cur
    row = {"currency": cur, "firms_priced_in": int(as_price.sum()), "firms_reporting_in": int(as_statement.sum()),
           "weight_pct_priced_in": round(firms.weight_pct[as_price].sum(), 2),
           "weight_pct_reporting_in": round(firms.weight_pct[as_statement].sum(), 2), "days": len(r)}
    if len(r) >= MIN_DAYS:
        s = r.set_index("date").rate
        s, bad = remove_spikes(s[s > 0])
        fixed_days = 0
        for f in fixed[fixed.currency == cur].itertuples():
            s = pd.concat([s, bad])                # a fixed rate replaces every Yahoo date, removed ones included
            bad = bad.iloc[0:0]
            on = (s.index >= f.date_from) & (s.index <= f.date_to)
            s = s.sort_index()
            s[on] = f.rate
            fixed_days += int(on.sum())
        row["fixed_rate_days"] = fixed_days
        removed += [{"currency": cur, "date": d.date(), "removed_rate": v,
                     "day_before": r.set_index("date").rate.shift(1)[d],
                     "day_after": r.set_index("date").rate.shift(-1)[d]} for d, v in bad.items()]
        moves = np.abs(np.log(s).diff())
        row |= {"yahoo_symbol": r.yahoo_symbol.iloc[0], "first_date": s.index.min().date(),
                "last_date": s.index.max().date(), "latest_rate": s.iloc[-1], "removed_days": len(bad),
                "largest_daily_move_pct": round(100 * (np.exp(moves.max()) - 1), 1),
                "largest_move_date": moves.idxmax().date(),
                "days_above_flag": int((moves > np.log(1 + JUMP_FLAG)).sum())}
        series[cur] = s
    rows.append(row)
inv = pd.DataFrame(rows)
removed = pd.DataFrame(removed, columns=["currency", "date", "removed_rate", "day_before", "day_after"])
rates = pd.DataFrame(series).sort_index()
rates.index = rates.index.date
rates.index.name = "date"

missing = inv[inv.days < MIN_DAYS].currency.tolist()
flagged = inv[inv.days_above_flag.fillna(0) > 0]
no_rate = firms.price_ccy.isin(missing) | firms.statement_ccy.isin(missing)
summary = pd.DataFrame([
    ("currencies needed (US dollar excluded)", len(currencies)),
    ("with rates", len(currencies) - len(missing)),
    ("without rates", len(missing)),
    ("bad quotes removed", len(removed)),
    (f"with a one-day move above {JUMP_FLAG:.0%} left after removal (check)", len(flagged)),
    ("firms with a currency without rates", int(no_rate.sum())),
    ("dates in Rates", len(rates)),
], columns=["item", "value"])
print("\n" + summary.to_string(index=False))
print("\n" + inv.drop(columns=["latest_rate"]).to_string(index=False))
if missing:
    print("\nNo rates for:", ", ".join(missing), "- firms affected:")
    print(firms[no_rate][["symbol", "yahoo_name", "price_currency", "financials_currency", "weight_pct"]].to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    rates.reset_index().to_excel(xl, sheet_name="Rates", index=False)
    inv.to_excel(xl, sheet_name="Currencies", index=False)
    removed.to_excel(xl, sheet_name="Removed", index=False)
    sub.to_excel(xl, sheet_name="Sub-units", index=False)
    fixed.to_excel(xl, sheet_name="Fixed rates", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

"""Step 4 - pull Yahoo Finance fields for the pilot sample.

Every raw response is cached to cache/<symbol>.json so reruns cost nothing and
a throttled run can be resumed. Ambiguous tickers try each candidate suffix in
order; the suffix that resolved is recorded.

Usage: 04_pull_yahoo.py [--all] [--offline]

`--offline` refuses to make any network call and raises on a cache miss. Use it
for every rebuild of an existing cross-section: `.info` returns prices as of the
moment it is called, so an accidental network fetch would silently re-date part
of the sample and make the published results irreproducible.

VINTAGE. The three timestamp fields are not optional detail. `.info` reports
`totalRevenue` and `ebitda` on a TRAILING TWELVE MONTH basis, not for a fiscal
year, and `marketCap`/`enterpriseValue`/`trailingPE` as of the moment of the
call. Without these three fields the file cannot say what period it describes,
and SGB 2.1 requires every table to carry its time dimension.
"""
import json
import time
import sys
import pandas as pd
import yfinance as yf
import config

FIELDS = [
    "symbol", "shortName", "quoteType", "currency", "country", "sector", "industry",
    "marketCap", "enterpriseValue", "totalRevenue", "ebitda",
    "trailingEps", "trailingPE", "totalDebt", "totalCash",
    "revenueGrowth", "profitMargins", "returnOnAssets", "bookValue",
    # Vintage: epoch seconds. lastFiscalYearEnd = end of the last completed
    # fiscal year; mostRecentQuarter = end of the TTM window the financials
    # cover; regularMarketTime = when the price and market cap were observed.
    "lastFiscalYearEnd", "mostRecentQuarter", "regularMarketTime",
    # Yahoo's own multiples, kept as an independent check on the ones we compute
    # from enterpriseValue/totalRevenue - the sort of cross-check that caught the
    # marketCap/trailingEps unit error.
    "enterpriseToRevenue", "enterpriseToEbitda",
]


class CacheMiss(RuntimeError):
    pass


def _cache_path(sym):
    return config.CACHE_DIR / f"{sym.replace('/', '_')}.json"


def _fetch(sym, offline=False):
    p = _cache_path(sym)
    if p.exists():
        try:
            return json.loads(p.read_text()), True
        except Exception:
            pass
    if offline:
        raise CacheMiss(
            f"{sym} is not cached and --offline forbids a network call. "
            f"Fetching it would date part of the sample differently from the rest.")
    try:
        info = yf.Ticker(sym).info or {}
    except Exception as e:
        info = {"_error": f"{type(e).__name__}: {e}"}
    p.write_text(json.dumps(info))
    time.sleep(config.REQUEST_PAUSE)
    return info, False


def _resolved(info):
    """A response counts as resolved only if it carries real company data."""
    if not info or "_error" in info:
        return False
    if info.get("quoteType") not in (None, "EQUITY"):
        return False
    return any(info.get(f) is not None
               for f in ("marketCap", "totalRevenue", "enterpriseValue"))


def pull(df=None, full=False, offline=False):
    if df is None:
        src = "holdings_symbols.csv" if full else "pilot_sample.csv"
        df = pd.read_csv(config.OUTPUT_DIR / src)
        if full:
            df = df[df.mappable].copy()
            df["sample"] = "FULL"
    # One row per security. The file lists some holdings twice - split lots
    # (SRE and SRE* are both Sempra, US8168511090) and the same firm under two
    # tickers (IAMGOLD as both IAG and IMG, CA4509131088). Keying on ISIN alone
    # collapses those; keying on ticker+isin did not.
    n0 = len(df)
    df = df.drop_duplicates(subset=["isin"]).copy()
    if len(df) < n0:
        print(f"dropped {n0 - len(df)} duplicate-ISIN rows")

    rows, n_cached = [], 0
    for i, r in enumerate(df.itertuples(), 1):
        rec = {"ticker": r.ticker, "isin": getattr(r, "isin", None), "iso": r.iso, "region_isin": r.region_isin,
               "name_file": getattr(r, "name", None), "sample": r.sample,
               "resolved_symbol": None, "suffix_used": None, "n_tried": 0}
        for cand in str(r.candidates).split("|"):
            if not cand:
                continue
            rec["n_tried"] += 1
            info, cached = _fetch(cand, offline=offline)
            n_cached += cached
            if _resolved(info):
                rec["resolved_symbol"] = cand
                # Split on the last dot rather than slicing at len(ticker):
                # a candidate may be a transformed stem (INVEB -> INVE-B.ST),
                # and the slice would report garbage for those.
                rec["suffix_used"] = (
                    "." + cand.rsplit(".", 1)[1] if "." in cand else "(none/US)")
                for f in FIELDS:
                    rec[f] = info.get(f)
                break
        rows.append(rec)
        if i % 25 == 0:
            print(f"  {i}/{len(df)} ...", flush=True)

    out = pd.DataFrame(rows)
    out["resolved"] = out.resolved_symbol.notna()
    name = "full_raw.csv" if full else "pilot_raw.csv"
    out.to_csv(config.OUTPUT_DIR / name, index=False)
    print(f"\nfetched {len(df)} holdings ({n_cached} responses served from cache)")
    return out


def report(df):
    print(f"Resolved on Yahoo : {int(df.resolved.sum()):,}/{len(df):,} "
          f"({df.resolved.mean():.1%})")
    print("\nResolution rate by region:")
    t = df.groupby("region_isin").agg(n=("ticker", "size"), resolved=("resolved", "sum"))
    t["rate"] = (t.resolved / t.n).map("{:.1%}".format)
    print(t.to_string())


if __name__ == "__main__":
    full = "--all" in sys.argv
    offline = "--offline" in sys.argv
    if full:
        print("FULL RUN: every mappable holding. Cached responses are reused,\n"
              "so this is resumable - re-run after any interruption.\n")
    if offline:
        print("OFFLINE: no network calls; a cache miss is a hard error.\n")
    report(pull(full=full, offline=offline))

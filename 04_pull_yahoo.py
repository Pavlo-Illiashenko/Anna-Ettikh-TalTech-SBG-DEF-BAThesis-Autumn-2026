"""Step 4 - pull Yahoo Finance fields for the pilot sample.

Every raw response is cached to cache/<symbol>.json so reruns cost nothing and
a throttled run can be resumed. Ambiguous tickers try each candidate suffix in
order; the suffix that resolved is recorded.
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
]


def _cache_path(sym):
    return config.CACHE_DIR / f"{sym.replace('/', '_')}.json"


def _fetch(sym):
    p = _cache_path(sym)
    if p.exists():
        try:
            return json.loads(p.read_text()), True
        except Exception:
            pass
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


def pull(df=None, full=False):
    if df is None:
        src = "holdings_symbols.csv" if full else "pilot_sample.csv"
        df = pd.read_csv(config.OUTPUT_DIR / src)
        if full:
            df = df[df.mappable].copy()
            df["sample"] = "FULL"
    df = df.drop_duplicates(subset=["ticker", "isin"]).copy()

    rows, n_cached = [], 0
    for i, r in enumerate(df.itertuples(), 1):
        rec = {"ticker": r.ticker, "isin": getattr(r, "isin", None), "iso": r.iso, "region_isin": r.region_isin,
               "name_file": getattr(r, "name", None), "sample": r.sample,
               "resolved_symbol": None, "suffix_used": None, "n_tried": 0}
        for cand in str(r.candidates).split("|"):
            if not cand:
                continue
            rec["n_tried"] += 1
            info, cached = _fetch(cand)
            n_cached += cached
            if _resolved(info):
                rec["resolved_symbol"] = cand
                rec["suffix_used"] = cand[len(r.ticker):] or "(none/US)"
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
    if full:
        print("FULL RUN: every mappable holding. Cached responses are reused,\n"
              "so this is resumable - re-run after any interruption.\n")
    report(pull(full=full))

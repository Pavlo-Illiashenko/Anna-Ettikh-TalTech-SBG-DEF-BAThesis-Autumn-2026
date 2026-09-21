"""Step 2 - map holdings tickers to candidate Yahoo Finance symbols via ISIN.

No network here: this only builds the candidate list. Which candidate actually
resolves is decided in step 4 and reported as a finding.
"""
import pandas as pd
import config
from markets import candidates


def build(df=None):
    if df is None:
        df = pd.read_csv(config.OUTPUT_DIR / "holdings_clean.csv")
    df = df[df.usable].copy()
    cands = [candidates(t, i) for t, i in zip(df.ticker, df["isin"])]
    df["n_candidates"] = [len(c) for c in cands]
    df["candidates"] = ["|".join(c) for c in cands]
    df["mappable"] = df.n_candidates > 0
    df["ambiguous"] = df.n_candidates > 1
    df.to_csv(config.OUTPUT_DIR / "holdings_symbols.csv", index=False)
    return df


def report(df):
    print(f"Usable holdings   : {len(df):,}")
    print(f"Mappable to Yahoo : {int(df.mappable.sum()):,} ({df.mappable.mean():.1%})")
    print(f"  ...ambiguous    : {int(df.ambiguous.sum()):,} (>1 candidate suffix)")
    print("\nMappable rate by region (ISIN-based):")
    t = df.groupby("region_isin").agg(holdings=("ticker", "size"),
                                      mappable=("mappable", "sum"))
    t["rate"] = (t.mappable / t.holdings).map("{:.1%}".format)
    print(t.to_string())
    un = df[~df.mappable]
    if len(un):
        print(f"\nUnmappable ISIN countries ({len(un):,} holdings):")
        print(un.iso.value_counts().head(15).to_string())


if __name__ == "__main__":
    report(build())

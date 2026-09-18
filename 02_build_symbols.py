"""Step 2 - map holdings-file tickers to candidate Yahoo Finance symbols.

No network here: this only builds the candidate list. Which candidate actually
resolves is decided in step 4 and reported as a finding.
"""
import pandas as pd
import config
from markets import candidates


def build(df=None):
    if df is None:
        df = pd.read_csv(config.OUTPUT_DIR / "holdings_clean.csv")
    df = df[df.has_ticker].copy()
    df["candidates"] = [candidates(t, c) for t, c in zip(df.ticker, df.country)]
    df["n_candidates"] = df["candidates"].str.len()
    df["mappable"] = df.n_candidates > 0
    df["ambiguous"] = df.n_candidates > 1
    df["candidates"] = df["candidates"].apply("|".join)
    df.to_csv(config.OUTPUT_DIR / "holdings_symbols.csv", index=False)
    return df


def report(df):
    print(f"Holdings with a ticker : {len(df):,}")
    print(f"Mappable to Yahoo      : {int(df.mappable.sum()):,} ({df.mappable.mean():.1%})")
    print(f"  ...of which ambiguous: {int(df.ambiguous.sum()):,} (>1 candidate suffix)")
    print("\nMappable rate by region:")
    t = df.groupby("region").agg(holdings=("ticker", "size"),
                                 mappable=("mappable", "sum"))
    t["rate"] = (t.mappable / t.holdings).map("{:.1%}".format)
    print(t.to_string())


if __name__ == "__main__":
    report(build())

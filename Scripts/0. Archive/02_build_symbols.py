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

    # Name-resolved overrides (step 9) are tried ahead of the rule-derived
    # candidates: they were verified against both venue and company name, so a
    # rule guess should never get to answer first.
    ov = {}
    for fname in ("symbol_overrides.csv", "symbol_corrections.csv"):
        # corrections load second and win: they are hand-verified fixes for
        # ticker collisions the rules and the name search both got wrong.
        ov_path = config.MAPPING_DIR / fname
        if ov_path.exists():
            o = pd.read_csv(ov_path)
            ov.update({(str(t), str(i)): str(s)
                       for t, i, s in zip(o.ticker, o["isin"], o.symbol)})
            print(f"loaded {len(o):,} from {fname}")
    print(f"{len(ov):,} symbol overrides in force")

    ex_path = config.MAPPING_DIR / "symbol_exclusions.csv"
    excl = set()
    if ex_path.exists():
        e = pd.read_csv(ex_path)
        excl = {str(i) for i in e["isin"]}
        print(f"loaded {len(excl):,} explicit exclusions")

    cands = []
    for t, i in zip(df.ticker, df["isin"]):
        if str(i) in excl:
            cands.append([])
            continue
        c = candidates(t, i)
        forced = ov.get((str(t), str(i)))
        if forced:
            c = [forced] + [x for x in c if x != forced]
        cands.append(c)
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

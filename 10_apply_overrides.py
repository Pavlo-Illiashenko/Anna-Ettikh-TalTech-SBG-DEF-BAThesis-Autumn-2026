"""Step 10 - fold name-resolved symbols back into the pull as explicit overrides.

`09_resolve_by_name.py` produces candidate symbols for holdings that no ticker
rule can reach. Accepted ones are written to `data/symbol_overrides.csv` and
tried FIRST in step 2, ahead of the rule-derived candidates.

Keeping them in a file rather than in code matters for the thesis: the override
list is the manual layer of the sample construction and §2.1 has to be able to
state how large it is and how it was validated.
"""
import pandas as pd
import config

OVERRIDES = config.MAPPING_DIR / "symbol_overrides.csv"


def build(min_score=None):
    nr = pd.read_csv(config.OUTPUT_DIR / "name_resolved.csv")
    acc = nr[nr.status == "accept"].copy()
    if min_score is not None:
        acc = acc[acc.score >= min_score]
    out = acc[["ticker", "isin", "iso", "name_file", "symbol",
               "matched_name", "score"]].dropna(subset=["symbol"])

    # Two holdings resolving to one symbol means at least one is wrong - a
    # preferred line matched to the ordinary share, say (HANWHA MACHINERY &
    # SERV-PREF -> 0220W0.KS). Neither is trustworthy without review, and
    # keeping either would double-count the firm, so drop the whole group.
    dup = out.symbol.duplicated(keep=False)
    if dup.any():
        print(f"dropped {int(dup.sum())} rows on {out.loc[dup, 'symbol'].nunique()} "
              f"duplicated symbols:")
        print(out.loc[dup, ["ticker", "name_file", "symbol"]].to_string(index=False))
        out = out[~dup]
    out.to_csv(OVERRIDES, index=False)
    print(f"wrote {OVERRIDES} — {len(out):,} overrides")
    print(out.iso.value_counts().to_string())
    return out


if __name__ == "__main__":
    build()

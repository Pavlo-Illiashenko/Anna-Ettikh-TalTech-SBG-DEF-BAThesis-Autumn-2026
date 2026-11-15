"""Step 3 - draw the two pilot samples.

A: simple random 50 - what was described to the supervisor.
B: stratified by region x size tercile - reflects the real universe, because a
   simple random draw is dominated by US large caps and overstates coverage.

Size uses position market value, which is proportional to index weight and
therefore to market cap in a cap-weighted index.
"""
import pandas as pd
import config


def draw(df=None):
    if df is None:
        df = pd.read_csv(config.OUTPUT_DIR / "holdings_symbols.csv")
    pool = df[df.mappable].copy()
    rng = config.RANDOM_SEED

    a = pool.sample(n=min(config.N_RANDOM, len(pool)), random_state=rng).copy()
    a["sample"] = "A_random50"

    if pool.value.notna().any():
        pool["size_band"] = pool.groupby("region_isin").value.transform(
            lambda s: pd.qcut(s.rank(method="first"), 3,
                              labels=["small", "mid", "large"])
            if s.notna().sum() >= 3 else "all")
    else:
        pool["size_band"] = "all"

    strata = pool.groupby(["region_isin", "size_band"], observed=True)
    per = max(1, config.N_STRATIFIED // max(1, strata.ngroups))
    b = strata.apply(
        lambda g: g.sample(n=min(per, len(g)), random_state=rng),
        include_groups=False).reset_index()
    b["sample"] = "B_stratified"

    both = pd.concat([a, b], ignore_index=True)
    both.to_csv(config.OUTPUT_DIR / "pilot_sample.csv", index=False)
    return both


def report(df):
    print("Sample sizes:")
    print(df["sample"].value_counts().to_string())
    print("\nComposition by region (%):")
    comp = pd.crosstab(df.region_isin, df["sample"], normalize="columns") * 100
    print(comp.round(1).to_string())
    print("\n^ the gap between these two columns is the sampling-bias finding.")


if __name__ == "__main__":
    report(draw())

"""Step 10 - the robustness checks listed in ANALYSIS_PLAN.md.

Each check re-estimates the three tests of record (H1 in M3, H2a in M4, H2b in M5)
for every dependent variable, using the model code in 09_estimate.py. Inference is
country-clustered CR1 on t(G - 1); the wild cluster bootstrap is reserved for the
tests of record themselves (09_estimate.py).

Two kinds of variant:
  rebuilt     the sample rules change, so 08_sample.build() is re-run with a
              config override and winsorising is redone within the new sample
              (min firms 10 / 30; financials and REITs included)
  subsample   firms are dropped from the baseline sample and the baseline's
              transformed variables are kept (without China; without the firms
              D0 reassigned away from their ISIN country; trimming)
plus the random-intercept multilevel model (firms in countries), for M3 and M4.

Subsample slicing by market development, region and sector (supervisor's design,
16 June 2026; added 2026-10-26, see ANALYSIS_PLAN.md, Deviations): developed and
emerging markets separately; each region left out in turn, because Japan (1
country) and North America (2) are too few clusters to estimate a country-level
coefficient within; and each sector on its own.

Writes output/results_robustness.xlsx and output/robustness_raw.txt.

Usage: 10_robustness.py
"""
import contextlib
import importlib
import io
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import config

est = importlib.import_module("09_estimate")       # also installs its warning filters
sample = importlib.import_module("08_sample")


OLS_RAW = []    # every fit's summary: SGB requires all raw software output in the electronic appendix


def tests(d, dv, wcb=False, check=""):
    """The three tests of record on one frame (already passed through est.frame).
    wcb: also the wild cluster bootstrap p-value, for the slices, several of which
    have few clusters (emerging markets only: 12 countries)."""
    out = []
    for h, (m, term) in est.RECORD.items():
        res, y, X, codes = est.ols(est.MODELS[m], d)
        OLS_RAW.append(f"{'=' * 78}\nROBUST {check} | {dv} | {h} ({m})\n{'=' * 78}\n"
                       f"{res.summary()}\n")
        ci = res.conf_int()
        r = {"hypothesis": h, "dv": dv, "model": m, "coef": res.params[term],
             "se": res.bse[term], "p": res.pvalues[term],
             "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1],
             "n": int(res.nobs), "clusters": int(codes.max() + 1)}
        if wcb:
            r["p_wcb"] = est.wild_cluster_p(y, X, codes, term, DRAWS)[0]
        out.append(r)
    return out


def rebuilt(**override):
    """08_sample.build() with config values temporarily replaced."""
    old = {k: getattr(config, k) for k in override}
    try:
        for k, v in override.items():
            setattr(config, k, v)
        with contextlib.redirect_stdout(io.StringIO()):
            df, *_ = sample.build()
        return df
    finally:
        for k, v in old.items():
            setattr(config, k, v)


def multilevel(d, dv, raw):
    """Random country intercept, sector fixed effects, M3 and M4. REML; normal
    inference, as statsmodels reports it for MixedLM."""
    out = []
    for h, (m, term) in (("H1", est.RECORD["H1"]), ("H2a", est.RECORD["H2a"])):
        f = "y ~ " + est.MODELS[m]
        cols = ["y", "iso2", "sector", "size", "leverage", "roa", "growth",
                "control_of_corruption", "gdp_growth_pct", "inflation_cpi_pct",
                "ln_gdp_pc", "disclosure_index"]
        dd = d[cols].dropna()
        # statsmodels' default optimiser fails to converge on some of these;
        # try the others in turn and record which one succeeded. An estimate
        # from a fit that did not converge is reported as such, never silently.
        for method in ("lbfgs", "powell", "cg", "nm"):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = smf.mixedlm(f, dd, groups=dd["iso2"]).fit(
                    reml=True, method=method, maxiter=5000)
            if res.converged:
                break
        ci = res.conf_int()
        raw.append(f"{'=' * 78}\nMULTILEVEL {dv} - {m}\n{'=' * 78}\n{res.summary()}\n")
        out.append({"hypothesis": h, "dv": dv, "model": m + " multilevel",
                    "coef": res.params[term], "se": res.bse[term], "p": res.pvalues[term],
                    "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1],
                    "n": int(res.nobs), "clusters": int(dd.iso2.nunique()),
                    "converged": bool(res.converged), "optimiser": method})
    return out


REGIONS = ["North America", "Japan", "Developed Europe", "Developed Asia-Pac"]
MIN_CLUSTERS = 5        # below this a country-clustered SE is not worth reporting
DRAWS = 9999            # wild cluster bootstrap draws, as for the tests of record


def slices(b):
    """(name, mask) for the development, region and sector subsamples."""
    yield "developed markets only", b.region != "Emerging"
    yield "emerging markets only", b.region == "Emerging"
    for reg in REGIONS:                  # "without Emerging" = developed markets only
        yield f"without {reg}", b.region != reg
    for sec in sorted(b.sector.unique()):
        yield f"sector: {sec}", b.sector == sec


def main():
    base = pd.read_csv(config.OUTPUT_DIR / "analysis_sample.csv", low_memory=False)
    variants = {
        "min 10 firms per country": rebuilt(MIN_FIRMS_PER_COUNTRY=10),
        "min 30 firms per country": rebuilt(MIN_FIRMS_PER_COUNTRY=30),
        "financials and REITs included": rebuilt(EV_EXCLUDE=()),
    }
    # base["isin"], never base.isin: that is DataFrame.isin (HANDOFF, Gotchas).
    iso_isin = base["isin"].astype(str).str[:2]
    reassigned = base["isin"].notna() & (iso_isin != base["iso2"])

    rows, raw = [], []
    for dv, slug in est.DVS.items():
        b = est.frame(base, dv)
        for r in tests(b, dv, check="baseline"):
            rows.append({"check": "baseline", **r})
        for r in multilevel(b, dv, raw):
            rows.append({"check": "multilevel (random country intercept)", **r})
        for r in tests(b[b.iso2 != "CN"], dv, check="without China"):
            rows.append({"check": "without China", **r})
        for r in tests(b[~reassigned.reindex(b.index)], dv, check="without D0-reassigned firms"):
            rows.append({"check": "without D0-reassigned firms", **r})
        t = b.copy()
        lo, hi = t[f"{slug}_raw"].quantile(list(config.WINSOR))
        t = t[t[f"{slug}_raw"].between(lo, hi)]
        t["y"] = np.log(t[f"{slug}_raw"])
        for r in tests(t, dv, check="trimmed 1/99 instead of winsorised"):
            rows.append({"check": "trimmed 1/99 instead of winsorised", **r})
        for name, keep in slices(b):
            if b[keep].iso2.nunique() < MIN_CLUSTERS:
                continue
            for r in tests(b[keep], dv, wcb=True, check=name):
                rows.append({"check": name, **r})
        for name, df in variants.items():
            if name.startswith("financials") and dv == "P/E":
                continue                     # P/E already includes them
            for r in tests(est.frame(df, dv), dv, check=name):
                rows.append({"check": name, **r})
        print(f"{dv}: done")

    r = pd.DataFrame(rows)
    r["sig_5pct"] = r.p < 0.05
    order = list(dict.fromkeys(r.check))
    if "p_wcb" not in r:
        r["p_wcb"] = np.nan
    wide = r.assign(cell=r.apply(
        lambda x: f"{x.coef:.3f}{'**' if x.p < .05 else '*' if x.p < .1 else ''} "
                  f"({x.se:.3f}) n={x.n}"
                  + (f" wcb={x.p_wcb:.3f}" if pd.notna(x.p_wcb) else ""), axis=1)).pivot_table(
        index="check", columns=["hypothesis", "dv"], values="cell", aggfunc="first"
    ).reindex(order)
    with pd.ExcelWriter(config.OUTPUT_DIR / "results_robustness.xlsx") as xl:
        wide.to_excel(xl, sheet_name="01_summary")
        r.round(4).to_excel(xl, sheet_name="02_long", index=False)
    (config.OUTPUT_DIR / "robustness_raw.txt").write_text("\n".join(raw + OLS_RAW))

    pd.set_option("display.width", 250)
    for h in est.RECORD:
        print(f"\n{h}")
        print(r[r.hypothesis == h].pivot_table(index="check", columns="dv",
              values=["coef", "p"], aggfunc="first").reindex(order).round(3).to_string())
    print("\nwrote results_robustness.xlsx and robustness_raw.txt")


if __name__ == "__main__":
    main()

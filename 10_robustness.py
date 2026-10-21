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


def tests(d, dv):
    """The three tests of record on one frame (already passed through est.frame)."""
    out = []
    for h, (m, term) in est.RECORD.items():
        res, y, X, codes = est.ols(est.MODELS[m], d)
        ci = res.conf_int()
        out.append({"hypothesis": h, "dv": dv, "model": m, "coef": res.params[term],
                    "se": res.bse[term], "p": res.pvalues[term],
                    "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1],
                    "n": int(res.nobs), "clusters": int(codes.max() + 1)})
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
        for r in tests(b, dv):
            rows.append({"check": "baseline", **r})
        for r in multilevel(b, dv, raw):
            rows.append({"check": "multilevel (random country intercept)", **r})
        for r in tests(b[b.iso2 != "CN"], dv):
            rows.append({"check": "without China", **r})
        for r in tests(b[~reassigned.reindex(b.index)], dv):
            rows.append({"check": "without D0-reassigned firms", **r})
        t = b.copy()
        lo, hi = t[f"{slug}_raw"].quantile(list(config.WINSOR))
        t = t[t[f"{slug}_raw"].between(lo, hi)]
        t["y"] = np.log(t[f"{slug}_raw"])
        for r in tests(t, dv):
            rows.append({"check": "trimmed 1/99 instead of winsorised", **r})
        for name, df in variants.items():
            if name.startswith("financials") and dv == "P/E":
                continue                     # P/E already includes them
            for r in tests(est.frame(df, dv), dv):
                rows.append({"check": name, **r})
        print(f"{dv}: done")

    r = pd.DataFrame(rows)
    r["sig_5pct"] = r.p < 0.05
    order = list(dict.fromkeys(r.check))
    wide = r.assign(cell=r.apply(
        lambda x: f"{x.coef:.3f}{'**' if x.p < .05 else '*' if x.p < .1 else ''} "
                  f"({x.se:.3f}) n={x.n}", axis=1)).pivot_table(
        index="check", columns=["hypothesis", "dv"], values="cell", aggfunc="first"
    ).reindex(order)
    with pd.ExcelWriter(config.OUTPUT_DIR / "results_robustness.xlsx") as xl:
        wide.to_excel(xl, sheet_name="01_summary")
        r.round(4).to_excel(xl, sheet_name="02_long", index=False)
    (config.OUTPUT_DIR / "robustness_raw.txt").write_text("\n".join(raw))

    pd.set_option("display.width", 250)
    for h in est.RECORD:
        print(f"\n{h}")
        print(r[r.hypothesis == h].pivot_table(index="check", columns="dv",
              values=["coef", "p"], aggfunc="first").reindex(order).round(3).to_string())
    print("\nwrote results_robustness.xlsx and robustness_raw.txt")


if __name__ == "__main__":
    main()

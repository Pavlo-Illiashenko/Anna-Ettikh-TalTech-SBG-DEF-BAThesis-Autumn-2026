"""Step 9 - the baseline estimates, exactly as fixed in ANALYSIS_PLAN.md.

Reads output/analysis_sample.csv (08_sample.py) and nothing else. For each of
ln EV/Sales, ln EV/EBITDA and ln P/E it fits M1-M5 by OLS with sector fixed
effects and country-clustered (CR1) standard errors, with t-statistics compared
against t(G - 1). The tests of record (H1 in M3, H2a in M4, H2b in M5) also get a
restricted wild cluster bootstrap p-value.

Writes:
  output/results_main.xlsx    long table of every coefficient, a wide table of the
                              coefficients of interest, the tests of record, and
                              the model statistics
  output/estimation_raw.txt   the full statsmodels summary of every model: the raw
                              software output SGB wants as an electronic appendix

Usage: 09_estimate.py [--draws N]   (default 9,999 bootstrap draws)
"""
import sys
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrices
import config

# numpy 2.0 on macOS (Accelerate BLAS) raises spurious "divide by zero / overflow
# encountered in matmul" warnings on ordinary products. Checked 2026-10-22: every
# estimate is finite, cond(X'X) is at most ~5e6, and the bootstrap t-statistics
# match statsmodels to six decimals and a brute-force refit exactly.
warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
# Wald tests over C(iso2) in M5 have more constraints than clusters; statsmodels
# warns about it, and no such test is used.
warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")

DVS = {"EV/Sales": "ev_sales", "EV/EBITDA": "ev_ebitda", "P/E": "pe"}
SEED = 20261022

FIRM = "size + leverage + roa + growth + C(sector)"
MODELS = {
    "M1": FIRM,
    "M2": FIRM + " + control_of_corruption + gdp_growth_pct + inflation_cpi_pct",
    "M3": FIRM + " + control_of_corruption + gdp_growth_pct + inflation_cpi_pct + ln_gdp_pc",
    "M4": FIRM + " + control_of_corruption + gdp_growth_pct + inflation_cpi_pct + ln_gdp_pc"
                 " + disclosure_index",
    "M5": FIRM + " + ln_analysts + ln_dispersion + C(iso2)",
}
# The coefficient each test of record is about, and the model it is read in.
RECORD = {"H1": ("M3", "control_of_corruption"),
          "H2a": ("M4", "disclosure_index"),
          "H2b": ("M5", "ln_dispersion")}
INTEREST = ["control_of_corruption", "ln_gdp_pc", "gdp_growth_pct", "inflation_cpi_pct",
            "disclosure_index", "ln_dispersion", "ln_analysts",
            "size", "leverage", "roa", "growth"]
H2B_BAND = 0.05     # ANALYSIS_PLAN.md: C needs the 95% CI inside +-0.05


def frame(s, dv):
    """The estimation sample for one DV, with the regression's own variable names.
    Continuous firm controls are the versions winsorised within this sample."""
    slug = DVS[dv]
    e = s[s[f"in::{dv}"]].copy()
    e["y"] = e[f"ln_{slug}"]
    for c in ("leverage", "roa", "growth"):
        e[c] = e[f"{c}_w::{slug}"]
    e["ln_gdp_pc"] = np.log(e.gdp_per_capita_usd)
    e["ln_analysts"] = np.log(e.analyst_following.where(e.analyst_following > 0))
    # ANALYSIS_PLAN.md: dispersion only where >= 2 analysts; 0.01 offset fixed in advance.
    two = e.analyst_following >= 2
    e["ln_dispersion"] = np.log(0.01 + e.forecast_dispersion.where(two))
    return e


def ols(formula, d):
    """OLS with CR1 country-clustered SEs and t(G - 1) inference."""
    y, X = dmatrices("y ~ " + formula, d, return_type="dataframe")
    g = d.loc[y.index, "iso2"]
    codes = pd.factorize(g)[0]
    res = smf.ols("y ~ " + formula, d.loc[y.index]).fit(
        cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
    return res, y, X, codes


def wild_cluster_p(y, X, codes, term, draws, seed=SEED):
    """Restricted wild cluster bootstrap p-value for H0: beta[term] = 0, with
    Rademacher weights (Cameron, Gelbach & Miller 2008).

    Built from per-cluster blocks so each draw costs O(G k^2), not O(N k): the
    restricted fit gives fitted values yr and residuals ur; a draw flips the sign
    of each cluster's residuals, y* = yr + w_g ur, and the full model is refitted
    on y*. Its CR1 t-statistic is compared with the observed one.
    """
    Xv, yv = X.values, y.values.ravel()
    j = list(X.columns).index(term)
    n, k = Xv.shape
    G = codes.max() + 1
    XtX_inv = np.linalg.pinv(Xv.T @ Xv)
    Xr = np.delete(Xv, j, axis=1)
    br = np.linalg.lstsq(Xr, yv, rcond=None)[0]
    yr = Xr @ br
    ur = yv - yr
    c = G / (G - 1) * (n - 1) / (n - k)

    def t_stat(beta, scores):
        meat = scores.T @ scores
        V = c * XtX_inv @ meat @ XtX_inv
        return beta[j] / np.sqrt(V[j, j])

    # Observed statistic, from the same CR1 formula.
    b = XtX_inv @ Xv.T @ yv
    u = yv - Xv @ b
    S = np.vstack([Xv[codes == q].T @ u[codes == q] for q in range(G)])
    t_obs = t_stat(b, S)

    # Per-cluster pieces: X_g'yr_g, X_g'ur_g, X_g'X_g, and A_g ur_g with A = (X'X)^-1 X'.
    Xyr = np.vstack([Xv[codes == q].T @ yr[codes == q] for q in range(G)])     # G x k
    Xur = np.vstack([Xv[codes == q].T @ ur[codes == q] for q in range(G)])     # G x k
    XX = np.stack([Xv[codes == q].T @ Xv[codes == q] for q in range(G)])       # G x k x k
    b0 = XtX_inv @ Xyr.sum(axis=0)          # full-model fit of yr
    a = Xur @ XtX_inv.T                      # G x k: (X'X)^-1 X_g'ur_g

    rng = np.random.default_rng(seed)
    t_star = np.empty(draws)
    for r in range(draws):
        w = rng.choice((-1.0, 1.0), size=G)
        beta = b0 + w @ a
        scores = Xyr + w[:, None] * Xur - np.einsum("gij,j->gi", XX, beta)
        # Under the null the bootstrap DGP has beta[j] = 0, so centre on 0.
        t_star[r] = t_stat(beta, scores)
    return float(np.mean(np.abs(t_star) >= abs(t_obs))), float(t_obs)


def main():
    draws = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else 9999
    s = pd.read_csv(config.OUTPUT_DIR / "analysis_sample.csv", low_memory=False)

    long, stats, record, raw = [], [], [], []
    for dv in DVS:
        base = frame(s, dv)
        for m, rhs in MODELS.items():
            res, y, X, codes = ols(rhs, base)
            G = int(codes.max() + 1)
            ci = res.conf_int()
            for term in res.params.index:
                long.append({"dv": dv, "model": m, "term": term,
                             "coef": res.params[term], "se": res.bse[term],
                             "t": res.tvalues[term], "p": res.pvalues[term],
                             "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1]})
            stats.append({"dv": dv, "model": m, "n": int(res.nobs), "clusters": G,
                          "t_df": G - 1, "r2": res.rsquared, "adj_r2": res.rsquared_adj})
            assert res.df_resid_inference == G - 1, "inference is not on t(G-1)"
            raw.append(f"{'=' * 78}\n{dv} - {m}\n{'=' * 78}\n{res.summary()}\n")
            for h, (hm, term) in RECORD.items():
                if hm != m:
                    continue
                p_wcb, t_obs = wild_cluster_p(y, X, codes, term, draws)
                b, lo, hi = res.params[term], ci.loc[term, 0], ci.loc[term, 1]
                record.append({"hypothesis": h, "dv": dv, "model": m, "term": term,
                               "coef": b, "se": res.bse[term], "t": res.tvalues[term],
                               "p_cluster": res.pvalues[term], "p_wild_bootstrap": p_wcb,
                               "ci_low": lo, "ci_high": hi, "n": int(res.nobs),
                               "clusters": G, "reading": reading(h, b, p_wcb, lo, hi)})
        print(f"{dv}: fitted M1-M5")

    long, stats, record = pd.DataFrame(long), pd.DataFrame(stats), pd.DataFrame(record)
    wide = wide_table(long, stats)
    with pd.ExcelWriter(config.OUTPUT_DIR / "results_main.xlsx") as xl:
        record.round(4).to_excel(xl, sheet_name="01_tests_of_record", index=False)
        wide.to_excel(xl, sheet_name="02_coefficients")
        stats.round(4).to_excel(xl, sheet_name="03_model_stats", index=False)
        long.round(6).to_excel(xl, sheet_name="04_all_terms", index=False)
    (config.OUTPUT_DIR / "estimation_raw.txt").write_text("\n".join(raw))

    pd.set_option("display.width", 200)
    print(f"\nTESTS OF RECORD (wild cluster bootstrap, {draws} draws)")
    print(record[["hypothesis", "dv", "coef", "se", "p_cluster", "p_wild_bootstrap",
                  "ci_low", "ci_high", "n", "clusters", "reading"]].round(4).to_string(index=False))
    print("\n" + wide.loc[:, wide.columns.get_level_values(0) == "EV/Sales"].to_string())
    print("\nwrote results_main.xlsx and estimation_raw.txt")


def reading(h, b, p, lo, hi):
    """The rules in ANALYSIS_PLAN.md, 'How each hypothesis will be read'."""
    sig = p < 0.05
    if h in ("H1", "H2a"):
        if sig and b > 0:
            return "supported"
        if sig and b < 0:
            return "contradicted (significant, opposite sign)"
        return "not supported (not significant)"
    if sig:
        return "Prediction B (positive)" if b > 0 else "Prediction A (negative)"
    if -H2B_BAND <= lo and hi <= H2B_BAND:
        return "Prediction C (CI within +-0.05)"
    return "inconclusive (CI wider than +-0.05)"


def wide_table(long, stats):
    """coef with stars over (se), the coefficients of interest only."""
    def cell(r):
        stars = "***" if r.p < .01 else "**" if r.p < .05 else "*" if r.p < .1 else ""
        return f"{r.coef:.3f}{stars} ({r.se:.3f})"
    w = long[long.term.isin(INTEREST)].assign(cell=lambda d: d.apply(cell, axis=1))
    w = w.pivot_table(index="term", columns=["dv", "model"], values="cell", aggfunc="first")
    w = w.reindex([t for t in INTEREST if t in w.index])
    st = stats.set_index(["dv", "model"])[["n", "clusters", "adj_r2"]].round(3).T
    st.columns = pd.MultiIndex.from_tuples(st.columns)
    out = pd.concat([w, st.astype(str)])
    return out.reindex(columns=pd.MultiIndex.from_tuples(
        [(dv, m) for dv in DVS for m in MODELS])).fillna("")


if __name__ == "__main__":
    main()

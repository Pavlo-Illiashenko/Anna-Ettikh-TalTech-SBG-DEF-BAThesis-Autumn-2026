"""
11.1. Baseline: the models and tests of record fixed in Docs/Anna's documents/Analysis plan.md,
on the TTM estimation samples.

What it does
    For each of ln EV/Sales, ln EV/EBITDA and ln P/E (10.2) it fits M1-M5 by OLS
    with sector fixed effects, the TTM timing dummies (end month May / July /
    August, June the base; rebuilt from quarters), and standard errors
    clustered by country (CR1), with t-statistics compared against t(G - 1):

      M1  firm controls (size, leverage, ROA, revenue growth)
      M2  + control of corruption, GDP growth, inflation
      M3  + ln GDP per capita                         H1 test of record
      M4  + disclosure index                          H2a test of record
      M5  firm controls + ln analysts + ln dispersion
          + country fixed effects (firms with >= 2 analysts)   H2b test of record

    Country variables are the 5-year means 2021-2025 (disclosure: 2019), as set
    in Analysis plan.md Deviation 3. The three tests of record also get a
    restricted wild cluster bootstrap p-value (Rademacher weights, 9,999 draws,
    fixed seed; Cameron, Gelbach & Miller 2008), which governs where it and the
    cluster p-value disagree. Each test is read by the rules of the plan.

    It also reports economic magnitudes: the change in the multiple, in %, for a
    move from the 25th to the 75th percentile of each variable of interest,
    exp(beta x IQR) - 1, in the model where that variable is read.

    The bootstrap is ported from the FY2025 pipeline (Scripts/0. Archive/
    09_estimate.py), where it was checked against statsmodels to six decimals.

Reads:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx   (sheets EV_Sales, EV_EBITDA, PE)

Produces:
    Output/11. Regressions/11.1. Baseline.xlsx
        01_tests_of_record   H1, H2a, H2b x ratio: coef, CI, cluster and bootstrap p, reading
        02_coefficients      variables of interest x (ratio, model): coef with stars (se)
        03_model_stats       ratio x model: n, clusters, R-squared
        04_all_terms         every coefficient of every model
        05_magnitudes        variable x ratio: IQR, effect of an IQR move in %
    Output/11. Regressions/11.1. Baseline raw.txt   (full software output, electronic appendix)
    Output/11. Regressions/11.1. Baseline log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.1. Baseline.py" [--draws N]
"""

import os
import sys
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrices

# numpy on macOS (Accelerate BLAS) raises spurious "encountered in matmul" warnings on
# ordinary products; every estimate is finite (checked in the FY2025 pipeline).
warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
# Wald tests over the country dummies in M5 have more constraints than clusters; none is used.
warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
OUT_DIR = "Output/11. Regressions"
OUT_XLSX = f"{OUT_DIR}/11.1. Baseline.xlsx"
OUT_RAW = f"{OUT_DIR}/11.1. Baseline raw.txt"
OUT_LOG = f"{OUT_DIR}/11.1. Baseline log.txt"

DVS = {"EV/Sales": "EV_Sales", "EV/EBITDA": "EV_EBITDA", "P/E": "PE"}
SEED = 20261116
DRAWS = 9999
CLUSTER = "iso3"

FIRM = "size + leverage + roa + growth + C(sector) + end_2026_05 + end_2026_07 + end_2026_08 + rebuilt"
MODELS = {
    "M1": FIRM,
    "M2": FIRM + " + corruption_avg5 + growth_avg5 + inflation_avg5",
    "M3": FIRM + " + corruption_avg5 + growth_avg5 + inflation_avg5 + ln_gdppc_avg5",
    "M4": FIRM + " + corruption_avg5 + growth_avg5 + inflation_avg5 + ln_gdppc_avg5 + disclosure_last",
    "M5": FIRM + " + ln_analysts + ln_dispersion + C(iso3)",
}
RECORD = {"H1": ("M3", "corruption_avg5"), "H2a": ("M4", "disclosure_last"), "H2b": ("M5", "ln_dispersion")}
INTEREST = ["corruption_avg5", "ln_gdppc_avg5", "growth_avg5", "inflation_avg5", "disclosure_last",
            "ln_dispersion", "ln_analysts", "size", "leverage", "roa", "growth",
            "end_2026_05", "end_2026_07", "end_2026_08", "rebuilt"]
MAGNITUDE = {"size": "M4", "leverage": "M4", "roa": "M4", "growth": "M4", "corruption_avg5": "M3",
             "ln_gdppc_avg5": "M3", "growth_avg5": "M4", "inflation_avg5": "M4", "disclosure_last": "M4",
             "ln_dispersion": "M5", "ln_analysts": "M5"}
H2B_BAND = 0.05

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def ols(formula, d):
    """OLS with CR1 country-clustered SEs and t(G - 1) inference."""
    y, X = dmatrices("ln_dv ~ " + formula, d, return_type="dataframe")
    codes = pd.factorize(d.loc[y.index, CLUSTER])[0]
    res = smf.ols("ln_dv ~ " + formula, d.loc[y.index]).fit(
        cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
    return res, y, X, codes


def wild_cluster_p(y, X, codes, term, draws, seed=SEED):
    """Restricted wild cluster bootstrap p-value for H0: beta[term] = 0, Rademacher
    weights, built from per-cluster blocks (ported from 09_estimate.py)."""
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
        V = c * XtX_inv @ (scores.T @ scores) @ XtX_inv
        return beta[j] / np.sqrt(V[j, j])

    b = XtX_inv @ Xv.T @ yv
    u = yv - Xv @ b
    S = np.vstack([Xv[codes == q].T @ u[codes == q] for q in range(G)])
    t_obs = t_stat(b, S)
    Xyr = np.vstack([Xv[codes == q].T @ yr[codes == q] for q in range(G)])
    Xur = np.vstack([Xv[codes == q].T @ ur[codes == q] for q in range(G)])
    XX = np.stack([Xv[codes == q].T @ Xv[codes == q] for q in range(G)])
    b0 = XtX_inv @ Xyr.sum(axis=0)
    a = Xur @ XtX_inv.T
    rng = np.random.default_rng(seed)
    t_star = np.empty(draws)
    for r in range(draws):
        w = rng.choice((-1.0, 1.0), size=G)
        beta = b0 + w @ a
        scores = Xyr + w[:, None] * Xur - np.einsum("gij,j->gi", XX, beta)
        t_star[r] = t_stat(beta, scores)
    return float(np.mean(np.abs(t_star) >= abs(t_obs))), float(t_obs)


def reading(h, b, p, lo, hi):
    """The rules in Analysis plan.md, 'How each hypothesis will be read'."""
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
    def cell(r):
        stars = "***" if r.p < .01 else "**" if r.p < .05 else "*" if r.p < .1 else ""
        return f"{r.coef:.3f}{stars} ({r.se:.3f})"
    w = long[long.term.isin(INTEREST)].assign(cell=lambda d: d.apply(cell, axis=1))
    w = w.pivot_table(index="term", columns=["dv", "model"], values="cell", aggfunc="first")
    w = w.reindex([t for t in INTEREST if t in w.index])
    st = stats.set_index(["dv", "model"])[["n", "clusters", "adj_r2"]].round(3).T
    st.columns = pd.MultiIndex.from_tuples(st.columns)
    out = pd.concat([w, st.astype(str)])
    return out.reindex(columns=pd.MultiIndex.from_tuples([(dv, m) for dv in DVS for m in MODELS])).fillna("")


def main():
    draws = int(sys.argv[sys.argv.index("--draws") + 1]) if "--draws" in sys.argv else DRAWS
    os.makedirs(OUT_DIR, exist_ok=True)
    long, stats, record, raw, mag, residual = [], [], [], [], [], []
    for dv, sheet in DVS.items():
        d = pd.read_excel(IN_XLSX, sheet_name=sheet)
        for m, rhs in MODELS.items():
            res, y, X, codes = ols(rhs, d)
            G = int(codes.max() + 1)
            assert res.df_resid_inference == G - 1, "inference is not on t(G-1)"
            ci = res.conf_int()
            for term in res.params.index:
                long.append({"dv": dv, "model": m, "term": term, "coef": res.params[term], "se": res.bse[term],
                             "t": res.tvalues[term], "p": res.pvalues[term],
                             "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1]})
            stats.append({"dv": dv, "model": m, "n": int(res.nobs), "clusters": G, "t_df": G - 1,
                          "r2": res.rsquared, "adj_r2": res.rsquared_adj})
            raw.append(f"{'=' * 78}\n{dv} - {m}\n{'=' * 78}\n{res.summary()}\n")
            for h, (hm, term) in RECORD.items():
                if hm != m:
                    continue
                p_wcb, _ = wild_cluster_p(y, X, codes, term, draws)
                b, lo, hi = res.params[term], ci.loc[term, 0], ci.loc[term, 1]
                record.append({"hypothesis": h, "dv": dv, "model": m, "term": term, "coef": b,
                               "se": res.bse[term], "t": res.tvalues[term], "p_cluster": res.pvalues[term],
                               "p_wild_bootstrap": p_wcb, "ci_low": lo, "ci_high": hi, "n": int(res.nobs),
                               "clusters": G, "reading": reading(h, b, p_wcb, lo, hi)})
            for var, vm in MAGNITUDE.items():
                if vm == m and var in res.params:
                    used = d.loc[y.index, var]
                    iqr = used.quantile(0.75) - used.quantile(0.25)
                    sd = used.std()
                    b, lo, hi = res.params[var], ci.loc[var, 0], ci.loc[var, 1]
                    mag.append({"dv": dv, "variable": var, "model": m, "coef": b, "p": res.pvalues[var], "sd": sd,
                                "effect_of_1sd_pct": 100 * (np.exp(b * sd) - 1),
                                "ci_low_1sd_pct": 100 * (np.exp(lo * sd) - 1),
                                "ci_high_1sd_pct": 100 * (np.exp(hi * sd) - 1),
                                "iqr": iqr, "effect_of_iqr_move_pct": 100 * (np.exp(b * iqr) - 1)})
        # Residualised corruption (Deviation 4): the part of corruption that income does not explain
        cty = d.groupby(CLUSTER)[["corruption_avg5", "ln_gdppc_avg5"]].first()
        slope, const = np.polyfit(cty["ln_gdppc_avg5"], cty["corruption_avg5"], 1)
        d["corruption_residual"] = d["corruption_avg5"] - const - slope * d["ln_gdppc_avg5"]
        r_country = cty["corruption_avg5"].corr(cty["ln_gdppc_avg5"])
        for m in ("M3", "M4"):
            res, y, X, codes = ols(MODELS[m].replace("corruption_avg5", "corruption_residual"), d)
            ci = res.conf_int()
            same = next(x for x in long if x["dv"] == dv and x["model"] == m and x["term"] == "corruption_avg5")
            assert abs(same["coef"] - res.params["corruption_residual"]) < 1e-8, "must equal the coefficient of corruption"
            residual.append({"dv": dv, "model": m, "countries": len(cty), "corr_corruption_gdp": r_country,
                             "share_of_corruption_explained_by_gdp": r_country ** 2,
                             "coef_residual": res.params["corruption_residual"],
                             "se": res.bse["corruption_residual"], "p": res.pvalues["corruption_residual"],
                             "ci_low": ci.loc["corruption_residual", 0], "ci_high": ci.loc["corruption_residual", 1],
                             "coef_ln_gdppc": res.params["ln_gdppc_avg5"], "se_ln_gdppc": res.bse["ln_gdppc_avg5"],
                             "p_ln_gdppc": res.pvalues["ln_gdppc_avg5"],
                             "coef_ln_gdppc_with_corruption": next(
                                 x["coef"] for x in long if x["dv"] == dv and x["model"] == m and x["term"] == "ln_gdppc_avg5")})
            raw.append(f"{'=' * 78}\n{dv} - {m} residual corruption\n{'=' * 78}\n{res.summary()}\n")
        log(f"{dv}: fitted M1-M5")

    long, stats, record, mag = pd.DataFrame(long), pd.DataFrame(stats), pd.DataFrame(record), pd.DataFrame(mag)
    wide = wide_table(long, stats)
    pd.set_option("display.width", 220)
    log(f"\nTESTS OF RECORD (wild cluster bootstrap, {draws} draws)")
    log(record[["hypothesis", "dv", "coef", "se", "p_cluster", "p_wild_bootstrap", "ci_low", "ci_high", "n",
                "clusters", "reading"]].round(4).to_string(index=False))
    log("\nEconomic size: % change in the multiple for a one-standard-deviation move [95% CI]:")
    cell = mag.apply(lambda x: f"{x.effect_of_1sd_pct:+.1f} [{x.ci_low_1sd_pct:+.1f}; {x.ci_high_1sd_pct:+.1f}]", axis=1)
    log(mag.assign(v=cell).pivot(index="variable", columns="dv", values="v").to_string())
    residual = pd.DataFrame(residual)
    log("\nResidualised corruption (same coefficient as corruption by construction; the GDP coefficient changes):")
    log(residual[["dv", "model", "corr_corruption_gdp", "coef_residual", "se", "p", "coef_ln_gdppc", "se_ln_gdppc",
                  "p_ln_gdppc", "coef_ln_gdppc_with_corruption"]].round(3).to_string(index=False))
    log("\nModel statistics:")
    log(stats.pivot(index="model", columns="dv", values="adj_r2").round(3).to_string())

    with pd.ExcelWriter(OUT_XLSX) as xl:
        record.round(4).to_excel(xl, sheet_name="01_tests_of_record", index=False)
        wide.to_excel(xl, sheet_name="02_coefficients")
        stats.round(4).to_excel(xl, sheet_name="03_model_stats", index=False)
        long.round(6).to_excel(xl, sheet_name="04_all_terms", index=False)
        mag.round(4).to_excel(xl, sheet_name="05_magnitudes", index=False)
        residual.round(4).to_excel(xl, sheet_name="06_residual_corruption", index=False)
    with open(OUT_RAW, "w", encoding="utf-8") as fh:
        fh.write("\n".join(raw))
    log(f"\nWrote: {OUT_XLSX}; {OUT_RAW}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

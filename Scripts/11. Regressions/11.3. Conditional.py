"""
11.3. Conditional: the three exploratory interaction tests fixed in
Docs/Anna's documents/Analysis plan.md, Deviation 2, on the TTM samples.

What it does
    Each test adds one product term to a model of 11.1:
      C1  M4 + control of corruption x disclosure index
      C2  M3 + ln analysts + control of corruption x ln analysts   (firms with >= 1 analyst)
      C3  M5 + ln dispersion x control of corruption               (main effect of corruption
                                                                    absorbed by country FE)
    Both variables are centred at their sample means before multiplying, so the
    main effects keep their meaning at the average. Every interaction gets the
    CR1 p-value and the restricted wild cluster bootstrap p-value (9,999 draws),
    which governs. None is a hypothesis: a significant one is described as a
    conditional association for future work. It also reports the slope of the
    first variable at the 10th and 90th percentile of the second.

Reads:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx   (sheets EV_Sales, EV_EBITDA, PE)

Produces:
    Output/11. Regressions/11.3. Conditional.xlsx
        01_summary   test x ratio: coef (se) n wcb
        02_long      one row per test and ratio
    Output/11. Regressions/11.3. Conditional raw.txt
    Output/11. Regressions/11.3. Conditional log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.3. Conditional.py"
"""

import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrices

warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
OUT_DIR = "Output/11. Regressions"
OUT_XLSX = f"{OUT_DIR}/11.3. Conditional.xlsx"
OUT_RAW = f"{OUT_DIR}/11.3. Conditional raw.txt"
OUT_LOG = f"{OUT_DIR}/11.3. Conditional log.txt"

DVS = {"EV/Sales": "EV_Sales", "EV/EBITDA": "EV_EBITDA", "P/E": "PE"}
SEED = 20261116
DRAWS = 9999
CLUSTER = "iso3"
FIRM = "size + leverage + roa + growth + C(sector) + end_2026_05 + end_2026_07 + end_2026_08 + rebuilt"
MODELS = {
    "M3": FIRM + " + corruption_avg5 + growth_avg5 + inflation_avg5 + ln_gdppc_avg5",
    "M4": FIRM + " + corruption_avg5 + growth_avg5 + inflation_avg5 + ln_gdppc_avg5 + disclosure_last",
    "M5": FIRM + " + ln_analysts + ln_dispersion + C(iso3)",
}
TESTS = {   # name: (base model, extra terms, a, b, label)
    "C1": ("M4", "", "corruption_avg5", "disclosure_last", "control of corruption x disclosure index"),
    "C2": ("M3", " + ln_analysts", "corruption_avg5", "ln_analysts", "control of corruption x ln analysts"),
    "C3": ("M5", "", "ln_dispersion", "corruption_avg5", "ln dispersion x control of corruption"),
}

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def ols(formula, d):
    y, X = dmatrices("ln_dv ~ " + formula, d, return_type="dataframe")
    codes = pd.factorize(d.loc[y.index, CLUSTER])[0]
    res = smf.ols("ln_dv ~ " + formula, d.loc[y.index]).fit(
        cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
    return res, y, X, codes


def wild_cluster_p(y, X, codes, term, draws=DRAWS, seed=SEED):
    """Restricted wild cluster bootstrap (Rademacher), ported from 09_estimate.py / 11.1."""
    Xv, yv = X.values, y.values.ravel()
    j = list(X.columns).index(term)
    n, k = Xv.shape
    G = codes.max() + 1
    XtX_inv = np.linalg.pinv(Xv.T @ Xv)
    Xr = np.delete(Xv, j, axis=1)
    yr = Xr @ np.linalg.lstsq(Xr, yv, rcond=None)[0]
    ur = yv - yr
    c = G / (G - 1) * (n - 1) / (n - k)

    def t_stat(beta, scores):
        V = c * XtX_inv @ (scores.T @ scores) @ XtX_inv
        return beta[j] / np.sqrt(V[j, j])

    b = XtX_inv @ Xv.T @ yv
    u = yv - Xv @ b
    t_obs = t_stat(b, np.vstack([Xv[codes == q].T @ u[codes == q] for q in range(G)]))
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
        t_star[r] = t_stat(beta, Xyr + w[:, None] * Xur - np.einsum("gij,j->gi", XX, beta))
    return float(np.mean(np.abs(t_star) >= abs(t_obs)))


def conditional(d, dv, name, raw):
    m, extra, a, b, label = TESTS[name]
    base = MODELS[m] + extra
    _, y0, _, _ = ols(base, d)
    e = d.loc[y0.index].copy()
    e["inter"] = (e[a] - e[a].mean()) * (e[b] - e[b].mean())
    res, y, X, codes = ols(base + " + inter", e)
    ci = res.conf_int()
    raw.append(f"{'=' * 78}\n{name} {dv}: {label}\n{'=' * 78}\n{res.summary()}\n")
    lo, hi = e[b].quantile([0.1, 0.9]) - e[b].mean()
    return {"test": name, "interaction": label, "dv": dv, "model": m, "coef": res.params["inter"],
            "se": res.bse["inter"], "p": res.pvalues["inter"], "p_wcb": wild_cluster_p(y, X, codes, "inter"),
            "ci_low": ci.loc["inter", 0], "ci_high": ci.loc["inter", 1],
            "main_a": res.params.get(a), "main_b": res.params.get(b),
            "slope_a_at_b_p10": res.params[a] + res.params["inter"] * lo,
            "slope_a_at_b_p90": res.params[a] + res.params["inter"] * hi,
            "n": int(res.nobs), "clusters": int(codes.max() + 1)}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows, raw = [], []
    for dv, sheet in DVS.items():
        d = pd.read_excel(IN_XLSX, sheet_name=sheet)
        for name in TESTS:
            rows.append(conditional(d, dv, name, raw))
        log(f"{dv}: done")
    r = pd.DataFrame(rows)
    wide = r.assign(cell=r.apply(
        lambda x: f"{x.coef:.3f}{'**' if x.p < .05 else '*' if x.p < .1 else ''} ({x.se:.3f}) n={x.n} "
                  f"wcb={x.p_wcb:.3f}", axis=1)).pivot_table(
        index=["test", "interaction"], columns="dv", values="cell", aggfunc="first")[list(DVS)]
    pd.set_option("display.width", 220)
    log("\n" + r[["test", "dv", "coef", "se", "p", "p_wcb", "n", "clusters"]].round(4).to_string(index=False))
    with pd.ExcelWriter(OUT_XLSX) as xl:
        wide.to_excel(xl, sheet_name="01_summary")
        r.round(4).to_excel(xl, sheet_name="02_long", index=False)
    with open(OUT_RAW, "w", encoding="utf-8") as fh:
        fh.write("\n".join(raw))
    log(f"\nWrote: {OUT_XLSX}; {OUT_RAW}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

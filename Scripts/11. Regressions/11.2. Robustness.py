"""
11.2. Robustness: the checks listed in Docs/Anna's documents/Analysis plan.md (and its
Deviations 1 and 3), each re-estimating the three tests of record.

What it does
    For every ratio it re-estimates H1 (M3, control of corruption), H2a (M4,
    disclosure) and H2b (M5, ln dispersion) under one change at a time:

    pre-registered
      multilevel        random country intercept, M3 and M4 (REML); with M3
                        this is also check 7 (GDP and a random intercept)
      min 10 / min 30   minimum firms per country of 10 or 30 instead of 20
      without China
      check 4 proxy     without firms whose price currency differs from their
                        statement currency (listing outside the reporting home;
                        Deviation 3)
      trimmed 1/99      ratio trimmed instead of winsorised
      financials        financial firms and REITs back in (out of every ratio since
                        Deviation 4)
      slices            developed / emerging markets only; each market group
                        left out; each sector alone (Deviation 1), with the wild
                        cluster bootstrap p-value because several have few clusters
    added with the TTM basis (Deviation 3)
      trimmed 3/97      (Lee & Ng 2009)
      price flags in    firms with a price-window flag reinserted
      macro last values corruption, GDP per capita, growth, inflation as last values
                        (with the wild cluster bootstrap: it moves H1 the most)
      volatility        volatility and market z-score added to the firm controls
      June only         firms whose twelve months end in June 2026
      without the US
      Taiwan included   macro controls dropped so that Taiwan (no World Bank
                        macro data) can enter: H1 and H2a in models with firm
                        controls and the institution variables only

    Inference: CR1 country clusters on t(G - 1), as in 11.1; slices also get the
    restricted wild cluster bootstrap (9,999 draws). Samples that change a rule
    are rebuilt from the firm table and the rule flags of 10.1 and winsorised
    within themselves, as in 10.2. Checks with fewer than MIN_CLUSTERS countries
    are skipped.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx        (sheet Firms)
    Output/10. Estimation sample/10.1. Sample rules.xlsx          (sheet Firms)
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx    (sheets EV_Sales, EV_EBITDA, PE)
    Input/10. Estimation sample/Sample rules.xlsx                 (sheets Rules, Settings, Markets)

Produces:
    Output/11. Regressions/11.2. Robustness.xlsx
        01_summary   check x (hypothesis, ratio): coef (se) n [wcb p]
        02_long      one row per check, hypothesis and ratio
    Output/11. Regressions/11.2. Robustness raw.txt
    Output/11. Regressions/11.2. Robustness log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.2. Robustness.py"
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
FIRM_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
FLAGS_XLSX = "Output/10. Estimation sample/10.1. Sample rules.xlsx"
SAMPLES_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
RULES_IN = "Input/10. Estimation sample/Sample rules.xlsx"
OUT_DIR = "Output/11. Regressions"
OUT_XLSX = f"{OUT_DIR}/11.2. Robustness.xlsx"
OUT_RAW = f"{OUT_DIR}/11.2. Robustness raw.txt"
OUT_LOG = f"{OUT_DIR}/11.2. Robustness log.txt"

DVS = {"EV/Sales": ("EV_Sales", "ev_sales"), "EV/EBITDA": ("EV_EBITDA", "ev_ebitda"), "P/E": ("PE", "pe")}
SEED = 20261116
DRAWS = 9999
MIN_CLUSTERS = 5
CLUSTER = "iso3"
TIMING = ["end_2026_05", "end_2026_07", "end_2026_08", "rebuilt"]
FIRM = "size + leverage + roa + growth + C(sector)"
COUNTRY5 = "corruption_avg5 + growth_avg5 + inflation_avg5"
MODELS = {
    "M3": f"{FIRM} + {COUNTRY5} + ln_gdppc_avg5",
    "M4": f"{FIRM} + {COUNTRY5} + ln_gdppc_avg5 + disclosure_last",
    "M5": f"{FIRM} + ln_analysts + ln_dispersion + C(iso3)",
}
RECORD = {"H1": ("M3", "corruption_avg5"), "H2a": ("M4", "disclosure_last"), "H2b": ("M5", "ln_dispersion")}
LAST = {"corruption_avg5": "corruption_last", "growth_avg5": "growth_last", "inflation_avg5": "inflation_last",
        "ln_gdppc_avg5": "ln_gdppc_last"}
WINSORISED = ["size", "leverage", "roa", "growth", "volatility", "risk_z"]
MARKETS_OUT = ["North America", "Japan", "Developed Europe", "Developed Asia-Pac"]

# ---------------------------------------------------------------------------
log_lines, raw = [], []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def with_timing(rhs, d):
    """Add the timing dummies that vary in this sample (a constant column would be collinear)."""
    terms = [t for t in TIMING if d[t].nunique() > 1]
    return rhs + "".join(f" + {t}" for t in terms)


def ols(rhs, d):
    f = "ln_dv ~ " + with_timing(rhs, d)
    y, X = dmatrices(f, d, return_type="dataframe")
    codes = pd.factorize(d.loc[y.index, CLUSTER])[0]
    res = smf.ols(f, d.loc[y.index]).fit(cov_type="cluster", cov_kwds={"groups": codes}, use_t=True)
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


def tests(d, dv, check, models=None, wcb=False, only=None):
    out = []
    models = models or MODELS
    for h, (m, term) in RECORD.items():
        if only and h not in only:
            continue
        if term not in models[m] and models is MODELS:
            continue
        sub = d if h != "H2b" else d[d["ln_dispersion"].notna()]
        if sub[CLUSTER].nunique() < MIN_CLUSTERS:
            continue
        res, y, X, codes = ols(models[m], sub)
        if term not in res.params:
            continue
        raw.append(f"{'=' * 78}\nROBUST {check} | {dv} | {h} ({m})\n{'=' * 78}\n{res.summary()}\n")
        ci = res.conf_int()
        r = {"check": check, "hypothesis": h, "dv": dv, "model": m, "coef": res.params[term],
             "se": res.bse[term], "p": res.pvalues[term], "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1],
             "n": int(res.nobs), "clusters": int(codes.max() + 1), "p_wcb": np.nan}
        if wcb:
            r["p_wcb"] = wild_cluster_p(y, X, codes, term)
        out.append(r)
    return out


def multilevel(d, dv):
    out = []
    for h in ("H1", "H2a"):
        m, term = RECORD[h]
        f = "ln_dv ~ " + with_timing(MODELS[m], d)
        for method in ("lbfgs", "powell", "cg", "nm"):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = smf.mixedlm(f, d, groups=d[CLUSTER]).fit(reml=True, method=method, maxiter=5000)
            if res.converged:
                break
        raw.append(f"{'=' * 78}\nMULTILEVEL {dv} - {m}\n{'=' * 78}\n{res.summary()}\n")
        ci = res.conf_int()
        out.append({"check": "multilevel (random country intercept)", "hypothesis": h, "dv": dv,
                    "model": f"{m} multilevel ({method}{'' if res.converged else ', NOT converged'})",
                    "coef": res.params[term], "se": res.bse[term], "p": res.pvalues[term],
                    "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1], "n": int(res.nobs),
                    "clusters": int(d[CLUSTER].nunique()), "p_wcb": np.nan})
    return out


def rebuild(firm, flags, ratio, q, min_firms=20, skip=(), r6_cols=None):
    """The one final sample with one rule changed: flags of 10.1 (minus `skip`), R6 optionally
    re-evaluated on other columns, R7 re-applied, every variable winsorised once on the rebuilt
    sample (as 10.2), then the firms that have the ratio."""
    ok = pd.Series(True, index=firm.index)
    for k in ("R3", "R0", "R1", "R4", "R5", "R6"):
        if k in skip:
            continue
        if k == "R6" and r6_cols is not None:
            ok &= firm[r6_cols].notna().all(axis=1)
        else:
            ok &= flags[f"pass_{k}"] == 1
    counts = firm.loc[ok, "iso3"].value_counts()
    ok &= firm["iso3"].map(counts).ge(min_firms)
    s = firm[ok].copy()
    for c in WINSORISED:
        s[c] = s[c].clip(s[c].quantile(q), s[c].quantile(1 - q))
    s = s[s[ratio] > 0].copy()
    s["ln_dv"] = np.log(s[ratio].clip(s[ratio].quantile(q), s[ratio].quantile(1 - q)))
    return s


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    firm = pd.read_excel(FIRM_XLSX, sheet_name="Firms")
    flags = pd.read_excel(FLAGS_XLSX, sheet_name="Firms").set_index("symbol").reindex(firm["symbol"])
    flags.index = firm.index
    settings = pd.read_excel(RULES_IN, sheet_name="Settings").set_index("setting")["value"]
    rules = pd.read_excel(RULES_IN, sheet_name="Rules").set_index("rule_id")
    markets = pd.read_excel(RULES_IN, sheet_name="Markets")
    q = float(settings["winsorise"])
    min_firms = int(rules.loc["R7", "value"])
    firm = firm.merge(markets[["iso2", "market", "development"]], on="iso2", how="left")
    firm.index = flags.index

    rows = []
    for dv, (sheet, ratio) in DVS.items():
        b = pd.read_excel(SAMPLES_XLSX, sheet_name=sheet)
        rows += tests(b, dv, "baseline")
        rows += multilevel(b, dv)
        for k in (10, 30):
            rows += tests(rebuild(firm, flags, ratio, q, min_firms=k), dv, f"min {k} firms per country")
        rows += tests(b[b["iso3"] != "CHN"], dv, "without China", wcb=True)
        rows += tests(b[b["iso3"] != "USA"], dv, "without the United States", wcb=True)
        rows += tests(b[b["diff_ccy"] == 0], dv, "without firms listed outside their reporting currency (check 4 proxy)")
        for lo_q, name in ((0.01, "trimmed 1/99 instead of winsorised"), (0.03, "trimmed 3/97 instead of winsorised")):
            lo, hi = b["ratio_raw"].quantile(lo_q), b["ratio_raw"].quantile(1 - lo_q)
            t = b[b["ratio_raw"].between(lo, hi)].copy()
            t["ln_dv"] = np.log(t["ratio_raw"])
            rows += tests(t, dv, name)
        check = rebuild(firm, flags, ratio, q, min_firms)
        assert len(check) == len(b) and abs(np.sort(check["ln_dv"]) - np.sort(b["ln_dv"])).max() < 1e-8, \
            "rebuild() does not reproduce the final sample"
        rows += tests(rebuild(firm, flags, ratio, q, min_firms, skip=("R3",)), dv, "financials and REITs included")
        rows += tests(rebuild(firm, flags, ratio, q, min_firms, skip=("R4",)), dv, "price-flagged firms included")
        last_models = {m: f for m, f in MODELS.items()}
        for a5, last in LAST.items():
            last_models = {m: f.replace(a5, last) for m, f in last_models.items()}
        last_rec = {"H1": ("M3", "corruption_last"), "H2a": ("M4", "disclosure_last")}
        for h, (m, term) in last_rec.items():
            res, y, X, codes = ols(last_models[m], b)
            ci = res.conf_int()
            raw.append(f"{'=' * 78}\nROBUST macro last values | {dv} | {h} ({m})\n{'=' * 78}\n{res.summary()}\n")
            rows.append({"check": "macro variables as last values", "hypothesis": h, "dv": dv, "model": m,
                         "coef": res.params[term], "se": res.bse[term], "p": res.pvalues[term],
                         "ci_low": ci.loc[term, 0], "ci_high": ci.loc[term, 1], "n": int(res.nobs),
                         "clusters": int(codes.max() + 1), "p_wcb": wild_cluster_p(y, X, codes, term)})
        vol_models = {m: f.replace("growth + C(sector)", "growth + volatility + risk_z + C(sector)")
                      for m, f in MODELS.items()}
        rows += tests(b.dropna(subset=["volatility", "risk_z"]), dv, "volatility and market z-score added",
                      models=vol_models)
        june = b[(b["end_2026_05"] == 0) & (b["end_2026_07"] == 0) & (b["end_2026_08"] == 0)]
        rows += tests(june, dv, "June-ending firms only")
        tw = rebuild(firm, flags, ratio, q, min_firms, r6_cols=["corruption_avg5", "disclosure_last"])
        tw_models = {"M3": f"{FIRM} + corruption_avg5", "M4": f"{FIRM} + corruption_avg5 + disclosure_last",
                     "M5": MODELS["M5"]}
        rows += tests(tw, dv, "Taiwan included, no macro controls", models=tw_models, only=("H1", "H2a"))
        for name, keep in [("developed markets only", b["development"] == "developed"),
                           ("emerging markets only", b["development"] == "emerging")] + \
                [(f"without {mk}", b["market"] != mk) for mk in MARKETS_OUT] + \
                [(f"sector: {s}", b["sector"] == s) for s in sorted(b["sector"].unique())]:
            rows += tests(b[keep], dv, name, wcb=True)
        log(f"{dv}: done")

    r = pd.DataFrame(rows)
    order = list(dict.fromkeys(r["check"]))
    wide = r.assign(cell=r.apply(
        lambda x: f"{x.coef:.3f}{'**' if x.p < .05 else '*' if x.p < .1 else ''} ({x.se:.3f}) n={x.n}"
                  + (f" wcb={x.p_wcb:.3f}" if pd.notna(x.p_wcb) else ""), axis=1)).pivot_table(
        index="check", columns=["hypothesis", "dv"], values="cell", aggfunc="first").reindex(order)

    pd.set_option("display.width", 250)
    for h in RECORD:
        log(f"\n{h}: coefficient (cluster p) by check")
        t = r[r.hypothesis == h].assign(v=lambda x: x.apply(lambda y: f"{y.coef:+.3f} ({y.p:.2f})", axis=1))
        log(t.pivot_table(index="check", columns="dv", values="v", aggfunc="first").reindex(order)
            .dropna(how="all").to_string())
    sig = r[(r.p < 0.05) & (r.check != "baseline")]
    log(f"\nEstimates with cluster p < 0.05 (excluding baseline): {len(sig)} of {len(r[r.check != 'baseline'])}")
    if r["p_wcb"].notna().any():
        log(f"Estimates with a wild bootstrap p < 0.05: {int((r['p_wcb'] < 0.05).sum())} of {int(r['p_wcb'].notna().sum())}")
        log(r[r["p_wcb"] < 0.05][["check", "hypothesis", "dv", "coef", "p", "p_wcb"]].round(3).to_string(index=False))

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

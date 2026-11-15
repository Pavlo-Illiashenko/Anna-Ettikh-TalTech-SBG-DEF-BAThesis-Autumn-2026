"""
11.4. Matching: compare firms in cleaner and more corrupt countries after making
them alike on observable firm characteristics (entropy balancing).

What it does
    Country groups contain different kinds of firms, even within sectors
    (meeting of 5 November 2026, section 16). As an illustrative check, not a
    test of record (Analysis plan.md, Deviation 3), this step:

      1. splits each ratio's estimation sample (10.2) into 'treated' firms, in
         countries whose control of corruption (5-year mean) is above the median
         of the sample's countries, and 'control' firms, in the other countries;
      2. reweights the control firms by entropy balancing (Hainmueller 2012) so
         that their weighted means of size, leverage, ROA, revenue growth and
         every sector share equal the treated means exactly (first moments);
         the weights come from the convex dual, solved with scipy (BFGS);
      3. reports balance before and after (standardised differences, treated SD);
      4. if every standardised difference after weighting is below 0.1, fits a
         weighted OLS of the log ratio on the treated dummy with the same firm
         controls and sector fixed effects (doubly robust), standard errors
         clustered by country.
    The treated coefficient is the average log difference in the multiple
    between firms in cleaner countries and comparable firms in more corrupt ones
    (an ATT-type contrast). With ~31 countries, it is a country-level contrast
    and is read as illustrative.

Reads:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx   (sheets EV_Sales, EV_EBITDA, PE)

Produces:
    Output/11. Regressions/11.4. Matching.xlsx
        Balance   ratio x covariate: treated mean, control mean before/after, std. differences
        Results   ratio: firms, countries, coefficient, se, p, % difference, balance passed
    Output/11. Regressions/11.4. Matching log.txt

Run from the project folder:  python "Scripts/11. Regressions/11.4. Matching.py"
"""

import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.optimize import minimize

warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
OUT_DIR = "Output/11. Regressions"
OUT_XLSX = f"{OUT_DIR}/11.4. Matching.xlsx"
OUT_LOG = f"{OUT_DIR}/11.4. Matching log.txt"

DVS = {"EV/Sales": "EV_Sales", "EV/EBITDA": "EV_EBITDA", "P/E": "PE"}
COVARIATES = ["size", "leverage", "roa", "growth"]
BALANCE_OK = 0.1
FORMULA = "ln_dv ~ treated + size + leverage + roa + growth + C(sector)"

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def entropy_weights(C, target):
    """Weights on the rows of C whose weighted mean equals target (Hainmueller 2012, uniform base)."""
    mu, sd = C.mean(axis=0), C.std(axis=0)
    sd[sd == 0] = 1
    Z, t = (C - mu) / sd, (target - mu) / sd

    def dual(lam):
        s = Z @ lam
        m = s.max()
        return m + np.log(np.exp(s - m).sum()) - lam @ t

    def grad(lam):
        s = Z @ lam
        w = np.exp(s - s.max())
        w /= w.sum()
        return Z.T @ w - t

    res = minimize(dual, np.zeros(Z.shape[1]), jac=grad, method="BFGS", options={"gtol": 1e-10, "maxiter": 5000})
    s = Z @ res.x
    w = np.exp(s - s.max())
    return w / w.sum(), bool(res.success)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bal_rows, res_rows = [], []
    for dv, sheet in DVS.items():
        d = pd.read_excel(IN_XLSX, sheet_name=sheet)
        country = d.groupby("iso3")["corruption_avg5"].first()
        cut = country.median()
        d["treated"] = (d["corruption_avg5"] > cut).astype(int)
        sectors = pd.get_dummies(d["sector"], prefix="sector", dtype=float)
        X = pd.concat([d[COVARIATES], sectors], axis=1)
        t, c = d["treated"] == 1, d["treated"] == 0
        w, ok = entropy_weights(X[c].values, X[t].values.mean(axis=0))
        mean_t, sd_t = X[t].mean(), X[t].std().replace(0, 1)
        mean_c_before = X[c].mean()
        mean_c_after = pd.Series(w @ X[c].values, index=X.columns)
        std_before = (mean_t - mean_c_before) / sd_t
        std_after = (mean_t - mean_c_after) / sd_t
        for col in X.columns:
            bal_rows.append({"dv": dv, "covariate": col, "treated_mean": mean_t[col],
                             "control_mean_before": mean_c_before[col], "control_mean_after": mean_c_after[col],
                             "std_diff_before": std_before[col], "std_diff_after": std_after[col]})
        # Balance is the criterion; BFGS can stop with a precision-loss flag after the
        # moments already match to many decimals, so its flag is recorded, not used.
        passed = float(std_after.abs().max()) < BALANCE_OK
        d["w"] = np.where(t, 1.0, 0.0)
        d.loc[c, "w"] = w * c.sum()          # scale so the control weights sum to the control count
        row = {"dv": dv, "firms_treated": int(t.sum()), "firms_control": int(c.sum()),
               "countries_treated": int(d.loc[t, "iso3"].nunique()),
               "countries_control": int(d.loc[c, "iso3"].nunique()), "corruption_cut": cut,
               "max_abs_std_diff_before": float(std_before.abs().max()),
               "max_abs_std_diff_after": float(std_after.abs().max()), "optimiser_converged": ok,
               "balance_passed": passed, "effective_control_n": float(1 / (w ** 2).sum())}
        if passed:
            codes = pd.factorize(d["iso3"])[0]
            fit = smf.wls(FORMULA, d, weights=d["w"]).fit(cov_type="cluster", cov_kwds={"groups": codes},
                                                        use_t=True)
            raw_gap = d.loc[t, "ln_dv"].mean() - d.loc[c, "ln_dv"].mean()
            row.update({"coef_treated": fit.params["treated"], "se": fit.bse["treated"],
                        "p": fit.pvalues["treated"], "pct_difference": 100 * (np.exp(fit.params["treated"]) - 1),
                        "raw_log_gap_unweighted": raw_gap, "clusters": int(codes.max() + 1)})
        res_rows.append(row)
        log(f"{dv}: treated {row['firms_treated']:,} firms / {row['countries_treated']} countries, control "
            f"{row['firms_control']:,} / {row['countries_control']}; max |std diff| "
            f"{row['max_abs_std_diff_before']:.3f} -> {row['max_abs_std_diff_after']:.4f}; balance "
            f"{'passed' if passed else 'FAILED'}"
            + (f"; treated coef {row['coef_treated']:+.3f} (se {row['se']:.3f}, p {row['p']:.3f}), "
               f"{row['pct_difference']:+.1f}%" if passed else ""))

    with pd.ExcelWriter(OUT_XLSX) as w:
        pd.DataFrame(bal_rows).round(4).to_excel(w, sheet_name="Balance", index=False)
        pd.DataFrame(res_rows).round(4).to_excel(w, sheet_name="Results", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

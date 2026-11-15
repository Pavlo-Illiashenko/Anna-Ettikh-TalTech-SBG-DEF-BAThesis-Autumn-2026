"""Step 11 - exploratory conditional tests (ANALYSIS_PLAN.md, Deviation 2).

The supervisor read corruption as a sign of an unreliable information environment and
noted that its link with valuation is "probably conditional on other factors". Three
interactions test that, none of them a hypothesis:

  C1  M4 + corruption x disclosure index    does the statutory regime matter more
                                            where reported information is unreliable?
  C2  M3 + ln analysts + corruption x ln analysts
                                            does analyst information production
                                            offset an unreliable environment?
  C3  M5 + ln dispersion x corruption       is disagreement priced differently where
                                            information is unreliable? (country fixed
                                            effects absorb corruption's main effect)

Each product is of variables centred at the means of the model's own estimation
sample, so the main effects are read at the average of the other variable. Inference
as in 09_estimate.py: CR1 country-clustered on t(G - 1), plus the restricted wild
cluster bootstrap for the interaction term, which governs.

Writes output/results_conditional.xlsx and output/conditional_raw.txt.

Usage: 11_conditional.py
"""
import importlib
import pandas as pd
import config

est = importlib.import_module("09_estimate")       # also installs its warning filters

DRAWS = 9999
TESTS = {   # name: (base model, extra terms, a, b, label)
    "C1": ("M4", "", "control_of_corruption", "disclosure_index",
           "control of corruption x disclosure index"),
    "C2": ("M3", " + ln_analysts", "control_of_corruption", "ln_analysts",
           "control of corruption x ln analysts"),
    "C3": ("M5", "", "ln_dispersion", "control_of_corruption",
           "ln dispersion x control of corruption"),
}


def conditional(d, dv, name, raw):
    m, extra, a, b, label = TESTS[name]
    base = est.MODELS[m] + extra
    _, y0, _, _ = est.ols(base, d)                   # the base model's estimation sample
    e = d.loc[y0.index].copy()
    e["inter"] = (e[a] - e[a].mean()) * (e[b] - e[b].mean())
    res, y, X, codes = est.ols(base + " + inter", e)
    p_wcb, _ = est.wild_cluster_p(y, X, codes, "inter", DRAWS)
    ci = res.conf_int()
    raw.append(f"{'=' * 78}\n{name} {dv}: {label}\n{'=' * 78}\n{res.summary()}\n")
    # The slope of a where b sits at its 10th and 90th percentile (firm-weighted),
    # i.e. beta_a + beta_inter * (b_q - mean b). In C3, a's main effect is the slope.
    lo, hi = e[b].quantile([0.1, 0.9]) - e[b].mean()
    return {"test": name, "interaction": label, "dv": dv, "model": m,
            "coef": res.params["inter"], "se": res.bse["inter"], "p": res.pvalues["inter"],
            "p_wcb": p_wcb, "ci_low": ci.loc["inter", 0], "ci_high": ci.loc["inter", 1],
            f"main {a}": res.params.get(a), f"main {b}": res.params.get(b),
            "slope of a at b p10": res.params[a] + res.params["inter"] * lo,
            "slope of a at b p90": res.params[a] + res.params["inter"] * hi,
            "b p10": e[b].quantile(0.1), "b p90": e[b].quantile(0.9),
            "n": int(res.nobs), "clusters": int(codes.max() + 1)}


def main():
    s = pd.read_csv(config.OUTPUT_DIR / "analysis_sample.csv", low_memory=False)
    rows, raw = [], []
    for dv in est.DVS:
        d = est.frame(s, dv)
        for name in TESTS:
            rows.append(conditional(d, dv, name, raw))
        print(f"{dv}: done")

    r = pd.DataFrame(rows)
    wide = r.assign(cell=r.apply(
        lambda x: f"{x.coef:.3f}{'**' if x.p < .05 else '*' if x.p < .1 else ''} "
                  f"({x.se:.3f}) n={x.n} wcb={x.p_wcb:.3f}", axis=1)).pivot_table(
        index=["test", "interaction"], columns="dv", values="cell", aggfunc="first"
    )[list(est.DVS)]
    with pd.ExcelWriter(config.OUTPUT_DIR / "results_conditional.xlsx") as xl:
        wide.to_excel(xl, sheet_name="01_summary")
        r.round(4).to_excel(xl, sheet_name="02_long", index=False)
    (config.OUTPUT_DIR / "conditional_raw.txt").write_text("\n".join(raw))

    pd.set_option("display.width", 250)
    print(r[["test", "dv", "coef", "se", "p", "p_wcb", "n", "clusters"]].round(4).to_string())
    print("\nwrote results_conditional.xlsx and conditional_raw.txt")


if __name__ == "__main__":
    main()

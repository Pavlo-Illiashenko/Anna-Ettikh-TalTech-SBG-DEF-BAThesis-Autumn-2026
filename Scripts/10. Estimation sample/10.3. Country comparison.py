"""
10.3. Country comparison: how differently countries are valued, and how much of
it is left once the kind of firm is held equal.

What it does
    Raw country medians are not a comparison between countries, because countries
    hold different kinds of firms. On the final winsorised sample (10.2) this
    step gives three measures per country and ratio, side by side:

      raw median          of the firms in the country
      reweighted median   the same, with the country's firms weighted so that its
                          sector mix equals the sector mix of the whole final
                          sample. A sector the country does not have cannot be
                          weighted: the weights of its other sectors are scaled up
                          (sheet Countries, column sectors_missing)
      adjusted gap        ln ratio = country dummies (US omitted) + sector + size,
                          leverage, ROA, growth + timing dummies; the country
                          coefficient as exp(b) - 1, in percent

    Intervals of the gaps use heteroskedasticity-robust (HC1) errors. Country-
    clustered errors are shown next to them but not used: a country dummy is
    constant within its own cluster, the residuals of that cluster sum to zero,
    and the clustered variance is artificially small (Analysis plan, Deviation 4).

    The regression cannot contain a country-level variable, because the country
    dummies absorb them. It describes the country effects; M2-M4 of step 11.1
    try to explain them.

    It also fits the gaps in steps (country only, + sector, + firm controls) to
    show how much of the differences each step removes, the same-sector
    comparison across countries, and simple country-level correlations.

    Last, it links the country effects to the country variables (Analysis plan,
    Deviation 5): the share of the R-squared added by country dummies that the five
    country variables of M4 reach on their own, for all countries and without China
    and the United States, and the gap to US firms that remains after M4 (the
    difference of the mean residuals, as exp(d) - 1). A description of the fit. The
    spread of the gaps before and after M4 is given twice: weighted by firms and
    counting each country once, because M4 is fitted on firms and therefore fits the
    countries with many firms best.

Reads:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx
        (sheets Sample, EV_Sales, EV_EBITDA, PE)

Produces:
    Output/10. Estimation sample/10.3. Country comparison.xlsx
        Countries         ratio x country: firms, raw and reweighted median, adjusted gap, CI
        Steps             ratio x step: spread of the country gaps and R-squared
        Country x sector  ratio x country x sector: firms, median, relative to the sector median
        Sectors           ratio x sector: firms, median
        Correlations      ratio: gaps vs country variables, one observation per country
        Explained         ratio x sample: R-squared of the three models, share of the country part
        Spread            ratio: spread of the gaps before and after M4, two ways of counting
        Remaining gaps    ratio x country: adjusted gap and gap that remains after M4
        Summary
    Output/10. Estimation sample/10.3. Country comparison raw.txt
    Output/10. Estimation sample/10.3. Country comparison log.txt

Run from the project folder:  python "Scripts/10. Estimation sample/10.3. Country comparison.py"
"""

import os
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")
warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/10. Estimation sample/10.2. Winsorise and transform.xlsx"
OUT_DIR = "Output/10. Estimation sample"
OUT_XLSX = f"{OUT_DIR}/10.3. Country comparison.xlsx"
OUT_RAW = f"{OUT_DIR}/10.3. Country comparison raw.txt"
OUT_LOG = f"{OUT_DIR}/10.3. Country comparison log.txt"

RATIOS = {"EV_Sales": "EV/Sales", "EV_EBITDA": "EV/EBITDA", "PE": "P/E"}
BASE = "USA"
MIN_CELL = 10            # smallest country x sector cell that gets a median
COUNTRY = f"C(iso3, Treatment('{BASE}'))"
FIRM = "size + leverage + roa + growth + end_2026_05 + end_2026_07 + end_2026_08 + rebuilt"
STEPS = {"country only": COUNTRY, "+ sector": f"{COUNTRY} + C(sector)",
         "+ sector and firm controls": f"{COUNTRY} + C(sector) + {FIRM}"}
M4_COUNTRY = "corruption_avg5 + ln_gdppc_avg5 + growth_avg5 + inflation_avg5 + disclosure_last"
COUNTRY_VARS = {"corruption_avg5": "control of corruption", "ln_gdppc_avg5": "ln GDP per capita",
                "growth_avg5": "GDP growth", "inflation_avg5": "inflation", "disclosure_last": "disclosure index"}

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def weighted_median(x, w):
    """Smallest value at which the cumulative weight reaches half; the mean of the two middle
    values when it is reached exactly (so equal weights give the ordinary median)."""
    i = np.argsort(x, kind="stable")
    x, c = np.asarray(x, float)[i], np.cumsum(np.asarray(w, float)[i])
    half = c[-1] / 2
    k = int(np.searchsorted(c, half - 1e-12 * c[-1]))
    return (x[k] + x[k + 1]) / 2 if abs(c[k] - half) < 1e-9 * c[-1] else x[k]


def main():
    sample = pd.read_excel(IN_XLSX, sheet_name="Sample")
    mix = sample["sector"].value_counts(normalize=True)
    log(f"Final sample: {len(sample):,} firms, {sample['iso3'].nunique()} countries; common sector mix: "
        + ", ".join(f"{k} {v:.1%}" for k, v in mix.items()))

    rows, steps, cells, sectors, corrs, raw, explained, remaining = [], [], [], [], [], [], [], []
    for sheet, label in RATIOS.items():
        d = pd.read_excel(IN_XLSX, sheet_name=sheet)
        fits = {}
        for step, rhs in STEPS.items():
            model = smf.ols(f"ln_dv ~ {rhs}", d)
            fits[step] = model.fit(cov_type="HC1")
        full = fits["+ sector and firm controls"]
        clustered = smf.ols(f"ln_dv ~ {STEPS['+ sector and firm controls']}", d).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(d["iso3"])[0]})
        raw.append(f"{'=' * 78}\nCOUNTRY GAPS {label}\n{'=' * 78}\n{full.summary()}\n")
        ci = full.conf_int()
        sec_med = d.groupby("sector")["ratio_w"].median()

        assert abs(weighted_median(d["ratio_w"], np.ones(len(d))) - d["ratio_w"].median()) < 1e-9
        for (iso, name), g in d.groupby(["iso3", "country"]):
            own = g["sector"].value_counts(normalize=True)
            row = {"ratio": label, "iso3": iso, "country": name, "firms": len(g),
                   "raw_median": g["ratio_w"].median(),
                   "reweighted_median": weighted_median(g["ratio_w"], g["sector"].map(mix) / g["sector"].map(own)),
                   "sectors_missing": int(len(mix) - len(own)), "share_of_mix_missing": 1 - mix[own.index].sum()}
            term = f"{COUNTRY}[T.{iso}]"
            for step, res in fits.items():
                row[f"gap_pct {step}"] = 0.0 if iso == BASE else 100 * (np.exp(res.params[term]) - 1)
            row.update({"coef": 0.0, "se_robust": np.nan, "se_clustered_not_used": np.nan, "p": np.nan,
                        "gap_ci_low": np.nan, "gap_ci_high": np.nan} if iso == BASE else
                       {"coef": full.params[term], "se_robust": full.bse[term],
                        "se_clustered_not_used": clustered.bse[term], "p": full.pvalues[term],
                        "gap_ci_low": 100 * (np.exp(ci.loc[term, 0]) - 1),
                        "gap_ci_high": 100 * (np.exp(ci.loc[term, 1]) - 1)})
            row.update({v: g[v].iloc[0] for v in COUNTRY_VARS})
            rows.append(row)

        t = pd.DataFrame([r for r in rows if r["ratio"] == label])
        for step, res in fits.items():
            coefs = np.array([0.0 if i == BASE else res.params[f"{COUNTRY}[T.{i}]"] for i in t["iso3"]])
            steps.append({"ratio": label, "step": step, "r2": res.rsquared, "adj_r2": res.rsquared_adj,
                          "sd_of_country_effects": coefs.std(ddof=1),
                          "countries_below_us": int((coefs < 0).sum()),
                          "median_gap_pct": 100 * (np.exp(np.median(coefs[t["iso3"] != BASE])) - 1)})
        only_sector = smf.ols("ln_dv ~ C(sector)", d).fit()
        no_country = smf.ols(f"ln_dv ~ C(sector) + {FIRM}", d).fit()
        steps.append({"ratio": label, "step": "sector only", "r2": only_sector.rsquared,
                      "adj_r2": only_sector.rsquared_adj})
        steps.append({"ratio": label, "step": "sector and firm controls, no country", "r2": no_country.rsquared,
                      "adj_r2": no_country.rsquared_adj})
        for v, name in COUNTRY_VARS.items():
            corrs.append({"ratio": label, "variable": name, "countries": len(t), "r_with_gap": t["coef"].corr(t[v])})

        for name, drop in (("all countries", []), ("without China and the United States", ["CHN", "USA"])):
            x = d[~d["iso3"].isin(drop)]
            timing = [v for v in ("end_2026_05", "end_2026_07", "end_2026_08", "rebuilt") if x[v].nunique() > 1]
            firm = "size + leverage + roa + growth + C(sector) + " + " + ".join(timing)
            r_firm = smf.ols(f"ln_dv ~ {firm}", x).fit().rsquared
            m4 = smf.ols(f"ln_dv ~ {firm} + {M4_COUNTRY}", x).fit()
            r_all = smf.ols(f"ln_dv ~ {firm} + C(iso3)", x).fit().rsquared
            explained.append({"ratio": label, "sample": name, "firms": len(x), "countries": x["iso3"].nunique(),
                              "r2_firm_and_sector": r_firm, "r2_plus_country_variables": m4.rsquared,
                              "r2_plus_country_dummies": r_all, "country_part_of_r2": r_all - r_firm,
                              "share_reached_by_country_variables_pct": 100 * (m4.rsquared - r_firm) / (r_all - r_firm)})
            if not drop:
                left = m4.resid.groupby(x["iso3"]).mean()
                for iso in t["iso3"]:
                    remaining.append({"ratio": label, "iso3": iso, "country": t.set_index("iso3").loc[iso, "country"],
                                      "gap_pct": 100 * (np.exp(t.set_index("iso3").loc[iso, "coef"]) - 1),
                                      "remaining_gap_pct": 100 * (np.exp(left[iso] - left[BASE]) - 1)})

        for s, g in d.groupby("sector"):
            sectors.append({"ratio": label, "sector": s, "firms": len(g), "median": g["ratio_w"].median()})
        for (iso, name, s), g in d.groupby(["iso3", "country", "sector"]):
            if len(g) >= MIN_CELL:
                cells.append({"ratio": label, "iso3": iso, "country": name, "sector": s, "firms": len(g),
                              "median": g["ratio_w"].median(), "relative_to_sector": g["ratio_w"].median() / sec_med[s]})

    out = pd.DataFrame(rows).sort_values(["ratio", "coef"])
    steps, cells, sectors, corrs, explained, remaining = (
        pd.DataFrame(x) for x in (steps, cells, sectors, corrs, explained, remaining))
    us = out[out["iso3"] == BASE].set_index("ratio")["raw_median"]
    usr = out[out["iso3"] == BASE].set_index("ratio")["reweighted_median"]
    out["raw_vs_us_pct"] = 100 * (out["raw_median"] / out["ratio"].map(us) - 1)
    out["reweighted_vs_us_pct"] = 100 * (out["reweighted_median"] / out["ratio"].map(usr) - 1)

    pd.set_option("display.width", 250)
    for label in RATIOS.values():
        log(f"\n{label}: raw median, sector-reweighted median, adjusted gap to the US in % [95% CI, robust]")
        log(out[out["ratio"] == label][["country", "firms", "raw_median", "reweighted_median", "raw_vs_us_pct",
                                        "reweighted_vs_us_pct", "gap_pct + sector and firm controls", "gap_ci_low",
                                        "gap_ci_high", "se_robust", "se_clustered_not_used", "sectors_missing"]]
            .round(2).to_string(index=False))
    log("\nCountry effects step by step:")
    log(steps.round(3).to_string(index=False))
    log("\nGaps and country variables, one observation per country (correlation):")
    log(corrs.pivot(index="variable", columns="ratio", values="r_with_gap").round(2).to_string())
    spread = []
    n_firms = out.set_index(["ratio", "iso3"])["firms"]
    for label, g in remaining.groupby("ratio", sort=False):
        a, b = np.log(1 + g["gap_pct"] / 100), np.log(1 + g["remaining_gap_pct"] / 100)
        w = g["iso3"].map(n_firms[label]).to_numpy(float)

        def weighted_sd(v):
            return float(np.sqrt(np.average((v - np.average(v, weights=w)) ** 2, weights=w)))
        other = (g["iso3"] != BASE).to_numpy()
        one = smf.ols(f"coef ~ {M4_COUNTRY}", out[out["ratio"] == label]).fit()
        spread.append({"ratio": label, "sd_by_firms_before": weighted_sd(a), "sd_by_firms_after": weighted_sd(b),
                       "sd_each_country_once_before": a.std(), "sd_each_country_once_after": b.std(),
                       "countries_closer_to_us": int((b.abs() < a.abs())[other].sum()), "countries": int(other.sum()),
                       "r2_one_observation_per_country": one.rsquared, "adj_r2_one_observation_per_country": one.rsquared_adj})
    spread = pd.DataFrame(spread)
    log("\nSpread of the country gaps (logs) before and after the country variables of M4:")
    log(spread.round(3).T.to_string(header=False))
    log("\nHow much of the country part of R-squared the five country variables reach:")
    log(explained.round(3).to_string(index=False))
    log("\nGap to US firms in %, before and after the country variables of M4:")
    log(remaining.pivot(index="country", columns="ratio", values=["gap_pct", "remaining_gap_pct"]).round(0).to_string())
    log(f"\nRobust vs clustered error of the gaps: the clustered error is on average "
        f"{(out['se_clustered_not_used'] / out['se_robust']).mean():.2f} times the robust one")

    with pd.ExcelWriter(OUT_XLSX) as xl:
        out.round(5).to_excel(xl, sheet_name="Countries", index=False)
        steps.round(4).to_excel(xl, sheet_name="Steps", index=False)
        cells.round(4).to_excel(xl, sheet_name="Country x sector", index=False)
        sectors.round(4).to_excel(xl, sheet_name="Sectors", index=False)
        corrs.round(4).to_excel(xl, sheet_name="Correlations", index=False)
        explained.round(5).to_excel(xl, sheet_name="Explained", index=False)
        spread.round(5).to_excel(xl, sheet_name="Spread", index=False)
        remaining.round(3).to_excel(xl, sheet_name="Remaining gaps", index=False)
        steps[steps["step"] == "+ sector and firm controls"].round(4).to_excel(xl, sheet_name="Summary", index=False)
    with open(OUT_RAW, "w", encoding="utf-8") as fh:
        fh.write("\n".join(raw))
    log(f"\nWrote: {OUT_XLSX}; {OUT_RAW}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

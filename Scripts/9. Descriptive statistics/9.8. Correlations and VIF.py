"""
9.8. Correlations and VIF: how strongly the candidate explanatory variables
move together, before any specification is chosen.

What it does
    On tier 3 of 9.1 for EV/Sales (the largest provisional model-eligible
    sample of the two EV ratios), it reports:

    1. Pearson correlations of the candidate firm-level and country-level
       variables (country variables vary only between countries, so their
       correlations are dominated by the large countries; the country-level
       sheet repeats them with one row per country).

    2. Variance inflation factors for three candidate sets of regressors that
       differ only in the time window of the country variables (last value,
       5-year average, 10-year average). The firm set (size, leverage, ROA,
       growth, volatility) and the institution variables (control of
       corruption, disclosure) are the same in all three. A VIF above 5 is
       flagged; it is a warning to read, not a rule.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.8. Correlations and VIF.xlsx
        Firm-level correlations     variables x variables (firms)
        Country-level correlations  country variables, one row per country
        VIF                         variable x candidate set
    Output/9. Descriptive statistics/9.8. Correlations and VIF log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.8. Correlations and VIF.py"
"""

import os

import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.8. Correlations and VIF.xlsx"
OUT_LOG = f"{OUT_DIR}/9.8. Correlations and VIF log.txt"

SAMPLE = "tier3_ev_sales"
FIRM = ["size", "leverage", "roa", "growth", "volatility", "ln_analysts"]
INSTITUTIONS = ["corruption_avg5", "disclosure_last"]
MACRO_SETS = {
    "last value": ["ln_gdppc_last", "growth_last", "inflation_last"],
    "5-year average": ["ln_gdppc_avg5", "growth_avg5", "inflation_avg5"],
    "10-year average": ["ln_gdppc_avg10", "growth_avg10", "inflation_avg10"],
}
CORR_VARS = FIRM + INSTITUTIONS + ["corruption_last", "disclosure_avg5"] + MACRO_SETS["5-year average"] + \
    MACRO_SETS["last value"] + ["gdppc_vol10", "growth_vol10", "inflation_vol10"]
COUNTRY_VARS = ["corruption_avg5", "corruption_last", "disclosure_last", "ln_gdppc_avg5", "ln_gdppc_last",
                "growth_avg5", "inflation_avg5", "gdppc_vol10", "growth_vol10", "inflation_vol10"]
VIF_WARN = 5

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def vifs(data, cols):
    x = add_constant(data[cols].dropna())
    return {c: variance_inflation_factor(x.values, i) for i, c in enumerate(x.columns) if c != "const"}, len(x)


def main():
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    sub = df[df[SAMPLE] == 1]
    log(f"Firms: {len(df):,}; sample {SAMPLE}: {len(sub):,}")

    corr = sub[CORR_VARS].corr()
    countries = sub.groupby("iso3")[COUNTRY_VARS].first()
    ccorr = countries.corr()
    log(f"\nCountry-level correlations ({len(countries)} countries, one row each), selected pairs:")
    for a, b in [("corruption_avg5", "ln_gdppc_avg5"), ("corruption_avg5", "disclosure_last"),
                 ("corruption_avg5", "corruption_last"), ("ln_gdppc_avg5", "ln_gdppc_last"),
                 ("corruption_avg5", "inflation_avg5"), ("growth_avg5", "ln_gdppc_avg5")]:
        log(f"  {a} x {b}: firm-weighted {corr.loc[a, b] if a in corr and b in corr else np.nan:.3f}, "
            f"one per country {ccorr.loc[a, b]:.3f}")

    rows = []
    for name, macro in MACRO_SETS.items():
        v, nobs = vifs(sub, FIRM + INSTITUTIONS + macro)
        for k, val in v.items():
            rows.append({"set": name, "variable": k, "vif": round(val, 2), "firms": nobs,
                         "above_warning": int(val > VIF_WARN)})
    vif = pd.DataFrame(rows)
    log("\nVIF by candidate set (firm-level, EV/Sales sample):")
    log(vif.pivot(index="variable", columns="set", values="vif")[list(MACRO_SETS)].to_string())
    log(f"Firms per set: {vif.groupby('set')['firms'].first().to_dict()}")

    with pd.ExcelWriter(OUT_XLSX) as w:
        corr.round(3).to_excel(w, sheet_name="Firm-level correlations")
        ccorr.round(3).to_excel(w, sheet_name="Country-level correlations")
        vif.to_excel(w, sheet_name="VIF", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

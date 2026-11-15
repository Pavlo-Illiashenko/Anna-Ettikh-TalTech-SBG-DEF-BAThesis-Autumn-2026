"""
10.2. Winsorise and transform: the regression-ready estimation sample of each
valuation ratio, and the sample tables of the thesis.

What it does
    For the firms in each ratio's sample (10.1) it:
      - winsorises the ratio and the continuous firm controls at the quantile in
        Input/10. Estimation sample/Sample rules.xlsx (sheet Settings,
        'winsorise'; 1st/99th percentile), within that ratio's sample only, as
        fixed in Docs/ANALYSIS_PLAN.md;
      - takes the natural log of the winsorised ratio (the dependent variable);
      - keeps the country variables, timing dummies, sector, market grouping
        (Input sheet Markets) and the variables the robustness checks need.
    Country variables are not winsorised (they vary only between countries).
    Analyst coverage and dispersion are already logs (8.8) and are kept as they are.

    It also writes the sample tables of the thesis: descriptive statistics per
    sample, the country table, the correlation matrix and VIFs of the EV/Sales
    sample (regressors of M4).

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx      (sheet Firms)
    Output/10. Estimation sample/10.1. Sample rules.xlsx        (sheet Firms)
    Input/10. Estimation sample/Sample rules.xlsx               (sheets Settings, Markets)

Produces:
    Output/10. Estimation sample/10.2. Estimation samples.xlsx
        EV_Sales, EV_EBITDA, PE     one row per firm in the sample, regression-ready
    Output/10. Estimation sample/10.2. Sample tables.xlsx
        02_descriptives             sample x variable: n, mean, sd, p1, median, p99
        07_country_table            country: firms, sample sizes, country variables
        08_correlations_EV_Sales    Pearson correlations, EV/Sales sample
        09_vif                      VIF of the M4 regressors, each sample
    Output/10. Estimation sample/10.2. Winsorise and transform log.txt

Run from the project folder:  python "Scripts/10. Estimation sample/10.2. Winsorise and transform.py"
"""

import os

import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
FIRM_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
RULES_OUT = "Output/10. Estimation sample/10.1. Sample rules.xlsx"
RULES_IN = "Input/10. Estimation sample/Sample rules.xlsx"
OUT_DIR = "Output/10. Estimation sample"
OUT_SAMPLES = f"{OUT_DIR}/10.2. Estimation samples.xlsx"
OUT_TABLES = f"{OUT_DIR}/10.2. Sample tables.xlsx"
OUT_LOG = f"{OUT_DIR}/10.2. Winsorise and transform log.txt"

RATIOS = {"ev_sales": ("EV/Sales", "EV_Sales"), "ev_ebitda": ("EV/EBITDA", "EV_EBITDA"), "pe": ("P/E", "PE")}
WINSORISED = ["size", "leverage", "roa", "growth", "volatility", "risk_z"]
KEEP = ["symbol", "yahoo_name", "iso2", "iso3", "country", "sector", "weight_pct", "financial", "reit",
        "end_2026_05", "end_2026_07", "end_2026_08", "rebuilt", "price_currency", "statement_currency",
        "market_cap_usd", "analysts", "ln_analysts", "ln_dispersion",
        "corruption_avg5", "corruption_last", "disclosure_last", "disclosure_avg5",
        "ln_gdppc_avg5", "ln_gdppc_last", "gdppc_avg5", "growth_avg5", "growth_last",
        "inflation_avg5", "inflation_last",
        "flag_few_days", "flag_stale_window", "flag_jump", "flag_no_fx"]
M4 = ["size", "leverage", "roa", "growth", "corruption_avg5", "growth_avg5", "inflation_avg5",
      "ln_gdppc_avg5", "disclosure_last"]
CORR = {"ln_dv": "ln EV/Sales", "size": "size", "leverage": "leverage", "roa": "roa", "growth": "growth",
        "corruption_avg5": "control of corruption", "ln_gdppc_avg5": "ln GDP per capita",
        "growth_avg5": "GDP growth", "inflation_avg5": "inflation", "disclosure_last": "disclosure index",
        "ln_dispersion": "ln forecast dispersion", "ln_analysts": "ln analysts"}
DESCRIBE = [("ratio_raw", "{label} (raw, before winsorising)"), ("ln_dv", "ln {label} (winsorised)"),
            ("size", "size: ln total assets, USD"), ("leverage", "leverage (winsorised)"),
            ("roa", "ROA (winsorised)"), ("growth", "revenue growth (winsorised)"),
            ("volatility", "volatility (winsorised)"), ("corruption_avg5", "control of corruption, 2021-25"),
            ("gdppc_avg5", "GDP per capita, USD, 2021-25"), ("growth_avg5", "GDP growth %, 2021-25"),
            ("inflation_avg5", "inflation %, 2021-25"), ("disclosure_last", "disclosure index, 2019"),
            ("ln_dispersion", "ln forecast dispersion (>= 2 analysts)"), ("analysts", "analysts")]

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def winsorise(s, q):
    lo, hi = s.quantile(q), s.quantile(1 - q)
    return s.clip(lo, hi)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_excel(FIRM_XLSX, sheet_name="Firms")
    flags = pd.read_excel(RULES_OUT, sheet_name="Firms")
    settings = pd.read_excel(RULES_IN, sheet_name="Settings").set_index("setting")["value"]
    markets = pd.read_excel(RULES_IN, sheet_name="Markets")
    q = float(settings["winsorise"])
    df = df.merge(flags[["symbol"] + [f"in_sample_{r}" for r in RATIOS]], on="symbol", validate="1:1")
    df = df.merge(markets[["iso2", "market", "development"]], on="iso2", how="left")
    df["diff_ccy"] = (df["price_currency"] != df["statement_currency"]).astype(int)
    log(f"Firms: {len(df):,}; winsorise at {q:g}/{1 - q:g} within each sample")

    samples, desc, vif_rows = {}, [], []
    for r, (label, sheet) in RATIOS.items():
        s = df[df[f"in_sample_{r}"] == 1][KEEP + WINSORISED + ["market", "development", "diff_ccy", r]].copy()
        s = s.rename(columns={r: "ratio_raw"})
        s["ratio_w"] = winsorise(s["ratio_raw"], q)
        s["ln_dv"] = np.log(s["ratio_w"])
        for c in WINSORISED:
            s[c] = winsorise(s[c], q)
        assert s[["ln_dv", "size", "leverage", "roa", "growth"]].notna().all().all(), r
        samples[sheet] = s
        for col, name in DESCRIBE:
            x = s[col].dropna()
            desc.append({"sample": label, "variable": name.format(label=label), "n": len(x), "mean": x.mean(),
                         "sd": x.std(), "p1": x.quantile(0.01), "median": x.median(), "p99": x.quantile(0.99)})
        x = add_constant(s[M4])
        for i, c in enumerate(x.columns):
            if c != "const":
                vif_rows.append({"sample": label, "variable": c, "vif": variance_inflation_factor(x.values, i)})
        log(f"{label}: {len(s):,} firms, {s['iso3'].nunique()} countries; ln ratio mean {s['ln_dv'].mean():.3f}, "
            f"sd {s['ln_dv'].std():.3f}")

    desc = pd.DataFrame(desc)
    vif = pd.DataFrame(vif_rows)
    corr = samples["EV_Sales"][list(CORR)].corr().rename(index=CORR, columns=CORR)
    log("\nVIF (M4 regressors):")
    log(vif.pivot(index="variable", columns="sample", values="vif").round(2).to_string())

    c = df.groupby(["iso3", "country"]).agg(firms_in_ttm_sample=("symbol", "size"),
                                            corruption_avg5=("corruption_avg5", "first"),
                                            gdppc_avg5=("gdppc_avg5", "first"),
                                            growth_avg5=("growth_avg5", "first"),
                                            inflation_avg5=("inflation_avg5", "first"),
                                            disclosure_last=("disclosure_last", "first"))
    for r, (label, sheet) in RATIOS.items():
        c[f"n {label}"] = df.groupby(["iso3", "country"])[f"in_sample_{r}"].sum()
    country = c.reset_index().sort_values("firms_in_ttm_sample", ascending=False)

    with pd.ExcelWriter(OUT_SAMPLES) as w:
        for sheet, s in samples.items():
            s.to_excel(w, sheet_name=sheet, index=False)
    with pd.ExcelWriter(OUT_TABLES) as w:
        desc.round(4).to_excel(w, sheet_name="02_descriptives", index=False)
        country.round(4).to_excel(w, sheet_name="07_country_table", index=False)
        corr.round(3).to_excel(w, sheet_name="08_correlations_EV_Sales")
        vif.round(3).to_excel(w, sheet_name="09_vif", index=False)
    log(f"\nWrote: {OUT_SAMPLES}; {OUT_TABLES}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

"""
10.2. Winsorise and transform: the regression-ready estimation sample of each
valuation ratio, and the sample tables of the thesis.

What it does
    For the firms of the one final sample (10.1) it:
      - winsorises each ratio and each continuous firm control ONCE, on the whole
        final sample, at the quantile in Input/10. Estimation sample/Sample
        rules.xlsx (sheet Settings, 'winsorise'; 1st/99th percentile), as set in
        Deviation 4 of Docs/Anna's documents/Analysis plan.md;
      - takes the natural log of the winsorised ratio (the dependent variable);
      - keeps the country variables, timing dummies, sector, market grouping
        (Input sheet Markets) and the variables the robustness checks need.
    Country variables are not winsorised (they vary only between countries).
    Analyst coverage and dispersion are already logs (8.8) and are kept as they are.

    The sheet Sample holds every firm once, with an empty ratio where it has none.
    The sheets EV_Sales, EV_EBITDA and PE hold the same firms and the same
    winsorised values, limited to the firms that have the ratio.

    It also writes the sample tables of the thesis: descriptive statistics of the
    final sample, the country table, the correlation matrix and VIFs.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx      (sheet Firms)
    Output/10. Estimation sample/10.1. Sample rules.xlsx        (sheet Firms)
    Input/10. Estimation sample/Sample rules.xlsx               (sheets Settings, Markets)

Produces:
    Output/10. Estimation sample/10.2. Winsorise and transform.xlsx
        Sample                      one row per firm of the final sample, all ratios
        EV_Sales, EV_EBITDA, PE     the sample firms with the ratio, regression-ready
        02_descriptives             variable of the final sample: n, mean, sd, p1, median, p99
        07_country_table            country: firms, sample sizes, country variables
        08_correlations             Pearson correlations, final sample
        09_vif                      VIF of the M4 regressors, firms with each ratio
        10_country_correlations     correlations of the country variables, one row per country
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
OUT_XLSX = f"{OUT_DIR}/10.2. Winsorise and transform.xlsx"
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
CORR = {"ln_ev_sales": "ln EV/Sales", "ln_ev_ebitda": "ln EV/EBITDA", "ln_pe": "ln P/E", "size": "size", "leverage": "leverage", "roa": "roa", "growth": "growth",
        "corruption_avg5": "control of corruption", "ln_gdppc_avg5": "ln GDP per capita",
        "growth_avg5": "GDP growth", "inflation_avg5": "inflation", "disclosure_last": "disclosure index",
        "ln_dispersion": "ln forecast dispersion", "ln_analysts": "ln analysts"}
DESCRIBE = [("w_ev_sales", "EV/Sales (winsorised)"), ("w_ev_ebitda", "EV/EBITDA (winsorised)"),
            ("w_pe", "P/E (winsorised)"), ("ln_ev_sales", "ln EV/Sales"), ("ln_ev_ebitda", "ln EV/EBITDA"),
            ("ln_pe", "ln P/E"),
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
    df = df.merge(flags[["symbol", "in_sample"] + [f"in_sample_{r}" for r in RATIOS]], on="symbol", validate="1:1")
    df = df.merge(markets[["iso2", "market", "development"]], on="iso2", how="left")
    df["diff_ccy"] = (df["price_currency"] != df["statement_currency"]).astype(int)

    s = df[df["in_sample"] == 1][KEEP + WINSORISED + ["market", "development", "diff_ccy", *RATIOS]].copy()
    log(f"Final sample: {len(s):,} firms, {s['iso3'].nunique()} countries; winsorise once at {q:g}/{1 - q:g}")
    for c in WINSORISED:
        s[c] = winsorise(s[c], q)
    for r in RATIOS:
        s[r] = s[r].where(s[r] > 0)                       # a ratio without a meaning is empty, the firm stays
        s[f"w_{r}"] = winsorise(s[r], q)
        s[f"ln_{r}"] = np.log(s[f"w_{r}"])
    assert s[["size", "leverage", "roa", "growth"]].notna().all().all()

    samples, vif_rows = {}, []
    for r, (label, sheet) in RATIOS.items():
        d = s[s[r].notna()].copy()
        d["ratio_raw"], d["ratio_w"], d["ln_dv"] = d[r], d[f"w_{r}"], d[f"ln_{r}"]
        samples[sheet] = d.drop(columns=[*RATIOS] + [f"{a}_{k}" for k in RATIOS for a in ("w", "ln")])
        assert len(d) == int(df[f"in_sample_{r}"].sum()), r
        x = add_constant(d[M4])
        for i, c in enumerate(x.columns):
            if c != "const":
                vif_rows.append({"sample": label, "variable": c, "vif": variance_inflation_factor(x.values, i)})
        log(f"{label}: {len(d):,} firms, {d['iso3'].nunique()} countries; median raw {d['ratio_raw'].median():.2f}, "
            f"mean raw {d['ratio_raw'].mean():.2f}, mean winsorised {d['ratio_w'].mean():.2f}")

    desc = []
    for col, name in DESCRIBE:
        x = s[col].dropna()
        desc.append({"variable": name, "column": col, "n": len(x), "mean": x.mean(), "sd": x.std(),
                     "p1": x.quantile(0.01), "p25": x.quantile(0.25), "median": x.median(),
                     "p75": x.quantile(0.75), "p99": x.quantile(0.99)})
    desc = pd.DataFrame(desc)
    vif = pd.DataFrame(vif_rows)
    corr = s[list(CORR)].corr().rename(index=CORR, columns=CORR)
    by_country = s.groupby("iso3")[["corruption_avg5", "ln_gdppc_avg5", "growth_avg5", "inflation_avg5",
                                     "disclosure_last", "corruption_last", "ln_gdppc_last"]].first()
    ccorr = by_country.corr()
    log(f"\nAcross the {len(by_country)} countries: corruption vs ln GDP per capita "
        f"{ccorr.loc['corruption_avg5', 'ln_gdppc_avg5']:.3f}, vs disclosure "
        f"{ccorr.loc['corruption_avg5', 'disclosure_last']:.3f}; five-year mean vs latest value: corruption "
        f"{ccorr.loc['corruption_avg5', 'corruption_last']:.3f}, GDP {ccorr.loc['ln_gdppc_avg5', 'ln_gdppc_last']:.3f}")
    log("\nVIF (M4 regressors):")
    log(vif.pivot(index="variable", columns="sample", values="vif").round(2).to_string())
    log("\nDescriptives:")
    log(desc.drop(columns="column").round(3).to_string(index=False))

    c = s.groupby(["iso3", "country"]).agg(firms=("symbol", "size"), corruption_avg5=("corruption_avg5", "first"),
                                            gdppc_avg5=("gdppc_avg5", "first"), growth_avg5=("growth_avg5", "first"),
                                            inflation_avg5=("inflation_avg5", "first"),
                                            disclosure_last=("disclosure_last", "first"))
    for r, (label, sheet) in RATIOS.items():
        c[f"n {label}"] = s.groupby(["iso3", "country"])[r].count()
    country = c.reset_index().sort_values("firms", ascending=False)

    with pd.ExcelWriter(OUT_XLSX) as w:
        s.to_excel(w, sheet_name="Sample", index=False)
        for sheet, d in samples.items():
            d.to_excel(w, sheet_name=sheet, index=False)
        desc.round(4).to_excel(w, sheet_name="02_descriptives", index=False)
        country.round(4).to_excel(w, sheet_name="07_country_table", index=False)
        corr.round(3).to_excel(w, sheet_name="08_correlations")
        vif.round(3).to_excel(w, sheet_name="09_vif", index=False)
        ccorr.round(4).to_excel(w, sheet_name="10_country_correlations")
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

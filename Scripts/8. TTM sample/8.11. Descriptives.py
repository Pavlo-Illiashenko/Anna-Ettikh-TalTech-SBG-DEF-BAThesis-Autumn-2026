"""
================================================================================
STEP 8.11: DESCRIPTIVES
================================================================================

Descriptive tables of every variable of the TTM sample, to look for errors
before any estimation: coverage, ranges, tails, odd categories.

The variables of steps 8.6-8.10 are joined by symbol (one row per firm, 8,418
firms) in memory; nothing is changed or dropped.

Continuous variables, in five groups (dependent variables, firm-level
financials, firm-level other data, country-level macro, country-level
institutions): N, share of firms, weight covered, mean, standard deviation,
minimum, percentiles 1, 5, 25, 50, 75, 95, 99, maximum, and the number of zero
or negative values. Raw values: no winsorising, no logs beyond those already
in the variables.

Categorical variables (sector, country, end month, group, sources and
statuses, dummies): one row per value with N, % of firms and % of weight,
missing values shown as "(missing)".

Extremes: for each continuous variable, the firms with the EXTREMES lowest and
highest values, with name and country - the place to spot unit errors,
wrong share counts or broken statements.

All tables are made twice: for all firms of the TTM sample, and for the firms
with all three valuation ratios (EV/Sales, EV/EBITDA, P/E).

Reads:    Output/8. TTM sample/8.6. Dependent variables.xlsx         (sheet Firms)
          Output/8. TTM sample/8.7. Financial variables.xlsx         (sheet Firms)
          Output/8. TTM sample/8.8. Other firm-level variables.xlsx  (sheet Firms)
          Output/8. TTM sample/8.9. Macro.xlsx                       (sheet Firms)
          Output/8. TTM sample/8.10. Institutions.xlsx               (sheet Firms)
Produces: Output/8. TTM sample/8.11. Descriptives.xlsx
          (sheets: Continuous, Categorical, Extremes - all firms;
           Continuous (all 3 DVs), Categorical (all 3 DVs) - firms with all
           three ratios; Variables - list of variables and their source)
================================================================================
"""

import pandas as pd

# ============================== CONFIGURATION ==============================

DV_PATH = r"Output/8. TTM sample/8.6. Dependent variables.xlsx"
FINANCIALS_PATH = r"Output/8. TTM sample/8.7. Financial variables.xlsx"
OTHER_PATH = r"Output/8. TTM sample/8.8. Other firm-level variables.xlsx"
MACRO_PATH = r"Output/8. TTM sample/8.9. Macro.xlsx"
INSTITUTIONS_PATH = r"Output/8. TTM sample/8.10. Institutions.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.11. Descriptives.xlsx"

EXTREMES = 10               # firms listed at each end of every continuous variable
PERCENTILES = [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]

CONTINUOUS = {   # group -> (source step, variables)
    "Dependent variables": ("8.6", ["ev_sales", "ev_ebitda", "pe", "market_cap_usd", "ev_usd"]),
    "Firm-level financials": ("8.7", ["size", "leverage", "roa", "growth"]),
    "Firm-level other data": ("8.8", ["ln_analysts", "ln_dispersion", "held_by_institutions", "held_by_insiders",
                                      "governance_risk", "volatility", "risk_z"]),
    "Country-level macro": ("8.9", ["ln_gdppc_last", "ln_gdppc_avg5", "ln_gdppc_avg10", "gdppc_vol10",
                                    "gdppc_vol20", "growth_last", "growth_avg5", "growth_avg10", "growth_vol10",
                                    "growth_vol20", "inflation_last", "inflation_avg5", "inflation_avg10",
                                    "inflation_vol10", "inflation_vol20"]),
    "Country-level institutions": ("8.10", ["corruption_last", "corruption_avg5", "disclosure_last",
                                            "disclosure_avg5"]),
}
CATEGORICAL = {   # variable -> source step
    "sector": "8.6", "country": "8.8", "end_month": "8.6", "group": "8.6", "statement_currency": "8.6",
    "shares_status": "8.6", "financial": "8.6", "reit": "8.6", "rebuilt": "8.8", "growth_source": "8.7",
    "growth_other_period": "8.8", "inflation_last_year": "8.9", "disclosure_last_year": "8.10",
    # flags carried into 8.8 (1 = yes, 0 = no; check keeps its reason)
    "flag_secondary_venue": "8.8", "flag_no_trading": "8.8", "flag_last_trade_old": "8.8",
    "flag_price_far_from_vanguard": "8.8", "check": "8.8", "flag_few_days": "8.8",
    "flag_window_beyond_download": "8.8", "flag_jump": "8.8", "flag_stale_window": "8.8", "flag_no_fx": "8.8",
    "balance_sheet_at_end": "8.8", "flag_debt_missing": "8.8", "flag_cash_missing": "8.8",
}

# ===========================================================================

paths = {"8.6": DV_PATH, "8.7": FINANCIALS_PATH, "8.8": OTHER_PATH, "8.9": MACRO_PATH, "8.10": INSTITUTIONS_PATH}
tables = {k: pd.read_excel(p, sheet_name="Firms").set_index("symbol") for k, p in paths.items()}
for k, p in paths.items():
    print(f"  {k}: {len(tables[k]):,} firms ({p})")

base = tables["8.6"][["yahoo_name", "weight_pct"]].copy()
wanted = {}
for group, (step, cols) in CONTINUOUS.items():
    for c in cols:
        wanted[c] = step
wanted.update(CATEGORICAL)
for c, step in wanted.items():
    if c not in tables[step].columns:
        raise ValueError(f"Column {c} not in step {step} ({paths[step]})")
    base[c] = tables[step][c]
data = base.reset_index()
all3 = data[data[["ev_sales", "ev_ebitda", "pe"]].notna().all(axis=1)]
print(f"Firms: {len(data):,}; with all three ratios: {len(all3):,}")


def continuous(d):
    rows = []
    for group, (step, cols) in CONTINUOUS.items():
        for c in cols:
            v = d[c].dropna()
            q = v.quantile(PERCENTILES) if len(v) else pd.Series(index=PERCENTILES, dtype=float)
            rows.append({"group": group, "variable": c, "step": step, "N": len(v),
                         "share_of_firms": round(len(v) / len(d), 3),
                         "weight_pct": round(d.weight_pct[d[c].notna()].sum(), 2),
                         "mean": v.mean(), "sd": v.std(), "min": v.min(),
                         **{f"p{int(p * 100)}": q[p] for p in PERCENTILES},
                         "max": v.max(), "zero_or_negative": int((v <= 0).sum())})
    return pd.DataFrame(rows)


def categorical(d):
    rows = []
    for c, step in CATEGORICAL.items():
        g = (d.assign(value=d[c].astype(object).where(d[c].notna(), "(missing)"))
             .groupby("value").agg(N=("symbol", "size"), weight_pct=("weight_pct", "sum")).reset_index()
             .sort_values("N", ascending=False))
        for r in g.itertuples():
            rows.append({"variable": c, "step": step, "value": r.value, "N": r.N,
                         "pct_of_firms": round(100 * r.N / len(d), 2), "weight_pct": round(r.weight_pct, 2)})
    return pd.DataFrame(rows)


def extremes(d):
    rows = []
    for group, (step, cols) in CONTINUOUS.items():
        for c in cols:
            v = d[d[c].notna()].sort_values(c)
            for end, part in [("lowest", v.head(EXTREMES)), ("highest", v.tail(EXTREMES).iloc[::-1])]:
                for rank, r in enumerate(part.itertuples(), 1):
                    rows.append({"variable": c, "end": end, "rank": rank, "symbol": r.symbol,
                                 "yahoo_name": r.yahoo_name, "country": r.country, "value": getattr(r, c),
                                 "weight_pct": r.weight_pct})
    return pd.DataFrame(rows)


cont, cont3 = continuous(data), continuous(all3)
cat, cat3 = categorical(data), categorical(all3)
ext = extremes(data)
variables = pd.DataFrame([{"variable": c, "kind": "continuous" if c not in CATEGORICAL else "categorical",
                           "step": s, "file": paths[s]} for c, s in wanted.items()])

pd.set_option("display.width", 250)
print("\nContinuous variables, all firms:")
print(cont[["variable", "N", "weight_pct", "mean", "min", "p1", "p50", "p99", "max", "zero_or_negative"]]
      .round(3).to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    cont.to_excel(xl, sheet_name="Continuous", index=False)
    cat.to_excel(xl, sheet_name="Categorical", index=False)
    ext.to_excel(xl, sheet_name="Extremes", index=False)
    cont3.to_excel(xl, sheet_name="Continuous (all 3 DVs)", index=False)
    cat3.to_excel(xl, sheet_name="Categorical (all 3 DVs)", index=False)
    variables.to_excel(xl, sheet_name="Variables", index=False)
print("\nWrote:", OUTPUT_PATH)

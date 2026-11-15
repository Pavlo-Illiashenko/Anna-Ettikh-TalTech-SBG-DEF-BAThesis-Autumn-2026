"""
9.1. Firm table: one row per firm with every variable and flag of stage 8.

What it does
    Stage 8 writes its variables in five tables (8.6 to 8.10) and the price
    flags in a sixth (8.5). This step joins them on the ticker into one table of
    8,418 firms, so that every later step of stage 9 reads one file. It adds no
    new variable except three sample tiers per valuation ratio, which say how
    far each firm gets towards an estimation sample:

      tier 1  all firms                every firm of the TTM sample (8,418)
      tier 2  ratio-eligible           the ratio exists (8.6 sets it NA when its
                                       inputs are missing or, for EV/EBITDA and
                                       P/E, when the denominator is <= 0)
      tier 3  model-eligible           PROVISIONAL, defaults of ACTION_PLAN C18:
                                       ratio > 0; not a financial firm or REIT
                                       for the two EV ratios; no price-window
                                       flag (few days, stale, jump, no FX);
                                       sector known; size, leverage, ROA,
                                       growth and volatility present; country
                                       variables present (corruption and GDP
                                       per capita 5-year average, growth and
                                       inflation 5-year average, disclosure
                                       last value)

    Tier 3 is not the estimation sample. The sample rules (including the
    minimum number of firms per country) are decided on the numbers of stage 9
    and applied in stage 10. Tier 3 exists so that the descriptive tables can
    show how the sample narrows, and nothing is dropped here: tiers are flags.

    It also records missingness before any filter (sheet Missingness).

Reads:
    Output/8. TTM sample/8.5. Price.xlsx                        (sheet Firms)
    Output/8. TTM sample/8.6. Dependent variables.xlsx          (sheet Firms)
    Output/8. TTM sample/8.7. Financial variables.xlsx          (sheet Firms)
    Output/8. TTM sample/8.8. Other firm-level variables.xlsx   (sheet Firms)
    Output/8. TTM sample/8.9. Macro.xlsx                        (sheet Firms)
    Output/8. TTM sample/8.10. Institutions.xlsx                (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx
        Firms        one row per firm, all variables, flags and tiers
        Tiers        firms per tier and ratio, with index weight
        Missingness  per variable: firms with a value, missing, share missing
        Summary      counts
    Output/9. Descriptive statistics/9.1. Firm table log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.1. Firm table.py"
"""

import os

import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
STAGE8 = "Output/8. TTM sample"
INPUTS = [  # file, columns to take (None = all not yet in the table)
    (f"{STAGE8}/8.6. Dependent variables.xlsx", None),
    (f"{STAGE8}/8.7. Financial variables.xlsx", None),
    (f"{STAGE8}/8.8. Other firm-level variables.xlsx", None),
    (f"{STAGE8}/8.5. Price.xlsx", ["trading_days", "zero_volume_share", "window_start", "window_end",
                                   "fx_price_per_usd", "fx_financials_per_usd"]),
    (f"{STAGE8}/8.9. Macro.xlsx", None),
    (f"{STAGE8}/8.10. Institutions.xlsx", None),
]
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.1. Firm table.xlsx"
OUT_LOG = f"{OUT_DIR}/9.1. Firm table log.txt"

EXPECTED_FIRMS = 8418          # Pipeline overview, step 2.2
EXPECTED_ALL_THREE = 5713      # Pipeline overview, step 8.11

RATIOS = ["ev_sales", "ev_ebitda", "pe"]
EV_RATIOS = ["ev_sales", "ev_ebitda"]
PRICE_FLAGS = ["flag_few_days", "flag_stale_window", "flag_jump", "flag_no_fx"]
FIRM_VARS = ["size", "leverage", "roa", "growth", "volatility"]
COUNTRY_VARS = ["corruption_avg5", "disclosure_last", "ln_gdppc_avg5", "growth_avg5", "inflation_avg5"]

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def weight(mask, df):
    return round(df.loc[mask, "weight_pct"].sum(), 2)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    table = None
    for path, cols in INPUTS:
        df = pd.read_excel(path, sheet_name="Firms")
        assert df["symbol"].is_unique, path
        if table is None:
            table = df
        else:
            assert set(df["symbol"]) == set(table["symbol"]), f"firms differ: {path}"
            new = [c for c in (cols or df.columns) if c not in table.columns]
            table = table.merge(df[["symbol"] + new], on="symbol", how="left", validate="1:1")
        log(f"{os.path.basename(path)}: {len(df):,} firms")

    n = len(table)
    all_three = table[RATIOS].notna().all(axis=1).sum()
    log(f"\nFirms: {n:,}; with all three ratios: {all_three:,}")
    assert n == EXPECTED_FIRMS, n
    assert all_three == EXPECTED_ALL_THREE, all_three

    # Tiers ------------------------------------------------------------------
    price_ok = (table[PRICE_FLAGS].fillna(0) == 0).all(axis=1)
    firm_ok = table[FIRM_VARS].notna().all(axis=1) & table["sector"].notna()
    country_ok = table[COUNTRY_VARS].notna().all(axis=1)
    fin = (table["financial"] == 1) | (table["reit"] == 1)
    rows = []
    for r in RATIOS:
        t2 = table[r].notna()
        positive = table[r] > 0
        t3 = positive & price_ok & firm_ok & country_ok
        if r in EV_RATIOS:
            t3 &= ~fin
        table[f"tier2_{r}"] = t2.astype(int)
        table[f"tier3_{r}"] = t3.astype(int)
        steps = [
            ("tier 1: all firms", pd.Series(True, index=table.index)),
            ("tier 2: ratio exists", t2),
            ("... ratio > 0", t2 & positive),
            ("... not financial or REIT" if r in EV_RATIOS else "... (financials kept for P/E)",
             t2 & positive & (~fin if r in EV_RATIOS else True)),
            ("... no price-window flag", t2 & positive & (~fin if r in EV_RATIOS else True) & price_ok),
            ("... firm variables and sector present",
             t2 & positive & (~fin if r in EV_RATIOS else True) & price_ok & firm_ok),
            ("tier 3: ... country variables present (provisional)", t3),
        ]
        for label, mask in steps:
            rows.append({"ratio": r, "step": label, "firms": int(mask.sum()), "weight_pct": weight(mask, table)})
    tiers = pd.DataFrame(rows)
    log("\nTiers (provisional; the estimation sample is built in stage 10):")
    log(tiers.to_string(index=False))

    # Missingness --------------------------------------------------------------
    skip = {"symbol", "yahoo_name"}
    miss = []
    for c in table.columns:
        if c in skip:
            continue
        have = int(table[c].notna().sum())
        miss.append({"variable": c, "firms_with_value": have, "missing": n - have,
                     "share_missing": round((n - have) / n, 4)})
    miss = pd.DataFrame(miss)

    summary = pd.DataFrame([
        {"item": "firms", "value": n},
        {"item": "variables", "value": table.shape[1]},
        {"item": "with all three ratios", "value": int(all_three)},
        {"item": "price-window flag (any of four)", "value": int((~price_ok).sum())},
        {"item": "financial firms or REITs", "value": int(fin.sum())},
        {"item": "Taiwan (no World Bank macro data)", "value": int((table["iso3"] == "TWN").sum())},
    ])
    log("\n" + summary.to_string(index=False))

    with pd.ExcelWriter(OUT_XLSX) as w:
        table.to_excel(w, sheet_name="Firms", index=False)
        tiers.to_excel(w, sheet_name="Tiers", index=False)
        miss.to_excel(w, sheet_name="Missingness", index=False)
        summary.to_excel(w, sheet_name="Summary", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

"""
10.1. Sample rules: build the estimation sample of each valuation ratio from the
firm table, rule by rule, and count what every rule costs.

What it does
    The rules are judgment calls and live in Input/10. Estimation sample/Sample
    rules.xlsx (sheet Rules), each with its reason and source; they were set on
    the numbers of stage 9 and are provisional until confirmed with the
    supervisor. This step applies them in their order to every ratio:

      R1 ratio exists           R5 firm controls and sector present
      R2 ratio > 0              R6 country variables present
      R3 not financial / REIT   R7 at least N firms in the country (applied last,
         (EV ratios only)          counted on the firms that pass R1-R6)
      R4 no price-window flag

    Each firm is counted under the first rule it fails (the sample-flow ledger),
    and the ledger must add up from 8,418 firms to each sample. For every firm
    and ratio it also records which rules it passes, so that the robustness
    checks of stage 11 can rebuild a sample with one rule changed without
    repeating this logic.

    It compares the firms kept with the firms lost after R1 (they have the
    ratio but not the sample) on observable characteristics, as evidence on
    whether attrition is selective.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx       (sheet Firms)
    Input/10. Estimation sample/Sample rules.xlsx               (sheet Rules)

Produces:
    Output/10. Estimation sample/10.1. Sample rules.xlsx
        Ledger             ratio x rule: firms removed, remaining, weight remaining
        Flow               the ledger as rule x ratio (firms removed), for the thesis table
        Firms              symbol x ratio: pass_R1..R6, in_sample (1/0)
        Firms per country  country x ratio: firms in the sample
        Retained vs lost   ratio x variable: mean of firms kept vs lost after R1
        Summary
    Output/10. Estimation sample/10.1. Sample rules log.txt

Run from the project folder:  python "Scripts/10. Estimation sample/10.1. Sample rules.py"
"""

import os

import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
RULES_XLSX = "Input/10. Estimation sample/Sample rules.xlsx"
OUT_DIR = "Output/10. Estimation sample"
OUT_XLSX = f"{OUT_DIR}/10.1. Sample rules.xlsx"
OUT_LOG = f"{OUT_DIR}/10.1. Sample rules log.txt"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
EXPECTED_FIRMS = 8418
COMPARE = ["market_cap_usd", "size", "leverage", "roa", "growth", "volatility", "ln_analysts",
           "corruption_avg5", "ln_gdppc_avg5"]

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def columns(value):
    return [c.strip() for c in str(value).split(",") if c.strip()]


def passes(df, ratio, rules):
    """1/0 per firm for R1-R6 of one ratio (each rule on its own, not cumulative)."""
    v = rules.set_index("rule_id")
    applies = {rid: (v.loc[rid, "applies_to"] == "all" or ratio in columns(v.loc[rid, "applies_to"]))
               for rid in v.index}
    p = pd.DataFrame(index=df.index)
    p["R1"] = df[ratio].notna()
    p["R2"] = df[ratio] > float(v.loc["R2", "value"])
    p["R3"] = ~(df[columns(v.loc["R3", "value"])] == 1).any(axis=1) if applies["R3"] else True
    p["R4"] = ~(df[columns(v.loc["R4", "value"])] == 1).any(axis=1) if applies["R4"] else True
    p["R5"] = df[columns(v.loc["R5", "value"])].notna().all(axis=1)
    p["R6"] = df[columns(v.loc["R6", "value"])].notna().all(axis=1)
    return p.astype(int)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    rules = pd.read_excel(RULES_XLSX, sheet_name="Rules").sort_values("order")
    assert len(df) == EXPECTED_FIRMS, len(df)
    min_firms = int(rules.set_index("rule_id").loc["R7", "value"])
    log(f"Firms: {len(df):,}; rules: {', '.join(rules['rule_id'])}; minimum firms per country: {min_firms}")

    firms = df[["symbol", "iso3", "country"]].copy()
    ledger, retained = [], []
    for r, label in RATIOS.items():
        p = passes(df, r, rules)
        before7 = p.all(axis=1)
        counts = df.loc[before7, "iso3"].value_counts()
        p["R7"] = (before7 & df["iso3"].map(counts).ge(min_firms)).astype(int)
        insample = p["R7"] == 1
        for k in p.columns:
            firms[f"pass_{k}_{r}"] = p[k]
        firms[f"in_sample_{r}"] = insample.astype(int)

        remaining = pd.Series(True, index=df.index)
        ledger.append({"ratio": label, "rule_id": "-", "rule": "firms in the TTM sample", "removed": 0,
                       "remaining": int(remaining.sum()), "weight_remaining": round(df["weight_pct"].sum(), 2)})
        for _, rule in rules.iterrows():
            rid = rule["rule_id"]
            keep = remaining & (p[rid] == 1)
            ledger.append({"ratio": label, "rule_id": rid, "rule": rule["rule"],
                           "removed": int((remaining & ~keep).sum()), "remaining": int(keep.sum()),
                           "weight_remaining": round(df.loc[keep, "weight_pct"].sum(), 2)})
            remaining = keep
        assert remaining.equals(insample), r
        assert ledger[-1]["remaining"] == int(insample.sum())
        removed_total = sum(x["removed"] for x in ledger if x["ratio"] == label)
        assert removed_total + int(insample.sum()) == EXPECTED_FIRMS, r

        lost = (p["R1"] == 1) & ~insample
        for c in COMPARE:
            retained.append({"ratio": label, "variable": c, "kept_n": int(df.loc[insample, c].notna().sum()),
                             "kept_mean": df.loc[insample, c].mean(), "kept_median": df.loc[insample, c].median(),
                             "lost_n": int(df.loc[lost, c].notna().sum()), "lost_mean": df.loc[lost, c].mean(),
                             "lost_median": df.loc[lost, c].median()})
        log(f"{label}: sample {int(insample.sum()):,} firms, {df.loc[insample, 'iso3'].nunique()} countries, "
            f"{df.loc[insample, 'weight_pct'].sum():.2f}% of index weight")

    ledger = pd.DataFrame(ledger)
    flow = ledger.pivot_table(index=["rule_id", "rule"], columns="ratio", values="removed", sort=False)
    flow = flow[list(RATIOS.values())]
    log("\nSample flow (firms removed by the first rule they fail):")
    log(ledger.pivot_table(index=["rule_id", "rule"], columns="ratio", values="remaining", sort=False)
        [list(RATIOS.values())].to_string())

    per_country = firms.groupby(["iso3", "country"])[[f"in_sample_{r}" for r in RATIOS]].sum()
    per_country.columns = list(RATIOS.values())
    per_country = per_country[(per_country > 0).any(axis=1)].sort_values("EV/Sales", ascending=False).reset_index()
    retained = pd.DataFrame(retained)
    log("\nKept vs lost after R1 (medians), EV/Sales:")
    log(retained[retained.ratio == "EV/Sales"][["variable", "kept_median", "lost_median", "lost_n"]]
        .round(3).to_string(index=False))

    summary = pd.DataFrame([{"ratio": l, "firms": int(firms[f"in_sample_{r}"].sum()),
                             "countries": int(firms.loc[firms[f"in_sample_{r}"] == 1, "iso3"].nunique())}
                            for r, l in RATIOS.items()])
    with pd.ExcelWriter(OUT_XLSX) as w:
        ledger.to_excel(w, sheet_name="Ledger", index=False)
        flow.to_excel(w, sheet_name="Flow")
        firms.to_excel(w, sheet_name="Firms", index=False)
        per_country.to_excel(w, sheet_name="Firms per country", index=False)
        retained.round(4).to_excel(w, sheet_name="Retained vs lost", index=False)
        summary.to_excel(w, sheet_name="Summary", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

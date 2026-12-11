"""
10.1. Sample rules: build the one final sample of the thesis from the firm
table, rule by rule, and count what every rule costs.

What it does
    The rules are judgment calls and live in Input/10. Estimation sample/Sample
    rules.xlsx (sheet Rules), each with its reason and source. Since Deviation 4
    of the analysis plan there is ONE sample for all three ratios. The rules are
    applied to the firm, in this order:

      R3 not a financial firm or REIT
      R0 balance sheet at the end of the twelve months
      R1 at least one usable (positive) ratio
      R4 no price-window flag
      R5 firm controls and sector present
      R6 country variables present
      R7 at least N firms in the country (last, counted on firms passing the rest)

    A firm in the sample can lack a ratio; that ratio is then empty and the firm
    stays in. The regression of a ratio uses the sample firms that have it.

    Each firm is counted under the first rule it fails, with its index weight, so
    the flow adds up from 8,418 firms to the sample. Every flag is also saved per
    firm, so that the checks of stage 11 can rebuild the sample with one rule
    changed.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx       (sheet Firms)
    Input/10. Estimation sample/Sample rules.xlsx               (sheet Rules)

Produces:
    Output/10. Estimation sample/10.1. Sample rules.xlsx
        Flow               rule: firms and index weight removed and remaining
        Ratios             ratio: firms, countries and index weight in the sample with it
        Firms              symbol: pass_R0..R7, in_sample, usable_<ratio>, in_sample_<ratio>
        Firms per country  country: firms in the sample and with each ratio
        Coverage           country: twelve-month firms, without a balance sheet, in the sample
        Kept vs lost       variable: mean and median of firms kept and lost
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


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    rules = pd.read_excel(RULES_XLSX, sheet_name="Rules").dropna(subset=["rule_id"]).sort_values("order")
    assert len(df) == EXPECTED_FIRMS, len(df)
    v = rules.set_index("rule_id")["value"]
    min_firms = int(v["R7"])
    log(f"Firms: {len(df):,}; rules in order: {', '.join(rules['rule_id'])}; minimum firms per country: {min_firms}")

    usable = pd.DataFrame({r: df[r] > float(v["R1"]) for r in RATIOS})
    p = pd.DataFrame(index=df.index)
    p["R3"] = ~(df[columns(v["R3"])] == 1).any(axis=1)
    p["R0"] = df[v["R0"]] == 1
    p["R1"] = usable.any(axis=1)
    p["R4"] = ~(df[columns(v["R4"])] == 1).any(axis=1)
    p["R5"] = df[columns(v["R5"])].notna().all(axis=1)
    p["R6"] = df[columns(v["R6"])].notna().all(axis=1)
    before7 = p.all(axis=1)
    p["R7"] = before7 & df["iso3"].map(df.loc[before7, "iso3"].value_counts()).ge(min_firms)
    insample = p["R7"]

    w = df["weight_pct"].fillna(0)
    remaining = pd.Series(True, index=df.index)
    flow = [{"rule_id": "-", "rule": "firms in the twelve-month sample", "removed": 0, "weight_removed": 0.0,
             "remaining": len(df), "weight_remaining": w.sum()}]
    for _, rule in rules.iterrows():
        keep = remaining & p[rule["rule_id"]]
        out = remaining & ~keep
        flow.append({"rule_id": rule["rule_id"], "rule": rule["rule"], "removed": int(out.sum()),
                     "weight_removed": w[out].sum(), "remaining": int(keep.sum()), "weight_remaining": w[keep].sum()})
        remaining = keep
    flow = pd.DataFrame(flow)
    assert remaining.equals(insample)
    assert flow["removed"].sum() + int(insample.sum()) == EXPECTED_FIRMS
    assert abs(flow["weight_removed"].sum() + w[insample].sum() - w.sum()) < 1e-6
    log("\nSample flow (each firm under the first rule it fails):")
    log(flow.round(2).to_string(index=False))

    firms = df[["symbol", "iso3", "country"]].copy()
    for k in p.columns:
        firms[f"pass_{k}"] = p[k].astype(int)
    firms["in_sample"] = insample.astype(int)
    ratios = []
    for r, label in RATIOS.items():
        firms[f"usable_{r}"] = usable[r].astype(int)
        s = insample & usable[r]
        firms[f"in_sample_{r}"] = s.astype(int)
        ratios.append({"ratio": label, "firms": int(s.sum()), "countries": int(df.loc[s, "iso3"].nunique()),
                       "weight_pct": w[s].sum(), "firms_without_it": int((insample & ~usable[r]).sum())})
    ratios.append({"ratio": "any (the sample)", "firms": int(insample.sum()),
                   "countries": int(df.loc[insample, "iso3"].nunique()), "weight_pct": w[insample].sum(),
                   "firms_without_it": 0})
    ratios = pd.DataFrame(ratios)
    log("\nThe final sample and the firms with each ratio:")
    log(ratios.round(2).to_string(index=False))

    per_country = firms[firms["in_sample"] == 1].groupby(["iso3", "country"])[
        ["in_sample"] + [f"in_sample_{r}" for r in RATIOS]].sum()
    per_country.columns = ["sample"] + list(RATIOS.values())
    per_country = per_country.sort_values("sample", ascending=False).reset_index()

    cov = pd.DataFrame({"iso3": df["iso3"], "country": df["country"], "firms": 1,
                        "non_financial": p["R3"].astype(int),
                        "no_balance_sheet_at_end": (p["R3"] & ~p["R0"]).astype(int), "in_sample": insample.astype(int),
                        "weight_pct": w, "weight_in_sample": w.where(insample, 0)})
    cov = cov.groupby(["iso3", "country"]).sum().reset_index().sort_values("firms", ascending=False)
    cov["share_no_balance_sheet"] = cov["no_balance_sheet_at_end"] / cov["non_financial"]
    log("\nNon-financial firms without a balance sheet at the end, by country (top 8):")
    log(cov.sort_values("no_balance_sheet_at_end", ascending=False).head(8)[
        ["country", "non_financial", "no_balance_sheet_at_end", "share_no_balance_sheet", "in_sample"]]
        .round(2).to_string(index=False))

    lost = p["R3"] & ~insample
    kept = pd.DataFrame([{"variable": c, "kept_n": int(df.loc[insample, c].notna().sum()),
                          "kept_mean": df.loc[insample, c].mean(), "kept_median": df.loc[insample, c].median(),
                          "lost_n": int(df.loc[lost, c].notna().sum()), "lost_mean": df.loc[lost, c].mean(),
                          "lost_median": df.loc[lost, c].median()} for c in COMPARE])
    big = cov[cov["non_financial"] >= min_firms].copy()
    big["corruption"] = big["iso3"].map(df.groupby("iso3")["corruption_avg5"].first())
    big["share_lost"] = 1 - big["in_sample"] / big["non_financial"]
    big = big[(big["corruption"].notna()) & (big["in_sample"] > 0)]
    log(f"\nShare of non-financial firms lost vs control of corruption, {len(big)} sample countries: "
        f"r = {big['share_lost'].corr(big['corruption']):.2f}; without India "
        f"{big[big.iso3 != 'IND']['share_lost'].corr(big[big.iso3 != 'IND']['corruption']):.2f}")

    with pd.ExcelWriter(OUT_XLSX) as xl:
        flow.round(4).to_excel(xl, sheet_name="Flow", index=False)
        ratios.round(4).to_excel(xl, sheet_name="Ratios", index=False)
        firms.to_excel(xl, sheet_name="Firms", index=False)
        per_country.to_excel(xl, sheet_name="Firms per country", index=False)
        cov.round(4).to_excel(xl, sheet_name="Coverage", index=False)
        kept.round(4).to_excel(xl, sheet_name="Kept vs lost", index=False)
        ratios.round(4).to_excel(xl, sheet_name="Summary", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

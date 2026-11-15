"""
9.7. Data-quality sensitivity: how many firms each data-quality rule touches,
and how much the choice of outlier treatment changes the ratio distributions.

What it does
    The sample rules are to be decided on the numbers (Pipeline overview,
    "Where to pick up"; meeting of 5 November 2026, sections 5.2 and 12). This
    step produces those numbers; it decides nothing.

    1. Flags. For each flag of stage 8 (price window, listing, twelve months,
       balance sheet, share count) it counts the firms flagged among all firms
       and among the firms that have each ratio (tier 2), with index weight.

    2. Outliers. For each ratio, on tier 3 of 9.1 (provisional model-eligible,
       ratio > 0) it compares five treatments of the ratio:
         none                  as computed
         winsorise 1/99        values beyond the 1st/99th percentile set to it
         winsorise 2.5/97.5
         trim 1/99             values beyond the 1st/99th percentile dropped
                               (Liu, Nissim & Thomas 2002; Bhojraj & Lee 2002)
         trim 3/97             (Lee & Ng 2009, working paper 2002)
       and reports n, mean and standard deviation in levels and in logs, so that
       the effect of each choice is visible before it is made.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.7. Data-quality sensitivity.xlsx
        Flags       flag: firms flagged, overall and per ratio (tier 2)
        Outliers    ratio x treatment: n, mean, sd (level and log), firms changed
        Country     firms with no balance sheet at the end, by country
    Output/9. Descriptive statistics/9.7. Data-quality sensitivity log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.7. Data-quality sensitivity.py"
"""

import os

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.7. Data-quality sensitivity.xlsx"
OUT_LOG = f"{OUT_DIR}/9.7. Data-quality sensitivity log.txt"

RATIOS = {"ev_sales": "EV/Sales", "ev_ebitda": "EV/EBITDA", "pe": "P/E"}
FLAGS = ["flag_few_days", "flag_stale_window", "flag_jump", "flag_no_fx", "flag_window_beyond_download",
         "flag_secondary_venue", "flag_no_trading", "flag_last_trade_old", "flag_price_far_from_vanguard",
         "rebuilt", "growth_other_period", "end_2026_05", "end_2026_07", "end_2026_08",
         "flag_debt_missing", "flag_cash_missing"]
TREATMENTS = [("none", None, None), ("winsorise 1/99", "w", 0.01), ("winsorise 2.5/97.5", "w", 0.025),
              ("trim 1/99", "t", 0.01), ("trim 3/97", "t", 0.03)]

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def treat(s, kind, q):
    if kind is None:
        return s, 0
    lo, hi = s.quantile(q), s.quantile(1 - q)
    outside = int(((s < lo) | (s > hi)).sum())
    if kind == "w":
        return s.clip(lo, hi), outside
    return s[(s >= lo) & (s <= hi)], outside


def main():
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    n = len(df)
    log(f"Firms: {n:,}")

    rows = []
    for f in FLAGS:
        flagged = df[f] == 1
        row = {"flag": f, "firms": int(flagged.sum()), "weight_pct": round(df.loc[flagged, "weight_pct"].sum(), 2)}
        for r, label in RATIOS.items():
            row[f"with {label}"] = int((flagged & df[r].notna()).sum())
        rows.append(row)
    stale = df["shares_status"].astype(str).str.startswith("NA")
    rows.append({"flag": "share count set to NA (8.4)", "firms": int(stale.sum()),
                 "weight_pct": round(df.loc[stale, "weight_pct"].sum(), 2),
                 **{f"with {l}": 0 for l in RATIOS.values()}})
    flags = pd.DataFrame(rows)
    log("\nFlags (1 = flagged):")
    log(flags.to_string(index=False))

    rows = []
    for r, label in RATIOS.items():
        s0 = df.loc[df[f"tier3_{r}"] == 1, r]
        for name, kind, q in TREATMENTS:
            s, changed = treat(s0, kind, q)
            ls, _ = treat(np.log(s0), kind, q)
            rows.append({"ratio": label, "treatment": name, "n": len(s), "firms_changed": changed,
                         "mean": s.mean(), "sd": s.std(), "median": s.median(),
                         "mean_log": ls.mean(), "sd_log": ls.std()})
    out = pd.DataFrame(rows)
    log("\nOutlier treatments (tier 3):")
    log(out.round(3).to_string(index=False))

    country = (df.assign(no_bs=(df["balance_sheet_at_end"] != 1).astype(int))
               .groupby(["iso3", "country"]).agg(firms=("symbol", "size"), no_balance_sheet=("no_bs", "sum"))
               .reset_index())
    country["share"] = (country["no_balance_sheet"] / country["firms"]).round(3)
    country = country.sort_values("no_balance_sheet", ascending=False)
    log("\nNo balance sheet dated at the end of the twelve months, top countries:")
    log(country.head(8).to_string(index=False))

    with pd.ExcelWriter(OUT_XLSX) as w:
        flags.to_excel(w, sheet_name="Flags", index=False)
        out.round(4).to_excel(w, sheet_name="Outliers", index=False)
        country.to_excel(w, sheet_name="Country", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

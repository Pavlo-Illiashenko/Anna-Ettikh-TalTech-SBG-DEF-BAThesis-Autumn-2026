"""
9.2. Coverage and signs: for each valuation ratio, how many firms have a
positive, zero, negative or missing value, and why a value is missing.

What it does
    The supervisor meeting of 5 November 2026 asked for exact counts of
    positive, negative and missing ratios (the figures quoted in the meeting
    were verbal). This step counts them from the firm table and splits every
    firm into one reason, in the order in which a ratio is built (8.6):

      1 no price                      no average price in the window (8.5)
      2 no balance sheet at the end   no balance sheet dated at the end of the
                                      twelve months, so no shares/debt/cash
      3 no share count                balance sheet exists, share count NA (8.4)
      4 denominator missing           revenue / EBITDA / net income missing
      5 denominator <= 0              EBITDA or net income zero or negative
                                      (8.6 sets the ratio NA); for EV/Sales,
                                      revenue zero or negative
      6 ratio negative                the ratio exists and is negative (only
                                      possible through a negative EV)
      7 ratio zero
      8 ratio positive

    It repeats the split by country and by sector, so that it is visible where
    the loss of loss-making firms (5) is concentrated.

Reads:
    Output/9. Descriptive statistics/9.1. Firm table.xlsx   (sheet Firms)

Produces:
    Output/9. Descriptive statistics/9.2. Coverage and signs.xlsx
        Overall      reason x ratio: firms and index weight
        By country   country x ratio: positive / zero / negative / missing, share positive
        By sector    sector x ratio: the same
        Summary
    Output/9. Descriptive statistics/9.2. Coverage and signs log.txt

Run from the project folder:  python "Scripts/9. Descriptive statistics/9.2. Coverage and signs.py"
"""

import os

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
IN_XLSX = "Output/9. Descriptive statistics/9.1. Firm table.xlsx"
OUT_DIR = "Output/9. Descriptive statistics"
OUT_XLSX = f"{OUT_DIR}/9.2. Coverage and signs.xlsx"
OUT_LOG = f"{OUT_DIR}/9.2. Coverage and signs log.txt"

DENOMINATOR = {"ev_sales": "revenue", "ev_ebitda": "ebitda", "pe": "net_income"}
REASONS = ["1 no price", "2 no balance sheet at the end", "3 no share count", "4 denominator missing",
           "5 denominator <= 0", "6 ratio negative", "7 ratio zero", "8 ratio positive"]

# ---------------------------------------------------------------------------
log_lines = []


def log(*parts):
    line = " ".join(str(p) for p in parts)
    print(line)
    log_lines.append(line)


def reason(df, ratio):
    den = df[DENOMINATOR[ratio]]
    r = df[ratio]
    conditions = [
        df["avg_price"].isna(),
        df["balance_sheet_at_end"] != 1,
        df["market_cap"].isna(),
        den.isna(),
        den <= 0,
        r < 0,
        r == 0,
        r > 0,
    ]
    out = np.select(conditions, REASONS, default="9 other")
    return pd.Series(out, index=df.index)


def sign_table(df, by):
    rows = []
    for ratio in DENOMINATOR:
        g = df.groupby(by)[ratio]
        t = pd.DataFrame({
            "ratio": ratio,
            "firms": g.size(),
            "positive": g.apply(lambda s: int((s > 0).sum())),
            "zero": g.apply(lambda s: int((s == 0).sum())),
            "negative": g.apply(lambda s: int((s < 0).sum())),
            "missing": g.apply(lambda s: int(s.isna().sum())),
        })
        t["share_positive"] = (t["positive"] / t["firms"]).round(3)
        rows.append(t.reset_index())
    return pd.concat(rows, ignore_index=True)


def main():
    df = pd.read_excel(IN_XLSX, sheet_name="Firms")
    n = len(df)
    log(f"Firms: {n:,} ({IN_XLSX})")

    overall = []
    for ratio in DENOMINATOR:
        df[f"reason_{ratio}"] = reason(df, ratio)
        assert (df[f"reason_{ratio}"] != "9 other").all(), ratio
        g = df.groupby(f"reason_{ratio}")
        t = pd.DataFrame({"firms": g.size(), "weight_pct": g["weight_pct"].sum().round(2)})
        t = t.reindex(REASONS, fill_value=0)
        t.insert(0, "ratio", ratio)
        t.index.name = "reason"
        overall.append(t.reset_index())
        # the reasons must reproduce 8.6's count of firms with the ratio
        assert t.loc[REASONS[5:], "firms"].sum() == df[ratio].notna().sum(), ratio
    overall = pd.concat(overall, ignore_index=True)
    wide = overall.pivot(index="reason", columns="ratio", values="firms").reindex(REASONS)[list(DENOMINATOR)]
    log("\nWhy a ratio is missing, zero, negative or positive (firms):")
    log(wide.to_string())

    by_country = sign_table(df, ["iso3", "country"])
    by_sector = sign_table(df.assign(sector=df["sector"].fillna("(unknown)")), ["sector"])

    loss = by_country[by_country["ratio"] == "pe"].copy()
    loss = loss[loss["firms"] >= 50].sort_values("share_positive")
    log("\nP/E: share of firms with a positive P/E, countries with at least 50 firms (lowest first):")
    log(loss[["country", "firms", "positive", "missing", "share_positive"]].head(12).to_string(index=False))

    summary = pd.DataFrame([{"ratio": r,
                             "positive": int((df[r] > 0).sum()),
                             "zero": int((df[r] == 0).sum()),
                             "negative": int((df[r] < 0).sum()),
                             "missing": int(df[r].isna().sum()),
                             "denominator_le_0": int((df[DENOMINATOR[r]] <= 0).sum())} for r in DENOMINATOR])
    log("\n" + summary.to_string(index=False))

    with pd.ExcelWriter(OUT_XLSX) as w:
        overall.to_excel(w, sheet_name="Overall", index=False)
        by_country.to_excel(w, sheet_name="By country", index=False)
        by_sector.to_excel(w, sheet_name="By sector", index=False)
        summary.to_excel(w, sheet_name="Summary", index=False)
    log(f"\nWrote: {OUT_XLSX}")
    with open(OUT_LOG, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()

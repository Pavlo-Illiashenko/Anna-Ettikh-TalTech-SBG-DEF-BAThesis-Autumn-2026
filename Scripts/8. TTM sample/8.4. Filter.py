"""
================================================================================
STEP 8.4: FILTER
================================================================================

Gives every firm of the TTM sample its final number of shares at the end of the
twelve months, for the market cap, and sets it to empty (NA) where the count
cannot be trusted. Firms are not removed: a firm without a share count has no
market cap, EV or ratios, but keeps its other variables.

The count (8.3) is set to NA when:
  - there is no balance sheet at the end of the twelve months (8.1: "Yahoo
    only", "neither"): no count at all;
  - it differs from Yahoo's count by more than 25% (8.1: "large") and none of
    these explains it: a split (corrected in 8.3), a genuine change after the
    end of the twelve months (8.2: "change"), an Input fix (8.3: "use shares" or
    "keep balance count"). This leaves balance sheet mistakes without a fix and
    the unresolved cases (8.2) - mostly firms whose listed shares are only part
    of the ownership (exchangeable units, REIT operating-partnership units).

Kept, with their status:
  checked            within 5% of Yahoo's count (8.1: "match")
  small difference   5-25% from Yahoo's count (8.1: "small"), whatever 8.2 found:
                     share issues and buybacks after the end, or a small
                     mistake; the error in the market cap is below 25%
  split corrected, genuine change, Input fix
  split, prices not adjusted: Yahoo recorded a split after the end of the
                     twelve months but did not adjust the earlier prices, so
                     the balance count fits the window prices (8.3)
  unchecked          no Yahoo market cap to check against (8.1: "balance only")

Reads:    Output/8. TTM sample/8.3. Corrections.xlsx                 (sheet Firms)
Produces: Output/8. TTM sample/8.4. Filter.xlsx
          (sheets: Firms - one row per firm: final share count and status;
           Summary)
================================================================================
"""

import pandas as pd

# ============================== CONFIGURATION ==============================

CORRECTIONS_PATH = r"Output/8. TTM sample/8.3. Corrections.xlsx"
OUTPUT_PATH = r"Output/8. TTM sample/8.4. Filter.xlsx"

# ===========================================================================

c = pd.read_excel(CORRECTIONS_PATH, sheet_name="Firms")
print(f"Firms: {len(c):,} ({CORRECTIONS_PATH})")


def status(r):
    if pd.isna(r.balance_shares) and r.correction != "Input: use shares":
        return "NA: no balance sheet at the end"
    if r.correction == "Input: use shares":
        return "Input fix"
    if r.correction == "Input: keep balance count":
        return "Input: balance count kept"
    if r.correction == "split factor":
        return "split corrected"
    if r.correction == "split, prices not adjusted":
        return "split, prices not adjusted: balance count kept"
    if r["class"] == "match":
        return "checked"
    if r["class"] == "small":
        return "small difference"
    if r["class"] == "balance only":
        return "unchecked"
    if r["class"] == "large" and r.verdict == "change":
        return "genuine change"
    if r["class"] == "large":
        return f"NA: large difference, {r.verdict}"
    raise ValueError(f"No rule for {r.symbol}: class {r['class']}, verdict {r.verdict}, correction {r.correction}")


c["status"] = c.apply(status, axis=1)
c["shares"] = c.shares_corrected.where(~c.status.str.startswith("NA"))
out = c[["symbol", "yahoo_name", "end_date", "shares", "status", "class", "verdict", "correction",
         "balance_shares", "shares_corrected", "yahoo_shares", "weight_pct"]]

summary = (out.groupby("status").agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"))
           .round(2).sort_values("firms", ascending=False).reset_index())
summary.loc[len(summary)] = ["total with a share count", int(out.shares.notna().sum()),
                             round(out.weight_pct[out.shares.notna()].sum(), 2)]
print("\n" + summary.to_string(index=False))
print("\nSet to NA for a large difference, by weight:")
print(out[out.status.str.startswith("NA: large")].sort_values("weight_pct", ascending=False)
      [["symbol", "yahoo_name", "status", "weight_pct"]].head(15).to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)

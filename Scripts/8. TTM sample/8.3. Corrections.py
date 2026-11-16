"""
================================================================================
STEP 8.3: CORRECTIONS
================================================================================

Corrects the number of shares at the end of the twelve months, for every firm
of the TTM sample, where steps 8.1 and 8.2 found it does not fit the price.

Starting point: the balance sheet count at the end of the twelve months (8.1).
Two corrections, in this order:

  1. Splits. Where step 8.2 found a stock split after the end of the twelve
     months (verdict "split": the balance count times the split factor agrees
     with Yahoo's count), the count is multiplied by the split factor, because
     our prices are adjusted for the split. Not applied to every firm with a
     split after the end: for 77 such firms Yahoo's balance sheet count is
     already restated for the split (it agrees with Yahoo's count as it is),
     and multiplying it again would be wrong.
     Only splits our prices are actually adjusted for count. Yahoo sometimes
     records a split without adjusting the earlier prices (Pell Bio-Med,
     6949.TW: 20:1 on 27 August 2026, prices 1,490 before and 74.5 after).
     The price level is compared across the split: the median close of the
     SPLIT_LEVEL_DAYS trading days before the split date against the median
     close of trading days SPLIT_AFTER_FROM-SPLIT_AFTER_TO after it. The split
     is taken as NOT adjusted when that ratio is closer to 1 / split factor
     than to 1. Levels, not one-day moves: the price change can come days
     after the date Yahoo gives (Pell: split dated 27 August, price change on
     1 September), and the split day itself can carry a one-day bad quote
     (Cooperative Insurance, 8010.SR: 90.7, then 136 on the split day, then
     90.5 - adjusted). Splits with a factor within MIN_SPLIT_CHECKED of 1
     (1.05, 1.1 - stock dividends) are taken as adjusted: their price effect
     cannot be told from an ordinary price move. A split the prices are not
     adjusted for is left out of the factor: the balance count then fits the
     (unadjusted) window prices.

  2. Input fixes (Input/8. TTM sample/Share count fixes.xlsx, sheet Fixes),
     one row per firm, reviewed by hand:
       use shares          the count in column shares replaces the balance
                           sheet count (depositary receipts, share classes,
                           units: the balance sheet counts other shares than
                           the ones priced)
       keep balance count  the balance sheet count is kept on purpose,
                           although it differs from Yahoo's by more than 25%
                           (step 8.4 then keeps it)

Nothing is dropped here; unfixable counts are handled in step 8.4.

Reads:    Output/8. TTM sample/8.1. Number of shares check.xlsx      (sheet Firms)
          Output/8. TTM sample/8.2. Errors and mistakes.xlsx         (sheet Firms: verdict, split factor)
          Input/8. TTM sample/Share count fixes.xlsx                  (sheet Fixes)
          Output/4. Download prices/4.1. Daily prices/<symbol>.csv.gz   (close and stock_splits, split firms only)
Produces: Output/8. TTM sample/8.3. Corrections.xlsx
          (sheets: Firms - one row per firm: balance count, correction applied,
           corrected count; Summary)
================================================================================
"""

import os
import numpy as np
import pandas as pd

# ============================== CONFIGURATION ==============================

CHECK_PATH = r"Output/8. TTM sample/8.1. Number of shares check.xlsx"
ERRORS_PATH = r"Output/8. TTM sample/8.2. Errors and mistakes.xlsx"
FIXES_PATH = r"Input/8. TTM sample/Share count fixes.xlsx"
PRICES_DIR = r"Output/4. Download prices/4.1. Daily prices"
OUTPUT_PATH = r"Output/8. TTM sample/8.3. Corrections.xlsx"

ACTIONS = ["use shares", "keep balance count"]    # allowed values of column action in the Input file
SPLIT_LEVEL_DAYS = 5        # price level before a split: median close of this many trading days before it
SPLIT_AFTER_FROM, SPLIT_AFTER_TO = 5, 10   # price level after: median close of these trading days after it
MIN_SPLIT_CHECKED = 0.3     # splits with a factor within this share of 1 are not checked (taken as adjusted)

# ===========================================================================

# Names Windows reserves for devices: a file named after them (CON.DE.json) cannot be synced by OneDrive
RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def file_name(symbol):
    """File name of a symbol's saved file, without extension: '/' replaced by '_', and '_' put in front of a
    name Windows reserves (CON.DE -> _CON.DE, PRN.AX -> _PRN.AX, COM7.BK -> _COM7.BK)."""
    stem = str(symbol).replace("/", "_")
    return "_" + stem if stem.split(".")[0].upper() in RESERVED_NAMES else stem


def adjusted_split_factor(symbol, end):
    """Product of the splits after end that our prices are adjusted for, and a description of each split."""
    p = pd.read_csv(os.path.join(PRICES_DIR, file_name(symbol) + ".csv.gz"), compression="gzip", parse_dates=["date"])
    p = p[p.close.notna() & (p.close > 0)].reset_index(drop=True)
    factor, notes = 1.0, []
    for i, s in p[(p.date > pd.Timestamp(end)) & (p.stock_splits > 0)].iterrows():
        before = p.close.iloc[max(i - SPLIT_LEVEL_DAYS, 0): i]
        after = p.close.iloc[i + SPLIT_AFTER_FROM: i + SPLIT_AFTER_TO + 1]
        checked = abs(np.log(s.stock_splits)) > np.log(1 + MIN_SPLIT_CHECKED) and len(before) and len(after)
        ratio = after.median() / before.median() if checked else None
        adjusted = not checked or abs(np.log(ratio)) <= abs(np.log(ratio * s.stock_splits))
        if adjusted:
            factor *= s.stock_splits
        notes.append(f"{s.date.date()} x{s.stock_splits:g}: "
                     + (f"price level after/before {ratio:.3f}, " if checked else "small factor, not checked, ")
                     + ("adjusted" if adjusted else "NOT adjusted"))
    return factor, "; ".join(notes)

check = pd.read_excel(CHECK_PATH, sheet_name="Firms")
errors = pd.read_excel(ERRORS_PATH, sheet_name="Firms").set_index("symbol")
fixes = pd.read_excel(FIXES_PATH, sheet_name="Fixes")
print(f"Firms: {len(check):,} ({CHECK_PATH}); explored: {len(errors)} ({ERRORS_PATH}); "
      f"fixes: {len(fixes)} ({FIXES_PATH})")

unknown = sorted(set(fixes.symbol) - set(check.symbol))
if unknown:
    raise ValueError(f"Fixes for symbols not in the TTM sample: {unknown}")
bad_action = sorted(set(fixes.action) - set(ACTIONS))
if bad_action:
    raise ValueError(f"Unknown actions in {FIXES_PATH}: {bad_action} (allowed: {ACTIONS})")
no_count = fixes[(fixes.action == "use shares") & fixes.shares.isna()].symbol.tolist()
if no_count:
    raise ValueError(f"'use shares' without a count: {no_count}")
if fixes.symbol.duplicated().any():
    raise ValueError(f"Firms listed twice: {fixes.symbol[fixes.symbol.duplicated()].tolist()}")
fix = fixes.set_index("symbol")

rows = []
for f in check.itertuples():
    verdict = errors.verdict.get(f.symbol)
    shares, correction, factor, split_notes = f.balance_shares, "none", 1.0, None
    if verdict == "split" and pd.notna(shares):
        factor, split_notes = adjusted_split_factor(f.symbol, f.end_date)
        if factor != 1:
            shares, correction = shares * factor, "split factor"
        else:
            correction = "split, prices not adjusted"
    action = fix.action.get(f.symbol)
    if action == "use shares":
        shares, correction = float(fix.shares[f.symbol]), "Input: use shares"
    elif action == "keep balance count":
        correction = "Input: keep balance count"
    rows.append({"symbol": f.symbol, "yahoo_name": f.yahoo_name, "end_date": f.end_date,
                 "class": check.at[f.Index, "class"], "verdict": verdict,     # "class" is not a valid tuple field
                 "balance_shares": f.balance_shares, "split_factor_applied": factor, "splits": split_notes,
                 "input_action": action,
                 "shares_corrected": shares, "correction": correction, "yahoo_shares": f.yahoo_shares,
                 "weight_pct": f.weight_pct})
out = pd.DataFrame(rows)
out["ratio_after_correction"] = out.shares_corrected / out.yahoo_shares

summary = (out.groupby("correction").agg(firms=("symbol", "size"), weight_pct=("weight_pct", "sum"))
           .round(2).reset_index())
print("\n" + summary.to_string(index=False))
c = out[out.correction.isin(["split factor", "Input: use shares"])]
off = c[(c.ratio_after_correction - 1).abs() > 0.25]
print(f"\nCorrected counts still more than 25% from Yahoo's: {len(off)}")
if len(off):
    print(off[["symbol", "yahoo_name", "correction", "ratio_after_correction"]].to_string(index=False))

with pd.ExcelWriter(OUTPUT_PATH) as xl:
    out.to_excel(xl, sheet_name="Firms", index=False)
    summary.to_excel(xl, sheet_name="Summary", index=False)
print("\nWrote:", OUTPUT_PATH)
